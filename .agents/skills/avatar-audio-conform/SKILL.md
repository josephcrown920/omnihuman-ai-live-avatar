---
name: avatar-audio-conform
description: Prepare reviewed narration for exact-duration avatar segments. Use for audio assembly, driving-file splits and seam checks, not new speech generation or automatic silence removal.
---

# Avatar Audio Conform

Preserve source recordings and perform only authorized edits. Read actual
source properties before deciding conversions. Output exact timing evidence,
not a claim of naturalness or listening approval.

## Establish The Edit

Record accepted source files, hashes, ordered passages, target duration and
allowed transformations. Voice design, dialogue edits, time stretching, pitch,
gain, denoising, silence padding and trimming are distinct permissions.
Codec/sample-rate conversion for provider compatibility must be disclosed.
Do not alter accepted passages to repair a newly generated insert.

Measure decoded audio, not requested generation length. Keep the lossless PCM
assembly as timing authority; MP3 encoder delay and container padding can
make reported duration differ. Retain a convenient listening proxy separately.

## Assemble

Decode sources to a common PCM format using `ffmpeg`, preserving originals.
Build an ordered edit list with source in/out frame ranges and output offsets.
Check the complete last word of every passage and the semantic transition.
Do not concatenate raw compressed bytes or assume identical extensions imply
identical codecs. Use FFprobe and full decode to verify.

If material is short, report the gap and obtain any needed extension
authorization. If long, propose a bounded edit. Quiet detection can identify
candidate intervals, but a low-energy consonant may look like silence.
Do not apply a fixed quiet threshold from a prior voice. Measure the current
recording and listen around each proposed cut before acceptance.

Preserve breaths and pauses that make the delivery human. Crossfades can avoid
clicks but can also obscure phonemes or change duration; use them only within
the authorized edit and inspect the result. Record every removed interval.

## Driving Splits

Convert the whole accepted master once to the format supported by the current
OmniHuman tool, then split its PCM frames at explicit boundaries. This avoids
independent resampling changing the join. Use the bundled read-only preflight
and exclusive-output helper:

```bash
uv run python .agents/skills/avatar-audio-conform/scripts/split_pcm.py \
  narration.wav --output-dir driving --split-seconds 180
```

The helper only splits PCM WAV; it does not convert, trim or certify approval.
It preserves sample bytes and ordinary PCM properties, not arbitrary WAV
metadata. Unsupported extensible layouts are rejected. Source paths and their
ancestors cannot be symlinks; explicitly resolve a trusted path first when
using a system alias such as macOS `/tmp`. The output directory must not exist.
Choose boundaries within the actual source length and within provider limits.
For a five-minute approved source, 180 + 120 seconds is one possible division,
not a universal template. Listen around the boundary even if it lies in a
measured quiet interval.

Verify that joining all segment PCM bytes exactly reproduces the converted
master: no dropped, repeated or padded samples. Record rate, channels, sample
width, frame counts, offsets, bytes and hashes. Review compatible file sizes.

## Video And Final Cut

Provider video may carry different audio encoding. Inspect its start/end and
the temporal join; equality of source PCM alone cannot prove video continuity
or lip-sync. Keep each video segment as its own Studio frame. Use only one
intended soundtrack: do not accidentally double provider audio with narration.

Return an edit/conversion manifest, master and driving files, exact timing
report and open listening issues. Take and final-master approvals remain
separate, hash-bound decisions under the current approval mode.
