# SPDX-License-Identifier: Apache-2.0
"""PB-002H: tracked-schema validation, D16 category reassignment, D17 terminology, D18 batch review, D20 newlines.

Tests marked private need the gitignored catalogs and are skipped in a clean tree. Every confirmed
manifest below is synthetic test data on a synthetic record; none is a real approval.
"""

from __future__ import annotations

import copy
import hashlib
import json
import re
import shutil
import subprocess
import zipfile
from pathlib import Path

import jsonschema
import pytest

from engine.batch_approval import build_entry, manifest_digest, unsigned_template, validate_manifest
from engine.build_public import build_public
from engine.jsonio import dump_json, dump_text, load_json
from engine.original_knowledge import id_errors
from engine.original_records import CATEGORY_REASSIGNMENTS, expected_category
from engine.pb002h import (
    catalog_groups,
    load_sources,
    revise_action,
    summarize_validation,
    terminology_index,
    validate_catalog,
)
from engine.publication_gate import body_errors_in_text
from engine.release_audit import decision_errors
from engine.review_workflow import component_sha256, content_sha256
from engine.rights import classify_path, fail_closed_errors

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = load_json(ROOT / "schemas" / "original-technique.schema.json")
SOURCES = {"SRC-A": {"id": "SRC-A", "license": "citation_only", "retrieved": "fetched", "title": "A", "url": "https://example.org/a"}}
PUBLIC_REPORTS = (
    "batch-approval-policy.md",
    "cross-platform-reproducibility.md",
    "evidence-remediation-summary.json",
)


# ------------------------------------------------------------------ synthetic fixtures
def _record(rid: str = "MCO-ACN-0099") -> dict:
    status = {"technical_review_status": "pending_review", "rights_status": "pending_review", "publication_status": "withheld"}
    return {
        "id": rid,
        "category_id": rid[4:7],
        "name_en": "Synthetic",
        "definition_en": "A synthetic definition used only to exercise batch review in tests.",
        "prompt_en": "A synthetic prompt used only to exercise batch review in tests.",
        "record_version": "0.1.0-test",
        "research_evidence": ["SRC-A"],
        "knowledge_components": {
            "L1": {"level": "L1", "fields": ["id", "name_en", "definition_en", "research_evidence"], **status},
            "L2": {"level": "L2", "fields": ["prompt_en"], **status},
        },
    }


def _rights(record: dict) -> dict:
    return {
        "asset_id": record["id"],
        "bound_hashes": {"L1_sha256": component_sha256(record, "L1"), "L2_sha256": component_sha256(record, "L2")},
        "rights_review_version": "test-rights-1",
    }


def _manifest(record: dict, rights: dict, kinds=("technical", "rights", "publication")) -> dict:
    entries = []
    for review_type in kinds:
        entry = build_entry(
            record,
            "L1",
            review_type,
            sources=SOURCES,
            proposed_decision="recommend_approved",
            supporting_evidence=["checked the L1 component against SRC-A"],
            decision_rationale="The synthetic component was checked against its synthetic source.",
            rights_row=rights if review_type == "rights" else None,
        )
        entry["reviewer_role"] = "project_owner"
        entries.append(entry)
    return unsigned_template("TEST-BATCH", entries, prepared_by="test", prepared_date="2026-12-10", notes=["synthetic"])


def _confirm(manifest: dict, decisions: dict, role: str = "project_owner") -> dict:
    confirmed = copy.deepcopy(manifest)
    confirmed["template_only"] = False
    digest = manifest_digest(confirmed)
    confirmed["confirmation"] = {
        "confirmation_date": "2026-12-10",
        "confirmed": True,
        "confirmed_by": "Synthetic Test Reviewer",
        "decisions": decisions,
        "manifest_sha256": digest,
        "reviewer_role": role,
        "statement": "Synthetic confirmation used only inside this test.",
    }
    return confirmed


def _key(record: dict, review_type: str) -> str:
    return f"{record['id']}#L1#{review_type}"


# ------------------------------------------------------------------ D18 batch review
def test_unsigned_template_never_expands_into_events() -> None:
    record = _record()
    manifest = _manifest(record, _rights(record))
    result = validate_manifest(manifest, {record["id"]: record}, sources=SOURCES, rights_rows={record["id"]: _rights(record)})
    assert not result["ok"] and result["events"] == []
    assert any("unsigned template" in error for error in result["manifest_errors"])
    assert any("unconfirmed" in error for error in result["manifest_errors"])


