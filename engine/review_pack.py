# SPDX-License-Identifier: Apache-2.0
"""Build the gitignored PM review packet. Scores are recommendations only."""

from __future__ import annotations

import hashlib
import json
import zipfile
from pathlib import Path
from typing import Any

from engine.jsonio import dump_json, dump_text, load_json
from engine.original_knowledge import private_overlap, schema_errors, write_original_outputs
from engine.original_records import pilot_records
from engine.review_workflow import (
    content_sha256,
    normalize_publication_status,
    recommendation_for_score,
)

ACCESS_LEVELS = {
    "fetched": "FULL_SOURCE_VERIFIED",
    "search_excerpt": "SEARCH_EXCERPT_ONLY",
    "inaccessible": "INACCESSIBLE",
}
PACK_NAMES = (
    "MELIES-PB-002B-PM-REVIEW-PACK.md",
    "MELIES-PB-002B-30-CANDIDATES.json",
    "MELIES-PB-002B-EVIDENCE-REGISTER.json",
    "MELIES-PB-002B-RIGHTS-REVIEW.json",
    "MELIES-PB-002B-SELF-ASSESSMENT.json",
    "MELIES-PB-002B-SHA256SUMS.txt",
)


def access_level(retrieved: str) -> str:
    return ACCESS_LEVELS.get(retrieved, "UNVERIFIED")


def asserted_access_error(retrieved: str, claimed: str) -> str | None:
    actual = access_level(retrieved)
    if claimed != actual:
        return f"claimed {claimed} but the registry access is {actual}"
    return None


def _sources(root: Path) -> dict[str, dict[str, Any]]:
    payload = load_json(root / "research" / "source-registry.json")
    return {item["id"]: item for item in payload["sources"]}


def _private_rows(root: Path) -> list[dict[str, Any]]:
    path = root / "build" / "private" / "src001" / "techniques.json"
    if not path.exists():
        return []
    return list(load_json(path))


def containment_ids(record: dict[str, Any], private_rows: list[dict[str, Any]]) -> list[str]:
    """Exact long-fragment containment. This is not a legal similarity score."""
    parts = [
        str(record.get("definition_en") or ""),
        str(record.get("definition_zh_tw") or ""),
        str(record.get("prompt_en") or ""),
        " ".join(str(item) for item in record.get("visual_characteristics") or []),
        " ".join(str(item) for item in record.get("technical_principles") or []),
    ]
    blob = "\n".join(parts)
    hits: list[str] = []
    for row in private_rows:
        fragment = str(row.get("prompt_fragment") or "").strip()
        if len(fragment) >= 40 and fragment in blob:
            hits.append(str(row.get("id")))
    return sorted(hits)


def _citations(record: dict[str, Any], sources: dict[str, dict[str, Any]]) -> tuple[list[dict[str, Any]], list[str]]:
    citations: list[dict[str, Any]] = []
    failures: list[str] = []
    for evidence_id in record.get("research_evidence") or []:
        source = sources.get(evidence_id)
        if source is None:
            failures.append(f"unknown evidence {evidence_id}")
            continue
        level = access_level(str(source.get("retrieved") or ""))
        citations.append(
            {
                "access_date": "2026-12-09",
                "access_level": level,
                "claims_supported": [
                    f"Cited for the ordinary filmmaking meaning of {record.get('name_en')}.",
                    "Registry topics: " + ", ".join(str(item) for item in source.get("used_for") or []),
                ],
                "does_not_support": [
                    "The bilingual wording, the AI prompt, and style compatibility were not taken from this source.",
                    "No numeric exposure, focal length, or duration claim is grounded here.",
                ],
                "license_note": source.get("license"),
                "source_id": evidence_id,
                "title": source.get("title"),
                "url": source.get("url"),
            }
        )
        if source.get("retrieved") == "search_excerpt":
            citations[-1]["does_not_support"].append(
                "SEARCH_EXCERPT_ONLY is not full-source verification. A fetched source does not upgrade this excerpt."
            )
    return citations, failures


def integrity_failures(
    record: dict[str, Any],
    sources: dict[str, dict[str, Any]],
    contained: list[str],
) -> list[str]:
    failures: list[str] = []
    if not record.get("provenance"):
        failures.append("missing provenance")
    if not record.get("research_evidence"):
        failures.append("missing research evidence")
    _, unknown = _citations(record, sources)
    failures.extend(unknown)
    if contained:
        failures.append("private source fragment contained in the candidate")
    if record.get("rights_status") == "approved" or record.get("human_review") is True:
        failures.append("record is marked approved without an authorized review event")
    if record.get("publication_status") in {"approved", "published"}:
        failures.append("publication status is not withheld")
    if record.get("technical_verification_status") == "reviewed":
        failures.append("technical status is reviewed without an authorized review event")
    return failures


