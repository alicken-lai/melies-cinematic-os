# SPDX-License-Identifier: Apache-2.0
"""Shot-plan checks. Editorial timing is not a model capability claim."""

from __future__ import annotations

from typing import Any

from engine.camera import camera_errors
from engine.optics import optics_errors
from engine.constants import HOOK_POLICY_MAX_EXCLUSIVE, NARRATIVE_STAGES


def editorial_frames(duration_ms: int, fps_requested: int) -> int | None:
    if duration_ms < 0 or fps_requested <= 0 or duration_ms % 1000 != 0:
        return None
    return (duration_ms // 1000) * fps_requested


def check_plan(plan: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    shots = plan.get("shots")
    if not isinstance(shots, list) or not shots:
        return ["shot plan has no shots"]

    hooks = plan.get("hooks") or []
    if isinstance(hooks, list) and len(hooks) >= HOOK_POLICY_MAX_EXCLUSIVE:
        errors.append(
            "hook policy: do not attach all 12 retention hooks to one piece; this plan has "
            f"{len(hooks)}"
        )

    beats = plan.get("narrative_beats") or []
    if isinstance(beats, list):
        unknown = [beat for beat in beats if beat not in NARRATIVE_STAGES]
        if unknown:
            errors.append(f"unknown narrative beats: {unknown}")

    duration_ms = plan.get("duration_ms")
    if not isinstance(duration_ms, int):
        errors.append("duration_ms must be an integer")
        duration_ms = None

    prev_end: int | None = None
    total = 0
    for index, shot in enumerate(shots, start=1):
        if not isinstance(shot, dict):
            errors.append(f"shot {index} is not an object")
            continue
        start = shot.get("start_ms")
        end = shot.get("end_ms")
        if not isinstance(start, int) or not isinstance(end, int):
            errors.append(f"shot {index} needs integer start_ms and end_ms")
            continue
        if end <= start:
            errors.append(f"shot {index} duration must be positive")
        else:
            total += end - start
        if index == 1 and start != 0:
            errors.append("timeline must start at 0 ms")
        if prev_end is not None and start > prev_end:
            errors.append(f"gap before shot {index}: {prev_end} ms to {start} ms")
        if prev_end is not None and start < prev_end:
            errors.append(f"overlap at shot {index}: previous end {prev_end} ms, start {start} ms")
        prev_end = end
        action = shot.get("action")
        if not isinstance(action, str) or not action.strip():
            errors.append(f"shot {index} needs one dominant action")
        audio = shot.get("audio")
        if not isinstance(audio, str) or not audio.strip():
            errors.append(f"shot {index} needs an audio direction, including intentional silence")
        purpose = shot.get("narrative_purpose")
        if purpose not in NARRATIVE_STAGES:
            errors.append(f"shot {index} narrative_purpose must be one of {list(NARRATIVE_STAGES)}")
        for message in optics_errors(shot.get("optics"), shot.get("camera")):
            errors.append(f"shot {index}: {message}")
        camera = shot.get("camera")
        if not isinstance(camera, str) or not camera.strip():
            errors.append(f"shot {index} needs a camera instruction")
        else:
            for message in camera_errors(camera, bool(shot.get("compatible_compound"))):
                errors.append(f"shot {index}: {message}")

    if duration_ms is not None and prev_end is not None and prev_end != duration_ms:
        errors.append(
            f"duration_ms {duration_ms} does not match timeline end {prev_end}; total duration was not changed"
        )
    if duration_ms is not None and total != duration_ms:
        errors.append(f"shot durations sum to {total} ms, not duration_ms {duration_ms}")
    return errors


def multi_clip_proposal(duration_ms: int, supported_duration: object) -> dict[str, object] | None:
    """Propose clips only when a native duration is known and shorter than the editorial total."""
    if supported_duration == "unknown" or supported_duration is None:
        return None
    if not isinstance(supported_duration, int) or supported_duration <= 0:
        return None
    if duration_ms <= supported_duration:
        return None
    clips: list[int] = []
    remaining = duration_ms
    while remaining > 0:
        clip = min(supported_duration, remaining)
        clips.append(clip)
        remaining -= clip
    return {
        "status": "proposal_only",
        "editorial_total_ms": duration_ms,
        "native_clip_ms": supported_duration,
        "clips_ms": clips,
        "clip_sum_ms": sum(clips),
        "total_was_changed": False,
    }
