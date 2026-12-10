# SPDX-License-Identifier: Apache-2.0
"""Publication manifest and security gates. The manifest does not hash itself."""

from __future__ import annotations

import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

from engine.build_public import build_public
from engine.ingest import run_audit
from engine.jsonio import dump_json, dump_text, load_json
from engine.rights import REQUIRED_RIGHTS_FIELDS, classify_path, fail_closed_errors
from engine.scan import public_leak_errors

MANIFEST_PATH = "reports/release-manifest.json"
EXCLUDED_FROM_MANIFEST_HASH = (MANIFEST_PATH,)
IGNORED_PREFIXES = ("sources/private/", "build/", ".venv/", ".git/")


def secret_markers() -> tuple[str, ...]:
    """Build needles without storing the contiguous private-locator strings."""
    return (
        "https://" + "docs.google.com",
        "/" + "document/d/",
        "usp=" + "sharing",
        "BEGIN " + "OPENSSH PRIVATE KEY",
        "BEGIN " + "RSA PRIVATE KEY",
        "github_" + "pat_",
        "AK" + "IA",
    )


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _rel(path: Path, root: Path) -> str:
    return path.relative_to(root).as_posix()


def iter_hashed_files(root: Path) -> list[Path]:
    found: list[Path] = []
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        rel = _rel(path, root)
        if rel.startswith(IGNORED_PREFIXES) or rel in EXCLUDED_FROM_MANIFEST_HASH:
            continue
        if "__pycache__" in rel or ".pytest_cache" in rel:
            continue
        if path.name in {"挑選模板與技法.txt", "AI武打影片製作技法與Prompt.txt"} or path.name.startswith("Melies Cinematic Techniques"):
            continue
        found.append(path)
    return sorted(found, key=lambda item: _rel(item, root))


def staging_paths(root: Path) -> list[str]:
    hashed = [_rel(path, root) for path in iter_hashed_files(root)]
    if (root / MANIFEST_PATH).exists():
        hashed.append(MANIFEST_PATH)
    return sorted(set(hashed))


def secret_errors(root: Path, paths: list[Path]) -> list[str]:
    errors: list[str] = []
    for path in paths:
        if path.suffix.lower() not in {".py", ".md", ".json", ".txt", ".yml", ".yaml", ".toml", ".mdc"}:
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        rel = _rel(path, root)
        for marker in secret_markers():
            if marker in text:
                errors.append(f"{rel} contains secret marker {marker}")
    return errors


def decision_errors(root: Path) -> list[str]:
    path = root / "reports" / "owner-decision-register.json"
    if not path.exists():
        return ["missing reports/owner-decision-register.json"]
    payload = load_json(path)
    by_id = {item["id"]: item for item in payload.get("decisions", [])}
    errors: list[str] = []
    for decision_id in ("D01", "D02", "D03", "D04", "D06"):
        if by_id.get(decision_id, {}).get("status") != "approved":
            errors.append(f"{decision_id} is not approved")
    d05 = by_id.get("D05", {})
    if d05.get("status") != "approved_with_conditions":
        errors.append("D05 must record the conditional approval")
    if d05.get("publication_permission") is not False:
        errors.append("D05 does not grant blanket publication permission")
    if d05.get("redistribution_of_third_party_sources") is not False:
        errors.append("D05 does not permit redistribution of third-party sources")
    if d05.get("original_reconstruction_permitted") is not True:
        errors.append("D05 permits independent original reconstruction")
    if by_id.get("D06", {}).get("push_authorized") is not False:
        errors.append("D06 does not authorize a push")
    if str(payload.get("register_version", "")) >= "1.2.0":
        for decision_id in ("D07", "D08", "D09", "D10", "D11", "D12", "D13"):
            if by_id.get(decision_id, {}).get("status") != "approved":
                errors.append(f"{decision_id} is not recorded as approved")
            if by_id.get(decision_id, {}).get("individual_record_approval") is not False:
                errors.append(f"{decision_id} must not approve an individual record")
        d14 = by_id.get("D14", {})
        if d14.get("status") != "approved_with_conditions":
            errors.append("D14 must record the conditional authorization")
        for key in ("merge_authorized", "force_push_authorized", "tag_or_release_authorized", "individual_record_approval"):
            if d14.get(key) is not False:
                errors.append(f"D14 {key} must stay false")
    if str(payload.get("register_version", "")) >= "1.3.0":
        for decision_id in ("D15", "D16", "D17", "D18", "D19", "D20"):
            decision = by_id.get(decision_id, {})
            if decision.get("status") != "approved":
                errors.append(f"{decision_id} is not recorded as approved")
            if decision.get("individual_record_approval") is not False:
                errors.append(f"{decision_id} must not approve an individual record")
            if not (decision.get("owner_confirmation") or {}).get("evidence"):
                errors.append(f"{decision_id} lacks owner-confirmation evidence")
        if by_id.get("D17", {}).get("publication_permission") != "terminology_and_safe_indexes_only":
            errors.append("D17 permits terminology and safe indexes only")
        if by_id.get("D18", {}).get("agent_may_sign_or_confirm") is not False:
            errors.append("D18 must not let an agent sign or confirm a batch")
    return errors


