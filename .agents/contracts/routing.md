# Avatar Tool And Skill Routing

## Workspace Scope

Apply this contract before retained cinema or upstream HyperFrames guidance.
New production is an avatar or talking-presenter workflow, not a film,
micro-drama, ad, music video or generic animation intake. A specific edit,
inspection or render stays that operation. Questions do not authorize changes.

| Intent | Local owner |
| --- | --- |
| End-to-end avatar production | `ai-live-avatar` |
| Spoken script, language, register and delivery | `live-avatar-dialogue` |
| Avatar portrait composition and identity reference | `seedream-avatar-portrait` |
| Seedream image prompt | `seedream-prompt` |
| Speech and audio prompt | `seed-audio-prompt` |
| OmniHuman motion/performance prompt | `omnihuman-prompt` |
| Approved speech preparation and audio conform | `avatar-audio-conform` |
| Strict prompt review, explicit QA or required rules | `prompt-review` |
| Actual cut review | `editorial-review` |
| Cue sheets, mix intent and listening evidence | `sound-post` |
| Locked-text SRT/WebVTT from measured timing | `subtitle-sidecars` |
| Exact static copy, cards and transparent overlays | `html-graphic-render` |
| Media processing | `ffmpeg` |
| Composition, edit, inspection or render | `hyperframes` and its local domains |

Read the [avatar production contract](avatar-production.md) for the
avatar-specific lifecycle. Do not infer provider capabilities from a skill name
or a retained cinema profile. Do not load or install omitted workflows.

## Shared Runtime Compatibility

Retain [production brief](production-brief.md),
[production profiles](../catalog/production-profiles.json),
[version boundaries](production-versions.md) and
[production policy](production-policy.md) for shared runtime settings, hashes,
authorization, registration and Studio gates. Cinema-only examples and named
specialists in those retained documents are historical compatibility context,
not installed avatar routes. This overlay selects the local owners above; it
does not silently change schemas, historical hashes or approval decisions.

`project.md` is the canonical shared brief. A validated `production.json`
selects explicit unit briefs and scenes. Without a manifest retain root
`studio/`. For unit operations use
`studio_project.py COMMAND PROJECT --unit ID`; multiple units require explicit
selection except aggregate status and shared canon operations. Invalid
manifests fail closed. Candidate validation is read-only and does not authorize
activation or migration.

Forwarding commands are exceptions: use
`studio_project.py hf --unit ID PROJECT preview --no-open --json` and
`studio_project.py record-render --unit ID PROJECT FILE ...`.
Put scope before the project so it is not forwarded as a renderer argument.

Unit `BRIEF.md` is a generated, hash-bound adapter, never a second editable
brief. Reconcile modified adapters and manual Studio edits explicitly. Retained
upstream interview, installation and workflow-catalog instructions do not
override these boundaries.

Legacy canvas, board and subtitle code remains solely for shared imports,
historical records and runtime coverage. Their skill entrypoints are not
installed. New projects use Studio. Board artifacts never become avatar
portrait references. See [compatibility rule ownership](runtime-compatibility.md).

## Capabilities And Transport

Resolve the actual live tool schema and model binding before selecting a
provider operation, resolution, duration, reference role or optional flag.
OmniHuman is not Seedance: never copy Seedance Draft flags, promotion fields,
parameter limits or Advanced Creation Rights asset syntax into OmniHuman
without explicit verified support. The retained Seedance contracts apply only
to an explicitly selected, supported Seedance operation, not as avatar defaults.

Use `ark-mcp` for available in-agent media operations, artifact persistence and
inspection. Its bundled documentation does not by itself prove that the running
server exposes OmniHuman. If the required operation is absent, report the
capability gap; use a documented equivalent transport only when it supports the
same authorized request contract. Never substitute models silently.

Use available Ark CLI skills and current help for administration and equivalent
transport. Direct HTTP is only for an explicitly requested documented route.
Record the actual transport. Resolve credentials from runtime configuration;
never serialize credentials or signed URLs in reusable files, logs or reports.

Persist every prepared operation through `prepare_request.py --register` before
submission. Long-running supported MCP work uses `ark_job_submit`; preserve both
job and provider IDs. After an ambiguous timeout reconcile the existing
operation, never submit again through a different transport. Provider success
means `review`, not `approved`.

## Review And Delivery

Read `review_mode` independently of `approval_mode`. Default uses minimal inline
preflight and final-output sanity unless required rules apply. Strict and
explicit required checks use truthful request-bound reports. Stale or failing
supplied reports block in either mode. Review only applicable model rules;
retained cinema rule IDs do not create automatic avatar shot-variety demands.

Use authorized identity and voice inputs, preserve locked words and language,
and inspect actual portrait fidelity, motion, pronunciation and lip-sync.
Transcripts and technical validation are not listening or creative approval.
Do not bake captions or exact layout into generated video; compose them in post.

Exact static graphics use one local HTML entrypoint with local CSS/SVG through
`html-graphic-render`, with its own deterministic provenance. Invented imagery
uses Seedream and normal generation evidence; hybrids retain both records.
The omitted upstream media sourcing skill is replaced by the local avatar
owner, `ark-mcp`, `ffmpeg` and the relevant HyperFrames domain.

Studio remains the editable and delivery authority. Run the pinned CLI through
`studio_project.py` or the production policy privacy environment. No global
skill installation, automatic upgrades, account actions, telemetry, publishing
or cloud uploads follow from selecting a route.

`editorial.py export/check/reconcile` captures supported edits without applying
order. `sync` does not rebuild manual timelines. Sidecars do not translate,
transcribe or burn captions. [Named deliveries](production-deliverables.md) use
explicit IDs and unit render records, never the newest proxy. Only `cut_id:
main` is supported. Unsupported edit coverage remains an explicit limitation.
