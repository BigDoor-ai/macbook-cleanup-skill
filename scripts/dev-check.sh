#!/usr/bin/env bash
set -euo pipefail

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$repo_root"

printf '\n[1/5] Python compilation\n'
python3 -m compileall -q src tests

printf '\n[2/5] Unit tests\n'
PYTHONPATH=src python3 -m unittest discover -s tests -v

printf '\n[3/5] Shell syntax\n'
bash -n bin/macbook-cleanup scripts/*.sh

printf '\n[4/5] Skill validation\n'
bin/macbook-cleanup validate-skill .

printf '\n[5/5] CLI smoke tests\n'
bin/macbook-cleanup --version
bin/macbook-cleanup categories >/dev/null
bin/macbook-cleanup doctor --json >/dev/null

printf '\nAll local checks passed. No cleanup action was executed.\n'
