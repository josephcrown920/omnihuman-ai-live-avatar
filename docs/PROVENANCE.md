# Provenance And Repository Scope

## Imported Core

Source: https://github.com/byteplus-sa/seed-cinema-studio

Revision: `8bb39984457b9423d099773f888dfb69fd37a453`

The extraction uses tracked source files only. It excludes source production
folders, personal configuration, media, generated galleries, private documents,
untracked research, environments and caches.

[source-runtime.json](../.agents/catalog/source-runtime.json) records each
imported path and original SHA-256, original skill metadata, compatibility
files that must preserve bytes, aliases and documented adaptations.
It is source provenance, not a claim that edited files are unchanged.

The package name `seed-cinema-studio-tools`, production schema identifiers,
legacy command names, profiles, hash versions and renderer namespaces remain
compatibility boundaries. The repository identity and creative entry point
are OmniHuman-specific. No package publication is implied.

The new repository updates four inherited transitive development dependencies
after an advisory audit: certifi, filelock, msgpack and urllib3. Production
libraries and direct dependency constraints are unchanged. The source lock
hash remains in provenance, while the current `uv.lock` records the fixes.

## New And Adapted Skills

New: `ai-live-avatar`, `live-avatar-dialogue`, `seedream-avatar-portrait`,
`omnihuman-prompt`, `avatar-audio-conform`.

Adapted from source prompting practices: `seed-audio-prompt`, `seedream-prompt`.
The adaptations narrow routing, remove unrelated creative dependencies and
correct stale assumptions about default review, chained voice references,
exact timing and transcript authority.

Lessons are generalized, not copied production records. No original client,
presenter, campaign, artifact IDs, approved prompts or voice samples are
included. The model constraints in capability notes are dated observations
and must be revalidated.

## Legacy Helpers

Studio selection imports the internal `showcase-html` selection service and
review styling. Scene-plan parsing imports `scene-board-sheet` code.
Subtitle sidecars use the retained subtitle implementation. These directories
have no exposed skill entrypoints and are not permission to start a canvas,
storyboard or micro-drama workflow.

Shared contracts retain broader examples to preserve established semantics.
The avatar routing/production contracts choose the installed owners.
Compatibility rule ownership is documented without removing validation rules.

## Updating

Review a new upstream revision, compare changed files and dependencies, retain
licenses, record original hashes, adapt only within scope and run regression
tests. Then refresh the current catalog and integrity inventory:

```bash
uv run python .agents/scripts/sync_catalog.py --write --refresh-integrity
uv run python .agents/scripts/validate_workspace.py --offline
```

Do not use integrity refresh to conceal unexpected changes. New skills require
explicit catalog classification, lock provenance and one README table row.
Do not reinstall global skills or auto-upgrade the pinned renderer.

`initialize_catalog.py` is only for a new extraction with no catalog, lock or
integrity file. It refuses existing files and symlinks, including files created
after preflight. Each file is published atomically without replacement; the
three-file set is not one transaction. If initialization fails midway, inspect
the error and any completed files before retrying. Do not delete another
author's files or rerun with replacement to bypass the conflict. Existing
workspaces use reviewed `sync_catalog.py` updates instead.

See [third-party notices](../THIRD_PARTY_NOTICES.md) for licensing boundaries.