def score_record(
    record: dict[str, Any],
    levels: list[str],
    overlapped: bool,
    hard_fails: list[str],
    schema_ok: bool,
) -> dict[str, Any]:
    """Self-score. The result is not written back onto the candidate."""
    technical = 23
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
    originality = 12 if overlapped else 16
    prompt = 12 if len(str(record.get("prompt_en") or "")) >= 80 else 9
    compat = 4
    if record.get("conflicting_technique_candidates"):
        compat += 2
    bilingual = 4 if len(str(record.get("definition_en") or "")) >= 40 and len(str(record.get("definition_zh_tw") or "")) >= 20 else 1
    schema = 5 if schema_ok else 0
    points = {
        "ai_prompt_operational_quality": prompt,
        "bilingual_consistency": bilingual,
        "compatibility_and_constraints": compat,
        "evidence_quality": evidence,
        "independent_authorship_and_originality": originality,
        "schema_completeness": schema,
        "technical_accuracy": technical,
    }
    total = sum(points.values())
    return {
        "hard_fails": hard_fails,
        "maximum": 100,
        "points": points,
        "rationale": {
            "bilingual_consistency": "Definitions exist in both languages. Supporting fields are English-only, so this category is not scored at 5.",
            "evidence_quality": "Full retrieval scores 16. A mix scores 13. Excerpt-only scores 8. Excerpt access is never upgraded.",
            "independent_authorship_and_originality": "Agent draft pending human review. A shared ordinary name lowers this category. No similarity percentage is treated as clearance.",
            "technical_accuracy": "Textbook meaning, with two points withheld until a human reviewer confirms the wording.",
        },
        "recommendation": recommendation_for_score(total, hard_fails),
        "recommendation_is_not_an_approval": True,
        "total": total,
    }


def _limitations(levels: list[str], overlapped: bool) -> list[str]:
    notes = [
        "Agent draft. human_review is false.",
        "No model-output evidence exists.",
        "No compatible style has been reviewed.",
        "The self-score does not approve the record.",
    ]
    if levels and all(level == "SEARCH_EXCERPT_ONLY" for level in levels):
        notes.append("Every citation is SEARCH_EXCERPT_ONLY.")
    elif "SEARCH_EXCERPT_ONLY" in levels:
        notes.append("At least one citation is SEARCH_EXCERPT_ONLY and stays at that access level.")
    if overlapped:
        notes.append("The English name matches a private-catalog id. That is a review signal, not a copyright finding.")
    if "INACCESSIBLE" in levels or "UNVERIFIED" in levels:
        notes.append("At least one citation is not a fetched source.")
    return notes


def _bullet(part: Any) -> str:
    if isinstance(part, str):
        return f"- {part}"
    return "- " + json.dumps(part, ensure_ascii=False, sort_keys=True)


