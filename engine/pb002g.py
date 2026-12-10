# SPDX-License-Identifier: Apache-2.0
"""PB-002G: loader, validation, review-package builder and coverage matrix for the 70 new candidates.

Candidate bodies stay under gitignored build/private/original/pb002g/. Public output is limited to
counts, identifiers and statuses. Nothing here approves a record: diagnostics, scores and
recommendations are not approvals, and every status stays pending_review / withheld.
"""

from __future__ import annotations

import hashlib
import json
import os
import zipfile
from collections import Counter
from pathlib import Path
from typing import Any

from engine.content_quality import audit_records, identical_field_groups, normalize, shingles, strip_shared
from engine.jsonio import dump_json, dump_text, load_json
from engine.original_knowledge import schema_errors
from engine.original_records import ORIGINAL_CATEGORIES, pilot_records
from engine.pb002c import quality_score
from engine.review_pack import _private_rows, _sources, containment_ids, integrity_failures
from engine.review_workflow import content_sha256

BATCHES = (1, 2, 3, 4, 5, 6, 7)
EXPECTED_NEW = 70
EXISTING_GENERAL = 30
RELATION_VOCABULARY = ("alias_of", "variant_of", "specialization_of", "broader_than", "narrower_than", "related_to", "supersedes")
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
ACCESS_BY_RETRIEVED = {"fetched": "FULL_SOURCE_VERIFIED", "search_excerpt": "SEARCH_EXCERPT_ONLY", "metadata_only": "UNVERIFIED"}
OVERLAP_REVIEW_THRESHOLD = 0.05
CATEGORY_MAPPING = {
    "NAR": "VIS",
    "ACT": "CHR",
    "MOG": "GFX",
}
PM_ALLOCATION = {
    "CAM": 6, "FRM": 3, "ANG": 2, "LGT": 5, "CMP": 4, "OPT": 3, "CLR": 3, "TIM": 5, "OFX": 4,
    "EDT": 5, "ATM": 3, "GEN": 3, "VIR": 3, "SND": 4, "NAR": 5, "ACT": 4, "PRD": 4, "MOG": 4,
}
PACK_PREFIX = "MELIES-PB-002G"
REBUILD_ENV = "MELIES_PB002G_REBUILD"
FINAL_PACK = f"{PACK_PREFIX}-EXPANDED-KNOWLEDGE-REVIEW-PACK.zip"
LEGAL_CAVEAT = "A text-similarity check is a signal for human review. It is not legal certainty and it is not an originality finding."
APPROVALS_ZERO = {
    "technically_approved": 0,
    "rights_approved": 0,
    "publication_eligible": 0,
    "locally_exported": 0,
    "remotely_published": 0,
}


def private_dir(root: Path) -> Path:
    return root / "build" / "private" / "original" / "pb002g"


def candidates_path(root: Path) -> Path:
    return private_dir(root) / "general-candidates-70.json"


def load_candidate_document(root: Path) -> dict[str, Any] | None:
    path = candidates_path(root)
    return load_json(path) if path.exists() else None


def load_candidates(root: Path) -> list[dict[str, Any]]:
    """The new records, or an empty list when the gitignored catalog is absent."""
    document = load_candidate_document(root)
    return list(document["records"]) if document else []


def _revision_number(path: Path) -> int:
    suffix = path.stem.rsplit("-v", 1)
    return int(suffix[1]) if len(suffix) == 2 and suffix[1].isdigit() else 1


def existing_action_records(root: Path) -> list[dict[str, Any]]:
    """The newest action revision only. Older revision files are history and must not override it."""
    paths = list((root / "build" / "private" / "original").glob("action-candidates*.json"))
    if not paths:
        return []
    payload = load_json(max(paths, key=_revision_number))
    rows = {row["id"]: row for row in (payload["records"] if isinstance(payload, dict) else payload)}
    return [rows[key] for key in sorted(rows)]


def existing_records(root: Path) -> list[dict[str, Any]]:
    return pilot_records() + existing_action_records(root)


def _names(record: dict[str, Any]) -> list[str]:
    values = [record.get("name_en"), record.get("name_zh_tw")]
    values += list(record.get("aliases") or []) + list(record.get("former_names") or [])
    return [str(item) for item in values if item]


def uniqueness_findings(new: list[dict[str, Any]], existing: list[dict[str, Any]]) -> dict[str, Any]:
    new_ids = [str(item["id"]) for item in new]
    old_ids = {str(item["id"]) for item in existing}
    top: dict[str, int] = {}
    for item in existing:
        namespace = str(item["id"])[4:7]
        if str(item["id"]).startswith("MCO-") and namespace != "ACN":
            top[namespace] = max(top.get(namespace, 0), int(str(item["id"])[-4:]))
    owners: dict[str, set[str]] = {}
    for item in existing + new:
        for name in _names(item):
            owners.setdefault(normalize(name), set()).add(str(item["id"]))
    collisions = sorted(
        sorted(ids)
        for key, ids in owners.items()
        if key and len(ids) > 1 and any(identifier in new_ids for identifier in ids)
    )
    below_floor = [
        str(item["id"])
        for item in new
        if int(str(item["id"])[-4:]) <= top.get(str(item["id"])[4:7], 0)
    ]
    wrong_category = [str(item["id"]) for item in new if str(item["id"])[4:7] != item["category_id"]]
    return {
        "acn_ids_allocated": sorted(item for item in new_ids if item.startswith("MCO-ACN-")),
        "duplicate_new_ids": sorted(item for item, count in Counter(new_ids).items() if count > 1),
        "id_collisions_with_existing": sorted(set(new_ids) & old_ids),
        "id_category_mismatch": wrong_category,
        "id_not_after_existing_maximum": sorted(below_floor),
        "name_or_alias_collisions": collisions,
    }


