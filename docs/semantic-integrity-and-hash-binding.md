# Semantic integrity and hash binding

This note records the rules introduced by PB-002F. It carries no candidate body text.

## Stable IDs keep stable meanings

An `MCO-` ID names one concept for its whole life. PB-002E reused five action IDs for newly researched concepts. PB-002F restored each historical ID to the concept it was created for and gave each newly researched concept its own new ID. Both concepts are kept. Different concepts are never treated as aliases.

`reports/semantic-identity-audit.json` lists, for each historical action ID, the PB-002D name, the PB-002E name, the PB-002F name, and the result. `reports/semantic-id-migration.md` is the readable form. The regression fixture `tests/fixtures/semantic-identity.json` checks meaning, not only string IDs: for each historical ID it holds the expected historical name, keywords that the definition must still contain, and the relationship type that must hold.

## Category reassignment without a new ID

An ID prefix records the namespace in which the ID was allocated. Owner decision D16 moved `MCO-ACN-0040` (Compositional Visual Weight) to Composition. Its record now has `category_id: "CMP"` and a `category_history` entry naming D16; the ID, the names and both component hashes are unchanged, and no CMP ID was allocated for it. `engine/original_records.py` lists the reassignment, and `id_errors` accepts either the prefix or the reassigned category.

## Relationship vocabulary

Semantic relations use only `alias_of`, `variant_of`, `specialization_of`, `broader_than`, `narrower_than`, `related_to`, and `supersedes`. A synonym is recorded in `aliases` and `former_names`, not as a self relation. `alias_of` is reserved for a different record that carries the same concept. Every relation is a proposal. A `specialization_of` relation has a matching `broader_than` relation on the other record, and `related_to` is symmetric. `distinct: true` marks concepts that share words or neighbors but are different ideas.

Compatibility lists describe conditions, not blanket incompatibility. A compound camera move, such as a pan with a zoom, carries `compatible_compound: true`. Distinct techniques are not listed as conflicts merely because they are different.

## Component hash binding

A review event binds to a component hash.

- `component_sha256(record, "L1")` hashes the exact L1 field set plus the record id. `component_sha256(record, "L2")` does the same for L2.
- `stable_record_sha256(record)` hashes the whole record except status mirrors, including the statuses nested inside `knowledge_components`. Recording a decision does not change it. It is recorded for revision lineage and audit.
- `content_sha256(record)` is the legacy full-record hash. It is kept for earlier packages. It changes when a nested status mirror changes, so new events do not use it.

An event carries `binding` (`component`, `stable_record`, or the legacy default) and `component`. `review_event_errors` and `approval_state` check the hash that the binding names. `verified_exportable_fields` exports a component only when its three statuses are approved and valid, component-bound events exist for its current hash.

## Invalidation semantics

- A change to an L1 field invalidates the L1 technical, rights, and publication approvals.
- A change to an L2 field invalidates only the L2 approvals.
- An L2 change does not invalidate an unchanged L1 approval, and the reverse, unless a shared dependency changes. The shared dependency is the record id.
- A rights approval cites the individual rights-review record. A rights record issued for a different component hash does not transfer.
- Approvals are never copied between revisions. A stale approval is rejected.
- A batch manifest (D18) lists exact component hashes and a shared-dependency hash. A confirmed batch decision expands into one ordinary event per component; see `reports/batch-approval-policy.md`.
- Relations between records of the same review generation are mirrored (`related_to` both ways, `specialization_of` with `broader_than`). A relation from a newer record to an earlier one is not mirrored into the earlier record until that record's next revision, so unchanged components under review keep their hashes.

## Style identities

Owner decision D10 registers STY-15 through STY-20 as project style identities. Each registry row has separate `technical_review_status`, `rights_review_status`, `publication_status`, `model_verification_status`, and `license_status`, plus a version history. Bodies stay private. Registering an identity is not a rights or publication approval.

## Encoding safeguards

A PowerShell `Get-Content | Set-Content` round trip without an explicit encoding corrupted Traditional Chinese in a private build file during PB-002E. Never pipe Chinese text through `Get-Content`, `Set-Content`, `Out-File`, here-strings, or `-replace`. Write files with the editor tools, or with Python using `encoding="utf-8"`. `tests/test_pb002f.py` checks that the Traditional Chinese fields of the repaired catalog survive a UTF-8 round trip and contain no replacement characters.