def classify_tree(root: Path) -> tuple[list[dict[str, Any]], list[str]]:
    records: list[dict[str, Any]] = []
    errors: list[str] = []
    for path in iter_hashed_files(root):
        rel = _rel(path, root)
        try:
            meta = classify_path(rel)
        except KeyError:
            errors.append(f"unclassified path {rel}")
            continue
        errors.extend(fail_closed_errors(meta, label=rel))
        data = path.read_bytes()
        records.append(
            {
                "byte_length": len(data),
                "license": meta["license"],
                "owner": meta["owner"],
                "path": rel,
                "provenance": meta["provenance"],
                "publication_status": meta["publication_status"],
                "review_status": meta["review_status"],
                "rights_evidence": meta["rights_evidence"],
                "rights_status": meta["rights_status"],
                "sha256": _sha256(data),
                "source_id": meta["source_id"],
                "spdx": meta.get("spdx"),
            }
        )
    return records, errors


def manifest_body(records: list[dict[str, Any]], gates: dict[str, str]) -> dict[str, Any]:
    return {
        "digest_policy": "detached",
        "excluded_from_manifest_hash": list(EXCLUDED_FROM_MANIFEST_HASH),
        "exclusion_reason": "The manifest stores per-file digests. Its own digest is written only under build/evidence so it does not hash itself.",
        "files": records,
        "gates": gates,
        "ignored_prefixes": list(IGNORED_PREFIXES),
        "schema_version": "1.0.0",
        "self_rights": classify_path(MANIFEST_PATH),
    }


def verify_release_manifest(root: Path) -> list[str]:
    path = root / MANIFEST_PATH
    if not path.exists():
        if os.environ.get("MELIES_SEALING") == "1":
            return []
        return [f"missing {MANIFEST_PATH}"]
    payload = load_json(path)
    if payload.get("digest_policy") != "detached":
        return ["manifest digest policy is not detached"]
    if MANIFEST_PATH not in payload.get("excluded_from_manifest_hash", []):
        return ["manifest does not exclude itself"]
    if "manifest_sha256" in payload or "commit_sha" in payload:
        return ["manifest must not embed its own digest or a commit SHA"]
    errors: list[str] = []
    recorded = {item["path"]: item for item in payload.get("files", [])}
    live, class_errors = classify_tree(root)
    errors.extend(class_errors)
    live_map = {item["path"]: item for item in live}
    sealing = os.environ.get("MELIES_SEALING") == "1"
    if not sealing and set(recorded) != set(live_map):
        missing = sorted(set(live_map) - set(recorded))
        extra = sorted(set(recorded) - set(live_map))
        errors.append(f"manifest path mismatch missing={missing[:8]} extra={extra[:8]}")
    if not sealing:
        for rel, item in live_map.items():
            previous = recorded.get(rel)
            if previous and previous.get("sha256") != item["sha256"]:
                errors.append(f"hash drift {rel}")
            if previous:
                for field in REQUIRED_RIGHTS_FIELDS:
                    if previous.get(field) != item.get(field):
                        errors.append(f"rights drift {rel} {field}")
    errors.extend(secret_errors(root, iter_hashed_files(root)))
    errors.extend(decision_errors(root))
    for probe in (
        "sources/private/SRC-001.md",
        "build/private/src001/techniques.json",
    ):
        if probe in recorded:
            errors.append(f"private path listed in manifest: {probe}")
    return errors


def _run(root: Path, args: list[str]) -> subprocess.CompletedProcess[str]:
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    env["PYTHONPATH"] = str(root)
    return subprocess.run(
        args,
        cwd=root,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=env,
    )


def _pytest(root: Path, extra: list[str]) -> subprocess.CompletedProcess[str]:
    python = sys.executable
    return _run(root, [python, "-m", "pytest", "-q", "--tb=line", *extra])


