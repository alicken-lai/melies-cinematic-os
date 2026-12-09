# SPDX-License-Identifier: Apache-2.0
"""Segment SRC-002 so every logical line is classified once. No text is copied into public data."""

from __future__ import annotations

import hashlib
import re
from typing import Any

from engine.constants import (
    EXPECTED_SRC002_LINES,
    EXPECTED_STYLE_STARTS,
    GUIDE_ROLES,
)

_TOPIC_RE = re.compile(r"^(?:0[1-9]|1[0-4])\s*[-—]")
_GUIDE_PREFIX = "電影感影片製作：六大網站"
_RETENTION_PREFIX = "「開頭三秒"
_NARRATIVE_EXACT = "5 階段病毒式敘事框架"
_BRIDGE_EXACT = "三秒留住觀眾 + 5 階段病毒式敘事框架"
_TOPIC_HEADING = "電影預告片模板主題列表"
_SECTION_RE = re.compile(r"^([一二三四五六])、")
_STYLE_PATTERNS: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"^14 — K-POP FASHION POP"), "STY-14"),
    (re.compile(r"^13 — CYBERPUNK ANIME ACTION"), "STY-13"),
    (re.compile(r"^12 - AAA Cinematic"), "STY-12"),
    (re.compile(r"^10 - K-DRAMA FANTASY"), "STY-10"),
    (re.compile(r"^11 - HOLLYWOOD CINEMATIC TRAILER$"), "STY-11"),
    (re.compile(r"^09-K-DRAMA FANTASY"), "STY-10"),
    (re.compile(r"^08-K-DRAMA REVENGE"), "STY-09"),
    (re.compile(r"^07-K-DRAMA ROMANCE"), "STY-08"),
    (re.compile(r"^06-MAGICAL REALISM$"), "STY-06"),
    (re.compile(r"^05-PSYCHOLOGICAL HORROR — THE UNSEEN$"), "STY-05"),
    (re.compile(r"^04-RETRO FUTURISM — ECHOES OF TOMORROW$"), "STY-04"),
    (re.compile(r"^03-LUXURY VISUAL POETRY — THE ART OF DESIRE$"), "STY-03"),
    (re.compile(r"^02-NEON NOIR — SHADOW PROTOCOL$"), "STY-02"),
    (re.compile(r"^01-JAPANESE ANIME THEATRICAL TRAILER$"), "STY-01"),
    (re.compile(r"^07-CINEMATIC DREAMCORE$"), "STY-07"),
)
_LEGACY_RE = re.compile(r"^(\d{2})\s*[-—]")
_V17_RE = re.compile(r"^HOLLYWOOD CINEMATIC TRAILER MASTER PROMPT V17")
_V16_RE = re.compile(r"^HOLLYWOOD CINEMATIC TRAILER MASTER PROMPT V16")


def _sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def find_topic_clusters(lines: list[str], *, min_size: int = 10) -> list[list[int]]:
    numbered = [index for index, line in enumerate(lines, start=1) if _TOPIC_RE.match(line.strip())]
    if not numbered:
        return []
    groups: list[list[int]] = [[numbered[0]]]
    for line_no in numbered[1:]:
        if line_no - groups[-1][-1] <= 2:
            groups[-1].append(line_no)
        else:
            groups.append([line_no])
    return [group for group in groups if len(group) >= min_size]


def _style_id_for(line: str) -> str | None:
    for pattern, style_id in _STYLE_PATTERNS:
        if pattern.match(line):
            return style_id
    return None


def _dedupe_anchors(anchors: list[dict[str, Any]]) -> list[dict[str, Any]]:
    kept: list[dict[str, Any]] = []
    for anchor in anchors:
        if (
            kept
            and anchor["kind"] == kept[-1]["kind"]
            and anchor.get("style_id") == kept[-1].get("style_id")
            and anchor["line"] - kept[-1]["line"] <= 5
        ):
            continue
        kept.append(anchor)
    return kept


def _public_segment(segment: dict[str, Any]) -> dict[str, Any]:
    hidden = {"text", "lines", "raw_bytes"}
    return {key: value for key, value in segment.items() if not key.startswith("_") and key not in hidden}


