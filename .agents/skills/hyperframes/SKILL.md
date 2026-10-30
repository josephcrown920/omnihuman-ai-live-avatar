---
name: hyperframes
description: Orchestrate avatar production through ai-live-avatar and existing HyperFrames edits through local domains. Use for avatar creation, composition, inspection or rendering without workflow installation.
---

# HyperFrames Avatar Entry

Follow the [routing contract](../../contracts/routing.md) before retained
upstream references. Those references are compatibility material, not permission
to start a different workflow or install skills.

## Route Once

| Intent | Route |
| --- | --- |
| New avatar or talking-presenter production | `ai-live-avatar` owns the lifecycle |
| Isolated avatar dialogue, portrait, motion prompt or audio conform | The corresponding local leaf named in the routing contract |
| Existing Studio edit, inspection, preview or render | Perform only that operation with the domains below |
| Question, hold, or idea without an edit request | Answer without modifying the project |
| Other fresh video formats | Report the workspace boundary; do not invent or install a workflow |

Read the selected local skill before acting. `project.md` remains the canonical
brief. Do not run the retained upstream intent interview or write a second
editable `BRIEF.md`, including for `flow: companion`.

Without `production.json`, preserve the root Studio layout. With a validated
manifest, select the unit explicitly and use
`studio_project.py COMMAND PROJECT --unit ID`. Unit Studio lives under
`units/<unit>/studio/`; generated `BRIEF.md` adapters are hash-bound.
Reconcile modified adapters and manual timelines explicitly. Invalid manifests
fail closed. Candidate validation never activates or migrates a production.

## Local Domains

| Need | Skill |
| --- | --- |
| Structure, timing, tracks, trims, determinism | `hyperframes-core` |
| Animation, transitions, runtime adapters | `hyperframes-animation` |
| Reframing, zooms and seek-safe camera moves | `hyperframes-keyframes` |
| Typography, palette and layout | `hyperframes-creative` |
| Mixing placed audio and automation | `hyperframes-audio` |
| CLI, preview, check and render | `hyperframes-cli` |
| Named visual components and effects | `hyperframes-registry` |
| Collaborative editing and safe zones | `hyperframes-studio` |

Read `hyperframes-core` before authoring HTML. For combined edits load each
relevant domain, with track layout owned by core and placed-track sound owned
by audio. Domains do not own avatar generation or end-to-end delivery.
Source media through the avatar owner and `ark-mcp`; preprocess with `ffmpeg`.
The upstream media sourcing workflow is not installed.

## Execution And Delivery

Run the pinned CLI through `uv run python .agents/scripts/studio_project.py`
or the privacy environment in the
[production policy](../../contracts/production-policy.md). Never run skill
installation, automatic upgrades or unrequested account/telemetry commands.
Publishing, cloud upload, desktop handoff and account changes need explicit
authorization.

Use `studio_project.py hf --unit ID PROJECT preview --no-open --json` for a
selected unit preview. Forwarding commands put scope before `PROJECT`.
Use `studio_project.py render PROJECT --unit ID` for delivery render records.
Do not add a preview step to a request that asks only for an existing render.

`editorial.py export/check/reconcile` snapshots supported edits without applying
order. `sync` must not rebuild over manual edits. Named delivery uses
`deliverables.py` with an explicit render record and its own hash-bound lock.
Only `cut_id: main` is supported. Technical success does not establish portrait,
speech, lip-sync, listening or creative acceptance.
