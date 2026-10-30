---
name: seedream-prompt
description: Write Seedream image generation and edit prompts with ordered references. Use for presenter imagery and image revisions, not exact typography or video generation.
---

# Seedream Prompt

Adapted from the Seed Cinema Studio prompting workflow for an avatar-focused
workspace. Return a prompt package; do not generate or select media here.

## Inputs And Output

Read image purpose, creation versus edit, selected model, dimensions, ordered
references, approved identity and exact revision scope. Ask when missing
information materially changes the image. Do not silently switch model.

Return:

1. Model-facing prompt.
2. Ordered local reference paths, roles and `@Image N` bindings.
3. Requested settings, separated from unverified capability assumptions.
4. May-change and must-preserve lists and visual acceptance criteria.

No reference means no invented reference label. Inline labels are prompt
bindings, not URLs or request fields. The caller supplies the same order to
the verified live tool and keeps hashes and approval evidence locally.

## New Image

Use applicable sections only:

```text
Task: Text-to-image.
Subject: [Identity, attire, expression, pose and permitted objects.]
Setting: [Background and foreground.]
Style: [Requested medium and surface qualities.]
Lighting: [Source direction, softness and color.]
Composition: [Framing, perspective, margins and subject placement.]
Constraints: [Brief-specific exclusions.]
```

For a referenced image, state the role where it affects the result:
"Use the facial identity from @Image 1; use only the garment material from
@Image 2." A style reference does not authorize a change of identity.

## Edit

Identify the approved base as `@Image 1`. Describe one bounded addition,
deletion, replacement or modification and what remains unchanged. Preserve
all unrelated locks. Coordinate edits require verified tool support and real
image dimensions; do not invent bounding boxes without inspection.

Natural skin requires a visible diagnosis, not more beauty adjectives.
Restore subtle existing texture and controlled reflections without changing
age, skin color or features. Describe broad diffuse light when appropriate.
More detail does not guarantee realism, and an image edit can recompose
unrequested areas. Inspect the new result before approval.

## Model Boundary

Recheck selected live Seedream operation limits before submission. Model IDs,
reference counts, sizes and batch/layer capabilities vary. Do not copy Pro
parameters into Lite or invent a separate negative-prompt field. Put concise
exclusions in the prompt. Use supported explicit dimensions for exact aspect.

Keep portraits as single frames. Character turnarounds and storyboards are
outside this avatar toolkit. Exact logos, UI, captions, prices and layout
belong to deterministic post graphics, using a text-free generated layer
where needed. Model-rendered text is not proof of exact copy.

Default review uses one image unless another count is requested. Strict,
explicit and required checks follow the workspace contract. Prompt-only
work does not require a paid request or a full generation review report.
Never equate a successful API call with approval.

## Source References

These are documentation pointers, not live capability evidence:

- [Seedream API tutorial](https://docs.byteplus.com/en/docs/ModelArk/1824121)
- [Seedream prompt guide](https://docs.byteplus.com/en/docs/ModelArk/1829186)

The caller resolves current tool schemas and access at execution time.
