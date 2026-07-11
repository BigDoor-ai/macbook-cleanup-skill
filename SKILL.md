---
name: macbook-cleanup-skill
description: Automatically detect macOS or Windows and safely audit or reclaim developer workstation disk storage using the matching isolated platform engine. Use for low disk space, developer cache growth, Xcode or Simulator storage, Visual Studio or NuGet caches, Node/Python/Gradle/browser tooling, Docker/WSL/VM/model storage discovery, or old project artifacts. Always detect the OS, run doctor and a read-only audit first, present findings, create a saved plan only after explicit category approval, require the exact token, quarantine reversible paths by default, and separately approve irreversible or permanent actions. Never automatically delete personal files, credentials, source repositories, databases, Docker volumes, VM disks, WSL disks, emulator user data, archives, or AI models.
license: MIT
compatibility: Cleanup execution on macOS and Windows 10/11; Python 3.10+. Unsupported systems are rejected before a platform engine is loaded.
metadata:
  author: BigDoor AI Labs Pte. Ltd.
  version: "2.0.0"
  repository: BigDoor-ai/macbook-cleanup-skill
---

# Developer Workstation Cleanup Skill

Use one universal workflow while keeping operating-system behavior isolated.

## Mandatory routing

1. Run `workstation-cleanup detect`.
2. Accept only `Darwin` or `Windows`.
3. On Darwin, use the macOS engine and [references/MACOS.md](references/MACOS.md).
4. On Windows, use the Windows engine and [references/WINDOWS.md](references/WINDOWS.md).
5. On any other system, stop. Do not improvise cleanup commands.
6. Never mix paths, process checks, package-manager commands, or safety rules between platforms.

## Mandatory workflow

1. **Detect** the operating system and adapter.
2. **Doctor** the workstation without modifying it.
3. **Audit** with `scan --profile audit`.
4. **Present** findings as eligible, report-only, protected, ambiguous, and irreversible.
5. **Stop** until the user approves exact categories.
6. **Plan** into a saved JSON file.
7. **Show** plan size, categories, expiry, consequences, and token.
8. **Apply** only after the user provides the exact token.
9. **Quarantine first** unless permanent deletion is separately and explicitly approved.
10. **Verify** estimated bytes, measured moved/deleted bytes, free space before/after, failures, and rebuild effects.
11. **Restore or retain** quarantine before any separately approved purge.

## Privilege rules

- macOS: never run as root and never use `sudo`.
- Windows: never run as Administrator or elevate PowerShell/CMD.
- Refuse execution when privilege checks fail.

## Audit-only command sequence

macOS or installed console script:

```bash
workstation-cleanup detect
workstation-cleanup doctor
workstation-cleanup scan --profile audit
```

Windows checkout:

```powershell
.\bin\workstation-cleanup.ps1 detect
.\bin\workstation-cleanup.ps1 doctor
.\bin\workstation-cleanup.ps1 scan --profile audit
```

Audit commands must not create plans, tokens, transactions, quarantines, or configuration changes.

## Absolute exclusions

Never automatically delete or broadly clean:

- personal folders and cloud-synchronised user content
- credentials, keychains, SSH/GPG/cloud/Kubernetes configuration, browser profiles
- source repositories themselves
- databases or Docker volumes
- Docker Desktop virtual disks
- WSL distributions or virtual disks
- virtual machines
- emulator user data and snapshots
- Xcode archives or other release archives
- local AI models and datasets
- OneDrive/iCloud content
- paths outside the current user home/profile

## Platform details

- [macOS categories and safeguards](references/MACOS.md)
- [Windows categories and safeguards](references/WINDOWS.md)
- [Complete threat model](references/SAFETY_MODEL.md)
- [Architecture](references/ARCHITECTURE.md)
- [Testing](references/TESTING.md)

Do not claim that deleting disk caches permanently clears RAM or fixes unrelated application, build, thermal, or performance problems.
