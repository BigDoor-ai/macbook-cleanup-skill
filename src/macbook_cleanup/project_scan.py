from __future__ import annotations

import os
import time
from pathlib import Path
from typing import Iterable

from .models import Finding
from .scanner import directory_size
from .safety import resolved_home

AUTO_ELIGIBLE_NAMES = {
    "node_modules",
    ".next",
    ".nuxt",
    ".turbo",
    ".parcel-cache",
    ".vite",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    "__pycache__",
    "coverage",
    ".coverage-cache",
}

REVIEW_ONLY_NAMES = {
    "dist",
    "build",
    "target",
    ".venv",
    "venv",
    ".tox",
    ".gradle",
}

SKIP_DIRS = {
    ".git", ".hg", ".svn", ".idea", ".vscode",
    "Pods", "vendor", "DerivedData",
}


def scan_project_artifacts(
    roots: Iterable[Path],
    min_size_bytes: int = 100 * 1024**2,
    inactive_days: int = 14,
    max_depth: int = 8,
    max_candidates: int = 500,
) -> list[Finding]:
    now = time.time()
    cutoff = now - inactive_days * 86400
    findings: list[Finding] = []
    seen: set[Path] = set()
    h = resolved_home()

    for raw_root in roots:
        root = raw_root.expanduser().resolve(strict=False)
        try:
            root.relative_to(h)
        except ValueError:
            continue
        if not root.exists() or not root.is_dir() or root.is_symlink():
            continue
        root_depth = len(root.parts)
        for current, dirs, _files in os.walk(root, topdown=True, followlinks=False):
            current_path = Path(current)
            depth = len(current_path.parts) - root_depth
            if depth > max_depth:
                dirs[:] = []
                continue
            dirs[:] = [
                name for name in dirs
                if name not in SKIP_DIRS and not (current_path / name).is_symlink()
            ]
            for name in list(dirs):
                if name not in AUTO_ELIGIBLE_NAMES and name not in REVIEW_ONLY_NAMES:
                    continue
                candidate = (current_path / name).resolve(strict=False)
                if candidate in seen:
                    continue
                seen.add(candidate)
                try:
                    modified = candidate.stat().st_mtime
                except OSError:
                    continue
                size, errors, entries = directory_size(candidate, max_entries=500_000)
                if size < min_size_bytes:
                    continue
                report_only = name in REVIEW_ONLY_NAMES or modified > cutoff
                notes = [f"Scanned {entries:,} entries."]
                if modified > cutoff:
                    notes.append(f"Modified within the last {inactive_days} days; review only.")
                if errors:
                    notes.append("Estimate may be incomplete.")
                findings.append(Finding(
                    category="project-artifacts",
                    title=f"Project artifact: {name}",
                    tier="review" if report_only else "rebuild",
                    kind="path",
                    target=str(candidate),
                    estimated_bytes=size,
                    consequence="Project dependencies or build outputs must be regenerated.",
                    reversible=True,
                    report_only=report_only,
                    exists=True,
                    scan_complete=not errors,
                    last_modified_epoch=modified,
                    notes=notes,
                ))
                if len(findings) >= max_candidates:
                    return sorted(findings, key=lambda item: item.estimated_bytes, reverse=True)
                dirs.remove(name)
    return sorted(findings, key=lambda item: item.estimated_bytes, reverse=True)
