#!/usr/bin/env bash
set -euo pipefail

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
version="$(PYTHONPATH="$repo_root/src" python3 -c 'from workstation_cleanup import __version__; print(__version__)')"
output="${1:-$repo_root/dist/developer-workstation-cleanup-skill-v${version}.zip}"

"$repo_root/scripts/dev-check.sh"
mkdir -p "$(dirname "$output")"
rm -f "$output" "$output.sha256"

REPO_ROOT="$repo_root" OUTPUT="$output" VERSION="$version" python3 - <<'PY'
from pathlib import Path
import os
import stat
import zipfile

root = Path(os.environ["REPO_ROOT"]).resolve()
output = Path(os.environ["OUTPUT"]).resolve()
folder = "macbook-cleanup-skill"
excluded_parts = {".git", "__pycache__", ".venv", "venv", "reports", "dist", ".pytest_cache", ".mypy_cache", ".ruff_cache"}
excluded_names = {".coverage", ".DS_Store"}

with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
    for path in sorted(root.rglob("*")):
        relative = path.relative_to(root)
        if any(part in excluded_parts for part in relative.parts) or path.name in excluded_names:
            continue
        if not path.is_file() or path.is_symlink():
            continue
        info = zipfile.ZipInfo(f"{folder}/{relative.as_posix()}")
        info.date_time = (2026, 7, 11, 0, 0, 0)
        mode = path.stat().st_mode
        info.external_attr = (mode & 0xFFFF) << 16
        info.compress_type = zipfile.ZIP_DEFLATED
        archive.writestr(info, path.read_bytes())
PY

if command -v shasum >/dev/null 2>&1; then
  shasum -a 256 "$output" > "$output.sha256"
else
  sha256sum "$output" > "$output.sha256"
fi

printf 'Package: %s\n' "$output"
printf 'Checksum: %s.sha256\n' "$output"
