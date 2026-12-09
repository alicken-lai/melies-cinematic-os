# SPDX-License-Identifier: Apache-2.0
"""Public skeletons authored from the owner identity list. No prompt bodies."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from engine.constants import CATEGORIES, STYLES
from engine.jsonio import dump_json
from engine.rights import unlicensed_fields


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
        ],
    }
    registry.update(unlicensed_fields("SRC-002", "source_identity_label_unlicensed"))
    dump_json(root / "styles" / "registry.json", registry)
    for style_id, title in STYLES:
        dump_json(
            root / "styles" / "profiles" / f"{style_id}.json",
            style_profile(style_id, title, refs_by_style.get(style_id)),
        )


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
