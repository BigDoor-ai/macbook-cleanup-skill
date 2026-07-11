# Architecture

## Components

- `catalog.py`: immutable cleanup category definitions and profiles
- `scanner.py`: bounded, symlink-safe size estimation
- `project_scan.py`: project artifact discovery with age and ambiguity gates
- `planner.py`: plan creation, digesting, token generation, and validation
- `safety.py`: path boundaries, protected paths, fingerprints, and tokens
- `processes.py`: active-process detection
- `executor.py`: quarantine, exact allowlisted commands, transactions, restore, purge
- `doctor.py`: platform, tool, disk, memory-pressure, and snapshot diagnostics
- `reporting.py`: JSON and Markdown reports
- `validate.py`: lightweight Agent Skills structure validation
- `cli.py`: command-line interface

## Data flow

```text
Doctor -> Scan -> Findings -> Plan -> Approval token -> Apply
                                             |          |
                                             |          +-> Transaction manifest
                                             |                      |
                                             +----------------------+
                                                                    |
                                                             Restore or purge
```

## Plan integrity

A plan stores:

- host and home identity
- category and target
- source fingerprint
- estimated size
- consequence and reversibility
- exact command, when applicable
- canonical JSON SHA-256 digest
- confirmation token derived from plan ID and digest

Editing any protected plan field invalidates the digest and token.

## Transaction storage

```text
~/.macbook-cleanup/
├── quarantine/<transaction-id>/...
└── transactions/<transaction-id>.json
```

Restore reports are written beside transaction manifests.

## Why standard-library Python

Cleanup should not require installing a dependency graph before it can remove dependency caches. The runtime uses Python's standard library only.
