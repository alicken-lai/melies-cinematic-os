# SPDX-License-Identifier: Apache-2.0
"""Keyword search over approved public records, or private records when asked."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from engine.jsonio import load_json


def search_records(records: list[dict[str, Any]], query: str, *, limit: int = 20) -> list[dict[str, Any]]:
    needle = query.casefold().strip()
    if not needle:
        return []
    hits: list[dict[str, Any]] = []
    for record in records:
        haystack = " ".join(
            str(record.get(field) or "")
            for field in ("id", "name_en", "name_zh_tw", "prompt_fragment", "category_id")
        ).casefold()
        if needle not in haystack:
            continue
        hits.append(
            {
                "category_id": record.get("category_id"),
                "id": record.get("id"),
                "name_en": record.get("name_en"),
                "rights_status": record.get("rights_status"),
            }
        )
        if len(hits) >= limit:
            break
    return hits


def load_search_records(root: Path, *, private: bool) -> list[dict[str, Any]]:
    if not private:
        catalog = load_json(root / "knowledge" / "techniques" / "catalog.json")
        return list(catalog.get("records") or [])
    path = root / "build" / "private" / "src001" / "techniques.json"
    if not path.exists():
        raise FileNotFoundError("private technique index is missing; run audit first")
    return list(load_json(path))
