# SPDX-License-Identifier: Apache-2.0
"""Rights classification. Unknown rights fail closed and never receive a license."""

from __future__ import annotations

from typing import Any

from engine.legacy_rights import ORIGINAL_KNOWLEDGE, RESTRICTED_PUBLISHED

OWNER = "Eliyah Oren"
PROJECT = "PROJECT"

REQUIRED_RIGHTS_FIELDS = (
    "owner",
    "source_id",
    "provenance",
    "rights_status",
    "license",
    "publication_status",
    "review_status",
    "rights_evidence",
)

THIRD_PARTY_RIGHTS: dict[str, Any] = {
    "license": None,
    "owner": None,
    "provenance": "local_unapproved_source",
    "publication_status": "withheld",
    "review_status": "pending_d05",
    "rights_evidence": None,
    "rights_status": "unknown",
}


def unlicensed_fields(
    source_id: str,
    provenance: str,
    publication_status: str = "unlicensed_structural_metadata",
) -> dict[str, Any]:
    """Metadata for third-party-derived records. License stays null until D05."""
    return {
        "license": None,
        "owner": None,
        "provenance": provenance,
        "publication_status": publication_status,
        "review_status": "pending_d05",
        "rights_evidence": None,
        "rights_status": "unknown",
        "source_id": source_id,
    }


def _record(**overrides: Any) -> dict[str, Any]:
    base = {
        "license": None,
        "owner": None,
        "provenance": None,
        "publication_status": None,
        "review_status": None,
        "rights_evidence": None,
        "rights_status": None,
        "source_id": None,
    }
    base.update(overrides)
    return base


def _software(provenance: str = "authored_for_this_repository") -> dict[str, Any]:
    return _record(
        license="Apache-2.0",
        owner=OWNER,
        provenance=provenance,
        publication_status="licensed_publication",
        review_status="verified_project_owned",
        rights_evidence="D03",
        rights_status="project_owned",
        source_id=PROJECT,
        spdx="Apache-2.0",
    )


def _knowledge(provenance: str = "authored_for_this_repository") -> dict[str, Any]:
    return _record(
        license="CC-BY-4.0",
        owner=OWNER,
        provenance=provenance,
        publication_status="licensed_publication",
        review_status="verified_project_owned",
        rights_evidence="D04",
        rights_status="project_owned",
        source_id=PROJECT,
        spdx="CC-BY-4.0",
    )


def _unlicensed(source_id: str, provenance: str) -> dict[str, Any]:
    return _record(
        license=None,
        owner=None,
        provenance=provenance,
        publication_status="unlicensed_structural_metadata",
        review_status="pending_d05",
        rights_evidence=None,
        rights_status="unknown",
        source_id=source_id,
        spdx=None,
    )


def _license_text(owner: str, source_id: str, evidence: str, spdx: str) -> dict[str, Any]:
    return _record(
        license=None,
        owner=owner,
        provenance="official_license_text_reproduced",
        publication_status="license_text_reproduction",
        review_status="official_text",
        rights_evidence=evidence,
        rights_status="license_text",
        source_id=source_id,
        spdx=spdx,
    )


