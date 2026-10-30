# OmniHuman AI Live Avatar

Agent skills and a local production toolkit for **prerecorded livestream-style
presenters**: Seedream portraits, Seed Audio 1.0 narration, OmniHuman animation,
and HyperFrames Studio review and assembly.

This is not a real-time voice chatbot, streaming server or autonomous selling
system. It contains no production media, voice samples, credentials or private
customer links. Generation runs through a separately configured provider.

## Workflow

Brief and facts -> portrait and voice approval -> audition -> full narration
and measured audio -> OmniHuman segments -> take review -> Studio assembly ->
inspected render.

The skills emphasize natural conversational delivery, consistent voice,
single-frame presenter references, foreground-safe green screens, exact audio
measurement, durable task recovery and honest review evidence.
Language, appearance, wardrobe, market and duration are project choices, not
defaults inherited from a previous production.

## Start Here

Requirements: Python 3.11+, `uv`, Node/npm, Chrome, FFmpeg/ffprobe, an agent
that reads local skills, and configured Ark MCP access to the requested
models. POSIX locking is used by the production core; Windows is not tested.

```bash
git clone https://github.com/byteplus-sa/omnihuman-ai-live-avatar.git
cd omnihuman-ai-live-avatar
uv sync --locked
uv run python .agents/scripts/validate_workspace.py --offline
uv run python .agents/scripts/runtime_resources.py
```

Load [AGENTS.md](AGENTS.md), then ask your agent:

> Use ai-live-avatar to prepare a prerecorded product-guide presenter.
> Ask me for the language, approved product facts, presenter requirements
> and delivery format before generating media.

The agent uses [the brief template](examples/avatar-brief.md) and stores private
production state under ignored `projects/<id>/`. Skills are canonical in
`.agents/skills`; `.trae/skills` and `.claude/skills` are relative aliases.
No global skill installation is required.

## Documentation

| Guide | Read It For |
| --- | --- |
| [Workspace rules](AGENTS.md) | Agent routing, approval boundaries and safe maintenance. |
| [Production brief](examples/avatar-brief.md) | Required creative choices, rights, product facts and delivery requirements. |
| [Avatar production contract](.agents/contracts/avatar-production.md) | The complete production lifecycle, input bindings and task recovery. |
| [Capability notes](docs/CAPABILITIES.md) | Observed model limits and capabilities to verify before submission. |
| [Verification and troubleshooting](docs/VERIFICATION.md) | Tests, runtime prerequisites and validation failure recovery. |
| [Provenance and maintenance](docs/PROVENANCE.md) | Imported code, compatibility boundaries and catalog updates. |
| [Third-party notices](THIRD_PARTY_NOTICES.md) | Licensing and redistribution boundaries. |

## Studio Commands

Once the project brief and approved delivery choices exist, initialize and
maintain the project through the pinned wrapper. These paths are examples:

```bash
uv run python .agents/scripts/studio_project.py init projects/example --aspect 9:16 --resolution 1080p
uv run python .agents/scripts/studio_project.py sync projects/example
uv run python .agents/scripts/studio_project.py hf projects/example preview --no-open --json
uv run python .agents/scripts/studio_project.py check projects/example
```

After manifests, selected takes and required decisions are in place:

```bash
uv run python .agents/scripts/studio_project.py place projects/example s01_sh010 s01_sh010_t01_v01.mp4
uv run python .agents/scripts/studio_project.py render projects/example --name review-v01 --quality looks
```

`looks` is a review encode. Final delivery needs appropriate render quality,
actual output inspection and current locks. Keep each segment as its own
Studio frame. Do not replace the timeline with a preassembled master or
overwrite manual edits. Manifest-backed units use `--unit`; see
[production policy](.agents/contracts/production-policy.md) for exact syntax.

The core validates and records generation operations; it does **not** submit
OmniHuman automatically. The agent resolves current provider tool schemas,
registers the frozen request, submits once and records both job and provider
IDs. See [the avatar contract](.agents/contracts/avatar-production.md).

## Avatar Skills

| Skill | Purpose |
| --- | --- |
| **ai-live-avatar** | Orchestrate the complete avatar production and scoped revisions. |
| **live-avatar-dialogue** | Write natural, claim-safe speech and line-bound performance beats. |
| **seedream-avatar-portrait** | Design single-frame portraits, natural-skin repairs and keyable composition. |
| **seedream-prompt** | Package Seedream generation and bounded image-edit prompts. |
| **seed-audio-prompt** | Direct Seed Audio auditions, voice identity and coherent long-form speech. |
| **omnihuman-prompt** | Direct compatible presenter motion and map approved image/audio inputs. |
| **avatar-audio-conform** | Preserve reviewed recordings and create sample-exact PCM driving splits. |

## Studio And Supporting Skills

| Skill | Purpose |
| --- | --- |
| **ark-mcp** | Provider tools, media persistence and supported inspection capabilities. |
| **ffmpeg** | Media probing, conversion and authorized processing. |
| **html-graphic-render** | Exact static text, cards and overlays from deterministic HTML. |
| **prompt-review** | Strict, explicitly requested or required-rule prompt review. |
| **editorial-review** | Evidence-based review of the actual cut. |
| **sound-post** | Cue sheets, mixing intent and listening evidence. |
| **subtitle-sidecars** | SRT/WebVTT from locked words and measured timing. |
| **hyperframes** | Avatar-aware entry point to the pinned Studio workflow. |
| **hyperframes-core** | Composition structure, timing and deterministic playback. |
| **hyperframes-cli** | CLI operations through the pinned privacy-safe wrapper. |
| **hyperframes-studio** | Human collaboration, timeline conventions and review. |
| **hyperframes-audio** | Mixing and effects for audio already placed in Studio. |
| **hyperframes-animation** | Deterministic animation for authorized post graphics. |
| **hyperframes-creative** | Composition, typography and approved visual treatment. |
| **hyperframes-keyframes** | Seek-safe movement and reframing in post. |
| **hyperframes-registry** | Discover and integrate approved composition components. |

## Safety And Limitations

- Use original or authorized likeness and voice inputs. Consent is scoped.
- Do not invent product claims, prices, stock, sales or live audience replies.
- Read approval and review modes independently. API success is not approval.
- Reuse the original voice anchor; never silently chain-clone later outputs.
- Generated duration is approximate. Preserve approved speech; no hidden
  stretching, padding, denoising or word deletion to satisfy a runtime.
- No OmniHuman native Draft/promotion or output selectors are assumed.
- ASR, hashes, silence detection and frame samples do not prove naturalness,
  pronunciation, lip-sync, temporal continuity or human listening.
- Never retry an ambiguous paid submission blindly. Recover existing IDs.
- Generation does not authorize publication or global configuration changes.

The [capability notes](docs/CAPABILITIES.md) are dated observations, not live
API evidence. No paid generation is part of the default test suite.

## Maintenance

See [verification](docs/VERIFICATION.md) and [provenance](docs/PROVENANCE.md).
The Studio runtime, schemas and regression tests come from Seed Cinema Studio.
Some legacy-named helper directories and cinema profiles remain for dependency
and hash compatibility; they are not exposed creative workflows.

Source revisions and hashes are recorded in
[source-runtime.json](.agents/catalog/source-runtime.json); current skill
integrity is in `.agents/catalog/integrity.json`. Keep these distinct: an
upstream hash is provenance, not proof that an adapted local file is unchanged.

No new blanket license is asserted. Preserve bundled third-party notices and
review [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) before redistribution.
