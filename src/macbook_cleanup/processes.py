from __future__ import annotations

import subprocess
from dataclasses import dataclass


@dataclass(frozen=True)
class ProcessMatch:
    pid: int
    command: str
    keyword: str


def process_table() -> list[tuple[int, str]]:
    try:
        result = subprocess.run(
            ["ps", "-axo", "pid=,command="],
            check=False,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=10,
        )
    except (OSError, subprocess.SubprocessError):
        return []
    rows: list[tuple[int, str]] = []
    for line in result.stdout.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        parts = stripped.split(maxsplit=1)
        if len(parts) != 2 or not parts[0].isdigit():
            continue
        rows.append((int(parts[0]), parts[1]))
    return rows


def find_matches(keywords: tuple[str, ...], processes: list[tuple[int, str]] | None = None) -> list[ProcessMatch]:
    if not keywords:
        return []
    table = processes if processes is not None else process_table()
    matches: list[ProcessMatch] = []
    lowered = [(keyword, keyword.lower()) for keyword in keywords]
    for pid, command in table:
        command_lower = command.lower()
        for original, keyword_lower in lowered:
            if keyword_lower in command_lower and "macbook_cleanup" not in command_lower:
                matches.append(ProcessMatch(pid, command, original))
                break
    return matches
