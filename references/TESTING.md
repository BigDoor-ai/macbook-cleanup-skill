# Testing Strategy

## Portable unit tests

Tests use temporary home directories and a platform override. They cover:

- protected path enforcement
- symlink rejection
- category and profile behavior
- bounded size scanning
- project artifact age gates
- plan digest and token validation
- plan tamper rejection and 24-hour expiry
- command allowlisting
- quarantine and permanent execution
- active-process skipping
- restore conflict behavior
- purge confirmation
- report generation
- skill frontmatter validation
- CLI parsing and smoke behavior

## macOS smoke tests

CI on `macos-latest` runs:

- `doctor`
- read-only category listing
- skill validation
- temporary-directory cleanup transaction tests

CI does not target the runner's real developer caches.

## Local validation

```bash
scripts/dev-check.sh
```

## Manual release checklist

1. Review every catalog path and command.
2. Run the complete test suite on a clean temporary home fixture.
3. Run `doctor` and `scan` on at least one Intel Mac and one Apple Silicon Mac when available.
4. Create and apply a small quarantine-only plan.
5. Restore the transaction.
6. Apply and separately purge a test transaction.
7. Confirm no protected path can be planned.
8. Validate `SKILL.md` with this repository's validator and the reference Agent Skills validator when available.
9. Review README commands from a fresh clone.
10. Tag the release only after results are recorded.
