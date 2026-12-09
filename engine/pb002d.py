# SPDX-License-Identifier: Apache-2.0
"""PB-002D action-module reports. Candidate bodies stay under build/."""

from __future__ import annotations

import hashlib
import zipfile
from pathlib import Path
from typing import Any

from engine.jsonio import dump_json, dump_text
from engine.original_knowledge import private_overlap, schema_errors
from engine.original_records import pilot_records
from engine.pb002c import quality_score
from engine.review_pack import _private_rows, _sources, containment_ids, integrity_failures
from engine.src003 import EXPECTED_BYTES, EXPECTED_LINES, EXPECTED_SHA256, audit_source

ACCESS_DATE = "2026-12-09"
TOOLS = [
    {
        "author": "maosika-ai",
        "capability_status": "capability_unverified",
        "commit": "770d7220fe79fdf0fdaa84bdce047b90363fc1b5",
        "dependencies_installed": False,
        "executed": False,
        "id": "reshot",
        "license": "Apache-2.0",
        "license_scope": "Upstream software license. It is not a project CC BY 4.0 grant and it does not prove local depth, pose, or edge output.",
        "limitations": "Upstream README mentions model weights and an impostor executable. This repository did not install the package or run any command.",
        "required_attribution": "Apache-2.0 attribution and NOTICE if the upstream work itself is redistributed.",
        "required_for_offline_engine": False,
        "security": "Do not install the package or run an unofficial executable.",
        "supported_model_claims": "Upstream claims Seedance, MiniMax H3, and Wan VACE targets. Those claims were not reproduced here.",
        "url": "https://github.com/maosika-ai/reshot",
    },
    {
        "author": "Jojocodex",
        "capability_status": "capability_unverified",
        "commit": "2fcd16cf77d1af1db41ea4e8b782a493a6ea87c8",
        "dependencies_installed": False,
        "executed": False,
        "id": "wushu-action-lora",
        "license": "Apache-2.0",
        "license_scope": "Model-card metadata says apache-2.0. The card text is not relicensed as project-owned CC BY 4.0.",
        "limitations": "Weights were not downloaded. Upstream blur and strength notes are not local results.",
        "model_specific_tokens": ["wushu_action", "kungfu combat"],
        "required_attribution": "Attribute the model-card author if the upstream model is reused after owner approval.",
        "required_for_offline_engine": False,
        "security": "Do not load the weights in this milestone.",
        "supported_model_claims": "Base model named on the card: Comfy-Org/MiniMax-H3.",
        "url": "https://huggingface.co/Jojocodex/minimax-h3-wushu-action-lora",
    },
    {
        "author": "kangarooking",
        "capability_status": "capability_unverified",
        "commit": "301e6e72199f28b8ea82cd48ff06ab9ae49d0ee5",
        "dependencies_installed": False,
        "executed": False,
        "id": "director-skills",
        "license": "MIT",
        "license_scope": "MIT copyright license with attribution. It is not a CC BY 4.0 relicensing of the skill text.",
        "limitations": "No skill was executed. A 2–3 second beat remains an optional heuristic.",
        "required_attribution": "Copyright notice for kangarooking is required if the upstream work itself is redistributed.",
        "required_for_offline_engine": False,
        "security": "Do not run third-party agent skills in this milestone.",
        "supported_model_claims": "Upstream skills mention several video tools. Those claims were not reproduced here.",
        "url": "https://github.com/kangarooking/director-skills",
    },
    {
        "author": "beshuaxian",
        "capability_status": "capability_unverified",
        "commit": "83dcb10ee38c9694ac0f455ec55a62f2be3b8a14",
        "dependencies_installed": False,
        "executed": False,
        "id": "higgsfield-seedance-skills",
        "license": None,
        "license_scope": "unverified",
        "limitations": "GitHub reports no license, and LICENSE on the default branch returned 404. The prompt text is not reusable.",
        "required_attribution": "Cannot be determined until a license is published.",
        "required_for_offline_engine": False,
        "security": "Do not copy or execute the skills.",
        "supported_model_claims": "Upstream description mentions Seedance fight skills. Those claims were not reproduced here.",
        "url": "https://github.com/beshuaxian/higgsfield-seedance2-jineng",
    },
]


def _load(path: Path) -> dict[str, Any] | None:
    if not path.exists():
        return None
    import json

    return json.loads(path.read_text(encoding="utf-8"))


def _dedupe(records: list[dict[str, Any]], pilots: list[dict[str, Any]]) -> dict[str, Any]:
    pilot_names = {" ".join(str(row["name_en"]).casefold().split()) for row in pilots}
    pilot_ids = {row["id"] for row in pilots}
    names: set[str] = set()
    duplicates = []
    for record in records:
        key = " ".join(str(record["name_en"]).casefold().split())
        if key in names or key in pilot_names or record["id"] in pilot_ids:
            duplicates.append(record["id"])
        names.add(key)
    return {"duplicate_ids": duplicates, "new_candidate_count": len(records) - len(duplicates)}