def classify_path(rel: str) -> dict[str, Any]:
    """Return rights metadata for one repo-relative path. Unclassified paths fail closed."""
    path = rel.replace("\\", "/")
    if path in {"LICENSE", "LICENSES/Apache-2.0.txt"}:
        return _license_text(
            "Apache Software Foundation",
            "Apache-2.0",
            "Apache-2.0 redistribution requirement",
            "Apache-2.0",
        )
    if path == "LICENSES/CC-BY-4.0.txt":
        return _license_text(
            "Creative Commons",
            "CC-BY-4.0",
            "official CC BY 4.0 legal code",
            "CC-BY-4.0",
        )
    if path.startswith("styles/") or path == "dist/styles.json":
        return _unlicensed("SRC-002", "source_identity_label_unlicensed")
    if path.startswith("prompts/masters/") or path.startswith("prompts/templates/"):
        return _unlicensed("SRC-002", "source_pointer_body_withheld")
    if path == "sources/registry.json":
        return _unlicensed("SRC-001,SRC-002", "source_registry_rights_unknown")
    if path.startswith("knowledge/"):
        source = "SRC-001" if "taxonomy" in path or path.endswith("aliases.json") or "techniques/" in path else "SRC-002"
        return _unlicensed(source, "source_structure_or_counts_only")
    if path.startswith("reports/ingestion-audit"):
        return _software("project_audit_record_without_source_wording")
    if path in ORIGINAL_KNOWLEDGE:
        return _knowledge("previously_registered_project_original")
    if path in RESTRICTED_PUBLISHED:
        digest, evidence = RESTRICTED_PUBLISHED[path]
        return _record(
            provenance="historical_existing_public_bytes_only",
            rights_status="restricted", publication_status="existing_publication_only",
            review_status="no_new_license_or_distribution_scope",
            rights_evidence=evidence, source_id="LEGACY-PINNED",
            spdx=None,
        )
    if path == "raw/manifest.json":
        return _software("project_authored_registry_metadata_only")
    if path == "raw/viral-concept-engine.txt":
        return _knowledge("project_original_viral_concept_operators")
    if path == "raw/viral-engine.txt" or path.startswith("viral-narrative-engine/"):
        return _knowledge("project_original_viral_narrative_design")
    if path == "raw/camera-lens-engine.txt":
        return _knowledge("project_original_camera_lens")
    if path == "raw/optigram-engine.txt":
        return _knowledge("project_original_optigram_design")
    if path in {"frameworks/optigram/render_poc.py", "frameworks/optigram/measure_poc.py"}:
        return _software("project_original_optigram_validation")
    if path in {"frameworks/previsgram/previs.py", "frameworks/previsgram/project_blender.py",
                "frameworks/previsgram/render.py", "frameworks/previsgram/melies_bridge.py",
                "frameworks/previsgram/test_previs.py"}:
        return _software()
    if path.startswith("frameworks/") or path.startswith("prompts/modules/") or path.startswith("evals/"):
        return _knowledge()
    if path.startswith("tests/fixtures/"):
        return _knowledge("synthetic_or_structural_fixture")
    if path in {"llms.txt", "dist/llms-full.txt"} or path.startswith("dist/categories/") or path in {
        "dist/index.json",
        "dist/techniques.json",
    }:
        return _knowledge("generated_project_owned_export")
    if path.startswith("engine/") or path.startswith("scripts/") or path.startswith("tests/") or path.startswith("schemas/") or path.startswith(".github/") or path.startswith("docs/") or path.startswith("adapters/") or path.startswith(".cursor/"):
        return _software()
    if path in {
        ".gitignore",
        "pyproject.toml",
        "NOTICE",
        "README.md",
        "README.zh-TW.md",
        "AGENTS.md",
        "CHANGELOG.md",
        "MELIES_CURSOR_AGENT_HANDOFF.md",
        "reports/pm-acceptance.md",
        "reports/pm-acceptance-v0.1.1.md",
        "reports/precommit-audit.md",
        "reports/publication-security-audit.md",
        "reports/clean-environment-test.md",
        "reports/private-workflow-validation.md",
        "reports/owner-decision-register.json",
        "reports/release-manifest.json",
    }:
        return _software("project_documentation_or_legal_text")
    raise KeyError(path)


def fail_closed_errors(record: dict[str, Any], *, label: str) -> list[str]:
    errors: list[str] = []
    for field in REQUIRED_RIGHTS_FIELDS:
        if field not in record:
            errors.append(f"{label} missing {field}")
    rights = record.get("rights_status")
    license_name = record.get("license")
    publication = record.get("publication_status")
    if rights in (None, "", "unknown", "missing"):
        if license_name not in (None, ""):
            errors.append(f"{label} unknown rights cannot carry license {license_name}")
        if publication == "licensed_publication":
            errors.append(f"{label} unknown rights cannot be licensed_publication")
    if license_name == "Apache-2.0":
        if rights != "project_owned" or record.get("rights_evidence") != "D03":
            errors.append(f"{label} Apache-2.0 requires project_owned and D03")
    elif license_name == "CC-BY-4.0":
        if rights != "project_owned" or record.get("rights_evidence") != "D04":
            errors.append(f"{label} CC-BY-4.0 requires project_owned and D04")
    elif license_name not in (None, ""):
        errors.append(f"{label} unsupported license {license_name}")
    if rights == "project_owned" and license_name not in {"Apache-2.0", "CC-BY-4.0"}:
        errors.append(f"{label} project-owned content needs an approved license")
    if rights == "restricted":
        if license_name not in (None, "") or publication != "existing_publication_only":
            errors.append(f"{label} restricted historical bytes cannot receive a blanket license or broader publication")
    if rights == "license_text" and publication != "license_text_reproduction":
        errors.append(f"{label} license text must stay a reproduction, not a relicensed work")
    if rights not in {None, "", "unknown", "missing", "project_owned", "license_text", "restricted"}:
        errors.append(f"{label} unsupported rights_status {rights}")
    if publication == "licensed_publication" and license_name in (None, ""):
        errors.append(f"{label} licensed publication needs a license")
    return errors
