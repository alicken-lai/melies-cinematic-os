# SPDX-License-Identifier: Apache-2.0
"""Camera instruction checks. Exclusive pairs always fail; compounds must be explicit."""

from __future__ import annotations

MOTION_PHRASES: tuple[str, ...] = (
    "dolly zoom",
    "dolly in",
    "dolly out",
    "dolly left",
    "dolly right",
    "zoom in",
    "zoom out",
    "whip pan",
    "pan left",
    "pan right",
    "tilt up",
    "tilt down",
    "crane up",
    "crane down",
    "push in",
    "pull out",
    "tracking",
    "orbit",
    "handheld",
    "pedestal",
    "jib",
    "aerial",
    "truck",
)

EXCLUSIVE_PAIRS: tuple[tuple[str, str], ...] = (
    ("dolly in", "dolly out"),
    ("dolly left", "dolly right"),
    ("zoom in", "zoom out"),
    ("pan left", "pan right"),
    ("tilt up", "tilt down"),
    ("crane up", "crane down"),
    ("push in", "pull out"),
)

STATIC_MARKERS: tuple[str, ...] = ("locked-off", "locked off", "static", "fixed cam")


def motions_in(camera: str) -> list[str]:
    lowered = camera.casefold()
    found: list[str] = []
    occupied = [False] * len(lowered)
    for phrase in sorted(MOTION_PHRASES, key=len, reverse=True):
        start = 0
        while True:
            idx = lowered.find(phrase, start)
            if idx < 0:
                break
            end = idx + len(phrase)
            if not any(occupied[idx:end]):
                for pos in range(idx, end):
                    occupied[pos] = True
                if phrase not in found:
                    found.append(phrase)
            start = idx + 1
    return found


def is_static(camera: str) -> bool:
    lowered = camera.casefold()
    return any(marker in lowered for marker in STATIC_MARKERS)


def camera_errors(camera: str, compatible_compound: bool) -> list[str]:
    errors: list[str] = []
    found = motions_in(camera)
    if is_static(camera) and found:
        errors.append(
            "mutually exclusive camera instructions: a locked or static camera is combined with a move"
        )
    for left, right in EXCLUSIVE_PAIRS:
        if left in found and right in found:
            errors.append(f"mutually exclusive camera instructions: '{left}' and '{right}'")
    if len(found) >= 2 and not compatible_compound and not errors:
        errors.append(
            "compound camera motion requires compatible_compound=true; exclusive pairs remain rejected"
        )
    return errors
