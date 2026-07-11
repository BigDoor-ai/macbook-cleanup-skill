from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Iterable

from .models import CleanupPlan, Finding, Transaction
from .scanner import human_bytes



def deduplicated_bytes(findings: Iterable[Finding], *, report_only: bool | None = None) -> int:
    candidates = []
    command_bytes = 0
    for item in findings:
        if report_only is not None and item.report_only != report_only:
            continue
        if item.kind != "path":
            command_bytes += item.estimated_bytes
            continue
        try:
            path = Path(item.target).resolve(strict=False)
        except OSError:
            command_bytes += item.estimated_bytes
            continue
        candidates.append((path, item.estimated_bytes))
    candidates.sort(key=lambda pair: (len(pair[0].parts), str(pair[0])))
    kept: list[tuple[Path, int]] = []
    for path, size in candidates:
        if any(path == parent or parent in path.parents for parent, _ in kept):
            continue
        kept.append((path, size))
    return command_bytes + sum(size for _path, size in kept)

def findings_to_json(findings: Iterable[Finding], metadata: dict) -> dict:
    items = list(findings)
    return {
        "schema_version": 1,
        "metadata": metadata,
        "summary": {
            "finding_count": len(items),
            "estimated_bytes": deduplicated_bytes(items),
            "eligible_bytes": deduplicated_bytes(items, report_only=False),
            "review_only_bytes": deduplicated_bytes(items, report_only=True),
        },
        "findings": [item.to_dict() for item in items],
    }


def write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def findings_markdown(findings: Iterable[Finding], metadata: dict) -> str:
    items = sorted(findings, key=lambda item: item.estimated_bytes, reverse=True)
    total = deduplicated_bytes(items)
    eligible = deduplicated_bytes(items, report_only=False)
    lines = [
        "# MacBook Cleanup Audit",
        "",
        f"- Generated: {metadata.get('generated_at', '')}",
        f"- Host: `{metadata.get('hostname', '')}`",
        f"- Profile: `{metadata.get('profile', '')}`",
        f"- Free disk space: **{human_bytes(metadata.get('disk', {}).get('free', 0))}**",
        f"- Total identified: **{human_bytes(total)}**",
        f"- Plan-eligible after approval: **{human_bytes(eligible)}**",
        "",
        "## Findings",
        "",
        "| Category | Tier | Size | Mode | Target |",
        "|---|---:|---:|---|---|",
    ]
    for item in items:
        mode = "review only" if item.report_only else ("quarantine" if item.reversible else "irreversible")
        target = item.target.replace("|", "\\|")
        lines.append(f"| {item.title} | {item.tier} | {human_bytes(item.estimated_bytes)} | {mode} | `{target}` |")
    lines.extend(["", "## Safety notes", ""])
    lines.append("No files were changed by this audit. Estimates can differ from measured reclaimed space because APFS, sparse files, snapshots, and concurrently changing caches complicate the arithmetic, as filesystems enjoy drama.")
    return "\n".join(lines) + "\n"


def plan_markdown(plan: CleanupPlan) -> str:
    lines = [
        f"# Cleanup Plan `{plan.plan_id}`",
        "",
        f"Estimated reclaimable: **{human_bytes(plan.estimated_bytes)}**",
        f"Items: **{plan.item_count}**",
        f"Irreversible actions: **{plan.irreversible_count}**",
        f"Confirmation token: `{plan.confirmation_token}`",
        "",
        "| Category | Tier | Estimated | Reversible | Target |",
        "|---|---:|---:|---:|---|",
    ]
    for item in plan.items:
        lines.append(
            f"| {item.title} | {item.tier} | {human_bytes(item.estimated_bytes)} | "
            f"{'yes' if item.reversible else 'no'} | `{item.target.replace('|', '\\|')}` |"
        )
    return "\n".join(lines) + "\n"


def transaction_markdown(transaction: Transaction) -> str:
    lines = [
        f"# Cleanup Transaction `{transaction.transaction_id}`",
        "",
        f"Status: **{transaction.status}**",
        f"Measured free-space change: **{human_bytes(transaction.net_free_bytes)}**",
        "",
        "| Category | Status | Estimated | Measured | Target |",
        "|---|---|---:|---:|---|",
    ]
    for result in transaction.results:
        lines.append(
            f"| {result.category} | {result.status} | {human_bytes(result.estimated_bytes)} | "
            f"{human_bytes(result.measured_bytes)} | `{result.target.replace('|', '\\|')}` |"
        )
    return "\n".join(lines) + "\n"
