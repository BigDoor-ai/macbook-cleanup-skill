# MacBook Cleanup Skill

A safety-first, agent-ready toolkit for auditing and reclaiming **disk storage** on macOS developer machines.

It is designed for Codex, Claude Code, and any coding agent that supports the open `SKILL.md` Agent Skills format. It also works as a standalone command-line tool.

> This project cleans storage, not “RAM.” It reports macOS memory pressure in `doctor`, but it does not pretend that deleting cache folders permanently clears memory. Computers remain annoyingly literal.

## Why this project exists

Developer Macs accumulate large, reproducible artifacts across Xcode, iOS Simulator, Homebrew, npm, npx, pnpm, Yarn, Bun, Python package managers, CocoaPods, Gradle, Android tools, Playwright, Puppeteer, Cypress, Rust, Maven, Docker, and local AI tooling.

Many cleanup scripts respond by deleting broad directories immediately. This project uses a stricter sequence:

1. **Doctor**: inspect platform, disk, tools, memory pressure, and snapshots.
2. **Scan**: estimate storage without modifying anything.
3. **Plan**: write a tamper-evident JSON plan and Markdown review copy.
4. **Approve**: require the exact confirmation token.
5. **Apply**: quarantine reversible targets and separately gate irreversible commands.
6. **Verify**: record measured bytes and free-space change.
7. **Restore or purge**: restore safely, or permanently purge in a later approval step.

## Core safety properties

- macOS-only execution
- refuses root execution
- read-only scan by default
- no `shell=True`
- exact allowlist for irreversible commands
- saved plans with SHA-256 digest and confirmation token
- path fingerprint validation before execution
- home-directory boundary enforcement
- protected personal and credential paths
- symlink and symlink-ancestor rejection
- active-process checks
- quarantine-first path cleanup
- restore manifests
- separate purge confirmation
- report-only handling for Docker data, Xcode archives, emulator data, AI models, Trash, and broad application caches
- standard-library Python runtime with no network dependency

## What it can inspect

### Reversible or rebuildable developer data

- Xcode DerivedData and documentation cache
- SwiftPM cache
- CoreSimulator caches and logs
- Homebrew downloads
- npm and npx caches
- Yarn and Bun caches
- pnpm shared store, explicit opt-in
- pip, uv, and Poetry caches
- Conda package cache, explicit opt-in
- CocoaPods cache
- Gradle caches and distributions, explicit opt-in
- Android tooling cache
- Playwright, Puppeteer, and Cypress browsers, explicit opt-in
- Maven and Cargo caches, explicit opt-in
- inactive project artifacts such as `node_modules`, `.next`, `.turbo`, `.pytest_cache`, and `__pycache__`

### Report-only areas

- Docker Desktop data
- Xcode archives
- Android virtual devices and SDK installations
- iOS Simulator devices and local iPhone/iPad backups
- virtual-machine data
- Ollama, Hugging Face, and LM Studio model storage
- Trash
- broad `~/Library/Caches`
- large non-personal home-directory items
- Time Machine local snapshots

Report-only means the tool identifies storage but does not include it in an automated cleanup plan.

## Quick start

Requirements:

- macOS
- Python 3.10 or newer
- no third-party Python packages

Clone the repository, then run:

```bash
bin/macbook-cleanup doctor
bin/macbook-cleanup scan --profile audit
```

Create reports:

```bash
mkdir -p reports
bin/macbook-cleanup scan \
  --profile full-safe \
  --include-projects \
  --root "$HOME/Projects" \
  --inactive-days 30 \
  --large-home-items \
  --json-report reports/scan.json \
  --markdown-report reports/scan.md
```

Plans expire after 24 hours, and incomplete scans are never eligible for execution. Create a cleanup plan:

```bash
bin/macbook-cleanup plan \
  --profile full-safe \
  --output reports/cleanup-plan.json
```

Review `reports/cleanup-plan.md`, then apply using the token printed by the plan command. Quarantine mode preserves rollback but does not immediately reclaim blocks on the same disk:

```bash
bin/macbook-cleanup apply reports/cleanup-plan.json \
  --confirm CLEAN-XXXXXXXX
```

After a separate explicit approval, immediate permanent reclamation is available:

```bash
bin/macbook-cleanup apply reports/cleanup-plan.json \
  --confirm CLEAN-XXXXXXXX \
  --permanent
```

