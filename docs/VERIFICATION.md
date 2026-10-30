# Verification

## Local Checks

Run from the repository root:

```bash
uv sync --locked
uv run python .agents/scripts/runtime_resources.py
uv run python .agents/scripts/validate_workspace.py --offline
uv run python -m unittest discover -s tests -v
node --test .agents/skills/hyperframes*/scripts/*.test.mjs
uv run ruff check .agents/scripts tests .agents/skills/scene-board-sheet/scripts .agents/skills/subtitle-sidecars/scripts .agents/skills/microdrama-subtitles/scripts .agents/skills/avatar-audio-conform/scripts
uv run mypy .agents/scripts .agents/skills/scene-board-sheet/scripts
uv run mypy .agents/skills/subtitle-sidecars/scripts
uv run mypy .agents/skills/microdrama-subtitles/scripts
uv run mypy .agents/skills/avatar-audio-conform/scripts
uv run python -m compileall -q .agents/scripts .agents/skills tests
git diff --check
```

Before initial staging, pass a prospective repository-relative JSON file list
with `--inventory` to both validators. Do not count environments, caches or
private production data as portable files.

## Runtime Smoke Tests

With Node, Chrome, FFmpeg/ffprobe and the pinned HyperFrames runtime available:

```bash
SHOWCASE_BROWSER_SMOKE=1 STUDIO_SMOKE=1 DELIVERABLES_MEDIA_SMOKE=1 \
  uv run python -m unittest discover -s tests -v
```

Browser tests need Node-resolvable Playwright. Renderer setup may require
network access; a missing runtime is a skip or failure, never a pass.
The tests create temporary synthetic media, not paid provider generations.
Legacy-named tests protect shared runtime behavior and do not select those
creative workflows.

The PCM splitter tests include mono/stereo frame preservation and failure
paths. To exercise it with actual approved narration, supply a PCM WAV and
explicit frame-aligned split points. Its success proves sample preservation,
not naturalness, audibility, consent or creative approval.

## Skill Evaluations

The reproducible scenarios are in
[ai-live-avatar/evals/evals.json](../.agents/skills/ai-live-avatar/evals/evals.json).
They exercise claim-safe Taglish dialogue and voice prompting, a measured
audio shortfall, and uncertain OmniHuman submission recovery.

Run each prompt with the relevant skills and as a no-skill baseline, without
provider calls. Grade against the stated expectations with quoted evidence.
Keep run outputs, grading, benchmark and reviewer feedback outside the public
toolkit unless separately approved for release. These are small behavioral
checks, not a statistical benchmark or generated-media quality evaluation.

## Release Boundaries

The repository includes continuous integration for offline/runtime regression
checks. Runtime tests cannot establish:

- Current provider access, limits, prices or live API compatibility.
- Voice/likeness authorization for a future production.
- Naturalness, pronunciation, lip-sync, gesture quality or keying over time.
- Actual customer-media creative approval or platform readiness.
- Real-time streaming latency or interactivity.

Before delivering a production, verify live capabilities, make only authorized
requests, inspect the actual media and final cut, and record current decisions.
Publishing remains separately authorized.
