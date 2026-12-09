# SPDX-License-Identifier: Apache-2.0
"""Deterministic UTF-8 JSON helpers. No timestamps."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def dump_json(path: Path, obj: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    path.write_bytes(text.encode("utf-8"))


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def dump_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not text.endswith("\n"):
        text += "\n"
    path.write_bytes(text.replace("\r\n", "\n").encode("utf-8"))
