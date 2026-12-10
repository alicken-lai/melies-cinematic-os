# SPDX-License-Identifier: Apache-2.0
"""PB-002H evidence remediation integrity for the 70 PB-002G candidates.

Tests that read gitignored candidate data are marked private and skip when it is absent.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from engine.jsonio import load_json
from engine.pb002g import evidence_findings, load_candidates, uniqueness_findings
from engine.publication_gate import body_errors_in_text
from engine.review_pack import _sources
from engine.review_workflow import component_sha256, content_sha256

try:
    import jsonschema
except ImportError:  # pragma: no cover - CI installs the extra
    jsonschema = None

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "reports" / "evidence-remediation-summary.json"
TRACKB = ROOT / "build" / "private" / "original" / "pb002h"
CACHE = ROOT / "build" / "private" / "research-cache"
TIERS = {
    "academic", "academic_reference", "professional_body", "government_agency", "archive_museum",
    "manufacturer_documentation", "publisher_resource", "educational_resource", "trade_press",
    "reference_wiki", "practitioner", "forum", "unverified_mirror",
}
MIRROR_HOSTS = ("ebin.pub", "users.iit.demokritos.gr", "italiancinema525.wordpress.com", "home.uevora.pt", "imaster.org", "tagg.org")
REMAPPED_LOG_IDS = {
    "WIKI-CAMERA-ANGLE": "WIKI-CAMERA-ANGLE-B1", "WIKI-CLOSE-UP": "WIKI-CLOSEUP-B1", "WIKI-DOLLY-ZOOM": "WIKI-DOLLY-ZOOM-B1",
    "WIKI-INSERT": "WIKI-CHARACTER-SHOT-REV", "WIKI-TRACKING-SHOT": "WIKI-TRACKING-SHOT-B1",
}
RESOLVED = {"supported", "supported_jointly", "supported_strengthened", "narrowed", "corrected", "added"}


def _candidates() -> list[dict]:
    records = load_candidates(ROOT)
    if not records:
        pytest.skip("private PB-002G candidate catalog is absent")
    return records


def _fetch_ok_ids() -> set[str]:
    ids: set[str] = set()
    logs = [ROOT / "build" / "private" / "original" / "pb002g" / "fetch-log.jsonl", *sorted(TRACKB.glob("fetch-log-*.jsonl"))]
    for path in logs:
        if path.exists():
            for line in path.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    row = json.loads(line)
                    if row.get("status") == "ok":
                        ids.add(str(row["source_id"]))
    return ids


def test_uniqueness_uses_the_id_namespace_after_a_category_reassignment():
    moved = {"id": "MCO-ACN-0040", "category_id": "CMP", "name_en": "Moved", "aliases": [], "former_names": []}
    existing = [moved, {"id": "MCO-CMP-0002", "category_id": "CMP", "name_en": "Old", "aliases": [], "former_names": []}]
    fresh = [{"id": "MCO-CMP-0003", "category_id": "CMP", "name_en": "New", "aliases": [], "former_names": []}]
    assert uniqueness_findings(fresh, existing)["id_not_after_existing_maximum"] == []
    reused = [{"id": "MCO-CMP-0002", "category_id": "CMP", "name_en": "Again", "aliases": [], "former_names": []}]
    assert uniqueness_findings(reused, existing)["id_not_after_existing_maximum"] == ["MCO-CMP-0002"]


def test_public_remediation_report_is_body_free_and_records_no_approvals():
    if not REPORT.exists():
        pytest.skip("evidence remediation report has not been written")
    text = REPORT.read_text(encoding="utf-8")
    assert not body_errors_in_text("reports/evidence-remediation-summary.json", text)
    for field in ("prompt_en", "definition_en", "definition_zh_tw", "claim_citations"):
        assert f'"{field}"' not in text
    report = json.loads(text)
    assert not any(report["approvals"].values())
    assert report["approval_events_recorded"] == 0
    assert report["unverified_mirrors"]["claim_rows_citing_mirrors_after"] == 0
    assert report["schema"]["invalid_after"] == 0
    assert report["partial_review_needed_rows"]["resolved"] == report["partial_review_needed_rows"]["count"]


def test_registry_marks_withdrawn_mirrors_with_a_tier_and_reason():
    sources = _sources(ROOT)
    mirrors = [s for s in sources.values() if s.get("authority_tier") == "unverified_mirror"]
    for source in mirrors:
        assert source.get("citation_status") == "withdrawn_pb002h_unverified_mirror", source["id"]
        assert source.get("withdrawal_reason"), source["id"]


@pytest.mark.private
def test_no_unverified_mirror_is_cited():
    sources = _sources(ROOT)
    for record in _candidates():
        for citation in record["claim_citations"]:
            evidence_id = citation.get("evidence_id")
            if not evidence_id:
                continue
            source = sources[evidence_id]
            assert source.get("authority_tier") != "unverified_mirror", (record["id"], evidence_id)
            assert "citation_status" not in source, (record["id"], evidence_id)
            assert not any(host in str(source.get("url")) for host in MIRROR_HOSTS), (record["id"], evidence_id)


@pytest.mark.private
def test_cited_sources_resolve_with_access_matching_fetch_evidence_and_a_tier():
    records = _candidates()
    sources = _sources(ROOT)
    assert not any(evidence_findings(records, sources).values())
    fetched_ok = _fetch_ok_ids()
    for record in records:
        for evidence_id in record["research_evidence"]:
            source = sources[evidence_id]
            assert source.get("authority_tier") in TIERS, evidence_id
            if source.get("retrieved") == "fetched":
                assert evidence_id in fetched_ok or REMAPPED_LOG_IDS.get(evidence_id) in fetched_ok, evidence_id
                assert (CACHE / f"{evidence_id}.txt").exists(), evidence_id
        for citation in record["claim_citations"]:
            if citation.get("access_level") == "SEARCH_EXCERPT_ONLY":
                pytest.fail(f"{citation['claim_id']} still rests on a search excerpt")


@pytest.mark.private
def test_every_sourced_row_was_reviewed_and_flagged_rows_are_resolved():
    for record in _candidates():
        pending = any(part.get("evidence_status") == "pending_research" for part in record["knowledge_components"].values())
        for citation in record["claim_citations"]:
            if citation.get("heuristic"):
                assert citation["access_level"] == "UNVERIFIED"
                continue
            review = citation.get("support_review")
            assert review, (record["id"], citation["claim_id"])
            assert review["row_verdict"] in {"supported", "partially_supported"}, (citation["claim_id"], citation["evidence_id"])
            if (citation.get("support_screen") or {}).get("result") == "partial_review_needed":
                assert review["claim_outcome"] in RESOLVED or pending, citation["claim_id"]


@pytest.mark.private
def test_all_70_records_validate_against_the_tracked_schema():
    if jsonschema is None:
        pytest.skip("jsonschema is not installed")
    records = _candidates()
    assert len(records) == 70
    schema = load_json(ROOT / "schemas" / "original-technique.schema.json")
    validator = jsonschema.Draft202012Validator(schema)
    failures = {r["id"]: [e.message for e in validator.iter_errors(r)] for r in records if list(validator.iter_errors(r))}
    assert not failures, failures
    for record in records:
        assert all(rel.get("status") == "proposal" for rel in record.get("semantic_relations") or []), record["id"]
        assert record["version_history"][-1]["approved"] is False


@pytest.mark.private
def test_rights_records_are_bound_to_current_hashes():
    path = TRACKB / "individual-rights-review-v2.json"
    if not path.exists():
        pytest.skip("PB-002H rights records are absent")
    rows = {row["asset_id"]: row for row in load_json(path)["records"]}
    for record in _candidates():
        row = rows[record["id"]]
        assert row["content_sha256"] == content_sha256(record), record["id"]
        assert row["component_sha256"] == {level: component_sha256(record, level) for level in ("L1", "L2", "L3")}, record["id"]
        assert row["current_rights_status"] == "pending_review" and row["legal_certainty"] is False
        assert row["supersedes"]["version"] == "1.0.0-pb002g" and row["history"], record["id"]
