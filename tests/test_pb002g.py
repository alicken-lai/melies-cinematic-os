# SPDX-License-Identifier: Apache-2.0
"""PB-002G checks. Tests that read the gitignored candidate catalog are marked private and skip when it is absent."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from engine.content_quality import audit_records
from engine.jsonio import dump_json, load_json
from engine.pb002g import (
    EXPECTED_NEW,
    FINAL_PACK,
    RELATION_VOCABULARY,
    TERM_CLASSES,
    allocation_report,
    evidence_findings,
    existing_records,
    load_candidates,
    relation_findings,
    uniqueness_findings,
    write_zip,
)
from engine.publication_gate import body_errors_in_text
from engine.review_pack import _sources
from engine.review_workflow import content_sha256

ROOT = Path(__file__).resolve().parents[1]
PUBLIC_REPORTS = (
    "knowledge-expansion-summary.json",
    "knowledge-coverage-summary.json",
    "knowledge-quality-summary.md",
    "research-evidence-summary.json",
    "pm-acceptance-pb002g.md",
)
FETCHED = "FULL_SOURCE_VERIFIED"


def _candidates() -> list[dict]:
    records = load_candidates(ROOT)
    if not records:
        pytest.skip("private PB-002G candidate catalog is absent")
    return records


def _synthetic(rid: str, name: str, aliases: list[str] | None = None) -> dict:
    return {
        "aliases": aliases or [],
        "category_id": rid[4:7],
        "claim_citations": [],
        "former_names": [],
        "id": rid,
        "name_en": name,
        "name_zh_tw": name + " zh",
        "semantic_relations": [],
        "compatible_technique_candidates": [],
        "conflicting_technique_candidates": [],
    }


def test_uniqueness_check_catches_collisions_without_private_data():
    existing = [_synthetic("MCO-CAM-0001", "Pan", ["Panning"])]
    clean = uniqueness_findings([_synthetic("MCO-CAM-0002", "Orbit")], existing)
    assert not any(clean.values())
    bad = uniqueness_findings(
        [_synthetic("MCO-CAM-0001", "Other"), _synthetic("MCO-CAM-0003", "Panning"), _synthetic("MCO-ACN-0099", "Beat")],
        existing,
    )
    assert bad["id_collisions_with_existing"] == ["MCO-CAM-0001"]
    assert bad["name_or_alias_collisions"] == [["MCO-CAM-0001", "MCO-CAM-0003"]]
    assert bad["acn_ids_allocated"] == ["MCO-ACN-0099"]


def test_relation_check_enforces_vocabulary_targets_and_conditions():
    record = _synthetic("MCO-CAM-0010", "Orbit")
    record["semantic_relations"] = [
        {"id": "MCO-CAM-0003", "relation": "related_to", "note": "ok"},
        {"id": "MCO-CAM-0003", "relation": "friend_of", "note": "bad vocabulary"},
        {"id": "MCO-ACN-0004", "relation": "related_to", "note": "ACN is Track A"},
    ]
    record["compatible_technique_candidates"] = [{"id": "MCO-CAM-0003", "condition": "x", "status": "approved"}]
    result = relation_findings([record], {"MCO-CAM-0010", "MCO-CAM-0003", "MCO-ACN-0004"})
    assert result["bad_relation_vocabulary"] == ["MCO-CAM-0010:friend_of"]
    assert result["invalid_targets"] == ["MCO-CAM-0010->MCO-ACN-0004"]
    assert result["missing_conditions"] == ["MCO-CAM-0010->MCO-CAM-0003"]
    assert result["not_marked_proposal"] == ["MCO-CAM-0010->MCO-CAM-0003"]
    assert "alias_of" in RELATION_VOCABULARY


def test_evidence_check_flags_level_inflation_without_private_data():
    sources = {"S-FETCHED": {"retrieved": "fetched"}, "S-EXCERPT": {"retrieved": "search_excerpt"}}
    record = _synthetic("MCO-CAM-0010", "Orbit")
    record["claim_citations"] = [
        {"claim_id": "A", "evidence_id": "S-FETCHED", "access_level": FETCHED, "heuristic": False},
        {"claim_id": "B", "evidence_id": "S-EXCERPT", "access_level": FETCHED, "heuristic": False},
        {"claim_id": "C", "evidence_id": "S-MISSING", "access_level": FETCHED, "heuristic": False},
        {"claim_id": "D", "evidence_id": None, "access_level": "UNVERIFIED", "heuristic": True},
    ]
    result = evidence_findings([record], sources)
    assert result["access_level_mismatch"] == ["B:S-EXCERPT"]
    assert result["fetched_claim_on_non_fetched_source"] == ["B:S-EXCERPT"]
    assert result["unresolved_evidence"] == ["C:S-MISSING"]


def test_zip_is_deterministic_and_never_overwritten_silently(tmp_path):
    members = {"b.json": "{}\n", "a.txt": "Traditional Chinese: \u6e2c\u8a66\n"}
    first = write_zip(tmp_path / "pack.zip", members)
    first_bytes = (tmp_path / "pack.zip").read_bytes()
    assert write_zip(tmp_path / "pack.zip", members) == first
    assert (tmp_path / "pack.zip").read_bytes() == first_bytes
    with pytest.raises(FileExistsError):
        write_zip(tmp_path / "pack.zip", {**members, "c.txt": "changed"})
    assert (tmp_path / "pack.zip").read_bytes() == first_bytes


def test_utf8_round_trip_of_traditional_chinese(tmp_path):
    payload = {"name_zh_tw": "\u63a8\u8ecc\u8b8a\u7126\uff08\u5e0c\u5340\u67ef\u514b\u8b8a\u7126\uff09", "note": "\u5206\u7126\u93e1\u7247"}
    path = tmp_path / "zh.json"
    dump_json(path, payload)
    assert load_json(path) == payload
    assert "\ufffd" not in path.read_text(encoding="utf-8")


def test_allocation_report_maps_pm_codes_to_real_categories():
    rows = allocation_report([])
    mapped = {row["pm_code"]: row["mapped_category_id"] for row in rows}
    assert mapped["NAR"] == "VIS" and mapped["ACT"] == "CHR" and mapped["MOG"] == "GFX"
    assert sum(row["pm_suggested"] for row in rows) == EXPECTED_NEW
    assert "ACN" not in mapped.values()


def test_public_pb002g_reports_contain_no_candidate_bodies():
    for name in PUBLIC_REPORTS:
        path = ROOT / "reports" / name
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8")
        assert not body_errors_in_text(f"reports/{name}", text)
        assert "prompt_en" not in text
    source = (ROOT / "engine" / "pb002g.py").read_text(encoding="utf-8")
    assert not body_errors_in_text("engine/pb002g.py", source)


@pytest.mark.private
def test_new_candidates_are_unique_and_complete():
    records = _candidates()
    assert len(records) == EXPECTED_NEW
    findings = uniqueness_findings(records, existing_records(ROOT))
    assert not any(findings.values()), findings
    assert {item["term_classification"] for item in records} <= set(TERM_CLASSES)


@pytest.mark.private
def test_evidence_references_resolve_and_levels_are_honest():
    records = _candidates()
    sources = _sources(ROOT)
    findings = evidence_findings(records, sources)
    assert not any(findings.values()), findings
    for item in records:
        fetched = [c for c in item["claim_citations"] if c["access_level"] == FETCHED and not c["heuristic"]]
        assert len(fetched) >= 2, item["id"]
        for citation in item["claim_citations"]:
            if citation["heuristic"]:
                assert citation["access_level"] in {"UNVERIFIED", FETCHED}


@pytest.mark.private
def test_content_quality_diagnostics_are_zero():
    records = _candidates()
    known = {item["id"] for item in existing_records(ROOT)} | {item["id"] for item in records}
    result = audit_records(records, set(_sources(ROOT)), known, {item["id"] for item in records})
    assert not any(result["counts"].values()), result["counts"]


@pytest.mark.private
def test_relationships_use_the_controlled_vocabulary_with_conditions():
    records = _candidates()
    known = {item["id"] for item in existing_records(ROOT)} | {item["id"] for item in records}
    findings = relation_findings(records, known)
    for key in ("bad_relation_vocabulary", "invalid_targets", "missing_conditions", "not_marked_proposal", "alias_of_uses"):
        assert not findings[key], (key, findings[key])


@pytest.mark.private
def test_prompts_keep_governance_text_out_and_statuses_stay_pending():
    for item in _candidates():
        assert "untested" not in item["prompt_en"].casefold()
        assert item["prompt_caveat"]
        assert item["license"] is None and item["human_review"] is False
        assert item["rights_status"] == "pending_review"
        assert item["publication_status"] == "withheld_pending_review"
        assert item["technical_verification_status"] == "pending_review"
        assert item["model_verification_status"] == "capability_unverified"
        assert all(part["publication_status"] == "withheld" for part in item["knowledge_components"].values())
        if item["category_id"] == "SND":
            assert item["auditory_characteristics"]


@pytest.mark.private
def test_candidate_bodies_never_appear_in_public_reports():
    records = _candidates()
    prompts = [item["prompt_en"] for item in records]
    for name in PUBLIC_REPORTS:
        path = ROOT / "reports" / name
        if path.exists():
            text = path.read_text(encoding="utf-8")
            assert not any(prompt[:60] in text for prompt in prompts), name


@pytest.mark.private
def test_candidates_round_trip_utf8_and_hash_is_stable():
    records = _candidates()
    text = json.dumps(records, ensure_ascii=False, sort_keys=True)
    assert "\ufffd" not in text and "???" not in text
    assert json.loads(text) == json.loads(json.dumps(records, ensure_ascii=False, sort_keys=True))
    assert any("\u4e00" <= ch <= "\u9fff" for ch in text)
    assert all(content_sha256(item) == content_sha256(json.loads(json.dumps(item))) for item in records)


@pytest.mark.private
def test_built_packages_match_their_recorded_hashes():
    sums = ROOT / "build" / "review" / "MELIES-PB-002G-PACKS.sha256"
    if not sums.exists():
        pytest.skip("PB-002G packages have not been built")
    for line in sums.read_text(encoding="utf-8").splitlines():
        digest, name = line.split("  ", 1)
        assert hashlib.sha256((ROOT / "build" / "review" / name).read_bytes()).hexdigest() == digest
    assert FINAL_PACK in sums.read_text(encoding="utf-8")
