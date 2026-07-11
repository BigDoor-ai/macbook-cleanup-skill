from __future__ import annotations

import argparse
import json
import os
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path

from . import __version__
from .catalog import PROFILES, category_catalog, categories_for_profile
from .doctor import doctor_report
from .executor import (
    apply_plan,
    list_transactions,
    purge_transaction,
    restore_transaction,
)
from .planner import build_plan, read_plan, write_plan
from .project_scan import scan_project_artifacts
from .reporting import (
    deduplicated_bytes,
    findings_markdown,
    findings_to_json,
    plan_markdown,
    transaction_markdown,
    write_json,
)
from .safety import hostname, purge_token, resolved_home
from .scanner import disk_snapshot, human_bytes, scan_categories, scan_large_home_children
from .validate import validate_skill


def _csv_set(value: str | None) -> set[str]:
    return {item.strip() for item in (value or "").split(",") if item.strip()}


def _project_roots(values: list[str] | None) -> list[Path]:
    if values:
        return [Path(value) for value in values]
    defaults = [Path.home() / "Projects", Path.home() / "Developer", Path.home() / "Documents"]
    return [path for path in defaults if path.exists()]


def _print_findings(findings) -> None:
    items = sorted(findings, key=lambda item: item.estimated_bytes, reverse=True)
    print(f"{'SIZE':>11}  {'TIER':<12} {'MODE':<13} CATEGORY / TARGET")
    print("-" * 100)
    for item in items:
        mode = "review-only" if item.report_only else ("quarantine" if item.reversible else "irreversible")
        print(f"{human_bytes(item.estimated_bytes):>11}  {item.tier:<12} {mode:<13} {item.title}")
        print(f"{'':>11}  {'':<12} {'':<13} {item.target}")
        for note in item.notes[:2]:
            print(f"{'':>11}  {'':<12} {'':<13} note: {note}")


def _collect_findings(args):
    explicit = _csv_set(args.categories)
    names = explicit or categories_for_profile(args.profile)
    findings = scan_categories(
        profile=args.profile,
        category_names=names,
        min_size_bytes=int(args.min_size_mb * 1024**2),
    )
    if getattr(args, "include_projects", False):
        findings.extend(scan_project_artifacts(
            _project_roots(args.root),
            min_size_bytes=int(args.project_min_size_mb * 1024**2),
            inactive_days=args.inactive_days,
        ))
    if getattr(args, "large_home_items", False):
        findings.extend(scan_large_home_children(min_size_bytes=int(args.large_home_min_gb * 1024**3)))
    return findings, explicit


def command_doctor(args) -> int:
    report = doctor_report()
    if args.json:
        print(json.dumps(report, indent=2, sort_keys=True))
        return 0
    print(f"Windows Cleanup Skill {__version__}")
    print(f"Platform: {report['platform']} {report['windows_version']} ({report['architecture']})")
    print(f"Home: {report['home']}")
    print(f"Disk free: {human_bytes(report['disk']['free'])} / {human_bytes(report['disk']['total'])}")
    print(f"Running as Administrator: {'yes (cleanup will refuse)' if report['running_as_administrator'] else 'no'}")
    print("Tools:")
    for name, path in report["commands"].items():
        print(f"  {name:<12} {path or 'not found'}")
    if report["platform"] != "Windows":
        print("Execution support: unavailable on this platform; repository tests remain portable.")
    return 0


def command_scan(args) -> int:
    findings, _explicit = _collect_findings(args)
    metadata = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "hostname": hostname(),
        "platform": platform.system(),
        "profile": args.profile,
        "disk": disk_snapshot(),
    }
    _print_findings(findings)
    total = deduplicated_bytes(findings)
    eligible = deduplicated_bytes(findings, report_only=False)
    print("\nSummary")
    print(f"  Identified: {human_bytes(total)}")
    print(f"  Potentially plan-eligible: {human_bytes(eligible)}")
    print("  Changed files: 0")
    if args.json_report:
        write_json(Path(args.json_report), findings_to_json(findings, metadata))
        print(f"JSON report: {Path(args.json_report).resolve()}")
    if args.markdown_report:
        path = Path(args.markdown_report)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(findings_markdown(findings, metadata), encoding="utf-8")
        print(f"Markdown report: {path.resolve()}")
    return 0


def command_plan(args) -> int:
    findings, explicit = _collect_findings(args)
    plan = build_plan(
        findings,
        profile=args.profile,
        explicitly_selected=explicit,
    )
    output = Path(args.output)
    write_plan(plan, output)
    markdown_path = output.with_suffix(".md")
    markdown_path.write_text(plan_markdown(plan), encoding="utf-8")
    print(f"Plan: {output.resolve()}")
    print(f"Review copy: {markdown_path.resolve()}")
    print(f"Items: {plan.item_count}")
    print(f"Estimated: {human_bytes(plan.estimated_bytes)}")
    print(f"Irreversible actions: {plan.irreversible_count}")
    print(f"Confirmation token: {plan.confirmation_token}")
    if plan.large_plan:
        print("Large plan: yes. The skill requires category-by-category review above 10 GB.")
    print("No files were changed.")
    return 0


