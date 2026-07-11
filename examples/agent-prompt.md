# Ready-to-use prompts

## Install and audit only

```text
Install the Developer Workstation Cleanup Skill from:
https://github.com/BigDoor-ai/macbook-cleanup-skill

Use the repository's installation method for the current coding agent and operating system. Read README.md, SKILL.md, and the selected platform reference.

Run `workstation-cleanup detect`, then `doctor`, then a read-only `scan --profile audit`.

Present the detected OS and adapter, installed developer tools, largest storage categories, estimated sizes, safety tiers, rebuild consequences, and cleanup eligibility.

Do not create a cleanup plan or token. Do not delete, move, quarantine, modify, uninstall, purge, elevate privileges, or change configuration. Stop after the audit and recommendations.
```

## Full guarded workflow

```text
Use the installed Developer Workstation Cleanup Skill. Detect macOS or Windows and load only the matching platform engine. Run doctor and an audit scan first. Present findings and stop for exact category approval. After approval, create a saved plan, show its token and consequences, and do not apply it until I provide that exact token. Use quarantine by default. Permanent or irreversible actions require separate explicit approval. Never automatically remove personal files, credentials, repositories, databases, Docker volumes, WSL/VM disks, emulator user data, archives, or AI models. Verify measured results and failures after any approved action.
```
