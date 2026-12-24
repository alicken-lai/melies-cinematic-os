# SPDX-License-Identifier: Apache-2.0
"""Module 18 v1.2: internal support decisions and invisible viewpoint compilation."""
from __future__ import annotations

import re
from typing import Any
from engine.camera import is_static

RIGS = {
    "RIG-01": "Handheld",
    "RIG-02": "Shoulder rig",
    "RIG-03": "Smartphone handheld",
    "RIG-04": "Body-mounted",
    "RIG-05": "Helmet-mounted",
    "RIG-06": "SnorriCam",
    "RIG-07": "Tripod",
    "RIG-08": "Locked-off fixed mount",
    "RIG-09": "Monopod",
    "RIG-10": "Gimbal",
    "RIG-11": "Steadicam",
    "RIG-12": "Easyrig-style suspension",
    "RIG-13": "Dolly",
    "RIG-14": "Slider",
    "RIG-15": "Crane",
    "RIG-16": "Jib",
    "RIG-17": "Robotic motion-control arm",
    "RIG-18": "Cable cam",
    "RIG-19": "Aerial camera drone",
    "RIG-20": "FPV drone",
    "RIG-21": "Vehicle rig",
    "RIG-22": "Underwater rig",
    "RIG-23": "Fixed CCTV",
    "RIG-24": "Virtual camera",
}

STABILITY = {
    "S0": "no visible residual shake",
    "S1": "very subtle drift",
    "S2": "natural breathing and grip micro-motion",
    "S3": "visible gait or platform-induced motion",
    "S4": "strong irregular shake and abrupt reframing",
    "S5": "high-intensity vibration and angular instability",
}
RIG_FIELDS = {"support_rig", "stability_level", "stability_cue"}
FIXED_RIGS = {"RIG-08", "RIG-23"}


def rigging_errors(optics: dict[str, Any], camera: object) -> list[str]:
    errors: list[str] = []
    rig = optics.get("support_rig")
    level = optics.get("stability_level")
    cue = optics.get("stability_cue")
    valid_rig = isinstance(rig, str) and rig in RIGS
    valid_level = isinstance(level, str) and level in STABILITY
    if not valid_rig:
        errors.append("Module 18 CAMERA GATE: select support_rig RIG-01 through RIG-24")
    if not valid_level:
        errors.append("Module 18 CAMERA GATE: select stability_level S0 through S5")
    if not isinstance(cue, str) or not cue.strip():
        errors.append("Module 18 CAMERA GATE: stability_cue needs visible behavior and narrative purpose")
    if optics.get("mode") == "graphic" and rig != "RIG-24":
        errors.append("Module 18 CAMERA GATE: graphic route needs virtual camera RIG-24")
    if valid_rig and rig in FIXED_RIGS:
        if level != "S0":
            errors.append("Module 18 CAMERA GATE: locked-off fixed support needs S0")
        if isinstance(camera, str) and not is_static(camera):
            errors.append("Module 18 CAMERA GATE: fixed support needs a locked-off/static camera instruction")
    if isinstance(camera, str) and is_static(camera) and valid_level and level != "S0":
        errors.append("Module 18 CAMERA GATE: locked-off camera contradicts non-S0 stability")
    return errors


# Translate capture-control language only, never narrative action or scene objects.
# Specific motions precede generic gear nouns; translations preserve the intended
# optical/physical movement. This is a bounded lexical layer, not a model guarantee.
VIEWPOINT_TRANSLATIONS = (
    ("dolly zoom", "viewpoint travel with an opposing field-of-view change"),
    ("dolly in", "viewpoint approaches physically"),
    ("dolly out", "viewpoint retreats physically"),
    ("dolly left", "viewpoint travels left"),
    ("dolly right", "viewpoint travels right"),
    ("dolly retreat", "physical viewpoint retreat"),
    ("crane up", "viewpoint rises in a smooth arc"),
    ("crane down", "viewpoint descends in a smooth arc"),
    ("shoulder-mounted camera", "viewpoint"),
    ("handheld smartphone shot", "view"),
    ("smartphone handheld", "viewpoint"),
    ("fluid-head tripod", "steadily pivoting viewpoint"),
    ("stabilized slider", "stabilized viewpoint"),
    ("locked-off fixed mount", "fixed viewpoint"),
    ("robotic motion-control arm", "precisely controlled viewpoint"),
    ("easyrig-style suspension", "supported viewpoint"),
    ("aerial camera drone", "elevated moving viewpoint"),
    ("fpv drone", "flying viewpoint"),
    ("camera operator", "viewpoint"),
    ("camera rig", "viewpoint"),
    ("shoulder rig", "viewpoint"),
    ("body-mounted", "body-relative viewpoint"),
    ("helmet-mounted", "head-relative viewpoint"),
    ("vehicle rig", "moving viewpoint"),
    ("underwater rig", "submerged viewpoint"),
    ("fixed cctv", "fixed observational viewpoint"),
    ("virtual camera", "virtual viewpoint"),
    ("camera tracks", "viewpoint tracks"),
    ("camera position", "viewpoint position"),
    ("camera rails", "linear viewpoint path"),
    ("dolly tracks", "linear viewpoint path"),
    ("fluid-head", "smooth"),
    ("camera slider", "linear viewpoint"),
    ("cable cam", "elevated linear viewpoint"),
    ("snorricam", "subject-relative viewpoint"),
    ("monopod", "supported viewpoint"),
    ("tripod", "stable viewpoint"),
    ("slider", "linear viewpoint"),
    ("gimbal", "stabilized viewpoint"),
    ("steadicam", "stabilized viewpoint"),
    ("dolly", "physical viewpoint travel"),
    ("crane", "rising or descending viewpoint"),
    ("jib", "arcing viewpoint"),
    ("drone", "elevated moving viewpoint"),
    ("handheld", "observer-like viewpoint"),
    ("smartphone", "viewpoint"),
    ("camera", "viewpoint"),
)

def render_viewpoint(text: str) -> str:
    """Describe observing-view behavior; retain unknown free text for review."""
    # Match once so replacement text is not recursively rewritten.
    substitutions = dict(VIEWPOINT_TRANSLATIONS)
    pattern = r"(?<![\w-])(?:" + "|".join(
        re.escape(term) for term in sorted(substitutions, key=len, reverse=True)
    ) + r")(?![\w-])"
    result = re.sub(pattern, lambda m: substitutions[m.group(0).casefold()], text,
                    flags=re.IGNORECASE)
    result = re.sub(r"\bRIG-\d{2}\b|\bS[0-5]\b", "", result,
                    flags=re.IGNORECASE)
    return result.strip()

def render_rigging(optics: dict[str, Any]) -> str:
    level = optics["stability_level"]
    return (
        f"view stability: {STABILITY[level]}; "
        f"visible response: {render_viewpoint(optics['stability_cue'])}"
    )