def command_apply(args) -> int:
    plan = read_plan(Path(args.plan))
    transaction = apply_plan(
        plan,
        confirmation=args.confirm,
        allow_irreversible=args.allow_irreversible,
        ignore_active_processes=args.ignore_active_processes,
        permanent=args.permanent,
    )
    print(transaction_markdown(transaction))
    if any(result.status == "quarantined" for result in transaction.results):
        print(f"Restore command: windows-cleanup restore {transaction.transaction_id}")
        print(f"Purge token: {purge_token(transaction.transaction_id)}")
    elif args.permanent:
        print("Permanent mode was used; deleted path items cannot be restored by this tool.")
    return 0 if transaction.status == "completed" else 1


def command_transactions(_args) -> int:
    transactions = list_transactions()
    if not transactions:
        print("No cleanup transactions found.")
        return 0
    for transaction in transactions:
        print(
            f"{transaction.get('transaction_id')}  {transaction.get('status')}  "
            f"{human_bytes(transaction.get('net_free_bytes', 0))}  {transaction.get('completed_at')}"
        )
    return 0


def command_restore(args) -> int:
    results = restore_transaction(args.transaction_id)
    for result in results:
        print(f"{result.status:<16} {result.target}: {result.message}")
    return 0 if all(result.status == "restored" for result in results) else 1


def command_purge(args) -> int:
    removed = purge_transaction(args.transaction_id, args.confirm)
    print(f"Purged quarantine data: {human_bytes(removed)}")
    return 0


def command_categories(_args) -> int:
    for name, spec in sorted(category_catalog().items()):
        mode = "report-only" if spec.report_only else ("quarantine" if spec.reversible else "irreversible")
        print(f"{name:<28} {spec.tier:<12} {mode:<13} {spec.title}")
    return 0


def command_validate(args) -> int:
    root = Path(args.skill_root).resolve()
    errors = validate_skill(root)
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1
    print("Skill structure validation passed.")
    return 0


def add_scan_options(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--profile", choices=sorted(PROFILES), default="audit")
    parser.add_argument("--categories", help="Comma-separated category names; explicit names unlock opt-in categories.")
    parser.add_argument("--min-size-mb", type=float, default=1.0)
    parser.add_argument("--include-projects", action="store_true")
    parser.add_argument("--root", action="append", help="Project root to scan; repeatable.")
    parser.add_argument("--project-min-size-mb", type=float, default=100.0)
    parser.add_argument("--inactive-days", type=int, default=14)
    parser.add_argument("--large-home-items", action="store_true")
    parser.add_argument("--large-home-min-gb", type=float, default=1.0)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="windows-cleanup",
        description="Audit and safely reclaim Windows developer storage with plan-based, quarantine-first cleanup.",
    )
    parser.add_argument("--version", action="version", version=__version__)
    sub = parser.add_subparsers(dest="command", required=True)

    doctor = sub.add_parser("doctor", help="Inspect Windows, disk, memory pressure, tools, and execution readiness.")
    doctor.add_argument("--json", action="store_true")
    doctor.set_defaults(func=command_doctor)

    scan = sub.add_parser("scan", help="Read-only storage audit.")
    add_scan_options(scan)
    scan.add_argument("--json-report")
    scan.add_argument("--markdown-report")
    scan.set_defaults(func=command_scan)

    plan = sub.add_parser("plan", help="Create a signed cleanup plan without changing files.")
    add_scan_options(plan)
    plan.add_argument("--output", required=True)
    plan.set_defaults(func=command_plan)

    apply = sub.add_parser("apply", help="Apply an unchanged saved plan using its confirmation token.")
    apply.add_argument("plan")
    apply.add_argument("--confirm", required=True)
    apply.add_argument("--allow-irreversible", action="store_true")
    apply.add_argument("--permanent", action="store_true", help="Permanently delete approved path targets instead of quarantining them. Requires separate explicit approval.")
    apply.add_argument("--ignore-active-processes", action="store_true", help="Expert-only override after stopping relevant work manually.")
    apply.set_defaults(func=command_apply)

    transactions = sub.add_parser("transactions", help="List cleanup transaction manifests.")
    transactions.set_defaults(func=command_transactions)

    restore = sub.add_parser("restore", help="Restore quarantined items when targets have not been repopulated.")
    restore.add_argument("transaction_id")
    restore.set_defaults(func=command_restore)

    purge = sub.add_parser("purge", help="Permanently delete one transaction's quarantine after explicit token confirmation.")
    purge.add_argument("transaction_id")
    purge.add_argument("--confirm", required=True)
    purge.set_defaults(func=command_purge)

    categories = sub.add_parser("categories", help="List cleanup categories and safety modes.")
    categories.set_defaults(func=command_categories)

    validate = sub.add_parser("validate-skill", help="Validate Agent Skills structure and required repository files.")
    validate.add_argument("skill_root", nargs="?", default=str(Path(__file__).resolve().parents[2]))
    validate.set_defaults(func=command_validate)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return int(args.func(args))
    except KeyboardInterrupt:
        print("Interrupted; no further actions were started.", file=sys.stderr)
        return 130
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