def test_confirmed_batch_expands_into_individual_valid_events_and_supports_partial_approval() -> None:
    record = _record()
    rights = _rights(record)
    confirmed = _confirm(_manifest(record, rights), {_key(record, "technical"): "approved", _key(record, "rights"): "approved"})
    result = validate_manifest(confirmed, {record["id"]: record}, sources=SOURCES, rights_rows={record["id"]: rights})
    assert result["ok"], result
    assert result["counts"] == {"deferred": 1, "expanded_to_event": 2}
    assert {event["review_type"] for event in result["events"]} == {"technical", "rights"}
    for event in result["events"]:
        assert event["binding"] == "component" and event["content_sha256"] == component_sha256(record, "L1")
        assert event["batch_manifest_sha256"] == result["manifest_sha256"]


def test_confirmation_must_quote_the_exact_manifest_digest() -> None:
    record = _record()
    confirmed = _confirm(_manifest(record, _rights(record)), {_key(record, "technical"): "approved"})
    confirmed["entries"][0]["decision_rationale"] += " Edited after confirmation."
    result = validate_manifest(confirmed, {record["id"]: record}, sources=SOURCES)
    assert "confirmation does not quote this manifest digest" in result["manifest_errors"] and not result["events"]


def test_unlisted_assets_are_rejected() -> None:
    record = _record()
    confirmed = _confirm(_manifest(record, _rights(record)), {"MCO-CAM-0001#L1#technical": "approved"})
    result = validate_manifest(confirmed, {record["id"]: record}, sources=SOURCES)
    assert any("unlisted asset" in error for error in result["manifest_errors"]) and not result["events"]


def test_unauthorized_reviewer_roles_are_rejected() -> None:
    record = _record()
    manifest = _manifest(record, _rights(record), kinds=("rights",))
    manifest["entries"][0]["reviewer_role"] = "independent_pm_reviewer"
    confirmed = _confirm(manifest, {_key(record, "rights"): "approved"}, role="independent_pm_reviewer")
    result = validate_manifest(confirmed, {record["id"]: record}, sources=SOURCES, rights_rows={record["id"]: _rights(record)})
    assert result["counts"] == {"rejected": 1} and "unauthorized reviewer role" in result["entries"][0]["reasons"][0]
    agent = _confirm(_manifest(record, _rights(record)), {_key(record, "technical"): "approved"}, role="cursor_agent")
    assert any("unauthorized" in error or "schema" in error for error in validate_manifest(agent, {record["id"]: record}, sources=SOURCES)["manifest_errors"])


def test_hash_mismatch_and_stale_content_are_rejected() -> None:
    record = _record()
    rights = _rights(record)
    confirmed = _confirm(_manifest(record, rights), {_key(record, "technical"): "approved"})
    edited = copy.deepcopy(record)
    edited["definition_en"] = "A different synthetic definition, which is a material L1 edit."
    edited["record_version"] = "0.2.0-test"
    entries = validate_manifest(confirmed, {record["id"]: edited}, sources=SOURCES)["entries"]
    reasons = next(row for row in entries if row["entry"] == _key(record, "technical"))["reasons"]
    assert any(reason.startswith("hash mismatch") for reason in reasons)
    assert any(reason.startswith("stale content") for reason in reasons)


def test_modified_shared_dependency_is_rejected() -> None:
    record = _record()
    confirmed = _confirm(_manifest(record, _rights(record)), {_key(record, "technical"): "approved"})
    changed_sources = copy.deepcopy(SOURCES)
    changed_sources["SRC-A"]["license"] = "cc_by_sa"
    result = validate_manifest(confirmed, {record["id"]: record}, sources=changed_sources)
    assert result["counts"] == {"deferred": 2, "rejected": 1}
    assert any("modified shared dependency" in reason for row in result["entries"] for reason in row["reasons"])


