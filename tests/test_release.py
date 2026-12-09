# SPDX-License-Identifier: Apache-2.0
from __future__ import annotations

from pathlib import Path

import pytest

from engine.release_audit import EXCLUDED_FROM_MANIFEST_HASH, MANIFEST_PATH
from engine.rights import classify_path, fail_closed_errors

ROOT = Path(__file__).resolve().parents[1]


def test_manifest_is_excluded_from_its_own_hash() -> None:
    assert MANIFEST_PATH in EXCLUDED_FROM_MANIFEST_HASH


def test_software_and_knowledge_licenses_follow_owner_decisions() -> None:
    software = classify_path("engine/rights.py")
    knowledge = classify_path("frameworks/retention/first-three-seconds.md")
    assert software["license"] == "Apache-2.0"
    assert software["rights_evidence"] == "D03"
    assert knowledge["license"] == "CC-BY-4.0"
    assert knowledge["rights_evidence"] == "D04"
    assert fail_closed_errors(software, label="engine/rights.py") == []
    assert fail_closed_errors(knowledge, label="framework") == []


def test_unknown_rights_cannot_carry_a_license() -> None:
    style = classify_path("styles/profiles/STY-01.json")
    assert style["license"] is None
    assert style["rights_status"] == "unknown"
    licensed = dict(style)
    licensed["license"] = "Apache-2.0"
    errors = fail_closed_errors(licensed, label="STY-01")
    assert errors
    missing = dict(style)
    del missing["owner"]
    assert fail_closed_errors(missing, label="STY-01")


def test_unclassified_path_fails_closed() -> None:
    with pytest.raises(KeyError):
        classify_path("unexpected/path.txt")
