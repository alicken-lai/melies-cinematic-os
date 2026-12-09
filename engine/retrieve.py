# SPDX-License-Identifier: Apache-2.0
"""Deterministic retrieval. Public search never reads the private index."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from engine.catalog import catalog_document
from engine.constants import CATEGORIES
from engine.jsonio import load_json
from engine.original_knowledge import pilot_records, published_records

AVAILABILITY_WARNING = (
    "No approved public technique is available for this request. "
    "No substitute technique was fabricated."
)


def load_private_records(root: Path) -> list[dict[str, Any]]:
    path = root / "build" / "private" / "src001" / "techniques.json"
    if not path.exists():
        raise FileNotFoundError("private technique index is missing; run audit first")
    return list(load_json(path)) + [_as_search_record(record) for record in pilot_records()]


def _as_search_record(record: dict[str, Any]) -> dict[str, Any]:
    return {
        "category_id": record.get("category_id"),
        "id": record.get("id"),
        "name_en": record.get("name_en"),
        "name_zh_tw": record.get("name_zh_tw"),
        "prompt_fragment": record.get("definition_en"),
        "provenance": record.get("provenance"),
        "publication_status": record.get("publication_status"),
        "review_status": record.get("technical_verification_status"),
        "rights_status": record.get("rights_status"),
        "source_id": "MCO",
    }


def load_public_records(root: Path) -> list[dict[str, Any]]:
    catalog = load_json(root / "knowledge" / "techniques" / "catalog.json")
    approved = [record for record in list(catalog.get("records") or []) if _is_approved_public(record)]
    return approved + [_as_search_record(record) for record in published_records()]


def approved_aliases(root: Path) -> list[dict[str, Any]]:
    payload = load_json(root / "knowledge" / "aliases.json")
    return [item for item in list(payload.get("aliases") or []) if item.get("approved") is True]


def _is_approved_public(record: dict[str, Any]) -> bool:
    return record.get("rights_status") == "approved" and record.get("publication_status") == "licensed_publication"


def _category_id(value: str | None) -> str | None:
    if not value:
        return None
    token = value.casefold()
    for spec in CATEGORIES:
        if token in {str(spec["category_id"]).casefold(), str(spec["slug"]).casefold()}:
            return str(spec["category_id"])
    return None


def _blob(record: dict[str, Any]) -> str:
    return " ".join(
        str(record.get(field) or "")
        for field in ("id", "name_en", "name_zh_tw", "category_id", "prompt_fragment")
    ).casefold()


def rank_records(
    records: list[dict[str, Any]],
    *,
    query: str = "",
    category: str | None = None,
    emotional_intent: str | None = None,
    cinematic_purpose: str | None = None,
    limit: int = 20,
    approved_alias_rows: list[dict[str, Any]] | None = None,
) -> list[dict[str, Any]]:
    """Rank with a stable id tie-break. The score is a heuristic, not a measured effect."""
    category_id = _category_id(category)
    alias_to_ids: dict[str, set[str]] = {}
    for item in approved_alias_rows or []:
        if item.get("approved") is True and item.get("alias") and item.get("technique_id"):
            alias_to_ids.setdefault(str(item["alias"]).casefold(), set()).add(str(item["technique_id"]))
    tokens = [
        part.casefold().strip()
        for part in (query, emotional_intent, cinematic_purpose)
        if part and str(part).strip()
    ]
    scored: list[tuple[int, str, dict[str, Any]]] = []
    for record in records:
        if category_id and str(record.get("category_id")) != category_id:
            continue
        technique_id = str(record.get("id") or "")
        blob = _blob(record)
        if tokens and not all(
            token in blob or token == technique_id.casefold() or technique_id in alias_to_ids.get(token, set())
            for token in tokens
        ):
            continue
        folded = query.casefold().strip()
        score = 1
        if folded:
            if technique_id.casefold() == folded:
                score = 100
            elif str(record.get("name_en") or "").casefold() == folded:
                score = 80
            elif technique_id in alias_to_ids.get(folded, set()):
                score = 70
            elif folded in blob:
                score = 30
        scored.append((score, technique_id, record))
    scored.sort(key=lambda item: (-item[0], item[1]))
    return [_public_hit(record, score) for score, _technique_id, record in scored[: max(limit, 0)]]


def _public_hit(record: dict[str, Any], score: int) -> dict[str, Any]:
    source_refs = list(record.get("source_refs") or [])
    source_id = None
    if source_refs:
        source_id = source_refs[0].get("source_id")
    return {
        "category_id": record.get("category_id"),
        "compatibility_status": record.get("compatibility_status") or "not_claimed",
        "id": record.get("id"),
        "name_en": record.get("name_en"),
        "provenance": record.get("provenance") or source_id,
        "rank_score": score,
        "ranking_status": "deterministic_heuristic_not_experimentally_validated",
        "rights_status": record.get("rights_status"),
        "source_id": record.get("source_id") or source_id,
        "verification_status": record.get("review_status") or "unknown",
    }


def retrieve(
    root: Path,
    *,
    query: str = "",
    category: str | None = None,
    limit: int = 20,
    private: bool = False,
    emotional_intent: str | None = None,
    cinematic_purpose: str | None = None,
    compatible_style: str | None = None,
) -> dict[str, Any]:
    if category and _category_id(category) is None:
        return {"availability_warning": None, "hits": [], "ok": False, "private": private, "error": "unknown category"}
    records = load_private_records(root) if private else load_public_records(root)
    alias_rows = approved_aliases(root)
    hits = rank_records(
        records,
        query=query,
        category=category,
        emotional_intent=emotional_intent,
        cinematic_purpose=cinematic_purpose,
        limit=limit,
        approved_alias_rows=alias_rows,
    )
    warning = None
    if not private and not hits:
        warning = AVAILABILITY_WARNING
    style_note = None
    if compatible_style:
        style_note = {
            "compatibility_status": "proposal",
            "note": "Unreviewed style compatibility is a proposal, not an approved mapping.",
            "style_id": compatible_style,
        }
    return {
        "alias_resolution": "approved_aliases_only",
        "approved_alias_count": len(alias_rows),
        "availability_warning": warning,
        "catalog": catalog_document(root),
        "compatible_style": style_note,
        "hits": hits,
        "ok": True,
        "private": private,
        "private_fallback": False,
    }


def get_technique(root: Path, technique_id: str, *, private: bool = False) -> dict[str, Any]:
    records = load_private_records(root) if private else load_public_records(root)
    found = next((record for record in records if str(record.get("id")) == technique_id), None)
    if found is None:
        return {
            "availability_warning": None if private else AVAILABILITY_WARNING,
            "found": False,
            "id": technique_id,
            "ok": True,
            "private": private,
        }
    return {"found": True, "ok": True, "private": private, "record": _public_hit(found, 100)}


def get_style(root: Path, style_id: str) -> dict[str, Any]:
    path = root / "styles" / "profiles" / f"{style_id}.json"
    if not path.exists():
        return {"found": False, "id": style_id, "ok": True}
    profile = load_json(path)
    return {
        "candidate_technique_status": profile.get("candidate_technique_status"),
        "compatibility_status": "proposal" if not profile.get("candidate_technique_ids") else "unreviewed_proposal",
        "found": True,
        "id": style_id,
        "ok": True,
        "provenance": profile.get("provenance"),
        "rights_status": profile.get("rights_status"),
        "source_id": profile.get("source_id"),
        "title_en": profile.get("title_en"),
        "verification_status": profile.get("review_status"),
    }