def test_missing_rights_evidence_and_open_technical_errors_are_rejected() -> None:
    record = _record()
    rights = _rights(record)
    manifest = _manifest(record, rights)
    for entry in manifest["entries"]:
        if entry["review_type"] == "rights":
            entry["supporting_evidence"] = []
    confirmed = _confirm(manifest, {_key(record, "rights"): "approved", _key(record, "technical"): "approved"})
    result = validate_manifest(confirmed, {record["id"]: record}, sources=SOURCES, rights_rows={record["id"]: rights}, technical_errors={record["id"]: ["schema: missing field"]})
    reasons = {row["entry"]: row["reasons"] for row in result["entries"]}
    assert any("missing rights evidence" in reason for reason in reasons[_key(record, "rights")])
    assert any("unresolved mandatory technical errors" in reason for reason in reasons[_key(record, "technical")])
    assert result["events"] == []


def test_unchanged_valid_approvals_are_not_required_again_and_stale_ones_are() -> None:
    record = _record()
    rights = _rights(record)
    first = validate_manifest(_confirm(_manifest(record, rights), {_key(record, "technical"): "approved"}), {record["id"]: record}, sources=SOURCES)
    events = first["events"]
    again = validate_manifest(_confirm(_manifest(record, rights), {_key(record, "technical"): "approved"}), {record["id"]: record}, sources=SOURCES, existing_events=events)
    assert again["counts"]["unchanged_valid_approval"] == 1 and again["events"] == []
    edited = copy.deepcopy(record)
    edited["definition_en"] = "A different synthetic definition, which invalidates the earlier approval."
    fresh = validate_manifest(_confirm(_manifest(edited, _rights(edited)), {_key(edited, "technical"): "approved"}), {edited["id"]: edited}, sources=SOURCES, existing_events=events)
    assert fresh["counts"]["expanded_to_event"] == 1
    technical = next(row for row in fresh["entries"] if row["entry"] == _key(edited, "technical"))
    assert technical["reasons"] == ["replaces a stale earlier approval"]


def test_zip_checksum_is_not_an_approval_and_manifest_schema_is_strict() -> None:
    record = _record()
    manifest = _manifest(record, _rights(record))
    schema = load_json(ROOT / "schemas" / "batch-approval-manifest.schema.json")
    jsonschema.Draft202012Validator(schema).validate(manifest)
    manifest["entries"][0]["zip_sha256"] = "0" * 64
    assert list(jsonschema.Draft202012Validator(schema).iter_errors(manifest))


# ------------------------------------------------------------------ schema and D16
def test_tracked_schema_accepts_technical_metadata_and_category_history() -> None:
    validator = jsonschema.Draft202012Validator(SCHEMA)
    props = SCHEMA["properties"]
    assert "technical_metadata" in props and "category_history" in props
    assert list(validator.iter_errors({"technical_metadata": {"controllable_parameters": []}})), "an empty parameter list is rejected"
    assert "XYZ" not in props["category_id"]["enum"] and len(props["category_id"]["enum"]) == 19


def test_category_reassignment_keeps_the_stable_id_and_the_components() -> None:
    assert expected_category("MCO-ACN-0040") == "CMP" and expected_category("MCO-ACN-0001") == "ACN"
    record = _record("MCO-ACN-0040")
    record["category_id"] = "ACN"
    moved = revise_action(record)
    assert moved["id"] == "MCO-ACN-0040" and moved["category_id"] == "CMP"
    assert moved["category_history"][0]["decision"] == "D16" and moved["category_history"][0]["id_unchanged"] is True
    assert component_sha256(moved, "L1") == component_sha256(record, "L1")
    assert component_sha256(moved, "L2") == component_sha256(record, "L2")
    assert id_errors([moved]) == [] and id_errors([record]) == []
    stray = _record("MCO-ACN-0041")
    stray["category_id"] = "CMP"
    assert id_errors([stray]) == ["MCO-ACN-0041 category does not match its id"]
    assert set(CATEGORY_REASSIGNMENTS) == {"MCO-ACN-0040"}


def test_policy_validator_flags_category_relations_and_claims_on_synthetic_records() -> None:
    record = _record("MCO-ACN-0040")
    record.update(
        {
            "claim_citations": [{"claim_id": "C1", "claim": "x", "access_level": "FULL_SOURCE_VERIFIED", "heuristic": False, "evidence_id": "SRC-A"}],
            "semantic_relations": [{"id": "MCO-ACN-0001", "relation": "related_to"}],
            "license": None,
            "human_review": False,
            "rights_status": "pending_review",
            "publication_status": "withheld_pending_review",
            "version_history": [{"date": "2026-12-10"}],
        }
    )
    other = _record("MCO-ACN-0001")
    result = validate_catalog({"action": [record, other]}, SCHEMA, SOURCES)
    findings = {row["id"]: row["policy_findings"] for row in result["records"]}["MCO-ACN-0040"]
    assert "category_assignment" in findings and "claim_fields" in findings and "semantic_relations" in findings
    assert summarize_validation(result)["records_total"] == 2


