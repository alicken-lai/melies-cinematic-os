# SPDX-License-Identifier: Apache-2.0
"""Public AI-readable exports. Unknown-rights wording stays out."""

from __future__ import annotations

from pathlib import Path

from engine.catalog import catalog_document
from engine.constants import ALL_STYLES, STYLES
from engine.jsonio import dump_json, dump_text, load_json

SOURCE_STYLE_IDS = frozenset(style_id for style_id, _title in STYLES)

V01_COMMIT = "133188ae8da823ee388f18eebe56fe0e4473169d"
RAW_URL = (
    "https://raw.githubusercontent.com/alicken-lai/melies-cinematic-os/"
    + V01_COMMIT
    + "/dist/index.json"
)


def export_ai_assets(root: Path) -> None:
    catalog = catalog_document(root)
    dump_json(root / "dist" / "manifest.json", catalog)
    styles = []
    for style_id, title in ALL_STYLES:
        profile = load_json(root / "styles" / "profiles" / f"{style_id}.json")
        entry = {
            "candidate_technique_ids": [],
            "compatibility_status": "proposal",
            "id": style_id,
            "license": None,
            "rights_status": profile.get("rights_status"),
            "title_en": title,
            "verification_status": "unreviewed",
        }
        if style_id not in SOURCE_STYLE_IDS:
            entry.update(
                {
                    "identity_registered_by": "D10",
                    "license_status": profile.get("license_status"),
                    "model_verification_status": profile.get("model_verification_status"),
                    "publication_status": profile.get("publication_status"),
                    "technical_review_status": profile.get("technical_review_status"),
                }
            )
        styles.append(entry)
    dump_json(
        root / "dist" / "compatibility.json",
        {
            "claims": styles,
            "license": None,
            "note": "Unreviewed compatibility is a proposal. Empty candidate lists are not fabricated mappings.",
            "owner": None,
            "provenance": "style_skeleton_without_approved_mappings",
            "publication_status": "unlicensed_structural_metadata",
            "review_status": "pending_d05",
            "rights_evidence": None,
            "rights_status": "unknown",
            "source_id": "SRC-002",
        },
    )
    for path in (root / "frameworks").rglob("*.md"):
        relative = path.relative_to(root / "frameworks")
        dump_text(root / "dist" / "frameworks" / relative, path.read_text(encoding="utf-8"))
    dump_text(root / "dist" / "ai" / "retrieval-protocol.md", _protocol())
    dump_text(root / "dist" / "ai" / "prompt-generation-guide.md", _guide())
    dump_json(root / "dist" / "ai" / "context-contract.json", _contract())


def _protocol() -> str:
    return "\n".join(
        [
            "# Retrieval protocol",
            "",
            "Pin a commit before treating an export as stable.",
            f"The audited v0.1 publication commit is `{V01_COMMIT}`.",
            f"A commit-pinned raw URL for that baseline index is `{RAW_URL}`.",
            "v0.2 files in a dirty working tree have no raw URL until a later, separate publication decision.",
            "",
            "`llms.txt` is a navigation convention. It is not a guaranteed automatic integration with every AI platform.",
            "",
            "Public retrieval reads approved records only. It does not fall back to the private index.",
            "Candidate, technically reviewed, rights approved, publication eligible, locally exported, and remotely published are separate states.",
            "L1 core knowledge does not require L3 model evidence. Each exported component still needs its own approvals.",
            "If the approved catalog is empty, the response carries an availability warning and does not invent a technique.",
            "Rank order is a deterministic heuristic with a stable id tie-break. It is not experimentally validated effectiveness.",
            "",
            "Commands:",
            "",
            "- `python -m engine catalog-info`",
            "- `python -m engine search --query \"dolly\"`",
            "- `python -m engine search --category camera-movement`",
            "- `python -m engine get-technique --id CAM-001`",
            "- `python -m engine get-style --id STY-11`",
            "- `python -m engine search --query \"cinematic tension\" --limit 10`",
            "",
            "Private access requires `--private`.",
            "",
        ]
    )


def _guide() -> str:
    return "\n".join(
        [
            "# Prompt generation guide",
            "",
            "Use a structured plan. Do not paste unknown-rights source bodies.",
            "The synthetic 15-second example is `tests/fixtures/interop/workflow-15s.json`.",
            "Its technique ids are fixture labels such as SYNTH-PUSH. They are not source techniques.",
            "Model capability status stays `capability_unverified` until evidence exists.",
            "No fixture in this tree is a live call to ChatGPT, Claude, Gemini, Grok, or Cursor.",
            "",
        ]
    )


def _contract() -> dict[str, object]:
    return {
        "input_fields": [
            "user_creative_intent",
            "target_model",
            "editorial_duration_ms",
            "preferred_style",
            "requested_emotional_effect",
            "knowledge_edition",
            "retrieval_budget",
        ],
        "output_fields": [
            "selected_style_candidates",
            "retrieved_technique_ids",
            "knowledge_descriptions",
            "retention_framework_refs",
            "narrative_framework_refs",
            "compatibility_constraints",
            "provenance",
            "rights_status",
            "model_capability_status",
            "unresolved",
        ],
        "ranking_status": "deterministic_heuristic_not_experimentally_validated",
        "schema_version": "1.0.0",
    }
