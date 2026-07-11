from __future__ import annotations

import os
import shutil
import time
from pathlib import Path
from typing import Iterable

from .catalog import categories_for_profile, category_catalog
from .models import Finding
from .processes import find_matches
from .safety import expand_target, resolved_home


def human_bytes(value: int) -> str:
    negative = value < 0
    amount = float(abs(value))
    units = ("B", "KB", "MB", "GB", "TB", "PB")
    for unit in units:
        if amount < 1024 or unit == units[-1]:
            rendered = f"{amount:.1f} {unit}"
            return f"-{rendered}" if negative else rendered
        amount /= 1024
    return "0.0 B"


def directory_size(path: Path, max_entries: int = 2_000_000) -> tuple[int, list[str], int]:
    if not path.exists() or path.is_symlink():
        return 0, [], 0
    if path.is_file():
        try:
            return path.stat().st_size, [], 1
        except OSError as exc:
            return 0, [str(exc)], 1

    total = 0
    errors: list[str] = []
    entries = 0
    for root, dirs, files in os.walk(path, topdown=True, followlinks=False):
        dirs[:] = [name for name in dirs if not (Path(root) / name).is_symlink()]
        for name in files:
            entries += 1
            if entries > max_entries:
                errors.append(f"Scan entry limit reached at {max_entries:,} files.")
                return total, errors, entries
            file_path = Path(root) / name
            try:
                if not file_path.is_symlink():
                    total += file_path.stat().st_size
            except (FileNotFoundError, PermissionError, OSError) as exc:
                if len(errors) < 20:
                    errors.append(f"{file_path}: {exc}")
    return total, errors, entries


def disk_snapshot(home: Path | None = None) -> dict[str, int]:
    usage = shutil.disk_usage(home or resolved_home())
    return {"total": usage.total, "used": usage.used, "free": usage.free}


def scan_categories(
    profile: str = "audit",
    category_names: Iterable[str] | None = None,
    home: Path | None = None,
    min_size_bytes: int = 0,
    include_missing_commands: bool = True,
) -> list[Finding]:
    h = home or resolved_home()
    catalog = category_catalog()
    selected = set(category_names) if category_names else categories_for_profile(profile)
    unknown = selected - set(catalog)
    if unknown:
        raise ValueError(f"Unknown categories: {', '.join(sorted(unknown))}")

    findings: list[Finding] = []
    for name in sorted(selected):
        spec = catalog[name]
        active = find_matches(spec.process_keywords)
        active_note = []
        if active:
            active_note.append(
                "Potentially active processes: "
                + ", ".join(f"{match.pid}:{match.keyword}" for match in active[:5])
            )
        for template in spec.paths:
            path = expand_target(template, h)
            size, errors, entries = directory_size(path)
            if size < min_size_bytes and path.exists():
                continue
            notes = list(active_note)
            if errors:
                notes.append(f"{len(errors)} scan warning(s); estimate may be incomplete.")
            notes.append(f"Scanned {entries:,} file entries.")
            try:
                mtime = path.stat().st_mtime if path.exists() else None
            except OSError:
                mtime = None
            findings.append(Finding(
                category=name,
                title=spec.title,
                tier=spec.tier,
                kind="path",
                target=str(path),
                estimated_bytes=size,
                consequence=spec.consequence,
                reversible=spec.reversible,
                report_only=spec.report_only,
                exists=path.exists(),
                scan_complete=not errors,
                last_modified_epoch=mtime,
                notes=notes,
            ))
        if spec.command:
            available = shutil.which(spec.command[0]) is not None
            if available or include_missing_commands:
                findings.append(Finding(
                    category=name,
                    title=spec.title,
                    tier=spec.tier,
                    kind="command",
                    target=" ".join(spec.command),
                    estimated_bytes=0,
                    consequence=spec.consequence,
                    reversible=False,
                    report_only=spec.report_only,
                    exists=available,
                    notes=active_note + ([] if available else [f"Command not installed: {spec.command[0]}"]),
                ))
    return findings


def scan_large_home_children(home: Path | None = None, min_size_bytes: int = 1024**3) -> list[Finding]:
    h = home or resolved_home()
    protected_names = {"Documents", "Desktop", "Downloads", "Pictures", "Movies", "Music"}
    findings: list[Finding] = []
    try:
        children = list(h.iterdir())
    except OSError:
        return findings
    for child in children:
        if child.name in protected_names or child.is_symlink():
            continue
        size, errors, entries = directory_size(child, max_entries=500_000)
        if size < min_size_bytes:
            continue
        findings.append(Finding(
            category="home-large-item",
            title="Large home item",
            tier="review",
            kind="path",
            target=str(child),
            estimated_bytes=size,
            consequence="Inspect manually. This item is not eligible for automated cleanup.",
            reversible=False,
            report_only=True,
            exists=True,
            last_modified_epoch=child.stat().st_mtime if child.exists() else None,
            notes=[f"Scanned {entries:,} entries."] + (["Estimate may be incomplete."] if errors else []),
        ))
    return sorted(findings, key=lambda item: item.estimated_bytes, reverse=True)