def _markdown(candidates: list[dict[str, Any]], summary: dict[str, Any]) -> str:
    lines = [
        "# MELIES-PB-002B PM review pack",
        "",
        "Self-contained review copies of the 30 pilot candidates.",
        "Search excerpts are not full-source verification.",
        "Self-scores are recommendations. Every record remains pending_review and withheld.",
        "D05 is not a record approval and does not authorize publication.",
        "This packet does not contain third-party source documents.",
        "",
        "## Counts",
        "",
        f"- Candidates: {summary['candidate_count']}",
        f"- FULL_SOURCE_VERIFIED only: {summary['full_only']}",
        f"- Mixed full and search excerpt: {summary['mixed']}",
        f"- SEARCH_EXCERPT_ONLY only: {summary['excerpt_only']}",
        f"- Name-overlap signals: {summary['name_overlap_count']}",
        f"- Exact private-fragment containments: {summary['containment_count']}",
        f"- Technically approved by this packet: 0",
        f"- Rights approved by this packet: 0",
        "",
    ]
    for item in candidates:
        record = item["record"]
        lines.extend(
            [
                f"## {record['id']} {record['name_en']} / {record['name_zh_tw']}",
                "",
                f"- Category: {record['category_id']}",
                f"- Technical review status: {item['technical_review_status']}",
                f"- Rights review status: {item['rights_review_status']}",
                f"- Publication status: {item['publication_status_normalized']}",
                f"- Stored publication status: {record['publication_status']}",
                f"- Content SHA-256: {item['content_sha256']}",
                f"- Self-review recommendation: {item['self_review']['recommendation']} ({item['self_review']['total']}/100)",
                "",
                "### Definition",
                "",
                record["definition_en"],
                "",
                record["definition_zh_tw"],
                "",
                "### Technical principles",
                "",
                *[_bullet(part) for part in record["technical_principles"]],
                "",
                "### Visual characteristics",
                "",
                *[_bullet(part) for part in record["visual_characteristics"]],
                "",
                "### Emotional intent",
                "",
                str(record["emotional_intent"]),
                "",
                "### Cinematic applications",
                "",
                *[_bullet(part) for part in record["cinematic_applications"]],
                "",
                "### AI prompt",
                "",
                str(record["prompt_en"]),
                "",
                "### Negative constraints",
                "",
                *[_bullet(part) for part in record["negative_constraints"]],
                "",
                "### Compatible technique proposals",
                "",
                *([_bullet(part) for part in record["compatible_technique_candidates"]] or ["- none proposed"]),
                "",
                "### Conflicting technique proposals",
                "",
                *([_bullet(part) for part in record["conflicting_technique_candidates"]] or ["- none proposed"]),
                "",
                "### Compatible style proposals",
                "",
                *([_bullet(part) for part in record["compatible_style_candidates"]] or ["- none proposed"]),
                "",
                "### Evidence",
                "",
            ]
        )
        for citation in item["citations"]:
            lines.extend(
                [
                    f"- {citation['source_id']} | {citation['access_level']} | {citation['access_date']}",
                    f"  - Title: {citation['title']}",
                    f"  - URL: {citation['url']}",
                    *[f"  - Supports: {claim}" for claim in citation["claims_supported"]],
                    *[f"  - Does not support: {claim}" for claim in citation["does_not_support"]],
                ]
            )
        lines.extend(["", "### Known limitations", ""])
        lines.extend(f"- {note}" for note in item["known_limitations"])
        lines.append("")
    return "\n".join(lines)


