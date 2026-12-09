# SPDX-License-Identifier: Apache-2.0
"""PB-002C remediation and review pack. Historical PB-002B files are not rewritten."""

from __future__ import annotations

import hashlib
import zipfile
from pathlib import Path
from typing import Any

from engine.coverage_matrix import extension_disposition, source_disposition
from engine.jsonio import dump_json, dump_text, load_json
from engine.maturity import exportable_fields, knowledge_components, l1_blocked_by_optional_gaps
from engine.original_knowledge import private_overlap, schema_errors, write_original_outputs
from engine.original_records import pilot_records
from engine.review_pack import access_level, containment_ids, integrity_failures
from engine.review_workflow import content_sha256, recommendation_for_score

HISTORICAL_PACK_SHA256 = "af3c7176a54c5bf08fc63d82f9b0a991beb59e96fb2c50d61d4ec937278a4ad1"
ADOBE_IDS = {
    "MCO-ANG-0002",
    "MCO-ANG-0004",
    "MCO-CAM-0001",
    "MCO-CAM-0002",
    "MCO-CAM-0003",
    "MCO-CAM-0006",
    "MCO-CMP-0001",
    "MCO-FRM-0003",
    "MCO-LGT-0001",
    "MCO-OFX-0001",
    "MCO-OPT-0001",
    "MCO-OPT-0002",
    "MCO-OPT-0003",
}
THREE_POINT_IDS = {"MCO-CMP-0001", "MCO-LGT-0001", "MCO-LGT-0002", "MCO-LGT-0003", "MCO-LGT-0004"}
BACKLOG = (
    ("TIM", "Time and Motion", ["slow motion", "fast motion", "time lapse", "freeze frame", "speed ramp"]),
    ("ATM", "Atmosphere and Weather", ["rain", "fog", "haze", "dust", "snow"]),
    ("GEN", "Genre Aesthetics", ["noir contrast", "musical number", "horror reveal", "western horizon", "documentary observation"]),
    ("VIR", "Viral Effects", ["match-cut meme", "whip-pan transition", "snap zoom", "glitch insert", "looped action"]),
    ("VIS", "Visual Storytelling", ["visual motif", "eyeline match", "point of view", "contrast of scale", "withheld reveal"]),
    ("CHR", "Character Performance", ["reaction", "stillness", "gesture", "walk and talk", "direct address"]),
    ("PRD", "Production Design", ["practical lamp", "period prop", "color script", "set geography", "foreground dressing"]),
    ("GFX", "Motion Graphics", ["lower third", "kinetic type", "map animation", "diagram overlay", "end card"]),
    ("CAM", "Camera Movement", ["whip pan", "arc move", "steadicam", "drone move", "dolly zoom"]),
    ("LGT", "Lighting", ["motivated light", "bounce", "negative fill", "color gel", "silhouette"]),
    ("EDT", "Editing", ["smash cut", "J-cut and L-cut", "match cut", "montage", "jump cut"]),
    ("SND", "Sound Design", ["room tone", "voice-over", "silence", "stinger", "sound bridge"]),
    ("OFX", "Optical Effects", ["prism", "lens flare", "double exposure", "split diopter", "in-camera fade"]),
    ("CMP", "Composition", ["rule of thirds", "leading lines", "frame within a frame", "negative space", "symmetry"]),
)


def _append_unique(values: list[str], item: str) -> None:
    if item not in values:
        values.append(item)


