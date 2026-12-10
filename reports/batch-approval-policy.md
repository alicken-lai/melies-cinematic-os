# Batch approval policy (D18)

Owner decision D18 replaces repetitive per-component approval forms with one batch manifest per review package. Every decision still becomes an individual, auditable review event bound to one exact component hash. This policy adds no new approval authority and no new storage: it reuses `review_event_errors`, `approval_state` and `verified_exportable_fields`.

Nothing in this repository has been approved through this mechanism. The agent that prepared it cannot sign, confirm or record a decision (`agent_may_sign_or_confirm: false` in the register).

## The manifest

Schema: `schemas/batch-approval-manifest.schema.json`. Code: `engine/batch_approval.py`. Check command: `python -m engine batch-check --manifest <file> [--rights <file>]`. The command writes nothing.

Each entry lists:

- the asset ID, the component (`L1`, `L2` or `L3`), the component ID and the exact component SHA-256;
- the full-record version and the stable full-record SHA-256 (lineage only, not the authorization hash);
- a shared-dependency SHA-256: the record ID plus the registry entries of every cited source;
- the review type, the proposed decision, the supporting evidence, the decision rationale, the reviewer role, the review date and the current approval status;
- for rights entries, the version and SHA-256 of the individual rights-review record;
- any open mandatory technical errors.

The manifest also carries a batch ID, a manifest version, the preparer and the date.

## Canonical digest and confirmation

The digest is the SHA-256 of the canonical JSON of the manifest (UTF-8, sorted keys, two-space indent, LF, final newline) without its `confirmation` block. A confirmation is valid only when it quotes that digest, names the confirming person and role, gives a date and a statement, and sets `template_only` to false. Any later edit to any entry changes the digest and voids the confirmation.

The PM confirms technical entries and the owner confirms rights and publication entries. Each confirms a separate copy of the same manifest body, so both confirmations quote the same digest. Entries without a decision stay deferred.

## Rejections

| Condition | Effect |
| --- | --- |
| Unsigned or unconfirmed template, or a confirmation that does not quote the digest | No entry expands |
| A decision that names an asset the manifest does not list | No entry expands |
| A reviewer role that may not take the decision (rights and publication approvals are owner-only; agent roles are never accepted) | Entry rejected |
| Component hash differs from the current component | Entry rejected (hash mismatch) |
| Record version differs from the one the manifest was prepared for | Entry rejected (stale content) |
| Shared dependency hash differs | Entry rejected |
| Rights approval without evidence, without the current individual rights record, or with a rights record bound to another hash | Entry rejected |
| Approval while mandatory technical errors are open | Entry rejected |

## Partial approval and unchanged approvals

Entries are judged one by one. Qualified entries expand into events; deferred or rejected entries do not block them, unless there is a manifest-level error. An entry whose component already has a valid approval for the same hash is reported as `unchanged_valid_approval` and needs no new decision. An earlier approval that no longer matches the component is stale; the component needs a fresh decision.

## What is not approval

A ZIP checksum, a manifest digest, a template, a diagnostic score, a Track A recommendation and an owner governance decision are not approvals of a record or component. Approval exists only as a valid review event bound to the exact component hash.
