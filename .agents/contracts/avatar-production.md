# Avatar Production Contract

This is the active creative route for this repository. Retained cinema
contracts preserve runtime APIs, schemas and historical hashes; their
Seedance, film and micro-drama defaults do not select this workflow.

## Authority And Scope

The output is prerecorded livestream-style presenter media. Real-time
conversations, streaming infrastructure, comment ingestion, checkout, platform
automation and external publishing are separate work.

Use `ai-live-avatar` to orchestrate; leaf skills return bounded text or files.
No default market, language, ethnicity, gender, appearance, brand, costume,
aspect, duration or scene formula is inherited from examples. Ask about
material missing requirements and preserve confirmed choices.

Rights and consent for image, voice and intended use are separate prerequisites.
Use original fictional adults or properly authorized inputs. Never bypass
moderation or assume one provider's identity registration is portable to
another. A fictional product brand does not authorize fabricated factual
claims. Honor platform and legal disclosure requirements.

## Modes

Read `approval_mode` and `review_mode` independently from `project.md` and any
effective unit brief. For new work, absent fields mean `approve_for_me` and
`default`; write explicit modes at initialization. Invalid values fail closed.

Default means minimal inline preflight and output sanity, with one image unless
another count is requested. Strict means applicable full review. Required
rules always need truthful matching evidence. Supplied stale/failing reports
block in both modes. Agent selection requires actual inspection under
`approve_for_me`; `ask_for_approval` needs the user's explicit decision.
Neither permits fabricated listening, consent or user approval.

Do not invent a monetary ceiling, budget prerequisite or retake cap. Preserve
provider limits, explicit scope and holds, rights and duplicate-task protection.
Record estimates separately from confirmed charges, with unknowns left unknown.

## Durable Layout

```text
projects/<id>/
  project.md
  handoff.md
  elements/<presenter>/
  library/voice/
  scenes/scene-01/<shot-id>/
  requests/
  reviews/
  decisions/
  task_ids.json
  studio/
```

Use lowercase kebab-case project/element IDs, two-digit scene IDs and
three-digit shot numbers in steps of ten, such as `s01_sh010`.
Every shot contains its manifest, immutable prompt versions and output takes.
Use the existing manifest/decision schemas and writer APIs rather than
hand-writing approval fields. See [version boundaries](production-versions.md).

Without `production.json`, use root Studio and request v2/decision v1.
Manifest-backed work uses validated unit contexts and request v3/decision v2.
Use `format: custom` and an existing compatible custom unit profile rather
than inventing an unsupported avatar enum. Multiple units require explicit
selection. Invalid manifests never fall back to legacy discovery. Do not
automatically migrate projects or change schema IDs and renderer namespaces.

## Stages

1. Brief and performance: record purpose, script authority, claims, language,
   visual requirements, measured-duration goal, output and independent modes.
   Write a scene `## Performance plan` with objectives, line-bound beats and
   critical delivery criteria. The avatar-specific dialogue skill supplies
   this plan; do not install absent cinema specialists.
2. Canon: inspect and select the actual portrait and voice anchor before
   dependent generation. Separate identity, wardrobe and delivery.
3. Audition: test an unproven voice treatment, then listen and select.
   Reuse the same original approved anchor independently in every section.
4. Audio: synthesize authorized text, measure results, assemble within approved
   edit scope, prepare driving inputs and listen before video.
5. Video: bind the selected portrait and actual driving file, freeze motion
   prompt, verify capabilities and submit once through the durable lifecycle.
6. Take review: inspect full playback, audio and joins. Record technical and
   perceptual evidence separately. Success sets `review`, not `approved`.
7. Assembly: retain each segment in its own Studio frame. Reconcile manual
   order and retiming explicitly. Check, render, inspect and lock exact output.

The shared stage IDs are retained. A static avatar can record a reason to skip
`storyboard-visual-plan`; separate audio preparation is not skipped when it
actually occurs. Machine stage completion does not certify creative quality.

## Capability And Request Binding

Before each new operation, inspect current live tool capabilities and record
model identity, source, verification time, operations, supported parameters,
reference roles and limits using `capability-evidence.schema.json`.
Static notes in [capabilities](../../docs/CAPABILITIES.md) cannot substitute.
Resolve local media to currently usable provider inputs at the transport
boundary; never persist signed URLs as request identity.

For the observed OmniHuman shape, map ordered local `reference_image` /
`@Image 1` to `input.image`, and `reference_audio` / `@Audio 1` to `input.audio`.
Both require selected-file hashes and real approval evidence.
The immutable prompt file maps to `input.prompt`; supported nonmedia fields
belong in effective parameters. An adapter must verify that the transmitted
prompt and uploaded bytes match the registered request. The Python core
prepares and validates records; it does not call OmniHuman automatically.

Never copy unsupported Seedance fields into OmniHuman. No native Draft or
promotion support was established for the observed operation. Keep output
quality and Studio export target separate. A short technical avatar probe,
when useful, is an additional authorized request, not a free Draft mode.

## Submit And Recover

Use `prepare_request.py --write --register` with capability evidence and any
required matching review. It freezes and registers the request before calls.
Use `operation_store.transition_operation` for the exact registered operation:

```text
prepared -> submitting -> acknowledged -> terminal
                       -> submission_unknown -> acknowledged/terminal
```

Set `submitting` before sending. Persist Ark job handle immediately and
provider task ID when available in separate receipt fields. Poll those
existing identifiers; do not call create again on a polling timeout.
Job handles may be tied to an MCP process; provider IDs may survive a restart.
Keep the process alive for handle-only work when necessary.

If submission acceptance is unknown, preserve that state and investigate.
Explicit replacement authorization must acknowledge possible duplication and
create a new version; it never erases the unknown original.
A prepared but unsubmitted request may close as cancelled-before-submission,
then be prepared under a new version. Never mutate registered identity or
`extensions` to add mutable receipts. Use a separate receipt and the supported
registry writer for mutable status/usage.

Use `.tasks[]` in the registry. `read_registry` returns a revision-bound
snapshot; `replace_registry` rejects stale writes. Re-read on conflicts.
Never publish raw transport dumps, credentials, base64 voice samples or
signed output URLs. Save completed artifacts promptly, probe, fully decode,
hash and bind their exact bytes. Retrying an artifact download is not a new
generation.

## Evidence And Delivery

Technical checks: format, bytes, streams, dimensions, sample/frame counts,
duration, hashes, full decode and exact audio split/rejoin.
Perceptual checks: portrait identity/anatomy, natural skin, speech identity,
words, phonetics, accent, pacing, emotion, lip-sync, hands, repeated gestures,
green edges, visual/audio joins and ending.

ASR, model summaries, quiet-interval detection and contact sheets support
review but do not establish full listening or temporal playback. Record
reviewer, method, timestamp ranges, findings and limitations. Missing required
perception leaves the relevant approval unresolved.

Use [Studio commands and gates](production-policy.md). Preserve its pinned
renderer and privacy environment; no global installs or automatic upgrades.
`sync` appends and preserves manual edits; `place` rejects duration mismatches
outside its tolerance. Do not rebuild over the editor.

Only managed `studio_project.py render` output satisfies final video delivery
provenance. `looks` is a review encode, not final-master certification.
Measure actual output fps and dimensions rather than repeating project
defaults. Use named delivery IDs where configured, explicit render bindings,
and current final decisions. A synthetic smoke render never approves a user's
production. Publishing requires separate authorization.
