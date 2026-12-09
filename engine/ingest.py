# SPDX-License-Identifier: Apache-2.0
"""Local ingestion. Public artifacts contain counts, ranges, and hashes only."""

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any

from engine.constants import CANDIDATE_RANGES, CATEGORIES, SUPPLIED_PUBLIC_URL
from engine.jsonio import dump_json, dump_text, load_json
from engine.rights import unlicensed_fields
from engine.skeletons import taxonomy_document, write_style_skeletons
from engine.src001 import parse_src001
from engine.src002 import extract_master_text, guide_bullets, segment_src002

_SRC002_NAME = "挑選模板與技法.txt"


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _newline_kind(data: bytes) -> str:
    crlf = data.count(b"\r\n")
    lf = data.count(b"\n")
    if crlf and lf == crlf:
        return "crlf"
    if crlf and lf != crlf:
        return "mixed"
    if lf:
        return "lf"
    return "none"


def _decode(data: bytes) -> tuple[str, str, list[str], list[bytes]]:
    if data.startswith(b"\xef\xbb\xbf"):
        raw = data[3:]
        encoding = "utf-8-bom"
    else:
        raw = data
        encoding = "utf-8"
    parts = raw.splitlines(keepends=True)
    lines = [part.decode("utf-8").removesuffix("\r\n").removesuffix("\n").removesuffix("\r") for part in parts]
    return encoding, data.decode("utf-8-sig"), lines, parts


def _find_src001(root: Path) -> Path | None:
    matches = [
        path
        for path in root.iterdir()
        if path.is_file() and path.suffix.lower() == ".md" and "424" in path.name and "HANDOFF" not in path.name.upper()
    ]
    if len(matches) > 1:
        raise RuntimeError("multiple SRC-001 candidates at repo root")
    return matches[0] if matches else None


def _materialize(origin: Path | None, dest: Path) -> Path:
    if origin is None:
        if not dest.exists():
            raise FileNotFoundError(f"missing source for {dest.name}")
        return dest
    data = origin.read_bytes()
    if dest.exists() and origin.resolve() != dest.resolve() and dest.read_bytes() != data:
        raise RuntimeError(f"refusing to overwrite differing private copy: {dest.name}")
    if origin.resolve() != dest.resolve():
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
    return dest


def _assign_ids(rows: list[dict[str, Any]], persisted: dict[str, Any]) -> None:
    by_fp: dict[str, str] = persisted.setdefault("technique_by_fingerprint", {})
    row_by_fp: dict[str, str] = persisted.setdefault("source_row_by_fingerprint", {})
    next_by_prefix: dict[str, int] = persisted.setdefault("next_by_prefix", {})
    next_row = int(persisted.get("next_source_row", 1))
    for row in rows:
        fingerprint = str(row["fingerprint"])
        if fingerprint in by_fp:
            row["technique_id"] = by_fp[fingerprint]
            row["source_row_id"] = row_by_fp[fingerprint]
            continue
        prefix = str(row["category_id"])
        number = int(next_by_prefix.get(prefix, 1))
        technique_id = f"{prefix}-{number:04d}"
        source_row_id = f"SRC-001-R{next_row:04d}"
        next_by_prefix[prefix] = number + 1
        next_row += 1
        by_fp[fingerprint] = technique_id
        row_by_fp[fingerprint] = source_row_id
        row["technique_id"] = technique_id
        row["source_row_id"] = source_row_id
    persisted["next_source_row"] = next_row


def _technique_record(row: dict[str, Any]) -> dict[str, Any]:
    return {
        "aliases": [],
        "category_id": row["category_id"],
        "id": row["technique_id"],
        "name_en": row["name_en"],
        "name_zh_tw": row["name_zh_tw"],
        "prompt_fragment": row["prompt_fragment"],
        "related_ids": [],
        "review_status": "pending",
        "rights_status": "unknown",
        "source_refs": [
            {
                "line_end": row["line_end"],
                "line_start": row["line_start"],
                "rights_status": "unknown",
                "sha256": row["file_sha256"],
                "source_id": "SRC-001",
                "url": row["url"],
            }
        ],
        "source_row_id": row["source_row_id"],
        "subheading": row["subheading"],
        "unresolved": {
            "slash_group": row["slash_group"],
            "split_decision": "pending" if row["slash_group"] else "not_applicable",
            "token_count": row["slash_token_count"],
        },
        "variants": [],
    }


