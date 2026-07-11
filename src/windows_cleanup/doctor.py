from __future__ import annotations

import os
import platform
import shutil
import subprocess
from pathlib import Path
from typing import Any

from .safety import effective_platform, is_administrator, resolved_home
from .scanner import disk_snapshot


def _powershell(script: str, timeout: int = 15) -> str | None:
    exe = shutil.which("powershell") or shutil.which("pwsh")
    if not exe:
        return None
    try:
        result = subprocess.run([exe, "-NoProfile", "-NonInteractive", "-Command", script], check=False,
                                text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=timeout)
    except (OSError, subprocess.SubprocessError):
        return None
    output = result.stdout.strip()
    return output or None


def doctor_report(home: Path | None = None) -> dict[str, Any]:
    h = home or resolved_home()
    commands = ["powershell", "pwsh", "winget", "choco", "scoop", "wsl", "docker", "dotnet",
                "nuget", "npm", "pnpm", "yarn", "bun", "python", "pip", "uv", "poetry",
                "gradle", "mvn", "cargo", "ollama"]
    report: dict[str, Any] = {
        "platform": effective_platform(), "platform_release": platform.release(),
        "windows_version": platform.version(), "architecture": platform.machine(), "home": str(h),
        "running_as_administrator": is_administrator(), "disk": disk_snapshot(h),
        "commands": {name: shutil.which(name) for name in commands}, "memory": {},
        "restore_points": None,
    }
    if effective_platform() == "Windows":
        report["memory"] = {
            "summary": _powershell("Get-CimInstance Win32_OperatingSystem | Select-Object TotalVisibleMemorySize,FreePhysicalMemory | ConvertTo-Json -Compress"),
            "pagefile": _powershell("Get-CimInstance Win32_PageFileUsage | ConvertTo-Json -Compress"),
        }
        report["restore_points"] = _powershell("Get-ComputerRestorePoint -ErrorAction SilentlyContinue | Select-Object SequenceNumber,Description,CreationTime | ConvertTo-Json -Compress")
    return report
