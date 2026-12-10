# SPDX-License-Identifier: Apache-2.0
"""PB-002H: full-catalog validation, D16 category reassignment, D17 terminology index, revisions.

Candidate bodies stay under gitignored build/ paths. Public output holds identifiers, short
labels, statuses and counts only. Nothing here approves anything: diagnostics and
recommendations are not review events, and every component status stays pending or withheld.
"""

from __future__ import annotations

import copy
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any

from engine.jsonio import dump_json, load_json
from engine.original_records import CATEGORY_REASSIGNMENTS, ORIGINAL_CATEGORIES, expected_category
from engine.pb002e import FIRST_BATCH
from engine.pb002g import load_candidates
from engine.review_pack import _sources
from engine.review_workflow import component_sha256, content_sha256, stable_record_sha256

try:
    import jsonschema
except ImportError:  # pragma: no cover - CI installs the extra
    jsonschema = None

RECORD_VERSION = "0.3.1-pb002h"
PRIOR_VERSION = "0.3.0-pb002f"
ORDER_DATE = "2026-12-10"
ORDER_EVIDENCE = "Project owner order MELIES-PB-002H Rev.2, dated 2026-12-10"
PILOT_REVISION = "pilot-records-v3.json"
ACTION_REVISION = "action-candidates-v4.json"
PILOT_PRIOR = "pilot-records-v2.json"
ACTION_PRIOR = "action-candidates-v3.json"
STYLE_FILE = "style-profiles-v3.json"
TERMINOLOGY_PATH = Path("knowledge") / "original" / "terminology.json"
RELATION_VOCABULARY = ("alias_of", "variant_of", "specialization_of", "broader_than", "narrower_than", "related_to", "supersedes")
INVERSE_RELATION = {"specialization_of": "broader_than", "broader_than": "specialization_of", "related_to": "related_to"}
CLAIM_KINDS = (
    "ESTABLISHED_PRINCIPLE",
    "ESTABLISHED_TERM",
    "PROJECT_CLARIFICATION",
    "PROJECT_DEFINED",
    "AI_HEURISTIC",
    "UPSTREAM_CLAIM",
    "SOURCE_REPORTED_OBSERVATION",
)
ACCESS_LEVELS = ("FULL_SOURCE_VERIFIED", "SEARCH_EXCERPT_ONLY", "METADATA_ONLY", "UNVERIFIED")
CLAIM_FIELDS = ("claim_id", "claim", "claim_kind", "access_level", "heuristic", "evidence_id")
PENDING_COMPONENT = {"technical_review_status": "pending_review", "rights_status": "pending_review", "publication_status": "withheld"}
FINDING_KEYS = (
    "bilingual_definitions",
    "prompt_fields",
    "auditory_characteristics",
    "claim_fields",
    "evidence_references",
    "semantic_relations",
    "relation_inverse_same_generation",
    "compatibility_lists",
    "maturity_levels",
    "version_history",
    "status_fields",
    "category_assignment",
)
CJK = re.compile(r"[\u4e00-\u9fff]")


# ----------------------------------------------------------------------------- loading
def _base(root: Path) -> Path:
    return root / "build" / "private" / "original"


def _records(path: Path) -> list[dict[str, Any]]:
    payload = load_json(path)
    return list(payload["records"] if isinstance(payload, dict) else payload)


def current_pilots(root: Path) -> list[dict[str, Any]]:
    for name in (PILOT_REVISION, PILOT_PRIOR):
        if (_base(root) / name).exists():
            return _records(_base(root) / name)
    return []


def current_actions(root: Path) -> list[dict[str, Any]]:
    for name in (ACTION_REVISION, ACTION_PRIOR):
        if (_base(root) / name).exists():
            return _records(_base(root) / name)
    return []


def current_styles(root: Path) -> list[dict[str, Any]]:
    path = _base(root) / STYLE_FILE
    return list(load_json(path)["styles"]) if path.exists() else []


def catalog_groups(root: Path) -> dict[str, list[dict[str, Any]]]:
    return {"pilot": current_pilots(root), "action": current_actions(root), "pb002g": load_candidates(root)}


