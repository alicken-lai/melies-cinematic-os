# SPDX-License-Identifier: Apache-2.0
"""Deterministic prompt rendering from a structured plan. No model calls."""

from __future__ import annotations

from typing import Any, Literal, Never

from engine.optics import render_optics
from engine.rigging import render_viewpoint
from engine.plan import check_plan, editorial_frames, multi_clip_proposal

TargetName = Literal["google-flow", "model-agnostic"]


def _never(value: Never) -> Never:
    raise RuntimeError(f"unhandled target: {value!r}")


def capability_status(capabilities: dict[str, Any]) -> str:
    status = capabilities.get("status")
    if status in {"capability_unverified", "verified", "incompatible"}:
        return str(status)
    if capabilities.get("supported_duration") == "unknown":
        return "capability_unverified"
    return "capability_unverified"


def render_plan(plan: dict[str, Any], capabilities: dict[str, Any], *, target: TargetName) -> str:
    errors = check_plan(plan)
    if errors:
        raise ValueError("Invalid shot plan: " + "; ".join(errors))
    duration_ms = int(plan["duration_ms"])
    fps = plan.get("fps_requested")
    frames = editorial_frames(duration_ms, fps) if isinstance(fps, int) else None
    status = capability_status(capabilities)
    proposal = multi_clip_proposal(duration_ms, capabilities.get("supported_duration"))
    reference = plan.get("reference_lock") or {}
    supplied = bool(reference.get("supplied"))
    lines: list[str] = [
        "MÉLIÈS CINEMATIC OS — SYNTHETIC OR STRUCTURED PROMPT RENDER",
        "NO VIDEO WAS GENERATED. NO MODEL API WAS CALLED.",
        "MODULE 18 v1.2 CAMERA GATE: STRUCTURAL PASS (OPTICS + SUPPORT + STABILITY); ICP TEXT TRANSLATION; DIRECTOR REVIEW AND RENDER VALIDATION NOT_RUN.",
        f"TARGET: {target}",
        f"CAPABILITY STATUS: {status}",
        f"REQUESTED EDITORIAL DURATION_MS: {duration_ms}",
        "DURATION STATUS: editorial target; native support is not assumed",
        f"FPS REQUESTED: {fps if fps is not None else 'unspecified'}",
        (
            f"EDITORIAL FRAME COUNT: {frames} (arithmetic only, not a native capability)"
            if frames is not None
            else "EDITORIAL FRAME COUNT: unavailable"
        ),
        f"ASPECT RATIO: {plan.get('aspect_ratio')}",
        f"STYLE ID: {plan.get('style_id')}",
        f"TEMPLATE VERSION: {plan.get('template_version')}",
        (
            "REFERENCE LOCK: a reference was supplied; identity constraints in the plan outrank style defaults"
            if supplied
            else "REFERENCE LOCK: no reference supplied; do not claim inspection of a poster, face, or identity"
        ),
        f"NARRATIVE BEATS: {', '.join(plan.get('narrative_beats') or [])}",
        "NARRATIVE STATUS: STOP/STAY/FEEL/FINISH/SEND is a creative heuristic, not measured performance",
        "VIRALITY: no guarantee",
        "",
        "SHOTS",
    ]
    for index, shot in enumerate(plan["shots"], start=1):
        techniques = ", ".join(shot.get("technique_ids") or []) or "(none)"
        compound = "explicit compound" if shot.get("compatible_compound") else "single dominant move"
        lines.extend(
            [
                f"SHOT {index} [{shot['start_ms']}-{shot['end_ms']} ms] purpose={shot['narrative_purpose']} camera_mode={compound}",
                f"Action: {shot['action']}",
                f"Framing: {shot.get('framing', '')}",
                f"Viewpoint: {render_viewpoint(shot['camera'])}",
                f"Optics: {render_optics(shot['optics'])}",
                f"Light: {shot.get('light', '')}",
                f"Audio: {shot['audio']}",
                f"Transition: {shot.get('transition', '')}",
                f"Technique IDs: {techniques}",
                "",
            ]
        )
    lines.extend(
        [
            "CONSTRAINTS",
            "- One dominant action per shot.",
            "- Do not invent poster facts, names, logos, or identity.",
            "- User constraints and reference identity outrank stylistic defaults.",
            "- Shot logic outranks decorative technique density.",
            "- Invisible Camera Protocol: the observing viewpoint is not a visible story object. Keep unintended filming apparatus, its operator, shadows and reflections outside the depicted world; preserve explicitly intended narrative objects.",
            "",
            "CAPABILITY DETAIL",
            f"- supported_duration: {capabilities.get('supported_duration')}",
            f"- audio_support: {capabilities.get('audio_support', 'unknown')}",
            f"- fps_support: {capabilities.get('fps_support', 'unknown')}",
            f"- evidence_url: {capabilities.get('evidence_url')}",
            f"- verified_on: {capabilities.get('verified_on')}",
        ]
    )
    if proposal is None:
        lines.append("- multi-clip proposal: none (native duration is unknown or already compatible)")
    else:
        lines.append(
            "- multi-clip proposal: "
            f"{proposal['clips_ms']} summing to {proposal['clip_sum_ms']} ms; editorial total unchanged"
        )
    lines.extend(
        [
            "",
            "PROVENANCE",
            f"- style_id: {plan.get('style_id')}",
            f"- template_version: {plan.get('template_version')}",
            "- rights: plan text is caller-supplied; this renderer adds no third-party source wording",
            "- model call: none",
            "",
            "選用說明",
            "這是結構化計畫的確定性轉寫，不是影片生成結果。",
            "時間軸是編輯目標。目標模型的原生時長、fps 與音訊若為 unknown，狀態就是 capability_unverified。",
            "沒有提供參考時，不宣稱看過海報或人物身份。",
            "五階段是創作檢查啟發，不是實測留存或傳播效果。",
            "不保證病毒式表現。",
        ]
    )
    match target:
        case "google-flow":
            lines.append("轉寫目標：Google Flow 能力表。能力未驗證時，不把 15 秒或 24fps 寫成該產品的原生保證。")
        case "model-agnostic":
            lines.append("轉寫目標：與特定模型無關的編輯計畫。")
        case _ as unreachable:
            _never(unreachable)
    return "\n".join(lines) + "\n"
