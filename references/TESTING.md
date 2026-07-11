# Testing

The repository contains macOS engine tests, Windows engine tests, and router tests.

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

Current mandatory checks include:

- OS routing and unsupported-platform refusal
- test-only override gating
- category schema and profile behavior
- protected path and path-boundary enforcement
- symlink/reparse-oriented safety behavior through fixtures
- project artifact eligibility
- plan digest, expiry, and tamper rejection
- active-process blocking
- quarantine, restore, purge, and permanent fixture workflows
- report deduplication
- skill validation
- legacy and universal CLI smoke tests

CI must never scan or clean runner caches. Platform execution tests use temporary user-home/profile fixtures and explicit test-only overrides.