# ------------------------------------------------------------------ D17 terminology
def test_terminology_index_is_labels_only_sorted_and_pending() -> None:
    groups = {"pilot": [dict(_record("MCO-CAM-0099"), name_zh_tw="測試")], "action": [dict(_record("MCO-ACN-0040"), category_id="CMP", name_zh_tw="測試")], "pb002g": []}
    index = terminology_index(groups, {"styles": [{"id": "STY-15", "title_en": "T"}]})
    assert [item["id"] for item in index["techniques"]] == sorted(item["id"] for item in index["techniques"])
    text = json.dumps(index, ensure_ascii=False)
    for forbidden in ("definition_en", "prompt_en", "claim", "source_refs", "line_start", "sources/private", "build/private"):
        assert forbidden not in text
    assert all(item["publication_status"] == "withheld" for item in index["techniques"])
    assert index["techniques"][0]["category_reassignment"]["decision"] == "D16"
    assert index["counts"]["approved_l1_components"] == 0


def test_public_terminology_file_is_safe_and_mirrored_in_dist() -> None:
    path = ROOT / "knowledge" / "original" / "terminology.json"
    if not path.exists():
        pytest.skip("terminology index not generated")
    text = path.read_text(encoding="utf-8")
    assert not body_errors_in_text("knowledge/original/terminology.json", text)
    index = json.loads(text)
    ids = [item["id"] for item in index["techniques"]]
    assert ids == sorted(ids) and len(ids) == len(set(ids))
    assert all(re.match(r"^MCO-[A-Z]{3}-[0-9]{4}$", item) for item in ids)
    assert all(set(item["components"].values()) <= {"pending_review_body_private", "absent"} for item in index["techniques"])
    assert index["counts"]["registered_terminology_entries"] == len(ids)
    for forbidden in ('"definition', '"prompt', '"claim', '"aliases', "http", "SRC-001", "line_start", "build/", "sources/"):
        assert forbidden not in text, forbidden
    allowed_keys = {"body_availability", "category_id", "components", "id", "knowledge_status", "label_en", "label_zh_tw", "primary_level", "publication_status", "review_status", "wave", "category_reassignment"}
    assert all(set(item) <= allowed_keys for item in index["techniques"])
    meta = classify_path("knowledge/original/terminology.json")
    assert meta["rights_evidence"] == "D17" and meta["license"] is None and not fail_closed_errors(meta, label="terminology")
    build_public(ROOT)
    assert load_json(ROOT / "dist" / "terminology.json") == index
    assert load_json(ROOT / "dist" / "index.json")["knowledge_status_counts"]["registered_terminology_entries"] == len(ids)


def test_ai_interface_counts_match_the_tracked_terminology_index() -> None:
    path = ROOT / "knowledge" / "original" / "terminology.json"
    if not path.exists():
        pytest.skip("terminology index not generated")
    counts = load_json(path)["counts"]
    agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
    llms = (ROOT / "llms.txt").read_text(encoding="utf-8")
    assert f"lists {counts['registered_terminology_entries']} registered terminology entries" in agents
    assert f"{counts['private_candidates_with_pending_bodies']} private candidates with pending bodies" in agents
    assert f"{counts['approved_l1_components']} approved L1 components" in agents
    assert f"Registered terminology entries (labels only, D17): {counts['registered_terminology_entries']}" in llms
    assert f"Approved L1 components: {counts['approved_l1_components']}" in llms


def test_owner_decision_register_records_d15_to_d20_and_keeps_d01_to_d14() -> None:
    register = load_json(ROOT / "reports" / "owner-decision-register.json")
    ids = [item["id"] for item in register["decisions"]]
    assert ids == [f"D{number:02d}" for number in range(1, 21)]
    assert register["register_version"] == "1.3.0" and decision_errors(ROOT) == []
    by_id = {item["id"]: item for item in register["decisions"]}
    for decision in ("D15", "D16", "D17", "D18", "D19", "D20"):
        assert by_id[decision]["status"] == "approved" and by_id[decision]["individual_record_approval"] is False
        assert "2026-12-10" in by_id[decision]["owner_confirmation"]["evidence"]
    assert by_id["D18"]["agent_may_sign_or_confirm"] is False


