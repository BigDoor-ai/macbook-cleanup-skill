#!/usr/bin/env bash
set -euo pipefail
repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$repo_root"
printf '\n[1/6] Python compilation\n'
python3 -m compileall -q src tests
printf '\n[2/6] Unit tests\n'
PYTHONPATH=src python3 -m unittest discover -s tests -v
printf '\n[3/6] Shell syntax\n'
bash -n bin/macbook-cleanup bin/workstation-cleanup scripts/*.sh
printf '\n[4/6] Skill validation\n'
PYTHONPATH=src python3 -m workstation_cleanup --version
bin/macbook-cleanup validate-skill .
printf '\n[5/6] Universal router smoke tests\n'
PYTHONPATH=src WORKSTATION_CLEANUP_TEST_PLATFORM=Darwin WORKSTATION_CLEANUP_ALLOW_TEST_OVERRIDE=1 MACBOOK_CLEANUP_TEST_PLATFORM=Darwin python3 -m workstation_cleanup detect --json >/dev/null
PYTHONPATH=src WORKSTATION_CLEANUP_TEST_PLATFORM=Windows WORKSTATION_CLEANUP_ALLOW_TEST_OVERRIDE=1 WINDOWS_CLEANUP_TEST_PLATFORM=Windows python3 -m workstation_cleanup detect --json >/dev/null
printf '\n[6/6] Legacy macOS CLI smoke tests\n'
bin/macbook-cleanup --version
bin/macbook-cleanup categories >/dev/null
printf '\nAll local checks passed. No cleanup action was executed.\n'
