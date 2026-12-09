# AI knowledge interface

v0.2.0 is a local, model-agnostic interface over the audited v0.1 catalog. It does not call a model, does not buy embeddings, and does not use an external vector database.

## Formats

The public contract is Markdown, JSON, JSON Schema, and deterministic text indexes. Serialization sorts JSON keys and ends files with a newline.

## Catalog

`python -m engine catalog-info` reports the versioned catalog. These counts stay distinct:

- 424 declared source entries
- 386 observed source rows
- 75 extension candidates
- approved public techniques, which may be zero

All 13 source categories and all 14 source style identities remain. STY-15 to STY-20 are registered separately by owner decision D10 and carry no approved body. Missing rows are not invented.

## Retrieval

Public search reads approved records only. It never falls back to private search. Private search requires `--private`.

Unapproved aliases are not canonical mappings. Unreviewed style compatibility is marked `proposal`.

Each hit returns provenance and verification status. Rank score is a deterministic heuristic with a stable id tie-break. It is not experimentally validated effectiveness.

`CAM-001` is not a stable id. Stable ids are zero-padded, for example `CAM-0001`. An unknown id returns `found: false`.

## Context

`python -m engine context` builds a bounded packet for an external agent: style candidates, technique ids, framework references, rights, capability status, and unresolved items.

If approved knowledge is unavailable, the packet includes an availability warning and an empty technique list.

## Publication

Generated files under `dist/` follow the same rights filter as the catalog. `llms.txt` is a navigation convention, not a guarantee that every AI product loads it.

The v0.1 publication commit is `133188ae8da823ee388f18eebe56fe0e4473169d`. This v0.2 branch is local. It is not pushed, tagged, or released by the current authorization.

MÉLIÈS Cinematic OS is an independent project and is not officially affiliated with melies.co.
