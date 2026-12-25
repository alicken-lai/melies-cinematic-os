# SPDX-License-Identifier: Apache-2.0
"""Deterministic Module 19 design rubric. No empirical prediction or execution."""

from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path
import json

RUBRIC = Path(__file__).resolve().parents[1] / "viral-narrative-engine" / "viral-potential-score.json"


def evaluate(ratings: Mapping, gates: Mapping) -> dict:
    """Evaluate explicitly supplied design judgments, never authenticate their evidence.

    Each rating is {"rating": int 0..5, "reason": nonempty str}.
    Each gate is {"status": PASS|FAIL|UNKNOWN|NOT_APPLICABLE, "reason": nonempty str}.
    Missing dimensions/gates cannot yield a ready decision; extra keys are rejected.
    """
    rubric = json.loads(RUBRIC.read_text(encoding="utf-8"))
    weights = rubric["weights"]
    required = set(rubric["hard_gates"])
    if set(ratings) - set(weights) or set(gates) - required:
        raise ValueError("unknown rating or gate")
    if sum(weights.values()) != 100:
        raise ValueError("invalid rubric weights")
    issues = []
    weighted = 0
    complete = True
    for name, weight in weights.items():
        item = ratings.get(name)
        if item is None:
            complete = False
            issues.append(f"{name}: missing rating")
            continue
        if not isinstance(item, Mapping):
            raise ValueError(f"{name}: expected rating object")
        value = item.get("rating")
        reason = item.get("reason")
        if type(value) is not int or not 0 <= value <= 5:
            raise ValueError(f"{name}: rating must be integer 0..5")
        if not isinstance(reason, str) or not reason.strip():
            raise ValueError(f"{name}: missing rationale")
        weighted += weight * value
    for name in sorted(required):
        item = gates.get(name)
        if item is None:
            issues.append(f"{name}: UNKNOWN (missing gate)")
            continue
        if not isinstance(item, Mapping) or item.get("status") not in rubric["gate_statuses"]:
            raise ValueError(f"{name}: invalid gate status")
        if not isinstance(item.get("reason"), str) or not item["reason"].strip():
            raise ValueError(f"{name}: missing rationale")
        if item["status"] in {"FAIL", "UNKNOWN"}:
            issues.append(f"{name}: {item['status']}")
        if item["status"] == "NOT_APPLICABLE" and name not in {"camera_design", "capability"}:
            issues.append(f"{name}: NOT_APPLICABLE not accepted for this gate")
    # All weights integer; sum(weight * rating / 5) rounded half up.
    score = (2 * weighted + 5) // 10 if complete else None
    tier = next((t["decision"] for t in rubric["tiers"] if score is not None and t["min"] <= score <= t["max"]), None)
    return {
        "score": score,
        "tier": tier,
        "decision": "BLOCKED_OR_PROVISIONAL" if issues else tier,
        "issues": issues,
        "validation": "DESIGN_SELF_REPORTED_ONLY",
        "render_validation": "NOT_RUN",
        "performance_validation": "NOT_MEASURED",
        "execution_authorized": False,
    }
