# Developer Workstation Cleanup Skill

A safety-first coding-agent skill for auditing and reclaiming developer storage on **macOS and Windows**.

The universal CLI detects the installed operating system and loads only the matching platform engine. It never mixes macOS paths or commands with Windows paths or commands. Linux and other systems are explicitly unsupported in version 2.0.

> Audit first. Plan second. Change nothing until the user approves exact categories and the saved-plan confirmation token. Apparently storage maintenance benefits from consent.

## Supported platforms

| Platform | Status | Primary coverage |
|---|---|---|
| macOS | Supported | Xcode, Simulator, Homebrew, Node, Python, Gradle, CocoaPods, browser testing, local AI discovery |
| Windows 10/11 | Supported | Visual Studio, NuGet, WinGet, Node, Python, Android, Gradle, browser testing, WSL/Docker/VM discovery |
| Linux | Not supported | Router stops without loading a cleanup engine |

## Copy-paste prompt: install and run an audit only

Paste this into Codex, Claude Code, or another coding agent:

```text
Install the Developer Workstation Cleanup Skill from:
https://github.com/BigDoor-ai/macbook-cleanup-skill

Use the installation method documented in the repository for the coding agent and operating system you are currently running. Review README.md, SKILL.md, and the platform safety reference before running anything.

After installation:
1. Run `workstation-cleanup detect` and report the detected operating system, version, architecture, and selected adapter.
2. Confirm the operating system is macOS or Windows.
3. Confirm the process is not root or Administrator. Do not use sudo or elevation.
4. Run `workstation-cleanup doctor`.
5. Run a read-only scan using the `audit` profile.
6. Present the largest developer-related storage categories in a table with path/tool, estimated size, safety tier, rebuild consequence, and cleanup eligibility.
7. Clearly separate protected, report-only, ambiguous, personal, credential, database, Docker-volume, VM, WSL-disk, AI-model, archive, emulator-user-data, OneDrive/iCloud, and source-code locations.
8. Recommend possible next actions ordered from lowest risk to highest risk.

Strict restrictions:
- Do not create a cleanup plan.
- Do not generate or request a confirmation token.
- Do not run apply, restore, purge, permanent cleanup, uninstall, package-manager cleanup, or configuration commands.
- Do not delete, move, quarantine, compress, archive, modify, or purge anything.
- Do not modify this repository or any project repository.
- Stop after presenting the audit findings and recommendations.

Begin by installing the skill, detecting the OS, and performing only the read-only doctor and audit scan.
```

## Quick start

### macOS or Unix shell

```bash
git clone https://github.com/BigDoor-ai/macbook-cleanup-skill.git
cd macbook-cleanup-skill
scripts/install-skill.sh --agent codex
bin/workstation-cleanup detect
bin/workstation-cleanup doctor
bin/workstation-cleanup scan --profile audit
```

For Claude Code:

```bash
scripts/install-skill.sh --agent claude
```

### Windows PowerShell

```powershell
git clone https://github.com/BigDoor-ai/macbook-cleanup-skill.git
Set-Location macbook-cleanup-skill
powershell -ExecutionPolicy Bypass -File .\scripts\install-skill.ps1 -Agent codex
.\bin\workstation-cleanup.ps1 detect
.\bin\workstation-cleanup.ps1 doctor
.\bin\workstation-cleanup.ps1 scan --profile audit
```

For Claude Code:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\install-skill.ps1 -Agent claude
```

## Universal commands

```text
workstation-cleanup detect [--json]
workstation-cleanup doctor
workstation-cleanup scan [scan options]
workstation-cleanup plan [scan options] --output PLAN.json
workstation-cleanup apply PLAN.json --confirm CLEAN-XXXXXXXX [--permanent]
workstation-cleanup transactions
workstation-cleanup restore TRANSACTION_ID
workstation-cleanup purge TRANSACTION_ID --confirm PURGE-XXXXXXXX
workstation-cleanup categories
workstation-cleanup validate-skill [SKILL_ROOT]
```

The universal router automatically routes:

- `Darwin` → `macbook_cleanup`
- `Windows` → `windows_cleanup`
- anything else → stop with an unsupported-platform error

## Backward compatibility

The original macOS command remains available:

```bash
bin/macbook-cleanup doctor
bin/macbook-cleanup scan --profile audit
```

Windows-specific launchers are also included:

```powershell
.\bin\windows-cleanup.ps1 doctor
.\bin\windows-cleanup.cmd doctor
```

## Safety model

Both engines follow the same workflow:

1. detect platform
2. doctor
3. read-only scan
4. user review
5. signed saved plan
6. exact token approval
7. quarantine by default
8. separate approval for permanent or irreversible actions
9. measured verification
10. restore or separately approved purge

Absolute exclusions include personal files, credentials, source repositories, databases, Docker volumes, VM disks, WSL virtual disks, emulator user data, archives, and local AI models unless a future explicitly reviewed feature says otherwise. They remain protected or report-only in version 2.0.

See:

- [Safety model](references/SAFETY_MODEL.md)
- [macOS behavior](references/MACOS.md)
- [Windows behavior](references/WINDOWS.md)
- [Architecture](references/ARCHITECTURE.md)

## Profiles

| Profile | Intended use |
|---|---|
| `quick` | Low-risk common caches |
| `web` | Node and browser automation tooling |
| `mobile` | Xcode/iOS or Android/Gradle tooling |
| `python` | pip, uv, Poetry, and selected Conda cache data |
| `ai` | Developer caches plus report-only local-model discovery |
| `full-safe` | Broad reversible developer caches |
| `audit` | Full platform catalog including report-only areas |

## Repository structure

```text
src/
├── workstation_cleanup/   # OS detection and routing
├── macbook_cleanup/       # isolated macOS engine
└── windows_cleanup/       # isolated Windows engine
```

Platform-specific path rules, privilege checks, process detection, categories, and execution remain isolated. Shared public behavior is provided through the universal router and common workflow contract.

## Development

macOS or Linux portable checks:

```bash
scripts/dev-check.sh
```

Windows checks:

```powershell
powershell -File .\scripts\dev-check.ps1
```

Tests use temporary home/profile fixtures and explicit test-only platform overrides. They never scan or clean CI host caches.

## Limitations

- Physical Windows testing is still required for junctions, reparse points, locked files, OneDrive placeholders, long paths, antivirus interference, and execution policies.
- Physical macOS testing should continue across Apple Silicon and Intel where available.
- Quarantine on the same volume provides rollback but may not immediately increase free space.
- Estimated visible bytes and measured free-space changes can differ because of filesystem behavior.
- The tool does not promise a specific amount of reclaimed storage.

## License

MIT License. Copyright © 2026 BigDoor AI Labs Pte. Ltd.
