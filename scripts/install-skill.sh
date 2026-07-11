#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<'USAGE'
Usage: scripts/install-skill.sh [--agent codex|claude] [--target DIR] [--copy] [--force]

Installs macbook-cleanup-skill into an Agent Skills directory.
Default mode creates a symlink to this checkout.
USAGE
}

agent=""
target=""
mode="link"
force="false"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --agent) agent="${2:-}"; shift 2 ;;
    --target) target="${2:-}"; shift 2 ;;
    --copy) mode="copy"; shift ;;
    --force) force="true"; shift ;;
    -h|--help) usage; exit 0 ;;
    *) echo "Unknown argument: $1" >&2; usage >&2; exit 2 ;;
  esac
done

if [[ -n "$agent" && -n "$target" ]]; then
  echo "Use either --agent or --target, not both." >&2
  exit 2
fi

case "$agent" in
  codex) target="$HOME/.agents/skills" ;;
  claude) target="$HOME/.claude/skills" ;;
  "") : ;;
  *) echo "Unsupported named agent: $agent. Use --target for other agents." >&2; exit 2 ;;
esac

if [[ -z "$target" ]]; then
  echo "Specify --agent codex, --agent claude, or --target DIR." >&2
  exit 2
fi

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
repo_root="$(cd "$script_dir/.." && pwd)"
source_path="$repo_root"
destination_root="$(mkdir -p "$target" && cd "$target" && pwd)"
destination="$destination_root/macbook-cleanup-skill"

if [[ -e "$destination" || -L "$destination" ]]; then
  if [[ "$force" != "true" ]]; then
    echo "Destination already exists: $destination" >&2
    echo "Use --force only after reviewing the existing installation." >&2
    exit 1
  fi
  rm -rf "$destination"
fi

if [[ "$mode" == "copy" ]]; then
  mkdir -p "$destination"
  tar -C "$source_path" \
    --exclude='.git' \
    --exclude='__pycache__' \
    --exclude='reports' \
    -cf - . | tar -C "$destination" -xf -
else
  ln -s "$source_path" "$destination"
fi

printf 'Installed %s at %s\n' "$mode" "$destination"
printf 'Validate with: %s/bin/macbook-cleanup validate-skill %s\n' "$destination" "$destination"
