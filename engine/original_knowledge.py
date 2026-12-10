# SPDX-License-Identifier: Apache-2.0
"""Original-catalog gates. Pending drafts stay out of public exports."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from engine.jsonio import dump_json, load_json
from engine.original_records import ORIGINAL_CATEGORIES, expected_category, pilot_records
from engine.review_workflow import content_sha256

try:
    import jsonschema
except ImportError:  # pragma: no cover - CI installs the extra
    jsonschema = None


def taxonomy_document() -> dict[str, Any]:
    return {
        "categories": list(ORIGINAL_CATEGORIES),
        "category_count": len(ORIGINAL_CATEGORIES),
        "expansion": "allowed",
        "id_namespace": "MCO-{category}-{number}",
        "preserved_source_taxonomy": "knowledge/taxonomy.json",
        "schema_version": "1.0.0",
        "targets_are_not_counts": {
            "100": "future_batch_after_pilot_acceptance",
            "250": "future_target",
            "500": "future_target",
            "1000": "future_target",
        },
    }


def publication_blockers(record: dict[str, Any]) -> list[str]:
    """Return reasons a record must stay out of the public catalog."""
    blockers: list[str] = []
    if not record.get("provenance"):
        blockers.append("missing provenance")
    if not record.get("research_evidence"):
        blockers.append("missing research evidence")
    if record.get("technical_verification_status") != "reviewed":
        blockers.append("technical content is not reviewed")
    if record.get("originality_status") != "resolved":
        blockers.append("originality is not resolved")
    if record.get("rights_status") != "approved":
        blockers.append("rights status is not approved")
    if record.get("publication_status") != "approved":
        blockers.append("publication status is not approved")
    if record.get("license") != "CC-BY-4.0":
        blockers.append("CC BY 4.0 is not recorded")
    if record.get("human_review") is not True:
        blockers.append("human review is required")
    if record.get("generation_method") == "agent_draft" and record.get("human_review") is not True:
        blockers.append("an agent draft is not automatically rights-cleared")
    if record.get("model_verification_status") == "claimed_without_evidence":
        blockers.append("model evidence was claimed without a record")
    return blockers


def is_publicly_eligible(record: dict[str, Any]) -> bool:
    return not publication_blockers(record)


def published_records(records: list[dict[str, Any]] | None = None) -> list[dict[str, Any]]:
    rows = pilot_records() if records is None else records
    return [record for record in rows if is_publicly_eligible(record)]


def schema_errors(root: Path, records: list[dict[str, Any]] | None = None) -> list[str]:
    if jsonschema is None:
        return ["jsonschema is not installed"]
    schema = load_json(root / "schemas" / "original-technique.schema.json")
    validator = jsonschema.Draft202012Validator(schema)
    errors: list[str] = []
    for record in pilot_records() if records is None else records:
        for issue in validator.iter_errors(record):
            errors.append(f"{record.get('id')}: {issue.message}")
    return errors


def duplicate_groups(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    grouped: dict[str, list[str]] = {}
    for record in records:
        key = " ".join(str(record.get("name_en") or "").casefold().split())
        grouped.setdefault(key, []).append(str(record.get("id")))
    return [
        {"ids": sorted(ids), "name_key": key}
        for key, ids in sorted(grouped.items())
        if key and len(ids) > 1
    ]


def id_errors(records: list[dict[str, Any]]) -> list[str]:
    errors: list[str] = []
    seen: set[str] = set()
    categories = {item["category_id"] for item in ORIGINAL_CATEGORIES}
    for record in records:
        technique_id = str(record.get("id") or "")
        if technique_id in seen:
            errors.append(f"duplicate id {technique_id}")
        seen.add(technique_id)
        parts = technique_id.split("-")
        if len(parts) != 3 or parts[0] != "MCO" or parts[1] not in categories:
            errors.append(f"id namespace {technique_id}")
        elif record.get("category_id") not in {parts[1], expected_category(technique_id)}:
            errors.append(f"{technique_id} category does not match its id")
    return errors


def private_overlap(root: Path, records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Match normalized names to private ids only. Source labels are not returned."""
    path = root / "build" / "private" / "src001" / "techniques.json"
    if not path.exists():
        return []
    private_rows = load_json(path)
    by_name: dict[str, list[str]] = {}
    for row in private_rows:
        key = " ".join(str(row.get("name_en") or "").casefold().split())
        if key:
            by_name.setdefault(key, []).append(str(row.get("id")))
    overlaps = []
    for record in records:
        key = " ".join(str(record.get("name_en") or "").casefold().split())
        hits = sorted(by_name.get(key, []))
        if hits:
            overlaps.append({"original_id": record["id"], "private_ids": hits})
    return overlaps