def reassess_pilot(root: Path) -> dict[str, Any]:
    records = pilot_records()
    if len(records) != 30:
        return {"available": False, "prepared_for_component_review": 0, "rights_approved": 0}
    sources = _sources(root)
    private_rows = _private_rows(root)
    overlaps = {item["original_id"] for item in private_overlap(root, records)}
    invalid = {line.split(":", 1)[0] for line in schema_errors(root, records)}
    rows = []
    for record in records:
        levels = [item["access_level"] for item in record.get("claim_citations") or [] if not item.get("heuristic")]
        contained = containment_ids(record, private_rows)
        overlapped = record["id"] in overlaps
        failures = integrity_failures(record, sources, contained)
        historical = quality_score(record, levels, overlapped, record["id"] not in invalid, failures)
        reassessed = quality_score(record, levels, False, record["id"] not in invalid, failures)
        if failures:
            queue = "CORRECT_TECHNICAL_CLAIM"
        elif "FULL_SOURCE_VERIFIED" not in levels:
            queue = "RESEARCH_MORE"
        else:
            queue = "L1_READY_FOR_OWNER_REVIEW"
        rows.append(
            {
                "common_name_penalty_applied": False,
                "exact_fragment_containment": bool(contained),
                "historical_recommendation": historical["quality_band"],
                "historical_total": historical["total"],
                "id": record["id"],
                "overlap_signal_retained": overlapped,
                "owner_queue": queue,
                "publication_eligible": False,
                "reassessed_recommendation": reassessed["quality_band"],
                "reassessed_total": reassessed["total"],
                "rights_status": "pending_review",
            }
        )
    return {
        "available": True,
        "prepared_for_component_review": len(rows),
        "rights_approved": 0,
        "rows": rows,
    }


