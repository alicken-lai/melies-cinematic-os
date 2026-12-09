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
