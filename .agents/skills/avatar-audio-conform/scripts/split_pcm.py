import argparse
import hashlib
import json
import os
import stat
import struct
import sys
import wave
from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from dataclasses import dataclass
from decimal import MAX_EMAX, MIN_EMIN, Decimal, DecimalException, localcontext
from itertools import pairwise
from pathlib import Path
from typing import BinaryIO

CHUNK_BYTES = 65536


@dataclass(frozen=True)
class PCMInfo:
    channels: int
    sample_width: int
    sample_rate: int
    frame_count: int

    @property
    def frame_bytes(self) -> int:
        return self.channels * self.sample_width


@contextmanager
def parent_directory(path: Path) -> Iterator[tuple[int, str]]:
    absolute = path.absolute()
    if ".." in absolute.parts or not absolute.name:
        raise ValueError("Paths must name a file or directory without '..' components")
    descriptor = os.open(absolute.anchor, os.O_RDONLY | os.O_DIRECTORY)
    try:
        for component in absolute.parts[1:-1]:
            child = os.open(
                component,
                os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW,
                dir_fd=descriptor,
            )
            os.close(descriptor)
            descriptor = child
        yield descriptor, absolute.name
    finally:
        os.close(descriptor)


@contextmanager
def new_output_directory(parent: int, name: str) -> Iterator[tuple[int, list[str]]]:
    os.mkdir(name, mode=0o700, dir_fd=parent)
    identity = os.stat(name, dir_fd=parent, follow_symlinks=False)
    directory: int | None = None
    created: list[str] = []
    try:
        directory = os.open(
            name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=parent
        )
        opened = os.fstat(directory)
        if (opened.st_dev, opened.st_ino) != (identity.st_dev, identity.st_ino):
            raise OSError("Output directory changed during splitting")
        yield directory, created
        current = os.stat(name, dir_fd=parent, follow_symlinks=False)
        if (current.st_dev, current.st_ino) != (identity.st_dev, identity.st_ino):
            raise OSError("Output directory changed during splitting")
    except BaseException:
        try:
            if directory is not None:
                for filename in reversed(created):
                    os.unlink(filename, dir_fd=directory)
            current = os.stat(name, dir_fd=parent, follow_symlinks=False)
            if (current.st_dev, current.st_ino) != (identity.st_dev, identity.st_ino):
                raise OSError("Output directory changed during splitting")
            os.rmdir(name, dir_fd=parent)
        except OSError as cleanup_error:
            raise OSError(
                "Split failed; cleanup incomplete, partial outputs may remain"
            ) from cleanup_error
        raise
    finally:
        if directory is not None:
            os.close(directory)


def snapshot(status: os.stat_result) -> tuple[int, int, int, int, int]:
    return (
        status.st_dev,
        status.st_ino,
        status.st_size,
        status.st_mtime_ns,
        status.st_ctime_ns,
    )


def file_hash(stream: BinaryIO) -> str:
    stream.seek(0)
    digest = hashlib.sha256()
    while block := stream.read(CHUNK_BYTES):
        digest.update(block)
    return digest.hexdigest()


