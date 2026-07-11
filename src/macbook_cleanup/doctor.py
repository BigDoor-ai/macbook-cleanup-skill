from __future__ import annotations

import os
import platform
import shutil
import subprocess
from pathlib import Path
from typing import Any

from .safety import effective_platform, resolved_home
from .scanner import disk_snapshot


def _command_output(command: list[str], timeout: int = 10) -> str | None:
    if shutil.which(command[0]) is None:
        return None
    try:
        result = subprocess.run(
            command,
            check=False,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            timeout=timeout,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    output = result.stdout.strip()
    return output if output else None


def doctor_report(home: Path | None = None) -> dict[str, Any]:
    h = home or resolved_home()
    commands = [
        "xcrun", "xcodebuild", "brew", "npm", "pnpm", "yarn", "bun",
        "python3", "pip3", "uv", "poetry", "pod", "gradle", "docker", "ollama",
    ]
    snapshot = disk_snapshot(h)
    report: dict[str, Any] = {
        "platform": effective_platform(),
        "platform_release": platform.release(),
        "macos_version": platform.mac_ver()[0],
        "architecture": platform.machine(),
        "home": str(h),
        "running_as_root": bool(hasattr(os, "geteuid") and os.geteuid() == 0),
        "disk": snapshot,
        "commands": {name: shutil.which(name) for name in commands},
        "memory": {},
        "time_machine_local_snapshots": None,
    }
    if effective_platform() == "Darwin":
        report["memory"] = {
            "memory_pressure": _command_output(["memory_pressure"]),
            "vm_stat": _command_output(["vm_stat"]),
            "physical_memory": _command_output(["sysctl", "-n", "hw.memsize"]),
        }
        report["time_machine_local_snapshots"] = _command_output(["tmutil", "listlocalsnapshots", "/"])
    return report