def _link_supplement(rows: list[dict[str, Any]], bullets: list[dict[str, Any]], persisted: dict[str, Any]) -> dict[str, Any]:
    en_index: dict[str, list[str]] = {}
    zh_index: dict[str, list[str]] = {}
    token_index: dict[str, list[str]] = {}
    for row in rows:
        en_index.setdefault(str(row["name_en"]).casefold(), []).append(str(row["technique_id"]))
        zh_index.setdefault(str(row["name_zh_tw"]), []).append(str(row["technique_id"]))
        if row["slash_group"]:
            for token in str(row["name_en"]).split("/"):
                cleaned = token.strip()
                if len(cleaned) >= 2:
                    token_index.setdefault(cleaned.casefold(), []).append(str(row["technique_id"]))

    ext_by_key: dict[str, str] = persisted.setdefault("extension_by_key", {})
    next_ext = int(persisted.get("next_extension", 1))
    linked: list[dict[str, Any]] = []
    seen_ext: set[str] = set()
    for bullet in bullets:
        label = str(bullet["label"]).strip()
        key = label.casefold() if bullet["label_kind"] == "en" else label
        matches = en_index.get(key, []) if bullet["label_kind"] == "en" else zh_index.get(label, [])
        status = "candidate_extension"
        technique_id = None
        if len(matches) == 1:
            status = "proposed_equivalent"
            technique_id = matches[0]
        elif len(matches) > 1:
            status = "ambiguous"
        else:
            group_hits = token_index.get(key, [])
            unique_groups = sorted(set(group_hits))
            if len(unique_groups) == 1:
                status = "unresolved_group_member"
                technique_id = unique_groups[0]
            elif len(unique_groups) > 1:
                status = "ambiguous"
        extension_id = None
        if status == "candidate_extension":
            ext_key = f"{bullet['role']}|{key}"
            if ext_key not in ext_by_key:
                extension_id = f"EXT-{next_ext:04d}"
                next_ext += 1
                ext_by_key[ext_key] = extension_id
            extension_id = ext_by_key[ext_key]
            seen_ext.add(extension_id)
        linked.append(
            {
                "counted_in_declared_424": False,
                "extension_id": extension_id,
                "label": label,
                "line": bullet["line"],
                "occurrence": bullet["occurrence"],
                "proposed_technique_id": technique_id,
                "rights_status": "unknown",
                "role": bullet["role"],
                "status": status,
            }
        )
    persisted["next_extension"] = next_ext
    counts = {
        "ambiguous": sum(1 for item in linked if item["status"] == "ambiguous"),
        "candidate_extension_ids": len(seen_ext),
        "candidate_extension_occurrences": sum(1 for item in linked if item["status"] == "candidate_extension"),
        "occurrences": len(bullets),
        "proposed_equivalent": sum(1 for item in linked if item["status"] == "proposed_equivalent"),
        "unresolved_group_member": sum(1 for item in linked if item["status"] == "unresolved_group_member"),
    }
    return {"counts": counts, "links": linked}


def _segment_at(segments: list[dict[str, Any]], line_no: int) -> dict[str, Any] | None:
    for segment in segments:
        if int(segment["line_start"]) <= line_no <= int(segment["line_end"]):
            return segment
    return None


