# Runtime Compatibility Rule Ownership

This extraction retains shared rule IDs, applicability, severity, summaries and
exceptions. The original cinema specialist entrypoints below are not installed.
This local contract owns their retained definitions; pinned upstream links are
provenance, not executable local routing or permission to install a workflow.
Avatar routing and live capability checks determine applicability. An explicitly
required rule still needs truthful matching evidence; no check is silently waived.

Shared schemas and production profiles remain byte-identical to the source.
Do not rename schema IDs or reinterpret historical hashes. Runtime-only canvas,
scene-board and subtitle directories deliberately have no SKILL.md. Their Python,
HTML, JavaScript, CSS and JSON resources remain dependencies of the shared APIs.

## shot.variety

Coverage and duration serve approved action, audience attention and readable response. Repeated framing, eye-level scenes, equal durations and sustained holds are valid; no angle, turn, standout-image or sequence quota applies.

Applies to: narrative_video. Severity: error.

- Exception: A single continuous take records its motivated hold or camera path and declared light instead of neighbor contrast.
- Exception: A shot plan derived from another skill's camera plan treats these checks as advisory.

Original owner: [.agents/skills/seedance-shot-design/SKILL.md](https://github.com/byteplus-sa/seed-cinema-studio/blob/8bb39984457b9423d099773f888dfb69fd37a453/.agents/skills/seedance-shot-design/SKILL.md).

## breakdown.schema

Template analysis contains the complete structured breakdown required by downstream stages.

Applies to: template_analysis. Severity: error.


Original owner: [.agents/skills/template-factory/SKILL.md](https://github.com/byteplus-sa/seed-cinema-studio/blob/8bb39984457b9423d099773f888dfb69fd37a453/.agents/skills/template-factory/SKILL.md).

## breakdown.timeline

Shot indices and timing form one finite, ordered, continuous source timeline.

Applies to: template_analysis. Severity: error.


Original owner: [.agents/skills/template-factory/SKILL.md](https://github.com/byteplus-sa/seed-cinema-studio/blob/8bb39984457b9423d099773f888dfb69fd37a453/.agents/skills/template-factory/SKILL.md).

## breakdown.element_references

Element identifiers are unique and their shot and keyframe references resolve.

Applies to: template_analysis. Severity: error.


Original owner: [.agents/skills/template-factory/SKILL.md](https://github.com/byteplus-sa/seed-cinema-studio/blob/8bb39984457b9423d099773f888dfb69fd37a453/.agents/skills/template-factory/SKILL.md).

## motion.source_current

Motion evidence is bound to the exact approved breakdown bytes.

Applies to: template_motion_review. Severity: error.


Original owner: [.agents/skills/template-factory/SKILL.md](https://github.com/byteplus-sa/seed-cinema-studio/blob/8bb39984457b9423d099773f888dfb69fd37a453/.agents/skills/template-factory/SKILL.md).

## motion.shot_alignment

Motion evidence covers each approved shot exactly once without changing its boundaries.

Applies to: template_motion_review. Severity: error.


Original owner: [.agents/skills/template-factory/SKILL.md](https://github.com/byteplus-sa/seed-cinema-studio/blob/8bb39984457b9423d099773f888dfb69fd37a453/.agents/skills/template-factory/SKILL.md).

## motion.evidence_complete

Motion observations, confidence, uncertainty, and directing language are complete.

Applies to: template_motion_review. Severity: error.


Original owner: [.agents/skills/template-factory/SKILL.md](https://github.com/byteplus-sa/seed-cinema-studio/blob/8bb39984457b9423d099773f888dfb69fd37a453/.agents/skills/template-factory/SKILL.md).

## swap.residual_original

An object swap identifies the original by observable descriptors and fully replaces it in every frame with only the target visible.

Applies to: editing. Severity: error.


Original owner: [.agents/skills/seedance-object-swap/SKILL.md](https://github.com/byteplus-sa/seed-cinema-studio/blob/8bb39984457b9423d099773f888dfb69fd37a453/.agents/skills/seedance-object-swap/SKILL.md).

## swap.timeline_inheritance

An object swap states the target count and inherits every appearance, motion, occlusion, exit, and timing of the original.

Applies to: editing. Severity: error.


Original owner: [.agents/skills/seedance-object-swap/SKILL.md](https://github.com/byteplus-sa/seed-cinema-studio/blob/8bb39984457b9423d099773f888dfb69fd37a453/.agents/skills/seedance-object-swap/SKILL.md).

## restyle.content_preserved

A restyle keeps the source subjects, layout, actions, camera, cuts and timing and changes only the rendering medium.

Applies to: editing. Severity: error.


Original owner: [.agents/skills/seedance-restyle/SKILL.md](https://github.com/byteplus-sa/seed-cinema-studio/blob/8bb39984457b9423d099773f888dfb69fd37a453/.agents/skills/seedance-restyle/SKILL.md).

## restyle.style_reference_only

A restyle style reference supplies only medium, palette, line, texture and light quality, never subjects or layout.

Applies to: editing. Severity: error.


Original owner: [.agents/skills/seedance-restyle/SKILL.md](https://github.com/byteplus-sa/seed-cinema-studio/blob/8bb39984457b9423d099773f888dfb69fd37a453/.agents/skills/seedance-restyle/SKILL.md).

## board.panel_plan_bound

Every scene board panel agrees with its shot plan row (size, angle, framing, move, lens intent, light), the panels of a shot sum to its duration, and a changed shot plan marks the board stale.

Applies to: stage_exit. Severity: error.

- Exception: A per-shot level override records its reason and may add panels beyond what the scene level derives.

Original owner: [.agents/skills/scene-board-sheet/SKILL.md](https://github.com/byteplus-sa/seed-cinema-studio/blob/8bb39984457b9423d099773f888dfb69fd37a453/.agents/skills/scene-board-sheet/SKILL.md).

## board.no_text_in_panels

Scene board panel prompts and images carry no text, labels, numbers or borders; annotation is drawn only in the derived sheet.

Applies to: static_image. Severity: error.


Original owner: [.agents/skills/seedream-storyboard/references/scene-board.md](https://github.com/byteplus-sa/seed-cinema-studio/blob/8bb39984457b9423d099773f888dfb69fd37a453/.agents/skills/seedream-storyboard/references/scene-board.md).

## board.animatic_review_only

A scene board sheet, overview, animatic, storyboard panel or board image is a planning artifact and never a generation reference. The request validator rejects such references by path for every model except Seedream (whose edit operation takes the panel as the image to edit), and scene_board.py check also matches them by hash.

Applies to: preflight, narrative_video. Severity: error.

- Exception: Blocking maps and other control diagrams follow references.control_only instead.
- Exception: Adopting an already submitted job is allowed, because the job exists and cannot be withdrawn.

Original owner: [.agents/skills/scene-board-sheet/SKILL.md](https://github.com/byteplus-sa/seed-cinema-studio/blob/8bb39984457b9423d099773f888dfb69fd37a453/.agents/skills/scene-board-sheet/SKILL.md).

## seedance.draft_promotion

A Seedance 2.5 draft is a draft-mode 480p request, and its final is promoted by draft_task_id carrying only output settings; prompt, references, duration, ratio and audio change only before the draft, and the final's audio is checked again.

Applies to: preflight. Severity: error.

- Exception: An operation without native Draft support records capability evidence and runs the final as a new reviewed request.
- Exception: An explicit user instruction to skip the draft.

Original owner: [.agents/skills/seedance-prompt-25/references/parameter-reference.md](https://github.com/byteplus-sa/seed-cinema-studio/blob/8bb39984457b9423d099773f888dfb69fd37a453/.agents/skills/seedance-prompt-25/references/parameter-reference.md).

## audio.native_route

An ambience-only, score-driven or speech-free clip is generated with generate_audio false (or keeps the provider master untouched) and gets its bed from Seed Audio in post; a negative audio line with native audio on is not the control.

Applies to: preflight, narrative_video. Severity: error.

- Exception: A recorded, user-requested native-audio exception for a named take.

Original owner: [.agents/skills/seedance-prompt-25/references/audio-performance-camera.md](https://github.com/byteplus-sa/seed-cinema-studio/blob/8bb39984457b9423d099773f888dfb69fd37a453/.agents/skills/seedance-prompt-25/references/audio-performance-camera.md).

## prompt.parameters_in_request

Duration, resolution, aspect ratio and audio switches are request parameters; the prompt carries no ratio, resolution or duration sentence.

Applies to: preflight, narrative_video, editing. Severity: error.

- Exception: A skill whose documented prompt structure includes a parameter line.

Original owner: [.agents/skills/seedance-prompt-25/SKILL.md](https://github.com/byteplus-sa/seed-cinema-studio/blob/8bb39984457b9423d099773f888dfb69fd37a453/.agents/skills/seedance-prompt-25/SKILL.md).

## prompt.exact_counts

Counted items, clones, crowds and repeated props carry an exact count, each item named by size or position and in open view from the first frame, with the count and positions restated at every stage.

Applies to: narrative_video, editing. Severity: error.


Original owner: [.agents/skills/seedance-prompt-25/references/scene-action.md](https://github.com/byteplus-sa/seed-cinema-studio/blob/8bb39984457b9423d099773f888dfb69fd37a453/.agents/skills/seedance-prompt-25/references/scene-action.md).

## prompt.hand_frame_side

Every hand or side cue names both the character's anatomical side and the frame side.

Applies to: narrative_video, editing. Severity: error.


Original owner: [.agents/skills/seedance-prompt-25/references/scene-action.md](https://github.com/byteplus-sa/seed-cinema-studio/blob/8bb39984457b9423d099773f888dfb69fd37a453/.agents/skills/seedance-prompt-25/references/scene-action.md).

## video.text_free

Generated video requests no captions, subtitles, titles, taglines, CTAs, logos, end cards or AI labels, and recurring generic props and generated surfaces are described as plain or given a reference sheet.

Applies to: narrative_video, editing. Severity: error.


Original owner: [.agents/skills/seedance-prompt-25/SKILL.md](https://github.com/byteplus-sa/seed-cinema-studio/blob/8bb39984457b9423d099773f888dfb69fd37a453/.agents/skills/seedance-prompt-25/SKILL.md).

## dialogue.speech_budget

Each spoken line fits its intended window using measured delivery or a native-language-informed read, including pauses and the required response. Onset and tail follow the performance and ending, without fixed margins or a final-state-change quota. About 2.2 words per second is an English planning estimate, not a universal gate; without delivery evidence, timing is provisional. Preserve requested language and locked words; propose retiming or splitting before an authorized wording revision. Additional generated clips require authorization.

Applies to: narrative_video. Severity: error.


Original owner: [.agents/skills/seedance-prompt-25/references/shot-staging.md](https://github.com/byteplus-sa/seed-cinema-studio/blob/8bb39984457b9423d099773f888dfb69fd37a453/.agents/skills/seedance-prompt-25/references/shot-staging.md).

## dialogue.filipino_register

Apply Filipino-specific register guidance only when that support is explicitly requested or confirmed in the brief, never because a pack is installed. Preserve approved words and requested language, register and code-switching, including pure Tagalog, Taglish or English; ask about material gaps before drafting, with no assumed mix. Dense Tagalog is not itself a defect. An accent request is a delivery note outside the dialogue braces, not permission to change language or add code-switching.

Applies to: narrative_video. Severity: error.


Original owner: [.agents/skills/seedance-prompt-25-filipino/SKILL.md](https://github.com/byteplus-sa/seed-cinema-studio/blob/8bb39984457b9423d099773f888dfb69fd37a453/.agents/skills/seedance-prompt-25-filipino/SKILL.md).