def segment_src002(
    lines: list[str],
    raw_parts: list[bytes],
    *,
    min_topic_cluster: int = 10,
    check_expected: bool = False,
) -> dict[str, Any]:
    if len(raw_parts) != len(lines):
        raise RuntimeError("raw line parts do not match logical lines")
    clusters = find_topic_clusters(lines, min_size=min_topic_cluster)
    cluster_lines = {line_no for cluster in clusters for line_no in cluster}
    anchors: list[dict[str, Any]] = []
    for cluster in clusters:
        start = cluster[0]
        if start > 1 and lines[start - 2].strip() == _TOPIC_HEADING:
            start -= 1
        anchors.append({"line": start, "kind": "topic_list", "style_id": None})

    for index, raw in enumerate(lines, start=1):
        line = raw.strip()
        if line.startswith(_GUIDE_PREFIX):
            anchors.append({"line": index, "kind": "guide", "style_id": None})
            continue
        if line.startswith(_RETENTION_PREFIX):
            anchors.append({"line": index, "kind": "retention", "style_id": None})
            continue
        if line == _NARRATIVE_EXACT:
            anchors.append({"line": index, "kind": "narrative", "style_id": None})
            continue
        if line == _BRIDGE_EXACT:
            anchors.append({"line": index, "kind": "framework_bridge", "style_id": None})
            continue
        if "docs.google.com" in line:
            start = index - 1 if index > 1 and "Melies Cinematic Techniques" in lines[index - 2] else index
            anchors.append({"line": start, "kind": "locator_note", "style_id": None, "url_published": False})
            continue
        if index in cluster_lines:
            continue
        style_id = _style_id_for(line)
        if style_id is not None:
            anchors.append({"line": index, "kind": "style", "style_id": style_id})

    anchors = _dedupe_anchors(sorted(anchors, key=lambda item: int(item["line"])))
    segments: list[dict[str, Any]] = []
    if not anchors:
        raise RuntimeError("no SRC-002 anchors detected")
    if int(anchors[0]["line"]) > 1:
        segments.append(_make_segment(lines, raw_parts, 1, int(anchors[0]["line"]) - 1, "preamble", None))
    for position, anchor in enumerate(anchors):
        start = int(anchor["line"])
        end = int(anchors[position + 1]["line"]) - 1 if position + 1 < len(anchors) else len(lines)
        segment = _make_segment(lines, raw_parts, start, end, str(anchor["kind"]), anchor.get("style_id"))
        if anchor["kind"] == "locator_note":
            segment["url_published"] = False
        segments.append(segment)

    _annotate_styles(lines, segments)
    _annotate_guides(lines, segments)
    coverage = _coverage(segments, len(lines))
    errors = list(coverage["errors"])
    if check_expected:
        errors.extend(_expected_errors(lines, segments))
    pairs = compare_duplicates(segments)
    style_ids = sorted({str(item["style_id"]) for item in segments if item["kind"] == "style"})
    return {
        "logical_lines": len(lines),
        "lines_accounted": coverage["lines_accounted"],
        "gap_count": coverage["gap_count"],
        "overlap_count": coverage["overlap_count"],
        "errors": errors,
        "segments": [_public_segment(item) for item in segments],
        "duplicate_pairs": pairs,
        "style_ids": style_ids,
        "style_identity_count": len(style_ids),
        "style_segment_count": sum(1 for item in segments if item["kind"] == "style"),
        "topic_clusters": [[item[0], item[-1], len(item)] for item in clusters],
    }


def _make_segment(
    lines: list[str],
    raw_parts: list[bytes],
    start: int,
    end: int,
    kind: str,
    style_id: str | None,
) -> dict[str, Any]:
    chunk = lines[start - 1 : end]
    raw = b"".join(raw_parts[start - 1 : end])
    normalized = [" ".join(line.split()) for line in chunk if line.strip()]
    norm_bytes = "\n".join(normalized).encode("utf-8")
    return {
        "kind": kind,
        "style_id": style_id,
        "line_start": start,
        "line_end": end,
        "line_count": end - start + 1,
        "blank_lines": sum(1 for line in chunk if not line.strip()),
        "byte_sha256": _sha256_bytes(raw),
        "normalized_sha256": _sha256_bytes(norm_bytes),
        "normalized_line_count": len(normalized),
        "_lines": chunk,
    }


