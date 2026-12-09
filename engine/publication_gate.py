# SPDX-License-Identifier: Apache-2.0
"""Reject unapproved candidate bodies anywhere a normal push could publish them."""

from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path
from typing import Any

from engine.original_knowledge import is_publicly_eligible

IGNORED_PREFIXES = ("sources/private/", "build/", ".venv/", ".git/")
BODY_KEYS = frozenset(
    {
        "cinematic_applications",
        "definition_en",
        "definition_zh_tw",
        "emotional_intent",
        "negative_constraints",
        "prompt_en",
        "technical_principles",
        "visual_characteristics",
    }
)
FENCE_RE = re.compile(r"```(?:json)?\s*(\{.*?\}|\[.*?\])\s*```", re.DOTALL)


def _rel(path: Path, root: Path) -> str:
    return path.relative_to(root).as_posix()


def _ignored(rel: str) -> bool:
    return rel.startswith(IGNORED_PREFIXES) or "__pycache__" in rel or ".pytest_cache" in rel


def _walk(value: Any) -> list[dict[str, Any]]:
    found: list[dict[str, Any]] = []
    if isinstance(value, dict):
        found.append(value)
        for item in value.values():
            found.extend(_walk(item))
    elif isinstance(value, list):
        for item in value:
            found.extend(_walk(item))
    return found


def _long_text(value: Any) -> bool:
    if isinstance(value, str):
        return len(value) >= 20
    if isinstance(value, list):
        return sum(len(item) for item in value if isinstance(item, str)) >= 20
    return False


def _is_body(obj: dict[str, Any]) -> bool:
    present = [key for key in BODY_KEYS if _long_text(obj.get(key))]
    if not present:
        return False
    identifier = str(obj.get("id") or "")
    return identifier.startswith("MCO-") or any(key in present for key in ("definition_en", "definition_zh_tw", "prompt_en"))


def body_errors_in_payload(rel: str, payload: Any) -> list[str]:
    """Return gate errors for one parsed document."""
    if _ignored(rel):
        return []
    errors: list[str] = []
    for obj in _walk(payload):
        if not _is_body(obj):
            continue
        if is_publicly_eligible(obj):
            continue
        identifier = str(obj.get("id") or "unknown")
        errors.append(f"{rel} contains unapproved candidate body {identifier}")
    return errors


def _payloads_from_text(text: str) -> list[Any]:
    payloads: list[Any] = []
    stripped = text.strip()
    if stripped.startswith("{") or stripped.startswith("["):
        try:
            payloads.append(json.loads(stripped))
        except json.JSONDecodeError:
            return payloads
        return payloads
    for match in FENCE_RE.finditer(text):
        try:
            payloads.append(json.loads(match.group(1)))
        except json.JSONDecodeError:
            continue
    return payloads


def body_errors_in_text(rel: str, text: str) -> list[str]:
    if _ignored(rel):
        return []
    errors: list[str] = []
    if rel.endswith(".py") and not rel.startswith("tests/"):
        embedded = ('"' + "definition_en" + '":', "'" + "definition_en" + "':")
        if any(token in text for token in embedded):
            errors.append(f"{rel} embeds candidate body fields")
    for payload in _payloads_from_text(text):
        errors.extend(body_errors_in_payload(rel, payload))
    return errors


def pending_body_errors(root: Path) -> list[str]:
    """Scan the prospective publication tree. Gitignored paths are skipped."""
    errors: list[str] = []
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        rel = _rel(path, root)
        if _ignored(rel):
            continue
        if path.suffix.lower() not in {".json", ".md", ".txt", ".py"}:
            continue
        errors.extend(body_errors_in_text(rel, path.read_text(encoding="utf-8", errors="replace")))
    return errors


def staged_body_errors(root: Path) -> list[str]:
    """Scan the index. A staged blob can be committed even when the path is ignored."""
    if not (root / ".git").exists():
        return []
    try:
        listed = subprocess.check_output(["git", "diff", "--cached", "--name-only"], cwd=root, text=True)
    except (subprocess.CalledProcessError, FileNotFoundError):
        return ["could not read the git index"]
    errors: list[str] = []
    for name in sorted(line.replace("\\", "/") for line in listed.splitlines() if line.strip()):
        try:
            blob = subprocess.check_output(["git", "show", f":{name}"], cwd=root)
        except (subprocess.CalledProcessError, FileNotFoundError):
            errors.append(f"could not read staged blob {name}")
            continue
        errors.extend(body_errors_in_text(name, blob.decode("utf-8", errors="replace")))
    return errors


def repository_publication_errors(root: Path) -> list[str]:
    return pending_body_errors(root) + staged_body_errors(root)
