# SPDX-License-Identifier: Apache-2.0
"""Module 18: enforce explicit optical or graphic decisions in structured shot plans."""
from __future__ import annotations

import math
from typing import Any

from engine.rigging import RIG_FIELDS, render_rigging, render_viewpoint, rigging_errors

TEXT_FIELDS = (
    "shot_size", "angle", "lens_type", "focus_target",
    "foreground", "midground", "background", "narrative_shot",
    "time_treatment", "reason",
)
NUMERIC_FIELDS = ("focal_length_mm", "aperture_f", "distance_m")
DEPTH_VALUES = {"shallow", "moderate", "deep", "selective"}
FOCUS_VALUES = {"locked", "tracking", "rack", "selective", "deep", "defocus", "infinity"}

def _nonempty(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())

def _positive(value: object) -> bool:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    try:
        return math.isfinite(value) and value > 0
    except OverflowError:
        return False

def optics_errors(optics: object, camera: object = None) -> list[str]:
    if not isinstance(optics, dict):
        return ["Module 18 CAMERA GATE: required optics object missing"]
    errors = []
    allowed = set(TEXT_FIELDS) | set(NUMERIC_FIELDS) | RIG_FIELDS | {"focus_destination", "mode", "focus_behavior", "depth_of_field"}
    if set(optics) - allowed:
        errors.append("Module 18 CAMERA GATE: unexpected optics fields")
    for key in TEXT_FIELDS:
        if not _nonempty(optics.get(key)):
            errors.append(f"Module 18 CAMERA GATE: optics.{key} needs an intentional decision")
    for key in (*NUMERIC_FIELDS, "focus_destination", "mode", "focus_behavior", "depth_of_field"):
        if key not in optics:
            errors.append(f"Module 18 CAMERA GATE: missing optics.{key}")
    mode = optics.get("mode")
    behavior = optics.get("focus_behavior")
    depth = optics.get("depth_of_field")
    if mode == "optical":
        for key in NUMERIC_FIELDS:
            if not _positive(optics.get(key)):
                errors.append(f"Module 18 CAMERA GATE: optical {key} needs a finite positive reference value")
        if not isinstance(depth, str) or depth not in DEPTH_VALUES:
            errors.append("Module 18 CAMERA GATE: optical depth_of_field must be shallow/moderate/deep/selective")
        if not isinstance(behavior, str) or behavior not in FOCUS_VALUES:
            errors.append("Module 18 CAMERA GATE: choose an optical focus behavior")
        if behavior == "deep" and depth != "deep":
            errors.append("Module 18 CAMERA GATE: deep focus contradicts non-deep depth_of_field")
        if behavior == "rack":
            destination = optics.get("focus_destination")
            if not _nonempty(destination):
                errors.append("Module 18 CAMERA GATE: rack focus needs a destination")
            elif _nonempty(optics.get("focus_target")) and destination.strip().casefold() == optics["focus_target"].strip().casefold():
                errors.append("Module 18 CAMERA GATE: rack focus source and destination must differ")
    elif mode == "graphic":
        for key in NUMERIC_FIELDS:
            if optics.get(key) is not None:
                errors.append(f"Module 18 CAMERA GATE: graphic {key} must be null")
        if depth != "not_applicable" or behavior != "graphic":
            errors.append("Module 18 CAMERA GATE: graphic route needs not_applicable depth and graphic focus")
    else:
        errors.append("Module 18 CAMERA GATE: select mode optical or graphic")
    if behavior != "rack" and optics.get("focus_destination") is not None:
        errors.append("Module 18 CAMERA GATE: non-rack focus_destination must be null")
    errors.extend(rigging_errors(optics, camera))
    return errors

def render_optics(optics: dict[str, Any]) -> str:
    mode = optics["mode"]
    if mode == "optical":
        lens = (
            f"{optics['lens_type']}; {optics['focal_length_mm']}mm full-frame-equivalent, "
            f"f/{optics['aperture_f']}, approx. subject distance {optics['distance_m']}m (design reference); "
            f"{optics['depth_of_field']} depth of field"
        )
    else:
        lens = f"{optics['lens_type']}; graphic view, optical parameters not applicable"
    shift = f" -> {optics['focus_destination']}" if optics["focus_behavior"] == "rack" else ""
    return (
        f"{optics['shot_size']}, {optics['angle']}; {lens}; "
        f"focus: {optics['focus_behavior']} on {optics['focus_target']}{shift}; "
        f"foreground: {optics['foreground']}; midground: {optics['midground']}; "
        f"background: {optics['background']}; {optics['narrative_shot']}; "
        f"time: {optics['time_treatment']}; intent: {render_viewpoint(optics['reason'])}; "
        f"{render_rigging(optics)}"
    )
