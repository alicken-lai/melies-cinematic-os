# SPDX-License-Identifier: Apache-2.0
"""Lightweight content-quality diagnostics for candidate records.

These checks find structural weaknesses such as shared boilerplate, unresolved
evidence ids, and name-substitution prompts. They are diagnostics only. A clean
result is not technical approval, rights clearance, or publication permission.
Shared governance language is allowed and is stripped before comparison.
"""

from __future__ import annotations

import json
import re
from collections import defaultdict
from typing import Any, Iterable

REPEAT_FIELDS = (
    "technical_principles",
    "visual_characteristics",
    "cinematic_applications",
    "emotional_intent",
    "negative_constraints",
)
SHARED_PHRASES = (
    "The wording is untested generation guidance, not a measured model result.",
)
MODEL_CLAIM_PATTERNS = (
    re.compile(r"\bnative\s+\d+[- ]second\b", re.I),
    re.compile(r"\bguarantee[sd]?\b", re.I),
    re.compile(r"\bgoogle flow (supports|offers|provides)\b", re.I),
    re.compile(r"\b\d+\s*fps\b", re.I),
    re.compile(r"\bthe model (always|reliably|will)\b", re.I),
)
SELF_REFERENCE_RELATIONS = frozenset({"alias"})
DIAGNOSTICS = (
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


def normalize(text: str) -> str:
    return " ".join(re.findall(r"[a-z0-9\u4e00-\u9fff]+", str(text).casefold()))


def strip_shared(text: str) -> str:
    result = str(text)
    for phrase in SHARED_PHRASES:
        result = result.replace(phrase, " ")
    return result


def shingles(text: str, size: int = 5) -> set[tuple[str, ...]]:
    words = normalize(text).split()
    if len(words) < size:
        return set()
    return {tuple(words[index : index + size]) for index in range(len(words) - size + 1)}


def shingle_overlap(candidate: str, source: str, size: int = 5) -> float:
    """Fraction of candidate word shingles that also occur in the source.

    A text-similarity signal only. It is not a legal or originality finding.
    """
    left = shingles(candidate, size)
    if not left:
        return 0.0
    return len(left & shingles(source, size)) / len(left)


def _field_key(record: dict[str, Any], field: str) -> str:
    return json.dumps(record.get(field), ensure_ascii=False, sort_keys=True)


def identical_field_groups(records: list[dict[str, Any]], fields: Iterable[str] = REPEAT_FIELDS) -> dict[str, list[list[str]]]:
    result: dict[str, list[list[str]]] = {}
    for field in fields:
        groups: dict[str, list[str]] = defaultdict(list)
        for record in records:
            groups[_field_key(record, field)].append(str(record["id"]))
        repeated = sorted(sorted(ids) for ids in groups.values() if len(ids) > 1)
        if repeated:
            result[field] = repeated
    return result


def _masked_prompt(record: dict[str, Any]) -> str:
    text = strip_shared(str(record.get("prompt_en") or ""))
    for key in ("name_en", "name_zh_tw"):
        name = str(record.get(key) or "").strip()
        if name:
            text = re.sub(re.escape(name), "<NAME>", text, flags=re.I)
    return normalize(text)


def name_substitution_prompts(records: list[dict[str, Any]], threshold: float = 0.8) -> list[list[str]]:
    """Prompt pairs that match after the technique name is masked."""
    masked = [(str(record["id"]), set(_masked_prompt(record).split())) for record in records]
    pairs: list[list[str]] = []
    for index, (left_id, left) in enumerate(masked):
        for right_id, right in masked[index + 1 :]:
            if not left or not right:
                continue
            if len(left & right) / len(left | right) >= threshold:
                pairs.append([left_id, right_id])
    return pairs


def unresolved_evidence(record: dict[str, Any], known_evidence: set[str]) -> list[str]:
    ids = [str(item) for item in record.get("research_evidence") or []]
    for citation in record.get("claim_citations") or []:
        evidence_id = citation.get("evidence_id")
        if evidence_id:
            ids.append(str(evidence_id))
    return sorted({item for item in ids if item not in known_evidence})


def invalid_technique_references(record: dict[str, Any], known_ids: set[str]) -> list[str]:
    bad: list[str] = []
    fields = ("compatible_technique_candidates", "conflicting_technique_candidates", "semantic_relations")
    for field in fields:
        for item in record.get(field) or []:
            target = item.get("id") if isinstance(item, dict) else item
            relation = item.get("relation") if isinstance(item, dict) else None
            if target == record.get("id") and relation in SELF_REFERENCE_RELATIONS:
                continue
            if target not in known_ids or target == record.get("id"):
                bad.append(f"{field}:{target}")
    return sorted(set(bad))


def unsupported_claims(record: dict[str, Any]) -> list[str]:
    """Non-heuristic claim entries that cite no evidence id."""
    return sorted(
        str(item.get("claim_id") or "?")
        for item in record.get("claim_citations") or []
        if not item.get("evidence_id") and not item.get("heuristic")
    )


def unverified_model_claims(record: dict[str, Any]) -> list[str]:
    status = str(record.get("model_verification_status") or "")
    text = " ".join(
        [str(record.get("prompt_en") or "")]
        + [str(item) for item in record.get("technical_principles") or []]
        + [str(item) for item in record.get("visual_characteristics") or []]
    )
    hits = [pattern.pattern for pattern in MODEL_CLAIM_PATTERNS if pattern.search(text)]
    if status != "capability_unverified" and record.get("category_id") == "ACN":
        hits.append("model verification status is not capability_unverified")
    return hits


def missing_technique_specific(record: dict[str, Any]) -> list[str]:
    reasons: list[str] = []
    principles = [str(item) for item in record.get("technical_principles") or []]
    if len(principles) < 2:
        reasons.append("fewer than two technical principles")
    definition = normalize(record.get("definition_en") or "")
    if definition and any(normalize(item) in definition for item in principles if len(item) > 30):
        reasons.append("principle only restates the definition")
    name = normalize(record.get("name_en") or "")
    prompt = normalize(strip_shared(str(record.get("prompt_en") or "")))
    if len(prompt.split()) < 20:
        reasons.append("prompt is too short to carry a concrete scene")
    if name and name in prompt and len(prompt.split()) < 30:
        reasons.append("prompt mostly names the technique")
    return reasons


def semantic_field_errors(record: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    intent = record.get("emotional_intent")
    if not isinstance(intent, str):
        errors.append("emotional_intent is not text")
    for item in record.get("visual_characteristics") or []:
        if "do not" in str(item).casefold():
            errors.append("visual characteristic is written as a prohibition")
    seen: dict[str, str] = {}
    for field in ("technical_principles", "visual_characteristics", "cinematic_applications", "negative_constraints", "failure_modes"):
        for item in record.get(field) or []:
            key = normalize(item)
            if key in seen and seen[key] != field:
                errors.append(f"text reused across {seen[key]} and {field}")
            seen.setdefault(key, field)
    return sorted(set(errors))


def unnecessary_duplicates(records: list[dict[str, Any]]) -> list[list[str]]:
    names: dict[str, list[str]] = defaultdict(list)
    for record in records:
        names[normalize(record.get("name_en") or "")].append(str(record["id"]))
    for record in records:
        for alias in record.get("aliases") or []:
            names[normalize(alias)].append(str(record["id"]))
    return sorted(sorted(set(ids)) for ids in names.values() if len(set(ids)) > 1)


def audit_records(
    records: list[dict[str, Any]],
    known_evidence: set[str],
    known_technique_ids: set[str],
    rights_ids: set[str],
) -> dict[str, Any]:
    findings: dict[str, Any] = {name: [] for name in DIAGNOSTICS}
    findings["identical_field_groups"] = identical_field_groups(records)
    findings["name_substitution_prompts"] = name_substitution_prompts(records)
    findings["unnecessary_duplicates"] = unnecessary_duplicates(records)
    for record in records:
        rid = str(record["id"])
        for label, rows in (
            ("unresolved_evidence", unresolved_evidence(record, known_evidence)),
            ("invalid_technique_references", invalid_technique_references(record, known_technique_ids)),
            ("unsupported_factual_claims", unsupported_claims(record)),
            ("unverified_model_claims", unverified_model_claims(record)),
            ("missing_technique_specific_content", missing_technique_specific(record)),
            ("semantic_field_errors", semantic_field_errors(record)),
        ):
            if rows:
                findings[label].append({"id": rid, "items": rows})
        if rid not in rights_ids:
            findings["missing_individual_rights_review"].append(rid)
    counts = {
        name: (sum(len(group) for group in value.values()) if isinstance(value, dict) else len(value))
        for name, value in findings.items()
    }
    return {
        "approval": False,
        "counts": counts,
        "diagnostic_only": True,
        "findings": findings,
        "record_count": len(records),
    }