def relation_findings(new: list[dict[str, Any]], known_ids: set[str]) -> dict[str, Any]:
    bad_vocabulary: list[str] = []
    bad_targets: list[str] = []
    missing_conditions: list[str] = []
    not_proposals: list[str] = []
    alias_of_uses: list[str] = []
    for record in new:
        rid = str(record["id"])
        for item in record.get("semantic_relations") or []:
            if item.get("relation") not in RELATION_VOCABULARY:
                bad_vocabulary.append(f"{rid}:{item.get('relation')}")
            if item.get("relation") == "alias_of":
                alias_of_uses.append(rid)
            target = str(item.get("id"))
            if target not in known_ids or target == rid or target.startswith("MCO-ACN-"):
                bad_targets.append(f"{rid}->{target}")
        for field in ("compatible_technique_candidates", "conflicting_technique_candidates"):
            for item in record.get(field) or []:
                target = str(item.get("id"))
                if target not in known_ids or target == rid or target.startswith("MCO-ACN-"):
                    bad_targets.append(f"{rid}->{target}")
                if len(str(item.get("condition") or "")) < 15:
                    missing_conditions.append(f"{rid}->{target}")
                if item.get("status") != "proposal":
                    not_proposals.append(f"{rid}->{target}")
    return {
        "alias_of_uses": sorted(alias_of_uses),
        "bad_relation_vocabulary": sorted(bad_vocabulary),
        "invalid_targets": sorted(bad_targets),
        "missing_conditions": sorted(missing_conditions),
        "not_marked_proposal": sorted(not_proposals),
    }


def evidence_findings(new: list[dict[str, Any]], sources: dict[str, dict[str, Any]]) -> dict[str, Any]:
    unresolved: list[str] = []
    level_mismatch: list[str] = []
    fetched_claim_on_weaker_source: list[str] = []
    for record in new:
        for item in record.get("claim_citations") or []:
            evidence_id = item.get("evidence_id")
            label = f"{item.get('claim_id')}:{evidence_id}"
            if not evidence_id:
                if not item.get("heuristic"):
                    unresolved.append(label)
                continue
            source = sources.get(str(evidence_id))
            if source is None:
                unresolved.append(label)
                continue
            expected = ACCESS_BY_RETRIEVED.get(str(source.get("retrieved")), "UNVERIFIED")
            if item.get("access_level") != expected:
                level_mismatch.append(label)
            if item.get("access_level") == "FULL_SOURCE_VERIFIED" and expected != "FULL_SOURCE_VERIFIED":
                fetched_claim_on_weaker_source.append(label)
    return {
        "access_level_mismatch": sorted(level_mismatch),
        "fetched_claim_on_non_fetched_source": sorted(fetched_claim_on_weaker_source),
        "unresolved_evidence": sorted(unresolved),
    }


def claim_register(new: list[dict[str, Any]], sources: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for record in new:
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
                    "source_locally_cached": source.get("locally_cached") if source else None,
                    "source_retrieved": source.get("retrieved") if source else None,
                    "source_title": source.get("title") if source else None,
                    "source_url": source.get("url") if source else None,
                    "support_screen": item.get("support_screen"),
                    "supports_field": item.get("supports_field"),
                }
            )
    return rows


def cache_shingles(root: Path) -> dict[str, set[tuple[str, ...]]]:
    folder = root / "build" / "private" / "research-cache"
    if not folder.exists():
        return {}
    return {path.stem: shingles(path.read_text(encoding="utf-8")) for path in sorted(folder.glob("*.txt"))}


def _blob(record: dict[str, Any]) -> str:
    parts = [str(record.get("definition_en") or ""), str(record.get("prompt_en") or "")]
    for field in ("technical_principles", "visual_characteristics", "auditory_characteristics", "cinematic_applications", "failure_modes"):
        parts.extend(str(item) for item in record.get(field) or [])
    return strip_shared(" ".join(parts))


def text_overlap(record: dict[str, Any], cache: dict[str, set[tuple[str, ...]]]) -> dict[str, Any]:
    own = shingles(_blob(record))
    best_id: str | None = None
    best = 0.0
    if own:
        for source_id, other in cache.items():
            ratio = len(own & other) / len(own)
            if ratio > best:
                best_id, best = source_id, ratio
    return {
        "advisory_only": True,
        "caveat": LEGAL_CAVEAT,
        "compared_source_count": len(cache),
        "max_shingle_ratio": round(best, 4),
        "max_source": best_id,
        "shingle_words": 5,
        "uncached_sources_not_compared": True,
    }


def _levels(record: dict[str, Any]) -> list[str]:
    return [str(item["access_level"]) for item in record.get("claim_citations") or [] if not item.get("heuristic")]


