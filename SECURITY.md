# Security Policy

## Supported versions

| Version | Supported |
|---|---|
| 1.x | Yes |
| <1.0 | No |

## Reporting a vulnerability

Do not open a public issue for vulnerabilities that could cause data loss, command execution, path traversal, symlink escape, plan tampering, or credential exposure.

Report privately to the repository maintainers through GitHub's private vulnerability reporting feature when enabled, or contact BigDoor AI Labs Pte. Ltd. through its official business channels.

Include:

- affected version or commit
- macOS version and architecture
- minimal reproduction
- expected and observed behavior
- whether any real data was affected

## Security principles

- no elevated privileges
- no shell-interpreted commands
- exact command allowlist
- home-bound path operations
- protected path denylist
- symlink refusal
- saved-plan integrity checks
- quarantine-first cleanup
- explicit irreversible and purge approvals

## Third-party forks

Review every file before installing a fork. `SKILL.md` and helper scripts are executable operational instructions to an agent, not decorative Markdown.
