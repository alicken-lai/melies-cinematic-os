# SPDX-License-Identifier: Apache-2.0
"""Bounded context for an external agent. Rankings are heuristics, not measured effects."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from engine.catalog import catalog_document
from engine.constants import ALL_STYLES, NARRATIVE_STAGES
from engine.jsonio import load_json
from engine.original_knowledge import coverage
from engine.retrieve import AVAILABILITY_WARNING, get_style, load_public_records, rank_records

RETENTION_REF = "frameworks/retention/first-three-seconds.md"
NARRATIVE_REF = "frameworks/narrative/stop-stay-feel-finish-send.md"


def _style_score(title: str, intent: str, emotion: str) -> int:
    blob = f"{title} {intent} {emotion}".casefold()
    score = 0
    for token in intent.casefold().split():
        if token and token in blob and token in title.casefold():
            score += 2
    for token in emotion.casefold().split():
        if token and token in title.casefold():
            score += 1
    return score


def build_context(root: Path, request: dict[str, Any]) -> dict[str, Any]:
    budget = int(request.get("retrieval_budget") or 0)
    intent = str(request.get("user_creative_intent") or "")
    emotion = str(request.get("requested_emotional_effect") or "")
    preferred = request.get("preferred_style")
    target = str(request.get("target_model") or "model-agnostic")
    if target == "google-flow":
        capabilities = load_json(root / "adapters" / "google-flow" / "capabilities.json")
    else:
        capabilities = load_json(root / "adapters" / "model-agnostic" / "capabilities.json")
        target = "model-agnostic"
    catalog = catalog_document(root)
    original = coverage()
    ranked_styles: list[tuple[int, str, str]] = []
    for style_id, title in ALL_STYLES:
        score = _style_score(title, intent, emotion)
        if preferred and style_id == preferred:
            score += 100
        ranked_styles.append((score, style_id, title))
    ranked_styles.sort(key=lambda item: (-item[0], item[1]))
    style_candidates = []
    for score, style_id, title in ranked_styles[:3]:
        style = get_style(root, style_id)
        style_candidates.append(
            {
                "compatibility_status": style.get("compatibility_status"),
                "id": style_id,
                "rank_score": score,
                "ranking_status": "deterministic_heuristic_not_experimentally_validated",
                "rights_status": style.get("rights_status"),
                "title_en": title,
            }
        )
    hits = rank_records(
        load_public_records(root),
        query=intent,
        emotional_intent=emotion,
        cinematic_purpose=str(request.get("cinematic_purpose") or ""),
        limit=max(budget, 0),
    )
    warning = None
    if catalog["approved_technique_count"] == 0 or not hits:
        warning = AVAILABILITY_WARNING
        hits = []
    descriptions = [
        "Project-owned retention guidance: use one or two opening reasons. This is not a measured retention result.",
        "Project-owned narrative stages are STOP, STAY, FEEL, FINISH, SEND. They are a heuristic, not a performance claim.",
    ][:budget]
    unresolved = [
        "Approved public technique records: 0 until rights review changes the catalog.",
        "D05 third-party disposition is pending.",
        "Slash reconciliation remains unresolved.",
        "V16 and V17 remain unpreferred.",
        f"Original knowledge candidates pending review: {original['unresolved_count']}. None are in the public retrieval set.",
        f"{target} capability status is {capabilities.get('status')}.",
    ]
    if preferred and preferred not in {style_id for style_id, _title in ALL_STYLES}:
        unresolved.append(f"Preferred style {preferred} is not one of the {len(ALL_STYLES)} registered style identities.")
    return {
        "availability_warning": warning,
        "capability_status": capabilities.get("status"),
        "compatibility_constraints": [
            {
                "status": "proposal",
                "text": "Style skeletons do not contain approved technique mappings.",
            }
        ],
        "editorial_duration_ms": request.get("editorial_duration_ms"),
        "knowledge_descriptions": descriptions,
        "knowledge_edition": request.get("knowledge_edition") or catalog["edition"],
        "model_capability_status": capabilities.get("status"),
        "narrative_framework_refs": [NARRATIVE_REF],
        "original_candidate_count": original["original_candidate_count"],
        "original_published_count": original["published_count"],
        "original_unresolved_count": original["unresolved_count"],
        "narrative_stages": list(NARRATIVE_STAGES),
        "provenance": "project_owned_frameworks_and_approved_catalog_only",
        "ranking_status": catalog["ranking_status"],
        "retention_framework_refs": [RETENTION_REF],
        "retrieved_technique_ids": [hit["id"] for hit in hits],
        "rights_status": "mixed_project_owned_guidance_and_unknown_style_skeletons",
        "selected_style_candidates": style_candidates,
        "target_model": target,
        "unresolved": unresolved,
    }