def rights_row(record: dict[str, Any], sources: dict[str, dict[str, Any]], overlap: dict[str, Any], contained: list[str]) -> dict[str, Any]:
    evidence = []
    concerns: list[str] = []
    for evidence_id in record.get("research_evidence") or []:
        source = sources.get(evidence_id) or {}
        license_name = str(source.get("license") or "")
        evidence.append(
            {
                "id": evidence_id,
                "license_as_registered": source.get("license"),
                "locally_cached": source.get("locally_cached"),
                "retrieved": source.get("retrieved"),
            }
        )
        if "by_sa" in license_name or "nc_sa" in license_name:
            concerns.append(f"Source {evidence_id} states a share-alike license. No wording is reproduced; the owner decides whether any derived expression exists.")
        elif "by_nc" in license_name:
            concerns.append(f"Source {evidence_id} states a non-commercial license. No wording is reproduced.")
    concerns.append("Every cited source is citation-only for this project. No source wording may be reused.")
    concerns.append("Agent-drafted text. Legal authorship of owner-directed AI drafting is unresolved and is not treated as established.")
    concerns.append("No local model test supports any prompt wording.")
    if overlap["max_shingle_ratio"] >= OVERLAP_REVIEW_THRESHOLD:
        concerns.append("Advisory text similarity to a cached source is at or above the review threshold.")
    if contained:
        concerns.append("A long exact fragment from a private source row is contained in the text.")
    classification = str(record.get("term_classification") or "")
    if classification.startswith("ESTABLISHED"):
        concerns.append("The name is an established term. The project does not claim to have invented it.")
    if classification in {"PROJECT_DEFINED_CREATIVE_METHOD", "COMPOSITE_WORKFLOW", "AI_GENERATION_HEURISTIC"}:
        concerns.append("Project-defined or composite method. Components are primarily L2 until independently supported.")
    uncached = sum(1 for item in evidence if item["retrieved"] == "fetched" and item["locally_cached"] is False)
    if uncached:
        concerns.append(f"{uncached} fetched source(s) were read through a web-fetch tool and are not cached, so they are absent from the text-overlap comparison.")
    return {
        "asset_id": record["id"],
        "asset_type": "general_technique_candidate",
        "authorship": {
            "agent_assistance": "Text drafted by an AI coding agent and sub-agents after reading fetched pages.",
            "conclusive_legal_authorship": False,
            "drafted_by": "cursor_agent",
            "human_contributions": [
                "Project owner directed the work item and scope (decision D13).",
                "Project owner decisions D05, D07 and D11 apply to rights, classification and source handling.",
            ],
            "owner": "Eliyah Oren",
            "statement": "Owner-directed AI drafting. This record does not claim that legal authorship or copyright ownership is settled.",
            "year": 2026,
        },
        "content_sha256": content_sha256(record),
        "current_publication_status": "withheld",
        "current_rights_status": "pending_review",
        "independent_research_process": {
            "claims": len(record.get("claim_citations") or []),
            "distinct_sources": len(evidence),
            "method": "pages fetched and read; claims paraphrased; overlap diagnosed against cached text",
        },
        "legal_certainty": False,
        "proposed_license": "CC-BY-4.0",
        "proposed_license_condition": "Only for rights the project is entitled to license, and effective only after the project owner approves this record or component.",
        "remediation": [
            "Owner records an individual rights decision with evidence, or requests changes.",
            "Rewrite any passage the owner flags in independent wording, then recompute the hash.",
        ],
        "source_evidence": evidence,
        "third_party_expressive_overlap": {
            "exact_fragment_containment_ids": contained,
            "text_similarity": overlap,
        },
        "unresolved_concerns": concerns,
    }


def owner_queue(record: dict[str, Any], levels: list[str], failures: list[str]) -> str:
    classification = str(record.get("term_classification") or "")
    if failures:
        return "CORRECT_TECHNICAL_CLAIM"
    if classification == "ALIAS_OR_VARIANT":
        return "OWNER_DECIDE_KEEP_OR_MERGE"
    if classification in {"PROJECT_DEFINED_CREATIVE_METHOD", "AI_GENERATION_HEURISTIC", "COMPOSITE_WORKFLOW"}:
        return "L2_PRIMARY_REVIEW"
    if "FULL_SOURCE_VERIFIED" not in levels:
        return "RESEARCH_MORE"
    return "L1_AND_L2_REVIEW"


def technical_row(root: Path, record: dict[str, Any], sources: dict[str, dict[str, Any]], private_rows: list[dict[str, Any]]) -> dict[str, Any]:
    levels = _levels(record)
    contained = containment_ids(record, private_rows)
    failures = integrity_failures(record, sources, contained)
    schema_ok = not schema_errors(root, [_schema_view(record)])
    score = quality_score(record, levels, False, schema_ok, failures)
    fetched_sources = {
        str(item["evidence_id"])
        for item in record.get("claim_citations") or []
        if item.get("evidence_id") and item.get("access_level") == "FULL_SOURCE_VERIFIED"
    }
    encyclopedia_only = bool(fetched_sources) and all(item.startswith("WIKI-") for item in fetched_sources)
    notes: list[str] = []
    if len(fetched_sources) < 3:
        notes.append("Fewer than three distinct fully read sources support the established claims.")
    if encyclopedia_only:
        notes.append("All fully read sources are encyclopedia pages. A stronger source is recommended before L1 review.")
    if any(item == "SEARCH_EXCERPT_ONLY" for item in levels):
        notes.append("At least one cited source was seen only as a search excerpt.")
    notes.append("No L3 model evidence exists. This does not block a reviewed L1 component.")
    notes.append("The L2 wording is heuristic until tested.")
    return {
        "owner_queue": owner_queue(record, levels, failures),
        "recommendation": score["quality_band"],
        "recommendation_is_not_approval": True,
        "record_id": record["id"],
        "schema_ok": schema_ok,
        "score_total": score["total"],
        "technical_notes": notes,
        "technical_review_status": "pending_review",
    }


