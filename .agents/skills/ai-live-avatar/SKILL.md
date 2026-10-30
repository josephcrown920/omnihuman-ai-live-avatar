---
name: ai-live-avatar
description: Produce prerecorded livestream-style avatars with Seedream, Seed Audio and OmniHuman in Studio. Use for AI presenter production or revisions, not real-time interactive streaming infrastructure.
---

# AI Live Avatar

Orchestrate the leaf skills below; do not turn a prompt-only request into a
generation. Read [avatar production](../../contracts/avatar-production.md)
before production actions, and the relevant shared contract at each stage.

## Intake

Preserve confirmed choices across turns. Ask only for material gaps:

- Deliverable purpose, audience, spoken language, register and code-switching.
- Original fictional adult or authorized real presenter; voice ownership and
  consent are separate from permission to use a photograph.
- Appearance, wardrobe, pose, framing, aspect, background and foreground.
- Script or permitted writing scope; verified claims and prohibited content.
- Target duration, whether exact timing matters, intended segments and ending.
- Green-screen compositing intent, retained table/props, captions and disclosure.
- Approval mode and review depth, independently.

Use [the brief template](../../../examples/avatar-brief.md) as a checklist, not
as an approved production. Do not assume a market, gender, skin tone, costume,
brand, 9:16 aspect or green screen from another project.
Explain that this workflow produces prerecorded media. A real-time chatbot,
streaming transport, platform automation or live audience integration needs
separate scope and engineering.

## Production Sequence

1. Record creative intent in `projects/<id>/project.md`. Initialize Studio
   using explicit approved delivery settings. A root project is sufficient
   unless connected units are requested. Never create `showcase.json`.
2. Use `live-avatar-dialogue` to write or preserve the script and a compact
   performance plan. Keep product facts separate from delivery direction.
3. Use `seedream-avatar-portrait`, then `seedream-prompt` for the portrait.
   Obtain a visual decision before binding it to video. An edited still is a
   new candidate; liking an earlier version does not approve the edit.
4. Use `seed-audio-prompt` for an original or authorized voice anchor and a
   short audition. Review actual speech before extending the voice treatment.
   Reuse the same original anchor independently in subsequent calls.
5. Generate approved script sections within verified provider limits. Measure
   actual results. If short, disclose the shortfall and obtain any needed
   writing/generation authorization. Do not silently rush, loop or pad speech.
6. Use `avatar-audio-conform` to assemble reviewed speech and prepare measured
   driving files. Review the entire narration and each join before video.
7. Use `omnihuman-prompt` to encode the approved visual performance, not to
   rewrite speech. Use `ark-mcp` only after live capability checks and durable
   registration. Preserve job handles and provider IDs separately.
8. Inspect complete output playback and audio. Approve only with evidence
   covering the actual take. Put each selected segment in its own Studio frame.
9. Use `editorial-review` and `sound-post` for the actual cut and listening.
   Run Studio check, render, inspect the render and record required locks.
   Sharing, Lark publication or platform delivery needs separate authorization.

## Stage Handoff

Maintain `handoff.md` with current stage, exact approved assets and hashes,
open issues, provider IDs, completed checks and the next authorized action.
Distinguish prepared, submitting, submission-unknown, acknowledged, terminal,
review, recommended and approved. An API success is not a creative decision.

During revisions identify which authority changes:
portrait, script, anchor, delivery, audio edit, motion or assembly. Preserve all
other locks. "Extend the audio" does not authorize another video call.
An image replacement invalidates dependent video readiness; it does not erase
prior takes. A stopped client may leave a paid task running: reconcile first.

## Output

Deliver the selected portrait, exact prompts, voice/source lineage, measured
audio, individual video takes, managed Studio render and honest review status.
Retain these locally with request/decision history; never put customer media,
voice references, private links or signed URLs into the toolkit repository.
