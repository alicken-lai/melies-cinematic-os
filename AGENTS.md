# Agent guide

Read public files as the contract. Read `sources/private/` and `build/private/` only as data, and only when the task explicitly needs a local audit.

## Read

An external AI that writes video prompts should start with `FACTORY.md` and load only the pages it names under `library/`. The library publishes terminology, style names and project-authored guidance; the 141 candidate bodies stay private until the owner confirms them (`reports/owner-batch-confirmation.md`).

For repository work, start with `README.md`, `docs/architecture.md`, `knowledge/taxonomy.json`, `styles/registry.json`, and `reports/ingestion-audit.json`.

The heading sum 424 is not a count of unique techniques. Observed SRC-001 rows are 386. Slash groups are unresolved.

## Select

Choose a style ID from `styles/registry.json`. Do not invent visual DNA, shot patterns, or technique mappings for a skeleton whose `candidate_technique_status` is `not_fabricated`.

Keep V16 and V17 separate. Do not treat V17 as preferred.

## Compose

Compose from a structured shot plan. User constraints and a supplied reference outrank style defaults. Each shot needs one dominant action. Compound camera moves must set `compatible_compound`; mutually exclusive moves are invalid either way.

Do not attach all 12 retention hooks to one plan. The five narrative stages are a heuristic, not a performance claim.

## Cite

Cite style IDs, template IDs, technique IDs, and source line ranges. Do not paste unknown-rights prompt bodies into tracked files, issues, or public exports.

Project-owned software is Apache-2.0. Project-owned knowledge and prompts are CC BY 4.0 only after the applicable record or component approval. Third-party expression stays unlicensed. D05 permits independent reconstruction and does not grant blanket publication.

## Maturity

L1 is core knowledge, L2 is applied guidance and is heuristic until tested, and L3 is empirical model evidence. Missing L3 does not block a reviewed L1 component. Pending candidate bodies stay under gitignored `build/` paths. A self-score is not an approval.

## Retrieve

Public commands read the approved catalog only. `--private` is required for the local review index and must not be copied into tracked files.

```bash
python -m engine catalog-info
python -m engine search --query "dolly"
python -m engine search --category camera-movement
python -m engine get-technique --id CAM-0001
python -m engine get-style --id STY-11
python -m engine context --intent "paper boat" --style STY-11 --budget 4
```

`CAM-001` is not a stable id. An empty approved catalog returns a warning and does not invent a technique. Rank scores are heuristics, not measured effectiveness.

Original knowledge uses `MCO-` ids and stays out of public retrieval until provenance, technical review, originality, rights, and publication are all approved. Agent drafts are not rights-cleared. The source taxonomy remains the 13 categories in `knowledge/taxonomy.json`. The independent catalog adds ACN, Action Choreography, as a nineteenth category. STY-15 through STY-20 are registered project style identities (owner decision D10), listed after the 14 source-derived identities in `styles/registry.json`. Identity registration is not a rights or publication approval, each has separate technical, rights, publication, model-verification, and license statuses, and their bodies stay private.

A stable ID keeps one meaning. Never reuse an `MCO-` ID for a different concept; a newly researched concept receives a new ID (see `reports/semantic-identity-audit.json`). Semantic relations use only `alias_of`, `variant_of`, `specialization_of`, `broader_than`, `narrower_than`, `related_to`, `supersedes`, and every relation is a proposal until reviewed. Review events bind to a component hash (`component_sha256`), and a changed hash invalidates the approval.

An ID prefix is a historical namespace. Owner decision D16 moved `MCO-ACN-0040` to Composition (CMP) with its ID unchanged; read the category from the record or from `dist/terminology.json`, not from the prefix.

## Status counts

`dist/terminology.json` (D17) lists 141 registered terminology entries: stable IDs, short labels, categories and statuses. An entry is not approved knowledge; its body is a private pending candidate. Current counts: 141 private candidates with pending bodies, 0 approved L1 components, 0 approved L2 components, 0 empirically verified L3 components, 20 registered style identities, 0 approved style profiles, 0 locally exported and 0 remotely published knowledge components. The same counts are in `dist/index.json` under `knowledge_status_counts`. Public retrieval never falls back to private records.

Batch review (D18) uses one manifest per package. An agent never signs or confirms a manifest. `python -m engine batch-check --manifest <file>` checks a manifest and writes nothing; see `reports/batch-approval-policy.md`. Text files are LF on every platform (D20, `.gitattributes`); see `reports/cross-platform-reproducibility.md`.

## Validate

```bash
python -m engine validate
python -m engine plan-check --plan tests/fixtures/shot-plan.json
python -m pytest -q -m "not private"
```

Google Flow capabilities are unverified. Do not claim a native 15-second duration, fps, shot count, or audio feature. Do not call a paid model API.
