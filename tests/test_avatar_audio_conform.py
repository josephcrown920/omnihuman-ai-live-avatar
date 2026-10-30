import contextlib
import hashlib
import io
import json
import os
import struct
import subprocess
import sys
import tempfile
import unittest
import wave
from decimal import localcontext
from pathlib import Path
from unittest.mock import patch

SCRIPTS = (
    Path(__file__).resolve().parents[1] / ".agents/skills/avatar-audio-conform/scripts"
)
sys.path.insert(0, str(SCRIPTS))
import split_pcm


class SplitPCMTests(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.source = self.root / "master.wav"
        self.output = self.root / "driving"

    def make_source(
        self, channels: int = 1, width: int = 2, rate: int = 8, frames: int = 16
    ) -> bytes:
        pcm = bytes(index % 256 for index in range(frames * channels * width))
        with wave.open(str(self.source), "wb") as writer:
            writer.setparams((channels, width, rate, frames, "NONE", "not compressed"))
            writer.writeframes(pcm)
        return pcm

    def make_extensible_source(
        self,
        channels: int = 2,
        width: int = 2,
        valid_bits: int = 16,
        mask: int = 3,
        extra: bytes = b"",
    ) -> bytes:
        pcm = self.make_source(channels=channels, width=width)
        original = self.source.read_bytes()
        extension = (
            struct.pack("<HHI", 22 + len(extra), valid_bits, mask)
            + bytes.fromhex("0100000000001000800000aa00389b71")
            + extra
        )
        format_data = struct.pack("<H", 0xFFFE) + original[22:36] + extension
        chunks = (
            b"fmt " + struct.pack("<I", len(format_data)) + format_data + original[36:]
        )
        self.source.write_bytes(
            b"RIFF" + struct.pack("<I", len(chunks) + 4) + b"WAVE" + chunks
        )
        return pcm

    def assert_split(
        self, pcm: bytes, boundaries: list[str], expected_counts: list[int]
    ) -> None:
        original = self.source.read_bytes()
        original_stat = self.source.stat()
        split_pcm.split_pcm(self.source, self.output, boundaries)
        manifest_text = (self.output / "manifest.json").read_text()
        manifest = json.loads(manifest_text)
        self.assertNotIn(str(self.root), manifest_text)
        self.assertEqual(manifest["schema_version"], 1)
        self.assertEqual(manifest["source"]["file"], "master.wav")
        self.assertEqual(
            manifest["source"]["sha256"], hashlib.sha256(original).hexdigest()
        )
        self.assertEqual(manifest["source"]["file_bytes"], len(original))
        self.assertEqual(manifest["source"]["pcm_bytes"], len(pcm))
        self.assertEqual(manifest["source"]["frame_count"], sum(expected_counts))
        self.assertEqual(
            manifest["source"]["pcm_sha256"], hashlib.sha256(pcm).hexdigest()
        )
        self.assertEqual(
            manifest["rejoined_pcm_sha256"], hashlib.sha256(pcm).hexdigest()
        )
        joined = bytearray()
        offset = 0
        for segment, expected_count in zip(
            manifest["segments"], expected_counts, strict=True
        ):
            filename = self.output / segment["file"]
            self.assertEqual(segment["frame_count"], expected_count)
            self.assertEqual(segment["start_frame"], offset)
            self.assertEqual(segment["end_frame"], offset + expected_count)
            self.assertEqual(
                segment["sha256"], hashlib.sha256(filename.read_bytes()).hexdigest()
            )
            self.assertEqual(segment["file_bytes"], filename.stat().st_size)
            with wave.open(str(filename), "rb") as reader:
                self.assertEqual(reader.getnframes(), expected_count)
                self.assertEqual(
                    reader.getframerate(), manifest["source"]["sample_rate"]
                )
                self.assertEqual(reader.getnchannels(), manifest["source"]["channels"])
                self.assertEqual(
                    reader.getsampwidth(), manifest["source"]["sample_width_bytes"]
                )
                data = reader.readframes(expected_count + 1)
            self.assertEqual(segment["pcm_bytes"], len(data))
            self.assertEqual(segment["pcm_sha256"], hashlib.sha256(data).hexdigest())
            joined.extend(data)
            offset += expected_count
        self.assertEqual(joined, pcm)
        self.assertEqual(self.source.read_bytes(), original)
        self.assertEqual(self.source.stat().st_mtime_ns, original_stat.st_mtime_ns)
        self.assertEqual(len(list(self.output.iterdir())), len(expected_counts) + 1)

    def test_mono_exact_splits_and_manifest(self) -> None:
        self.assert_split(self.make_source(), ["0.375", "1.25"], [3, 7, 6])

    def test_stereo_exact_splits_preserve_interleaved_channels(self) -> None:
        self.assert_split(
            self.make_source(channels=2, width=3, rate=100, frames=201),
            ["0.01", "1.5"],
            [1, 149, 51],
        )

    def test_all_wave_writer_widths_and_multichannel(self) -> None:
        for width in (1, 2, 3, 4):
            with self.subTest(width=width):
                self.output = self.root / f"width-{width}"
                self.assert_split(
                    self.make_source(channels=3, width=width, frames=7),
                    ["0.125", "0.5"],
                    [1, 3, 3],
                )

    def test_decimal_positions_do_not_depend_on_decimal_context(self) -> None:
        pcm = self.make_source(rate=1000, frames=1001)
        with localcontext() as context:
            context.prec = 2
            self.assert_split(pcm, ["0.1230000000000000000000000000000"], [123, 878])

    def test_invalid_boundaries_leave_no_outputs(self) -> None:
        self.make_source()
        cases = [
            [],
            [""],
            [" "],
            ["not-a-number"],
            ["NaN"],
            ["sNaN"],
            ["Infinity"],
            ["-Infinity"],
            ["0"],
            ["-0"],
            ["-0.125"],
            ["2"],
            ["2.125"],
            ["1", "0.5"],
            ["0.5", "0.500"],
            ["0.1"],
            ["1.00000000000000000000000000000000000001"],
            ["1e999999999"],
            ["1e-999999999"],
        ]
        for boundaries in cases:
            with self.subTest(boundaries=boundaries):
                with self.assertRaises(ValueError):
                    split_pcm.split_pcm(self.source, self.output, boundaries)
                self.assertFalse(self.output.exists())

    def test_existing_empty_or_populated_directory_is_untouched(self) -> None:
        self.make_source()
        self.output.mkdir()
        for populated in (False, True):
            with self.subTest(populated=populated):
                if populated:
                    (self.output / "keep.txt").write_text("keep")
                with self.assertRaises(FileExistsError):
                    split_pcm.split_pcm(self.source, self.output, ["1"])
                self.assertEqual(
                    sorted(path.name for path in self.output.iterdir()),
                    ["keep.txt"] if populated else [],
                )

    def test_existing_output_file_and_source_as_output_are_untouched(self) -> None:
        self.make_source()
        self.output.write_bytes(b"keep")
        for output in (self.output, self.source):
            before = output.read_bytes()
            with self.assertRaises(FileExistsError):
                split_pcm.split_pcm(self.source, output, ["1"])
            self.assertEqual(output.read_bytes(), before)

    def test_missing_source_and_missing_output_parent(self) -> None:
        with self.assertRaises(OSError):
            split_pcm.split_pcm(self.source, self.output, ["1"])
        self.make_source()
        with self.assertRaises(OSError):
            split_pcm.split_pcm(self.source, self.root / "missing" / "out", ["1"])
        self.assertFalse((self.root / "missing").exists())

    def test_symlink_sources_and_ancestors_are_rejected(self) -> None:
        self.make_source()
        link = self.root / "link.wav"
        link.symlink_to(self.source)
        directory_link = self.root / "linked"
        directory_link.symlink_to(self.root, target_is_directory=True)
        for source in (link, directory_link / self.source.name):
            with self.subTest(source=source):
                with self.assertRaises(OSError):
                    split_pcm.split_pcm(source, self.output, ["1"])
                self.assertFalse(self.output.exists())

    def test_explicitly_resolved_source_and_output_parent_are_accepted(self) -> None:
        pcm = self.make_source()
        alias = self.root / "alias"
        alias.symlink_to(self.root, target_is_directory=True)
        self.source = (alias / self.source.name).resolve(strict=True)
        self.output = alias.resolve(strict=True) / "driving"
        self.assert_split(pcm, ["1"], [8, 8])

    def test_output_symlinks_and_ancestors_are_rejected(self) -> None:
        self.make_source()
        target = self.root / "target"
        target.mkdir()
        self.output.symlink_to(target, target_is_directory=True)
        with self.assertRaises(FileExistsError):
            split_pcm.split_pcm(self.source, self.output, ["1"])
        with self.assertRaises(OSError):
            split_pcm.split_pcm(self.source, self.output / "nested", ["1"])
        self.assertEqual(list(target.iterdir()), [])
        self.output.unlink()
        self.output.symlink_to(self.root / "absent")
        with self.assertRaises(FileExistsError):
            split_pcm.split_pcm(self.source, self.output, ["1"])
        self.assertFalse((self.root / "absent").exists())

    def test_directory_and_fifo_sources_are_rejected_without_blocking(self) -> None:
        for source in (self.root, self.root / "pipe"):
            if source != self.root:
                os.mkfifo(source)
            with self.subTest(source=source):
                with self.assertRaises(ValueError):
                    split_pcm.split_pcm(source, self.output, ["1"])
                self.assertFalse(self.output.exists())

    def test_malformed_and_truncated_wavs_are_rejected_before_mkdir(self) -> None:
        self.make_source()
        valid = self.source.read_bytes()
        malformed = [
            b"",
            b"not a WAV",
            valid[:10],
            valid[:-1],
            valid + b"trailing bytes",
        ]
        for offset, encoding, value in (
            (0, "4s", b"RIFX"),
            (8, "4s", b"NOPE"),
            (20, "H", 3),
            (20, "H", 6),
            (22, "H", 0),
            (24, "I", 0),
            (28, "I", 1),
            (32, "H", 1),
            (34, "H", 0),
            (34, "H", 40),
            (40, "I", 31),
            (40, "I", 1000),
        ):
            edited = bytearray(valid)
            struct.pack_into("<" + encoding, edited, offset, value)
            malformed.append(bytes(edited))
        for content in malformed:
            with self.subTest(content=content[:44]):
                self.source.write_bytes(content)
                with patch.object(split_pcm.os, "mkdir") as mkdir:
                    with self.assertRaises(ValueError):
                        split_pcm.split_pcm(self.source, self.output, ["1"])
                    mkdir.assert_not_called()
                self.assertFalse(self.output.exists())

    def test_empty_pcm_is_rejected(self) -> None:
        self.make_source(frames=0)
        with self.assertRaises(ValueError):
            split_pcm.split_pcm(self.source, self.output, ["1"])
        self.assertFalse(self.output.exists())

    def test_metadata_chunks_are_validated_but_not_copied(self) -> None:
        pcm = self.make_source()
        original = self.source.read_bytes()
        chunks = original[12:] + b"JUNK" + struct.pack("<I", 3) + b"abc\x00"
        self.source.write_bytes(
            b"RIFF" + struct.pack("<I", len(chunks) + 4) + b"WAVE" + chunks
        )
        self.assert_split(pcm, ["1"], [8, 8])

    @unittest.skipUnless(
        sys.version_info >= (3, 12), "wave extensible support needs 3.12"
    )
    def test_extensible_pcm_and_invalid_extension_properties(self) -> None:
        pcm = self.make_extensible_source()
        valid = self.source.read_bytes()
        for offset, value in ((36, 21), (38, 17), (40, 1), (44, 3)):
            edited = bytearray(valid)
            struct.pack_into("<H", edited, offset, value)
            self.source.write_bytes(edited)
            with self.assertRaises(ValueError):
                split_pcm.split_pcm(self.source, self.output, ["1"])
            self.assertFalse(self.output.exists())
        self.source.write_bytes(valid)
        self.assert_split(pcm, ["1"], [8, 8])

    def test_extensible_reduced_valid_bits_are_rejected_before_output_creation(
        self,
    ) -> None:
        for width, valid_bits in ((2, 12), (3, 20), (4, 24)):
            with self.subTest(width=width, valid_bits=valid_bits):
                self.make_extensible_source(width=width, valid_bits=valid_bits)
                original = self.source.read_bytes()
                with patch.object(split_pcm.os, "mkdir") as mkdir:
                    with self.assertRaisesRegex(ValueError, "valid bits"):
                        split_pcm.split_pcm(self.source, self.output, ["1"])
                    mkdir.assert_not_called()
                self.assertFalse(self.output.exists())
                self.assertEqual(self.source.read_bytes(), original)

    def test_extensible_unrepresentable_masks_are_rejected_before_output_creation(
        self,
    ) -> None:
        for channels, mask in ((1, 1), (2, 12), (3, 7), (6, 0x3F)):
            with self.subTest(channels=channels, mask=mask):
                self.make_extensible_source(channels=channels, mask=mask)
                original = self.source.read_bytes()
                with patch.object(split_pcm.os, "mkdir") as mkdir:
                    with self.assertRaisesRegex(ValueError, "channel mask"):
                        split_pcm.split_pcm(self.source, self.output, ["1"])
                    mkdir.assert_not_called()
                self.assertFalse(self.output.exists())
                self.assertEqual(self.source.read_bytes(), original)

    def test_unknown_extensible_payload_is_rejected(self) -> None:
        self.make_extensible_source(extra=b"\x00\x00")
        with self.assertRaisesRegex(ValueError, "extension payload"):
            split_pcm.split_pcm(self.source, self.output, ["1"])
        self.assertFalse(self.output.exists())

    @unittest.skipUnless(
        sys.version_info >= (3, 12), "wave extensible support needs 3.12"
    )
    def test_extensible_canonical_and_unspecified_masks_preserve_pcm(self) -> None:
        for channels, mask in ((1, 4), (2, 3), (1, 0), (2, 0), (6, 0)):
            with self.subTest(channels=channels, mask=mask):
                self.output = self.root / f"channels-{channels}-mask-{mask}"
                pcm = self.make_extensible_source(channels=channels, mask=mask)
                self.assert_split(pcm, ["1"], [8, 8])

    def test_missing_duplicate_and_out_of_order_required_chunks(self) -> None:
        self.make_source()
        original = self.source.read_bytes()
        format_chunk = original[12:36]
        data_chunk = original[36:]
        for chunks in (
            format_chunk,
            data_chunk,
            data_chunk + format_chunk,
            format_chunk + format_chunk + data_chunk,
        ):
            self.source.write_bytes(
                b"RIFF" + struct.pack("<I", len(chunks) + 4) + b"WAVE" + chunks
            )
            with self.assertRaises(ValueError):
                split_pcm.split_pcm(self.source, self.output, ["1"])
            self.assertFalse(self.output.exists())

    def test_duplicate_data_and_truncated_trailing_chunks_are_rejected(self) -> None:
        self.make_source()
        original = self.source.read_bytes()
        for extra in (original[36:], b"JUNK\x02", b"JUNK\x04\x00\x00\x00ab"):
            chunks = original[12:] + extra
            self.source.write_bytes(
                b"RIFF" + struct.pack("<I", len(chunks) + 4) + b"WAVE" + chunks
            )
            with self.assertRaises(ValueError):
                split_pcm.split_pcm(self.source, self.output, ["1"])
            self.assertFalse(self.output.exists())

    def test_write_failure_removes_only_owned_partial_outputs(self) -> None:
        self.make_source()
        original = self.source.read_bytes()
        actual_write = wave.Wave_write.writeframesraw
        calls = 0

        def fail_second_write(writer: wave.Wave_write, data: bytes) -> None:
            nonlocal calls
            calls += 1
            if calls == 2:
                raise OSError("simulated disk full")
            actual_write(writer, data)

        with (
            patch.object(wave.Wave_write, "writeframesraw", fail_second_write),
            self.assertRaisesRegex(OSError, "disk full"),
        ):
            split_pcm.split_pcm(self.source, self.output, ["1"])
        self.assertFalse(self.output.exists())
        self.assertEqual(self.source.read_bytes(), original)
        split_pcm.split_pcm(self.source, self.output, ["1"])

    def test_manifest_failure_cleans_completed_segments(self) -> None:
        self.make_source()
        with (
            patch.object(
                split_pcm.json, "dump", side_effect=OSError("manifest failed")
            ),
            self.assertRaisesRegex(OSError, "manifest failed"),
        ):
            split_pcm.split_pcm(self.source, self.output, ["1"])
        self.assertFalse(self.output.exists())

    def test_corrupted_written_pcm_is_detected_and_cleaned(self) -> None:
        self.make_source()
        actual_write = wave.Wave_write.writeframesraw

        def corrupt(writer: wave.Wave_write, data: bytes) -> None:
            actual_write(writer, bytes([data[0] ^ 1]) + data[1:])

        with (
            patch.object(wave.Wave_write, "writeframesraw", corrupt),
            self.assertRaisesRegex(ValueError, "PCM"),
        ):
            split_pcm.split_pcm(self.source, self.output, ["1"])
        self.assertFalse(self.output.exists())

    def test_output_directory_open_failure_removes_created_directory(self) -> None:
        self.make_source()
        actual_open = os.open

        def fail_directory_open(
            name: str, flags: int, mode: int = 0o777, *, dir_fd: int | None = None
        ) -> int:
            if name == self.output.name and flags & os.O_DIRECTORY:
                raise OSError("directory open failed")
            return actual_open(name, flags, mode, dir_fd=dir_fd)

        with (
            patch.object(split_pcm.os, "open", fail_directory_open),
            self.assertRaisesRegex(OSError, "directory open failed"),
        ):
            split_pcm.split_pcm(self.source, self.output, ["1"])
        self.assertFalse(self.output.exists())

    def test_concurrent_output_creation_is_preserved(self) -> None:
        self.make_source()
        actual_mkdir = os.mkdir

        def competing_mkdir(
            name: str, mode: int = 0o777, *, dir_fd: int | None = None
        ) -> None:
            actual_mkdir(name, mode, dir_fd=dir_fd)
            (self.output / "keep.txt").write_text("concurrent work")
            raise FileExistsError("concurrently created")

        with (
            patch.object(split_pcm.os, "mkdir", competing_mkdir),
            self.assertRaises(FileExistsError),
        ):
            split_pcm.split_pcm(self.source, self.output, ["1"])
        self.assertEqual(
            {path.name: path.read_text() for path in self.output.iterdir()},
            {"keep.txt": "concurrent work"},
        )

    def test_source_modified_in_place_is_detected(self) -> None:
        self.make_source()
        actual_write = wave.Wave_write.writeframesraw
        changed = self.source.read_bytes()[:-1] + b"\xff"

        def change_source(writer: wave.Wave_write, data: bytes) -> None:
            self.source.write_bytes(changed)
            actual_write(writer, data)

        with (
            patch.object(wave.Wave_write, "writeframesraw", change_source),
            self.assertRaises(ValueError),
        ):
            split_pcm.split_pcm(self.source, self.output, ["1"])
        self.assertFalse(self.output.exists())
        self.assertEqual(self.source.read_bytes(), changed)

    def test_source_replaced_mid_split_is_detected_without_reverting_replacement(
        self,
    ) -> None:
        self.make_source()
        actual_write = wave.Wave_write.writeframesraw
        replacement = self.root / "replacement.wav"
        replacement.write_bytes(self.source.read_bytes())
        replacement_inode = replacement.stat().st_ino

        def replace_source(writer: wave.Wave_write, data: bytes) -> None:
            if replacement.exists():
                replacement.replace(self.source)
            actual_write(writer, data)

        with (
            patch.object(wave.Wave_write, "writeframesraw", replace_source),
            self.assertRaisesRegex(ValueError, "Source changed"),
        ):
            split_pcm.split_pcm(self.source, self.output, ["1"])
        self.assertFalse(self.output.exists())
        self.assertEqual(self.source.stat().st_ino, replacement_inode)

    def test_cleanup_preserves_unrelated_file_and_reports_partial_directory(
        self,
    ) -> None:
        self.make_source()

        def interrupt(writer: wave.Wave_write, data: bytes) -> None:
            (self.output / "unrelated.txt").write_text("keep")
            raise OSError("write failed")

        with (
            patch.object(wave.Wave_write, "writeframesraw", interrupt),
            self.assertRaisesRegex(OSError, "cleanup incomplete"),
        ):
            split_pcm.split_pcm(self.source, self.output, ["1"])
        self.assertEqual(
            {path.name: path.read_text() for path in self.output.iterdir()},
            {"unrelated.txt": "keep"},
        )

    def test_keyboard_interrupt_cleans_partial_outputs(self) -> None:
        self.make_source()
        with (
            patch.object(
                wave.Wave_write, "writeframesraw", side_effect=KeyboardInterrupt
            ),
            self.assertRaises(KeyboardInterrupt),
        ):
            split_pcm.split_pcm(self.source, self.output, ["1"])
        self.assertFalse(self.output.exists())

    def test_large_source_uses_bounded_reads(self) -> None:
        pcm = self.make_source(frames=200000, rate=1000)
        actual_read = wave.Wave_read.readframes
        requests: list[int] = []

        def record_read(reader: wave.Wave_read, count: int) -> bytes:
            requests.append(count)
            self.assertLessEqual(count, 65536)
            return actual_read(reader, count)

        with patch.object(wave.Wave_read, "readframes", record_read):
            split_pcm.split_pcm(self.source, self.output, ["100"])
        self.assertGreater(len(requests), 4)
        manifest = json.loads((self.output / "manifest.json").read_text())
        self.assertEqual(
            manifest["rejoined_pcm_sha256"], hashlib.sha256(pcm).hexdigest()
        )

    def test_repeated_runs_are_byte_deterministic(self) -> None:
        self.make_source()
        second = self.root / "second"
        split_pcm.split_pcm(self.source, self.output, ["1"])
        split_pcm.split_pcm(self.source, second, ["1"])
        self.assertEqual(
            {path.name: path.read_bytes() for path in self.output.iterdir()},
            {path.name: path.read_bytes() for path in second.iterdir()},
        )

    def test_cli_success_failure_and_required_arguments(self) -> None:
        self.make_source()
        arguments = [
            str(self.source),
            "--output-dir",
            str(self.output),
            "--split-seconds",
            "0.5",
            "1",
        ]
        result = subprocess.run(
            [sys.executable, "-B", str(SCRIPTS / "split_pcm.py"), *arguments],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        with contextlib.redirect_stderr(io.StringIO()) as errors:
            self.assertEqual(split_pcm.main(arguments), 1)
        self.assertNotIn(str(self.root), errors.getvalue())
        for incomplete in ([], [str(self.source)], arguments[:-3]):
            with (
                contextlib.redirect_stderr(io.StringIO()),
                self.assertRaises(SystemExit) as caught,
            ):
                split_pcm.main(incomplete)
            self.assertEqual(caught.exception.code, 2)

    def test_cli_help_documents_preservation_scope_and_path_resolution(self) -> None:
        with (
            contextlib.redirect_stdout(io.StringIO()) as output,
            self.assertRaises(SystemExit) as caught,
        ):
            split_pcm.main(["--help"])
        self.assertEqual(caught.exception.code, 0)
        help_text = " ".join(output.getvalue().split())
        for detail in (
            "valid bits",
            "mono/stereo",
            "Ancillary WAV metadata is not copied",
            "symlink ancestors",
            "/tmp",
            "/private/tmp",
            "resolve(strict=True)",
            "existing output parent",
        ):
            self.assertIn(detail, help_text)


if __name__ == "__main__":
    unittest.main()
