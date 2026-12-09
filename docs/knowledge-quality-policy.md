# Knowledge quality policy

Schema completeness and passing tests do not show knowledge quality. A record needs technique-specific content, claim-level evidence, and an individual review.

## Term classification

Every action technique candidate carries one `term_classification`.

| Class | Meaning |
| --- | --- |
| `ESTABLISHED_FILM_TERM` | A widely used film term. The project does not claim to have invented it. |
| `ESTABLISHED_ANIMATION_PRINCIPLE` | A named animation principle. |
| `ESTABLISHED_EDITING_TERM` | A named editing practice. |
| `ESTABLISHED_SOUND_TERM` | A named sound practice. |
| `PROJECT_DEFINED_CREATIVE_METHOD` | A project working method with no external definition. The owner decides how to label it. |
| `AI_GENERATION_HEURISTIC` | Untested guidance for generation tools. |
| `COMPOSITE_WORKFLOW` | A recipe built from other records. |
| `ALIAS_OR_VARIANT` | A variant kept as a documented reference. The owner decides whether to merge it. |

Stable IDs never change. An earlier name stays as `aliases` or `former_names`.

## Claim-level evidence

Each claim has a `claim_id`, a `claim_kind`, and an evidence id that resolves in `research/source-registry.json`. A claim that cites no source must be marked heuristic. Upstream tool claims stay untested, and an Apache or MIT upstream license is not relabeled CC BY 4.0. Only a page that was fully read counts as `FULL_SOURCE_VERIFIED`. A search excerpt stays `SEARCH_EXCERPT_ONLY`.

## Diagnostics

`engine/content_quality.py` finds shared boilerplate, unresolved evidence, prompts that differ only by name, invalid technique references, unsupported claims, unverified model claims, and missing rights records. Shared governance language is allowed. There is no word-count rule. A clean result is not technical review, rights clearance, or publication permission. A text-similarity ratio is a signal for a human reviewer and is not legal certainty.

## Review

A decision needs a review event whose `content_sha256` matches the record. An unsigned template is not an event. The project owner decides rights and publication. Common technical terminology is not an originality failure.

## Public and private output

Pending bodies stay under gitignored `build/` paths. Public reports hold counts, identifiers, and statuses only. Component-level export needs that component's technical, rights, and publication approvals.