# ----------------------------------------------------------------------------- revisions
def _bump(record: dict[str, Any], change: str, note: str) -> None:
    record["version_history"] = [
        *record.get("version_history", []),
        {"approved": False, "change": change, "date": ORDER_DATE, "note": note, "version": RECORD_VERSION},
    ]
    record["record_version"] = RECORD_VERSION
    record["revision"] = {
        "baseline_version": (record.get("revision") or {}).get("baseline_version"),
        "change": change,
        "revises": PRIOR_VERSION,
        "supersedes_approval": False,
    }


def revise_pilot(record: dict[str, Any]) -> dict[str, Any]:
    """Complete the claim kind on claims that lack one. A sourced claim about the ordinary meaning of a
    term is an established-term claim; an unsourced heuristic claim is an AI heuristic."""
    revised = copy.deepcopy(record)
    missing = [item for item in revised.get("claim_citations") or [] if "claim_kind" not in item]
    if not missing or revised["id"] in FIRST_BATCH:
        return revised
    for item in missing:
        item["claim_kind"] = "AI_HEURISTIC" if item.get("heuristic") else "ESTABLISHED_TERM"
    _bump(
        revised,
        "pb002h_claim_kind_completion",
        f"Claim kind added to {len(missing)} claims that lacked it (policy: every claim carries a claim_kind). Claim texts are unchanged and remain generic; they need restatement before L1 review.",
    )
    return revised


def revise_action(record: dict[str, Any]) -> dict[str, Any]:
    revised = copy.deepcopy(record)
    move = CATEGORY_REASSIGNMENTS.get(revised["id"])
    if not move or revised.get("category_id") == move["to_category_id"]:
        return revised
    revised["category_id"] = move["to_category_id"]
    revised["category_history"] = [
        {
            "date": move["date"],
            "decision": move["decision"],
            "from_category_id": move["from_category_id"],
            "id_unchanged": True,
            "note": "The ID prefix is a historical namespace. The stable ID and the semantic identity are unchanged.",
            "to_category_id": move["to_category_id"],
        }
    ]
    _bump(revised, "pb002h_d16_category_reassignment", "Category reassigned from ACN to CMP under owner decision D16. ID, names and content are unchanged.")
    return revised


def _write_once(path: Path, payload: dict[str, Any]) -> bool:
    """Write a new revision file. An existing file with different content is never overwritten."""
    text = json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    if path.exists():
        if path.read_text(encoding="utf-8") != text:
            raise FileExistsError(f"{path.name} exists with different content; revision files are never overwritten")
        return False
    path.write_text(text, encoding="utf-8", newline="\n")
    return True


def revise_catalog(root: Path) -> dict[str, Any]:
    base = _base(root)
    if not (base / PILOT_PRIOR).exists() or not (base / ACTION_PRIOR).exists():
        return {"available": False}
    pilots = [revise_pilot(item) for item in _records(base / PILOT_PRIOR)]
    actions = [revise_action(item) for item in _records(base / ACTION_PRIOR)]
    wrote_pilots = _write_once(base / PILOT_REVISION, {"record_version": RECORD_VERSION, "records": pilots, "revises": PILOT_PRIOR})
    wrote_actions = _write_once(base / ACTION_REVISION, {"record_version": RECORD_VERSION, "records": actions, "revises": ACTION_PRIOR})
    changed = sorted(item["id"] for item in pilots + actions if item.get("record_version") == RECORD_VERSION)
    return {"available": True, "changed_ids": changed, "written": {"actions": wrote_actions, "pilots": wrote_pilots}}


# ----------------------------------------------------------------------------- validation
def _validator(schema: dict[str, Any]) -> Any:
    if jsonschema is None:
        raise RuntimeError("jsonschema is not installed")
    return jsonschema.Draft202012Validator(schema)


