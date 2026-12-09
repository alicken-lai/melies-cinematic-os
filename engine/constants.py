# SPDX-License-Identifier: Apache-2.0
"""Owner-spec constants. These are structural identities, not copied prompt bodies."""

from __future__ import annotations

from typing import Final

CATEGORIES: Final[tuple[dict[str, object], ...]] = (
    {"category_id": "CAM", "slug": "camera-movement", "title_en": "Camera Movement", "declared_count": 86, "expected_observed": 64},
    {"category_id": "FRM", "slug": "framing-shot-size", "title_en": "Framing and Shot Size", "declared_count": 25, "expected_observed": 24},
    {"category_id": "ANG", "slug": "camera-angles", "title_en": "Camera Angles", "declared_count": 19, "expected_observed": 19},
    {"category_id": "LGT", "slug": "lighting", "title_en": "Lighting", "declared_count": 41, "expected_observed": 41},
    {"category_id": "CMP", "slug": "composition", "title_en": "Composition", "declared_count": 32, "expected_observed": 30},
    {"category_id": "OPT", "slug": "lenses-optics", "title_en": "Lenses and Optics", "declared_count": 17, "expected_observed": 17},
    {"category_id": "CLR", "slug": "color-film-look", "title_en": "Color and Film Look", "declared_count": 19, "expected_observed": 19},
    {"category_id": "TIM", "slug": "time-motion", "title_en": "Time and Motion", "declared_count": 21, "expected_observed": 17},
    {"category_id": "FX", "slug": "in-camera-optical-effects", "title_en": "In-Camera and Optical Effects", "declared_count": 57, "expected_observed": 50},
    {"category_id": "EDT", "slug": "editing-transitions", "title_en": "Editing and Transitions", "declared_count": 23, "expected_observed": 22},
    {"category_id": "ATM", "slug": "atmosphere-weather", "title_en": "Atmosphere and Weather", "declared_count": 13, "expected_observed": 13},
    {"category_id": "GEN", "slug": "genre-looks", "title_en": "Genre Looks", "declared_count": 27, "expected_observed": 27},
    {"category_id": "VIR", "slug": "viral-looks", "title_en": "Viral Looks", "declared_count": 44, "expected_observed": 43},
)

STYLES: Final[tuple[tuple[str, str], ...]] = (
    ("STY-01", "ANIME EMOTIONAL CINEMA"),
    ("STY-02", "NEON NOIR — SHADOW PROTOCOL"),
    ("STY-03", "LUXURY VISUAL POETRY"),
    ("STY-04", "RETRO FUTURISM — ECHOES OF TOMORROW"),
    ("STY-05", "PSYCHOLOGICAL HORROR — THE UNSEEN"),
    ("STY-06", "MAGICAL REALISM — THE WORLD BETWEEN WORLDS"),
    ("STY-07", "CINEMATIC DREAMCORE — THE ART OF IMPOSSIBLE REALITY"),
    ("STY-08", "K-DRAMA ROMANCE — WHEN LOVE FINDS US"),
    ("STY-09", "K-DRAMA REVENGE — THE PRICE OF POWER"),
    ("STY-10", "K-DRAMA FANTASY — ETERNAL DESTINY"),
    ("STY-11", "HOLLYWOOD ACTION BLOCKBUSTER — MAXIMUM IMPACT"),
    ("STY-12", "AAA CINEMATIC HIGH-IMPACT MOTION GRAPHICS TRAILER"),
    ("STY-13", "CYBERPUNK ANIME ACTION — NEON REBELLION"),
    ("STY-14", "K-POP FASHION POP — PINK SIGNAL"),
)

