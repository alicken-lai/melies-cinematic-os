# SPDX-License-Identifier: Apache-2.0
"""Build the public dist index from rights-approved records only."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from engine.export_ai import V01_COMMIT, export_ai_assets
from engine.jsonio import dump_json, dump_text, load_json
from engine.original_knowledge import coverage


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
        "This repository is an auditable knowledge and prompt foundation.",
        "The local knowledge interface edition is v0.2.0. The published v0.1 commit remains the rights baseline.",
        "It is not affiliated with melies.co.",
        "llms.txt is a navigation convention. It is not a guaranteed integration with every AI platform.",
        "",
        f"Approved technique records in this export: {approved_count}.",
        "Unknown-rights source wording is withheld.",
        "Pending original records are not in this public export.",
        "L1 core knowledge can be published without L3 model evidence after component approvals exist.",
        "This export has no approved component markdown until those approvals exist.",
        "",
        "## Start here",
        "",
        "- README.md",
        "- docs/architecture.md",
        "- docs/provenance-policy.md",
        "- docs/licensing-policy.md",
        "- docs/third-party-content-policy.md",
        "- docs/ai-knowledge-interface.md",
        "- docs/knowledge-maturity-levels.md",
        "- docs/maximum-publication-strategy.md",
        "- dist/ai/retrieval-protocol.md",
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
            "Raw source files are local and gitignored. Do not expect them at a public raw URL.",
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
    original = coverage()
    dump_json(
        root / "dist" / "techniques.json",
        {
            "approved_count": len(approved),
            "original_candidate_count": original["original_candidate_count"],
            "original_published_count": original["published_count"],
            "original_rights_approved_count": original["rights_approved_count"],
            "original_technically_reviewed_count": original["technically_reviewed_count"],
            "original_unresolved_count": original["unresolved_count"],
            "records": approved,
            "target_counts_are_not_achievements": True,
        },
    )
    dump_json(root / "dist" / "styles.json", registry)
    index = {
        "approved_technique_count": len(approved),
        "original_candidate_count": original["original_candidate_count"],
        "original_published_count": original["published_count"],
        "original_rights_approved_count": original["rights_approved_count"],
        "original_technically_reviewed_count": original["technically_reviewed_count"],
        "original_unresolved_count": original["unresolved_count"],
        "categories": chunks,
        "llms_convention": "voluntary",
        "ai_contract": "dist/ai/context-contract.json",
        "compatibility": "dist/compatibility.json",
        "manifest": "dist/manifest.json",
        "milestone": "v0.2.0",
        "styles": "dist/styles.json",
        "techniques": "dist/techniques.json",
        "knowledge_markdown": "dist/knowledge/README.md",
        "knowledge_maturity_levels": ["L1_CORE_KNOWLEDGE", "L2_APPLIED_INTELLIGENCE", "L3_EMPIRICAL_INTELLIGENCE"],
        "l3_required_for_l1": False,
        "remote_publication_commit": V01_COMMIT,
        "v02_remote_publication": False,
        "universal_agent_support": False,
    }
    dump_json(root / "dist" / "index.json", index)
    text = _llms_text(categories, len(approved))
    dump_text(root / "llms.txt", text)
    dump_text(root / "dist" / "llms-full.txt", text)
    dump_text(
        root / "dist" / "knowledge" / "README.md",
        "\n".join(
            [
                "# Approved knowledge records",
                "",
                "Individual Markdown records appear here only after technical review, rights approval, and publication approval for that component.",
                "L2 prompts and L3 model evidence are omitted when those components are unapproved.",
                "The current approved-component count in this export is zero.",
                "",
            ]
        ),
    )
    export_ai_assets(root)
    return index