def _patch_record(record: dict[str, Any]) -> list[str]:
    notes: list[str] = []
    technique_id = record["id"]
    if technique_id == "MCO-EDT-0003":
        record["technical_principles"] = [
            "Alternation is the structure.",
            "The pattern is clearer when the viewer has a reason to hold both strands.",
        ]
        notes.append("The editing requirement is conditional.")
    if technique_id == "MCO-LGT-0005":
        record["definition_en"] = (
            "Rembrandt lighting is a portrait pattern: the key sits to one side of the face and somewhat above it, "
            "so a small bright triangle can appear on the cheek that is otherwise in shadow. A teaching account "
            "places that key near a 45-degree side angle. The triangle is a common target, not a result every face "
            "will show. The name refers to the lighting pattern, not to one painting."
        )
        record["definition_zh_tw"] = (
            "倫勃朗光是一種人像光型：主光在臉的一側並略高於頭部，使原本處於陰影的臉頰可以出現一小塊亮三角。"
            "一份教學敘述把這個側向角度放在大約 45 度。亮三角是常見目標，不是每一張臉都會出現的結果。"
            "這個名稱指的是光型，不是對某一幅畫的主張。"
        )
        record["technical_principles"] = [
            "Side angle and height of the key can create the triangle.",
            "If fill erases the cheek triangle, the pattern described here is no longer present.",
        ]
        notes.append("The triangle claim follows the fetched chapter, and fill is conditional.")
    if technique_id == "MCO-LGT-0002":
        record["definition_en"] = (
            "Three-point lighting is a portrait arrangement of a key, a fill, and a backlight. The key sets the main "
            "model of the face. Fill opens the shadow and is often less intense than the key; it can be a reflector "
            "rather than another fixture. Backlight can separate the head from the background. A teaching chapter "
            "treats these roles as guidelines. The setup is not required in every scene."
        )
        record["definition_zh_tw"] = (
            "三點布光是人像式的主光、補光與背光安排。主光塑造臉的主要明暗。補光打開陰影，常常弱於主光，也可以是反光板而不是另一盞燈。"
            "背光可以讓頭部離開背景。一份教學章節把這些角色視為指引。它不是每一場都必須使用的佈置。"
        )
        notes.append("The fetched chapter supports key, fill, and backlight as guidelines.")
    if technique_id == "MCO-CMP-0001":
        record["definition_en"] = (
            "Tonal separation keeps a subject readable by placing a lighter shape against a darker one, or the reverse. "
            "Differences of brightness or color can make separate planes easier to distinguish. A lens does not by "
            "itself guarantee that separation."
        )
        record["definition_zh_tw"] = (
            "明暗分離用較亮的形狀襯著較暗的形狀，或反過來，讓主體仍然可讀。"
            "明暗或顏色的差異可以讓不同層次比較容易被分辨。鏡頭本身不保證這種分離。"
        )
        notes.append("Separation is no longer described as a lens guarantee.")
    if technique_id in ADOBE_IDS:
        _append_unique(record["research_evidence"], "ADOBE-CINE")
        notes.append("The fetched Adobe page is cited for the mechanism it discusses.")
    if technique_id in THREE_POINT_IDS:
        _append_unique(record["research_evidence"], "LIBRETEXTS-3POINT")
        notes.append("The fetched three-point chapter is cited.")
    if technique_id == "MCO-LGT-0005":
        _append_unique(record["research_evidence"], "LIBRETEXTS-REMBRANDT")
        notes.append("The fetched Rembrandt chapter is cited. The older search excerpt stays excerpt-only.")
    marker = "The wording is untested generation guidance, not a measured model result."
    if marker not in record["prompt_en"]:
        record["prompt_en"] = record["prompt_en"].rstrip(".") + ". " + marker
    notes.append("The prompt remains untested generation guidance.")
    record["technical_principles_zh_tw"] = [record["definition_zh_tw"].split("。")[0] + "。"]
    history = record.setdefault("version_history", [])
    if not any(isinstance(item, dict) and item.get("change") == "pb002c_remediation" for item in history):
        history.append({"approved": False, "change": "pb002c_remediation", "date": "2026-12-09"})
    if technique_id not in ADOBE_IDS | THREE_POINT_IDS | {"MCO-LGT-0005", "MCO-EDT-0003", "MCO-CMP-0001"}:
        notes.append("Claim-level citations separate verified meaning from heuristic guidance.")
    return notes