def _schema_view(record: dict[str, Any]) -> dict[str, Any]:
    """The tracked schema predates the fields added for PB-002G; validate the shared fields only."""
    extra = {"prompt_caveat", "technical_metadata", "auditory_characteristics"}
    return {key: value for key, value in record.items() if key not in extra}


def stable_id_register(new: list[dict[str, Any]], existing: list[dict[str, Any]], batch_of: dict[str, int], backlog: list[dict[str, Any]]) -> dict[str, Any]:
    old_ids = {str(item["id"]) for item in existing}
    incoming = Counter(str(rel["id"]) for item in new for rel in item.get("semantic_relations") or [])
    rows = []
    for item in new:
        rows.append(
            {
                "batch": batch_of.get(str(item["id"])),
                "category_id": item["category_id"],
                "id": item["id"],
                "incoming_semantic_relations": incoming.get(str(item["id"]), 0),
                "name_en": item["name_en"],
                "outgoing_semantic_relations": [
                    {"relation": rel["relation"], "to": rel["id"]} for rel in item.get("semantic_relations") or []
                ],
                "term_classification": item["term_classification"],
            }
        )
    names = {normalize(name): str(item["id"]) for item in new for name in _names(item)}
    reconciliation = []
    for entry in backlog:
        topic = normalize(str(entry.get("proposed_topic") or ""))
        matched = names.get(topic)
        reconciliation.append(
            {
                "backlog_proposed_id": entry.get("proposed_id"),
                "backlog_proposed_id_collided_with_existing": entry.get("proposed_id") in old_ids,
                "backlog_topic": entry.get("proposed_topic"),
                "matched_new_id": matched,
            }
        )
    return {
        "backlog_reconciliation": reconciliation,
        "backlog_topics_matched": sum(1 for item in reconciliation if item["matched_new_id"]),
        "backlog_topics_total": len(reconciliation),
        "records": rows,
        "stable_id_policy": "ids continue after the highest existing number per category; no existing id is reused",
    }


def _definition_tokens(record: dict[str, Any]) -> set[str]:
    words = normalize(str(record.get("definition_en") or "")).split()
    return {word for word in words if len(word) > 3}


def semantic_dedup_report(new: list[dict[str, Any]], pool: list[dict[str, Any]], threshold: float = 0.14) -> dict[str, Any]:
    """Definition-token Jaccard between each new record and every other record, with the declared relation."""
    tokens = {str(item["id"]): _definition_tokens(item) for item in pool + new}
    declared: dict[tuple[str, str], str] = {}
    for item in new:
        for rel in item.get("semantic_relations") or []:
            declared[(str(item["id"]), str(rel["id"]))] = str(rel["relation"])
    pairs = []
    seen: set[tuple[str, str]] = set()
    for item in new:
        left = str(item["id"])
        for other in pool + new:
            right = str(other["id"])
            if left == right or (right, left) in seen:
                continue
            union = tokens[left] | tokens[right]
            score = len(tokens[left] & tokens[right]) / len(union) if union else 0.0
            if score >= threshold:
                seen.add((left, right))
                relation = declared.get((left, right)) or declared.get((right, left))
                pairs.append({"declared_relation": relation, "jaccard": round(score, 3), "pair": [left, right]})
    pairs.sort(key=lambda row: (-row["jaccard"], row["pair"]))
    return {
        "method": "definition token Jaccard (words longer than three letters); a screen for human review, not a verdict",
        "pairs_at_or_above_threshold": pairs,
        "pairs_without_declared_relation": [row["pair"] for row in pairs if not row["declared_relation"]],
        "threshold": threshold,
    }


def fetch_log_summary(root: Path) -> dict[str, Any]:
    path = private_dir(root) / "fetch-log.jsonl"
    if not path.exists():
        return {"available": False}
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    ok = [row for row in rows if row.get("status") == "ok"]
    failed = [row for row in rows if row.get("status") != "ok"]
    return {
        "attempts": len(rows),
        "failed_attempts": len(failed),
        "failed_urls": sorted({str(row.get("url")) for row in failed}),
        "ok_by_method": dict(sorted(Counter(str(row.get("fetched_via")) for row in ok).items())),
        "note": "Failed fetches are listed for transparency; a failed fetch is never cited as fetched.",
    }


def category_counts(new: list[dict[str, Any]]) -> dict[str, int]:
    counts = {item["category_id"]: 0 for item in ORIGINAL_CATEGORIES}
    for item in new:
        counts[item["category_id"]] += 1
    return counts


def allocation_report(new: list[dict[str, Any]]) -> list[dict[str, Any]]:
    actual = category_counts(new)
    rows = []
    for code, planned in PM_ALLOCATION.items():
        real = CATEGORY_MAPPING.get(code, code)
        rows.append(
            {
                "actual": actual[real],
                "mapped_category_id": real,
                "pm_code": code,
                "pm_suggested": planned,
            }
        )
    return rows