Permanent mode cannot be restored by this project.

List and restore transactions:

```bash
bin/macbook-cleanup transactions
bin/macbook-cleanup restore txn-YYYYMMDDTHHMMSSZ-XXXXXXXX
```

Permanently purge a quarantine only after a separate review:

```bash
bin/macbook-cleanup purge txn-YYYYMMDDTHHMMSSZ-XXXXXXXX \
  --confirm PURGE-XXXXXXXX
```

## Profiles

| Profile | Intended use | Automatic scope |
|---|---|---|
| `quick` | Routine cleanup | Low-risk common caches |
| `web` | Web developers | Node caches and selected browser tooling |
| `mobile` | iOS/Android developers | Xcode, simulators, CocoaPods, Gradle, Android |
| `python` | Python developers | pip, uv, Poetry, selected Conda data |
| `ai` | Local AI developers | Python caches plus report-only model discovery |
| `full-safe` | Broad cleanup | Reversible categories with reasonable rebuild cost |
| `audit` | Investigation | Entire catalog, including report-only areas |

Some expensive categories are never selected merely by profile. They require explicit names in `--categories`.

## Explicit category example

```bash
bin/macbook-cleanup plan \
  --categories xcode-derived-data,coresimulator-caches,playwright-browsers \
  --output reports/mobile-plan.json
```

List every category:

```bash
bin/macbook-cleanup categories
```

## Project artifact scanning

The scanner can inspect project roots without deleting repositories:

```bash
bin/macbook-cleanup scan \
  --profile quick \
  --include-projects \
  --root "$HOME/Projects" \
  --project-min-size-mb 250 \
  --inactive-days 60
```

Automatically eligible names include inactive `node_modules`, `.next`, `.nuxt`, `.turbo`, `.parcel-cache`, `.vite`, `.pytest_cache`, `.mypy_cache`, `.ruff_cache`, `__pycache__`, and coverage caches.

Ambiguous artifacts such as `dist`, `build`, `target`, `.venv`, `venv`, `.tox`, and project `.gradle` directories remain review-only.

## Copy-paste prompt: install and run an audit only

Paste this into Codex, Claude Code, or another coding agent. It instructs the agent to install the skill and perform a read-only audit without making any changes to the Mac.

```text
Install the MacBook Cleanup Skill from:
https://github.com/BigDoor-ai/macbook-cleanup-skill

Use the installation method documented in the repository for the coding agent you are currently running in. Review the repository's README.md, SKILL.md, and safety instructions before running anything.

After installation, use the skill in AUDIT-ONLY mode.

Required workflow:
1. Confirm the machine is running macOS.
2. Confirm you are not running as root and do not use sudo.
3. Run the skill's doctor command.
4. Run a read-only scan using the audit profile.
5. Identify the largest developer-related storage categories.
6. Present a table containing the category, path or tool, estimated size, safety tier, rebuildability, consequence of removal, and whether the category could be eligible for cleanup.
7. Clearly separate protected, report-only, ambiguous, personal, credential-related, database, Docker-volume, virtual-machine, AI-model, Xcode-archive, emulator-user-data, and source-code locations.
8. Recommend possible next actions ordered from lowest risk to highest risk.

Strict restrictions:
- Do not create a cleanup plan.
- Do not request or generate a cleanup confirmation token.
- Do not execute apply, restore, purge, or permanent-cleanup commands.
- Do not delete, move, quarantine, modify, compress, archive, uninstall, or purge anything.
- Do not change package-manager, simulator, Docker, Xcode, Android, Python, Node.js, Homebrew, or system configuration.
- Do not modify this repository or any project repository.
- Stop after presenting the audit findings and recommendations.

Begin by installing the skill, then perform the read-only doctor and audit scan only.
```

## Install as an Agent Skill

### Codex

```bash
scripts/install-skill.sh --agent codex
```

The installer links the repository into:

```text
~/.agents/skills/macbook-cleanup-skill
```

### Claude Code

```bash
scripts/install-skill.sh --agent claude
```

The installer links it into:

```text
~/.claude/skills/macbook-cleanup-skill
```

### Any other agent

```bash
scripts/install-skill.sh --target /path/to/agent/skills
```

Agents that do not implement skill discovery can still be instructed to read the repository's `SKILL.md` directly.

