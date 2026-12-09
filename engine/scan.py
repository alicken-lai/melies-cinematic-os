# SPDX-License-Identifier: Apache-2.0
"""Public-tree checks. Source wording and private locators stay out of tracked output."""

from __future__ import annotations

from pathlib import Path

PUBLIC_DATA_DIRS = (
    "knowledge",
    "styles",
    "prompts",
    "frameworks",
    "adapters",
    "docs",
    "reports",
    "dist",
    "evals",
)

PUBLIC_DATA_ROOT_FILES = (
    "README.md",
    "README.zh-TW.md",
    "AGENTS.md",
    "CHANGELOG.md",
    "llms.txt",
)

_SHARE_QUERY = "usp=" + "sharing"
FORBIDDEN_PUBLIC_MARKERS = ("docs.google.com", _SHARE_QUERY)


def iter_public_data_files(root: Path) -> list[Path]:
    files: list[Path] = []
    for name in PUBLIC_DATA_ROOT_FILES:
        path = root / name
        if path.exists():
            files.append(path)
    for dirname in PUBLIC_DATA_DIRS:
        base = root / dirname
        if not base.exists():
            continue
        for path in base.rglob("*"):
            if path.is_file() and "__pycache__" not in path.parts and ".pytest_cache" not in path.parts:
                files.append(path)
    return files


def public_leak_errors(root: Path) -> list[str]:
    errors: list[str] = []
    for path in iter_public_data_files(root):
        if path.suffix.lower() not in {".md", ".json", ".txt", ".yml", ".yaml", ".py", ".toml"}:
            continue
        text = path.read_text(encoding="utf-8")
        for marker in FORBIDDEN_PUBLIC_MARKERS:
            if marker in text:
                errors.append(f"{path.relative_to(root).as_posix()} contains {marker}")
    return errors
