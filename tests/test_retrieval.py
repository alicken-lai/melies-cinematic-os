# SPDX-License-Identifier: Apache-2.0
from __future__ import annotations

import socket
from pathlib import Path

import jsonschema
import pytest

from engine.catalog import catalog_document
from engine.context import build_context
from engine.jsonio import load_json
from engine.retrieve import get_style, get_technique, rank_records, retrieve
from engine.rights import fail_closed_errors

ROOT = Path(__file__).resolve().parents[1]


def _approved(technique_id: str, name: str, category: str = "CAM") -> dict[str, object]:
    return {
        "category_id": category,
        "id": technique_id,
        "name_en": name,
        "publication_status": "licensed_publication",
        "review_status": "verified_project_owned",
        "rights_status": "approved",
        "source_id": "PROJECT",
    }


def test_catalog_counts_stay_distinct_and_rebuild_is_stable() -> None:
    first = catalog_document(ROOT)
    second = catalog_document(ROOT)
    assert first == second
    assert first["declared_source_entries"] == 424
    assert first["observed_source_rows"] == 386
    assert first["extension_candidate_count"] == 75
    assert first["approved_technique_count"] == 0
    assert first["approved_style_count"] == 0
    assert first["category_count"] == 13
    # 14 source-derived identities plus the 6 project identities registered by owner decision D10.
    assert first["style_identity_count"] == 20
    assert first["data_availability"] == "approved_public_techniques_unavailable"
    assert len(first["build_hash"]) == 64


@pytest.mark.private
def test_private_exact_id_does_not_leak_into_public() -> None:
    if not (ROOT / "sources" / "private" / "SRC-001.md").exists():
        pytest.skip("private sources are not on this machine")
    private_hit = get_technique(ROOT, "CAM-0001", private=True)
    public_hit = get_technique(ROOT, "CAM-0001", private=False)
    assert private_hit["found"] is True
    assert private_hit["record"]["id"] == "CAM-0001"
    assert public_hit["found"] is False


def test_unknown_id_and_empty_public_catalog() -> None:
    missing = get_technique(ROOT, "CAM-001", private=False)
    assert missing["found"] is False
    assert missing["availability_warning"]
    padded = get_technique(ROOT, "CAM-0001", private=False)
    assert padded["found"] is False
    result = retrieve(ROOT, query="dolly", private=False)
    assert result["hits"] == []
    assert result["private_fallback"] is False
    assert result["availability_warning"]


def test_category_filter_and_alias_approval() -> None:
    records = [
        _approved("CAM-9001", "Alpha Move"),
        _approved("LGT-9001", "Alpha Move", "LGT"),
    ]
    camera = rank_records(records, category="camera-movement")
    assert [item["id"] for item in camera] == ["CAM-9001"]
    unapproved = [{"alias": "beta-name", "approved": False, "technique_id": "CAM-9001"}]
    assert rank_records(records, query="beta-name", approved_alias_rows=unapproved) == []
    approved = [{"alias": "beta-name", "approved": True, "technique_id": "CAM-9001"}]
    hits = rank_records(records, query="beta-name", approved_alias_rows=approved)
    assert [item["id"] for item in hits] == ["CAM-9001"]


def test_ranking_tie_break_and_budget() -> None:
    records = [_approved("CAM-9002", "Same"), _approved("CAM-9001", "Same")]
    hits = rank_records(records, query="Same")
    assert [item["id"] for item in hits] == ["CAM-9001", "CAM-9002"]
    assert rank_records(records, query="Same", limit=0) == []


def test_public_search_does_not_open_private_index(monkeypatch) -> None:
    def boom(root: Path) -> list[dict[str, object]]:
        raise AssertionError(root)

    monkeypatch.setattr("engine.retrieve.load_private_records", boom)
    result = retrieve(ROOT, category="CAM", private=False)
    assert result["hits"] == []
    assert result["private"] is False


def test_context_warns_instead_of_fabricating() -> None:
    packet = build_context(
        ROOT,
        {
            "editorial_duration_ms": 15000,
            "knowledge_edition": "v0.2.0",
            "preferred_style": "STY-11",
            "requested_emotional_effect": "quiet tension",
            "retrieval_budget": 4,
            "target_model": "google-flow",
            "user_creative_intent": "paper boat in a shaft of light",
        },
    )
    assert packet["retrieved_technique_ids"] == []
    assert packet["availability_warning"]
    assert packet["selected_style_candidates"][0]["id"] == "STY-11"
    assert packet["model_capability_status"] == "capability_unverified"
    assert "experimentally" in packet["ranking_status"]
    style = get_style(ROOT, "STY-11")
    assert style["found"] is True
    assert style["compatibility_status"] == "proposal"
    assert style["rights_status"] == "unknown"


def test_rights_and_schema_failures() -> None:
    assert fail_closed_errors({}, label="empty")
    unknown = {"license": "CC-BY-4.0", "owner": None, "provenance": "x", "publication_status": "withheld", "review_status": "pending_d05", "rights_evidence": None, "rights_status": "unknown", "source_id": "SRC-001"}
    assert fail_closed_errors(unknown, label="unknown")
    schema = load_json(ROOT / "schemas" / "technique.schema.json")
    validator = jsonschema.Draft202012Validator(schema)
    errors = list(validator.iter_errors({"id": 1}))
    assert errors


def test_offline_and_regression_markers() -> None:
    def blocked(*_args: object, **_kwargs: object) -> None:
        raise AssertionError("network")

    original = socket.create_connection
    socket.create_connection = blocked  # type: ignore[assignment]
    try:
        catalog = catalog_document(ROOT)
        packet = build_context(ROOT, {"retrieval_budget": 1, "user_creative_intent": "offline"})
    finally:
        socket.create_connection = original  # type: ignore[assignment]
    assert catalog["approved_technique_count"] == 0
    assert packet["retrieved_technique_ids"] == []
    workflow = load_json(ROOT / "tests" / "fixtures" / "interop" / "workflow-15s.json")
    assert workflow["stages"] == ["STOP", "STAY", "FEEL", "FINISH", "SEND"]
    assert workflow["live_model_call"] is False
    for name in ("chatgpt", "claude", "gemini", "grok", "cursor"):
        fixture = load_json(ROOT / "tests" / "fixtures" / "interop" / f"{name}.json")
        assert fixture["live_integration"] is False
