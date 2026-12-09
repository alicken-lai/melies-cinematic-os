# SPDX-License-Identifier: Apache-2.0
"""PB-002E private review package builder.

Candidate bodies stay under gitignored build/ paths. Public output is limited
to counts, identifiers, and statuses. Nothing here approves a record: every
review event stays absent and every proposed event is an unsigned template.
"""

from __future__ import annotations

import copy
import hashlib
import json
import re
import zipfile
from pathlib import Path
from typing import Any

from engine.content_quality import (
    audit_records,
    normalize,
    shingle_overlap,
    strip_shared,
)
from engine.jsonio import dump_json, dump_text
from engine.original_knowledge import private_overlap, schema_errors
from engine.original_records import pilot_records
from engine.pb002c import quality_score
from engine.review_pack import _private_rows, _sources, containment_ids, integrity_failures
from engine.review_workflow import content_sha256

PACK_NAME = "MELIES-PB-002E-COMPLETE-PM-REVIEW-PACK.zip"
ACCESS_DATE = "2026-12-09"
HISTORICAL_PACKS = {
    "MELIES-PB-002B-PM-REVIEW-PACK.zip": "af3c7176a54c5bf08fc63d82f9b0a991beb59e96fb2c50d61d4ec937278a4ad1",
    "MELIES-PB-002C-PM-REVIEW-PACK.zip": "297544ae88e9290d76c3d0769feee406ade618244eee733bc7db75a4bba61906",
    "MELIES-PB-002D-PM-REVIEW-PACK.zip": "89bcf5d64738856cf1fbc081bb564f1fbae80e4acb177def4cf69578cb26e48f",
}
FIRST_BATCH = (
    "MCO-CAM-0001",
    "MCO-CAM-0002",
    "MCO-CAM-0003",
    "MCO-CAM-0005",
    "MCO-FRM-0003",
    "MCO-FRM-0002",
    "MCO-FRM-0001",
    "MCO-OPT-0001",
    "MCO-OFX-0001",
    "MCO-ANG-0003",
)
TERM_CLASSES = (
    "ESTABLISHED_FILM_TERM",
    "ESTABLISHED_ANIMATION_PRINCIPLE",
    "ESTABLISHED_EDITING_TERM",
    "ESTABLISHED_SOUND_TERM",
    "PROJECT_DEFINED_CREATIVE_METHOD",
    "AI_GENERATION_HEURISTIC",
    "COMPOSITE_WORKFLOW",
    "ALIAS_OR_VARIANT",
)
INVESTIGATIONS = (
    {"id": "action-match-vs-match-on-action", "record": "MCO-ACN-0006", "alias": "Action Match"},
    {"id": "overlap-action-vs-overlapping-action", "record": "MCO-ACN-0028", "alias": "Overlap Action"},
    {"id": "follow-through-vs-secondary-motion", "pair": ("MCO-ACN-0003", "MCO-ACN-0010"), "alias_record": "MCO-ACN-0010", "alias": "Secondary Motion"},
    {"id": "overlapping-action-vs-follow-through", "pair": ("MCO-ACN-0028", "MCO-ACN-0003")},
    {"id": "prop-insert-vs-insert-shot", "record": "MCO-ACN-0027", "alias": "Prop Insert"},
    {"id": "accent-sync-vs-sound-and-editing-techniques", "record": "MCO-ACN-0016", "alias": "Accent Sync", "pair": ("MCO-ACN-0016", "MCO-SND-0001")},
)
STYLE_REQUIRED = (
    "visual_identity",
    "color_palette",
    "lighting",
    "composition",
    "camera_language",
    "lens_framing",
    "motion_aesthetics",
    "editorial_rhythm",
    "narrative_rhythm",
    "sound_design",
    "continuity_rules",
    "technique_refs",
    "prompt_module",
    "failure_modes",
    "creative_limitations",
    "empirical_limitations",
)
STYLE_TEXT_FIELDS = tuple(item for item in STYLE_REQUIRED if item not in {"technique_refs", "failure_modes"})
OVERLAP_REVIEW_THRESHOLD = 0.10
LEGAL_CAVEAT = "A text-similarity check is a signal for human review. It is not legal certainty and it is not an originality finding."