def test_new_public_reports_carry_no_candidate_bodies() -> None:
    for name in PUBLIC_REPORTS:
        path = ROOT / "reports" / name
        if path.exists():
            assert not body_errors_in_text(f"reports/{name}", path.read_text(encoding="utf-8")), name
            assert "prompt_en" not in path.read_text(encoding="utf-8")
        assert classify_path(f"reports/{name}")["license"] == "Apache-2.0"


# ------------------------------------------------------------------ D20 newlines and hashes
def _git(*args: str, cwd: Path) -> str:
    return subprocess.check_output(["git", *args], cwd=cwd, text=True, encoding="utf-8")


@pytest.fixture()
def git_available() -> None:
    if shutil.which("git") is None:
        pytest.skip("git is not installed")


def _seed_repo(path: Path, attributes: str | None) -> None:
    path.mkdir()
    _git("init", "-q", cwd=path)
    _git("config", "user.email", "test@example.invalid", cwd=path)
    _git("config", "user.name", "test", cwd=path)
    _git("config", "core.autocrlf", "false", cwd=path)
    if attributes is not None:
        (path / ".gitattributes").write_text(attributes, encoding="utf-8", newline="\n")
    dump_json(path / "data.json", {"name_zh_tw": "水平搖鏡", "note": "Pan 與 Tilt"})
    dump_text(path / "notes.md", "# 標題\n\n繁體中文段落。\n")
    with zipfile.ZipFile(path / "pack.zip", "w") as archive:
        archive.writestr("a.txt", "line1\r\nline2\n")
    _git("add", ".", cwd=path)
    _git("commit", "-q", "-m", "seed", cwd=path)


def _clone(source: Path, target: Path, autocrlf: str) -> Path:
    subprocess.check_call(["git", "-c", f"core.autocrlf={autocrlf}", "clone", "-q", str(source), str(target)])
    return target


def test_gitattributes_gives_identical_lf_checkouts_under_autocrlf_true_and_false(tmp_path: Path, git_available: None) -> None:
    attributes = (ROOT / ".gitattributes").read_text(encoding="utf-8")
    source = tmp_path / "src"
    _seed_repo(source, attributes)
    digests = {}
    for mode in ("true", "false"):
        clone = _clone(source, tmp_path / f"clone-{mode}", mode)
        digests[mode] = {name: hashlib.sha256((clone / name).read_bytes()).hexdigest() for name in ("data.json", "notes.md", "pack.zip")}
        assert b"\r\n" not in (clone / "data.json").read_bytes() and b"\r\n" not in (clone / "notes.md").read_bytes()
        assert load_json(clone / "data.json")["name_zh_tw"] == "水平搖鏡"
    assert digests["true"] == digests["false"]
    assert digests["true"]["pack.zip"] == hashlib.sha256((source / "pack.zip").read_bytes()).hexdigest()


def test_without_attributes_autocrlf_changes_checkout_bytes_but_not_blob_or_canonical_hashes(tmp_path: Path, git_available: None) -> None:
    source = tmp_path / "src"
    _seed_repo(source, None)
    lf = _clone(source, tmp_path / "lf", "false")
    crlf = _clone(source, tmp_path / "crlf", "true")
    lf_bytes, crlf_bytes = (lf / "notes.md").read_bytes(), (crlf / "notes.md").read_bytes()
    assert b"\r\n" in crlf_bytes and hashlib.sha256(lf_bytes).hexdigest() != hashlib.sha256(crlf_bytes).hexdigest()
    blob_lf = _git("rev-parse", "HEAD:notes.md", cwd=lf).strip()
    blob_crlf = _git("rev-parse", "HEAD:notes.md", cwd=crlf).strip()
    assert blob_lf == blob_crlf, "the git blob hash is the normalized content, independent of checkout"
    assert content_sha256(load_json(lf / "data.json")) == content_sha256(load_json(crlf / "data.json")), "canonical content hash is newline-independent"
    assert hashlib.sha256(lf_bytes).hexdigest() != blob_lf, "a git blob id is not a SHA-256 of the file bytes"


