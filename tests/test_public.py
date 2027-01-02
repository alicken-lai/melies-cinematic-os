# SPDX-License-Identifier: Apache-2.0
from __future__ import annotations

import hashlib
from pathlib import Path

from engine.build_public import build_public
from engine.constants import CATEGORIES, STYLES
from engine.jsonio import load_json
from engine.scan import public_leak_errors
from engine.search import search_records
from engine.validate import validate_repo

ROOT = Path(__file__).resolve().parents[1]


def test_public_contracts_match_the_audited_snapshot() -> None:
    errors = validate_repo(ROOT)
    assert errors == []
    audit = load_json(ROOT / "reports" / "ingestion-audit.json")
    assert audit["src001"]["observed_rows"] == 386
    assert audit["src001"]["declared_sum"] == 424
    assert audit["src001"]["gap"] == 38
    assert audit["src001"]["slash_reconciliation"] == "unresolved"
    assert audit["src001"]["canonical_ids"] == 386
    assert audit["src001"]["approved_alias_count"] == 0
    assert audit["src001"]["unique_technique_claim"] is None
    assert audit["src002"]["logical_lines"] == 5125
    assert audit["src002"]["lines_accounted"] == 5125
    assert audit["src002"]["style_identity_count"] == 14
    assert audit["src002"]["sty10_occurrences"] == 2
    assert audit["src002"]["preferred_master"] is None
    assert set(audit["src002"]["masters"]) == {"V16", "V17"}
    assert audit["approved_public_records"] == 0
    assert len(CATEGORIES) == 13
    assert len(STYLES) == 14
    assert public_leak_errors(ROOT) == []


def test_public_rebuild_is_deterministic() -> None:
    first = build_public(ROOT)
    snapshot = {
        path.relative_to(ROOT).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in (ROOT / "dist").rglob("*")
        if path.is_file()
    }
    snapshot["llms.txt"] = hashlib.sha256((ROOT / "llms.txt").read_bytes()).hexdigest()
    second = build_public(ROOT)
    assert first == second
    again = {
        path.relative_to(ROOT).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in (ROOT / "dist").rglob("*")
        if path.is_file()
    }
    again["llms.txt"] = hashlib.sha256((ROOT / "llms.txt").read_bytes()).hexdigest()
    assert snapshot == again


def test_public_search_does_not_read_withheld_rows() -> None:
    catalog = load_json(ROOT / "knowledge" / "techniques" / "catalog.json")
    assert search_records(catalog["records"], "dolly") == []


def test_awfr_rights_authorization_remains_exact_and_fail_closed() -> None:
    from engine.legacy_rights import RESTRICTED_PUBLISHED
    from engine.rights import classify_path

    register = load_json(ROOT / "reports" / "owner-decision-register.json")
    decisions = {item["id"]: item for item in register["decisions"]}
    assert decisions["D05"]["status"] == "pending"
    assert decisions["D05"]["publication_permission"] is False
    assert decisions["D06"]["push_authorized"] is False
    authorization = decisions["D07"]
    assert authorization["status"] == "approved"
    assert authorization["publication_permission"] is True
    approved = {item["path"]: item for item in authorization["reviewed_files"]}
    assert set(approved) == {"raw/tall-camel.txt", "raw/topaz-bass.txt", "raw/README.md"}
    manifest = load_json(ROOT / "raw" / "manifest.json")
    assets = {item["path"]: item for item in manifest["linkedin_writing"]["assets"]}
    assert set(assets) == set(approved)
    assert manifest["linkedin_writing"]["rights_review"]["decision"] == "D07"
    for path, entry in approved.items():
        actual = hashlib.sha256((ROOT / path).read_bytes()).hexdigest()
        assert actual == entry["new_sha256"] == RESTRICTED_PUBLISHED[path][0]
        assert actual == assets[path]["sha256"]
        assert entry["old_sha256"] != actual
        meta = classify_path(path)
        assert meta["license"] is None
        assert meta["rights_status"] == "restricted"
        assert meta["publication_status"] == "existing_publication_only"
        assert "D07" in meta["rights_evidence"]
    assert {path for path, (_, evidence) in RESTRICTED_PUBLISHED.items() if "D07" in evidence} == set(approved)


