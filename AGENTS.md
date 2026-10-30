# OmniHuman AI Live Avatar

Produce prerecorded livestream-style avatars with Seedream images, Seed Audio
1.0 speech, OmniHuman animation and HyperFrames Studio assembly.
This is not a real-time conversational streaming service.

## Routing

Start with [ai-live-avatar](.agents/skills/ai-live-avatar/SKILL.md) for production.
Use independent leaf skills for dialogue, portrait, image, audio or motion
prompt requests without submitting media. Follow
[avatar production](.agents/contracts/avatar-production.md) and
[routing](.agents/contracts/routing.md) before retained cinema guidance.
Read only contracts relevant to the current stage.

- `live-avatar-dialogue`: exact words, claims, language and performance beats.
- `seedream-avatar-portrait`: single-frame identity and compositing requirements.
- `seedream-prompt`: image creation and bounded edit prompts.
- `seed-audio-prompt`: original/authorized voice, auditions and independent
  anchor reuse across passages.
- `omnihuman-prompt`: image/audio-driven motion direction and capability handoff.
- `avatar-audio-conform`: approved edits and sample-exact driving splits.
- `hyperframes`: Studio composition, editing, inspection and managed rendering.

## Invariants

Preserve confirmed choices. Ask about material missing requirements. Do not
inherit the examples' language, market, appearance or duration. Respect separate
rights and consent for likeness and voice. Do not fabricate audience activity,
product facts, pricing, discounts, stock, testimonials or approval.

Use `projects/<id>/` for durable private production state. It is gitignored.
Never copy production media, real client details, private links or one-run
results into reusable skills. Examples must be clearly fictional.

`project.md` owns intent. Initialize Studio and preserve its manual edits.
Without a manifest keep root Studio. With `production.json`, validate and select
the unit; invalid manifests fail closed. Generated unit `BRIEF.md` is not a
second editable brief. Keep schema IDs and historical hash algorithms.
New projects never create a legacy `showcase.json`.

Read `approval_mode: approve_for_me|ask_for_approval` independently of
`review_mode: default|strict`. Missing values use the first choice for new work;
invalid values fail. Default means minimal inline preflight, final sanity and
one image unless another count is requested. Required rules and supplied
reports remain binding. Provider success means review, not approval.

Freeze and register each request before submission. Persist job handles and
provider IDs separately. Reconcile unknown acceptance without duplicate calls.
No budget prerequisite or invented spending cap; report estimated and
confirmed costs separately. Scope, rights, provider limits and locks still apply.

Verify current tool capabilities. Do not invent OmniHuman resolution, duration,
aspect, native Draft or promotion parameters, or substitute Seedance silently.
Retained Seedance contracts do not apply to an OmniHuman operation.

Reuse the original approved voice anchor independently. Generation duration
is approximate; measure actual PCM. No hidden speed, pitch, gain, denoising,
word deletion or padding changes. Listen before approving speech and joins.
ASR, frame samples and technical checks do not certify accent, lip-sync,
naturalness or playback. Report unavailable checks explicitly.

For character performance, record `## Performance plan` in the scene using
the dialogue skill and carry relevant intent into audio and motion prompts.
A static camera is appropriate when approved; no forced coverage quota.
Portrait approval, audio approval, take selection and final approval are
separate decisions bound to the actual files and hashes.

Use the pinned Studio wrapper. Do not upgrade HyperFrames, install global
skills, send telemetry, authenticate accounts, publish or upload externally
without specific scope. Managed rendering is the final video authority.
Every segment stays a separate frame. Add exact text in post, not generated
video. Honor disclosure requirements.

## Maintenance

Edit skills only under `.agents/skills/`. `.trae/skills` and `.claude/skills`
are relative discovery aliases, not separate editable copies.
Runtime-only legacy directories exist for imports and regression coverage,
not for new canvas or cinema workflows. Do not remove them without refactoring
the dependencies and tests together.

Keep changes local to the request. Never overwrite others' work or commit/push
without authorization. Resolve secrets from runtime configuration; never log
or commit credentials, `.env`, signed URLs or raw media request payloads.

## Verification

```bash
uv sync --locked
uv run python .agents/scripts/validate_workspace.py --offline
uv run python .agents/scripts/runtime_resources.py
uv run python -m unittest discover -s tests
uv run ruff check .agents/scripts tests .agents/skills/avatar-audio-conform/scripts
uv run mypy .agents/scripts .agents/skills/scene-board-sheet/scripts
uv run mypy .agents/skills/avatar-audio-conform/scripts
uv run mypy .agents/skills/subtitle-sidecars/scripts
uv run mypy .agents/skills/microdrama-subtitles/scripts
uv run python -m compileall -q .agents/scripts .agents/skills tests
git diff --check
```

Use `--inventory <prospective-files.json>` before the first commit rather than
staging to satisfy validation. See [verification](docs/VERIFICATION.md) for
gated browser/media checks. Report pass, fail, skipped or unavailable honestly.
