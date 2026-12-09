# SPDX-License-Identifier: Apache-2.0
"""Deterministic UTF-8 JSON helpers. No timestamps."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any


def _atomic_write(path: Path, data: bytes) -> None:
    """Replace a file via a temporary sibling.

    A Windows OSError 22 was observed once on dist/techniques.json and did not
    reproduce. This writer retries once. That is not a claim the error is gone.
    """
    temporary = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    try:
        temporary.write_bytes(data)
        os.replace(temporary, path)
    except OSError:
        if temporary.exists():
            temporary.unlink()
        path.write_bytes(data)


def dump_json(path: Path, obj: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    _atomic_write(path, text.encode("utf-8"))


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def dump_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not text.endswith("\n"):
        text += "\n"
    _atomic_write(path, text.replace("\r\n", "\n").encode("utf-8"))