def test_awfr_selective_routing_and_editorial_gates() -> None:
    import re

    prompt = (ROOT / "raw" / "tall-camel.txt").read_text(encoding="utf-8")
    ids = re.findall(r"^WF-(\d\d) ", prompt, re.MULTILINE)
    assert sorted(ids) == [f"{i:02d}" for i in range(1, 21)]
    for required in (
        "CONTENT ENGINE VERSION: 2.3",
        "FRAMEWORK ROUTER: AWFR v1.0 / 20 TOOLS / SELECTIVE",
        "COMMERCIAL CONVERSION: EXPLICIT INTENT ONLY",
        "READER-CENTRIC EDITING: ENABLED",
        "FACTUAL FAIL-CLOSED: ENABLED",
        "SOCIAL AUTO-PUBLISHING: DISABLED",
        "CROSS-MEDIA GENERATION: DISABLED",
        "AI-IAP v1.0",
        "ANTI-STYLE-COLLAPSE: ENABLED",
    ):
        assert required in prompt
    assert "圖卡原文、圖片、引用、前後對照範例" in prompt


def test_blogger_adaptive_deep_writing_preserves_platform_contract() -> None:
    import re
    from engine.rights import classify_path

    shared_path = "frameworks/awfr/awfr-v1.0.txt"
    shared = (ROOT / shared_path).read_text(encoding="utf-8")
    prompt = (ROOT / "raw" / "blogger-engine.txt").read_text(encoding="utf-8")
    assert sorted(re.findall(r"^WF-(\d\d) ", shared, re.MULTILINE)) == [
        f"{i:02d}" for i in range(1, 21)
    ]
    assert re.findall(r"^ADW-(\d\d)｜", prompt, re.MULTILINE) == [
        f"{i:02d}" for i in range(1, 9)
    ]
    for required in (
        "BLOGGER HTML ARTICLE ENGINE v1.2",
        shared_path,
        "This is not a request to call the LinkedIn engine",
        "only for explicitly requested commercial intent",
        "CSS ENTITY-SAFETY QA",
        "AI-IAP v1.0 A1–A6",
        "blogger_example.txt",
        "blogger_visual_effects.txt",
        "one semantic <article",
        "No automatic publishing",
        "HTML and TXT bytes match",
        "NOT_RUN",
        "Default 0 external libraries",
    ):
        assert required in prompt
    meta = classify_path(shared_path)
    assert meta["license"] == "CC-BY-4.0"
    assert meta["rights_evidence"] == "D04"
    manifest = load_json(ROOT / "raw" / "manifest.json")
    release = manifest["blogger_adaptive_writing"]
    assert release["version"] == "1.2"
    assert release["framework_count"] == 20
    assert release["module_count"] == 8
    assert release["publication"] == "MANUAL_ONLY"
    assert release["blogger_preview"] == "NOT_RUN"
    assert release["model_output_validation"] == "NOT_RUN"
    assert release["linkedin_entrypoint_changed"] is False
    for asset in release["assets"]:
        assert hashlib.sha256((ROOT / asset["path"]).read_bytes()).hexdigest() == asset["sha256"]


def test_blogger_d08_does_not_extend_third_party_rights() -> None:
    decisions = {
        item["id"]: item for item in
        load_json(ROOT / "reports" / "owner-decision-register.json")["decisions"]
    }
    assert decisions["D05"]["status"] == "pending"
    assert decisions["D05"]["publication_permission"] is False
    assert decisions["D08"]["status"] == "approved"
    assert decisions["D08"]["publication_permission"] is True
    assert set(decisions["D08"]["original_knowledge_paths"]) == {
        "raw/blogger-engine.txt", "frameworks/awfr/awfr-v1.0.txt"
    }
