# Migration plan and repository inventory

## Baseline

Inspected before implementation:

- Workspace path: `D:\GIT\melies-cinematic-os`
- Git: no `.git` directory. This folder was not a clone.
- Remote: `https://github.com/alicken-lai/melies-cinematic-os` exists, public, default branch `main`, size 0, created 2026-12-09. There was no commit to preserve or migrate.
- Files already present: `MELIES_CURSOR_AGENT_HANDOFF.md`, `Melies Cinematic Techniques：424 種電影技法與 Prompt.md`, `挑選模板與技法.txt`.
- No existing README, tests, package manifest, or application code.

The remote was not pushed, fetched, or merged. No history was rewritten because there was none.

## Mapping

| Existing path | Target | Notes |
|---|---|---|
| Root SRC-001 markdown | `sources/private/SRC-001.md` | Byte copy. Root file kept and gitignored. |
| Root SRC-002 text | `sources/private/SRC-002.txt` | Byte copy. Root file kept and gitignored. |
| Handoff markdown | stays at repo root | Owner specification. Not source wording. |
| (none) | `knowledge/`, `styles/`, `prompts/`, `engine/`, `schemas/`, `dist/` | New public foundation. |

Review extracts of source wording live only under `build/private/`.

## Branch

Local git was initialized in this folder because no `.git` directory existed. The working branch is `feat/v0.1-knowledge-foundation`. `origin` points at the GitHub repository. Before the controlled initial commit, that branch had no commits and nothing had been pushed or merged.

The pre-license inventory was 109 untracked public paths. The committed set is the sealed publication manifest, which is the inventory that matters after licensing. Root source copies, `sources/private/`, `build/`, and `.venv/` stay ignored.

## Not migrated

Before the controlled initial commit, there was no tracked application code or generated catalog to carry forward. Third-party source bodies stay unlicensed.
