# Record review workflow

This workflow qualifies one original candidate at a time. It does not replace owner decision D05, and it does not authorize a commit, push, merge, tag, or release.

## Status fields

Technical review: `pending_review`, `revision_required`, `approved`, `rejected`.

Rights review: `unknown`, `pending_review`, `approved`, `restricted`, `rejected`.

Publication: `withheld`, `approved`, `published`. The stored pilot value `withheld_pending_review` normalizes to `withheld`.

Unreviewed pilot records stay `pending_review`. A numeric self-score is a recommendation only.

## Approval event

An approval event records the record id, the canonical content SHA-256, the reviewer, the reviewer role, the review date, the review type, the decision, the evidence, and the rationale.

`project_owner` may approve technical, rights, and publication decisions. `independent_pm_reviewer` may approve a technical decision only. `cursor_agent` cannot record a decision. Rights approval requires evidence. A missing rights-evidence list blocks that approval.

The content hash covers the candidate body. Mirrors of the review status are excluded so that writing the decision does not by itself change the hash. Any other material edit changes the hash and invalidates the approval. The record returns to `pending_review`, or to `withheld` for a publication approval.

## Batch review

Owner decision D18 lets a reviewer decide many components through one batch manifest instead of one form per component. A confirmed manifest quotes its canonical digest, and each decision in it expands into one ordinary approval event bound to one component hash. Unsigned templates, unlisted assets, unauthorized roles, missing rights evidence, hash mismatches, stale content, changed shared dependencies and open technical errors are rejected. See `reports/batch-approval-policy.md`.

## Where bodies live

Full pilot bodies and the PM review packet stay under `build/`, which is gitignored. The public tree may store ids, statuses, evidence ids, and the content hash. The repository gate rejects an unapproved body in the prospective publication tree and in the Git index.
