---
name: omnihuman-prompt
description: Write audio-driven OmniHuman presenter motion prompts and input handoffs. Use for talking-avatar animation or motion repairs, not speech synthesis, Seedance or task submission.
---

# OmniHuman Prompt

OmniHuman animates the selected image to a driving recording. Return motion
direction and an explicit image/audio mapping; the caller submits and reviews.
Do not treat a prompt as a mechanism to fix wrong speech or noisy audio.

## Required Inputs

Read the approved single-frame portrait, approved driving audio, measured
duration, performance plan, desired gesture range and preservation constraints.
For prompt-only work without files, return a clearly labeled draft and list
unresolved inputs; never invent approval, measured duration or hashes.

Image controls identity, clothing, pose and set. Audio controls spoken words,
voice and timing. Prompt controls compatible motion intent only.
The local `@Image 1` and `@Audio 1` labels track references; map them to the
actual tool's `image` and `audio` inputs at execution. Do not assume OmniHuman
parses Seedance-style reference syntax or accepts `asset://` references.
The shared validator requires these labels inside the frozen prompt as well
as the handoff. Keep the complete labeled prompt unchanged at submission;
labels document the mapping, while the tool fields provide the actual media.

## Motion Direction

Describe a natural seated or standing address aligned with the approved
performance. Use small purposeful gestures, subtle head movement, ordinary
blinks and changes of expression that fit the voice. Preserve the portrait's
anatomy, wardrobe, background and retained foreground.

Keep hand motion within the available frame. Avoid new props, touching
invisible products, dramatic torso leans, repeated large waves or fake
responses to viewers unless explicitly part of approved content.
For a locked-camera avatar, state stable framing, no cuts and unchanged set.
Do not force cinematic coverage or a camera-move quota onto a talking head.

Hypothetical motion prompt:

```text
Input mapping: @Image 1 is the supplied presenter image. @Audio 1 is the
supplied driving recording; follow its speech and timing.
The presenter addresses one viewer naturally, following the supplied speech.
Remain comfortably upright with relaxed shoulders, subtle head movements,
ordinary blinks and responsive but restrained facial expression. Make small
open-hand explanatory gestures within the frame, returning the hands to the
table between ideas. Keep the face, wardrobe, body proportions, empty table
and plain background consistent. The camera remains fixed with no cuts or
zoom. Do not introduce objects, text or other people.
```

Adapt this to the image: do not mention a table or visible hands when absent.
Do not paste the transcript into a motion prompt to change the audio.

## Capability Handoff

Consult [the capability notes](../../../docs/CAPABILITIES.md). They are a dated
snapshot, not submission evidence. The observed request shape used an `input`
object containing `image`, `audio`, optional `prompt` and `watermark`.
The caller must verify the current tool schema, model identity, upload format
and limits before constructing a request.

No native Draft/promotion, aspect, output resolution or separate duration
selector was established for the observed OmniHuman operation. Never invent
`draft`, `draft_task_id`, `resolution`, `aspect_ratio` or `duration` fields.
Duration follows actual driving audio; the image supplies the composition.
Studio export resolution does not make the source a native higher-resolution
generation. Do not substitute Seedance to satisfy a Draft-first convention.

## Review And Recovery Handoff

Require timestamped actual playback/listening for lip-sync, pronunciation,
identity, hands, expression, repeated motion, start/end behavior and segment
joins. Technical decode, duration and contact sheets are useful but not
temporal approval. Review each segment and the assembled cut separately.

If a submitted job times out, recover its existing handle/provider ID before
considering any replacement. A lost job handle after an MCP restart does not
mean the provider task failed. The leaf never resubmits, promotes or marks a
take approved. Return the exact prompt, reference mapping, preservation list,
unresolved capabilities and take-review criteria.