def coverage_matrix(root: Path, new: list[dict[str, Any]]) -> dict[str, Any]:
    rows = _private_rows(root)
    matrix_path = root / "build" / "review" / "pb002c" / "coverage-matrix.json"
    matrix = load_json(matrix_path) if matrix_path.exists() else {"source_rows": [], "extensions_and_links": []}
    pilots = pilot_records()
    actions = existing_action_records(root)
    baseline_actions = [item for item in actions if int(str(item["id"])[-4:]) <= 30]
    track_a_additions = [item for item in actions if int(str(item["id"])[-4:]) > 30]
    new_names = {normalize(name) for item in new for name in _names(item) if name.isascii()}
    exact = sorted({str(row.get("id")) for row in rows if normalize(str(row.get("name_en") or "")) in new_names})
    registry_path = root / "styles" / "registry.json"
    style_ids = {item["id"] for item in load_json(registry_path)["styles"]} if registry_path.exists() else set()
    profile_path = root / "build" / "private" / "original" / "style-profiles-v2.json"
    if profile_path.exists():
        style_ids |= {item["id"] for item in load_json(profile_path)["styles"]}
    source_counts = Counter(str(item.get("disposition")) for item in matrix["source_rows"])
    extension_counts = Counter(str(item.get("disposition")) for item in matrix["extensions_and_links"])
    classes = Counter(str(item["term_classification"]) for item in new)
    return {
        "aliases_as_candidates_in_extension_links": extension_counts.get("ALIAS_CANDIDATE", 0),
        "approvals": dict(APPROVALS_ZERO),
        "composite_workflows_new_candidates": classes.get("COMPOSITE_WORKFLOW", 0),
        "composite_workflows_source_rows": source_counts.get("COMPOSITE_TECHNIQUE", 0),
        "declared_entries": 424,
        "declared_entries_note": "heading sum, not a unique-technique count",
        "existing_action_records": len(baseline_actions),
        "existing_general_records": len(pilots),
        "extension_candidates": 75,
        "independent_concepts_general_total": len(pilots) + len(new),
        "new_general_candidates": len(new),
        "observed_source_rows": len(rows) or 386,
        "research_candidates_source_rows_unresolved": source_counts.get("RESEARCH_REQUIRED", 0),
        "semantic_identity_additions_track_a": len(track_a_additions),
        "semantic_identity_additions_note": "observed in private action files at build time; owned and finalised by Track A (PB-002F)",
        "source_rows_dispositions_pb002c": dict(sorted(source_counts.items())),
        "source_rows_with_an_exact_name_match_to_a_new_candidate": exact,
        "style_identities": len(style_ids),
        "unresolved_discrepancy_declared_minus_observed": 38,
        "variant_candidates_in_extension_links": extension_counts.get("VARIANT_CANDIDATE", 0),
    }