def _annotate_styles(lines: list[str], segments: list[dict[str, Any]]) -> None:
    occurrence: dict[str, int] = {}
    for segment in segments:
        if segment["kind"] != "style" or not segment.get("style_id"):
            continue
        style_id = str(segment["style_id"])
        occurrence[style_id] = occurrence.get(style_id, 0) + 1
        segment["occurrence"] = occurrence[style_id]
        heading = next((line.strip() for line in segment["_lines"] if line.strip()), "")
        legacy = _LEGACY_RE.match(heading)
        legacy_number = legacy.group(1) if legacy else None
        stable_number = style_id.split("-")[1]
        segment["legacy_number"] = legacy_number
        segment["numbering_conflict"] = bool(legacy_number and legacy_number != stable_number)
        segment["template_id"] = f"TPL-{style_id}-OCC{segment['occurrence']}"
        segment["version_tokens"] = []
        segment["masters"] = []
        if style_id != "STY-11":
            continue
        v17 = _first_matching(lines, segment["line_start"], segment["line_end"], _V17_RE)
        v16 = _first_matching(lines, segment["line_start"], segment["line_end"], _V16_RE)
        if v17 is not None:
            segment["version_tokens"].append("V17")
            v17_end = (v16 - 1) if v16 is not None else segment["line_end"]
            segment["masters"].append({"version": "V17", "line_start": v17, "line_end": v17_end, "preferred": False, "canonical": False})
        if v16 is not None:
            segment["version_tokens"].append("V16")
            segment["masters"].append({"version": "V16", "line_start": v16, "line_end": segment["line_end"], "preferred": False, "canonical": False})
        numbered = [
            line_no
            for line_no in range(segment["line_start"], segment["line_end"] + 1)
            if re.match(r"^\d{2} — ", lines[line_no - 1].strip())
        ]
        segment["internal_numbered_section_lines"] = numbered


def _first_matching(lines: list[str], start: int, end: int, pattern: re.Pattern[str]) -> int | None:
    for line_no in range(start, end + 1):
        if pattern.match(lines[line_no - 1].strip()):
            return line_no
    return None


def _annotate_guides(lines: list[str], segments: list[dict[str, Any]]) -> None:
    occurrence = 0
    for segment in segments:
        if segment["kind"] != "guide":
            continue
        occurrence += 1
        segment["occurrence"] = occurrence
        sections: list[dict[str, Any]] = []
        for line_no in range(segment["line_start"], segment["line_end"] + 1):
            match = _SECTION_RE.match(lines[line_no - 1].strip())
            if match:
                numeral = match.group(1)
                sections.append({"line": line_no, "numeral": numeral, "role": GUIDE_ROLES[numeral]})
        for index, section in enumerate(sections):
            section_end = sections[index + 1]["line"] - 1 if index + 1 < len(sections) else segment["line_end"]
            bullets = 0
            for line_no in range(section["line"], section_end + 1):
                stripped = lines[line_no - 1].strip()
                if stripped.startswith("- "):
                    bullets += 1
            section["line_end"] = section_end
            section["bullet_count"] = bullets
        segment["sections"] = sections
        segment["section_count"] = len(sections)


def _coverage(segments: list[dict[str, Any]], total: int) -> dict[str, Any]:
    errors: list[str] = []
    covered = 0
    cursor = 1
    for segment in segments:
        start = int(segment["line_start"])
        end = int(segment["line_end"])
        if start > cursor:
            errors.append(f"gap {cursor}-{start - 1}")
        if start < cursor:
            errors.append(f"overlap at {start}")
        if end < start:
            errors.append(f"inverted segment {start}-{end}")
        covered += max(0, end - start + 1)
        cursor = end + 1
    if cursor != total + 1:
        errors.append(f"coverage ended at {cursor - 1}, expected {total}")
    gap_count = sum(1 for item in errors if item.startswith("gap"))
    overlap_count = sum(1 for item in errors if item.startswith("overlap"))
    return {
        "lines_accounted": covered if not errors else covered,
        "gap_count": gap_count,
        "overlap_count": overlap_count,
        "errors": errors,
    }