def _clean_environment(root: Path) -> subprocess.CompletedProcess[str]:
    with tempfile.TemporaryDirectory(prefix="melies-clean-") as temp:
        dest = Path(temp) / "repo"
        dest.mkdir()
        for path in iter_hashed_files(root):
            target = dest / path.relative_to(root)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, target)
        manifest = root / MANIFEST_PATH
        if manifest.exists():
            target = dest / MANIFEST_PATH
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(manifest, target)
        result = _pytest(dest, ["-m", "not private"])
        if result.returncode != 0:
            return result
        # CI validates after the tests ran. A test must not leave a tracked file different from its manifest hash.
        return _validate_clean_copy(dest, result)


def _validate_clean_copy(dest: Path, tested: subprocess.CompletedProcess[str]) -> subprocess.CompletedProcess[str]:
    validated = _run(dest, [sys.executable, "-m", "engine", "validate"])
    return validated if validated.returncode != 0 else tested


def _ignore_errors(root: Path) -> list[str]:
    probes = [
        "sources/private/SRC-001.md",
        "sources/private/SRC-002.txt",
        "build/private/src001/techniques.json",
        "挑選模板與技法.txt",
        "AI武打影片製作技法與Prompt.txt",
    ]
    errors: list[str] = []
    for name in root.glob("Melies Cinematic Techniques*"):
        probes.append(name.name)
    for probe in probes:
        if probe.startswith("Melies") and not (root / probe).exists():
            continue
        result = subprocess.run(["git", "check-ignore", "-q", "--", probe], cwd=root)
        if result.returncode != 0:
            errors.append(f"not ignored: {probe}")
    return errors


def write_release_outputs(root: Path, gates: dict[str, str], security_errors: list[str]) -> dict[str, Any]:
    records, class_errors = classify_tree(root)
    security_errors = [*security_errors, *class_errors, *secret_errors(root, iter_hashed_files(root))]
    ok = not security_errors and all(value == "PASS" for value in gates.values())
    dump_text(
        root / "reports" / "publication-security-audit.md",
        "\n".join(
            [
                "# Publication security audit",
                "",
                f"Result: {'PASS' if not security_errors else 'FAIL'}",
                "",
                "Private locators, credentials, and unknown-rights licenses were scanned.",
                "Detector source may name a host in order to reject it. Full locator URLs fail the scan.",
                "D05 does not grant blanket publication permission.",
                "",
                "## Findings",
                "",
                *(security_errors or ["- none"]),
                "",
            ]
        ),
    )
    dump_text(
        root / "reports" / "precommit-audit.md",
        "\n".join(
            [
                "# Pre-commit audit",
                "",
                "The manifest hash excludes reports/release-manifest.json.",
                "Its detached digest is stored only in build/evidence after sealing.",
                "This file does not record a commit SHA. That value is captured after commit, outside the commit.",
                "",
                "## Gates",
                "",
                *[f"- {name}: {status}" for name, status in sorted(gates.items())],
                "",
                f"Security findings: {len(security_errors)}",
                "",
                "Staging must list manifest paths explicitly. git add . and git add -A are not used.",
                "",
            ]
        ),
    )
    if not ok:
        return {"ok": False, "errors": security_errors}
    # Reports above are now part of the hashed tree. Classify again so their hashes are included.
    records, class_errors = classify_tree(root)
    if class_errors:
        return {"ok": False, "errors": class_errors}
    body = manifest_body(records, gates)
    dump_json(root / MANIFEST_PATH, body)
    digest = _sha256((root / MANIFEST_PATH).read_bytes())
    evidence = root / "build" / "evidence"
    evidence.mkdir(parents=True, exist_ok=True)
    (evidence / "release-manifest.sha256").write_text(digest + "\n", encoding="utf-8", newline="\n")
    mismatches = verify_release_manifest(root)
    return {"detached_manifest_sha256": digest, "errors": mismatches, "file_count": len(records) + 1, "ok": not mismatches}


def _status(ok: bool) -> str:
    return "PASS" if ok else "FAIL"


def _dist_hashes(root: Path) -> dict[str, str]:
    hashes: dict[str, str] = {}
    for path in (root / "dist").rglob("*"):
        if path.is_file():
            hashes[_rel(path, root)] = _sha256(path.read_bytes())
    hashes["llms.txt"] = _sha256((root / "llms.txt").read_bytes())
    return hashes


def _source_bytes_match(root: Path) -> bool:
    registry = load_json(root / "sources" / "registry.json")
    for source in registry["sources"]:
        raw = (root / str(source["private_copy"])).read_bytes()
        if _sha256(raw) != source["sha256"]:
            return False
        errors = fail_closed_errors(source, label=str(source["source_id"]))
        if errors or source.get("license") not in (None, ""):
            return False
    return True


