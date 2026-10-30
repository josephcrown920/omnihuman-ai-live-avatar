# Capabilities And Evidence

These are implementation notes from an observed Ark MCP integration, recorded
2026-10-30. They are not a live capability response, provider SLA, universal
limit or creative quality guarantee. Revalidate the selected server, account,
model and operation before every newly prepared request. No credentials,
production IDs, media, customer names or private links are included.

## OmniHuman Snapshot

The observed create shape was:

```json
{
  "input": {
    "image": "<current supported media locator>",
    "audio": "<current supported media locator>",
    "prompt": "<motion direction>",
    "watermark": false
  }
}
```

This is illustrative, not a runnable request. Image/audio locators were HTTPS
or server-managed media artifacts when supported. Resolve the current tool's
upload and artifact contract; do not assume all transports accept these forms.

Observed input checks:

| Input | Observed constraint |
| --- | --- |
| Image | Under 30 MB, each dimension 300-6000 px |
| Image ratio | Width/height 0.4-2.5 |
| Audio | WAV/MP3, under 15 MB, 4-300 seconds |
| Motion prompt | At most 2,000 characters |
| Video length | Follows actual driving audio |

No output resolution, aspect, separate duration, native Draft or promotion
selector was established. The UI/export canvas does not alter the provider
source resolution. Motion prompting used English; do not infer a universal
spoken-language guarantee from that.

Polling used a provider task ID through `omnihuman_get_task`; available
persistence flags depend on the current server. Save outputs promptly:
temporary output links were short-lived, approximately one hour in that
integration. Never store signed URLs as durable identity.

## Seed Audio Snapshot

Model `seed-audio-1.0`; text/reference-audio modes were used.
Observed limits were 3,000 prompt characters, up to approximately 120 seconds
per generation, and up to three audio references of at most 30 seconds and
10 MB each. Check current access and tool schema.

Requested duration was not reliably exact. Some long WAV responses exceeded
the transport's decoded-size limit; MP3 avoided that specific failure.
Some MP3 bytes were mislabeled as WAV, so probe the bytes rather than trusting
the MIME label. Requested subtitle fields sometimes returned null.
These are observed failure modes, not guarantees about every server version.

Use the original approved anchor for each continuation. A new output can
drift even when the anchor and words are identical. Audition and listen.
Local labels `@Audio 1`, prompt-guide `@Audio1` and `<<TGT_SPK1>>` are distinct
representations of the same ordered binding, not interchangeable API fields.

Official documentation pointer:
[Seed Audio API](https://docs.byteplus.com/en/docs/byteplusvoice/seedaudio-01).
The public REST field names may differ from MCP wrappers.

## Seedream

Use current selected model capabilities for reference counts, sizes, image
dimensions, batch/layer support and output parameters.
The [API tutorial](https://docs.byteplus.com/en/docs/ModelArk/1824121) and
[prompt guide](https://docs.byteplus.com/en/docs/ModelArk/1829186) are starting
points. This toolkit does not claim that the current server exposes every
feature described by a model-family guide.

## Ark Job Lifetime

Long-running MCP work may expose both an Ark job handle and a provider task
ID. Persist both immediately and label them. In the observed stdio setup,
job handles were process-local; restarting the process lost them while known
provider task IDs could still be polled.

Never interpret a missing handle as permission to submit another paid task.
Preserve `submission_unknown` when acceptance cannot be resolved. Download
retries, polling retries and generation replacements are different operations.

## Studio Runtime

The imported production core pins HyperFrames 0.8.141. Python dependencies
remain locked by `uv.lock`. Node/npm, Chrome, FFmpeg/ffprobe and the configured
renderer/browser tooling are external prerequisites. The first render may
need network access to the pinned package and assets.

Optional upstream helper scripts may mention other package installation
routes. This repository supports the pinned Studio wrapper, not unreviewed
`@latest` helper upgrades. Provision external runtimes deliberately.
