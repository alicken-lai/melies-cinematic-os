# SPDX-License-Identifier: Apache-2.0
"""PB-002F: semantic identity repair, version and component hash binding, and review packages.

Candidate bodies stay under gitignored build/ paths. Public output is limited to counts,
identifiers, hashes, and statuses. Nothing here approves a record: every proposed review event
is an unsigned template, and a diagnostic or recommendation is never an approval.
"""

from __future__ import annotations

import hashlib
import json
import os
import zipfile
from pathlib import Path
from typing import Any

from engine.content_quality import audit_records
from engine.jsonio import dump_json, dump_text
from engine.original_knowledge import private_overlap, schema_errors
from engine.pb002e import (
    FIRST_BATCH,
    HISTORICAL_PACKS,
    LEGAL_CAVEAT,
    _blob,
    _cache_texts,
    _first_batch_record,
    _levels,
    _rights_row,
    _sentence_reuse,
    _sha,
    _source_extract,
    _style_blob,
    _style_technical_row,
    _text,
    _zip,
    claim_register,
    text_overlap,
)
from engine.review_pack import _private_rows, _sources, containment_ids, integrity_failures
from engine.review_workflow import component_body, component_sha256, content_sha256, stable_record_sha256

RECORD_VERSION = "0.3.0-pb002f"
PRIOR_VERSION = "0.2.0-pb002e"
EVIDENCE_REGISTER_VERSION = "pb002f-evidence-1"
RIGHTS_REVIEW_VERSION = "pb002f-rights-1"
PACK_FIRST = "MELIES-PB-002F-FIRST-PUBLIC-BATCH.zip"
PACK_FULL = "MELIES-PB-002F-FULL-CATALOG-REVISION-PACK.zip"
PB002E_PACK = "MELIES-PB-002E-COMPLETE-PM-REVIEW-PACK.zip"
PB002E_SHA256 = "1d3d8967374595f42866028a1af187aa67c20f394ad88a699c04134656a436a4"
BASELINE_HEAD = "133188ae8da823ee388f18eebe56fe0e4473169d"
REBUILD_ENV = "MELIES_PB002F_REBUILD"
REPORT_NAMES = (
    "semantic-identity-audit.json",
    "semantic-id-migration.md",
    "first-public-batch-technical-review.md",
    "publication-version-reconciliation.json",
    "rights-review-reconciliation.json",
    "pm-acceptance-pb002f.md",
    "content-quality-pb002f.json",
)
# The registry had these 25 entries at PB-002E. PB-002F added the 17 below.
PB002E_REGISTRY_IDS = (
    "YALE-FILM-CINE", "YALE-NI-GLOSS", "COLUMBIA-PAN", "COLUMBIA-DISSOLVE", "COLUMBIA-CANTED", "COLUMBIA-INDEX",
    "ASC-BURUM", "ASC-TALKING", "KODAK-ESSENTIAL", "ARRI-SIGNATURE", "ARRI-DOF", "ADOBE-CINE",
    "LIBRETEXTS-REMBRANDT", "LIBRETEXTS-3POINT", "ARRI-LIGHTING-HANDBOOK-PAGE", "TOONBOOM-12P",
    "UCI-ANIM-PRINCIPLES", "OPENALG-EDITING", "ACMI-FOLEY", "MIT-FILM-LEXICON", "BROOKLYN-FILM-GLOSSARY",
    "BISCHOFF-SYNTAX", "FILMMAKERS-EYE-COMPOSITION", "COLUMBIA-180", "UPSTREAM-RESHOT",
)
PB002F_SOURCE_IDS = (
    "WIKI-PANNING", "WIKI-TILT", "WIKI-TRACKING-SHOT", "WIKI-SHOT", "WIKI-CAMERA-ANGLE", "WIKI-CLOSE-UP",
    "WIKI-ZOOM-LENS", "WIKI-PERSPECTIVE-DISTORTION", "WIKI-PARALLAX", "WIKI-DOLLY-ZOOM", "WIKI-DOF",
    "WIKI-COC", "WIKI-FOCUS-PULLER", "WIKI-CRANE-SHOT", "WIKI-INSERT", "WIKI-SCREEN-DIRECTION", "WIKI-180",
)
RELATION_VOCABULARY = (
    "alias_of", "variant_of", "specialization_of", "broader_than", "narrower_than", "related_to", "supersedes",
)
INVERSE_RELATION = {"specialization_of": "broader_than", "broader_than": "specialization_of", "related_to": "related_to"}
# PB-002E concept at a historical ID that now has its own stable ID.
MOVED_CONCEPTS = {
    "MCO-ACN-0004": "MCO-ACN-0036",
    "MCO-ACN-0005": "MCO-ACN-0031",
    "MCO-ACN-0007": "MCO-ACN-0040",
    "MCO-ACN-0008": "MCO-ACN-0032",
    "MCO-ACN-0012": "MCO-ACN-0041",
    "MCO-ACN-0014": "MCO-ACN-0033",
    "MCO-ACN-0020": "MCO-ACN-0034",
    "MCO-ACN-0022": "MCO-ACN-0035",
    "MCO-ACN-0023": "MCO-ACN-0039",
    "MCO-ACN-0024": "MCO-ACN-0037",
    "MCO-ACN-0027": "MCO-ACN-0038",
}
HISTORICAL_ENDPOINT_RELATIONS = frozenset({("MCO-ACN-0029", "MCO-ACN-0022")})
RESTORED_IDS = tuple(sorted(set(MOVED_CONCEPTS) | {"MCO-ACN-0018"}))
SAME_CONCEPT_RENAMES = ("MCO-ACN-0006", "MCO-ACN-0010", "MCO-ACN-0011", "MCO-ACN-0016", "MCO-ACN-0025", "MCO-ACN-0028")
NAME_RESTORED = ("MCO-ACN-0019",)
PM_RECOMMENDATIONS = {
    "MCO-CAM-0001": "approve_l1_subject_to_final_corrections",
    "MCO-CAM-0002": "approve_l1_subject_to_final_corrections",
    "MCO-CAM-0003": "approve_l1_subject_to_final_corrections",
    "MCO-FRM-0002": "approve_l1_subject_to_final_corrections",
    "MCO-FRM-0003": "approve_l1_subject_to_final_corrections",
    "MCO-OFX-0001": "approve_l1_subject_to_final_corrections",
    "MCO-CAM-0005": "revision_required",
    "MCO-FRM-0001": "revision_required",
    "MCO-OPT-0001": "revision_required",
    "MCO-ANG-0003": "revision_required",
}
REVIEW_TYPES = (
    ("technical", "independent_pm_reviewer", ("approved", "revision_required", "rejected")),
    ("rights", "project_owner", ("approved", "restricted", "rejected")),
    ("publication", "project_owner", ("approved", "withheld")),
)
INVALIDATION_RULES = (
    "An L1 approval binds to the L1 component hash. Any change to an L1 field (names, definitions, principles, visual characteristics, limitations, aliases, term classification, evidence ids, claim citations, provenance) changes that hash and invalidates the L1 technical, rights, and publication approvals.",
    "An L2 approval binds to the L2 component hash. A change to an L2 field (prompts, caveat, applications, intent, constraints, failure modes, compatibility lists, style candidates, semantic relations) invalidates only L2 approvals.",
    "An L2 change does not invalidate an unchanged L1 approval, and an L1 change does not invalidate an unchanged L2 approval, unless a shared dependency changes. The shared dependency is the record id, which sits in both component bodies.",
    "A rights approval also cites the individual rights-review record. If that record is re-issued for a different component hash, the earlier rights approval does not transfer.",
    "The stable full-record hash covers every field except status mirrors. It is recorded for revision lineage and audit. It is not the authorization hash, because it would change for edits that touch neither exported component, such as version history.",
    "Approvals are never copied between revisions. A new component hash needs new events. Stale events are rejected by review_event_errors and by verified_exportable_fields.",
)


