from __future__ import annotations

import json
import os
import shutil
import subprocess
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .catalog import category_catalog
from .models import ActionResult, CleanupPlan, Transaction
from .planner import validate_plan
from .processes import find_matches
from .safety import (
    allowed_command,
    assert_no_symlink_ancestors,
    hostname,
    purge_token,
    require_windows,
    require_non_admin,
    resolved_home,
    verify_fingerprint,
)
from .scanner import directory_size, disk_snapshot

STATE_DIR_NAME = ".windows-cleanup"
TRANSACTION_SCHEMA_VERSION = 1
MAX_PLAN_AGE_SECONDS = 24 * 60 * 60


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def state_root(home: Path | None = None) -> Path:
    return (home or resolved_home()) / STATE_DIR_NAME


def transactions_dir(home: Path | None = None) -> Path:
    return state_root(home) / "transactions"


def quarantine_dir(transaction_id: str, home: Path | None = None) -> Path:
    return state_root(home) / "quarantine" / transaction_id


def _relative_quarantine_path(original: Path, home: Path, transaction_id: str) -> Path:
    relative = original.relative_to(home)
    return quarantine_dir(transaction_id, home) / relative


def _write_json_atomic(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + f".{uuid.uuid4().hex}.tmp")
    temp.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    os.replace(temp, path)


def _move_to_quarantine(original: Path, destination: Path) -> tuple[int, str]:
    size, _errors, _entries = directory_size(original)
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.exists():
        raise RuntimeError(f"Quarantine destination already exists: {destination}")
    shutil.move(str(original), str(destination))
    if original.suffix or destination.is_file():
        return size, "Moved file to quarantine."
    original.mkdir(parents=True, exist_ok=True)
    return size, "Moved directory to quarantine and recreated an empty directory."


def _delete_permanently(path: Path) -> tuple[int, str]:
    size, _errors, _entries = directory_size(path)
    if path.is_dir():
        shutil.rmtree(path)
        path.mkdir(parents=True, exist_ok=True)
        return size, "Permanently deleted directory contents and recreated an empty directory."
    path.unlink()
    return size, "Permanently deleted file."