def build_review_pack(root: Path) -> dict[str, Any]:
    frozen = root / "build" / "review" / "MELIES-PB-002B-PACK.sha256"
    if frozen.exists():
        return {
            "candidate_count": 30,
            "frozen": True,
            "ok": True,
            "zip_sha256": frozen.read_text(encoding="utf-8").strip(),
        }
    records = pilot_records()
    if len(records) != 30:
        return {"candidate_count": len(records), "ok": False, "reason": "pilot catalog is absent or incomplete"}
    write_original_outputs(root)
    sources = _sources(root)
    private_rows = _private_rows(root)
    overlaps = {item["original_id"]: item["private_ids"] for item in private_overlap(root, records)}
    schema_ids = {line.split(":", 1)[0] for line in schema_errors(root, records)}
    candidates: list[dict[str, Any]] = []
    assessments: list[dict[str, Any]] = []
    rights_rows: list[dict[str, Any]] = []
    citation_rows: list[dict[str, Any]] = []
    for record in records:
        citations, _unknown = _citations(record, sources)
        levels = [item["access_level"] for item in citations]
        contained = containment_ids(record, private_rows)
        overlapped = record["id"] in overlaps
        failures = integrity_failures(record, sources, contained)
        scored = score_record(record, levels, overlapped, failures, record["id"] not in schema_ids)
        digest = content_sha256(record)
        candidates.append(
            {
                "citations": citations,
                "content_sha256": digest,
                "known_limitations": _limitations(levels, overlapped),
                "publication_status_normalized": normalize_publication_status(str(record.get("publication_status"))),
                "record": record,
                "rights_review_status": "pending_review",
                "self_review": scored,
                "technical_review_status": "pending_review",
            }
        )
        assessments.append(
            {
                "content_sha256": digest,
                "hard_fails": failures,
                "id": record["id"],
                "recommendation": scored["recommendation"],
                "recommendation_is_not_an_approval": True,
                "technical_review_status": "pending_review",
                "total": scored["total"],
                "points": scored["points"],
            }
        )
        rights_rows.append(
            {
                "common_terminology_signal": record.get("name_en"),
                "content_sha256": digest,
                "distribution_evidence": "None. D05 publication_permission is false. No record-level rights approval exists.",
                "exact_private_fragment_containment": bool(contained),
                "id": record["id"],
                "name_overlap_private_ids": overlaps.get(record["id"], []),
                "name_overlap_is_not_a_legal_finding": True,
                "originality_status": record.get("originality_status"),
                "provenance": record.get("provenance"),
                "rights_status": "pending_review",
                "similarity_score_used_as_clearance": False,
                "unresolved": [
                    "Human originality review is not done.",
                    "A low or absent textual overlap is not copyright clearance.",
                    "AI-generated wording is not automatically approved.",
                ],
            }
        )
        citation_rows.append({"citations": citations, "id": record["id"]})
    full_only = 0
    mixed = 0
    excerpt_only = 0
    for item in candidates:
        levels = [citation["access_level"] for citation in item["citations"]]
        has_full = "FULL_SOURCE_VERIFIED" in levels
        has_excerpt = "SEARCH_EXCERPT_ONLY" in levels
        if has_full and has_excerpt:
            mixed += 1
        elif has_full:
            full_only += 1
        elif has_excerpt:
            excerpt_only += 1
    summary = {
        "candidate_count": 30,
        "containment_count": sum(1 for row in rights_rows if row["exact_private_fragment_containment"]),
        "excerpt_only": excerpt_only,
        "full_only": full_only,
        "mixed": mixed,
        "name_overlap_count": len(overlaps),
    }
    evidence = {
        "access_date": "2026-12-09",
        "access_levels": {
            "FULL_SOURCE_VERIFIED": "The page or PDF was retrieved on the access date. The source text is not copied into this packet.",
            "INACCESSIBLE": "The locator was not retrieved.",
            "SEARCH_EXCERPT_ONLY": "Only a search-result excerpt was seen. This is not full-source verification.",
            "UNVERIFIED": "The registry has no retrieval state.",
        },
        "not_cited": [
            "A Columbia camera-angle glossary page was not retrieved and is not cited.",
        ],
        "record_citations": citation_rows,
        "schema_version": "1.0.0",
        "sources": [
            {
                "access_date": "2026-12-09",
                "access_level": access_level(str(source.get("retrieved") or "")),
                "id": source["id"],
                "license_note": source.get("license"),
                "title": source.get("title"),
                "url": source.get("url"),
                "used_for": source.get("used_for"),
            }
            for source in sorted(sources.values(), key=lambda item: item["id"])
        ],
    }
    rights = {
        "agent_text_auto_approved": False,
        "d05_is_record_approval": False,
        "legal_similarity_threshold": None,
        "records": rights_rows,
        "schema_version": "1.0.0",
    }
    assessment = {
        "approval_events_written": 0,
        "bands": {
            "90_100": "APPROVAL_RECOMMENDED",
            "80_89": "MINOR_REVISION",
            "60_79": "MAJOR_REVISION",
            "below_60": "REJECTED",
        },
        "hard_fails_override_the_numeric_score": True,
        "records": assessments,
        "schema_version": "1.0.0",
        "self_scores_are_not_approvals": True,
    }
    packet = {
        "records": candidates,
        "schema_version": "1.0.0",
        "self_scores_are_not_approvals": True,
    }
    directory = root / "build" / "review"
    directory.mkdir(parents=True, exist_ok=True)
    documents = {
        PACK_NAMES[1]: packet,
        PACK_NAMES[2]: evidence,
        PACK_NAMES[3]: rights,
        PACK_NAMES[4]: assessment,
    }
    for name, payload in documents.items():
        dump_json(directory / name, payload)
    dump_text(directory / PACK_NAMES[0], _markdown(candidates, summary))
    sums = []
    for name in PACK_NAMES[:5]:
        digest = hashlib.sha256((directory / name).read_bytes()).hexdigest()
        sums.append(f"{digest}  {name}")
    dump_text(directory / PACK_NAMES[5], "\n".join(sums) + "\n")
    archive_path = directory / "MELIES-PB-002B-PM-REVIEW-PACK.zip"
    with zipfile.ZipFile(archive_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name in PACK_NAMES:
            info = zipfile.ZipInfo(name, date_time=(2026, 12, 9, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info, (directory / name).read_bytes())
    zip_hash = hashlib.sha256(archive_path.read_bytes()).hexdigest()
    (directory / "MELIES-PB-002B-PACK.sha256").write_bytes((zip_hash + "\n").encode("utf-8"))
    return {
        "candidate_count": 30,
        "containment_count": summary["containment_count"],
        "excerpt_only": excerpt_only,
        "full_only": full_only,
        "mixed": mixed,
        "name_overlap_count": summary["name_overlap_count"],
        "ok": True,
        "recommendations": sorted({row["recommendation"] for row in assessments}),
        "zip_sha256": zip_hash,
    }