def _zip(path: Path, members: dict[str, str]) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, "w") as archive:
        for name in sorted(members):
            info = zipfile.ZipInfo(name, date_time=(2026, 12, 9, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info, members[name])
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_pb002d(root: Path) -> dict[str, Any]:
    frozen = root / "build" / "review" / "MELIES-PB-002D-PACK.sha256"
    summary_path = root / "build" / "review" / "pb002d" / "summary.json"
    if frozen.exists() and summary_path.exists():
        summary = _load(summary_path) or {}
        summary["frozen"] = True
        summary["review_pack_sha256"] = frozen.read_text(encoding="utf-8").strip()
        return summary
    private = root / "sources" / "private" / "SRC-003.txt"
    audit = audit_source(private) if private.exists() else None
    verified = bool(
        audit
        and audit["sha256"] == EXPECTED_SHA256
        and audit["byte_length"] == EXPECTED_BYTES
        and audit["line_count"] == EXPECTED_LINES
    )
    if audit:
        public_audit = {
            "byte_length": audit["byte_length"],
            "disposition_counts": audit["disposition_counts"],
            "line_count": audit["line_count"],
            "line_dispositions": audit["line_dispositions"],
            "newline": audit["newline"],
            "prompt_text_copied": False,
            "sequence_discrepancy": audit["sequence_discrepancy"],
            "sha256": audit["sha256"],
            "source_id": "SRC-003",
            "verified": verified,
        }
        dump_json(root / "reports" / "src003-ingestion-audit.json", public_audit)
    action_path = root / "build" / "private" / "original" / "action-candidates.json"
    style_path = root / "build" / "private" / "original" / "action-style-candidates.json"
    action = _load(action_path)
    styles = _load(style_path)
    records = action["records"] if action else []
    style_rows = styles["styles"] if styles else []
    dedupe = _dedupe(records, pilot_records())
    review = reassess_pilot(root)
    coverage = {
        "actually_published": 0,
        "aliases": 0,
        "existing_matching_records": 0,
        "independent_concepts": dedupe["new_candidate_count"],
        "new_action_candidates": dedupe["new_candidate_count"],
        "new_style_candidates": len(style_rows),
        "publication_eligible": 0,
        "rights_approved": 0,
        "source_records_src003": audit["line_count"] if audit else 0,
        "technically_reviewed": 0,
        "variants": 0,
        "pilot_reassessment": {
            "prepared_for_component_review": review["prepared_for_component_review"],
            "rights_approved": 0,
            "rows": review.get("rows", []),
        },
    }
    dump_json(root / "reports" / "action-knowledge-coverage.json", coverage)
    tool_lines = [
        "# Action tool verification",
        "",
        f"Access date: {ACCESS_DATE}. Documentation was read. Nothing was installed or executed.",
        "",
    ]
    for tool in TOOLS:
        tool_lines.extend(
            [
                f"## {tool['id']}",
                "",
                f"- Author: {tool['author']}",
                f"- URL: {tool['url']}",
                f"- Revision: {tool['commit']}",
                f"- License: {tool['license']}",
                f"- Scope: {tool['license_scope']}",
                f"- Attribution: {tool['required_attribution']}",
                f"- Evidence: {tool['capability_status']}",
                f"- Limitations: {tool['limitations']}",
                f"- Security: {tool['security']}",
                f"- Offline engine requires it: {tool['required_for_offline_engine']}",
                "",
            ]
        )
    dump_text(root / "reports" / "action-tool-verification.md", "\n".join(tool_lines))
    style_lines = [
        "# Action style expansion",
        "",
        "STY-01 through STY-14 stay in the style registry. These six candidates are pending and are not registry identities yet.",
        "Action planning may select the existing STY-11 and STY-13 identities. Their withheld profiles were not edited.",
        "",
    ]
    for row in style_rows:
        style_lines.append(
            f"- {row['id']} — {row['title']}. Technical review pending. Rights pending. Prompt module withheld."
        )
    dump_text(root / "reports" / "action-style-expansion.md", "\n".join(style_lines) + "\n")
    index = {
        "body_withheld": True,
        "candidates": [{"category_id": "ACN", "id": row["id"], "rights_status": "pending_review"} for row in records],
    }
    dump_json(root / "knowledge" / "original" / "action" / "index.json", index)
    style_index = {
        "body_withheld": True,
        "styles": [{"id": row["id"], "rights_status": "pending_review", "title": row["title"]} for row in style_rows],
    }
    dump_json(root / "knowledge" / "original" / "styles" / "pending-index.json", style_index)
    pack = root / "build" / "review" / "pb002d"
    pack.mkdir(parents=True, exist_ok=True)
    members: dict[str, str] = {}
    if action:
        text = action_path.read_text(encoding="utf-8")
        members["pb002d/action-candidates.json"] = text
        (pack / "action-candidates.json").write_text(text, encoding="utf-8")
    if styles:
        text = style_path.read_text(encoding="utf-8")
        members["pb002d/style-candidates.json"] = text
        (pack / "style-candidates.json").write_text(text, encoding="utf-8")
    evidence = {"access_date": ACCESS_DATE, "src003_sha256": EXPECTED_SHA256, "tools": TOOLS}
    rights = {
        "action_rights_approved": 0,
        "publication_eligible": 0,
        "style_rights_approved": 0,
        "third_party_relicensed_as_cc_by": False,
    }
    dump_json(pack / "evidence-register.json", evidence)
    dump_json(pack / "rights-review.json", rights)
    members["pb002d/evidence-register.json"] = (pack / "evidence-register.json").read_text(encoding="utf-8")
    members["pb002d/rights-review.json"] = (pack / "rights-review.json").read_text(encoding="utf-8")
    digest = _zip(root / "build" / "review" / "MELIES-PB-002D-PM-REVIEW-PACK.zip", members)
    (root / "build" / "review" / "MELIES-PB-002D-PACK.sha256").write_text(digest + "\n", encoding="utf-8")
    ready = verified and dedupe["new_candidate_count"] == 30 and not dedupe["duplicate_ids"] and len(style_rows) == 6
    verdict = "ACTION_INTELLIGENCE_LOCAL_PASS" if ready else "PARTIAL_IMPLEMENTATION_PASS"
    summary = {
        "duplicate_ids": dedupe["duplicate_ids"],
        "new_action_candidates": dedupe["new_candidate_count"],
        "review_pack_sha256": digest,
        "src003_verified": verified,
        "style_candidates": len(style_rows),
        "verdict": verdict,
    }
    dump_text(
        root / "reports" / "pm-acceptance-pb002d.md",
        "\n".join(
            [
                "# PB-002D acceptance",
                "",
                f"Verdict: {verdict}.",
                "",
                "This report does not approve technical review, rights, or publication.",
                f"SRC-003 verified: {verified}.",
                f"New action candidates: {dedupe['new_candidate_count']}. Duplicates: {dedupe['duplicate_ids'] or 'none'}.",
                f"New style candidates: {len(style_rows)}. All pending.",
                f"Pilot records prepared for component review: {review['prepared_for_component_review']}. Rights approved: 0.",
                "Publication eligible: 0. Actually published: 0.",
                f"Review package SHA-256: {digest}.",
                "Higgsfield Seedance skills remain unverified for license scope.",
                "A valid action plan is not a generated video.",
                "",
            ]
        ),
    )
    dump_json(root / "build" / "review" / "pb002d" / "summary.json", summary)
    return summary