def _load(path: Path) -> Any:
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def _text(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n"


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _cache_texts(root: Path) -> dict[str, str]:
    folder = root / "build" / "private" / "research-cache"
    if not folder.exists():
        return {}
    return {path.stem: path.read_text(encoding="utf-8") for path in sorted(folder.glob("*.txt"))}


def _blob(record: dict[str, Any]) -> str:
    parts = [str(record.get("definition_en") or ""), str(record.get("prompt_en") or "")]
    for field in ("technical_principles", "visual_characteristics", "cinematic_applications"):
        parts.extend(str(item) for item in record.get(field) or [])
    return strip_shared(" ".join(parts))


def _style_blob(style: dict[str, Any]) -> str:
    return " ".join(str(style.get(field) or "") for field in STYLE_TEXT_FIELDS)


def text_overlap(blob: str, cache: dict[str, str]) -> dict[str, Any]:
    best_id: str | None = None
    best = 0.0
    for source_id, text in sorted(cache.items()):
        ratio = shingle_overlap(blob, text)
        if ratio > best:
            best_id, best = source_id, ratio
    return {
        "caveat": LEGAL_CAVEAT,
        "compared_sources": sorted(cache),
        "max_shingle_ratio": round(best, 4),
        "max_source": best_id,
        "shingle_words": 5,
        "uncached_sources_not_compared": True,
    }


def _levels(record: dict[str, Any]) -> list[str]:
    return [str(item["access_level"]) for item in record.get("claim_citations") or [] if not item.get("heuristic")]


def claim_register(records: list[dict[str, Any]], sources: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for record in records:
        for item in record.get("claim_citations") or []:
            evidence_id = item.get("evidence_id")
            source = sources.get(str(evidence_id)) if evidence_id else None
            rows.append(
                {
                    "access_level": item.get("access_level"),
                    "claim": item.get("claim"),
                    "claim_id": item.get("claim_id"),
                    "claim_kind": item.get("claim_kind"),
                    "evidence_id": evidence_id,
                    "heuristic": bool(item.get("heuristic")),
                    "publisher": source.get("publisher") if source else None,
                    "record_id": record["id"],
                    "resolves": bool(source) or not evidence_id,
                    "source_license": source.get("license") if source else None,
                    "source_retrieved": source.get("retrieved") if source else None,
                    "source_title": source.get("title") if source else None,
                    "source_url": source.get("url") if source else None,
                }
            )
    return rows


def _source_extract(ids: set[str], sources: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    keys = ("id", "license", "publisher", "retrieved", "title", "url")
    return [{key: sources[item].get(key) for key in keys} for item in sorted(ids) if item in sources]


def _rights_row(
    asset_type: str,
    record: dict[str, Any],
    digest: str,
    sources: dict[str, dict[str, Any]],
    overlap: dict[str, Any],
    name_hits: list[str],
    contained: list[str],
    classification: str | None,
) -> dict[str, Any]:
    evidence = []
    concerns: list[str] = []
    remediation: list[str] = []
    for evidence_id in record.get("research_evidence") or []:
        source = sources.get(evidence_id) or {}
        evidence.append(
            {
                "id": evidence_id,
                "license_as_registered": source.get("license"),
                "retrieved": source.get("retrieved"),
            }
        )
        license_name = str(source.get("license") or "")
        if "all_rights_reserved" in license_name or "citation_only" in license_name:
            concerns.append(f"Source {evidence_id} is registered as citation-only. No wording from it may be reused.")
        if str(evidence_id).startswith("UPSTREAM-"):
            concerns.append(f"Source {evidence_id} is an upstream tool claim with its own license; it is not relicensed here.")
    if not evidence:
        concerns.append("No external evidence is cited. This asset is a project creative direction.")
    if record.get("generation_method") == "agent_draft" or asset_type == "style_profile":
        concerns.append("Agent-drafted text. The project owner has not confirmed authorship or rights.")
    if overlap["max_shingle_ratio"] >= OVERLAP_REVIEW_THRESHOLD:
        concerns.append("Text similarity to a cached source is above the review threshold.")
        remediation.append("Rewrite the flagged passages in independent wording, then recompute the hash.")
    if contained:
        concerns.append("A long exact fragment from a private source row is contained in the text.")
        remediation.append("Remove the fragment and rebuild.")
    if name_hits:
        concerns.append(
            "The name matches a private-source row. Common technical terminology is not an automatic originality failure."
        )
    if classification and classification.startswith("ESTABLISHED"):
        concerns.append("The name is an established industry term. The project does not claim to have invented it.")
    if classification == "PROJECT_DEFINED_CREATIVE_METHOD":
        concerns.append("Project-defined method with no external definition. The owner decides how to label it.")
    if classification == "ALIAS_OR_VARIANT":
        concerns.append("Variant of another record. The owner decides whether to keep or merge it.")
    if asset_type == "style_profile":
        concerns.append("Genre direction written in general terms. Confirm no distinctive expression of a specific work.")
    concerns.append("No local model test supports any prompt wording.")
    remediation.append("Owner records an individual rights decision with evidence, or requests changes.")
    return {
        "asset_id": record["id"],
        "asset_type": asset_type,
        "authorship": record.get("authorship") or {"drafted_by": "cursor_agent", "owner": "Eliyah Oren", "year": 2026},
        "content_sha256": digest,
        "current_publication_status": "withheld",
        "current_rights_status": "pending_review",
        "legal_certainty": False,
        "originality_assessment": {
            "method": "independent wording written for this project; common technical terms are expected",
            "reviewer_decision": None,
            "self_assessment_is_approval": False,
        },
        "proposed_license": "CC-BY-4.0",
        "proposed_license_condition": "Effective only after the project owner approves this record or component.",
        "remediation": remediation,
        "rights_evidence": {
            "basis_for_project_distribution": [
                "Authorship is the project owner's, drafted by an agent under the owner's direction.",
                "D05 permits independent reconstruction and does not grant blanket publication.",
            ],
            "decision_record": None,
        },
        "source_evidence": evidence,
        "third_party_expressive_overlap": {
            "exact_fragment_containment_ids": contained,
            "private_name_match_ids": name_hits,
            "text_similarity": overlap,
        },
        "unresolved_concerns": concerns,
    }


def _owner_queue(record: dict[str, Any], levels: list[str], failures: list[str]) -> str:
    classification = str(record.get("term_classification") or "")
    if failures:
        return "CORRECT_TECHNICAL_CLAIM"
    if classification == "ALIAS_OR_VARIANT":
        return "OWNER_DECIDE_KEEP_OR_MERGE"
    if classification == "PROJECT_DEFINED_CREATIVE_METHOD":
        return "OWNER_DECIDE_PROJECT_DEFINED_L1"
    if classification in {"AI_GENERATION_HEURISTIC", "COMPOSITE_WORKFLOW"}:
        return "L2_ONLY_REVIEW"
    if "FULL_SOURCE_VERIFIED" not in levels:
        return "RESEARCH_MORE"
    return "L1_AND_L2_REVIEW"


def _technical_row(
    root: Path,
    record: dict[str, Any],
    sources: dict[str, dict[str, Any]],
    private_rows: list[dict[str, Any]],
    overlap_ids: set[str],
) -> dict[str, Any]:
    levels = _levels(record)
    contained = containment_ids(record, private_rows)
    failures = integrity_failures(record, sources, contained)
    schema_ok = not schema_errors(root, [record])
    score = quality_score(record, levels, False, schema_ok, failures)
    full_sources = {
        str(item["evidence_id"])
        for item in record.get("claim_citations") or []
        if item.get("evidence_id") and item.get("access_level") == "FULL_SOURCE_VERIFIED"
    }
    notes = []
    if len(full_sources) == 1:
        notes.append("Only one fully read source supports the established claims. A second source is recommended.")
    if any(item == "SEARCH_EXCERPT_ONLY" for item in levels):
        notes.append("At least one cited source was seen only as a search excerpt.")
    return {
        "common_name_penalty_applied": False,
        "name_overlap_signal_retained": record["id"] in overlap_ids,
        "common_name_penalty_applied": False,
        "name_overlap_signal_retained": record["id"] in overlap_ids,
        "owner_queue": _owner_queue(record, levels, failures),
        "record_id": record["id"],
        "recommendation": score["quality_band"],
        "recommendation_is_not_approval": True,
        "schema_ok": schema_ok,
        "score_total": score["total"],
        "technical_notes": notes,
        "technical_review_status": "pending_review",
    }


def _sentence_reuse(styles: list[dict[str, Any]]) -> list[str]:
    seen: dict[str, str] = {}
    reused: list[str] = []
    for style in styles:
        for field in STYLE_TEXT_FIELDS:
            for sentence in re.split(r"(?<=[.!?])\s+", strip_shared(str(style.get(field) or ""))):
                key = normalize(sentence)
                if len(key.split()) < 4:
                    continue
                owner = f"{style['id']}.{field}"
                if key in seen and seen[key] != owner:
                    reused.append(f"{seen[key]} and {owner}")
                seen.setdefault(key, owner)
    return sorted(set(reused))


def _style_technical_row(style: dict[str, Any], known_ids: set[str], reuse: list[str]) -> dict[str, Any]:
    missing = [field for field in STYLE_REQUIRED if not style.get(field)]
    bad_refs = [item["id"] for item in style.get("technique_refs") or [] if item["id"] not in known_ids]
    reused = [item for item in reuse if style["id"] in item]
    ready = not (missing or bad_refs or reused)
    return {
        "missing_fields": missing,
        "owner_queue": "STYLE_REVIEW" if ready else "REVISE_STYLE",
        "record_id": style["id"],
        "recommendation": "READY_FOR_PM_REVIEW" if ready else "REVISION_REQUIRED",
        "recommendation_is_not_approval": True,
        "reused_sentences": reused,
        "technical_notes": ["Creative direction. No model run supports it."],
        "technical_review_status": "pending_review",
        "unresolved_technique_refs": bad_refs,
    }


def semantic_register(records: list[dict[str, Any]], known_ids: set[str]) -> dict[str, Any]:
    by_id = {record["id"]: record for record in records}
    rows: list[dict[str, Any]] = []
    for record in records:
        for item in record.get("semantic_relations") or []:
            rows.append(
                {
                    "cross_category": str(item["id"])[4:7] != record["category_id"],
                    "from": record["id"],
                    "relation": item["relation"],
                    "resolves": item["id"] in known_ids,
                    "to": item["id"],
                }
            )
    findings = []
    for case in INVESTIGATIONS:
        found = True
        if "record" in case and "alias" in case:
            names = [by_id[case["record"]]["name_en"]] + by_id[case["record"]].get("aliases", []) + by_id[case["record"]].get("former_names", [])
            found = found and case["alias"] in names
        if "alias_record" in case:
            target = by_id[case["alias_record"]]
            found = found and case["alias"] in target.get("aliases", []) + target.get("former_names", [])
        if "pair" in case:
            left, right = case["pair"]
            found = found and any(
                (row["from"], row["to"]) in {(left, right), (right, left)} for row in rows
            )
        findings.append({"documented": found, "id": case["id"]})
    return {
        "cross_category_relations": sum(1 for row in rows if row["cross_category"]),
        "investigations": findings,
        "relation_count": len(rows),
        "relations": rows,
    }


def _term_counts(records: list[dict[str, Any]]) -> dict[str, int]:
    counts = {name: 0 for name in TERM_CLASSES}
    for record in records:
        counts[str(record["term_classification"])] += 1
    return counts


def _metrics(records: list[dict[str, Any]]) -> dict[str, int]:
    def unique(field: str) -> int:
        return len({json.dumps(record.get(field), ensure_ascii=False, sort_keys=True) for record in records})

    prompts = {normalize(strip_shared(str(record.get("prompt_en") or ""))) for record in records}
    evidence = {item for record in records for item in record.get("research_evidence") or []}
    return {
        "distinct_cinematic_applications": unique("cinematic_applications"),
        "distinct_emotional_intent": unique("emotional_intent"),
        "distinct_negative_constraints": unique("negative_constraints"),
        "distinct_prompts": len(prompts),
        "distinct_technical_principles": unique("technical_principles"),
        "distinct_visual_characteristics": unique("visual_characteristics"),
        "distinct_evidence_ids": len(evidence),
        "records_with_claim_citations": sum(1 for record in records if record.get("claim_citations")),
        "records_with_failure_modes": sum(1 for record in records if record.get("failure_modes")),
    }


def _style_metrics(styles: list[dict[str, Any]], technique_key: str) -> dict[str, int]:
    refs = {
        json.dumps(sorted(item["id"] if isinstance(item, dict) else item for item in style.get(technique_key) or []))
        for style in styles
    }
    identities = {
        normalize(str(style.get("visual_identity") or style.get("color_and_lighting") or "")) for style in styles
    }
    repeated_across_fields = sum(
        1
        for style in styles
        if len({normalize(str(style.get(field) or "")) for field in ("visual_identity", "color_palette", "color_and_lighting", "movement_aesthetics", "motion_aesthetics") if style.get(field)})
        < len([field for field in ("visual_identity", "color_palette", "color_and_lighting", "movement_aesthetics", "motion_aesthetics") if style.get(field)])
    )
    return {
        "distinct_technique_reference_sets": len(refs),
        "distinct_visual_identities": len(identities),
        "styles_repeating_one_text_across_fields": repeated_across_fields,
    }


def _merge_unique(existing: list[Any], additions: list[dict[str, Any]]) -> list[Any]:
    known = {item.get("id") if isinstance(item, dict) else item for item in existing}
    merged = list(existing)
    for item in additions:
        if item["id"] not in known:
            merged.append(item)
            known.add(item["id"])
    return merged


def _first_batch_record(record: dict[str, Any], supplement: dict[str, Any]) -> dict[str, Any]:
    merged = copy.deepcopy(record)
    merged["claim_citations"] = list(merged.get("claim_citations") or []) + list(supplement.get("claims") or [])
    evidence = list(merged.get("research_evidence") or [])
    for item in supplement.get("claims") or []:
        if item["evidence_id"] not in evidence:
            evidence.append(item["evidence_id"])
    merged["research_evidence"] = evidence
    merged["compatible_technique_candidates"] = _merge_unique(
        list(merged.get("compatible_technique_candidates") or []), supplement.get("l2_compatible") or []
    )
    merged["conflicting_technique_candidates"] = _merge_unique(
        list(merged.get("conflicting_technique_candidates") or []), supplement.get("l2_conflicting") or []
    )
    if supplement.get("alternate_prompt_en"):
        merged["alternate_prompt_en"] = supplement["alternate_prompt_en"]
    history = list(merged.get("version_history") or [])
    history.append(
        {
            "approved": False,
            "change": "pb002e_first_batch_supplement",
            "date": ACCESS_DATE,
            "note": "supporting claims and relation proposals added for owner review; original wording kept",
        }
    )
    merged["version_history"] = history
    return merged


def _component(record: dict[str, Any], level: str) -> dict[str, Any]:
    fields = list((record.get("knowledge_components") or {}).get(level, {}).get("fields") or [])
    if level == "L2" and "alternate_prompt_en" in record and "alternate_prompt_en" not in fields:
        fields.append("alternate_prompt_en")
    body = {field: record[field] for field in sorted(set(fields)) if field in record}
    body["id"] = record["id"]
    return body


def _event_template(record_id: str, digest: str, review_type: str, role: str, component: str | None) -> dict[str, Any]:
    return {
        "component": component,
        "content_sha256": digest,
        "decision": None,
        "evidence": [],
        "rationale": "",
        "record_id": record_id,
        "review_date": None,
        "review_type": review_type,
        "reviewer": None,
        "reviewer_role": role,
        "template_only": True,
    }


def _batch_issues(record: dict[str, Any], merged: dict[str, Any], original: dict[str, Any], diag: dict[str, list[str]]) -> list[str]:
    issues = []
    before = {item.get("evidence_id") for item in original.get("claim_citations") or [] if item.get("evidence_id")}
    if len(before) <= 1:
        issues.append("Before the supplement only one cited source supported this record. The supplement adds sources and still needs PM confirmation.")
    if any(item.get("access_level") == "SEARCH_EXCERPT_ONLY" for item in merged.get("claim_citations") or []):
        issues.append("Some evidence was seen only as a search excerpt.")
    if not original.get("compatible_technique_candidates"):
        issues.append("The original record had no compatible-technique entries. The added entries are proposals, not verified compatibility.")
    for label, rows in diag.items():
        if rows:
            issues.append(f"Diagnostic {label}: {'; '.join(rows)}.")
    if merged.get("alternate_prompt_en"):
        issues.append("The original prompt was brief. An alternate prompt is proposed in L2 and the original is kept.")
    if record["id"] == "MCO-ANG-0003":
        issues.append("The cited glossary has no eye-level entry and uses straight-on for a related idea. Terms are not interchangeable.")
    issues.append("No L3 model evidence exists. This does not block L1.")
    issues.append("The L2 wording is heuristic until tested.")
    return issues


def _readme(summary: dict[str, Any]) -> str:
    lines = [
        "# MELIES PB-002E complete PM review package",
        "",
        "This package is private review material. It contains pending candidate bodies.",
        "It contains no approval events. Every proposed event is an unsigned template.",
        "Diagnostics, scores, and recommendations are not approvals.",
        "",
        f"General candidates: {summary['general_candidates']}",
        f"Revised action records: {summary['action_records']}",
        f"Style profiles: {summary['style_profiles']}",
        f"First public batch records: {summary['first_batch']}",
        f"Individual rights records: {summary['rights_records']}",
        "Publication eligible: 0",
        "",
        "SHA256SUMS.txt lists a hash for every other member.",
        "No third-party source text is included.",
        "",
    ]
    return "\n".join(lines)


def _zip(path: Path, members: dict[str, str]) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, "w") as archive:
        for name in sorted(members):
            info = zipfile.ZipInfo(name, date_time=(2026, 12, 9, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info, members[name])
    return hashlib.sha256(path.read_bytes()).hexdigest()


def historical_pack_state(root: Path) -> dict[str, bool]:
    state = {}
    for name, expected in HISTORICAL_PACKS.items():
        path = root / "build" / "review" / name
        state[name] = path.exists() and hashlib.sha256(path.read_bytes()).hexdigest() == expected
    return state


def build_pb002e(root: Path) -> dict[str, Any]:
    """Return the frozen PB-002E state. The sealed pack is never rebuilt once it exists."""
    frozen = root / "build" / "review" / "MELIES-PB-002E-PACK.sha256"
    summary_path = root / "build" / "review" / "pb002e" / "summary.json"
    if frozen.exists() and summary_path.exists():
        summary = _load(summary_path) or {}
        summary["frozen"] = True
        summary["pack_sha256"] = frozen.read_text(encoding="utf-8").strip()
        return summary
    base = root / "build" / "private" / "original"
    action = _load(base / "action-candidates-v2.json")
    styles_doc = _load(base / "style-profiles-v2.json")
    supplements = _load(base / "first-batch-supplement.json")
    previous = _load(base / "action-candidates.json")
    previous_styles = _load(base / "action-style-candidates.json")
    if not (action and styles_doc and supplements and previous):
        return {"available": False, "verdict": "BLOCKED", "reason": "private authored content is missing"}
    actions: list[dict[str, Any]] = action["records"]
    styles: list[dict[str, Any]] = styles_doc["styles"]
    pilots = pilot_records()
    sources = _sources(root)
    private_rows = _private_rows(root)
    cache = _cache_texts(root)
    known_ids = {item["id"] for item in pilots} | {item["id"] for item in actions}
    overlap_ids = {item["original_id"] for item in private_overlap(root, pilots + actions)}
    name_hits = {item["original_id"]: item["private_ids"] for item in private_overlap(root, pilots + actions)}

    rights: list[dict[str, Any]] = []
    technical: list[dict[str, Any]] = []
    hashes: dict[str, str] = {}
    for kind, rows in (("pilot_technique", pilots), ("action_technique", actions)):
        for record in rows:
            digest = content_sha256(record)
            hashes[record["id"]] = digest
            overlap = text_overlap(_blob(record), cache)
            rights.append(
                _rights_row(
                    kind,
                    record,
                    digest,
                    sources,
                    overlap,
                    name_hits.get(record["id"], []),
                    containment_ids(record, private_rows),
                    record.get("term_classification"),
                )
            )
            technical.append(_technical_row(root, record, sources, private_rows, overlap_ids))
    reuse = _sentence_reuse(styles)
    for style in styles:
        digest = content_sha256(style)
        hashes[style["id"]] = digest
        overlap = text_overlap(_style_blob(style), cache)
        style_record = dict(id=style["id"], research_evidence=[], generation_method="agent_draft")
        rights.append(_rights_row("style_profile", style_record, digest, sources, overlap, [], [], None))
        technical.append(_style_technical_row(style, known_ids, reuse))

    evidence_rows = claim_register(pilots + actions, sources)
    evidence_ids = {row["evidence_id"] for row in evidence_rows if row["evidence_id"]}
    claims_by_kind: dict[str, int] = {}
    for row in evidence_rows:
        kind = str(row["claim_kind"] or ("HEURISTIC" if row["heuristic"] else "ESTABLISHED"))
        claims_by_kind[kind] = claims_by_kind.get(kind, 0) + 1
    unresolved_claims = [row["claim_id"] for row in evidence_rows if not row["resolves"]]

    registry_ids = set(sources)
    rights_ids = {row["asset_id"] for row in rights}
    after = audit_records(actions, registry_ids, known_ids, rights_ids)
    before = audit_records(previous["records"], registry_ids, known_ids, rights_ids)
    pilot_audit = audit_records(pilots, registry_ids, known_ids, rights_ids)
    semantic = semantic_register(actions, known_ids)
    term_counts = _term_counts(actions)
    audit_doc = {
        "action_after": {"counts": after["counts"], "metrics": _metrics(actions)},
        "action_before_pb002d": {"counts": before["counts"], "metrics": _metrics(previous["records"])},
        "diagnostics_are_not_approval": True,
        "pilot_baseline_unchanged": {"counts": pilot_audit["counts"], "findings": pilot_audit["findings"]},
        "style_after": _style_metrics(styles, "technique_refs"),
        "style_before_pb002d": _style_metrics((previous_styles or {}).get("styles", []), "compatible_technique_ids"),
    }

    batch_dir: dict[str, str] = {}
    batch_rows: list[dict[str, Any]] = []
    pilot_by_id = {item["id"]: item for item in pilots}
    for rid in FIRST_BATCH:
        original = pilot_by_id[rid]
        merged = _first_batch_record(original, supplements[rid])
        digest = content_sha256(merged)
        hashes[f"batch:{rid}"] = digest
        l1 = _component(merged, "L1")
        l2 = _component(merged, "L2")
        l1_hash, l2_hash = _sha(_text(l1)), _sha(_text(l2))
        level_list = _levels(merged)
        failures = integrity_failures(merged, sources, containment_ids(merged, private_rows))
        score = quality_score(merged, level_list, False, not schema_errors(root, [merged]), failures)
        specific = audit_records([original], registry_ids, known_ids, rights_ids)["findings"]["missing_technique_specific_content"]
        diag = {"missing_technique_specific_content": specific[0]["items"] if specific else []}
        overlap = text_overlap(_blob(merged), cache)
        issues = _batch_issues(original, merged, original, diag)
        row = {
            "components": {"L1": {"sha256": l1_hash}, "L2": {"sha256": l2_hash}},
            "full_record_sha256": digest,
            "id": rid,
            "name_en": merged["name_en"],
            "name_zh_tw": merged["name_zh_tw"],
            "proposed_approval_events": [
                _event_template(rid, digest, "technical", "independent_pm_reviewer", "L1"),
                _event_template(rid, digest, "technical", "independent_pm_reviewer", "L2"),
                _event_template(rid, digest, "rights", "project_owner", "L1"),
                _event_template(rid, digest, "rights", "project_owner", "L2"),
                _event_template(rid, digest, "publication", "project_owner", "L1"),
            ],
            "rights_recommendation": {
                "decision": "OWNER_REVIEW_REQUIRED",
                "recommendation_is_not_approval": True,
                "text_similarity": overlap,
                "unresolved": [
                    "Rights decision belongs to the project owner.",
                    "Sources are citation-only; confirm no wording is reused.",
                ],
            },
            "supporting_evidence_ids": sorted({item["evidence_id"] for item in merged["claim_citations"] if item.get("evidence_id")}),
            "technical_recommendation": {
                "band": score["quality_band"],
                "recommendation_is_not_approval": True,
                "score_total": score["total"],
            },
            "unresolved_issues": issues,
        }
        batch_rows.append(row)
        batch_dir[f"first-public-batch/{rid}/L1-candidate.json"] = _text(l1)
        batch_dir[f"first-public-batch/{rid}/L2-candidate.json"] = _text(l2)
        batch_dir[f"first-public-batch/{rid}/merged-record.json"] = _text(merged)
        batch_dir[f"first-public-batch/{rid}/review-recommendations.json"] = _text(row)

    batch_manifest = {
        "approval_events_recorded": 0,
        "ids": list(FIRST_BATCH),
        "note": "The ten records come from the existing thirty pilot records. Approval events are unsigned templates.",
        "records": batch_rows,
    }
    owner_decisions = [
        "Decide whether project-defined action methods may be labelled L1 core knowledge or must stay L2.",
        "Decide whether MCO-ACN-0018 and MCO-ACN-0019 stay as variants or merge into MCO-ACN-0004, MCO-ACN-0011, and MCO-ACN-0012.",
        "Decide whether MCO-ACN-0028 stays separate from MCO-ACN-0003.",
        "Record individual technical, rights, and publication decisions for the ten first-batch records, or request changes.",
        "Decide whether the six style profiles are acceptable as STY-15 to STY-20 before any registry entry.",
        "Confirm the basis for project distribution rights for each asset.",
        "Decide how to treat Higgsfield skills, whose license scope is unverified.",
    ]
    historical = historical_pack_state(root)

    members: dict[str, str] = {
        "action-candidates/action-records-v2.json": _text(action),
        "audit/content-audit-before-after.json": _text(audit_doc),
        "audit/previous-action-candidates-pb002d.json": _text(previous),
        "evidence/claim-evidence-register.json": _text({"claims": evidence_rows, "claim_count": len(evidence_rows)}),
        "evidence/source-registry-extract.json": _text(_source_extract(evidence_ids, sources)),
        "first-public-batch/batch-manifest.json": _text(batch_manifest),
        "general-candidates/pilot-records.json": _text({"records": pilots}),
        "hashes/record-content-hashes.json": _text(hashes),
        "review/owner-decisions-remaining.json": _text(owner_decisions),
        "review/terminology-and-semantic-overlap.json": _text(semantic),
        "review/technical-review-recommendations.json": _text({"recommendations_are_not_approvals": True, "rows": technical}),
        "rights/individual-rights-review-records.json": _text({"records": rights}),
        "style-profiles/style-profiles-v2.json": _text(styles_doc),
    }
    members.update(batch_dir)
    summary = {
        "action_records": len(actions),
        "approval_events_recorded": 0,
        "audit_after": after["counts"],
        "audit_before": before["counts"],
        "claim_count": len(evidence_rows),
        "claims_by_kind": dict(sorted(claims_by_kind.items())),
        "first_batch": len(batch_rows),
        "general_candidates": len(pilots),
        "historical_packs_unchanged": all(historical.values()),
        "pilot_audit": pilot_audit["counts"],
        "publication_eligible": 0,
        "rights_records": len(rights),
        "semantic_documented": sum(1 for item in semantic["investigations"] if item["documented"]),
        "semantic_investigations": len(semantic["investigations"]),
        "style_profiles": len(styles),
        "term_classification": term_counts,
        "unresolved_claims": unresolved_claims,
        "style_ready": sum(1 for row in technical if row["record_id"].startswith("STY-") and row["recommendation"] == "READY_FOR_PM_REVIEW"),
        "technical_bands": {
            band: sum(1 for row in technical if row["recommendation"] == band)
            for band in sorted({row["recommendation"] for row in technical})
        },
    }
    members["README.md"] = _readme(summary)
    sums = "".join(f"{_sha(members[name])}  {name}\n" for name in sorted(members))
    members["SHA256SUMS.txt"] = sums
    pack_path = root / "build" / "review" / PACK_NAME
    digest = _zip(pack_path, members)
    (root / "build" / "review" / "MELIES-PB-002E-PACK.sha256").write_text(digest + "\n", encoding="utf-8")
    out = root / "build" / "review" / "pb002e"
    out.mkdir(parents=True, exist_ok=True)
    dump_json(out / "summary.json", {**summary, "pack_sha256": digest})

    clean = all(
        after["counts"][key] == 0
        for key in (
            "unresolved_evidence",
            "identical_field_groups",
            "name_substitution_prompts",
            "missing_technique_specific_content",
            "semantic_field_errors",
            "unsupported_factual_claims",
            "invalid_technique_references",
            "unnecessary_duplicates",
            "unverified_model_claims",
            "missing_individual_rights_review",
        )
    )
    ready = (
        clean
        and len(actions) == 30
        and len(styles) == 6
        and len(batch_rows) == 10
        and summary["style_ready"] == 6
        and summary["semantic_documented"] == summary["semantic_investigations"]
        and summary["historical_packs_unchanged"]
        and not unresolved_claims
    )
    verdict = "READY_FOR_FIRST_PUBLIC_BATCH_REVIEW" if ready else "PARTIAL_CONTENT_ENRICHMENT_PASS"
    _write_public(root, summary, audit_doc, semantic, batch_rows, verdict, digest)
    return {**summary, "pack_sha256": digest, "verdict": verdict}


def _write_public(
    root: Path,
    summary: dict[str, Any],
    audit_doc: dict[str, Any],
    semantic: dict[str, Any],
    batch_rows: list[dict[str, Any]],
    verdict: str,
    digest: str,
) -> None:
    dump_json(
        root / "reports" / "content-quality-pb002e.json",
        {
            "action_after": audit_doc["action_after"],
            "action_before_pb002d": audit_doc["action_before_pb002d"],
            "approval": False,
            "claim_count": summary["claim_count"],
            "claims_by_kind": summary["claims_by_kind"],
            "diagnostic_only": True,
            "style_after": audit_doc["style_after"],
            "style_before_pb002d": audit_doc["style_before_pb002d"],
            "term_classification": summary["term_classification"],
        },
    )
    dump_json(
        root / "reports" / "semantic-overlap-register.json",
        {
            "cross_category_relations": semantic["cross_category_relations"],
            "investigations": semantic["investigations"],
            "pairs": [
                {"from": row["from"], "relation": row["relation"], "to": row["to"]} for row in semantic["relations"]
            ],
            "relation_count": semantic["relation_count"],
            "status": "documented_for_review",
        },
    )
    dump_json(
        root / "reports" / "first-public-batch-pb002e.json",
        {
            "approval_events_recorded": 0,
            "publication_eligible": 0,
            "records": [
                {
                    "id": row["id"],
                    "publication_status": "withheld",
                    "rights_status": "pending_review",
                    "technical_review_status": "pending_review",
                }
                for row in batch_rows
            ],
        },
    )
    lines = [
        "# PB-002E acceptance",
        "",
        f"Verdict: {verdict}.",
        "",
        "This report does not approve technical review, rights, or publication.",
        f"Action records revised: {summary['action_records']}. Style profiles rebuilt: {summary['style_profiles']}.",
        f"Claim-level evidence rows: {summary['claim_count']}. Unresolved evidence ids: {len(summary['unresolved_claims'])}.",
        f"First-batch records prepared: {summary['first_batch']}. Approval events recorded: 0.",
        f"Individual rights records: {summary['rights_records']}. Rights approved: 0.",
        "Publication eligible: 0. Actually published: 0.",
        f"Complete review package SHA-256: {digest}.",
        "Diagnostics are not approval. A clean diagnostic result does not show technical correctness or rights clearance.",
        "",
    ]
    dump_text(root / "reports" / "pm-acceptance-pb002e.md", "\n".join(lines))