def policy_findings(
    record: dict[str, Any],
    *,
    catalog: dict[str, dict[str, Any]],
    generation_of: dict[str, str],
    sources: dict[str, dict[str, Any]],
) -> dict[str, list[str]]:
    """Checks the schema cannot express. Each list holds short, body-free messages."""
    rid = str(record.get("id"))
    out: dict[str, list[str]] = {key: [] for key in FINDING_KEYS}
    for field in ("name_zh_tw", "definition_zh_tw"):
        value = str(record.get(field) or "")
        if not CJK.search(value) or "\ufffd" in value:
            out["bilingual_definitions"].append(f"{field} lacks Traditional Chinese text")
    zh_principles = record.get("technical_principles_zh_tw")
    if zh_principles is None or len(zh_principles) != len(record.get("technical_principles") or []):
        out["bilingual_definitions"].append("technical_principles_zh_tw does not pair with technical_principles")
    prompt, caveat = str(record.get("prompt_en") or ""), str(record.get("prompt_caveat") or "")
    if not prompt or not caveat:
        out["prompt_fields"].append("prompt_en or prompt_caveat is missing")
    if "untested" in prompt.casefold() or "measured model result" in prompt:
        out["prompt_fields"].append("governance wording inside prompt_en")
    if prompt and prompt == caveat:
        out["prompt_fields"].append("prompt_caveat repeats prompt_en")
    if record.get("category_id") == "SND" and not record.get("auditory_characteristics"):
        out["auditory_characteristics"].append("sound record without auditory_characteristics")
    cited: set[str] = set()
    for item in record.get("claim_citations") or []:
        label = str(item.get("claim_id") or "?")
        missing = [field for field in CLAIM_FIELDS if field not in item]
        if missing:
            out["claim_fields"].append(f"{label} lacks {','.join(missing)}")
        if item.get("claim_kind") is not None and item.get("claim_kind") not in CLAIM_KINDS:
            out["claim_fields"].append(f"{label} has an unknown claim_kind")
        if item.get("access_level") not in ACCESS_LEVELS:
            out["claim_fields"].append(f"{label} has an unknown access_level")
        evidence_id = item.get("evidence_id")
        if evidence_id:
            cited.add(str(evidence_id))
            if str(evidence_id) not in sources:
                out["evidence_references"].append(f"{label} cites an unregistered source {evidence_id}")
        elif not item.get("heuristic"):
            out["evidence_references"].append(f"{label} is not heuristic but cites no source")
    if cited != {str(item) for item in record.get("research_evidence") or []}:
        out["evidence_references"].append("research_evidence differs from the sources cited by claims")
    for item in record.get("semantic_relations") or []:
        target, relation = str(item.get("id")), item.get("relation")
        if relation not in RELATION_VOCABULARY:
            out["semantic_relations"].append(f"relation {relation} is outside the vocabulary")
        if target not in catalog or target == rid:
            out["semantic_relations"].append(f"relation target {target} does not resolve")
        if item.get("status") != "proposal":
            out["semantic_relations"].append(f"relation to {target} is not marked proposal")
        inverse = INVERSE_RELATION.get(str(relation))
        if inverse and target in catalog and generation_of.get(target) == generation_of.get(rid):
            back = {(str(x.get("relation")), str(x.get("id"))) for x in catalog[target].get("semantic_relations") or []}
            if (inverse, rid) not in back:
                out["relation_inverse_same_generation"].append(f"{relation} {target} has no {inverse} back-reference")
    for field in ("compatible_technique_candidates", "conflicting_technique_candidates"):
        for item in record.get(field) or []:
            target = str(item.get("id"))
            if target not in catalog or target == rid:
                out["compatibility_lists"].append(f"{field} target {target} does not resolve")
            if len(str(item.get("condition") or "")) < 15:
                out["compatibility_lists"].append(f"{field} {target} has no condition")
            if item.get("status") != "proposal":
                out["compatibility_lists"].append(f"{field} {target} is not marked proposal")
    components = record.get("knowledge_components") or {}
    for level in ("L1", "L2", "L3"):
        body = components.get(level)
        if not isinstance(body, dict):
            out["maturity_levels"].append(f"{level} component is missing")
            continue
        fields = [str(field) for field in body.get("fields") or []]
        if not fields:
            out["maturity_levels"].append(f"{level} declares no fields")
        absent = [field for field in fields if field != "id" and field not in record and level != "L3"]
        if absent:
            out["maturity_levels"].append(f"{level} lists absent fields {','.join(absent)}")
        if any(body.get(key) != value for key, value in PENDING_COMPONENT.items()):
            out["maturity_levels"].append(f"{level} status is not pending/withheld without an approval event")
    if (components.get("L3") or {}).get("evidence_status") not in (None, "absent"):
        out["maturity_levels"].append("L3 claims evidence that no event records")
    history = record.get("version_history") or []
    if not history or any(not isinstance(item, dict) or not item.get("date") for item in history):
        out["version_history"].append("version history is empty or lacks dates")
    if record.get("license") is not None or record.get("human_review") is not False:
        out["status_fields"].append("license or human_review claims a review that no event records")
    if record.get("rights_status") != "pending_review" or not str(record.get("publication_status") or "").startswith("withheld"):
        out["status_fields"].append("rights or publication status is not pending/withheld")
    if record.get("category_id") != expected_category(rid):
        out["category_assignment"].append(f"category {record.get('category_id')} is not the assigned category {expected_category(rid)}")
    return out


