# SPDX-License-Identifier: Apache-2.0
from __future__ import annotations

import copy
import json
from pathlib import Path

from engine.constants import STYLES
from engine.plan import check_plan, editorial_frames, multi_clip_proposal

ROOT = Path(__file__).resolve().parents[1]
PLAN_PATH = ROOT / "tests" / "fixtures" / "shot-plan.json"


def _plan() -> dict:
    return json.loads(PLAN_PATH.read_text(encoding="utf-8"))


def test_golden_plan_is_exact_15000_and_contiguous() -> None:
    plan = _plan()
    assert plan["duration_ms"] == 15000
    assert check_plan(plan) == []
    assert editorial_frames(15000, 24) == 360
    starts = [shot["start_ms"] for shot in plan["shots"]]
    ends = [shot["end_ms"] for shot in plan["shots"]]
    assert starts[0] == 0
    assert ends[-1] == 15000
    assert starts[1:] == ends[:-1]


def test_gap_overlap_and_zero_duration_fail() -> None:
    gapped = _plan()
    gapped["shots"][1]["start_ms"] = 1200
    assert any("gap" in error for error in check_plan(gapped))

    overlap = _plan()
    overlap["shots"][1]["start_ms"] = 800
    assert any("overlap" in error for error in check_plan(overlap))

    empty = _plan()
    empty["shots"][0]["end_ms"] = empty["shots"][0]["start_ms"]
    assert any("positive" in error for error in check_plan(empty))


def test_exclusive_camera_is_rejected_even_when_marked_compound() -> None:
    plan = _plan()
    plan["shots"][0]["camera"] = "dolly in and dolly out"
    plan["shots"][0]["compatible_compound"] = True
    assert any("mutually exclusive" in error for error in check_plan(plan))


def test_static_plus_move_is_rejected() -> None:
    plan = _plan()
    plan["shots"][1]["camera"] = "static locked-off then dolly in"
    assert any("mutually exclusive" in error for error in check_plan(plan))


def test_compatible_compound_must_be_explicit() -> None:
    missing = _plan()
    missing["shots"][0]["camera"] = "dolly in with pan right"
    missing["shots"][0]["compatible_compound"] = False
    assert any("compatible_compound" in error for error in check_plan(missing))

    marked = copy.deepcopy(missing)
    marked["shots"][0]["compatible_compound"] = True
    assert check_plan(marked) == []


def test_twelve_hooks_are_rejected() -> None:
    plan = _plan()
    plan["hooks"] = [f"hook-{index}" for index in range(12)]
    assert any("hook policy" in error for error in check_plan(plan))


def test_unknown_duration_does_not_propose_clips() -> None:
    assert multi_clip_proposal(15000, "unknown") is None


def test_known_shorter_native_duration_keeps_the_total() -> None:
    proposal = multi_clip_proposal(15000, 8000)
    assert proposal is not None
    assert proposal["clip_sum_ms"] == 15000
    assert proposal["total_was_changed"] is False
    assert proposal["clips_ms"] == [8000, 7000]


def test_every_style_accepts_the_same_synthetic_timeline() -> None:
    for style_id, _title in STYLES:
        plan = _plan()
        plan["style_id"] = style_id
        assert check_plan(plan) == []
