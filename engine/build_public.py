# SPDX-License-Identifier: Apache-2.0
"""Build the public dist index from rights-approved records only."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from engine.jsonio import dump_json, dump_text, load_json


def approved_only(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    exported: list[dict[str, Any]] = []
    for record in records:
        if record.get("rights_status") != "approved":
            continue
        exported.append(
            {
                "aliases": record.get("aliases") or [],
                "category_id": record["category_id"],
                "id": record["id"],
                "name_en": record.get("name_en"),
                "name_zh_tw": record.get("name_zh_tw"),
                "prompt_fragment": record.get("prompt_fragment"),
                "related_ids": record.get("related_ids") or [],
                "review_status": record.get("review_status"),
                "rights_status": "approved",
                "source_refs": record.get("source_refs") or [],
                "variants": record.get("variants") or [],
            }
        )
    return sorted(exported, key=lambda item: str(item["id"]))


def _llms_text(categories: list[dict[str, Any]], approved_count: int) -> str:
    lines = [
        "# MÉLIÈS Cinematic OS",
        "",
        "Voluntary navigation file for language-model tools.",
        "It is a convention, not a runtime requirement, and not evidence of universal agent support.",
        "",
        "This repository is an auditable knowledge and prompt foundation (v0.1.0).",
        "It is not affiliated with melies.co.",
        "",
        f"Approved technique records in this export: {approved_count}.",
        "Unknown-rights source wording is withheld.",
        "",
        "## Start here",
        "",
        "- README.md",
        "- docs/architecture.md",
        "- docs/provenance-policy.md",
        "- docs/licensing-policy.md",
        "- docs/third-party-content-policy.md",
        "- LICENSE",
        "- knowledge/taxonomy.json",
        "- styles/registry.json",
        "- dist/index.json",
        "- adapters/google-flow/capabilities.json",
        "",
        "## Category chunks",
        "",
        "Full exports are split by category so a reader can load one chunk instead of a whole catalog.",
    ]
    for category in categories:
        lines.append(
            f"- {category['category_id']} {category['slug']}: dist/categories/{category['category_id']}.json"
        )
    lines.extend(
        [
            "",
            "Private source files are local and gitignored. Public Raw activation modules are separately inventoried.",
            "",
            "## Director v5.8 original narrative design (Module 19)",
            "- raw/viral-engine.txt",
            "- viral-narrative-engine/README.md",
            "- raw/swift-hyena.txt",
            "- raw/camera-lens-engine.txt (mandatory design gate for every generated shot)",
            "",
            "## OPTIGRAM v0.1 (conditional physical optical realism)",
            "- raw/optigram-engine.txt",
            "- frameworks/optigram/README.md",
            "- raw/manifest.json",
            "",
        ]
    )
    return "\n".join(lines)


def build_public(root: Path) -> dict[str, Any]:
    taxonomy = load_json(root / "knowledge" / "taxonomy.json")
    registry = load_json(root / "styles" / "registry.json")
    private_path = root / "build" / "private" / "src001" / "techniques.json"
    private_records = load_json(private_path) if private_path.exists() else []
    approved = approved_only(private_records)
    categories = taxonomy["categories"]
    chunks = []
    for category in categories:
        rows = [record for record in approved if record["category_id"] == category["category_id"]]
        chunk_name = f"dist/categories/{category['category_id']}.json"
        dump_json(
            root / "dist" / "categories" / f"{category['category_id']}.json",
            {
                "approved_count": len(rows),
                "category_id": category["category_id"],
                "records": rows,
                "slug": category["slug"],
                "status": "approved" if rows else "withheld_no_approved_records",
            },
        )
        chunks.append(
            {
                "approved_count": len(rows),
                "category_id": category["category_id"],
                "path": chunk_name,
                "slug": category["slug"],
            }
        )
    dump_json(root / "dist" / "techniques.json", {"approved_count": len(approved), "records": approved})
    dump_json(root / "dist" / "styles.json", registry)
    index = {
        "approved_technique_count": len(approved),
        "categories": chunks,
        "llms_convention": "voluntary",
        "milestone": "v0.1.0",
        "styles": "dist/styles.json",
        "techniques": "dist/techniques.json",
        "universal_agent_support": False,
    }
    dump_json(root / "dist" / "index.json", index)
    text = _llms_text(categories, len(approved))
    dump_text(root / "llms.txt", text)
    dump_text(root / "dist" / "llms-full.txt", text)
    return index
