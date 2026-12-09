# SPDX-License-Identifier: Apache-2.0
from __future__ import annotations

from pathlib import Path

import pytest

from engine.catalog import catalog_document
from engine.jsonio import load_json
from engine.original_knowledge import (
    duplicate_groups,
    id_errors,
    is_publicly_eligible,
    pilot_records,
    publication_blockers,
    published_records,
    schema_errors,
    write_original_outputs,
)
from engine.original_records import pilot_records as seed_records
from engine.retrieve import get_technique, retrieve

ROOT = Path(__file__).resolve().parents[1]


def _cleared(record: dict[str, object]) -> dict[str, object]:
    cleared = dict(record)
    cleared.update(
        {
            "human_review": True,
            "license": "CC-BY-4.0",
            "originality_status": "resolved",
            "publication_status": "approved",
            "rights_status": "approved",
            "technical_verification_status": "reviewed",
        }
    )
    return cleared


def test_pilot_schema_ids_and_pending_status() -> None:
    records = seed_records()
    if not records:
        pytest.skip("gitignored pilot catalog is absent")
    assert len(records) == 30
    assert schema_errors(ROOT, records) == []
    assert id_errors(records) == []
    assert len({record["id"] for record in records}) == 30
    assert duplicate_groups(records) == []
    assert published_records(records) == []
    assert all(not is_publicly_eligible(record) for record in records)


def _synthetic_pending() -> dict[str, object]:
    return {
        "generation_method": "agent_draft",
        "human_review": False,
        "id": "MCO-CAM-9001",
        "license": None,
        "name_en": "Synthetic Move",
        "originality_status": "pending_review",
        "provenance": "synthetic_fixture",
        "publication_status": "withheld_pending_review",
        "research_evidence": ["SYNTHETIC"],
        "rights_status": "pending_review",
        "technical_verification_status": "evidence_located_pending_human_review",
    }


def test_publication_gate_blocks_incomplete_records() -> None:
    sample = _synthetic_pending()
    sample["provenance"] = ""
    sample["research_evidence"] = []
    blockers = publication_blockers(sample)
    assert "missing provenance" in blockers
    assert "missing research evidence" in blockers
    assert "technical content is not reviewed" in blockers
    assert "an agent draft is not automatically rights-cleared" in blockers


def test_synthetic_fixture_can_pass_without_changing_the_pilot() -> None:
    synthetic = _cleared(_synthetic_pending())
    assert is_publicly_eligible(synthetic) is True
    assert published_records(seed_records()) == []


def test_duplicate_detector_flags_a_repeated_name() -> None:
    first = _synthetic_pending()
    second = _synthetic_pending()
    second["id"] = "MCO-CAM-9002"
    groups = duplicate_groups([first, second])
    assert groups and set(groups[0]["ids"]) == {first["id"], second["id"]}


def test_public_retrieval_excludes_pending_original_records() -> None:
    public = retrieve(ROOT, query="pan", private=False)
    assert public["private_fallback"] is False
    assert all(not str(hit["id"]).startswith("MCO-") for hit in public["hits"])
    assert get_technique(ROOT, "MCO-CAM-0001", private=False)["found"] is False
    catalog = catalog_document(ROOT)
    records = seed_records()
    assert catalog["observed_source_rows"] == 386
    assert catalog["declared_source_entries"] == 424
    # Without the gitignored catalog the tracked public index supplies the same count, so exports do not
    # depend on the machine that builds them.
    indexed = load_json(ROOT / "knowledge" / "original" / "techniques" / "catalog.json")["records"]
    assert catalog["original_candidate_count"] == len(records or indexed)
    assert catalog["original_candidate_count"] == len(indexed)
    assert catalog["original_published_count"] == 0
    assert catalog["category_count"] == 13
    if records:
        assert len(records) == 30


def test_written_catalog_matches_the_seed() -> None:
    records = seed_records()
    if not records:
        pytest.skip("gitignored pilot catalog is absent")
    write_original_outputs(ROOT)
    stored = load_json(ROOT / "knowledge" / "original" / "techniques" / "catalog.json")
    assert [record["id"] for record in stored["records"]] == [record["id"] for record in pilot_records()]
    assert stored["public_eligible_count"] == 0
    assert "definition_en" not in stored["records"][0]
    assert "prompt_en" not in stored["records"][0]
