# MÉLIÈS Cinematic OS

A public, AI-readable cinematic knowledge base. External AI assistants read it over the web and write the prompt; video models are the production tools.

## Start here

- [FACTORY.md](FACTORY.md): give this file, a concept, a target model and a duration to an AI assistant. It says which page to load for which request. No clone and no Python needed.
- [library/README.md](library/README.md): the Markdown library. A techniques by category, B style identities, C first three seconds, D five-stage narrative, E action choreography, F Master Prompt V16/V17 note, G video-model adaptation (untested).
- [examples/usage-example.md](examples/usage-example.md): one illustrative request and result.

Public now: 141 registered technique terms (IDs, labels, categories, statuses) in 19 categories, 20 style identity names, and project-authored general principles and guidance. Not public yet: the 141 candidate bodies and the six project style profiles, pending owner confirmation ([reports/owner-batch-confirmation.md](reports/owner-batch-confirmation.md)). Approved components: 0. Model behavior is untested.

## Foundation

Auditable knowledge and prompt foundation, v0.1.0.

This repository is not affiliated with melies.co. The public URL recorded for SRC-001 is a locator supplied by the owner. It is not an endorsement.

v0.1 tracks provenance, stable IDs, and a deterministic prompt plan checker. It does not call a model, and it does not publish third-party wording whose distribution rights are still `unknown`.

`llms.txt` is a voluntary navigation file. It does not mean every agent runtime loads it.

## What is public

- 13 original technique categories, with declared and observed counts
- 14 source-derived style identities, as skeletons without prompt bodies, plus 6 project style identities (STY-15 to STY-20) registered by owner decision D10 with their bodies kept private
- V16 and V17 master pointers, stored separately, neither marked canonical
- Google Flow capability manifest: `capability_unverified`
- Synthetic 15-second plan fixture and tests

Approved technique records in the public catalog: 0.

## Local raw sources

Place the two owner files in `sources/private/`, or leave the original copies at the repository root. The audit copies bytes into:

- `sources/private/SRC-001.md`
- `sources/private/SRC-002.txt`

Those directories are gitignored. Review-only extracts go to `build/private/`, which is also gitignored.

## Commands

```bash
python -m pip install pytest jsonschema
python -m engine audit --source-dir sources/private
python -m engine validate
python -m engine search --query "dolly" --private
python -m engine plan-check --plan tests/fixtures/shot-plan.json
python -m engine plan-check --intent tests/fixtures/user-intent.json
python -m engine render --plan tests/fixtures/shot-plan.json --target google-flow
python -m engine build-public
python -m pytest -q -m "not private"
```

`plan-check --intent` validates the intent and does not invent shots. Rendering requires a structured plan.

Search without `--private` reads only the approved public catalog. With zero approved records it returns no hits. `--private` reads the local review index and can print source labels on your machine. Do not redirect that output into a tracked file.

## Public files and raw URLs

Clone this repository for the public index, schemas, and docs. `dist/index.json` links category chunks. Those chunks are empty until a record is rights-approved.

There is no public raw URL for the private sources. Do not fetch unlisted locators. An unlisted locator found in SRC-002 is counted in the audit and withheld.

## License

MÉLIÈS Cinematic OS is an independent project. It is not officially affiliated with melies.co.

Verified project-owned software is under the Apache License 2.0 (`LICENSE`, `LICENSES/Apache-2.0.txt`). Verified project-owned knowledge and prompts are under CC BY 4.0 (`LICENSES/CC-BY-4.0.txt`). The policy is `docs/licensing-policy.md`.

Third-party source material is not under either license. Its rights stay unknown until a separate disposition. See `docs/third-party-content-policy.md`.