def _run_command(command: list[str]) -> tuple[bool, str]:
    try:
        result = subprocess.run(
            command,
            check=False,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            timeout=1800,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        return False, str(exc)
    output = result.stdout.strip()
    if len(output) > 6000:
        output = output[-6000:]
    return result.returncode == 0, output or f"Command exited with {result.returncode}."


def apply_plan(
    plan: CleanupPlan,
    confirmation: str,
    allow_irreversible: bool = False,
    ignore_active_processes: bool = False,
    permanent: bool = False,
    home: Path | None = None,
) -> Transaction:
    validate_plan(plan)
    created = datetime.fromisoformat(plan.created_at)
    age_seconds = (datetime.now(timezone.utc) - created).total_seconds()
    if age_seconds < -300 or age_seconds > MAX_PLAN_AGE_SECONDS:
        raise RuntimeError("Cleanup plan is stale or has an invalid creation time. Create a new plan.")
    require_windows()
    require_non_admin()
    h = home or resolved_home()
    if plan.platform != "Windows":
        raise RuntimeError("Plan was not created on Windows.")
    if Path(plan.home).resolve() != h:
        raise RuntimeError("Plan home directory does not match the current user.")
    if plan.hostname != hostname():
        raise RuntimeError("Plan was created on a different host.")
    if confirmation != plan.confirmation_token:
        raise RuntimeError("Confirmation token does not match the saved plan.")
    if plan.irreversible_count and not allow_irreversible:
        raise RuntimeError("Plan includes irreversible actions. Re-run with --allow-irreversible after separate approval.")

    catalog = category_catalog()
    catalog_commands = [spec.command for spec in catalog.values() if spec.command]
    transaction_id = f"txn-{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}-{uuid.uuid4().hex[:8]}"
    started = utc_now()
    before = disk_snapshot(h)
    results: list[ActionResult] = []

    for item in plan.items:
        spec = catalog.get(item.category)
        if spec and not ignore_active_processes:
            matches = find_matches(spec.process_keywords)
            if matches:
                results.append(ActionResult(
                    item.item_id, item.category, item.target, "skipped-active-process",
                    item.estimated_bytes, 0, item.reversible,
                    "Skipped because relevant processes may be active: "
                    + ", ".join(f"{match.pid}:{match.keyword}" for match in matches[:5]),
                ))
                continue

        if item.kind == "path":
            original = Path(item.target)
            try:
                assert_no_symlink_ancestors(original, h)
                accepted, fingerprint_message = verify_fingerprint(original, item.source_fingerprint)
                if not accepted:
                    raise RuntimeError(fingerprint_message)
                if not original.exists():
                    results.append(ActionResult(
                        item.item_id, item.category, item.target, "skipped-missing",
                        item.estimated_bytes, 0, item.reversible, "Target no longer exists.",
                    ))
                    continue
                if permanent:
                    measured, message = _delete_permanently(original)
                    results.append(ActionResult(
                        item.item_id, item.category, item.target, "deleted",
                        item.estimated_bytes, measured, False, message, None,
                    ))
                else:
                    destination = _relative_quarantine_path(original, h, transaction_id)
                    measured, message = _move_to_quarantine(original, destination)
                    results.append(ActionResult(
                        item.item_id, item.category, item.target, "quarantined",
                        item.estimated_bytes, measured, True,
                        message, str(destination),
                    ))
            except Exception as exc:
                results.append(ActionResult(
                    item.item_id, item.category, item.target, "failed",
                    item.estimated_bytes, 0, item.reversible, str(exc),
                ))
        elif item.kind == "command":
            if item.reversible:
                results.append(ActionResult(
                    item.item_id, item.category, item.target, "failed",
                    item.estimated_bytes, 0, item.reversible,
                    "Command item incorrectly marked reversible.",
                ))
                continue
            if not allowed_command(item.command, catalog_commands):
                results.append(ActionResult(
                    item.item_id, item.category, item.target, "failed",
                    item.estimated_bytes, 0, False,
                    "Command does not match the built-in exact allowlist.",
                ))
                continue
            ok, message = _run_command(item.command)
            results.append(ActionResult(
                item.item_id, item.category, item.target,
                "executed" if ok else "failed", item.estimated_bytes, 0, False, message,
            ))
        else:
            results.append(ActionResult(
                item.item_id, item.category, item.target, "failed",
                item.estimated_bytes, 0, item.reversible, f"Unsupported item kind: {item.kind}",
            ))

    after = disk_snapshot(h)
    statuses = {result.status for result in results}
    status = "completed"
    if "failed" in statuses:
        status = "partial-failure"
    if results and statuses == {"failed"}:
        status = "failed"
    elif any(value.startswith("skipped-") for value in statuses):
        status = "completed-with-skips"
    transaction = Transaction(
        schema_version=TRANSACTION_SCHEMA_VERSION,
        transaction_id=transaction_id,
        plan_id=plan.plan_id,
        plan_digest=plan.digest,
        started_at=started,
        completed_at=utc_now(),
        hostname=hostname(),
        home=str(h),
        free_before=before["free"],
        free_after=after["free"],
        net_free_bytes=after["free"] - before["free"],
        status=status,
        results=results,
    )
    _write_json_atomic(transactions_dir(h) / f"{transaction_id}.json", transaction.to_dict())
    return transaction


def load_transaction(transaction_id: str, home: Path | None = None) -> dict[str, Any]:
    h = home or resolved_home()
    path = transactions_dir(h) / f"{transaction_id}.json"
    if not path.exists():
        raise RuntimeError(f"Transaction not found: {transaction_id}")
    data = json.loads(path.read_text(encoding="utf-8"))
    if data.get("schema_version") != TRANSACTION_SCHEMA_VERSION:
        raise RuntimeError("Unsupported or invalid transaction manifest schema.")
    if data.get("transaction_id") != transaction_id:
        raise RuntimeError("Transaction manifest ID mismatch.")
    if Path(data.get("home", "")).resolve() != h:
        raise RuntimeError("Transaction manifest belongs to a different home directory.")
    return data


def list_transactions(home: Path | None = None) -> list[dict[str, Any]]:
    h = home or resolved_home()
    root = transactions_dir(h)
    if not root.exists():
        return []
    output = []
    for path in sorted(root.glob("txn-*.json"), reverse=True):
        try:
            output.append(json.loads(path.read_text(encoding="utf-8")))
        except (OSError, json.JSONDecodeError):
            continue
    return output


def restore_transaction(transaction_id: str, home: Path | None = None) -> list[ActionResult]:
    require_windows()
    require_non_admin()
    h = home or resolved_home()
    transaction = load_transaction(transaction_id, h)
    results: list[ActionResult] = []
    for raw in reversed(transaction.get("results", [])):
        if raw.get("status") != "quarantined" or not raw.get("quarantine_path"):
            continue
        original = Path(raw["target"])
        quarantine = Path(raw["quarantine_path"])
        try:
            assert_no_symlink_ancestors(original, h)
            expected_root = quarantine_dir(transaction_id, h).resolve(strict=False)
            resolved_quarantine = quarantine.resolve(strict=False)
            try:
                resolved_quarantine.relative_to(expected_root)
            except ValueError as exc:
                raise RuntimeError("Quarantine path escapes the transaction directory.") from exc
            if quarantine.exists() and quarantine.is_symlink():
                raise RuntimeError("Quarantine item is a symlink.")
            if not quarantine.exists():
                raise RuntimeError("Quarantined item is missing.")
            if original.exists():
                if original.is_dir() and not any(original.iterdir()):
                    original.rmdir()
                else:
                    raise RuntimeError("Restore target contains new data; refusing to overwrite it.")
            original.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(quarantine), str(original))
            results.append(ActionResult(
                raw["item_id"], raw["category"], raw["target"], "restored",
                raw.get("estimated_bytes", 0), raw.get("measured_bytes", 0), True,
                "Restored from quarantine.", raw.get("quarantine_path"),
            ))
        except Exception as exc:
            results.append(ActionResult(
                raw["item_id"], raw["category"], raw["target"], "restore-failed",
                raw.get("estimated_bytes", 0), 0, True, str(exc), raw.get("quarantine_path"),
            ))
    restore_path = transactions_dir(h) / f"{transaction_id}.restore.json"
    _write_json_atomic(restore_path, {
        "transaction_id": transaction_id,
        "restored_at": utc_now(),
        "results": [result.to_dict() for result in results],
    })
    return results


def purge_transaction(transaction_id: str, confirmation: str, home: Path | None = None) -> int:
    require_windows()
    require_non_admin()
    h = home or resolved_home()
    expected = purge_token(transaction_id)
    if confirmation != expected:
        raise RuntimeError(f"Invalid purge token. Expected explicit token {expected}.")
    root = quarantine_dir(transaction_id, h)
    if not root.exists():
        return 0
    size, _errors, _entries = directory_size(root)
    shutil.rmtree(root)
    return size