PUBLIC_INDEX_PATH = Path(__file__).resolve().parents[1] / "knowledge" / "original" / "techniques" / "catalog.json"


def public_index_rows() -> list[dict[str, Any]]:
    """Identity and status rows from the tracked public index. Bodies are never in these rows."""
    if not PUBLIC_INDEX_PATH.exists():
        return []
    return list(load_json(PUBLIC_INDEX_PATH).get("records") or [])


def coverage(records: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    """Counts. Without the gitignored catalog the tracked public index supplies the same counts.

    Exports must not depend on whether private candidate bodies exist on the machine that builds them.
    """
    rows = (pilot_records() or public_index_rows()) if records is None else records
    by_category = {item["category_id"]: 0 for item in ORIGINAL_CATEGORIES}
    for record in rows:
        by_category[str(record["category_id"])] = by_category.get(str(record["category_id"]), 0) + 1
    reviewed = sum(1 for record in rows if record.get("technical_verification_status") == "reviewed")
    rights_approved = sum(1 for record in rows if record.get("rights_status") == "approved")
    published = len(published_records(rows))
    return {
        "by_category": by_category,
        "original_candidate_count": len(rows),
        "published_count": published,
        "rights_approved_count": rights_approved,
        "target_100_is_not_a_count": True,
        "technically_reviewed_count": reviewed,
        "unresolved_count": len(rows) - published,
    }


def review_queues(records: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    rows = pilot_records() if records is None else records
    technical = [
        {"id": record["id"], "status": "pending_review"}
        for record in rows
        if record.get("technical_verification_status") != "reviewed"
    ]
    rights = [
        {"id": record["id"], "status": "pending_review"}
        for record in rows
        if not is_publicly_eligible(record)
    ]
    return {"rights": rights, "technical": technical}


_INDEX_KEYS = (
    "category_id",
    "generation_method",
    "human_review",
    "id",
    "license",
    "originality_status",
    "provenance",
    "publication_status",
    "research_evidence",
    "rights_status",
    "technical_verification_status",
)


def public_index_row(record: dict[str, Any]) -> dict[str, Any]:
    """Publish the identity and the content hash. The body stays gitignored."""
    row = {key: record.get(key) for key in _INDEX_KEYS}
    row["body_withheld"] = True
    row["content_sha256"] = content_sha256(record)
    return row


def write_original_outputs(root: Path) -> dict[str, Any]:
    records = pilot_records()
    dump_json(root / "knowledge" / "original" / "taxonomy.json", taxonomy_document())
    dump_json(
        root / "knowledge" / "original" / "techniques" / "catalog.json",
        {
            "body_location": "build/private/original/pilot-records.json",
            "body_published": False,
            "catalog": "original",
            "public_eligible_count": len(published_records(records)),
            "records": [public_index_row(record) for record in records],
            "schema_version": "1.1.0",
        },
    )
    queues = review_queues(records)
    dump_json(root / "knowledge" / "original" / "review" / "technical-queue.json", {"queue": queues["technical"]})
    dump_json(root / "knowledge" / "original" / "review" / "rights-queue.json", {"queue": queues["rights"]})
    dump_json(
        root / "knowledge" / "original" / "review" / "events.json",
        {
            "events": [],
            "note": "No approval events exist. A self-score is not an event. D05 is not a record approval.",
            "schema_version": "1.0.0",
        },
    )
    report = coverage(records)
    report["internal_duplicate_groups"] = duplicate_groups(records)
    dump_json(root / "reports" / "knowledge-coverage.json", report)
    overlaps = private_overlap(root, records)
    evidence = root / "build" / "evidence"
    evidence.mkdir(parents=True, exist_ok=True)
    dump_json(
        evidence / "original-private-overlap.json",
        {
            "note": "Private ids only. Source labels are omitted. This file is gitignored.",
            "overlap_count": len(overlaps),
            "overlaps": overlaps,
        },
    )
    dump_json(
        root / "reports" / "originality-audit.json",
        {
            "agent_drafts_auto_approved": 0,
            "internal_duplicate_groups": duplicate_groups(records),
            "private_overlap_location": "build/evidence/original-private-overlap.json",
            "private_overlap_published": False,
            "source_descriptions_copied": False,
            "third_party_prompts_copied": False,
        },
    )
    return report
