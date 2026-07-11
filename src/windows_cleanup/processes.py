from __future__ import annotations

import csv
import io
import subprocess
from dataclasses import dataclass

@dataclass(frozen=True)
class ProcessMatch:
    pid: int
    command: str
    keyword: str


def process_table() -> list[tuple[int, str]]:
    try:
        result = subprocess.run(["tasklist", "/FO", "CSV", "/NH"], check=False, text=True,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=10)
    except (OSError, subprocess.SubprocessError):
        return []
    rows: list[tuple[int, str]] = []
    for row in csv.reader(io.StringIO(result.stdout)):
        if len(row) >= 2 and row[1].isdigit():
            rows.append((int(row[1]), row[0]))
    return rows


def find_matches(keywords: tuple[str, ...], processes: list[tuple[int, str]] | None = None) -> list[ProcessMatch]:
    if not keywords:
        return []
    table = processes if processes is not None else process_table()
    matches: list[ProcessMatch] = []
    for pid, command in table:
        lower = command.lower()
        for keyword in keywords:
            if keyword.lower() in lower and "windows_cleanup" not in lower:
                matches.append(ProcessMatch(pid, command, keyword))
                break
    return matches
