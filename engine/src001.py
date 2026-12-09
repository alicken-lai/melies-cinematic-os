# SPDX-License-Identifier: Apache-2.0
"""Parse SRC-001 as data. One canonical ID per bullet row. Slashes are not split."""

from __future__ import annotations

import hashlib
import re
from typing import Any

from engine.constants import CATEGORIES

_CATEGORY_RE = re.compile(r"^[一二三四五六七八九十]+、\s+(.+?)（(\d+)\s*項）\s*$")
_NAME_RE = re.compile(r"^(.+?)（([^）]+)）：(.*)$")


def _sha256_text(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def parse_src001(text: str, *, file_sha256: str, url: str | None) -> dict[str, Any]:
    lines = text.splitlines()
    rows: list[dict[str, Any]] = []
    quarantine: list[dict[str, Any]] = []
    per_category: list[dict[str, Any]] = []
    cat_index = -1
    current: dict[str, Any] | None = None
    subheading = ""
    fingerprint_seen: dict[str, int] = {}
    unaccounted = 0

    def close_category() -> None:
        nonlocal current
        if current is not None:
            per_category.append(current)
            current = None

    for line_no, raw in enumerate(lines, start=1):
        line = raw.strip()
        if not line:
            continue
        cat_match = _CATEGORY_RE.match(line)
        if cat_match:
            close_category()
            cat_index += 1
            if cat_index >= len(CATEGORIES):
                quarantine.append({"line": line_no, "reason": "category_beyond_spec"})
                current = None
                continue
            spec = CATEGORIES[cat_index]
            title = cat_match.group(1)
            declared = int(cat_match.group(2))
            if spec["title_en"] not in title or declared != spec["declared_count"]:
                quarantine.append(
                    {
                        "line": line_no,
                        "reason": "category_heading_mismatch",
                        "category_id": spec["category_id"],
                        "declared_in_source": declared,
                    }
                )
            current = {
                "category_id": spec["category_id"],
                "slug": spec["slug"],
                "title_en": spec["title_en"],
                "declared_count": declared,
                "expected_observed": spec["expected_observed"],
                "observed_bullet_rows": 0,
                "slash_rows": 0,
                "naive_slash_extra": 0,
                "heading_line": line_no,
            }
            subheading = ""
            continue
        if line.startswith("【") and line.endswith("】"):
            subheading = line[1:-1]
            continue
        if line.startswith("\\-") or line.startswith("- "):
            body = line[2:].strip()
            if current is None:
                unaccounted += 1
                quarantine.append({"line": line_no, "reason": "bullet_outside_category"})
                continue
            name_match = _NAME_RE.match(body)
            if name_match is None:
                unaccounted += 1
                quarantine.append({"line": line_no, "reason": "bullet_parse_failed", "category_id": current["category_id"]})
                continue
            name_en = name_match.group(1).strip()
            name_zh = name_match.group(2).strip()
            fragment = name_match.group(3).strip()
            parts = [part.strip() for part in name_en.split("/") if part.strip()]
            slash_group = len(parts) > 1
            extra = len(parts) - 1 if slash_group else 0
            current["observed_bullet_rows"] += 1
            if slash_group:
                current["slash_rows"] += 1
                current["naive_slash_extra"] += extra
            base = _sha256_text(raw)
            fingerprint_seen[base] = fingerprint_seen.get(base, 0) + 1
            fingerprint = f"{base}#{fingerprint_seen[base]}"
            rows.append(
                {
                    "fingerprint": fingerprint,
                    "line_sha256": base,
                    "category_id": current["category_id"],
                    "slug": current["slug"],
                    "subheading": subheading,
                    "name_en": name_en,
                    "name_zh_tw": name_zh,
                    "prompt_fragment": fragment,
                    "line_start": line_no,
                    "line_end": line_no,
                    "slash_group": slash_group,
                    "slash_token_count": len(parts) if slash_group else 1,
                    "file_sha256": file_sha256,
                    "url": url,
                }
            )
            continue
        if line.startswith("\\=") or line.startswith("=") or line.startswith("來源") or line.startswith("說明") or line.startswith("建議") or line.startswith("Melies"):
            continue
        if "項）" in line:
            unaccounted += 1

    close_category()
    observed = len(rows)
    declared_sum = sum(int(item["declared_count"]) for item in per_category)
    slash_rows = sum(int(item["slash_rows"]) for item in per_category)
    slash_extra = sum(int(item["naive_slash_extra"]) for item in per_category)
    for item in per_category:
        item["naive_label_sum"] = int(item["observed_bullet_rows"]) + int(item["naive_slash_extra"])
        item["delta_declared_minus_naive"] = int(item["declared_count"]) - int(item["naive_label_sum"])
        item["delta_declared_minus_observed"] = int(item["declared_count"]) - int(item["observed_bullet_rows"])
    return {
        "logical_lines": len(lines),
        "category_count": len(per_category),
        "declared_sum": declared_sum,
        "observed_rows": observed,
        "gap": declared_sum - observed,
        "slash_rows": slash_rows,
        "naive_slash_extra": slash_extra,
        "naive_label_sum": observed + slash_extra,
        "slash_reconciliation": "unresolved",
        "unaccounted_bullet_like_lines": unaccounted,
        "quarantine": quarantine,
        "per_category": per_category,
        "rows": rows,
    }