def _text(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n"


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def write_zip(path: Path, members: dict[str, str], replace: bool = False) -> str:
    """Deterministic zip: sorted names, fixed timestamps. An existing package is never overwritten silently."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    with zipfile.ZipFile(temporary, "w") as archive:
        for name in sorted(members):
            info = zipfile.ZipInfo(name, date_time=(2026, 12, 9, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, members[name])
    new_bytes = temporary.read_bytes()
    temporary.unlink()
    if path.exists() and path.read_bytes() != new_bytes and not replace:
        raise FileExistsError(f"{path.name} already exists with different content; a package is never overwritten silently")
    if not path.exists() or path.read_bytes() != new_bytes:
        path.write_bytes(new_bytes)
    return hashlib.sha256(new_bytes).hexdigest()


def _sealed(members: dict[str, str]) -> dict[str, str]:
    sealed = dict(members)
    sealed["SHA256SUMS.txt"] = "".join(f"{_sha(sealed[name])}  {name}\n" for name in sorted(sealed))
    return sealed


def _readme(title: str, count: int, extra: list[str]) -> str:
    lines = [
        f"# {title}",
        "",
        "Private review material. It contains pending candidate bodies and no approval events.",
        "Diagnostics, scores and recommendations are not approvals. License stays null. Publication stays withheld.",
        f"Records in this package: {count}.",
        "No third-party source text is included. Claims are paraphrases with source ids.",
        "",
        *extra,
        "",
    ]
    return "\n".join(lines)


def _source_extract(ids: set[str], sources: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    keys = ("id", "fetched_via", "license", "locally_cached", "publisher", "retrieved", "title", "url")
    return [{key: sources[item].get(key) for key in keys if key in sources[item]} for item in sorted(ids) if item in sources]


def _load_backlog(root: Path) -> list[dict[str, Any]]:
    path = root / "build" / "review" / "pb002c" / "next-70-research-backlog.json"
    return list(load_json(path)["records"]) if path.exists() else []


def frozen_summary(root: Path) -> dict[str, Any] | None:
    """The sealed PB-002G packages are history. Once their hash list exists they are never rebuilt."""
    sums = root / "build" / "review" / f"{PACK_PREFIX}-PACKS.sha256"
    if os.environ.get(REBUILD_ENV) == "1" or not sums.exists():
        return None
    summary_path = private_dir(root) / "build-summary.json"
    summary = load_json(summary_path) if summary_path.exists() else {}
    summary["frozen"] = True
    summary["packs_sha256"] = sums.read_text(encoding="utf-8")
    return summary


def build_pb002g(root: Path, replace: bool = False) -> dict[str, Any]:
    frozen = frozen_summary(root)
    if frozen is not None:
        return frozen
    document = load_candidate_document(root)
    if not document:
        return {"available": False, "verdict": "BLOCKED", "reason": "private candidate catalog is missing"}
    new: list[dict[str, Any]] = document["records"]
    batch_of: dict[str, int] = {key: int(value) for key, value in document["batch_of"].items()}
    sources = _sources(root)
    existing = existing_records(root)
    known_ids = {str(item["id"]) for item in existing} | {str(item["id"]) for item in new}
    private_rows = _private_rows(root)
    cache = cache_shingles(root)

    hashes = {str(item["id"]): content_sha256(item) for item in new}
    rights = [rights_row(item, sources, text_overlap(item, cache), containment_ids(item, private_rows)) for item in new]
    rights_ids = {row["asset_id"] for row in rights}
    technical = [technical_row(root, item, sources, private_rows) for item in new]
    claims = claim_register(new, sources)
    audit = audit_records(new, set(sources), known_ids, rights_ids)
    uniqueness = uniqueness_findings(new, existing)
    relations = relation_findings(new, known_ids)
    evidence = evidence_findings(new, sources)
    register = stable_id_register(new, existing, batch_of, _load_backlog(root))
    matrix = coverage_matrix(root, new)
    dedup = semantic_dedup_report(new, pilot_records())

    claim_kinds = Counter(str(row["claim_kind"]) for row in claims)
    claim_levels = Counter(str(row["access_level"]) for row in claims)
    cited = {str(row["evidence_id"]) for row in claims if row["evidence_id"]}
    ids_by_category: dict[str, list[str]] = {}
    for item in new:
        ids_by_category.setdefault(item["category_id"], []).append(str(item["id"]))
    source_levels = Counter(str(sources[item].get("retrieved")) for item in cited if item in sources)
    uncached = sorted(item for item in cited if sources.get(item, {}).get("locally_cached") is False)
    overlap_values = [row["third_party_expressive_overlap"]["text_similarity"]["max_shingle_ratio"] for row in rights]
    summary: dict[str, Any] = {
        "access_levels_of_claims": dict(sorted(claim_levels.items())),
        "advisory_overlap_flagged": sum(1 for value in overlap_values if value >= OVERLAP_REVIEW_THRESHOLD),
        "advisory_overlap_max": max(overlap_values) if overlap_values else 0.0,
        "allocation": allocation_report(new),
        "approval_events_recorded": 0,
        "audit_counts": audit["counts"],
        "batch_sizes": {str(batch): sum(1 for value in batch_of.values() if value == batch) for batch in BATCHES},
        "category_counts": category_counts(new),
        "claim_count": len(claims),
        "claims_by_kind": dict(sorted(claim_kinds.items())),
        "cited_source_count": len(cited),
        "coverage_matrix": matrix,
        "evidence_findings": {key: len(value) for key, value in evidence.items()},
        "identical_field_group_count": sum(len(group) for group in identical_field_groups(new).values()),
        "ids_by_category": {key: sorted(value) for key, value in sorted(ids_by_category.items())},
        "new_candidates": len(new),
        "relation_findings": {key: len(value) for key, value in relations.items()},
        "rights_records": len(rights),
        "semantic_dedup_pairs_flagged": len(dedup["pairs_at_or_above_threshold"]),
        "semantic_dedup_pairs_without_declared_relation": len(dedup["pairs_without_declared_relation"]),
        "source_retrieval_levels_of_cited_sources": dict(sorted(source_levels.items())),
        "sources_read_without_local_cache": uncached,
        "term_classification": dict(sorted(Counter(str(item["term_classification"]) for item in new).items())),
        "technical_bands": dict(sorted(Counter(row["recommendation"] for row in technical).items())),
        "technical_owner_queues": dict(sorted(Counter(row["owner_queue"] for row in technical).items())),
        "uniqueness_findings": {key: len(value) for key, value in uniqueness.items()},
    }

    private = {
        "claims": {"claim_count": len(claims), "claims": claims},
        "rights": {"records": rights},
        "technical": {"recommendations_are_not_approvals": True, "rows": technical},
        "register": register,
        "matrix": matrix,
        "audit": {"counts": audit["counts"], "diagnostic_only": True, "findings": audit["findings"]},
    }
    out = private_dir(root)
    for name, payload in (
        ("claim-evidence-register.json", private["claims"]),
        ("individual-rights-review.json", private["rights"]),
        ("technical-recommendations.json", private["technical"]),
        ("stable-id-and-relationship-register.json", private["register"]),
        ("coverage-matrix.json", private["matrix"]),
        ("content-quality-diagnostics.json", private["audit"]),
        ("record-content-hashes.json", hashes),
    ):
        dump_json(out / name, payload)

    review = root / "build" / "review"
    batch_hashes: dict[str, str] = {}
    batch_summaries: dict[str, dict[str, Any]] = {}
    for batch in BATCHES:
        ids = sorted(key for key, value in batch_of.items() if value == batch)
        records = [item for item in new if item["id"] in ids]
        batch_claims = [row for row in claims if row["record_id"] in ids]
        batch_audit = audit_records(records, set(sources), known_ids, rights_ids)
        batch_summary = {
            "approval_events_recorded": 0,
            "audit_counts": batch_audit["counts"],
            "batch": batch,
            "categories": dict(sorted(Counter(item["category_id"] for item in records).items())),
            "claim_count": len(batch_claims),
            "claims_by_access_level": dict(sorted(Counter(str(row["access_level"]) for row in batch_claims).items())),
            "ids": ids,
            "publication_eligible": 0,
            "record_count": len(records),
        }
        batch_summaries[str(batch)] = batch_summary
        evidence_ids = {str(row["evidence_id"]) for row in batch_claims if row["evidence_id"]}
        members = {
            "audit/content-quality-diagnostics.json": _text({"counts": batch_audit["counts"], "diagnostic_only": True, "findings": batch_audit["findings"]}),
            "batch-summary.json": _text(batch_summary),
            "candidates/candidates.json": _text({"records": records}),
            "evidence/claim-evidence-register.json": _text({"claim_count": len(batch_claims), "claims": batch_claims}),
            "evidence/source-registry-extract.json": _text(_source_extract(evidence_ids, sources)),
            "hashes/record-content-hashes.json": _text({key: hashes[key] for key in ids}),
            "relations/stable-id-and-relationships.json": _text({"records": [row for row in register["records"] if row["id"] in ids]}),
            "review/individual-rights-review.json": _text({"records": [row for row in rights if row["asset_id"] in ids]}),
            "review/technical-recommendations.json": _text({"recommendations_are_not_approvals": True, "rows": [row for row in technical if row["record_id"] in ids]}),
        }
        members["README.md"] = _readme(f"MELIES PB-002G batch {batch} review package", len(records), [f"Batch {batch} ids: {', '.join(ids)}"])
        name = f"{PACK_PREFIX}-BATCH-{batch}-REVIEW-PACK.zip"
        batch_hashes[name] = write_zip(review / name, _sealed(members), replace)

    dump_json(out / "semantic-deduplication.json", dedup)
    remediation_path = out / "remediation-log.json"
    final_members = {
        "review/semantic-deduplication.json": _text(dedup),
        "review/remediation-log.json": remediation_path.read_text(encoding="utf-8") if remediation_path.exists() else _text({}),
        "evidence/source-fetch-log-summary.json": _text(fetch_log_summary(root)),
        "README.md": _readme("MELIES PB-002G expanded knowledge review package", len(new), ["Contains the complete 70-candidate catalog, the claim-level evidence register, individual rights review, technical recommendations, the stable-id and relationship register, the coverage matrix and seven batch summaries."]),
        "catalog/general-candidates-70.json": _text({"records": new}),
        "coverage/coverage-matrix.json": _text(matrix),
        "evidence/claim-evidence-register.json": _text(private["claims"]),
        "evidence/source-registry-extract.json": _text(_source_extract(cited, sources)),
        "hashes/record-content-hashes.json": _text(hashes),
        "review/content-quality-diagnostics.json": _text(private["audit"]),
        "review/individual-rights-review.json": _text(private["rights"]),
        "review/stable-id-and-relationship-register.json": _text(register),
        "review/technical-recommendations.json": _text(private["technical"]),
    }
    for batch, batch_summary in batch_summaries.items():
        final_members[f"batches/batch-{batch}-summary.json"] = _text(batch_summary)
    final_digest = write_zip(review / FINAL_PACK, _sealed(final_members), replace)
    pack_lines = "".join(f"{value}  {key}\n" for key, value in sorted(batch_hashes.items())) + f"{final_digest}  {FINAL_PACK}\n"
    dump_text(review / f"{PACK_PREFIX}-PACKS.sha256", pack_lines)

    clean = all(
        summary["audit_counts"][key] == 0
        for key in (
            "unresolved_evidence", "identical_field_groups", "name_substitution_prompts", "missing_technique_specific_content",
            "semantic_field_errors", "unsupported_factual_claims", "invalid_technique_references", "unnecessary_duplicates",
            "unverified_model_claims", "missing_individual_rights_review",
        )
    )
    integrity = (
        not any(uniqueness[key] for key in uniqueness)
        and not any(relations[key] for key in ("bad_relation_vocabulary", "invalid_targets", "missing_conditions", "not_marked_proposal"))
        and not any(evidence.values())
    )
    verdict = "KNOWLEDGE_EXPANSION_LOCAL_PASS" if clean and integrity and len(new) == EXPECTED_NEW else "PARTIAL_IMPLEMENTATION_PASS"
    summary["verdict"] = verdict
    summary["batch_pack_sha256"] = dict(sorted(batch_hashes.items()))
    summary["final_pack_sha256"] = final_digest
    summary["final_pack"] = FINAL_PACK
    dump_json(out / "build-summary.json", summary)
    write_public_reports(root, summary)
    return summary


def write_public_reports(root: Path, summary: dict[str, Any]) -> None:
    """Counts, ids and statuses only. No definitions, prompts or claim text."""
    matrix = summary["coverage_matrix"]
    expansion = {
        "allocation": summary["allocation"],
        "approval_events_recorded": 0,
        "approvals": dict(APPROVALS_ZERO),
        "batch_sizes": summary["batch_sizes"],
        "category_counts": summary["category_counts"],
        "category_mapping_note": "PM codes NAR, ACT and MOG map to the real categories VIS, CHR and GFX; ACN is owned by Track A and receives no PB-002G ids",
        "existing_general_records": matrix["existing_general_records"],
        "general_candidate_total": matrix["independent_concepts_general_total"],
        "new_candidate_count": summary["new_candidates"],
        "new_candidate_ids_by_category": summary.get("ids_by_category", {}),
        "publication_status": "withheld",
        "rights_status": "pending_review",
        "semantic_deduplication": {
            "pairs_flagged_at_jaccard_0_14": summary["semantic_dedup_pairs_flagged"],
            "pairs_without_declared_relation": summary["semantic_dedup_pairs_without_declared_relation"],
            "name_or_alias_collisions": summary["uniqueness_findings"]["name_or_alias_collisions"],
        },
        "technical_review_status": "pending_review",
        "term_classification": summary["term_classification"],
        "verdict": summary["verdict"],
    }
    dump_json(root / "reports" / "knowledge-expansion-summary.json", expansion)
    evidence = {
        "access_levels_of_claims": summary["access_levels_of_claims"],
        "claim_count": summary["claim_count"],
        "claims_by_kind": summary["claims_by_kind"],
        "cited_source_count": summary["cited_source_count"],
        "evidence_findings": summary["evidence_findings"],
        "source_retrieval_levels_of_cited_sources": summary["source_retrieval_levels_of_cited_sources"],
        "sources_read_without_local_cache_count": len(summary["sources_read_without_local_cache"]),
    }
    dump_json(root / "reports" / "research-evidence-summary.json", evidence)
    coverage_path = root / "reports" / "knowledge-coverage-summary.json"
    coverage = load_json(coverage_path)
    coverage["pb002g_expansion"] = {
        "aliases_as_candidates_in_extension_links": matrix["aliases_as_candidates_in_extension_links"],
        "approvals": dict(APPROVALS_ZERO),
        "composite_workflows_new_candidates": matrix["composite_workflows_new_candidates"],
        "composite_workflows_source_rows": matrix["composite_workflows_source_rows"],
        "declared_entries": 424,
        "declared_entries_is_not_a_unique_count": True,
        "existing_action_records": matrix["existing_action_records"],
        "existing_general_records": matrix["existing_general_records"],
        "extension_candidates": 75,
        "independent_concepts_general_total": matrix["independent_concepts_general_total"],
        "new_general_candidates": matrix["new_general_candidates"],
        "observed_source_rows": matrix["observed_source_rows"],
        "research_candidates_source_rows_unresolved": matrix["research_candidates_source_rows_unresolved"],
        "semantic_identity_additions_track_a_observed_at_build": matrix["semantic_identity_additions_track_a"],
        "source_rows_with_exact_name_match_to_new_candidate": len(matrix["source_rows_with_an_exact_name_match_to_a_new_candidate"]),
        "style_identities": matrix["style_identities"],
        "variant_candidates_in_extension_links": matrix["variant_candidates_in_extension_links"],
    }
    dump_json(coverage_path, coverage)
    audit = summary["audit_counts"]
    lines = [
        "# PB-002G knowledge quality summary",
        "",
        "Diagnostics only. A clean result is not technical approval, rights clearance or publication permission.",
        "",
        f"- New general candidates: {summary['new_candidates']} (existing general: {matrix['existing_general_records']}, total {matrix['independent_concepts_general_total']}).",
        f"- Claim-level evidence rows: {summary['claim_count']}; cited sources: {summary['cited_source_count']}.",
        f"- Advisory text-overlap maximum (5-word shingles, cached sources only): {summary['advisory_overlap_max']}; records at or above 0.05: {summary['advisory_overlap_flagged']}.",
        "",
        "## Diagnostic counts",
        "",
        *[f"- {key}: {value}" for key, value in sorted(audit.items())],
        "",
        "## Status",
        "",
        "- technical_review_status: pending_review for every record",
        "- rights_status: pending_review for every record",
        "- publication_status: withheld for every record",
        "- approvals recorded: 0",
        "",
    ]
    dump_text(root / "reports" / "knowledge-quality-summary.md", "\n".join(lines))
    acceptance = [
        "# PB-002G acceptance",
        "",
        f"Verdict: {summary['verdict']}.",
        "",
        "This report does not approve technical review, rights or publication.",
        f"New general candidates authored: {summary['new_candidates']} of {EXPECTED_NEW} targeted.",
        f"General candidates in total: {matrix['independent_concepts_general_total']}.",
        f"Claim-level evidence rows: {summary['claim_count']}. Unresolved evidence ids: {summary['evidence_findings']['unresolved_evidence']}.",
        f"Individual rights records: {summary['rights_records']}. Rights approved: 0.",
        "Technically approved: 0. Publication eligible: 0. Locally exported: 0. Remotely published: 0.",
        f"Expanded review package SHA-256: {summary['final_pack_sha256']}.",
        "Diagnostics are not approval. A clean diagnostic result does not show technical correctness or rights clearance.",
        "",
    ]
    dump_text(root / "reports" / "pm-acceptance-pb002g.md", "\n".join(acceptance))