def _citations(record: dict[str, Any], sources: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    citations = []
    for evidence_id in record["research_evidence"]:
        source = sources[evidence_id]
        level = access_level(str(source.get("retrieved") or ""))
        citations.append(
            {
                "access_date": "2026-12-09",
                "access_level": level,
                "claim": f"Ordinary filmmaking meaning of {record['name_en']}.",
                "evidence_id": evidence_id,
                "heuristic": False,
                "title": source.get("title"),
                "url": source.get("url"),
            }
        )
    citations.append(
        {
            "access_date": "2026-12-09",
            "access_level": "UNVERIFIED",
            "claim": "Prompt wording, emotional effect, and style fit.",
            "evidence_id": None,
            "heuristic": True,
            "title": None,
            "url": None,
        }
    )
    return citations


def quality_score(record: dict[str, Any], levels: list[str], overlapped: bool, schema_ok: bool, hard_fails: list[str]) -> dict[str, Any]:
    blob = record["definition_en"] + " " + " ".join(record["technical_principles"])
    technical = 22 if " must " in blob else 24
    full = sum(level == "FULL_SOURCE_VERIFIED" for level in levels)
    excerpt = sum(level == "SEARCH_EXCERPT_ONLY" for level in levels)
    if not levels:
        evidence = 0
    elif full and not excerpt:
        evidence = 16
    elif full and excerpt:
        evidence = 13
    elif excerpt:
        evidence = 8
    else:
        evidence = 4
    cited_full = any(
        item.get("heuristic") is False and item.get("access_level") == "FULL_SOURCE_VERIFIED"
        for item in record.get("claim_citations") or []
    )
    if cited_full:
        evidence = min(18, evidence + 2)
    points = {
        "ai_prompt_operational_quality": 12 if len(record["prompt_en"]) >= 80 else 9,
        "bilingual_consistency": 4 if len(record["definition_zh_tw"]) >= 20 else 1,
        "compatibility_and_constraints": 6 if record.get("conflicting_technique_candidates") else 4,
        "evidence_quality": evidence,
        "independent_authorship_and_originality": 12 if overlapped else 16,
        "schema_completeness": 5 if schema_ok else 0,
        "technical_accuracy": technical,
    }
    total = sum(points.values())
    return {
        "hard_fails": hard_fails,
        "points": points,
        "quality_band": recommendation_for_score(total, hard_fails),
        "quality_band_is_not_a_publication_gate": True,
        "total": total,
    }


def _owner_disposition(levels: list[str], overlapped: bool, hard_fails: list[str]) -> str:
    if hard_fails:
        return "CORRECT_TECHNICAL_CLAIM"
    if "FULL_SOURCE_VERIFIED" not in levels:
        return "RESEARCH_MORE"
    if overlapped:
        return "OWNER_REVIEW_ORIGINALITY_SIGNAL"
    return "L1_READY_FOR_OWNER_REVIEW"


def _sources(root: Path) -> dict[str, dict[str, Any]]:
    payload = load_json(root / "research" / "source-registry.json")
    return {item["id"]: item for item in payload["sources"]}


def _historical_scores(root: Path) -> dict[str, dict[str, Any]]:
    path = root / "build" / "review" / "MELIES-PB-002B-SELF-ASSESSMENT.json"
    if not path.exists():
        return {}
    payload = load_json(path)
    return {item["id"]: item for item in payload["records"]}


def _guard_history(root: Path) -> None:
    path = root / "build" / "review" / "MELIES-PB-002B-PACK.sha256"
    if path.exists() and path.read_text(encoding="utf-8").strip() != HISTORICAL_PACK_SHA256:
        raise RuntimeError("PB-002B historical pack hash changed")


def remediate_records(records: list[dict[str, Any]], sources: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    revised = []
    for source in records:
        record = {key: (list(value) if isinstance(value, list) else value) for key, value in source.items()}
        record["research_evidence"] = list(record["research_evidence"])
        record["technical_principles"] = list(record["technical_principles"])
        record["version_history"] = list(record.get("version_history") or [])
        notes = _patch_record(record)
        record["claim_citations"] = _citations(record, sources)
        levels = [item["access_level"] for item in record["claim_citations"] if item["access_level"] != "UNVERIFIED"]
        evidence_status = "verified" if "FULL_SOURCE_VERIFIED" in levels else "partial"
        record["knowledge_components"] = knowledge_components(record, evidence_status)
        record["remediation_notes"] = notes
        record["human_review"] = False
        record["rights_status"] = "pending_review"
        record["publication_status"] = "withheld_pending_review"
        record["technical_verification_status"] = "evidence_located_pending_human_review"
        revised.append(record)
    return revised


def _coverage(root: Path, originals: list[dict[str, Any]]) -> dict[str, Any] | None:
    private_path = root / "build" / "private" / "src001" / "techniques.json"
    supplementary_path = root / "build" / "private" / "src002" / "supplementary.json"
    if not private_path.exists() or not supplementary_path.exists():
        return None
    names: dict[str, list[str]] = {}
    for record in originals:
        key = " ".join(str(record["name_en"]).casefold().split())
        names.setdefault(key, []).append(record["id"])
    seen: set[str] = set()
    source_rows = [source_disposition(row, names, seen) for row in load_json(private_path)]
    supplementary = []
    for item in load_json(supplementary_path):
        supplementary.append(
            {
                "disposition": extension_disposition(item, names),
                "extension_id": item.get("extension_id"),
                "label": item.get("label"),
                "line": item.get("line"),
                "proposed_technique_id": item.get("proposed_technique_id"),
                "status": item.get("status"),
            }
        )
    pilots = [
        {"disposition": "INDEPENDENT_KNOWLEDGE_CANDIDATE", "id": record["id"]}
        for record in originals
    ]
    return {"extensions_and_links": supplementary, "pilot_records": pilots, "source_rows": source_rows}


def _backlog() -> list[dict[str, Any]]:
    rows = []
    for category_id, _title, topics in BACKLOG:
        for index, topic in enumerate(topics, start=1):
            rows.append(
                {
                    "authored": False,
                    "category_id": category_id,
                    "proposed_id": f"MCO-{category_id}-{index:04d}",
                    "proposed_topic": topic,
                    "research_question": f"What independent, sourced definition is sufficient for {topic} before a record is drafted?",
                    "status": "RESEARCH_REQUIRED",
                }
            )
    return rows


def _write_public_summaries(root: Path, comparisons: list[dict[str, Any]], coverage: dict[str, Any] | None) -> None:
    bands: dict[str, int] = {}
    dispositions: dict[str, int] = {}
    for item in comparisons:
        bands[item["after_quality_band"]] = bands.get(item["after_quality_band"], 0) + 1
        dispositions[item["owner_disposition"]] = dispositions.get(item["owner_disposition"], 0) + 1
    lines = [
        "# Pilot remediation summary",
        "",
        "PB-002B scores below are the historical self-review. After scores use the same advisory rubric plus claim-level citations.",
        "The quality band is not the publication gate. No record was approved.",
        "",
        "| ID | Before | After | Owner disposition |",
        "| --- | --- | --- | --- |",
    ]
    for item in comparisons:
        lines.append(
            f"| {item['id']} | {item['before_total']} {item['before_quality_band']} | {item['after_total']} {item['after_quality_band']} | {item['owner_disposition']} |"
        )
    lines.extend(["", "Full revised bodies stay in the gitignored PB-002C pack.", ""])
    dump_text(root / "reports" / "pilot-remediation-summary.md", "\n".join(lines))
    source_counts: dict[str, int] = {}
    extension_counts: dict[str, int] = {}
    seen_extensions: set[str] = set()
    if coverage:
        for row in coverage["source_rows"]:
            source_counts[row["disposition"]] = source_counts.get(row["disposition"], 0) + 1
        for row in coverage["extensions_and_links"]:
            extension_id = row.get("extension_id")
            if not extension_id or extension_id in seen_extensions:
                continue
            seen_extensions.add(str(extension_id))
            extension_counts[row["disposition"]] = extension_counts.get(row["disposition"], 0) + 1
    dump_json(
        root / "reports" / "knowledge-coverage-summary.json",
        {
            "declared_424_is_not_a_unique_count": True,
            "extension_candidate_count": 75,
            "extension_dispositions_for_unique_ids": extension_counts,
            "observed_source_rows": 386 if coverage else None,
            "pilot_candidate_count": 30,
            "private_matrix": "build/review/pb002c/coverage-matrix.json",
            "source_dispositions": source_counts,
            "unique_technique_claim": None,
        },
    )
    dump_json(
        root / "reports" / "publication-qualification-summary.json",
        {
            "actually_published_remote": 0,
            "approval_events_written": 0,
            "candidates": 30,
            "locally_exported_approved_bodies": 0,
            "publication_eligible": 0,
            "quality_bands": bands,
            "owner_dispositions": dispositions,
            "rights_approved": 0,
            "technically_reviewed": 0,
            "v0_1_commit": "133188ae8da823ee388f18eebe56fe0e4473169d",
            "v0_2_remote_publication": False,
            "clean_environment_skipped": [
                "tests/test_original.py::test_pilot_schema_ids_and_pending_status",
                "tests/test_original.py::test_written_catalog_matches_the_seed",
                "tests/test_pb002c.py::test_pb002c_pack_preserves_history_and_withholds_approval",
            ],
            "clean_environment_deselected": [
                "tests/test_private.py::test_private_sources_reaudit_and_do_not_leak",
                "tests/test_retrieval.py::test_private_exact_id_does_not_leak_into_public",
            ],
            "windows_oserror_22": "Observed once on dist/techniques.json during PB-002B. It did not reproduce. Writes now use a temporary file and one retry. That is not a permanent resolution.",
        },
    )


def _roadmap() -> str:
    lines = [
        "# Knowledge expansion roadmap",
        "",
        "Targets of 100, 250, 500, and 1,000 remain targets. They are not achieved counts.",
        "The next 70 topics are a research backlog. They are not authored records.",
        "Bulk authoring waits for PM acceptance of the revised pilot and a separate batch authorization.",
        "",
        "Uncovered categories come first: time and motion, atmosphere and weather, genre aesthetics, viral effects, visual storytelling, character performance, production design, and motion graphics.",
        "The backlog then adds camera movement, lighting, editing, sound, optical effects, and composition.",
        "",
        "Style identities, V16, V17, retention, and the five-stage narrative path are described in docs/maximum-publication-strategy.md.",
        "Private source rows stay in the gitignored coverage matrix.",
        "",
    ]
    for category_id, title, topics in BACKLOG:
        lines.append(f"## {category_id} {title}")
        lines.append("")
        lines.extend(f"- {topic}: research required, not authored" for topic in topics)
        lines.append("")
    return "\n".join(lines)


def build_pb002c(root: Path) -> dict[str, Any]:
    frozen = root / "build" / "review" / "MELIES-PB-002C-PACK.sha256"
    if frozen.exists():
        _guard_history(root)
        return {
            "frozen": True,
            "historical_pack_sha256": HISTORICAL_PACK_SHA256,
            "ok": True,
            "publication_eligible": 0,
            "zip_sha256": frozen.read_text(encoding="utf-8").strip(),
        }
    _guard_history(root)
    sources = _sources(root)
    current = pilot_records()
    if len(current) != 30:
        return {"ok": False, "reason": "pilot catalog is absent or incomplete"}
    revised = remediate_records(current, sources)
    notes_by_id = {record["id"]: record.pop("remediation_notes") for record in revised}
    store = root / "build" / "private" / "original" / "pilot-records.json"
    dump_json(store, {"records": revised, "schema_version": "1.1.0"})
    write_original_outputs(root)
    private_rows = []
    private_path = root / "build" / "private" / "src001" / "techniques.json"
    if private_path.exists():
        private_rows = list(load_json(private_path))
    overlaps = {item["original_id"]: item["private_ids"] for item in private_overlap(root, revised)}
    schema_ids = {line.split(":", 1)[0] for line in schema_errors(root, revised)}
    before = _historical_scores(root)
    comparisons = []
    candidates = []
    for record in revised:
        levels = [item["access_level"] for item in record["claim_citations"] if not item["heuristic"]]
        contained = containment_ids(record, private_rows)
        hard_fails = integrity_failures(record, sources, contained)
        overlapped = record["id"] in overlaps
        scored = quality_score(record, levels, overlapped, record["id"] not in schema_ids, hard_fails)
        previous = before.get(record["id"], {})
        disposition = _owner_disposition(levels, overlapped, hard_fails)
        comparisons.append(
            {
                "after_quality_band": scored["quality_band"],
                "after_total": scored["total"],
                "before_quality_band": previous.get("recommendation"),
                "before_total": previous.get("total"),
                "content_sha256": content_sha256(record),
                "id": record["id"],
                "owner_disposition": disposition,
                "publication_eligible": bool(exportable_fields(record)) and not l1_blocked_by_optional_gaps(record),
                "remediation_notes": notes_by_id[record["id"]],
            }
        )
        candidates.append(
            {
                "before": {"quality_band": previous.get("recommendation"), "total": previous.get("total")},
                "citations": record["claim_citations"],
                "content_sha256": comparisons[-1]["content_sha256"],
                "owner_disposition": disposition,
                "record": record,
                "rights_status": "pending_review",
                "score": scored,
                "technical_review_status": "pending_review",
            }
        )
    coverage = _coverage(root, revised)
    directory = root / "build" / "review" / "pb002c"
    directory.mkdir(parents=True, exist_ok=True)
    documents = {
        "revised-30-candidates.json": {"records": candidates, "schema_version": "1.0.0"},
        "claim-evidence-register.json": {
            "arri_handbook_page": {
                "access_level": "FULL_SOURCE_VERIFIED",
                "claim_support": "none",
                "note": "The download page was fetched. The handbook PDF was not opened, so it is not technique evidence.",
                "url": "https://www.arri.com/en/learn/lighting/lighting-handbook",
            },
            "records": [{"citations": record["claim_citations"], "id": record["id"]} for record in revised],
        },
        "coverage-matrix.json": coverage or {"available": False},
        "rights-review.json": {
            "agent_text_auto_approved": False,
            "records": [
                {
                    "distribution_evidence": "None. Record-level rights approval was not granted.",
                    "id": record["id"],
                    "name_overlap_private_ids": overlaps.get(record["id"], []),
                    "rights_status": "pending_review",
                }
                for record in revised
            ],
        },
        "next-70-research-backlog.json": {"authored_count": 0, "records": _backlog(), "target_is_not_a_count": True},
        "owner-approval-batch.json": {
            "batches": [
                {"ids": [item["id"] for item in comparisons[:15]], "size": 15},
                {"ids": [item["id"] for item in comparisons[15:]], "size": 15},
            ],
            "bulk_approved": False,
            "decisions": [],
        },
    }
    for name, payload in documents.items():
        dump_json(directory / name, payload)
    pack_lines = ["# MELIES-PB-002C PM review pack", "", "Historical PB-002B pack was not overwritten.", ""]
    for item in candidates:
        record = item["record"]
        pack_lines.extend(
            [
                f"## {record['id']} {record['name_en']} / {record['name_zh_tw']}",
                "",
                f"- Before: {item['before']['total']} {item['before']['quality_band']}",
                f"- After: {item['score']['total']} {item['score']['quality_band']}",
                f"- Owner disposition: {item['owner_disposition']}",
                f"- SHA-256: {item['content_sha256']}",
                f"- Notes: {'; '.join(notes_by_id[record['id']])}",
                "",
                record["definition_en"],
                "",
                record["definition_zh_tw"],
                "",
            ]
        )
    dump_text(directory / "PM-REVIEW-PACK.md", "\n".join(pack_lines))
    names = [
        "revised-30-candidates.json",
        "claim-evidence-register.json",
        "coverage-matrix.json",
        "rights-review.json",
        "next-70-research-backlog.json",
        "owner-approval-batch.json",
        "PM-REVIEW-PACK.md",
    ]
    sums = [f"{hashlib.sha256((directory / name).read_bytes()).hexdigest()}  {name}" for name in names]
    dump_text(directory / "SHA256SUMS.txt", "\n".join(sums) + "\n")
    archive_path = root / "build" / "review" / "MELIES-PB-002C-PM-REVIEW-PACK.zip"
    with zipfile.ZipFile(archive_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name in [*names, "SHA256SUMS.txt"]:
            info = zipfile.ZipInfo(f"pb002c/{name}", date_time=(2026, 12, 9, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info, (directory / name).read_bytes())
    _write_public_summaries(root, comparisons, coverage)
    dump_text(root / "reports" / "knowledge-expansion-roadmap.md", _roadmap())
    _guard_history(root)
    zip_hash = hashlib.sha256(archive_path.read_bytes()).hexdigest()
    (root / "build" / "review" / "MELIES-PB-002C-PACK.sha256").write_bytes((zip_hash + "\n").encode("utf-8"))
    return {
        "historical_pack_sha256": HISTORICAL_PACK_SHA256,
        "ok": True,
        "publication_eligible": sum(1 for item in comparisons if item["publication_eligible"]),
        "zip_sha256": zip_hash,
    }