def test_private_sources_are_never_normalized_by_attributes(tmp_path: Path, git_available: None) -> None:
    attributes = (ROOT / ".gitattributes").read_text(encoding="utf-8")
    assert "sources/private/** -text" in attributes and "* text=auto eol=lf" in attributes
    for binary in ("*.zip binary", "*.png binary", "*.jpg binary", "*.pdf binary"):
        assert binary in attributes
    repo = tmp_path / "repo"
    _seed_repo(repo, attributes)
    out = _git("check-attr", "text", "--", "sources/private/SRC-003.txt", "engine/x.py", cwd=repo)
    assert "sources/private/SRC-003.txt: text: unset" in out and "engine/x.py: text: auto" in out


def test_crlf_input_round_trips_to_canonical_lf_utf8(tmp_path: Path) -> None:
    path = tmp_path / "x.md"
    dump_text(path, "第一行\r\n第二行\r\n")
    assert path.read_bytes() == "第一行\n第二行\n".encode("utf-8")
    payload = {"name_zh_tw": "推軌變焦（希區考克變焦）"}
    dump_json(path.with_suffix(".json"), payload)
    raw = path.with_suffix(".json").read_bytes()
    assert b"\r" not in raw and raw.decode("utf-8").endswith("}\n") and load_json(path.with_suffix(".json")) == payload


def test_working_tree_text_files_are_lf(git_available: None) -> None:
    if not (ROOT / ".git").exists():
        pytest.skip("not a git checkout")
    out = _git("ls-files", "--eol", cwd=ROOT)
    crlf = [line for line in out.splitlines() if "w/crlf" in line or "i/crlf" in line or "w/mixed" in line]
    assert crlf == []


# ------------------------------------------------------------------ private catalog
@pytest.mark.private
def test_full_141_record_catalog_passes_the_exact_tracked_schema() -> None:
    groups = catalog_groups(ROOT)
    if not groups["pilot"] or not groups["action"] or not groups["pb002g"]:
        pytest.skip("private catalogs are absent")
    result = validate_catalog(groups, SCHEMA, load_sources(ROOT))
    summary = summarize_validation(result)
    assert summary["records_total"] == 141 and summary["records_failing_schema"] == 0, summary["schema_error_messages"]
    owned = [row for row in result["records"] if row["group"] != "pb002g"]
    assert all(not row["policy_findings"] for row in owned), [row["id"] for row in owned if row["policy_findings"]]


@pytest.mark.private
def test_d16_revision_moves_only_the_category_of_acn_0040() -> None:
    base = ROOT / "build" / "private" / "original"
    if not (base / "action-candidates-v4.json").exists():
        pytest.skip("PB-002H action revision is absent")
    old = {item["id"]: item for item in load_json(base / "action-candidates-v3.json")["records"]}
    new = {item["id"]: item for item in load_json(base / "action-candidates-v4.json")["records"]}
    assert set(old) == set(new) and len(new) == 41
    for rid, record in new.items():
        assert component_sha256(record, "L1") == component_sha256(old[rid], "L1"), rid
        assert component_sha256(record, "L2") == component_sha256(old[rid], "L2"), rid
        if rid != "MCO-ACN-0040":
            assert record == old[rid], rid
    assert new["MCO-ACN-0040"]["category_id"] == "CMP" and new["MCO-ACN-0040"]["name_en"] == old["MCO-ACN-0040"]["name_en"]


@pytest.mark.private
def test_first_batch_records_are_the_unchanged_pb002f_final_versions() -> None:
    base = ROOT / "build" / "private" / "original"
    if not (base / "pilot-records-v3.json").exists():
        pytest.skip("PB-002H pilot revision is absent")
    final = {item["id"]: item for item in load_json(base / "first-batch-final.json")["records"]}
    current = {item["id"]: item for item in load_json(base / "pilot-records-v3.json")["records"]}
    assert all(current[rid] == record for rid, record in final.items())
    seal = base.parents[1] / "review" / "MELIES-PB-002F-FIRST-PUBLIC-BATCH.zip"
    assert hashlib.sha256(seal.read_bytes()).hexdigest() == "3315afaf8c6c55dc0a6aadaf93c8422f229996c6e71a330500fb5eb6e2c5ba48"
