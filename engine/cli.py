# SPDX-License-Identifier: Apache-2.0
"""Command line for audit, validation, search, plan checks, render, and public build."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Sequence, cast

from engine.batch_approval import validate_manifest
from engine.build_public import build_public
from engine.catalog import catalog_document
from engine.context import build_context
from engine.ingest import run_audit
from engine.jsonio import load_json
from engine.pb002h import catalog_groups, load_sources
from engine.plan import check_plan, editorial_frames
from engine.release_audit import execute_release_audit, staged_path_errors, verify_release_manifest
from engine.review_pack import build_review_pack
from engine.render import TargetName, render_plan
from engine.retrieve import get_style, get_technique, retrieve
from engine.validate import validate_repo


def _root() -> Path:
    return Path(__file__).resolve().parents[1]


def _print_json(payload: Any) -> None:
    sys.stdout.write(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n")


def _load_capabilities(root: Path, target: TargetName) -> dict[str, Any]:
    if target == "google-flow":
        return cast(dict[str, Any], load_json(root / "adapters" / "google-flow" / "capabilities.json"))
    return cast(dict[str, Any], load_json(root / "adapters" / "model-agnostic" / "capabilities.json"))


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="engine")
    sub = parser.add_subparsers(dest="command", required=True)

    audit = sub.add_parser("audit")
    audit.add_argument("--source-dir", default="sources/private")

    sub.add_parser("validate")
    sub.add_parser("build-public")
    sub.add_parser("catalog-info")

    search = sub.add_parser("search")
    search.add_argument("--query", default="")
    search.add_argument("--category")
    search.add_argument("--emotional-intent")
    search.add_argument("--cinematic-purpose")
    search.add_argument("--compatible-style")
    search.add_argument("--private", action="store_true")
    search.add_argument("--limit", type=int, default=20)

    technique = sub.add_parser("get-technique")
    technique.add_argument("--id", required=True)
    technique.add_argument("--private", action="store_true")

    style = sub.add_parser("get-style")
    style.add_argument("--id", required=True)

    context = sub.add_parser("context")
    context.add_argument("--intent", default="")
    context.add_argument("--model", default="model-agnostic")
    context.add_argument("--duration-ms", type=int, default=15000)
    context.add_argument("--style")
    context.add_argument("--emotion", default="")
    context.add_argument("--edition", default="v0.2.0")
    context.add_argument("--budget", type=int, default=5)

    plan = sub.add_parser("plan-check")
    plan.add_argument("--plan")
    plan.add_argument("--intent")

    sub.add_parser("review-pack")

    batch = sub.add_parser("batch-check")
    batch.add_argument("--manifest", required=True)
    batch.add_argument("--rights", help="JSON object of individual rights records keyed by asset id")

    release = sub.add_parser("release-audit")
    release.add_argument("--verify", action="store_true")
    release.add_argument("--check-staged", action="store_true")

    render = sub.add_parser("render")
    render.add_argument("--plan", required=True)
    render.add_argument("--target", default="google-flow", choices=("google-flow", "model-agnostic"))
    render.add_argument("--out")

    args = parser.parse_args(list(argv) if argv is not None else None)
    root = _root()
    if args.command == "audit":
        result = run_audit(root, root / args.source_dir)
        _print_json(
            {
                "approved_public_records": result["approved_public_records"],
                "gates": result["gates"],
                "ok": result["ok"],
                "src001_observed_rows": result["src001"]["observed_rows"],
                "src002_lines": result["src002"]["logical_lines"],
            }
        )
        return 0 if result["ok"] else 2
    if args.command == "validate":
        errors = validate_repo(root)
        if errors:
            _print_json({"errors": errors, "ok": False})
            return 2
        _print_json({"ok": True})
        return 0
    if args.command == "build-public":
        index = build_public(root)
        _print_json({"approved_technique_count": index["approved_technique_count"], "ok": True})
        return 0
    if args.command == "catalog-info":
        _print_json(catalog_document(root))
        return 0
    if args.command == "search":
        if not any((args.query, args.category, args.emotional_intent, args.cinematic_purpose, args.compatible_style)):
            _print_json({"error": "pass a query, category, intent, purpose, or style", "ok": False})
            return 2
        try:
            payload = retrieve(
                root,
                query=args.query,
                category=args.category,
                limit=args.limit,
                private=bool(args.private),
                emotional_intent=args.emotional_intent,
                cinematic_purpose=args.cinematic_purpose,
                compatible_style=args.compatible_style,
            )
        except FileNotFoundError as exc:
            _print_json({"error": str(exc), "ok": False})
            return 2
        _print_json(payload)
        return 0 if payload.get("ok") else 2
    if args.command == "get-technique":
        try:
            _print_json(get_technique(root, args.id, private=bool(args.private)))
        except FileNotFoundError as exc:
            _print_json({"error": str(exc), "ok": False})
            return 2
        return 0
    if args.command == "get-style":
        _print_json(get_style(root, args.id))
        return 0
    if args.command == "context":
        _print_json(
            build_context(
                root,
                {
                    "editorial_duration_ms": args.duration_ms,
                    "knowledge_edition": args.edition,
                    "preferred_style": args.style,
                    "requested_emotional_effect": args.emotion,
                    "retrieval_budget": args.budget,
                    "target_model": args.model,
                    "user_creative_intent": args.intent,
                },
            )
        )
        return 0
    if args.command == "plan-check":
        if args.intent and not args.plan:
            intent = load_json(Path(args.intent))
            _print_json(
                {
                    "intent_fields": sorted(intent.keys()),
                    "ok": True,
                    "shots_generated": False,
                    "message": "v0.1 does not expand a free intent into shots",
                }
            )
            return 0
        if not args.plan:
            _print_json({"error": "pass --plan or --intent", "ok": False})
            return 2
        shot_plan = load_json(Path(args.plan))
        errors = check_plan(shot_plan)
        frames = None
        if isinstance(shot_plan.get("duration_ms"), int) and isinstance(shot_plan.get("fps_requested"), int):
            frames = editorial_frames(shot_plan["duration_ms"], shot_plan["fps_requested"])
        _print_json(
            {
                "editorial_frames": frames,
                "errors": errors,
                "native_capability_claimed": False,
                "ok": not errors,
            }
        )
        return 0 if not errors else 1
    if args.command == "review-pack":
        _print_json(build_review_pack(root))
        return 0
    if args.command == "batch-check":
        groups = catalog_groups(root)
        records = {str(item["id"]): item for rows in groups.values() for item in rows}
        if not records:
            _print_json({"error": "the private candidate catalog is absent; a batch manifest is checked against it", "ok": False})
            return 2
        events_path = root / "knowledge" / "original" / "review" / "events.json"
        result = validate_manifest(
            load_json(Path(args.manifest)),
            records,
            sources=load_sources(root),
            rights_rows=load_json(Path(args.rights)) if args.rights else None,
            existing_events=list(load_json(events_path).get("events") or []) if events_path.exists() else [],
        )
        result["note"] = "Nothing was written. Expanded events must be recorded by the reviewer through the normal review-event process."
        _print_json(result)
        return 0 if result["ok"] else 1
    if args.command == "release-audit":
        if args.check_staged:
            problems = staged_path_errors(root)
        elif args.verify:
            problems = verify_release_manifest(root)
        else:
            sealed = execute_release_audit(root)
            _print_json(sealed)
            return 0 if sealed.get("ok") and sealed.get("post_seal_ok") else 2
        if problems:
            _print_json({"errors": problems, "ok": False})
            return 2
        _print_json({"ok": True})
        return 0
    if args.command == "render":
        target = cast(TargetName, args.target)
        shot_plan = load_json(Path(args.plan))
        errors = check_plan(shot_plan)
        if errors:
            _print_json({"errors": errors, "ok": False})
            return 1
        text = render_plan(shot_plan, _load_capabilities(root, target), target=target)
        if args.out:
            Path(args.out).write_text(text, encoding="utf-8", newline="\n")
        sys.stdout.write(text)
        return 0
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