def _candidate_report(segments: list[dict[str, Any]]) -> list[dict[str, Any]]:
    report: list[dict[str, Any]] = []
    for candidate in CANDIDATE_RANGES:
        start_line = int(candidate["line_start"])
        end_line = int(candidate["line_end"])
        start_segment = _segment_at(segments, start_line)
        end_segment = _segment_at(segments, end_line)
        report.append(
            {
                "candidate_line_end": end_line,
                "candidate_line_start": start_line,
                "covered": start_segment is not None and end_segment is not None,
                "end_aligned": bool(end_segment and int(end_segment["line_end"]) == end_line),
                "end_segment_kind": None if end_segment is None else end_segment["kind"],
                "end_segment_line_end": None if end_segment is None else end_segment["line_end"],
                "name": candidate["name"],
                "start_aligned": bool(start_segment and int(start_segment["line_start"]) == start_line),
                "start_segment_kind": None if start_segment is None else start_segment["kind"],
                "start_segment_line_start": None if start_segment is None else start_segment["line_start"],
                "start_style_id": None if start_segment is None else start_segment.get("style_id"),
            }
        )
    return report


def _public_category(item: dict[str, Any]) -> dict[str, Any]:
    return {
        "category_id": item["category_id"],
        "declared_count": item["declared_count"],
        "delta_declared_minus_naive": item["delta_declared_minus_naive"],
        "delta_declared_minus_observed": item["delta_declared_minus_observed"],
        "expected_observed": item["expected_observed"],
        "heading_line": item["heading_line"],
        "naive_label_sum": item["naive_label_sum"],
        "naive_slash_extra": item["naive_slash_extra"],
        "observed_bullet_rows": item["observed_bullet_rows"],
        "slash_rows": item["slash_rows"],
        "slug": item["slug"],
    }