def _expected_errors(lines: list[str], segments: list[dict[str, Any]]) -> list[str]:
    errors: list[str] = []
    if len(lines) != EXPECTED_SRC002_LINES:
        errors.append(f"logical lines {len(lines)} != {EXPECTED_SRC002_LINES}")
    actual = [(int(item["line_start"]), str(item["style_id"])) for item in segments if item["kind"] == "style"]
    if actual != list(EXPECTED_STYLE_STARTS):
        errors.append("style starts differ from the measured snapshot")
        errors.append(f"actual_style_starts={actual}")
    return errors


def compare_duplicates(segments: list[dict[str, Any]]) -> list[dict[str, Any]]:
    grouped: dict[str, list[dict[str, Any]]] = {}
    for segment in segments:
        if segment["kind"] in {"guide", "retention", "narrative", "topic_list"}:
            key = str(segment["kind"])
        elif segment["kind"] == "style" and segment.get("style_id") == "STY-10":
            key = "STY-10"
        else:
            continue
        grouped.setdefault(key, []).append(segment)
    pairs: list[dict[str, Any]] = []
    for key, items in grouped.items():
        if len(items) < 2:
            continue
        for left, right in zip(items, items[1:], strict=False):
            pairs.append(_classify_pair(key, left, right))
    return pairs


def _classify_pair(key: str, left: dict[str, Any], right: dict[str, Any]) -> dict[str, Any]:
    if left["byte_sha256"] == right["byte_sha256"]:
        classification = "byte_identical"
        first_diff = None
    elif left["normalized_sha256"] == right["normalized_sha256"]:
        classification = "whitespace_equivalent"
        first_diff = None
    else:
        classification = "materially_different"
        first_diff = _first_diff_line(left, right)
    result = {
        "pair": key,
        "classification": classification,
        "left": {"line_start": left["line_start"], "line_end": left["line_end"], "byte_sha256": left["byte_sha256"]},
        "right": {"line_start": right["line_start"], "line_end": right["line_end"], "byte_sha256": right["byte_sha256"]},
        "first_diff_line": first_diff,
        "decision": "retain_both",
        "discarded": False,
    }
    if key == "topic_list":
        left_rows = [" ".join(line.split()) for line in left["_lines"] if _TOPIC_RE.match(line.strip())]
        right_rows = [" ".join(line.split()) for line in right["_lines"] if _TOPIC_RE.match(line.strip())]
        result["topic_row_count"] = [len(left_rows), len(right_rows)]
        result["topic_rows_classification"] = (
            "whitespace_equivalent" if left_rows == right_rows else "materially_different"
        )
    return result


def _first_diff_line(left: dict[str, Any], right: dict[str, Any]) -> int | None:
    left_lines = [" ".join(line.split()) for line in left["_lines"]]
    right_lines = [" ".join(line.split()) for line in right["_lines"]]
    limit = min(len(left_lines), len(right_lines))
    for offset in range(limit):
        if left_lines[offset] != right_lines[offset]:
            return int(left["line_start"]) + offset
    if len(left_lines) != len(right_lines):
        return int(left["line_start"]) + limit
    return None


def extract_master_text(lines: list[str], start: int, end: int) -> str:
    return "\n".join(lines[start - 1 : end]) + "\n"


def guide_bullets(lines: list[str], segments: list[dict[str, Any]]) -> list[dict[str, Any]]:
    bullets: list[dict[str, Any]] = []
    for segment in segments:
        if segment["kind"] != "guide":
            continue
        sections = segment.get("sections") or []
        for section in sections:
            for line_no in range(int(section["line"]), int(section["line_end"]) + 1):
                stripped = lines[line_no - 1].strip()
                if not stripped.startswith("- "):
                    continue
                body = stripped[2:].strip()
                if "（" in body:
                    label = body.split("（", 1)[0].strip()
                    label_kind = "en"
                elif "：" in body:
                    label = body.split("：", 1)[0].strip()
                    label_kind = "zh"
                else:
                    label = body
                    label_kind = "raw"
                bullets.append(
                    {
                        "line": line_no,
                        "occurrence": segment.get("occurrence"),
                        "role": section["role"],
                        "label": label,
                        "label_kind": label_kind,
                    }
                )
    return bullets
