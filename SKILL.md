---
name: macbook-cleanup-skill
description: Audit and safely reclaim disk storage on a MacBook or macOS developer machine. Use when the user reports low disk space, large System Data, Xcode or simulator bloat, developer cache growth, package-manager caches, old project artifacts, browser-test binaries, or local AI model storage. Run read-only scans first, create a saved cleanup plan, obtain explicit approval, quarantine reversible paths, require separate approval for irreversible commands, verify measured results, and offer restore. Do not use this skill to claim that RAM can be permanently cleaned or to delete personal files, credentials, databases, Docker volumes, virtual-machine disks, emulator user data, Xcode archives, or AI models automatically.
license: MIT
compatibility: macOS cleanup execution; Python 3.10+ and standard Unix tools. Read-only validation and tests can run on other platforms. Designed for coding agents supporting the open Agent Skills format.
metadata:
  author: BigDoor AI Labs Pte. Ltd.
  version: "1.0.0"
  repository: BigDoor-ai/macbook-cleanup-skill
---

# MacBook Cleanup Skill

Safely diagnose and reclaim **disk storage** on macOS developer machines. The phrase “clean MacBook memory” often means storage, not RAM. Use `doctor` to inspect both disk space and memory pressure, but never promise that deleting files permanently improves RAM behavior.

## Mandatory operating rules

1. **Start read-only.** Run `bin/macbook-cleanup doctor`, then `scan`.
2. **Never run as root.** The CLI refuses cleanup as root.
3. **Never improvise deletion commands.** Use only the bundled CLI and its catalog.
4. **Show the user the findings before planning cleanup.** Separate eligible, review-only, and irreversible items.
5. **Create a saved plan.** Do not execute directly from scan output.
6. **Require the exact plan token from explicit user approval.** A vague “clean it” is insufficient for plans above 10 GB, review-tier categories, project artifacts, or irreversible actions.
7. **Use quarantine first.** Reversible paths are moved to `~/.macbook-cleanup/quarantine/<transaction-id>/` and replaced with empty directories where appropriate. Permanent mode requires a separate, explicit approval because it trades rollback for immediate storage reclamation.
8. **Do not bypass active-process checks** unless the user confirms relevant builds, package installs, simulators, test runners, and apps are stopped.
9. **Require separate approval for irreversible commands.** The `--allow-irreversible` flag is never implied by approval of reversible cache cleanup.
10. **Verify afterward.** Report estimated bytes, measured bytes moved, and measured free-space change separately.
11. **Offer restore before purge.** Never purge quarantine in the same approval step as cleanup.
12. **State all failures and skipped items.** Partial cleanup is not total success wearing a confident expression.

## Absolute exclusions

Never automatically delete or broadly clean:

- the home directory or any path outside it
- Desktop, Documents, Downloads, Pictures, Photos, Movies, Music, Public
- iCloud Drive, CloudStorage, Mail, Messages, Safari data, Keychains, account data
- `.ssh`, `.gnupg`, cloud credentials, Kubernetes config, password stores
- source repositories themselves
- databases or Docker volumes
- Docker Desktop VM disks
- virtual machines
- Android emulator user data and snapshots
- Xcode archives
- local AI models or datasets
- Conda environments or Python virtual environments
- project-local `dist`, `build`, `target`, `.venv`, or similar review-tier artifacts without path-by-path approval
- Time Machine local snapshots through undocumented or forceful commands

See [references/SAFETY_MODEL.md](references/SAFETY_MODEL.md) for the complete threat model.

## Standard workflow

### Step 1: Check execution readiness

```bash
bin/macbook-cleanup doctor
```

Confirm:

- platform is Darwin/macOS
- the process is not root
- current free disk space
- relevant tools present
- memory pressure information, when available
- any Time Machine local snapshots, reported without deleting them

### Step 2: Run a read-only audit

General audit:

```bash
bin/macbook-cleanup scan \
  --profile audit \
  --json-report reports/scan.json \
  --markdown-report reports/scan.md
```

Developer-project audit:

```bash
bin/macbook-cleanup scan \
  --profile full-safe \
  --include-projects \
  --root "$HOME/Projects" \
  --inactive-days 30 \
  --large-home-items \
  --json-report reports/scan.json \
  --markdown-report reports/scan.md
```

Profiles:

- `quick`: low-risk common caches
- `web`: Node package caches and browser automation binaries
- `mobile`: Xcode, simulators, CocoaPods, Gradle, and Android tooling
- `python`: pip, uv, Poetry, Conda package cache
- `ai`: Python caches plus report-only model storage
- `full-safe`: broadly safe reversible caches
- `audit`: every catalog category, including report-only areas

