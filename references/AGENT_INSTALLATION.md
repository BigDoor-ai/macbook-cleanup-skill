# Agent Installation

This repository follows the open Agent Skills structure: a root `SKILL.md` with optional scripts, references, assets, and agent metadata.

## Codex

Install for the current user:

```bash
scripts/install-skill.sh --agent codex
```

Target:

```text
~/.agents/skills/macbook-cleanup-skill
```

Codex can discover repository and user skills from Agent Skills locations. The included `agents/openai.yaml` disables implicit invocation because cleanup should be intentionally requested.

## Claude Code

```bash
scripts/install-skill.sh --agent claude
```

Target:

```text
~/.claude/skills/macbook-cleanup-skill
```

## Other agents

Use a documented skill root when the agent has one:

```bash
scripts/install-skill.sh --target /absolute/path/to/skills
```

The installer creates `/absolute/path/to/skills/macbook-cleanup-skill`.

When an agent does not implement automatic skill discovery, instruct it to read the absolute `SKILL.md` path before performing a cleanup task.

## Link versus copy

Default installation creates a symbolic link to the checkout. This makes local updates immediately available.

Create an independent copy:

```bash
scripts/install-skill.sh --agent codex --copy
```

## Uninstall

```bash
scripts/uninstall-skill.sh --agent codex
scripts/uninstall-skill.sh --agent claude
scripts/uninstall-skill.sh --target /absolute/path/to/skills
```

The uninstaller removes only the installed skill path. It refuses unexpected non-symlink directories unless `--force-copy` is supplied.
