from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable

from .catalog import category_catalog
from .models import CleanupPlan, Finding, PlanItem
from .safety import (
    confirmation_token,
    effective_platform,
    file_fingerprint,
    hostname,
    resolved_home,
    sha256_json,
)

SCHEMA_VERSION = 1
LARGE_PLAN_BYTES = 10 * 1024**3


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _item_id(finding: Finding) -> str:
    seed = f"{finding.category}:{finding.kind}:{finding.target}"
    return uuid.uuid5(uuid.NAMESPACE_URL, seed).hex[:16]


def build_plan(
    findings: Iterable[Finding],
    profile: str,
    explicitly_selected: set[str] | None = None,
    home: Path | None = None,
) -> CleanupPlan:
    h = home or resolved_home()
    explicit = explicitly_selected or set()
    catalog = category_catalog()
    items: list[PlanItem] = []

    for finding in findings:
        if not finding.exists:
            continue
        # Report-only or incomplete findings are never executable.
        if finding.report_only or not finding.scan_complete:
            continue
        spec = catalog.get(finding.category)
        if spec and spec.requires_explicit_category and finding.category not in explicit:
            continue
        if finding.category == "project-artifacts" and finding.report_only:
            continue
        command = list(spec.command) if finding.kind == "command" and spec else []
        fingerprint = file_fingerprint(Path(finding.target)) if finding.kind == "path" else {}
        items.append(PlanItem(
            item_id=_item_id(finding),
            category=finding.category,
            title=finding.title,
            tier=finding.tier,
            kind=finding.kind,
            target=finding.target,
            estimated_bytes=finding.estimated_bytes,
            consequence=finding.consequence,
            reversible=finding.reversible,
            command=command,
            source_fingerprint=fingerprint,
        ))

    estimated = sum(item.estimated_bytes for item in items)
    plan = CleanupPlan(
        schema_version=SCHEMA_VERSION,
        plan_id=f"plan-{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}-{uuid.uuid4().hex[:8]}",
        created_at=utc_now(),
        hostname=hostname(),
        platform=effective_platform(),
        home=str(h),
        profile=profile,
        estimated_bytes=estimated,
        item_count=len(items),
        large_plan=estimated >= LARGE_PLAN_BYTES,
        irreversible_count=sum(1 for item in items if not item.reversible),
        items=items,
    )
    unsigned = plan.to_dict()
    unsigned["digest"] = ""
    unsigned["confirmation_token"] = ""
    plan.digest = sha256_json(unsigned)
    plan.confirmation_token = confirmation_token(plan.plan_id, plan.digest)
    return plan


def write_plan(plan: CleanupPlan, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(plan.to_dict(), indent=2, sort_keys=True) + "\n", encoding="utf-8")


def read_plan(path: Path) -> CleanupPlan:
    data = json.loads(path.read_text(encoding="utf-8"))
    plan = CleanupPlan.from_dict(data)
    validate_plan(plan)
    return plan


def validate_plan(plan: CleanupPlan) -> None:
    if plan.schema_version != SCHEMA_VERSION:
        raise RuntimeError(f"Unsupported plan schema version: {plan.schema_version}")
    supplied_digest = plan.digest
    supplied_token = plan.confirmation_token
    unsigned = plan.to_dict()
    unsigned["digest"] = ""
    unsigned["confirmation_token"] = ""
    expected_digest = sha256_json(unsigned)
    if supplied_digest != expected_digest:
        raise RuntimeError("Plan digest mismatch. The plan may have been edited or corrupted.")
    expected_token = confirmation_token(plan.plan_id, supplied_digest)
    if supplied_token != expected_token:
        raise RuntimeError("Plan confirmation token is invalid.")
    if plan.item_count != len(plan.items):
        raise RuntimeError("Plan item count does not match its contents.")
    if plan.estimated_bytes != sum(item.estimated_bytes for item in plan.items):
        raise RuntimeError("Plan size total does not match its contents.")