def inspect_wav(stream: BinaryIO) -> PCMInfo:
    stream.seek(0, os.SEEK_END)
    file_size = stream.tell()
    stream.seek(0)
    header = stream.read(12)
    if len(header) != 12 or header[:4] != b"RIFF" or header[8:] != b"WAVE":
        raise ValueError("Input must be a RIFF PCM WAV file")
    if struct.unpack_from("<I", header, 4)[0] + 8 != file_size:
        raise ValueError("Malformed or truncated WAV: RIFF size does not match file")
    format_data: bytes | None = None
    data_size: int | None = None
    offset = 12
    while offset < file_size:
        stream.seek(offset)
        chunk = stream.read(8)
        if len(chunk) != 8:
            raise ValueError("Truncated WAV chunk header")
        chunk_id, size = struct.unpack("<4sI", chunk)
        end = offset + 8 + size
        if end > file_size:
            raise ValueError("Truncated WAV chunk payload")
        if chunk_id == b"fmt ":
            if format_data is not None or size < 16:
                raise ValueError("Missing, duplicate or malformed WAV format")
            format_data = stream.read(min(size, 40))
            tag, channels, rate, byte_rate, alignment, bits = struct.unpack_from(
                "<HHIIHH", format_data
            )
            if tag not in (1, 0xFFFE):
                raise ValueError("Only uncompressed PCM WAV is supported")
            if not channels or not rate or bits not in (8, 16, 24, 32):
                raise ValueError("Invalid PCM channels, sample rate or sample width")
            if alignment != channels * (bits // 8) or byte_rate != rate * alignment:
                raise ValueError("Invalid PCM block alignment or byte rate")
            if size != 16 and (
                size < 18 or struct.unpack_from("<H", format_data, 16)[0] != size - 18
            ):
                raise ValueError("Malformed WAV format extension")
            if tag == 0xFFFE:
                if size < 40:
                    raise ValueError("Truncated extensible PCM format")
                valid_bits, mask = struct.unpack_from("<HI", format_data, 18)
                if not 0 < valid_bits <= bits or (
                    mask and mask.bit_count() != channels
                ):
                    raise ValueError("Invalid extensible PCM properties")
                if size != 40:
                    raise ValueError("Unknown extensible PCM extension payload")
                if valid_bits != bits:
                    raise ValueError(
                        "Extensible PCM valid bits must equal the sample width"
                    )
                canonical_mask = {1: 0x4, 2: 0x3}.get(channels, 0)
                if mask not in (0, canonical_mask):
                    raise ValueError(
                        "Extensible PCM channel mask cannot be preserved in plain PCM WAV"
                    )
        elif chunk_id == b"data":
            if format_data is None or data_size is not None:
                raise ValueError("Missing format or duplicate WAV data chunk")
            data_size = size
        offset = end + (size % 2)
        if offset > file_size and not (chunk_id == b"data" and end == file_size):
            raise ValueError("Truncated WAV chunk padding")
    if format_data is None or data_size is None:
        raise ValueError("WAV requires format and data chunks")
    stream.seek(0)
    try:
        with wave.open(stream, "rb") as reader:
            info = PCMInfo(
                reader.getnchannels(),
                reader.getsampwidth(),
                reader.getframerate(),
                reader.getnframes(),
            )
            if reader.getcomptype() != "NONE":
                raise ValueError("Only uncompressed PCM WAV is supported")
    except (wave.Error, EOFError, struct.error) as error:
        raise ValueError("Malformed or unsupported PCM WAV") from error
    if not info.frame_count or data_size != info.frame_count * info.frame_bytes:
        raise ValueError("PCM data must contain nonempty, complete frames")
    return info


def split_frames(values: Sequence[str], info: PCMInfo) -> list[int]:
    if not values:
        raise ValueError("At least one split boundary is required")
    frames: list[int] = []
    for text in values:
        try:
            seconds = Decimal(text)
            if not seconds.is_finite() or seconds <= 0 or seconds >= info.frame_count:
                raise ValueError(
                    "Split boundaries must be finite and inside the source"
                )
            with localcontext() as context:
                context.prec = max(32, len(seconds.as_tuple().digits) + 10)
                context.Emax = MAX_EMAX
                context.Emin = MIN_EMIN
                position = seconds * info.sample_rate
                if not 0 < position < info.frame_count:
                    raise ValueError("Split boundaries must be inside the source")
                if position != position.to_integral_value():
                    raise ValueError(
                        "Split boundaries must align exactly to PCM frames"
                    )
                frame = int(position)
        except DecimalException as error:
            raise ValueError(
                "Split boundaries must be valid finite decimal seconds"
            ) from error
        if frames and frame <= frames[-1]:
            raise ValueError("Split boundaries must be sorted and unique")
        frames.append(frame)
    return frames


def pcm_blocks(
    reader: wave.Wave_read, frames: int, frame_bytes: int
) -> Iterator[bytes]:
    batch_frames = max(1, CHUNK_BYTES // frame_bytes)
    while frames:
        count = min(frames, batch_frames)
        block = reader.readframes(count)
        if len(block) != count * frame_bytes:
            raise ValueError("Truncated PCM data")
        yield block
        frames -= count


def pcm_hash(stream: BinaryIO, info: PCMInfo) -> str:
    digest = hashlib.sha256()
    stream.seek(0)
    with wave.open(stream, "rb") as reader:
        for block in pcm_blocks(reader, info.frame_count, info.frame_bytes):
            digest.update(block)
    return digest.hexdigest()


def write_segments(
    source: BinaryIO,
    directory: int,
    info: PCMInfo,
    boundaries: list[int],
    created: list[str],
) -> tuple[list[dict[str, object]], str]:
    segments: list[dict[str, object]] = []
    rejoined = hashlib.sha256()
    source.seek(0)
    with wave.open(source, "rb") as reader:
        for index, (start, end) in enumerate(pairwise(boundaries), start=1):
            name = f"segment_{index:03d}.wav"
            descriptor = os.open(
                name,
                os.O_RDWR | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                0o600,
                dir_fd=directory,
            )
            created.append(name)
            with os.fdopen(descriptor, "w+b") as output:
                with wave.open(output, "wb") as writer:
                    writer.setparams(
                        (
                            info.channels,
                            info.sample_width,
                            info.sample_rate,
                            end - start,
                            "NONE",
                            "not compressed",
                        )
                    )
                    for block in pcm_blocks(reader, end - start, info.frame_bytes):
                        writer.writeframesraw(block)
                output.flush()
                segment_info = inspect_wav(output)
                if segment_info != PCMInfo(
                    info.channels, info.sample_width, info.sample_rate, end - start
                ):
                    raise ValueError("Written PCM properties do not match the source")
                digest = hashlib.sha256()
                output.seek(0)
                with wave.open(output, "rb") as verification:
                    for block in pcm_blocks(
                        verification, segment_info.frame_count, info.frame_bytes
                    ):
                        digest.update(block)
                        rejoined.update(block)
                segments.append(
                    {
                        "file": name,
                        "sha256": file_hash(output),
                        "file_bytes": os.fstat(output.fileno()).st_size,
                        "pcm_sha256": digest.hexdigest(),
                        "pcm_bytes": (end - start) * info.frame_bytes,
                        "frame_count": end - start,
                        "start_frame": start,
                        "end_frame": end,
                    }
                )
    return segments, rejoined.hexdigest()


def verify_source(
    stream: BinaryIO,
    parent: int,
    name: str,
    original: tuple[int, int, int, int, int],
) -> None:
    if (
        snapshot(os.fstat(stream.fileno())) != original
        or snapshot(os.stat(name, dir_fd=parent, follow_symlinks=False)) != original
    ):
        raise ValueError("Source changed during splitting")


def split_pcm(source: Path, output_dir: Path, boundaries: Sequence[str]) -> None:
    with parent_directory(source) as (source_parent, source_name):
        descriptor = os.open(
            source_name,
            os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK,
            dir_fd=source_parent,
        )
        try:
            source_stat = os.fstat(descriptor)
            if not stat.S_ISREG(source_stat.st_mode):
                raise ValueError("Source must be a regular file")
        except BaseException:
            os.close(descriptor)
            raise
        with os.fdopen(descriptor, "rb") as stream:
            original = snapshot(source_stat)
            info = inspect_wav(stream)
            frames = split_frames(boundaries, info)
            original_pcm_hash = pcm_hash(stream, info)
            original_file_hash = file_hash(stream)
            verify_source(stream, source_parent, source_name, original)
            with (
                parent_directory(output_dir) as (output_parent, output_name),
                new_output_directory(output_parent, output_name) as (
                    directory,
                    created,
                ),
            ):
                segments, rejoined_hash = write_segments(
                    stream, directory, info, [0, *frames, info.frame_count], created
                )
                if rejoined_hash != original_pcm_hash:
                    raise ValueError("Rejoined PCM hash does not match source PCM")
                if file_hash(stream) != original_file_hash:
                    raise ValueError("Source changed during splitting")
                verify_source(stream, source_parent, source_name, original)
                manifest = {
                    "schema_version": 1,
                    "source": {
                        "file": source_name,
                        "sha256": original_file_hash,
                        "file_bytes": source_stat.st_size,
                        "pcm_sha256": original_pcm_hash,
                        "pcm_bytes": info.frame_count * info.frame_bytes,
                        "sample_rate": info.sample_rate,
                        "channels": info.channels,
                        "sample_width_bytes": info.sample_width,
                        "frame_count": info.frame_count,
                        "compression": "NONE",
                    },
                    "split_frames": frames,
                    "boundary_convention": "start inclusive, end exclusive",
                    "segments": segments,
                    "rejoined_pcm_sha256": rejoined_hash,
                }
                manifest_descriptor = os.open(
                    "manifest.json",
                    os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                    0o600,
                    dir_fd=directory,
                )
                created.append("manifest.json")
                with os.fdopen(manifest_descriptor, "w", encoding="utf-8") as output:
                    json.dump(
                        manifest, output, indent=2, sort_keys=True, allow_nan=False
                    )
                    output.write("\n")


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Split PCM WAV at exact frame boundaries without modifying the source.",
        epilog=(
            "Writes plain PCM WAV with unchanged sample bytes, rate, channels and "
            "sample width. Extensible PCM requires full-width valid bits and an "
            "unspecified channel mask or conventional mono/stereo mask. Unknown "
            "extension payloads are rejected. Ancillary WAV metadata is not copied. "
            "Source and output paths must have no symlink ancestors; the output "
            "parent must already exist. On macOS, /tmp is an alias for /private/tmp: "
            "explicitly resolve a trusted source and existing output parent with "
            "Path.resolve(strict=True), then append the new output directory name. "
            "The helper does not resolve symlinks automatically."
        ),
    )
    parser.add_argument("input", type=Path)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--split-seconds", nargs="+", required=True)
    arguments = parser.parse_args(argv)
    try:
        split_pcm(arguments.input, arguments.output_dir, arguments.split_seconds)
    except (OSError, ValueError, wave.Error, EOFError, struct.error) as error:
        message = (
            error.strerror
            if isinstance(error, OSError) and error.strerror
            else str(error)
        )
        print(f"split_pcm: {message}", file=sys.stderr)
        return 1
    print("Created PCM segments and manifest.json; rejoined PCM hash verified.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
