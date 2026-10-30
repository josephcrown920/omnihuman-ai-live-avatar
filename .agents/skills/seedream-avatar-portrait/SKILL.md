---
name: seedream-avatar-portrait
description: Design single-frame presenter references for OmniHuman. Use for avatar portraits, green-screen framing or natural-skin repairs, not character turnarounds or video motion.
---

# Seedream Avatar Portrait

Return an image brief and model-facing prompt; the caller handles generation,
reference approval and `seedream-prompt` packaging.

## Design For Animation

Use one original fictional adult or a properly authorized person. Do not use a
celebrity name as an identity shortcut. If a user requests a general styling
influence, describe transferable wardrobe or lighting without copying identity.
Never infer permission to clone a voice from image permission.

Ask about material appearance, pose, wardrobe, frame and compositing choices.
Preserve approved ethnicity, age, skin tone, face, hair, outfit and body
proportions. A naturalness revision is not permission to redesign these.

Prefer a single coherent photograph, not a character sheet, collage, panel
grid or storyboard. Keep the face readable, eyes unobscured and posture
comfortable. When hands are visible, frame complete wrists and fingers with
clear separation; do not crop them at the image edge.

For a seated presenter, describe an upright relaxed torso with natural
proportions. Frame wide enough for small gestures, headroom and side margins.
Eye-level medium or medium-wide framing is a proposal, not a universal rule.
Retain requested camera angle and aspect. Write actual dimensions in supported
request metadata, not only in prompt prose.

## Green-Screen Foreground

When keying is requested, light the plain chroma background evenly and
separately. Keep clothing, skin edges and retained objects distinct from the
key color. A table that should remain visible should not share that color.
Propose a matte white or another non-key-colored surface, and settle any
conflict with an explicitly requested green table before changing it.

An empty table means no products, packaging, phones, microphones, jewelry or
gear unless allowed by the current brief. Do not embed captions or logos.
Preserve the table as physical foreground, not fake transparency.
Still-image cleanliness does not prove temporal keying quality.

## Natural Skin And Repairs

Lead with positive visible direction: fine existing texture, subtle tonal
transitions, restrained makeup, diffuse low-intensity highlights, readable
cheek and nose contours. Use a broad neutral source and moderate fill when
consistent with the approved look.

Avoid stacking glamour, glossy beauty, porcelain perfection and reflective
makeup when the brief asks for an ordinary camera portrait. Do not "fix" skin
by adding freckles, scars, wrinkles, extreme pores, grain or a new skin tone.
Diagnose the visible region before editing. Redness, specular highlights,
exposure and overall skin color are different issues.

Example repair instruction, hypothetical:

```text
In @Image 1, reduce the intense reflected highlights on the forehead and nose
and restore subtle existing skin texture. Preserve facial geometry, age,
complexion, hair, expression, wardrobe, pose, lighting direction, table and
framing. Keep natural contour highlights rather than making the face flat.
```

## Candidate Strategy And Review

Default review uses one image unless another count is requested; strict mode
uses the shared policy. Five requested alternatives means five separately
identified prompts/outputs, not five silently repeated copies. Vary only the
authorized attributes, preserve constants, and label alternatives.

Inspect face, skin at intended size, anatomy, torso, hands, margins, wardrobe,
foreground, key-color spill and unintended text. Record candidate-specific
evidence. A provider success or a flattering thumbnail does not approve an
animation source. Return the prompt, reference roles, proposed dimensions,
may-change/must-preserve list and acceptance criteria.
