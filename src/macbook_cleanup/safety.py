from __future__ import annotations

import hashlib
import json
import os
import platform
import socket
from pathlib import Path
from typing import Any, Iterable

PROTECTED_RELATIVE_PREFIXES = (
    ".ssh",
    ".gnupg",
    ".aws",
    ".azure",
    ".config/gcloud",
    ".kube",
    ".password-store",
    "Desktop",
    "Downloads",
    "Movies",
    "Music",
    "Pictures",
    "Public",
    "Library/Accounts",
    "Library/Application Support/CloudDocs",
    "Library/CloudStorage",
    "Library/Group Containers",
    "Library/Keychains",
    "Library/Mail",
    "Library/Messages",
    "Library/Mobile Documents",
    "Library/Photos",
    "Library/Safari",
)


def effective_platform() -> str:
    override = os.environ.get("MACBOOK_CLEANUP_TEST_PLATFORM")
    return override or platform.system()


def require_macos() -> None:
    if effective_platform() != "Darwin":
        raise RuntimeError("Cleanup execution is supported only on macOS. Scan fixtures and tests may run elsewhere.")


def require_non_root() -> None:
    if hasattr(os, "geteuid") and os.geteuid() == 0 and not os.environ.get("MACBOOK_CLEANUP_ALLOW_ROOT_TEST"):
        raise RuntimeError("Refusing to run as root. Run as the signed-in macOS user.")


def resolved_home(value: str | None = None) -> Path:
    return Path(value).expanduser().resolve() if value else Path.home().resolve()


def expand_target(template: str, home: Path | None = None) -> Path:
    h = home or resolved_home()
    if template == "~":
        return h
    if template.startswith("~/"):
        return (h / template[2:]).resolve(strict=False)
    return Path(os.path.expandvars(template)).expanduser().resolve(strict=False)


def _relative_text(path: Path, home: Path) -> str:
    try:
        return path.relative_to(home).as_posix()
    except ValueError as exc:
        raise RuntimeError(f"Target is outside the user's home directory: {path}") from exc


PROJECT_ARTIFACT_NAMES = {
    "node_modules", ".next", ".nuxt", ".turbo", ".parcel-cache", ".vite",
    ".pytest_cache", ".mypy_cache", ".ruff_cache", "__pycache__",
    "coverage", ".coverage-cache",
}
PROJECT_MARKERS = {
    ".git", "package.json", "pyproject.toml", "requirements.txt",
    "Cargo.toml", "go.mod", "pom.xml", "build.gradle", "settings.gradle",
}


def _is_verified_project_artifact(path: Path, home: Path) -> bool:
    if path.name not in PROJECT_ARTIFACT_NAMES:
        return False
    documents = home / "Documents"
    try:
        path.relative_to(documents)
    except ValueError:
        return False
    current = path.parent
    while current != documents and current != home:
        if any((current / marker).exists() for marker in PROJECT_MARKERS):
            return True
        current = current.parent
    return False


def assert_path_allowed(path: Path, home: Path | None = None) -> None:
    h = home or resolved_home()
    normalized = path.resolve(strict=False)
    relative = _relative_text(normalized, h)
    if relative in ("", "."):
        raise RuntimeError("Refusing to operate on the home directory itself.")
    if relative == "Documents" or relative.startswith("Documents/"):
        if not _is_verified_project_artifact(normalized, h):
            raise RuntimeError(f"Refusing protected path: {normalized}")
    for prefix in PROTECTED_RELATIVE_PREFIXES:
        if relative == prefix or relative.startswith(prefix + "/"):
            raise RuntimeError(f"Refusing protected path: {normalized}")
    if path.exists() and path.is_symlink():
        raise RuntimeError(f"Refusing symlink target: {path}")


def assert_no_symlink_ancestors(path: Path, home: Path | None = None) -> None:
    h = home or resolved_home()
    assert_path_allowed(path, h)
    current = path
    while current != h:
        if current.exists() and current.is_symlink():
            raise RuntimeError(f"Refusing path with symlink ancestor: {current}")
        current = current.parent


def canonical_json(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def sha256_json(value: Any) -> str:
    return hashlib.sha256(canonical_json(value).encode("utf-8")).hexdigest()


def file_fingerprint(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {"exists": False}
    stat = path.stat()
    return {
        "exists": True,
        "device": stat.st_dev,
        "inode": stat.st_ino,
        "mode": stat.st_mode,
        "mtime_ns": stat.st_mtime_ns,
        "size": stat.st_size,
        "is_dir": path.is_dir(),
    }


def verify_fingerprint(path: Path, expected: dict[str, Any]) -> tuple[bool, str]:
    current = file_fingerprint(path)
    if not expected.get("exists"):
        return (not current.get("exists"), "Target existence changed since plan creation.")
    if not current.get("exists"):
        return False, "Target no longer exists."
    stable_keys = ("device", "inode", "is_dir")
    for key in stable_keys:
        if expected.get(key) != current.get(key):
            return False, f"Target fingerprint changed ({key})."
    return True, "Fingerprint accepted."


def confirmation_token(plan_id: str, digest: str) -> str:
    material = hashlib.sha256(f"{plan_id}:{digest}".encode("utf-8")).hexdigest()[:8].upper()
    return f"CLEAN-{material}"


def purge_token(transaction_id: str) -> str:
    material = hashlib.sha256(transaction_id.encode("utf-8")).hexdigest()[:8].upper()
    return f"PURGE-{material}"


def hostname() -> str:
    return socket.gethostname()


def allowed_command(command: Iterable[str], catalog_commands: Iterable[tuple[str, ...]]) -> bool:
    candidate = tuple(command)
    return candidate in set(catalog_commands)
