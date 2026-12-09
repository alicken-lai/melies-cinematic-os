# SPDX-License-Identifier: Apache-2.0
"""Private audit of SRC-003. Prompt text stays in the private copy."""

from __future__ import annotations

import hashlib
import re
from pathlib import Path
from typing import Any

EXPECTED_SHA256 = "4d2f206121d7e5b6f22732af4a583003e5a744df547ee7441b681f07502ae10c"
EXPECTED_BYTES = 8734
EXPECTED_LINES = 229
SHOT_ITEM = re.compile(r"^-\s*鏡頭\s*([0-9]+)")


def line_disposition(line: str) -> str:
    text = line.strip()
    if not text:
        return "blank"
    if set(text) <= {"="}:
        return "separator"
    if "github.com" in text or "huggingface.co" in text:
        return "tool_reference"
    if text.startswith(("wushu_action", "kungfu combat", "[00:", "[觸發詞]")):
        return "third_party_prompt_example"
    if "6 鏡頭" in text:
        return "shot_count_claim"
    if SHOT_ITEM.match(text):
        return "shot_list_item"
    if "落點" in text or "打中對方" in text:
        return "targeting_assertion_not_reconstructed"
    if "Apache" in text:
        return "license_claim"
    if any(token in text for token in ("111MB", "20 秒", "3000 步", "4500 步")):
        return "unverified_performance_claim"
    if text.startswith(("- depth", "- pose", "- canny")) or "觸發詞" in text:
        return "model_specific_parameter"
    if "pip install" in text or "ComfyUI" in text or "git clone" in text:
        return "tool_specific_documentation"
    if text.startswith(("【", "一、", "二、", "三、", "四、", "五、")):
        return "section_heading"
    return "general_cinematic_or_workflow_note"


def load_lines(path: Path) -> list[str]:
    return path.read_text(encoding="utf-8").splitlines()


def corridor_discrepancy(lines: list[str]) -> dict[str, Any]:
    claim_lines = [index for index, line in enumerate(lines, start=1) if "6 鏡頭" in line]
    listed = []
    for index, line in enumerate(lines, start=1):
        match = SHOT_ITEM.match(line.strip())
        if match:
            listed.append({"line": index, "number": int(match.group(1))})
    return {
        "claimed_shot_count": 6 if claim_lines else None,
        "claim_lines": claim_lines,
        "listed_shot_count": len(listed),
        "listed_shot_numbers": [item["number"] for item in listed],
        "missing_shot_invented": False,
    }


def audit_source(path: Path) -> dict[str, Any]:
    data = path.read_bytes()
    lines = data.decode("utf-8").splitlines()
    dispositions = [line_disposition(line) for line in lines]
    counts: dict[str, int] = {}
    for name in dispositions:
        counts[name] = counts.get(name, 0) + 1
    return {
        "byte_length": len(data),
        "disposition_counts": counts,
        "line_count": len(lines),
        "line_dispositions": [{"disposition": name, "line": index} for index, name in enumerate(dispositions, start=1)],
        "newline": "crlf" if b"\r\n" in data else "lf",
        "sequence_discrepancy": corridor_discrepancy(lines),
        "sha256": hashlib.sha256(data).hexdigest(),
        "source_id": "SRC-003",
    }