### Step 3: Present findings

Use a table with these columns:

| Category | Target | Estimated size | Tier | Mode | Consequence | Active-process warning |
|---|---|---:|---|---|---|---|

Distinguish:

- **quarantine**: reversible direct-path move
- **irreversible**: exact allowlisted tool command
- **review only**: never automatically included

Do not describe estimates as reclaimed space.

### Step 4: Create a plan after category approval

Example safe plan:

```bash
bin/macbook-cleanup plan \
  --profile full-safe \
  --output reports/cleanup-plan.json
```

Example explicitly selected plan:

```bash
bin/macbook-cleanup plan \
  --categories xcode-derived-data,coresimulator-caches,playwright-browsers \
  --output reports/cleanup-plan.json
```

Project artifact plan:

```bash
bin/macbook-cleanup plan \
  --profile quick \
  --include-projects \
  --root "$HOME/Projects" \
  --inactive-days 60 \
  --output reports/project-cleanup-plan.json
```

The CLI creates both JSON and Markdown review copies and prints a token such as `CLEAN-12AB34CD`.

### Step 5: Obtain explicit execution approval

Approval must identify:

- the saved plan path or plan ID
- the estimated total
- review-tier or project paths, when included
- whether irreversible actions are present
- the exact confirmation token

For plans above 10 GB, summarize each category before asking for approval. Do not collapse a 60 GB plan into “some caches.” Human attention is unreliable enough without compression.

### Step 6: Apply the unchanged plan

Reversible quarantine plan:

```bash
bin/macbook-cleanup apply reports/cleanup-plan.json \
  --confirm CLEAN-12AB34CD
```

Separately approved immediate reclamation, without rollback for path items:

```bash
bin/macbook-cleanup apply reports/cleanup-plan.json \
  --confirm CLEAN-12AB34CD \
  --permanent
```

Do not infer permanent approval from approval of quarantine mode. State that `--permanent` deletes approved path targets without restore support.

Plan containing separately approved irreversible commands:

```bash
bin/macbook-cleanup apply reports/cleanup-plan.json \
  --confirm CLEAN-12AB34CD \
  --allow-irreversible
```

Never add `--ignore-active-processes` merely to make the command proceed. Stop relevant processes first and rescan or replan when practical.

### Step 7: Verify and report

After execution, report:

- transaction ID
- status per item
- estimated bytes
- measured bytes moved to quarantine
- free disk space before and after
- net free-space change
- skipped active categories
- failed items
- expected re-download or rebuild effects

Do not claim the cleanup fixed unrelated build failures, application bugs, thermal problems, or memory-pressure issues.

### Step 8: Restore or retain quarantine

List transactions:

```bash
bin/macbook-cleanup transactions
```

Restore:

```bash
bin/macbook-cleanup restore <transaction-id>
```

Restore refuses to overwrite a target that has accumulated new data. Resolve those conflicts manually.

### Step 9: Purge only through a new approval

The transaction output supplies a purge token. Purge is permanent:

```bash
bin/macbook-cleanup purge <transaction-id> \
  --confirm PURGE-12AB34CD
```

Never purge during the same user approval that authorized cleanup.

## Category selection rules

Read [references/CATEGORY_CATALOG.md](references/CATEGORY_CATALOG.md) when selecting categories.

Key rules:

- Profile selection includes only categories deliberately assigned to that profile.
- High-rebuild-cost categories require their exact names in `--categories`.
- Report-only categories remain excluded from automated plans.
- Command actions are exact-match allowlisted and cannot be edited into plans.
- Project artifacts are scanned separately and recent or ambiguous artifacts remain review-only.

## Agent portability

This repository follows the open Agent Skills directory structure. Install it into a supported agent location:

```bash
scripts/install-skill.sh --agent codex
scripts/install-skill.sh --agent claude
scripts/install-skill.sh --target /custom/agent/skills
```

For unsupported agents, provide the absolute path to this `SKILL.md` or install with `--target`. See [references/AGENT_INSTALLATION.md](references/AGENT_INSTALLATION.md).

## Validation

Before trusting a modified copy:

```bash
scripts/dev-check.sh
bin/macbook-cleanup validate-skill .
```

Inspect every script in third-party copies of this skill. A cleanup skill has filesystem access, which makes blind trust an unusually efficient form of data loss.