def _write_process_evidence(root: Path, name: str, result: subprocess.CompletedProcess[str]) -> None:
    evidence = root / "build" / "evidence"
    evidence.mkdir(parents=True, exist_ok=True)
    text = result.stdout + "\n" + result.stderr
    (evidence / name).write_bytes(text.replace("\r\n", "\n").encode("utf-8"))


def execute_release_audit(root: Path) -> dict[str, Any]:
    """Run the local gates, write reports, then seal the manifest."""
    os.environ["MELIES_SEALING"] = "1"
    try:
        audit = run_audit(root, root / "sources" / "private")
        first_index = build_public(root)
        before = _dist_hashes(root)
        second_index = build_public(root)
        deterministic = first_index == second_index and before == _dist_hashes(root)
        pytest_result = _pytest(root, [])
        _write_process_evidence(root, "pytest-sealing.txt", pytest_result)
        clean_result = _clean_environment(root)
        _write_process_evidence(root, "pytest-clean-sealing.txt", clean_result)
    finally:
        os.environ.pop("MELIES_SEALING", None)

    leaked = public_leak_errors(root)
    secrets = secret_errors(root, iter_hashed_files(root))
    _records, class_errors = classify_tree(root)
    decisions = decision_errors(root)
    ignored = _ignore_errors(root)
    sources_ok = audit.get("ok") is True and _source_bytes_match(root)
    tests_ok = pytest_result.returncode == 0
    clean_ok = clean_result.returncode == 0
    gates = {
        "automated_tests": _status(tests_ok),
        "clean_environment": _status(clean_ok),
        "deterministic_rebuild": _status(deterministic),
        "inventory": _status(not class_errors),
        "leak_prevention": _status(not leaked and not ignored),
        "owner_decision_register": _status(not decisions),
        "private_workflow": _status(tests_ok and sources_ok),
        "public_private_isolation": _status(tests_ok and not leaked),
        "publication_security": _status(not secrets and not leaked and not ignored),
        "rights_classification": _status(not class_errors),
        "schema_validation": _status(tests_ok),
        "secret_scan": _status(not secrets),
        "source_integrity": _status(sources_ok),
    }
    dump_text(
        root / "reports" / "clean-environment-test.md",
        "\n".join(
            [
                "# Clean environment test",
                "",
                "A temporary copy received only the publication files.",
                "Private sources and build outputs were not copied.",
                "The command was `python -m pytest -q -m \"not private\"`.",
                "",
                f"Exit code: {clean_result.returncode}",
                "",
                "Full process output stays in build/evidence and is not part of this report.",
                "",
            ]
        ),
    )
    dump_text(
        root / "reports" / "private-workflow-validation.md",
        "\n".join(
            [
                "# Private workflow validation",
                "",
                "The full suite includes the private re-audit and leak check.",
                "Source labels from that run are not copied into this report.",
                "",
                f"Pytest exit code: {pytest_result.returncode}",
                f"Audit ok: {audit.get('ok')}",
                f"Observed rows: {audit.get('src001', {}).get('observed_rows')}",
                f"Declared sum: {audit.get('src001', {}).get('declared_sum')}",
                f"Approved public records: {audit.get('approved_public_records')}",
                "",
            ]
        ),
    )
    security = [*secrets, *leaked, *ignored, *class_errors, *decisions]
    sealed = write_release_outputs(root, gates, security)
    if not sealed.get("ok"):
        return {**sealed, "gates": gates}
    confirm = _pytest(root, [])
    clean_confirm = _clean_environment(root)
    _write_process_evidence(root, "pytest-confirm.txt", confirm)
    _write_process_evidence(root, "pytest-clean-confirm.txt", clean_confirm)
    confirmed = confirm.returncode == 0 and clean_confirm.returncode == 0 and not verify_release_manifest(root)
    evidence = root / "build" / "evidence"
    (evidence / "post-seal-tests.txt").write_text(
        f"pytest {confirm.returncode}\nclean {clean_confirm.returncode}\nconfirmed {confirmed}\n",
        encoding="utf-8",
        newline="\n",
    )
    return {
        **sealed,
        "clean_exit_code": clean_confirm.returncode,
        "gates": gates,
        "post_seal_ok": confirmed,
        "pytest_exit_code": confirm.returncode,
    }


def staged_path_errors(root: Path) -> list[str]:
    output = subprocess.check_output(["git", "diff", "--cached", "--name-only"], cwd=root, text=True)
    staged = sorted(line.replace("\\", "/") for line in output.splitlines() if line.strip())
    expected = staging_paths(root)
    if staged != expected:
        missing = sorted(set(expected) - set(staged))
        extra = sorted(set(staged) - set(expected))
        return [f"staged mismatch missing={missing[:12]} extra={extra[:12]}"]
    return verify_release_manifest(root)
