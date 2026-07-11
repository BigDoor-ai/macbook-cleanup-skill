# Repository Agent Instructions

This repository contains filesystem cleanup software. Treat every change as potentially destructive.

## Development rules

1. Never run cleanup commands against the host's real home directory during development or CI.
2. Use temporary home fixtures and set `MACBOOK_CLEANUP_TEST_PLATFORM=Darwin` only inside tests.
3. Never add `sudo`, `shell=True`, `os.system`, `eval`, remote scripts, broad wildcards, or network-fetched commands.
4. Never broaden automatic cleanup to personal files, credentials, databases, Docker volumes, virtual machines, emulator user data, Xcode archives, or AI models.
5. New path categories must remain inside the current user's home directory and include tests.
6. New command categories must be exact tuples in the catalog, irreversible, explicitly selected, and separately approved.
7. Run `scripts/dev-check.sh` after changes.
8. Run the official Agent Skills validator when available:

```bash
agentskills validate .
```

9. Do not commit generated reports, quarantine data, transaction manifests, package builds, caches, or test fixtures.
10. Do not push, release, or publish without explicit user approval.
