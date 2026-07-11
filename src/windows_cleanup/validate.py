from __future__ import annotations

import re
from pathlib import Path

NAME_PATTERN = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


def parse_frontmatter(text: str) -> dict[str, str]:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise ValueError("SKILL.md must start with YAML frontmatter.")
    try:
        end = next(index for index, line in enumerate(lines[1:], start=1) if line.strip() == "---")
    except StopIteration as exc:
        raise ValueError("SKILL.md frontmatter is not closed.") from exc
    values: dict[str, str] = {}
    for line in lines[1:end]:
        if not line.strip() or line.startswith(" "):
            continue
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        values[key.strip()] = value.strip().strip('"').strip("'")
    return values


def validate_skill(skill_root: Path) -> list[str]:
    errors: list[str] = []
    skill_path = skill_root / "SKILL.md"
    if not skill_path.exists():
        return ["SKILL.md is missing."]
    try:
        values = parse_frontmatter(skill_path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return [str(exc)]
    name = values.get("name", "")
    description = values.get("description", "")
    if not name:
        errors.append("Frontmatter name is required.")
    elif len(name) > 64 or not NAME_PATTERN.fullmatch(name):
        errors.append("Frontmatter name must be <=64 characters and use lowercase letters, numbers, and single hyphens.")
    if name and skill_root.name != name:
        errors.append(f"Skill directory name '{skill_root.name}' must match frontmatter name '{name}'.")
    if not description or len(description) > 1024:
        errors.append("Description must contain 1-1024 characters.")
    if len(skill_path.read_text(encoding="utf-8").splitlines()) > 500:
        errors.append("SKILL.md exceeds the recommended 500-line limit.")
    for required in ("README.md", "LICENSE", "SECURITY.md", "scripts/install-skill.sh"):
        if not (skill_root / required).exists():
            errors.append(f"Required repository file is missing: {required}")
    return errors
