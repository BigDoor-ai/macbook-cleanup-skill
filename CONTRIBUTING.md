# Contributing

Contributions are welcome when they preserve the project's safety model.

## Before opening a pull request

```bash
scripts/dev-check.sh
```

## Category additions

A new category must include:

- exact purpose
- narrow target paths or exact command
- tier
- consequence
- reversibility
- process keywords
- profile membership, if any
- explicit-selection decision
- tests
- documentation update

Do not add broad wildcard deletion, root-required behavior, `shell=True`, personal-data paths, automatic model deletion, Docker volume deletion, database deletion, or undocumented system commands.

## Code style

- Python 3.10+
- standard library unless a dependency is strongly justified
- type hints for public functions
- deterministic JSON output
- helpful errors
- no swallowed failures

## Pull request scope

Keep changes narrow. Cleanup software benefits from boring diffs and suspicious reviewers.