The installer defaults to a symbolic link, so updates to the local checkout are immediately available to the agent. Use `--copy` for an independent installation.

## Ready-to-use prompt for Codex and Claude Code

After installing the skill, copy and paste the prompt below into Codex, Claude Code, or another coding agent:

```text
Use the installed `macbook-cleanup-skill` to safely audit and clean storage on this MacBook.

Follow the skill's `SKILL.md` and safety rules exactly. Start by confirming macOS and non-root execution, then run `doctor` and a read-only `audit` scan. Present the largest developer-related storage categories in a table with estimated size, safety tier, rebuildability, removal consequence, and cleanup eligibility. Do not modify anything during the audit. Stop after presenting findings and wait for my explicit approval before creating a plan. Do not execute any plan until I provide the exact confirmation token. Use quarantine by default, and use permanent cleanup only after explicit approval. Never remove personal files, credentials, repositories, databases, Docker volumes, virtual machines, AI models, Xcode archives, emulator user data, or project source code. After any approved execution, report measured bytes, free space before and after, skipped items, failures, and rebuild requirements.

Begin with the read-only doctor and audit scan only.
```

For the full step-by-step prompt and an audit-only variant, see [`examples/agent-prompt.md`](examples/agent-prompt.md).

## CLI reference

```text
macbook-cleanup doctor
macbook-cleanup scan [scan options]
macbook-cleanup plan [scan options] --output PLAN.json
macbook-cleanup apply PLAN.json --confirm CLEAN-XXXXXXXX [--permanent]
macbook-cleanup transactions
macbook-cleanup restore TRANSACTION_ID
macbook-cleanup purge TRANSACTION_ID --confirm PURGE-XXXXXXXX
macbook-cleanup categories
macbook-cleanup validate-skill [SKILL_ROOT]
```

Run `bin/macbook-cleanup <command> --help` for complete arguments.

## Understanding the numbers

The tool reports different measures deliberately:

| Measure | Meaning |
|---|---|
| Estimated bytes | Sum of visible file sizes during scan |
| Plan-eligible bytes | Findings allowed into a plan after policy gates |
| Measured moved bytes | File sizes moved into quarantine |
| Net free-space change | Difference in filesystem free space before and after |

These figures may differ because of APFS clones, compression, sparse files, snapshots, purgeable space, open file handles, and caches changing while the scan runs.

## Repository structure

```text
.
├── SKILL.md
├── agents/openai.yaml
├── bin/macbook-cleanup
├── src/macbook_cleanup/
├── scripts/
├── references/
├── examples/
├── tests/
└── .github/workflows/ci.yml
```

The main `SKILL.md` stays focused enough for progressive loading. Detailed safety, category, installation, architecture, and testing guidance lives in `references/`.

## Development

Run the complete local check:

```bash
scripts/dev-check.sh
```

Individual checks:

```bash
python3 -m compileall -q src tests
PYTHONPATH=src python3 -m unittest discover -s tests -v
bin/macbook-cleanup validate-skill .
bash -n bin/macbook-cleanup scripts/*.sh
```

The CI workflow runs portable tests on Ubuntu and macOS, plus macOS CLI smoke tests. Cleanup actions are tested against temporary directories and platform overrides, never against CI host caches.

## Release package

```bash
scripts/package-release.sh
```

This runs the complete local check, creates a versioned skill ZIP, preserves executable bits, and writes a SHA-256 checksum.

## Security

Treat cleanup skills as executable software. Review the repository before installation, especially after forks or third-party modifications.

See [SECURITY.md](SECURITY.md) and [references/SAFETY_MODEL.md](references/SAFETY_MODEL.md).

## Limitations

- Version 1.0 executes cleanup only on macOS.
- It does not clean system-wide directories requiring administrator access.
- It does not promise a specific amount of reclaimed storage.
- Restore refuses to overwrite targets containing newly created data.
- Quarantined files still consume disk space until moved to another volume or purged. Quarantine provides rollback, not immediate physical reclamation. Use separately approved `--permanent` mode for immediate deletion of approved path targets.
- Moving large folders within the same APFS volume can be fast but may not immediately increase free space. Permanent reclamation occurs after explicit purge.

## License

MIT License. Copyright © 2026 BigDoor AI Labs Pte. Ltd.