# Project style identities registered by owner decision D10. They are not source-derived (STYLES is) and
# registering an identity is not a rights or publication approval of any style body.
REGISTERED_STYLES: Final[tuple[tuple[str, str], ...]] = (
    ("STY-15", "WUXIA EPIC: LEGENDS OF THE WIND"),
    ("STY-16", "HONG KONG ACTION CINEMA: IRON RHYTHM"),
    ("STY-17", "SAMURAI CINEMA: THE SILENT BLADE"),
    ("STY-18", "MECHA WARFARE: TITAN PROTOCOL"),
    ("STY-19", "KAIJU CINEMA: AGE OF COLOSSUS"),
    ("STY-20", "HIGH-OCTANE CHASE: VELOCITY RISING"),
)
ALL_STYLES: Final[tuple[tuple[str, str], ...]] = STYLES + REGISTERED_STYLES
SOURCE_STYLE_IDENTITY_COUNT: Final[int] = len(STYLES)

NARRATIVE_STAGES: Final[tuple[str, ...]] = ("STOP", "STAY", "FEEL", "FINISH", "SEND")

GUIDE_ROLES: Final[dict[str, str]] = {
    "一": "visual-mood-and-light",
    "二": "physical-subject-motion",
    "三": "motion-and-transition-terms",
    "四": "camera-movement-formulas",
    "五": "director-craft-and-genre-presets",
    "六": "sound-and-editorial-rhythm",
}

# Measured anchors for the owner snapshot of SRC-002 (5125 logical lines).
# The segmenter still detects anchors; these values are a regression check.
EXPECTED_SRC002_LINES: Final[int] = 5125
EXPECTED_STYLE_STARTS: Final[tuple[tuple[int, str], ...]] = (
    (733, "STY-14"),
    (1142, "STY-13"),
    (1469, "STY-12"),
    (1622, "STY-10"),
    (2123, "STY-11"),
    (2631, "STY-10"),
    (3133, "STY-09"),
    (3628, "STY-08"),
    (4059, "STY-06"),
    (4257, "STY-05"),
    (4451, "STY-04"),
    (4637, "STY-03"),
    (4800, "STY-02"),
    (4928, "STY-01"),
    (5043, "STY-07"),
)

CANDIDATE_RANGES: Final[tuple[dict[str, object], ...]] = (
    {"name": "topic-list-window", "line_start": 1, "line_end": 17},
    {"name": "guide-1", "line_start": 20, "line_end": 229},
    {"name": "retention-1", "line_start": 231, "line_end": 247},
    {"name": "narrative-1", "line_start": 250, "line_end": 357},
    {"name": "STY-14", "line_start": 733, "line_end": 1141},
    {"name": "STY-13", "line_start": 1142, "line_end": 1468},
    {"name": "STY-12", "line_start": 1469, "line_end": 1621},
    {"name": "STY-10-occ1", "line_start": 1622, "line_end": 2122},
    {"name": "STY-11", "line_start": 2123, "line_end": 2630},
    {"name": "STY-10-occ2", "line_start": 2631, "line_end": 3132},
    {"name": "STY-09", "line_start": 3133, "line_end": 3627},
    {"name": "STY-08", "line_start": 3628, "line_end": 4058},
    {"name": "STY-06", "line_start": 4059, "line_end": 4256},
    {"name": "STY-05", "line_start": 4257, "line_end": 4450},
    {"name": "STY-04", "line_start": 4451, "line_end": 4636},
    {"name": "STY-03", "line_start": 4637, "line_end": 4799},
    {"name": "STY-02", "line_start": 4800, "line_end": 4927},
    {"name": "STY-01", "line_start": 4928, "line_end": 5042},
    {"name": "STY-07", "line_start": 5043, "line_end": 5125},
)

SUPPLIED_PUBLIC_URL = "https://melies.co/cinematic-techniques"
HOOK_POLICY_MAX_EXCLUSIVE = 12
EDITORIAL_DEFAULT_MS: Final[tuple[tuple[int, int, str], ...]] = (
    (0, 1000, "STOP"),
    (1000, 3000, "STAY"),
    (3000, 8000, "FEEL"),
    (8000, 12000, "FINISH"),
    (12000, 15000, "SEND"),
)
