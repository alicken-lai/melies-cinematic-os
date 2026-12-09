# SPDX-License-Identifier: Apache-2.0
"""Staged fictional action plans. Validation is not a generation result."""

from __future__ import annotations

from typing import Any

from engine.camera import camera_errors

FORBIDDEN_ADAPTER_TOKENS = ("wushu_action", "kungfu combat")
TOKEN_ADAPTER = "minimax-h3"


def check_action_sequence(sequence: dict[str, Any]) -> list[str]:
    """Validate a fictional choreography plan. A 2–3 second beat is optional."""
    errors: list[str] = []
    if sequence.get("fiction_class") != "staged_choreography":
        errors.append("sequence must be marked staged_choreography")
    if sequence.get("real_world_instruction") is not False:
        errors.append("real-world combat instruction is rejected")
    if sequence.get("model_verification_status") not in {None, "capability_unverified"}:
        if sequence.get("empirical_evidence_present") is not True:
            errors.append("model capability was claimed without local evidence")
    characters = set(sequence.get("character_ids") or [])
    props = {item.get("id") for item in sequence.get("props") or []}
    beats = sequence.get("beats") or []
    if not beats:
        errors.append("sequence has no beats")
        return errors
    ordered = sorted(beats, key=lambda item: int(item.get("start_ms") or 0))
    duration = sequence.get("duration_ms")
    allow_gaps = sequence.get("allow_timeline_gaps") is True
    cursor = 0
    seen_locations: dict[str, str] = {}
    for beat in ordered:
        start = beat.get("start_ms")
        end = beat.get("end_ms")
        if not isinstance(start, int) or not isinstance(end, int) or end <= start:
            errors.append(f"{beat.get('id')} has an invalid interval")
            continue
        if start > cursor and not allow_gaps:
            errors.append(f"timeline gap before {beat.get('id')}")
        if start < cursor:
            errors.append(f"timeline overlap at {beat.get('id')}")
        cursor = max(cursor, end)
        for actor in beat.get("character_ids") or []:
            if actor not in characters:
                errors.append(f"{beat.get('id')} uses unknown character {actor}")
        prop_id = beat.get("prop_id")
        if prop_id is not None and prop_id not in props:
            errors.append(f"{beat.get('id')} uses unknown prop {prop_id}")
        location = beat.get("location")
        for actor in beat.get("character_ids") or []:
            previous = seen_locations.get(actor)
            if previous and location and previous != location and beat.get("travel_shown") is not True:
                errors.append(f"{actor} changes place in {beat.get('id')} without a shown travel")
            if location:
                seen_locations[actor] = location
        camera = beat.get("camera")
        if isinstance(camera, str):
            errors.extend(camera_errors(camera, bool(beat.get("compatible_compound"))))
    if isinstance(duration, int) and cursor != duration and not allow_gaps:
        errors.append("beats do not cover the editorial duration")
    return errors


def render_action_prompt(sequence: dict[str, Any], adapter: str) -> str:
    """Render a model-agnostic plan. LoRA tokens stay on their own adapter."""
    lines = [
        "Staged fictional choreography.",
        f"Sequence {sequence.get('id')}.",
    ]
    if adapter == TOKEN_ADAPTER and sequence.get("allow_model_token") is True:
        token = str(sequence.get("model_token") or "").strip()
        if token:
            lines.append(token)
    for beat in sequence.get("beats") or []:
        lines.append(
            f"{beat.get('id')} {beat.get('start_ms')}-{beat.get('end_ms')} ms: {beat.get('visible_action')}"
        )
    lines.append("Model capability is unverified. A valid plan is not a generated video.")
    text = "\n".join(lines) + "\n"
    if adapter != TOKEN_ADAPTER:
        for token in FORBIDDEN_ADAPTER_TOKENS:
            if token in text:
                raise ValueError(f"{token} leaked into adapter {adapter}")
    return text
