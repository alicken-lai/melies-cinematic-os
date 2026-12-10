# SPDX-License-Identifier: Apache-2.0
"""Versioned knowledge catalog. Counts stay separate and are not filled in."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from engine.jsonio import load_json
from engine.original_knowledge import coverage

CATALOG_VERSION = "0.2.0"
SCHEMA_VERSION = "1.0.0"
EDITION = "v0.2.0"


TERMINOLOGY_SOURCE = Path("knowledge") / "original" / "terminology.json"


def knowledge_status_counts(root: Path) -> dict[str, Any]:
    """Counts from tracked files only, so a clean checkout builds the same export."""
    path = root / TERMINOLOGY_SOURCE
    counts = dict(load_json(path)["counts"]) if path.exists() else {}
    approved_components = counts.get("approved_l1_components", 0) + counts.get("approved_l2_components", 0)
    return {
        "approved_l1_components": counts.get("approved_l1_components", 0),
        "approved_l2_components": counts.get("approved_l2_components", 0),
        "approved_style_profiles": counts.get("approved_style_profiles", 0),
        "locally_exported_knowledge_components": approved_components,
        "private_candidates_with_pending_bodies": counts.get("private_candidates_with_pending_bodies", 0),
        "registered_style_identities": counts.get("registered_style_identities", 0),
        "registered_terminology_entries": counts.get("registered_terminology_entries", 0),
        "remotely_published_knowledge_components": 0,
        "verified_l3_components": counts.get("verified_l3_components", 0),
    }


def _sha256(payload: dict[str, Any]) -> str:
    raw = json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def catalog_document(root: Path) -> dict[str, Any]:
    taxonomy = load_json(root / "knowledge" / "taxonomy.json")
    registry = load_json(root / "styles" / "registry.json")
    aliases = load_json(root / "knowledge" / "aliases.json")
    supplementary = load_json(root / "knowledge" / "supplementary" / "index.json")
    techniques = load_json(root / "knowledge" / "techniques" / "catalog.json")
    google = load_json(root / "adapters" / "google-flow" / "capabilities.json")
    agnostic = load_json(root / "adapters" / "model-agnostic" / "capabilities.json")
    styles = list(registry.get("styles") or [])
    approved_styles = [item["id"] for item in styles if item.get("rights_status") == "approved"]
    approved_techniques = [
        record for record in list(techniques.get("records") or []) if record.get("rights_status") == "approved"
    ]
    capability_values = {str(google.get("status")), str(agnostic.get("status"))}
    if capability_values == {"capability_unverified"}:
        capability_status = "capability_unverified"
    elif "capability_unverified" in capability_values:
        capability_status = "mixed"
    else:
        capability_status = "recorded"
    approved_count = len(approved_techniques)
    original = coverage()
    document: dict[str, Any] = {
        "approved_alias_count": aliases.get("approved_alias_count", 0),
        "approved_style_count": len(approved_styles),
        "approved_style_ids": approved_styles,
        "approved_technique_count": approved_count,
        "capability_status": capability_status,
        "catalog_version": CATALOG_VERSION,
        "category_count": len(taxonomy.get("categories") or []),
        "category_ids": [item["category_id"] for item in taxonomy.get("categories") or []],
        "data_availability": "approved_public_records_available" if approved_count else "approved_public_techniques_unavailable",
        "declared_source_entries": aliases.get("declared_heading_sum"),
        "edition": EDITION,
        "extension_candidate_count": supplementary.get("link_counts", {}).get("candidate_extension_ids"),
        "observed_source_rows": aliases.get("observed_bullet_rows"),
        "original_candidate_count": original["original_candidate_count"],
        "original_published_count": original["published_count"],
        "original_rights_approved_count": original["rights_approved_count"],
        "original_technically_reviewed_count": original["technically_reviewed_count"],
        "original_unresolved_count": original["unresolved_count"],
        "knowledge_status_counts": knowledge_status_counts(root),
        "ranking_status": "deterministic_heuristic_not_experimentally_validated",
        "rights_filter_status": "fail_closed",
        "schema_version": SCHEMA_VERSION,
        "style_identity_count": len(styles),
        "style_ids": [item["id"] for item in styles],
    }
    document["build_hash"] = _sha256(document)
    return document