def validate_catalog(
    groups: dict[str, list[dict[str, Any]]],
    schema: dict[str, Any],
    sources: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    validator = _validator(schema)
    catalog = {str(item["id"]): item for rows in groups.values() for item in rows}
    generation_of = {str(item["id"]): ("pb002g" if group == "pb002g" else "pb002f") for group, rows in groups.items() for item in rows}
    # One claim may cite several sources under one claim id. The id must not name two different claims.
    claim_meaning: dict[str, set[tuple[str, str]]] = {}
    for item in catalog.values():
        for claim in item.get("claim_citations") or []:
            claim_meaning.setdefault(str(claim.get("claim_id")), set()).add((str(item["id"]), str(claim.get("claim"))))
    per_record: list[dict[str, Any]] = []
    for group, rows in groups.items():
        for record in rows:
            schema_messages = sorted({issue.message[:160] for issue in validator.iter_errors(record)})
            findings = policy_findings(record, catalog=catalog, generation_of=generation_of, sources=sources)
            duplicates = [cid for cid in (str(c.get("claim_id")) for c in record.get("claim_citations") or []) if len(claim_meaning[cid]) > 1]
            if duplicates:
                findings["claim_fields"].append(f"claim ids reused for different claims {','.join(sorted(set(duplicates)))}")
            per_record.append(
                {
                    "group": group,
                    "hashes": {
                        "L1_sha256": component_sha256(record, "L1"),
                        "L2_sha256": component_sha256(record, "L2"),
                        "legacy_content_sha256": content_sha256(record),
                        "stable_record_sha256": stable_record_sha256(record),
                    },
                    "id": record["id"],
                    "policy_findings": {key: value for key, value in findings.items() if value},
                    "record_version": record.get("record_version"),
                    "schema_errors": schema_messages,
                }
            )
    return {"catalog_ids": sorted(catalog), "records": sorted(per_record, key=lambda row: row["id"])}


def summarize_validation(result: dict[str, Any]) -> dict[str, Any]:
    rows = result["records"]
    by_group: dict[str, dict[str, int]] = {}
    for row in rows:
        group = by_group.setdefault(row["group"], {"records": 0, "schema_failures": 0, "policy_failures": 0})
        group["records"] += 1
        group["schema_failures"] += 1 if row["schema_errors"] else 0
        group["policy_failures"] += 1 if row["policy_findings"] else 0
    schema_messages = Counter(message for row in rows for message in row["schema_errors"])
    finding_records = {key: sum(1 for row in rows if key in row["policy_findings"]) for key in FINDING_KEYS}
    finding_items = {key: sum(len(row["policy_findings"].get(key, [])) for row in rows) for key in FINDING_KEYS}
    return {
        "by_group": dict(sorted(by_group.items())),
        "policy_findings_items": finding_items,
        "policy_findings_records": finding_records,
        "records_failing_policy": sum(1 for row in rows if row["policy_findings"]),
        "records_failing_schema": sum(1 for row in rows if row["schema_errors"]),
        "records_total": len(rows),
        "schema_error_messages": dict(sorted(schema_messages.items())),
    }


# ----------------------------------------------------------------------------- relations
def relation_review(pilots: list[dict[str, Any]], actions: list[dict[str, Any]], new: list[dict[str, Any]]) -> dict[str, Any]:
    """Review every relation of the 71 PB-002F-generation records, plus counts for the new records."""
    base = {str(item["id"]): item for item in pilots + actions}
    everything = {**base, **{str(item["id"]): item for item in new}}
    pairs = {(rid, str(rel["relation"]), str(rel["id"])) for rid, item in base.items() for rel in item.get("semantic_relations") or []}
    rows = []
    for rid in sorted(base):
        for rel in base[rid].get("semantic_relations") or []:
            relation, target = str(rel["relation"]), str(rel["id"])
            inverse = INVERSE_RELATION.get(relation)
            checks = {
                "in_vocabulary": relation in RELATION_VOCABULARY,
                "inverse_present": inverse is None or (target, inverse, rid) in pairs,
                "marked_proposal": rel.get("status") == "proposal",
                "target_resolves": target in everything and target != rid,
            }
            if relation in {"specialization_of", "narrower_than"}:
                kind = "specialization"
            elif relation in {"broader_than"}:
                kind = "generalization"
            elif relation == "variant_of":
                kind = "variant"
            elif relation == "alias_of":
                kind = "alias"
            else:
                kind = "related_distinct_concept" if rel.get("distinct") else "related_concept"
            rows.append(
                {
                    "category_from": base[rid].get("category_id"),
                    "category_to": everything.get(target, {}).get("category_id"),
                    "checks": checks,
                    "from": rid,
                    "kind": kind,
                    "relation": relation,
                    "to": target,
                    "verdict": "kept" if all(checks.values()) else "needs_correction",
                }
            )
    actions_by_id = {str(item["id"]): item for item in actions}
    follow = {str(rel["id"]): rel["relation"] for rel in actions_by_id.get("MCO-ACN-0003", {}).get("semantic_relations") or []}
    owner_rules = {
        "D08_acn_0018_specialized": any(rel["relation"] == "specialization_of" for rel in actions_by_id.get("MCO-ACN-0018", {}).get("semantic_relations") or []),
        "D08_acn_0019_kept": "MCO-ACN-0019" in actions_by_id,
        "D09_follow_through_related_to_overlapping_action": follow.get("MCO-ACN-0028") == "related_to",
        "D16_acn_0040_id_kept_relations_intact": all(
            row["checks"]["target_resolves"] and row["checks"]["inverse_present"]
            for row in rows
            if "MCO-ACN-0040" in (row["from"], row["to"])
        ),
        "no_alias_of_between_different_concepts": not any(row["relation"] == "alias_of" for row in rows),
    }
    new_relations = [(str(item["id"]), str(rel["relation"]), str(rel["id"])) for item in new for rel in item.get("semantic_relations") or []]
    cross = [row for row in new_relations if row[2] in base]
    return {
        "counts": {
            "by_kind": dict(sorted(Counter(row["kind"] for row in rows).items())),
            "by_relation": dict(sorted(Counter(row["relation"] for row in rows).items())),
            "by_verdict": dict(sorted(Counter(row["verdict"] for row in rows).items())),
            "relations_reviewed": len(rows),
        },
        "new_record_relations": {
            "by_relation": dict(sorted(Counter(row[1] for row in new_relations).items())),
            "cross_generation_targets": len(cross),
            "inverse_policy": "A relation from a new record to an earlier record is not mirrored into the earlier record in this milestone, because that would change an unchanged component under review. The back-reference is a pending proposal for the earlier record's next revision.",
            "total": len(new_relations),
        },
        "owner_rules": owner_rules,
        "rows": rows,
    }


# ----------------------------------------------------------------------------- D17 terminology index
def _primary_level(record: dict[str, Any]) -> str:
    level = (record.get("knowledge_components") or {}).get("L1", {}).get("primary_level")
    if level:
        return str(level)
    classification = str(record.get("term_classification") or "")
    return "L2" if classification in {"PROJECT_DEFINED_CREATIVE_METHOD", "AI_GENERATION_HEURISTIC", "COMPOSITE_WORKFLOW"} else "L1"


def _component_status(record: dict[str, Any]) -> dict[str, str]:
    out = {}
    for level, body in sorted((record.get("knowledge_components") or {}).items()):
        statuses = {body.get("technical_review_status"), body.get("rights_status"), body.get("publication_status")}
        if level == "L3" and body.get("evidence_status") in (None, "absent"):
            out[level] = "absent"
        elif statuses == {"approved"}:
            out[level] = "approved"
        else:
            out[level] = "pending_review_body_private"
    return out


def terminology_index(groups: dict[str, list[dict[str, Any]]], registry: dict[str, Any]) -> dict[str, Any]:
    """D17 public index: stable IDs, general terminology labels, statuses and counts. No bodies."""
    techniques = []
    for group, rows in groups.items():
        for record in rows:
            entry = {
                "body_availability": "private_pending_review",
                "category_id": record["category_id"],
                "components": _component_status(record),
                "id": record["id"],
                "knowledge_status": "registered_terminology_private_candidate",
                "label_en": record["name_en"],
                "label_zh_tw": record["name_zh_tw"],
                "primary_level": _primary_level(record),
                "publication_status": "withheld",
                "review_status": {
                    "publication": "withheld",
                    "rights": "pending_review",
                    "technical": "pending_review",
                },
                "wave": {"pilot": "WAVE02", "action": "WAVE03", "pb002g": "WAVE04"}[group] if record["id"] not in FIRST_BATCH else "WAVE01",
            }
            move = CATEGORY_REASSIGNMENTS.get(str(record["id"]))
            if move:
                entry["category_reassignment"] = {"decision": move["decision"], "from_category_id": move["from_category_id"], "id_unchanged": True}
            techniques.append(entry)
    techniques.sort(key=lambda item: item["id"])
    titles = {item["category_id"]: item for item in ORIGINAL_CATEGORIES}
    counts = Counter(item["category_id"] for item in techniques)
    categories = [
        {"category_id": code, "entry_count": counts.get(code, 0), "title_en": titles[code]["title_en"], "title_zh_tw": titles[code]["title_zh_tw"]}
        for code in sorted(titles)
    ]
    styles = []
    for row in registry.get("styles") or []:
        registered = row.get("identity_registered_by") == "D10" or str(row.get("id")) in {f"STY-{n}" for n in range(15, 21)}
        styles.append(
            {
                "id": row["id"],
                "identity_type": "project_style_identity_d10" if registered else "source_style_identity_label",
                "profile_status": "pending_review_body_private" if registered else "no_project_profile",
                "publication_status": "withheld",
                "title_en": row.get("title_en"),
            }
        )
    approved = sum(1 for item in techniques if "approved" in item["components"].values())
    return {
        "categories": categories,
        "counts": {
            "approved_l1_components": sum(1 for item in techniques if item["components"].get("L1") == "approved"),
            "approved_l2_components": sum(1 for item in techniques if item["components"].get("L2") == "approved"),
            "approved_style_profiles": 0,
            "categories": len(categories),
            "private_candidates_with_pending_bodies": len(techniques) - approved,
            "registered_style_identities": len(styles),
            "registered_terminology_entries": len(techniques),
            "verified_l3_components": sum(1 for item in techniques if item["components"].get("L3") == "approved"),
        },
        "decision": "D17",
        "index_type": "public_terminology_index",
        "ordering": "Categories sorted by project category code and entries sorted by stable project ID. The order is independent of any source catalog.",
        "schema_version": "1.0.0",
        "styles": styles,
        "techniques": techniques,
        "what_this_is_not": [
            "A terminology entry is not approved knowledge. Its definition, principles and prompts are private pending bodies.",
            "Labels are general cinematic terminology or independently authored short labels. No source description, prompt or arrangement is reproduced.",
            "A registered style identity is not an approved style profile.",
            "No source locator, provenance mapping or review evidence is included.",
        ],
    }


def write_terminology(root: Path, groups: dict[str, list[dict[str, Any]]]) -> dict[str, Any]:
    index = terminology_index(groups, load_json(root / "styles" / "registry.json"))
    dump_json(root / TERMINOLOGY_PATH, index)
    return index


def update_action_index(root: Path, actions: list[dict[str, Any]]) -> None:
    """Keep the public action index on the current category of each record. Bodies stay withheld."""
    path = root / "knowledge" / "original" / "action" / "index.json"
    index = load_json(path)
    current = {str(item["id"]): item for item in actions}
    for row in index["candidates"]:
        record = current.get(str(row["id"]))
        if record is None:
            continue
        row["category_id"] = record["category_id"]
        move = CATEGORY_REASSIGNMENTS.get(str(row["id"]))
        if move:
            row["category_reassignment"] = {"decision": move["decision"], "from_category_id": move["from_category_id"], "id_unchanged": True}
    dump_json(path, index)


def load_sources(root: Path) -> dict[str, dict[str, Any]]:
    return _sources(root)