# ----------------------------------------------------------------------------- loading
def _load(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def _zip_json(path: Path, member: str) -> Any:
    if not path.exists():
        return None
    with zipfile.ZipFile(path) as archive:
        return json.loads(archive.read(member).decode("utf-8"))


def load_inputs(root: Path) -> dict[str, Any] | None:
    base = root / "build" / "private" / "original"
    files = {
        "pilots": base / "pilot-records-v2.json",
        "actions": base / "action-candidates-v3.json",
        "styles": base / "style-profiles-v3.json",
        "first": base / "first-batch-final.json",
        "baseline": base / "pilot-records.json",
        "actions_v1": base / "action-candidates.json",
        "actions_v2": base / "action-candidates-v2.json",
        "supplement": base / "first-batch-supplement.json",
    }
    loaded = {key: _load(path) for key, path in files.items()}
    if any(value is None for value in loaded.values()):
        return None
    baseline = {item["id"]: item for item in loaded["baseline"]["records"]}
    supplement = loaded["supplement"]
    merged = {rid: _first_batch_record(baseline[rid], supplement[rid]) for rid in FIRST_BATCH}
    pack = root / "build" / "review" / PB002E_PACK
    return {
        "actions": loaded["actions"]["records"],
        "actions_v1": {item["id"]: item for item in loaded["actions_v1"]["records"]},
        "actions_v2": {item["id"]: item for item in loaded["actions_v2"]["records"]},
        "baseline": baseline,
        "first": {item["id"]: item for item in loaded["first"]["records"]},
        "merged_pb002e": merged,
        "pb002e_claims": _zip_json(pack, "evidence/claim-evidence-register.json"),
        "pb002e_rights": _zip_json(pack, "rights/individual-rights-review-records.json"),
        "pb002e_sources": _zip_json(pack, "evidence/source-registry-extract.json"),
        "pilots": loaded["pilots"]["records"],
        "styles": loaded["styles"]["styles"],
    }


# ----------------------------------------------------------------------------- hashes
def hash_row(record: dict[str, Any]) -> dict[str, str]:
    return {
        "L1_sha256": component_sha256(record, "L1"),
        "L2_sha256": component_sha256(record, "L2"),
        "legacy_content_sha256": content_sha256(record),
        "stable_record_sha256": stable_record_sha256(record),
    }


def component_text(record: dict[str, Any], level: str) -> str:
    return _text(component_body(record, level))


# ----------------------------------------------------------------------------- semantic audit
def relation_audit(inputs: dict[str, Any], all_records: dict[str, dict[str, Any]]) -> dict[str, Any]:
    """Audit every PB-002E relation against the repaired catalog."""
    old_rows: list[dict[str, Any]] = []
    for record in inputs["actions_v2"].values():
        for item in record.get("semantic_relations") or []:
            old_rows.append({"from": record["id"], "old_relation": item["relation"], "to": item["id"]})
    current = {
        (record["id"], item["id"]): item["relation"]
        for record in all_records.values()
        for item in record.get("semantic_relations") or []
    }
    rows: list[dict[str, Any]] = []
    for number, old in enumerate(old_rows, start=1):
        source, target = old["from"], old["to"]
        new_from, new_to = MOVED_CONCEPTS.get(source, source), MOVED_CONCEPTS.get(target, target)
        if (source, target) in HISTORICAL_ENDPOINT_RELATIONS:
            # The PB-002E note pointed at the historical Closing Tableau concept, which is restored at its own ID.
            new_from, new_to = source, target
        new_relation = None
        if source == target:
            verdict = "replaced_by_alias_field"
            reason = "A self-referencing alias relation is replaced by the aliases and former_names fields; alias_of is reserved for a different record."
        elif (source, target) == ("MCO-ACN-0016", "MCO-SND-0001"):
            new_relation = current.get((new_from, new_to))
            verdict = "corrected"
            reason = "A synchronized sound accent can be diegetic or nondiegetic, so it is not a specialization of diegetic sound. It is now related_to."
        else:
            new_relation = current.get((new_from, new_to))
            if new_relation is None:
                verdict = "replaced"
                reason = "The pair has no direct relation in the repaired catalog; the concept at one endpoint changed or the relation was replaced by a controlled one."
            elif old["old_relation"] == new_relation:
                verdict = "kept"
                reason = "Controlled relation kept."
            else:
                verdict = "reclassified"
                reason = "The relation was moved into the controlled vocabulary."
        rows.append(
            {
                "new_from": new_from,
                "new_relation": new_relation,
                "new_to": new_to,
                "number": number,
                "old_from": source,
                "old_relation": old["old_relation"],
                "old_to": target,
                "reason": reason,
                "verdict": verdict,
            }
        )
    counts: dict[str, int] = {}
    for row in rows:
        counts[row["verdict"]] = counts.get(row["verdict"], 0) + 1
    return {"counts": dict(sorted(counts.items())), "old_relation_count": len(rows), "rows": rows}


def current_relation_stats(all_records: dict[str, dict[str, Any]]) -> dict[str, Any]:
    by_relation: dict[str, int] = {}
    unresolved: list[str] = []
    outside_vocab: list[str] = []
    pairs = set()
    for record in all_records.values():
        for item in record.get("semantic_relations") or []:
            by_relation[item["relation"]] = by_relation.get(item["relation"], 0) + 1
            pairs.add((record["id"], item["relation"], item["id"]))
            if item["id"] not in all_records:
                unresolved.append(f"{record['id']}->{item['id']}")
            if item["relation"] not in RELATION_VOCABULARY:
                outside_vocab.append(f"{record['id']}:{item['relation']}")
    missing_inverse = sorted(
        f"{a}->{c}"
        for a, rel_name, c in pairs
        if rel_name in INVERSE_RELATION and (c, INVERSE_RELATION[rel_name], a) not in pairs
    )
    return {
        "alias_of_rows": sum(1 for key in pairs if key[1] == "alias_of"),
        "by_relation": dict(sorted(by_relation.items())),
        "missing_inverse": missing_inverse,
        "outside_vocabulary": outside_vocab,
        "relation_rows": len(pairs),
        "unresolved_targets": unresolved,
    }


def identity_rows(inputs: dict[str, Any]) -> list[dict[str, Any]]:
    rows = []
    actions = {record["id"]: record for record in inputs["actions"]}
    for number in range(1, 31):
        rid = f"MCO-ACN-{number:04d}"
        if rid in RESTORED_IDS:
            kind = "drift_confirmed_original_concept_restored"
        elif rid in SAME_CONCEPT_RENAMES:
            kind = "same_concept_established_name_kept"
        elif rid in NAME_RESTORED:
            kind = "original_name_restored_same_concept"
        else:
            kind = "unchanged"
        rows.append(
            {
                "classification": kind,
                "historical_id": rid,
                "historical_name": inputs["actions_v1"][rid]["name_en"],
                "pb002e_concept_moved_to": MOVED_CONCEPTS.get(rid),
                "pb002e_name": inputs["actions_v2"][rid]["name_en"],
                "pb002f_name": actions[rid]["name_en"],
            }
        )
    return rows


# ----------------------------------------------------------------------------- reviews
def _rights_context(kind: str) -> dict[str, Any]:
    return {
        "agent_assistance": [
            "Drafting, source reading, and wording were produced by an AI agent (Cursor) under the project owner's direction.",
            "AI-generated text is not automatically rights-cleared (D05).",
        ],
        "authorship_position": "Owner-directed AI drafting is not treated as conclusive evidence of legal authorship or copyright ownership. The owner must state the basis in the rights decision.",
        "distribution_rights_basis": [
            "D04 allows CC BY 4.0 for verified project-owned knowledge only after a record or component review.",
            "D05 allows independent reconstruction and does not grant blanket publication.",
            "CC BY 4.0 applies only to rights the project is entitled to license. Third-party expression stays unlicensed.",
        ],
        "human_contributions": [
            "The project owner defined the project scope, the independent taxonomy, and owner decisions D01 to D14.",
            "The project owner commissioned the research, and an independent PM reviewer issued the technical corrections applied in PB-002F.",
            "No record-level human editing of this asset is recorded in the repository; any such contribution must be stated by the owner.",
        ],
        "independent_research_process": [
            "Sources were opened on the access date and are cited by id. Prose is the project's own paraphrase; no source wording is reproduced.",
            "Text-similarity checks against privately cached source text are advisory diagnostics, not legal clearance.",
        ],
        "kind": kind,
    }


def _supersedes(old: dict[str, Any] | None) -> dict[str, Any] | None:
    if not old:
        return None
    return {"content_sha256": old["content_sha256"], "record_version": PRIOR_VERSION, "status": "superseded_kept_as_history"}


def rights_rows(
    inputs: dict[str, Any],
    sources: dict[str, dict[str, Any]],
    cache: dict[str, str],
    private_rows: list[dict[str, Any]],
    name_hits: dict[str, list[str]],
) -> list[dict[str, Any]]:
    previous = {row["asset_id"]: row for row in (inputs["pb002e_rights"] or {}).get("records", [])}
    rows: list[dict[str, Any]] = []
    for kind, records in (("pilot_technique", inputs["pilots"]), ("action_technique", inputs["actions"])):
        for record in records:
            hashes = hash_row(record)
            overlap = text_overlap(_blob(record), cache)
            row = _rights_row(
                kind,
                record,
                hashes["stable_record_sha256"],
                sources,
                overlap,
                name_hits.get(record["id"], []),
                containment_ids(record, private_rows),
                record.get("term_classification"),
            )
            cited = sorted({str(item) for item in record.get("research_evidence") or []})
            row.update(
                {
                    "bound_hashes": {
                        "L1_sha256": hashes["L1_sha256"],
                        "L2_sha256": hashes["L2_sha256"],
                        "stable_record_sha256": hashes["stable_record_sha256"],
                    },
                    "citation_only_sources": [
                        item for item in cited if "citation_only" in str((sources.get(item) or {}).get("license") or "")
                    ],
                    "context": _rights_context("technique"),
                    "record_version": record.get("record_version"),
                    "rights_review_version": RIGHTS_REVIEW_VERSION,
                    "source_license_restrictions": [
                        {"id": item, "license_as_registered": (sources.get(item) or {}).get("license")} for item in cited
                    ],
                    "supersedes": _supersedes(previous.get(record["id"])),
                }
            )
            rows.append(row)
    for style in inputs["styles"]:
        digest = stable_record_sha256(style)
        overlap = text_overlap(_style_blob(style), cache)
        pseudo = {"id": style["id"], "research_evidence": [], "generation_method": "agent_draft"}
        row = _rights_row("style_profile", pseudo, digest, sources, overlap, [], [], None)
        row.update(
            {
                "bound_hashes": {"stable_record_sha256": digest},
                "context": _rights_context("style_profile"),
                "record_version": style.get("record_version"),
                "rights_review_version": RIGHTS_REVIEW_VERSION,
                "supersedes": _supersedes(previous.get(style["id"])),
            }
        )
        rows.append(row)
    return rows


def _owner_queue_d07(record: dict[str, Any], levels: list[str], failures: list[str]) -> str:
    """Queue for the next human step. Owner decision D07 puts project-defined methods in L2 first."""
    if failures:
        return "CORRECT_TECHNICAL_CLAIM"
    if record.get("term_classification") in {"PROJECT_DEFINED_CREATIVE_METHOD", "AI_GENERATION_HEURISTIC", "COMPOSITE_WORKFLOW"}:
        return "L2_PRIMARY_REVIEW_PER_D07"
    if "FULL_SOURCE_VERIFIED" not in levels:
        return "RESEARCH_MORE"
    return "L1_AND_L2_REVIEW"


def technical_rows(
    root: Path,
    inputs: dict[str, Any],
    sources: dict[str, dict[str, Any]],
    private_rows: list[dict[str, Any]],
    known_ids: set[str],
) -> list[dict[str, Any]]:
    registry = set(sources)
    rows: list[dict[str, Any]] = []
    for record in inputs["pilots"] + inputs["actions"]:
        contained = containment_ids(record, private_rows)
        failures = integrity_failures(record, sources, contained)
        findings = audit_records([record], registry, known_ids, known_ids)["findings"]
        open_findings = sorted(
            label
            for label, value in findings.items()
            if value and label not in {"identical_field_groups", "name_substitution_prompts", "unnecessary_duplicates"}
        )
        levels = _levels(record)
        rows.append(
            {
                "diagnostic_findings": open_findings,
                "evidence_levels": sorted(set(levels)),
                "integrity_failures": failures,
                "owner_queue": _owner_queue_d07(record, levels, failures),
                "recommendation_is_not_approval": True,
                "record_id": record["id"],
                "schema_ok": not schema_errors(root, [record]),
                "technical_review_status": "pending_review",
            }
        )
    reuse = _sentence_reuse(inputs["styles"])
    for style in inputs["styles"]:
        rows.append(_style_technical_row(style, known_ids, reuse))
    return rows


# ----------------------------------------------------------------------------- templates
def event_template(rid: str, level: str, review_type: str, role: str, record: dict[str, Any], allowed: tuple[str, ...]) -> dict[str, Any]:
    hashes = hash_row(record)
    return {
        "allowed_decisions": list(allowed),
        "binding": "component",
        "component": level,
        "content_sha256": hashes[f"{level}_sha256"],
        "decision": None,
        "evidence": [],
        "rationale": "",
        "record_id": rid,
        "record_stable_sha256": hashes["stable_record_sha256"],
        "review_date": None,
        "review_type": review_type,
        "reviewer": None,
        "reviewer_role": role,
        "template_only": True,
    }


def approval_matrix(records: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    rows = []
    for rid in FIRST_BATCH:
        for level in ("L1", "L2"):
            for review_type, role, allowed in REVIEW_TYPES:
                rows.append(event_template(rid, level, review_type, role, records[rid], allowed))
    return rows


def batch_signing_template(matrix: list[dict[str, Any]]) -> dict[str, Any]:
    return {
        "batch_signing_rules": [
            "A batch signature is valid only for the entries listed here, each with its exact content hash.",
            "Every entry needs its own decision. An entry that is not approved is marked with another decision, never deleted.",
            "A signature on a record that is not listed, or with a hash that does not match, is invalid.",
            "This template is unsigned. No reviewer or owner decision has been recorded.",
        ],
        "entries": [
            {
                "component": row["component"],
                "content_sha256": row["content_sha256"],
                "decision": None,
                "record_id": row["record_id"],
                "review_type": row["review_type"],
                "reviewer_role": row["reviewer_role"],
            }
            for row in matrix
        ],
        "entry_count": len(matrix),
        "signed": False,
        "signer": None,
        "signing_date": None,
    }


# ----------------------------------------------------------------------------- markdown (private)
def record_markdown(record: dict[str, Any], hashes: dict[str, str], recommendation: str, notes: list[str]) -> str:
    lines = [
        f"# {record['id']} {record['name_en']} / {record['name_zh_tw']}",
        "",
        f"Record version: {record.get('record_version')}",
        f"Stable full-record SHA-256: {hashes['stable_record_sha256']}",
        f"L1 component SHA-256: {hashes['L1_sha256']}",
        f"L2 component SHA-256: {hashes['L2_sha256']}",
        f"PM recommendation on the previous version (recommendation, not an event): {recommendation}",
        "",
        "## Definition (English)",
        record["definition_en"],
        "",
        "## 定義（繁體中文）",
        record["definition_zh_tw"],
        "",
        "## L1 technical principles",
        *[f"- {item}" for item in record["technical_principles"]],
        "",
        "## L1 visual characteristics",
        *[f"- {item}" for item in record["visual_characteristics"]],
        "",
        "## L1 limitations",
        *[f"- {item}" for item in record.get("technical_limitations") or []],
        "",
        "## L2 prompt",
        record["prompt_en"],
        "",
        "## L2 alternate prompt",
        record.get("alternate_prompt_en", "(none)"),
        "",
        "## Prompt caveat (kept separate from the prompt)",
        record["prompt_caveat"],
        "",
        "## L2 negative constraints",
        *[f"- {item}" for item in record["negative_constraints"]],
        "",
        "## Corrections in this version",
        *[f"- {item}" for item in notes],
        "",
    ]
    return "\n".join(lines)


# ----------------------------------------------------------------------------- reconciliation
def evidence_reconciliation(inputs: dict[str, Any], sources: dict[str, dict[str, Any]], register: list[dict[str, Any]]) -> dict[str, Any]:
    claims = (inputs["pb002e_claims"] or {}).get("claims") or []
    extract = inputs["pb002e_sources"] or []
    by_kind: dict[str, int] = {}
    for row in claims:
        record_kind = "action" if str(row["record_id"]).startswith("MCO-ACN-") else "pilot"
        by_kind[record_kind] = by_kind.get(record_kind, 0) + 1
    extract_ids = {item["id"] for item in extract}
    cited_final = sorted({row["evidence_id"] for row in register if row["evidence_id"]})
    return {
        "pb002e_reported": {"claims": 190, "sources": 25},
        "pb002e_zip": {
            "claim_rows": len(claims),
            "claim_rows_by_record_kind": dict(sorted(by_kind.items())),
            "source_extract_rows": len(extract),
            "source_extract_scope": "sources cited by at least one claim",
        },
        "pb002f": {
            "cited_source_count": len(cited_final),
            "cited_source_ids": cited_final,
            "claim_rows": len(register),
            "registry_total_before_pb002f": len(PB002E_REGISTRY_IDS),
            "registry_total_now": len(sources),
            "sources_added_by_pb002f": len([item for item in PB002F_SOURCE_IDS if item in sources]),
        },
        "reconciliation": {
            "claims": "The earlier report of 190 was computed from 96 action claims and 94 pilot claims before one claim was removed in a later rebuild of one action record. The sealed PB-002E package holds the authoritative rows (95 action, 94 pilot). The package is correct and was not altered.",
            "sources": "25 was the total registry at PB-002E. The package extract lists only sources cited by at least one claim, which is 23. The registry entries that no claim cited are listed below.",
            "uncited_registry_entries_at_pb002e": sorted(set(PB002E_REGISTRY_IDS) - extract_ids),
        },
    }


def version_table(inputs: dict[str, Any], register: list[dict[str, Any]]) -> list[dict[str, Any]]:
    rows = []
    claim_hash = _sha(_text(register))
    for rid in FIRST_BATCH:
        final = inputs["first"][rid]
        hashes = hash_row(final)
        rows.append(
            {
                "baseline_pilot_record": {"content_sha256": content_sha256(inputs["baseline"][rid]), "version": "0.1.0-pilot"},
                "component_hashes": {"L1": hashes["L1_sha256"], "L2": hashes["L2_sha256"]},
                "evidence_register": {"sha256": claim_hash, "version": EVIDENCE_REGISTER_VERSION},
                "final_candidate": {
                    "legacy_content_sha256": hashes["legacy_content_sha256"],
                    "stable_record_sha256": hashes["stable_record_sha256"],
                    "version": RECORD_VERSION,
                },
                "id": rid,
                "name_en": final["name_en"],
                "pb002e_merged_candidate": {"content_sha256": content_sha256(inputs["merged_pb002e"][rid]), "version": PRIOR_VERSION},
                "pm_recommendation_on_prior_version": PM_RECOMMENDATIONS[rid],
                "review_events_recorded": 0,
                "revision_relationship": "revises the PB-002E merged candidate, which revised the 0.1.0 pilot record; the earlier candidates and their rights records stay as history",
                "rights_review": {"version": RIGHTS_REVIEW_VERSION},
            }
        )
    return rows


# ----------------------------------------------------------------------------- build
def _frozen(review_dir: Path) -> dict[str, Any] | None:
    first = review_dir / "MELIES-PB-002F-FIRST-PUBLIC-BATCH.sha256"
    full = review_dir / "MELIES-PB-002F-FULL-CATALOG-REVISION-PACK.sha256"
    summary_path = review_dir / "pb002f" / "summary.json"
    if os.environ.get(REBUILD_ENV) == "1" or not (first.exists() and full.exists() and summary_path.exists()):
        return None
    summary = _load(summary_path) or {}
    summary["frozen"] = True
    summary["first_batch_pack_sha256"] = first.read_text(encoding="utf-8").strip()
    summary["full_catalog_pack_sha256"] = full.read_text(encoding="utf-8").strip()
    return summary


def historical_state(root: Path) -> dict[str, bool]:
    expected = dict(HISTORICAL_PACKS)
    expected[PB002E_PACK] = PB002E_SHA256
    state = {}
    for name, digest in expected.items():
        path = root / "build" / "review" / name
        state[name] = path.exists() and hashlib.sha256(path.read_bytes()).hexdigest() == digest
    return state


def build_pb002f(root: Path, review_dir: Path | None = None, write_public: bool = True) -> dict[str, Any]:
    """Build both packages. With the default review directory a sealed build is returned frozen."""
    review = review_dir or (root / "build" / "review")
    if review_dir is None:
        frozen = _frozen(review)
        if frozen:
            return frozen
    inputs = load_inputs(root)
    if inputs is None:
        return {"available": False, "reason": "private PB-002F content is missing", "verdict": "BLOCKED"}
    sources = _sources(root)
    private_rows = _private_rows(root)
    cache = _cache_texts(root)
    pilots, actions, styles = inputs["pilots"], inputs["actions"], inputs["styles"]
    all_records = {record["id"]: record for record in pilots + actions}
    known_ids = set(all_records)
    overlaps = private_overlap(root, pilots + actions)
    name_hits = {item["original_id"]: item["private_ids"] for item in overlaps}

    register = claim_register(pilots + actions, sources)
    unresolved = [row["claim_id"] for row in register if not row["resolves"]]
    rights = rights_rows(inputs, sources, cache, private_rows, name_hits)
    technical = technical_rows(root, inputs, sources, private_rows, known_ids)
    hashes = {rid: hash_row(record) for rid, record in all_records.items()}
    style_hashes = {style["id"]: stable_record_sha256(style) for style in styles}

    registry_ids = set(sources)
    pilot_audit = audit_records(pilots, registry_ids, known_ids, known_ids)
    action_audit = audit_records(actions, registry_ids, known_ids, known_ids)
    relations = relation_audit(inputs, all_records)
    relation_stats = current_relation_stats(all_records)
    identities = identity_rows(inputs)
    versions = version_table(inputs, register)
    matrix = approval_matrix(inputs["first"])
    reconciliation = evidence_reconciliation(inputs, sources, register)
    historical = historical_state(root)

    first_members: dict[str, str] = {}
    for rid in FIRST_BATCH:
        record = inputs["first"][rid]
        h = hashes[rid]
        base = f"records/{rid}"
        notes = list(record["revision"].get("change_notes") or [item["note"] for item in record["version_history"] if item.get("version") == RECORD_VERSION])
        rights_row = next(row for row in rights if row["asset_id"] == rid)
        tech_row = next(row for row in technical if row["record_id"] == rid)
        first_members[f"{base}/final-candidate.json"] = _text(record)
        first_members[f"{base}/L1-component.json"] = component_text(record, "L1")
        first_members[f"{base}/L2-component.json"] = component_text(record, "L2")
        first_members[f"{base}/review-summary.md"] = record_markdown(record, h, PM_RECOMMENDATIONS[rid], notes)
        first_members[f"{base}/claims.json"] = _text({"claims": [row for row in register if row["record_id"] == rid]})
        first_members[f"{base}/rights-review.json"] = _text(rights_row)
        first_members[f"{base}/technical-recommendation.json"] = _text(
            {
                "diagnostics": tech_row,
                "pm_recommendation_on_prior_version": {
                    "recommendation": PM_RECOMMENDATIONS[rid],
                    "recorded_as": "recommendation_not_event",
                    "requires_re_review_of_final_hash": True,
                },
            }
        )
        first_members[f"{base}/revision-history.json"] = _text(
            {"hashes": h, "table": next(row for row in versions if row["id"] == rid), "version_history": record["version_history"]}
        )
    for level in ("L1", "L2"):
        for review_type, _role, _allowed in REVIEW_TYPES:
            first_members[f"templates/{level}-{review_type}-templates.json"] = _text(
                {
                    "templates": [row for row in matrix if row["component"] == level and row["review_type"] == review_type],
                    "unsigned": True,
                }
            )
    first_members["templates/approval-matrix.json"] = _text({"approval_events_recorded": 0, "rows": matrix})
    first_members["templates/batch-signing-template.json"] = _text(batch_signing_template(matrix))
    first_members["templates/invalidation-semantics.json"] = _text(
        {"binding_decision": "component hash is the authorization hash; the stable full-record hash is recorded for lineage", "rules": list(INVALIDATION_RULES)}
    )
    first_members["batch/batch-manifest.json"] = _text(
        {
            "approval_events_recorded": 0,
            "ids": list(FIRST_BATCH),
            "pm_recommendations_are_not_events": True,
            "record_count": len(FIRST_BATCH),
            "record_version": RECORD_VERSION,
            "records": [{"hashes": hashes[row["id"]], "id": row["id"], "name_en": row["name_en"]} for row in versions],
        }
    )
    first_members["evidence/claim-register.json"] = _text({"claims": [row for row in register if row["record_id"] in FIRST_BATCH]})
    cited_first = {row["evidence_id"] for row in register if row["record_id"] in FIRST_BATCH and row["evidence_id"]}
    first_members["evidence/source-registry-extract.json"] = _text(_source_extract(cited_first, sources))
    first_members["README.md"] = (
        "# MELIES PB-002F first public batch (review package)\n\n"
        "This package is private review material and contains pending candidate bodies.\n"
        "It holds exactly 10 final candidates. It contains no approval events. Every template is unsigned.\n"
        "PM technical recommendations are recorded as recommendations, not events. Diagnostics are not approvals.\n"
        "L1 and L2 have separate component hashes and separate templates. D14 is not a content approval.\n"
        "SHA256SUMS.txt lists a hash for every other member. No third-party source text is included.\n"
    )
    first_members["SHA256SUMS.txt"] = "".join(f"{_sha(first_members[name])}  {name}\n" for name in sorted(first_members))

    full_members: dict[str, str] = {
        "README.md": (
            "# MELIES PB-002F full catalog revision package\n\n"
            "Private review material with pending candidate bodies and no approval events.\n"
            f"Records: {len(pilots)} general candidates and {len(actions)} action records. Style profiles: {len(styles)}.\n"
            "The PB-002E rights records are history and are not reused: every rights record here is bound to the PB-002F hashes.\n"
            "SHA256SUMS.txt lists a hash for every other member. No third-party source text is included.\n"
        ),
        "audit/content-audit.json": _text({"actions": action_audit["counts"], "diagnostics_are_not_approval": True, "pilots": pilot_audit["counts"]}),
        "audit/relation-audit.json": _text(relations),
        "audit/semantic-identity.json": _text({"identities": identities, "relation_stats": relation_stats}),
        "catalog/action-records-v3.json": _text({"records": actions}),
        "catalog/pilot-records-v2.json": _text({"records": pilots}),
        "catalog/style-profiles-v3.json": _text({"styles": styles}),
        "evidence/claim-register.json": _text({"claim_count": len(register), "claims": register}),
        "evidence/evidence-reconciliation.json": _text(reconciliation),
        "evidence/source-registry-extract.json": _text(_source_extract({row["evidence_id"] for row in register if row["evidence_id"]}, sources)),
        "hashes/record-hashes.json": _text({"records": hashes, "styles": style_hashes}),
        "history/historical-packs.json": _text({"expected": {**HISTORICAL_PACKS, PB002E_PACK: PB002E_SHA256}, "unchanged": historical}),
        "review/technical-recommendations.json": _text({"recommendations_are_not_approvals": True, "rows": technical}),
        "rights/individual-rights-review-records.json": _text({"records": rights, "version": RIGHTS_REVIEW_VERSION}),
        "versions/first-batch-version-table.json": _text({"rows": versions}),
    }
    full_members["SHA256SUMS.txt"] = "".join(f"{_sha(full_members[name])}  {name}\n" for name in sorted(full_members))

    review.mkdir(parents=True, exist_ok=True)
    first_digest = _zip(review / PACK_FIRST, first_members)
    full_digest = _zip(review / PACK_FULL, full_members)
    (review / "MELIES-PB-002F-FIRST-PUBLIC-BATCH.sha256").write_text(first_digest + "\n", encoding="utf-8")
    (review / "MELIES-PB-002F-FULL-CATALOG-REVISION-PACK.sha256").write_text(full_digest + "\n", encoding="utf-8")

    term_counts: dict[str, int] = {}
    for record in actions:
        term_counts[record["term_classification"]] = term_counts.get(record["term_classification"], 0) + 1
    kinds: dict[str, int] = {}
    for row in identities:
        kinds[row["classification"]] = kinds.get(row["classification"], 0) + 1
    ready = (
        not unresolved
        and not relation_stats["unresolved_targets"]
        and not relation_stats["outside_vocabulary"]
        and not relation_stats["missing_inverse"]
        and all(value == 0 for value in pilot_audit["counts"].values())
        and all(value == 0 for value in action_audit["counts"].values())
        and all(historical.values())
        and len(rights) == len(pilots) + len(actions) + len(styles)
    )
    verdict = "FIRST_PUBLIC_BATCH_READY_FOR_OWNER_APPROVAL" if ready else "REVISION_REQUIRED"
    summary = {
        "action_audit": action_audit["counts"],
        "action_records": len(actions),
        "approval_events_recorded": 0,
        "claim_rows": len(register),
        "evidence_register_version": EVIDENCE_REGISTER_VERSION,
        "first_batch": len(FIRST_BATCH),
        "first_batch_pack_sha256": first_digest,
        "full_catalog_pack_sha256": full_digest,
        "general_candidates": len(pilots),
        "historical_packs_unchanged": all(historical.values()),
        "identity_classification_counts": dict(sorted(kinds.items())),
        "new_stable_ids": sorted(MOVED_CONCEPTS.values()),
        "pilot_audit": pilot_audit["counts"],
        "publication_eligible": 0,
        "record_version": RECORD_VERSION,
        "relation_audit": relations["counts"],
        "relation_stats": relation_stats,
        "rights_records": len(rights),
        "rights_review_version": RIGHTS_REVIEW_VERSION,
        "style_profiles": len(styles),
        "term_classification": dict(sorted(term_counts.items())),
        "unresolved_claims": unresolved,
        "verdict": verdict,
    }
    out = review / "pb002f"
    out.mkdir(parents=True, exist_ok=True)
    dump_json(out / "summary.json", summary)
    if write_public:
        _write_public(root, inputs, summary, identities, relations, relation_stats, versions, reconciliation, rights, pilot_audit, action_audit)
    return summary


# ----------------------------------------------------------------------------- public reports
def _write_public(
    root: Path,
    inputs: dict[str, Any],
    summary: dict[str, Any],
    identities: list[dict[str, Any]],
    relations: dict[str, Any],
    relation_stats: dict[str, Any],
    versions: list[dict[str, Any]],
    reconciliation: dict[str, Any],
    rights: list[dict[str, Any]],
    pilot_audit: dict[str, Any],
    action_audit: dict[str, Any],
) -> None:
    verdict = summary["verdict"]
    names = {record["id"]: record["name_en"] for record in inputs["actions"]}
    new_ids = [
        {"id": new, "name": names[new], "pb002e_location": old}
        for old, new in sorted(MOVED_CONCEPTS.items(), key=lambda item: item[1])
    ]
    dump_json(
        root / "reports" / "semantic-identity-audit.json",
        {
            "action_records": summary["action_records"],
            "audit_version": "1.0.0",
            "checks": {
                "alias_of_between_different_concepts": relation_stats["alias_of_rows"],
                "historical_ids_preserved": [row["historical_id"] for row in identities]
                == [f"MCO-ACN-{number:04d}" for number in range(1, 31)],
                "relations_outside_vocabulary": len(relation_stats["outside_vocabulary"]),
                "unresolved_relation_targets": len(relation_stats["unresolved_targets"]),
            },
            "classification_counts": summary["identity_classification_counts"],
            "current_relations": relation_stats,
            "diagnostic_only": True,
            "historical_identities": identities,
            "new_stable_ids": new_ids,
            "relation_audit": relations,
            "relation_vocabulary": list(RELATION_VOCABULARY),
            "verdict": verdict,
        },
    )
    dump_json(
        root / "reports" / "publication-version-reconciliation.json",
        {
            "approval_events_recorded": 0,
            "baseline_head": BASELINE_HEAD,
            "binding_decision": {
                "authorization_hash": "component",
                "legacy_content_sha256_note": "Kept for compatibility with earlier packages. It changes when a status mirror inside knowledge_components changes, so it is not used for new events.",
                "lineage_hash": "stable_record",
            },
            "invalidation_semantics": list(INVALIDATION_RULES),
            "record_version": RECORD_VERSION,
            "records": versions,
        },
    )
    old = {row["asset_id"] for row in (inputs["pb002e_rights"] or {}).get("records", [])}
    dump_json(
        root / "reports" / "rights-review-reconciliation.json",
        {
            "approval_events_recorded": 0,
            "evidence_reconciliation": reconciliation,
            "higgsfield_d11": {
                "decision": "D11",
                "license_scope": "unverified",
                "redistribution_of_unverified_materials": False,
                "references_retained": True,
                "source_id": "SRC-003",
            },
            "legal_caveat": LEGAL_CAVEAT,
            "pb002e_rights_records_kept_as_history": len(old),
            "pb002f_rights_records": len(rights),
            "records": [
                {
                    "asset_id": row["asset_id"],
                    "asset_type": row["asset_type"],
                    "bound_stable_sha256": row["bound_hashes"]["stable_record_sha256"],
                    "current_publication_status": "withheld",
                    "current_rights_status": "pending_review",
                    "supersedes_pb002e_record": row["supersedes"] is not None,
                }
                for row in rights
            ],
            "rights_review_version": RIGHTS_REVIEW_VERSION,
        },
    )
    dump_json(
        root / "reports" / "content-quality-pb002f.json",
        {
            "action_after": action_audit["counts"],
            "approval": False,
            "claim_rows": summary["claim_rows"],
            "diagnostic_only": True,
            "pilot_after": pilot_audit["counts"],
            "term_classification": summary["term_classification"],
        },
    )
    dump_json(
        root / "knowledge" / "original" / "action" / "index.json",
        {
            "body_withheld": True,
            "candidates": [{"category_id": "ACN", "id": record["id"], "rights_status": "pending_review"} for record in inputs["actions"]],
            "record_version": RECORD_VERSION,
        },
    )
    dump_json(
        root / "knowledge" / "original" / "styles" / "pending-index.json",
        {
            "body_withheld": True,
            "identity_registration": "D10",
            "styles": [
                {
                    "content_publication": "withheld",
                    "id": style["id"],
                    "identity_registered": True,
                    "rights_status": "pending_review",
                    "title": style["title"],
                }
                for style in inputs["styles"]
            ],
        },
    )
    _write_markdown(root, summary, identities, versions, new_ids, verdict)


def _write_markdown(
    root: Path,
    summary: dict[str, Any],
    identities: list[dict[str, Any]],
    versions: list[dict[str, Any]],
    new_ids: list[dict[str, Any]],
    verdict: str,
) -> None:
    lines = [
        "# Semantic ID migration (PB-002F)",
        "",
        "Stable IDs keep stable meanings. Each historical action ID returns to the concept it was created for. A concept researched later receives its own new ID.",
        "This report lists identities and statuses only. It carries no candidate body text.",
        "",
        "## Historical IDs",
        "",
        "| ID | Historical name (PB-002D) | PB-002E name | PB-002F name | Result |",
        "| --- | --- | --- | --- | --- |",
    ]
    for row in identities:
        lines.append(f"| {row['historical_id']} | {row['historical_name']} | {row['pb002e_name']} | {row['pb002f_name']} | {row['classification']} |")
    lines += ["", "## New stable IDs", "", "| New ID | Name | PB-002E location of the concept |", "| --- | --- | --- |"]
    for row in new_ids:
        lines.append(f"| {row['id']} | {row['name']} | {row['pb002e_location']} |")
    lines += [
        "",
        f"Action records: {summary['action_records']} (30 historical IDs plus {len(new_ids)} new IDs). General candidates: {summary['general_candidates']}.",
        "Both concepts are retained wherever a drift was found. No two different concepts are treated as aliases.",
        "Owner decisions D08 (ACN-0018 and ACN-0019 kept as specialized concepts) and D09 (Follow Through and Overlapping Action kept separate but related) are applied.",
        "",
        "## Encoding safeguards",
        "",
        "A PowerShell Get-Content to Set-Content round trip without an explicit encoding once corrupted Traditional Chinese in a private build file during PB-002E.",
        "Authoring and build files are written with the editor tools or with Python using encoding='utf-8'. They are never piped through Get-Content, Set-Content, Out-File, here-strings, or -replace.",
        "tests/test_pb002f.py includes a UTF-8 round-trip check over the Traditional Chinese fields of the repaired catalog.",
        "",
        f"Verdict: {verdict}. No approval of any record is implied.",
        "",
    ]
    dump_text(root / "reports" / "semantic-id-migration.md", "\n".join(lines))
    tech = [
        "# First public batch technical review (PB-002F)",
        "",
        "This report lists which mandatory corrections were applied to each of the ten records and the hashes of the final versions.",
        "It is not a review decision. PM technical recommendations on the previous version are recommendations only and need re-review against the final hashes below.",
        "No review event has been recorded. All technical, rights, and publication statuses stay pending.",
        "",
        "| ID | Name | Prior PM recommendation | L1 SHA-256 | L2 SHA-256 |",
        "| --- | --- | --- | --- | --- |",
    ]
    for row in versions:
        tech.append(f"| {row['id']} | {row['name_en']} | {row['pm_recommendation_on_prior_version']} | {row['component_hashes']['L1']} | {row['component_hashes']['L2']} |")
    tech += [
        "",
        "## Corrections applied",
        "",
        "- Pan: removed the horizon-slides-sideways implication, described changing horizontal composition and rotation in place.",
        "- Tilt: separated the direction of viewing motion from the rotation axis and removed the vertical-lines claim.",
        "- Dolly: described viewpoint displacement and conditional parallax, any path, and the difference from a zoom.",
        "- Zoom: separated focal length, field of view, and magnification from viewpoint-dependent perspective.",
        "- Long shot: separated full-figure framing, extreme long shots, and establishing views.",
        "- Close-up: shallow focus and a blurred background are optional.",
        "- Depth of field: acceptable sharpness (circle of confusion), comparison conditions, and focus-distance assumptions.",
        "- Eye-level angle: removed the horizon requirement, defined subject-relative height, separated height from facing direction.",
        "- Medium shot and Rack focus: kept the valid definitions, reviewed the optional constraints, improved the prompts.",
        "- All ten: the verification caveat moved from the prompt into prompt_caveat, and a second prompt was added.",
        "",
        "Model effects remain untested and heuristic. No L3 evidence exists, which does not block L1.",
        "",
    ]
    dump_text(root / "reports" / "first-public-batch-technical-review.md", "\n".join(tech))
    accept = [
        "# PB-002F acceptance",
        "",
        f"Verdict: {verdict}.",
        "",
        "This report does not approve technical review, rights, or publication.",
        f"Action records: {summary['action_records']}. General candidates: {summary['general_candidates']}. Style identities registered: 6 (STY-15 to STY-20).",
        f"Claim-level evidence rows: {summary['claim_rows']}. Unresolved evidence ids: {len(summary['unresolved_claims'])}.",
        f"Individual rights-review records bound to PB-002F hashes: {summary['rights_records']}. Rights approved: 0.",
        "Approval events recorded: 0. Publication eligible: 0. Actually published: 0.",
        f"First-batch package SHA-256: {summary['first_batch_pack_sha256']}.",
        f"Full-catalog revision package SHA-256: {summary['full_catalog_pack_sha256']}.",
        f"Historical packages unchanged: {summary['historical_packs_unchanged']}.",
        "Diagnostics are not approval. A clean diagnostic result does not show technical correctness or rights clearance.",
        "",
    ]
    dump_text(root / "reports" / "pm-acceptance-pb002f.md", "\n".join(accept))
