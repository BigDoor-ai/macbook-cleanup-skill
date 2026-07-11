#!/usr/bin/env bash
set -euo pipefail

usage() {
  echo "Usage: scripts/uninstall-skill.sh [--agent codex|claude] [--target DIR] [--force-copy]"
}

agent=""
target=""
force_copy="false"
while [[ $# -gt 0 ]]; do
  case "$1" in
    --agent) agent="${2:-}"; shift 2 ;;
    --target) target="${2:-}"; shift 2 ;;
    --force-copy) force_copy="true"; shift ;;
    -h|--help) usage; exit 0 ;;
    *) echo "Unknown argument: $1" >&2; exit 2 ;;
  esac
done

case "$agent" in
  codex) target="$HOME/.agents/skills" ;;
  claude) target="$HOME/.claude/skills" ;;
  "") : ;;
  *) echo "Unsupported named agent: $agent" >&2; exit 2 ;;
esac

if [[ -z "$target" ]]; then
  echo "Specify --agent or --target." >&2
  exit 2
fi

destination="${target%/}/macbook-cleanup-skill"
if [[ -L "$destination" ]]; then
  rm "$destination"
  echo "Removed symlink: $destination"
elif [[ -d "$destination" && "$force_copy" == "true" ]]; then
  rm -rf "$destination"
  echo "Removed copied installation: $destination"
elif [[ -e "$destination" ]]; then
  echo "Refusing to remove non-symlink installation without --force-copy: $destination" >&2
  exit 1
else
  echo "Installation not found: $destination"
fi
