# SPDX-License-Identifier: Apache-2.0
from __future__ import annotations

from pathlib import Path

import pytest

from engine.ingest import run_audit
from engine.jsonio import load_json
from engine.scan import iter_public_data_files

ROOT = Path(__file__).resolve().parents[1]
pytestmark = pytest.mark.private


def test_private_sources_reaudit_and_do_not_leak() -> None:
    if not (ROOT / "sources" / "private" / "SRC-001.md").exists():
        pytest.skip("private sources are not on this machine")
    result = run_audit(ROOT, ROOT / "sources" / "private")
    assert result["ok"] is True
    techniques = load_json(ROOT / "build" / "private" / "src001" / "techniques.json")
    assert len(techniques) == 386
    assert len({item["id"] for item in techniques}) == 386
    blob = "\n".join(path.read_text(encoding="utf-8") for path in iter_public_data_files(ROOT))
    for record in techniques:
        fragment = record["prompt_fragment"]
        if len(fragment) >= 24:
            assert fragment not in blob
    masters = ROOT / "build" / "private" / "prompts" / "masters"
    assert (masters / "v16.txt").exists()
    assert (masters / "v17.txt").exists()
    public_v16 = load_json(ROOT / "prompts" / "masters" / "v16.json")
    public_v17 = load_json(ROOT / "prompts" / "masters" / "v17.json")
    assert public_v16["body_included"] is False
    assert public_v17["body_included"] is False
    assert "docs.google.com" not in blob
