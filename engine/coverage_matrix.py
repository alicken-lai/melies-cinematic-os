# SPDX-License-Identifier: Apache-2.0
"""Private coverage dispositions. Public reports receive counts only."""

from __future__ import annotations

from typing import Any

DISPOSITIONS = (
    "INDEPENDENT_KNOWLEDGE_CANDIDATE",
    "COVERED_BY_EXISTING_ORIGINAL_RECORD",
    "ALIAS_CANDIDATE",
    "VARIANT_CANDIDATE",
    "COMPOSITE_TECHNIQUE",
    "DUPLICATE",
    "RESEARCH_REQUIRED",
    "RIGHTS_RESTRICTED",
    "UNRESOLVED",
)


def _key(value: str) -> str:
    return " ".join(value.casefold().split())


def source_disposition(row: dict[str, Any], original_names: dict[str, list[str]], seen: set[str]) -> dict[str, Any]:
    name = str(row.get("name_en") or "")
    key = _key(name)
    if row.get("aliases"):
        disposition = "ALIAS_CANDIDATE"
    elif key and key in seen:
        disposition = "DUPLICATE"
    elif "/" in name:
        disposition = "COMPOSITE_TECHNIQUE"
    elif key in original_names:
        disposition = "COVERED_BY_EXISTING_ORIGINAL_RECORD"
    elif row.get("variants"):
        disposition = "VARIANT_CANDIDATE"
    else:
        disposition = "RESEARCH_REQUIRED"
    if key:
        seen.add(key)
    return {
        "disposition": disposition,
        "id": row.get("id"),
        "mapped_original_ids": sorted(original_names.get(key, [])),
        "slash_name": "/" in name,
    }


def extension_disposition(item: dict[str, Any], original_names: dict[str, list[str]]) -> str:
    label = _key(str(item.get("label") or ""))
    status = item.get("status")
    if status == "unresolved_group_member":
        return "VARIANT_CANDIDATE"
    if label in original_names:
        return "COVERED_BY_EXISTING_ORIGINAL_RECORD"
    if status == "proposed_equivalent":
        return "ALIAS_CANDIDATE"
    if status == "candidate_extension":
        return "RESEARCH_REQUIRED"
    return "UNRESOLVED"
