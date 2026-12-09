# SPDX-License-Identifier: Apache-2.0
from __future__ import annotations

import json
from pathlib import Path

from engine.render import render_plan

ROOT = Path(__file__).resolve().parents[1]


def _plan() -> dict:
    return json.loads((ROOT / "tests" / "fixtures" / "shot-plan.json").read_text(encoding="utf-8"))


def test_google_flow_render_states_unverified_capability() -> None:
    capabilities = {
        "audio_support": "unknown",
        "evidence_url": None,
        "fps_support": "unknown",
        "status": "capability_unverified",
        "supported_duration": "unknown",
        "verified_on": None,
    }
    text = render_plan(_plan(), capabilities, target="google-flow")
    assert "NO VIDEO WAS GENERATED" in text
    assert "CAPABILITY STATUS: capability_unverified" in text
    assert "REQUESTED EDITORIAL DURATION_MS: 15000" in text
    assert "EDITORIAL FRAME COUNT: 360" in text
    assert "no guarantee" in text
    assert "do not claim inspection" in text
    assert "multi-clip proposal: none" in text
    assert "選用說明" in text
    assert "GLASS WAKE" in text


def test_known_short_native_duration_proposes_clips_without_changing_total() -> None:
    capabilities = {"status": "incompatible", "supported_duration": 8000}
    text = render_plan(_plan(), capabilities, target="model-agnostic")
    assert "editorial total unchanged" in text
    assert "[8000, 7000]" in text
