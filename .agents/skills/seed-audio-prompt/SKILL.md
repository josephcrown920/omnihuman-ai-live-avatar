---
name: seed-audio-prompt
description: Write Seed Audio 1.0 voice and soundscape prompts. Use for avatar speech, auditions and consistent-voice continuations, not exact-duration guarantees or media submission.
---

# Seed Audio Prompt

Return a prompt and ordered reference bindings. The caller owns generation,
review and approval. Preserve exact approved dialogue, language and exclusions.
This avatar-focused adaptation retains T2A and reference-audio prompting;
other model modes require their current documented contract.

## Voice Identity

For text-only T2A, design a voice only within authorized scope. Describe the
requested timbre and delivery without celebrity imitation. For reference-audio
mode, use the original approved synthetic or consented voice anchor in every
request independently. Do not progressively clone each newly generated output:
that can accumulate identity and acoustic drift.

Separate timbre from current performance. The anchor's words, background
noise and emotional style are not the new script. Record its hash and intended
role. Do not assume permission for cross-language use or a new campaign from
an unrelated consent record.

The local production binding is `@Audio 1`; the prompting convention is
`@Audio1`, paired with `<<TGT_SPK1>>` for the first referenced voice. Explicitly
map them once. These are prompting conventions, not API fields.
For multiple voices preserve the ordered mapping without reassigning tags.

## Natural Livestream Speech

Use the supplied dialogue performance plan. A clean voice-only recipe is:

```text
Input reference: @Audio 1, labeled @Audio1, supplies only the approved original
voice timbre. The host is voiced by <<TGT_SPK1>>.

[One close, dry foreground voice in a quiet room. Clear consonants, natural
vocal body, controlled sibilants and plosives, consistent microphone distance
and stable level. No music, effects, hum, hiss or background voices.]

Speak to one viewer at ordinary volume in [confirmed language and register].
Use relaxed connected thought groups, small natural breaths and brief
meaningful pauses. Let questions land without waiting for imaginary replies.
[Current beat or tactic outside the spoken text.]

The host says: "[Exact approved words.]"

Speak only the quoted words. Finish the final word fully, leaving a brief
clean tail. Preserve natural dynamics without announcer projection, forced
laughter or repetitive upward inflections.
```

Fill placeholders before generation. Do not use reference syntax when no
anchor exists. Do not impose voice-only exclusions on a requested soundscape;
describe authorized ambience, score and effects chronologically outside speech.
High-quality-microphone language is a creative request, not a recording claim
or a guarantee. "No dead air" does not mean remove breaths or all pauses.

## Long Form And Limits

Snapshot guidance, to verify against the actual selected tool before use:
Seed Audio 1.0 prompts have a 3,000-character limit, generated audio is up to
about 120 seconds, and reference-audio mode allows up to three clips of up to
30 seconds and 10 MB each. Access and transport constraints may differ.
Reserve prompt space for delivery notes; do not truncate locked words to fit.

Generate an audition before extending an untested voice treatment. Divide
long narration at coherent topic boundaries, using the same original anchor.
Duration stated in a prompt is approximate. Measure outputs before claiming
that several passages total the requested runtime.

If short, propose a meaningful authorized extension. If long, propose a scoped
edit. No hidden speed, pitch, gain, denoising, silence-padding or word deletion.
Request MP3 where large WAV responses exceed verified transport size limits;
probe actual bytes because MIME labels and extensions can disagree.
Keep null subtitle outputs null, and obtain separate timing evidence when needed.

## Review Boundary

The caller probes format, channels and duration, fully decodes and hashes the
file, then listens for identity, exact words, pronunciation, accent, pace,
emotion, noise and the final word. ASR is supporting evidence and can be wrong;
it is not the authority for phonetics or proof of listening. An audio-analysis
model's summary is not a native listener's accent approval.

Return prompt, ordered bindings, section purpose, approximate timing, requested
settings and checks. Use mode-appropriate preflight: default is minimal,
strict or required rules need matching reports. Do not attach invented reviews.

## Sources

The [Seed Audio API reference](https://docs.byteplus.com/en/docs/byteplusvoice/seedaudio-01)
is a documentation pointer. Revalidate fields and access before submitting;
this skill does not certify live limits, price or language quality.
