# SPDX-License-Identifier: Apache-2.0
"""Load the local pilot catalog.

Candidate bodies stay in build/private/original/pilot-records.json.
That path is gitignored. This module does not embed them.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from engine.jsonio import load_json

PILOT_DATE = "2026-12-09"
HISTORICAL_CATALOG_PATH = Path(__file__).resolve().parents[1] / "build" / "private" / "original" / "pilot-records.json"
PB002F_CATALOG_PATH = Path(__file__).resolve().parents[1] / "build" / "private" / "original" / "pilot-records-v2.json"
CURRENT_CATALOG_PATH = Path(__file__).resolve().parents[1] / "build" / "private" / "original" / "pilot-records-v3.json"
# The newest candidate revision is preferred. Earlier revision files are never modified and stay readable.
CATALOG_PATH = next(
    (path for path in (CURRENT_CATALOG_PATH, PB002F_CATALOG_PATH) if path.exists()),
    HISTORICAL_CATALOG_PATH,
)

ORIGINAL_CATEGORIES: tuple[dict[str, str], ...] = (
    {"category_id": "CAM", "slug": "camera-movement", "title_en": "Camera Movement", "title_zh_tw": "攝影機運動"},
    {"category_id": "FRM", "slug": "framing-shot-size", "title_en": "Framing and Shot Size", "title_zh_tw": "取景與景別"},
    {"category_id": "ANG", "slug": "camera-angles", "title_en": "Camera Angles", "title_zh_tw": "攝影角度"},
    {"category_id": "LGT", "slug": "lighting", "title_en": "Lighting", "title_zh_tw": "燈光"},
    {"category_id": "CMP", "slug": "composition", "title_en": "Composition", "title_zh_tw": "構圖"},
    {"category_id": "OPT", "slug": "lenses-optics", "title_en": "Lenses and Optics", "title_zh_tw": "鏡頭與光學"},
    {"category_id": "CLR", "slug": "color-film-look", "title_en": "Color and Film Look", "title_zh_tw": "色彩與影像質感"},
    {"category_id": "TIM", "slug": "time-motion", "title_en": "Time and Motion", "title_zh_tw": "時間與運動"},
    {"category_id": "OFX", "slug": "optical-effects", "title_en": "Optical Effects", "title_zh_tw": "光學效果"},
    {"category_id": "EDT", "slug": "editing-transitions", "title_en": "Editing and Transitions", "title_zh_tw": "剪輯與轉場"},
    {"category_id": "ATM", "slug": "atmosphere-weather", "title_en": "Atmosphere and Weather", "title_zh_tw": "氣氛與天氣"},
    {"category_id": "GEN", "slug": "genre-aesthetics", "title_en": "Genre Aesthetics", "title_zh_tw": "類型美學"},
    {"category_id": "VIR", "slug": "viral-effects", "title_en": "Viral Effects", "title_zh_tw": "病毒式視覺效果"},
    {"category_id": "SND", "slug": "sound-design", "title_en": "Sound Design", "title_zh_tw": "聲音設計"},
    {"category_id": "VIS", "slug": "visual-storytelling", "title_en": "Visual Storytelling", "title_zh_tw": "視覺敘事"},
    {"category_id": "CHR", "slug": "character-performance", "title_en": "Character Performance", "title_zh_tw": "角色表演"},
    {"category_id": "PRD", "slug": "production-design", "title_en": "Production Design", "title_zh_tw": "美術設計"},
    {"category_id": "GFX", "slug": "motion-graphics", "title_en": "Motion Graphics", "title_zh_tw": "動態圖形"},
    {"category_id": "ACN", "slug": "action-choreography", "title_en": "Action Choreography", "title_zh_tw": "動作編排"},
)


# An ID prefix is a historical namespace. Owner decision D16 moved this concept to Composition
# without changing its stable ID, so its category no longer equals its prefix.
CATEGORY_REASSIGNMENTS: dict[str, dict[str, str]] = {
    "MCO-ACN-0040": {"date": "2026-12-10", "decision": "D16", "from_category_id": "ACN", "to_category_id": "CMP"},
}


def expected_category(technique_id: str) -> str:
    reassigned = CATEGORY_REASSIGNMENTS.get(technique_id)
    if reassigned:
        return reassigned["to_category_id"]
    parts = technique_id.split("-")
    return parts[1] if len(parts) == 3 else ""


def pilot_records() -> list[dict[str, Any]]:
    """Return the local pilot, or an empty list when the gitignored catalog is absent."""
    if not CATALOG_PATH.exists():
        return []
    payload = load_json(CATALOG_PATH)
    rows = payload["records"] if isinstance(payload, dict) else payload
    return sorted(rows, key=lambda row: str(row.get("id")))