def _audit_markdown(audit: dict[str, Any]) -> str:
    src1 = audit["src001"]
    src2 = audit["src002"]
    lines = [
        "# Ingestion audit",
        "",
        "Counts, ranges, hashes, and rights status only. Source wording is withheld.",
        "",
        "## SRC-001",
        "",
        f"- Logical lines: {src1['logical_lines']}",
        f"- Categories: {src1['category_count']}",
        f"- Declared heading sum: {src1['declared_sum']}",
        f"- Observed bullet rows: {src1['observed_rows']}",
        f"- Heading gap: {src1['gap']}",
        f"- Slash rows left unsplit: {src1['slash_rows']}",
        f"- Naive extra labels inside slash rows: {src1['naive_slash_extra']}",
        f"- Naive label sum: {src1['naive_label_sum']}",
        f"- Slash reconciliation: {src1['slash_reconciliation']}",
        f"- Canonical IDs assigned one-per-row: {src1['canonical_ids']}",
        "- Unique-technique claim: none. 424 is a heading sum, not an ID count.",
        f"- Approved aliases: {src1['approved_alias_count']}",
        f"- Approved variants: {src1['approved_variant_count']}",
        f"- Quarantine: {src1['quarantine_count']}",
        f"- Unaccounted bullet-like lines: {src1['unaccounted_bullet_like_lines']}",
        "",
        "| Category | Declared | Observed | Slash rows | Naive extra | Declared minus naive |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for item in src1["per_category"]:
        lines.append(
            f"| {item['category_id']} | {item['declared_count']} | {item['observed_bullet_rows']} | "
            f"{item['slash_rows']} | {item['naive_slash_extra']} | {item['delta_declared_minus_naive']} |"
        )
    lines.extend(
        [
            "",
            "The heading gap is unresolved at row level. Naive slash expansion is not equal to that gap, and at least one zero-gap category still contains a slash, so slashes were not promoted to technique IDs.",
            "",
            "## SRC-002",
            "",
            f"- Logical lines: {src2['logical_lines']}",
            f"- Lines accounted: {src2['lines_accounted']}",
            f"- Gaps: {src2['gap_count']}",
            f"- Overlaps: {src2['overlap_count']}",
            f"- Style identities: {src2['style_identity_count']}",
            f"- Style segments: {src2['style_segment_count']}",
            f"- STY-10 occurrences retained: {src2['sty10_occurrences']}",
            f"- Preferred master: {src2['preferred_master']}",
            f"- Unlisted locator withheld: {src2['unlisted_locator_withheld']}",
            "",
            "### Duplicate pairs",
            "",
        ]
    )
    for pair in src2["duplicate_pairs"]:
        topic_note = ""
        if "topic_rows_classification" in pair:
            topic_note = f"; numbered topic rows {pair['topic_rows_classification']}"
        lines.append(
            f"- {pair['pair']}: {pair['classification']}; retained both; first diff line {pair['first_diff_line']}{topic_note}"
        )
    lines.extend(["", "### Legacy numbering conflicts", ""])
    for item in src2["legacy_conflicts"]:
        lines.append(
            f"- {item['style_id']} occurrence {item['occurrence']} legacy {item['legacy_number']} at line {item['line_start']}"
        )
    lines.extend(["", "### Candidate windows", ""])
    for item in src2["candidate_windows"]:
        lines.append(
            f"- {item['name']}: covered={item['covered']} start_aligned={item['start_aligned']} end_aligned={item['end_aligned']} "
            f"segment={item['start_segment_kind']} {item['start_segment_line_start']}-{item['end_segment_line_end']}"
        )
    lines.extend(
        [
            "",
            "Alignment misses are neighboring preamble or blank lines kept with the adjacent segment. They are still inside exactly one segment.",
            "",
            f"Rights default: {audit['rights_status']}. Approved public source records: {audit['approved_public_records']}.",
            "",
        ]
    )
    return "\n".join(lines)


def _src003_registry(root: Path) -> dict[str, Any]:
    path = root / "sources" / "private" / "SRC-003.txt"
    data = path.read_bytes()
    return {
        "byte_length": len(data),
        "committed": False,
        "encoding": "utf-8",
        "logical_lines": len(data.decode("utf-8").splitlines()),
        "newline": _newline_kind(data),
        "private_copy": "sources/private/SRC-003.txt",
        "sha256": _sha256(data),
        "topic": "fictional_action_choreography_and_tool_notes",
        "url": None,
        **unlicensed_fields("SRC-003", "local_unapproved_source", "withheld"),
    }


def run_audit(root: Path, source_dir: Path) -> dict[str, Any]:
    private = source_dir
    private.mkdir(parents=True, exist_ok=True)
    src001_path = _materialize(_find_src001(root), private / "SRC-001.md")
    src002_origin = root / _SRC002_NAME
    src002_path = _materialize(src002_origin if src002_origin.exists() else None, private / "SRC-002.txt")

    src001_bytes = src001_path.read_bytes()
    src002_bytes = src002_path.read_bytes()
    src001_sha = _sha256(src001_bytes)
    src002_sha = _sha256(src002_bytes)
    src001_encoding, src001_text, _src001_lines, _ = _decode(src001_bytes)
    src002_encoding, _src002_text, src002_lines, src002_parts = _decode(src002_bytes)
    supplied_url = SUPPLIED_PUBLIC_URL if "melies.co/cinematic-techniques" in src001_text else None
    parsed = parse_src001(src001_text, file_sha256=src001_sha, url=supplied_url)

    map_path = root / "build" / "private" / "id-map.json"
    persisted: dict[str, Any] = load_json(map_path) if map_path.exists() else {"version": 1}
    _assign_ids(parsed["rows"], persisted)
    techniques = [_technique_record(row) for row in parsed["rows"]]

    segmented = segment_src002(src002_lines, src002_parts, check_expected=True)
    bullets = guide_bullets(src002_lines, segmented["segments"])
    linked = _link_supplement(parsed["rows"], bullets, persisted)
    dump_json(map_path, persisted)

    build_root = root / "build" / "private"
    dump_json(build_root / "src001" / "techniques.json", techniques)
    dump_json(
        build_root / "src001" / "summary.json",
        {key: value for key, value in parsed.items() if key != "rows"},
    )
    dump_json(build_root / "src002" / "supplementary.json", linked["links"])
    dump_json(build_root / "src002" / "segments.json", segmented["segments"])

    style_segments = [item for item in segmented["segments"] if item["kind"] == "style"]
    masters: dict[str, Any] = {}
    for segment in style_segments:
        for master in segment.get("masters") or []:
            body = extract_master_text(src002_lines, int(master["line_start"]), int(master["line_end"]))
            version = str(master["version"])
            dump_text(build_root / "prompts" / "masters" / f"{version.lower()}.txt", body)
            masters[version] = {
                "body_included": False,
                "byte_sha256": hashlib.sha256(body.encode("utf-8")).hexdigest(),
                "canonical": False,
                "line_end": master["line_end"],
                "line_start": master["line_start"],
                "preferred": False,
                "style_id": "STY-11",
                "version": version,
            }

    refs_by_style: dict[str, list[str]] = {}
    template_entries: list[dict[str, Any]] = []
    for segment in style_segments:
        style_id = str(segment["style_id"])
        template_id = str(segment["template_id"])
        refs_by_style.setdefault(style_id, []).append(template_id)
        template_entries.append(
            {
                "body_included": False,
                "canonical": False,
                "id": template_id,
                "occurrence": segment["occurrence"],
                "review_status": "withheld",
                "rights_status": "unknown",
                "source_ref": {
                    "line_end": segment["line_end"],
                    "line_start": segment["line_start"],
                    "rights_status": "unknown",
                    "sha256": segment["byte_sha256"],
                    "source_id": "SRC-002",
                    "url": None,
                },
                "style_id": style_id,
                "version_token": None,
            }
        )
        withheld = unlicensed_fields("SRC-002", "source_pointer_body_withheld", "withheld")
        withheld.pop("review_status")
        template_entries[-1].update(withheld)
    if "STY-11" in refs_by_style:
        refs_by_style["STY-11"].extend(["MASTER-V17", "MASTER-V16"])
    write_style_skeletons(root, refs_by_style)

    legacy_conflicts = [
        {
            "legacy_number": segment["legacy_number"],
            "line_start": segment["line_start"],
            "numbering_conflict": segment["numbering_conflict"],
            "occurrence": segment["occurrence"],
            "style_id": segment["style_id"],
            "template_id": segment["template_id"],
        }
        for segment in style_segments
        if segment.get("numbering_conflict")
    ]
    legacy_groups: dict[str, list[str]] = {}
    for segment in style_segments:
        number = segment.get("legacy_number")
        if number:
            legacy_groups.setdefault(str(number), []).append(str(segment["style_id"]))
    legacy_collisions = [
        {"legacy_number": number, "style_ids": sorted(set(style_ids))}
        for number, style_ids in sorted(legacy_groups.items())
        if len(set(style_ids)) > 1
    ]

    observed_by_id = {str(item["category_id"]): int(item["observed_bullet_rows"]) for item in parsed["per_category"]}
    dump_json(root / "knowledge" / "taxonomy.json", taxonomy_document(observed_by_id))
    dump_json(
        root / "knowledge" / "aliases.json",
        {
            "aliases": [],
            "approved_alias_count": 0,
            "approved_variant_count": 0,
            "canonical_ids_one_per_source_row": parsed["observed_rows"],
            "declared_heading_sum": parsed["declared_sum"],
            "heading_gap": parsed["gap"],
            "naive_slash_extra_labels": parsed["naive_slash_extra"],
            "observed_bullet_rows": parsed["observed_rows"],
            "schema_version": "1.0.0",
            "slash_reconciliation": "unresolved",
            "slash_rows_pending": parsed["slash_rows"],
            "unique_technique_claim": None,
            "variants": [],
            **unlicensed_fields("SRC-001", "source_structure_or_counts_only"),
        },
    )
    dump_json(
        root / "knowledge" / "techniques" / "catalog.json",
        {
            "approved_count": 0,
            "declared_heading_sum": parsed["declared_sum"],
            "note": "Unknown-rights source rows are withheld. The canonical ID count is one ID per source row and is not a uniqueness claim.",
            "records": [],
            "representation": "json",
            "schema_version": "1.0.0",
            "unique_technique_claim": None,
            "withheld_row_count": parsed["observed_rows"],
            **unlicensed_fields("SRC-001", "source_structure_or_counts_only", "withheld"),
        },
    )

    guide_sections = []
    for segment in segmented["segments"]:
        if segment["kind"] != "guide":
            continue
        for section in segment.get("sections") or []:
            guide_sections.append(
                {
                    "bullet_count": section["bullet_count"],
                    "line_end": section["line_end"],
                    "line_start": section["line"],
                    "occurrence": segment.get("occurrence"),
                    "role": section["role"],
                }
            )
    dump_json(
        root / "knowledge" / "supplementary" / "index.json",
        {
            "candidate_extension_ids_are_not_part_of_424": True,
            "link_counts": linked["counts"],
            "schema_version": "1.0.0",
            "sections": guide_sections,
            **unlicensed_fields("SRC-002", "source_structure_or_counts_only", "withheld"),
        },
    )

    master_entries = []
    for version in ("V17", "V16"):
        master = masters[version]
        entry = {
            "body_included": False,
            "canonical": False,
            "id": f"MASTER-{version}",
            "preferred": False,
            "review_status": "withheld",
            "rights_status": "unknown",
            "source_ref": {
                "line_end": master["line_end"],
                "line_start": master["line_start"],
                "rights_status": "unknown",
                "sha256": master["byte_sha256"],
                "source_id": "SRC-002",
                "url": None,
            },
            "style_id": "STY-11",
            "version": version,
        }
        withheld = unlicensed_fields("SRC-002", "source_pointer_body_withheld", "withheld")
        withheld.pop("review_status")
        entry.update(withheld)
        master_entries.append(entry)
        dump_json(root / "prompts" / "masters" / f"{version.lower()}.json", entry)
    dump_json(
        root / "prompts" / "masters" / "manifest.json",
        {"preferred": None, "records": master_entries, "schema_version": "1.0.0"},
    )
    dump_json(
        root / "prompts" / "templates" / "manifest.json",
        {
            "duplicate_decision": {
                "STY-10": "retain_both_pending_canonical_selection",
                "masters": "V16_and_V17_preserved_neither_canonical",
            },
            "records": template_entries,
            "schema_version": "1.0.0",
        },
    )

    category_gate = all(
        int(item["observed_bullet_rows"]) == int(item["expected_observed"]) for item in parsed["per_category"]
    )
    src001_gate = (
        parsed["category_count"] == 13
        and parsed["declared_sum"] == 424
        and parsed["observed_rows"] == 386
        and parsed["gap"] == 38
        and parsed["unaccounted_bullet_like_lines"] == 0
        and not parsed["quarantine"]
        and category_gate
        and len(techniques) == parsed["observed_rows"]
        and len({item["id"] for item in techniques}) == len(techniques)
    )
    sty11 = next(item for item in style_segments if item["style_id"] == "STY-11")
    src002_gate = (
        not segmented["errors"]
        and segmented["logical_lines"] == 5125
        and segmented["lines_accounted"] == 5125
        and segmented["gap_count"] == 0
        and segmented["overlap_count"] == 0
        and segmented["style_identity_count"] == 14
        and segmented["style_segment_count"] == 15
        and sum(1 for item in style_segments if item["style_id"] == "STY-10") == 2
        and "V16" in masters
        and "V17" in masters
        and masters["V17"]["line_start"] < masters["V16"]["line_start"]
        and all(item["covered"] for item in _candidate_report(segmented["segments"]))
    )
    unlisted = sum(1 for line in src002_lines if "docs.google.com" in line)

    audit = {
        "approved_public_records": 0,
        "gates": {
            "src001": "pass" if src001_gate else "fail",
            "src002": "pass" if src002_gate else "fail",
        },
        "milestone": "v0.1.0",
        "rights_status": "unknown",
        "schema_version": "1.0.0",
        "src001": {
            "approved_alias_count": 0,
            "approved_variant_count": 0,
            "canonical_ids": len(techniques),
            "category_count": parsed["category_count"],
            "declared_sum": parsed["declared_sum"],
            "gap": parsed["gap"],
            "logical_lines": parsed["logical_lines"],
            "naive_label_sum": parsed["naive_label_sum"],
            "naive_slash_extra": parsed["naive_slash_extra"],
            "observed_rows": parsed["observed_rows"],
            "per_category": [_public_category(item) for item in parsed["per_category"]],
            "quarantine_count": len(parsed["quarantine"]),
            "slash_reconciliation": "unresolved",
            "slash_rows": parsed["slash_rows"],
            "unaccounted_bullet_like_lines": parsed["unaccounted_bullet_like_lines"],
            "unique_technique_claim": None,
        },
        "src002": {
            "candidate_windows": _candidate_report(segmented["segments"]),
            "duplicate_pairs": segmented["duplicate_pairs"],
            "errors": segmented["errors"],
            "gap_count": segmented["gap_count"],
            "legacy_collisions": legacy_collisions,
            "legacy_conflicts": legacy_conflicts,
            "lines_accounted": segmented["lines_accounted"],
            "logical_lines": segmented["logical_lines"],
            "masters": {
                "V16": {key: value for key, value in masters["V16"].items() if key != "body"},
                "V17": {key: value for key, value in masters["V17"].items() if key != "body"},
            },
            "overlap_count": segmented["overlap_count"],
            "preferred_master": None,
            "sty10_occurrences": sum(1 for item in style_segments if item["style_id"] == "STY-10"),
            "sty11_internal_numbered_sections": len(sty11.get("internal_numbered_section_lines") or []),
            "style_identity_count": segmented["style_identity_count"],
            "style_segment_count": segmented["style_segment_count"],
            "supplementary_link_counts": linked["counts"],
            "unlisted_locator_count": unlisted,
            "unlisted_locator_withheld": unlisted > 0,
            "v17_timeline_completeness": "unresolved_no_lines_discarded",
        },
        "sources": {
            "SRC-001": {
                "byte_length": len(src001_bytes),
                "committed": False,
                "encoding": src001_encoding,
                "logical_lines": parsed["logical_lines"],
                "newline": _newline_kind(src001_bytes),
                "sha256": src001_sha,
                "url": supplied_url,
                **unlicensed_fields("SRC-001", "local_unapproved_source", "withheld"),
            },
            "SRC-002": {
                "byte_length": len(src002_bytes),
                "committed": False,
                "encoding": src002_encoding,
                "logical_lines": segmented["logical_lines"],
                "newline": _newline_kind(src002_bytes),
                "sha256": src002_sha,
                "unlisted_locator_withheld": True,
                "url": None,
                **unlicensed_fields("SRC-002", "local_unapproved_source", "withheld"),
            },
            "SRC-003": _src003_registry(root),
        },
    }
    dump_json(root / "reports" / "ingestion-audit.json", audit)
    dump_text(root / "reports" / "ingestion-audit.md", _audit_markdown(audit))
    dump_json(
        root / "sources" / "registry.json",
        {
            "affiliation": "independent_not_affiliated_with_melies_co",
            "affiliation_statement": "MÉLIÈS Cinematic OS is an independent project and is not officially affiliated with melies.co.",
            "schema_version": "1.0.0",
            "sources": [
                {
                    "byte_length": len(src001_bytes),
                    "committed": False,
                    "encoding": src001_encoding,
                    "logical_lines": parsed["logical_lines"],
                    "newline": _newline_kind(src001_bytes),
                    "private_copy": "sources/private/SRC-001.md",
                    "sha256": src001_sha,
                    "url": supplied_url,
                    "url_origin": "supplied_in_source_markdown_escaped_and_owner_handoff" if supplied_url else None,
                    **unlicensed_fields("SRC-001", "local_unapproved_source", "withheld"),
                },
                {
                    "byte_length": len(src002_bytes),
                    "committed": False,
                    "encoding": src002_encoding,
                    "logical_lines": segmented["logical_lines"],
                    "newline": _newline_kind(src002_bytes),
                    "private_copy": "sources/private/SRC-002.txt",
                    "sha256": src002_sha,
                    "unlisted_locator_withheld": True,
                    "url": None,
                    **unlicensed_fields("SRC-002", "local_unapproved_source", "withheld"),
                },
                _src003_registry(root),
            ],
        },
    )
    audit["ok"] = bool(src001_gate and src002_gate and "V16" in masters and "V17" in masters)
    return audit
