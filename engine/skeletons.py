# SPDX-License-Identifier: Apache-2.0
"""Public skeletons authored from the owner identity list. No prompt bodies."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from engine.constants import ALL_STYLES, CATEGORIES, REGISTERED_STYLES, STYLES
from engine.jsonio import dump_json
from engine.rights import OWNER, unlicensed_fields

D10_RECORD_VERSION = "0.3.0-pb002f"
D10_PROVENANCE = "project_style_identity_registered_d10"
D10_SOURCE_ID = "PROJECT-D10"
D10_STATUSES = {
    "license_status": "none_recorded",
    "model_verification_status": "capability_unverified",
    "publication_status": "withheld",
    "rights_review_status": "pending_review",
    "technical_review_status": "pending_review",
}
D10_VERSION_HISTORY = [
    {
        "approved": False,
        "date": "2026-12-09",
        "note": "Identity registered by owner decision D10. No style body, rights decision, or publication approval is implied.",
        "version": D10_RECORD_VERSION,
    }
]


def registered_style_entry(style_id: str, title: str) -> dict[str, Any]:
    """Registry row for a D10 identity. Bodies stay private; every status is separate."""
    return {
        "id": style_id,
        "label_origin": "owner_decision_d10_registered_identity",
        "license": None,
        "owner": OWNER,
        "provenance": D10_PROVENANCE,
        "record_version": D10_RECORD_VERSION,
        "review_status": "registered_identity_pending_content_review",
        "rights_evidence": None,
        "rights_status": "unknown",
        "source_id": D10_SOURCE_ID,
        "title_en": title,
        "version_history": list(D10_VERSION_HISTORY),
        **D10_STATUSES,
    }


def registered_style_profile(style_id: str, title: str) -> dict[str, Any]:
    profile = style_profile(style_id, title)
    profile.update(
        {
            "label_origin": "owner_decision_d10_registered_identity",
            "license": None,
            "owner": OWNER,
            "provenance": D10_PROVENANCE,
            "publication_status": "withheld",
            "record_version": D10_RECORD_VERSION,
            "review_status": "registered_identity_pending_content_review",
            "rights_evidence": None,
            "rights_status": "unknown",
            "source_id": D10_SOURCE_ID,
            "sources": [{"rights_status": "unknown", "source_id": D10_SOURCE_ID}],
            "version_history": list(D10_VERSION_HISTORY),
            **{key: value for key, value in D10_STATUSES.items() if key != "publication_status"},
        }
    )
    return profile


def style_profile(style_id: str, title_en: str, template_refs: list[str] | None = None) -> dict[str, Any]:
    profile = {
        "audio_dialogue_direction": None,
        "candidate_technique_ids": [],
        "candidate_technique_status": "not_fabricated",
        "color_light_material": None,
        "compatible_duration_profiles": [
            {
                "duration_ms": 15000,
                "native_support": "capability_unverified",
                "status": "editorial_target_only",
            }
        ],
        "genre": None,
        "id": style_id,
        "label_origin": "owner_handoff_identity_list",
        "medium": None,
        "narrative_tempo": None,
        "negative_constraints": [],
        "reference_policy": "reference_identity_overrides_style_defaults; do_not_claim_inspection_without_reference",
        "review_status": "skeleton",
        "rights_status": "unknown",
        "shot_pattern": None,
        "sources": [{"rights_status": "unknown", "source_id": "SRC-002"}],
        "template_version_refs": list(template_refs or []),
        "title_en": title_en,
        "title_zh": None,
        "title_zh_status": "withheld_pending_rights",
        "visual_dna": None,
    }
    fields = unlicensed_fields("SRC-002", "source_identity_label_unlicensed")
    fields.pop("review_status")
    profile.update(fields)
    return profile


def write_style_skeletons(root: Path, refs_by_style: dict[str, list[str]] | None = None) -> None:
    refs_by_style = refs_by_style or {}
    registry = {
        "id_authority": "primary_topic_list_order",
        "schema_version": "1.0.0",
        "styles": [
            {
                "id": style_id,
                "review_status": "skeleton",
                "title_en": title,
                **{
                    key: value
                    for key, value in unlicensed_fields("SRC-002", "source_identity_label_unlicensed").items()
                    if key != "review_status"
                },
            }
            for style_id, title in STYLES
        ]
        + [registered_style_entry(style_id, title) for style_id, title in REGISTERED_STYLES],
    }
    registry.update(unlicensed_fields("SRC-002", "source_identity_label_unlicensed"))
    dump_json(root / "styles" / "registry.json", registry)
    for style_id, title in STYLES:
        dump_json(
            root / "styles" / "profiles" / f"{style_id}.json",
            style_profile(style_id, title, refs_by_style.get(style_id)),
        )
    for style_id, title in REGISTERED_STYLES:
        dump_json(root / "styles" / "profiles" / f"{style_id}.json", registered_style_profile(style_id, title))
    assert [item[0] for item in ALL_STYLES] == [item["id"] for item in registry["styles"]]


def taxonomy_document(observed_by_id: dict[str, int] | None = None) -> dict[str, Any]:
    observed_by_id = observed_by_id or {}
    return {
        "authority": "source_heading_order",
        "categories": [
            {
                "category_id": spec["category_id"],
                "declared_count": spec["declared_count"],
                "observed_bullet_rows": observed_by_id.get(str(spec["category_id"])),
                "rights_status": "unknown",
                "slug": spec["slug"],
                "title_en": spec["title_en"],
            }
            for spec in CATEGORIES
        ],
        "do_not_replace_with_other_category_schemes": True,
        "schema_version": "1.0.0",
        **unlicensed_fields("SRC-001", "source_structure_or_counts_only"),
    }
