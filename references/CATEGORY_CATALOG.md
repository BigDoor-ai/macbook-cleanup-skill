# Category Catalog

The executable catalog is defined in `src/macbook_cleanup/catalog.py`. This document explains the policy.

## Tiers

| Tier | Meaning | Default action |
|---|---|---|
| `safe` | Commonly reproducible cache with limited operational cost | Quarantine after plan approval |
| `rebuild` | Reproducible but may require substantial download, indexing, or compilation | Explicit selection for expensive categories |
| `review` | May contain valuable state or very large downloads | Report only |
| `irreversible` | Exact tool command with no built-in rollback | Explicit category plus separate irreversible approval |

## Safe categories

- `xcode-derived-data`
- `xcode-documentation-cache`
- `coresimulator-logs`
- `homebrew-cache`
- `npm-cache`
- `npx-cache`
- `yarn-cache`
- `bun-cache`
- `pip-cache`
- `uv-cache`
- `poetry-cache`
- `android-cache`
- `cocoapods-cache`

## Rebuild categories

Some appear in profiles; high-cost categories require exact `--categories` selection.

- `swiftpm-cache`
- `ios-device-support`
- `coresimulator-caches`
- `pnpm-store`
- `playwright-browsers`
- `puppeteer-cache`
- `cypress-cache`
- `conda-package-cache`
- `gradle-cache`
- `gradle-distributions`
- `maven-cache`
- `cargo-registry-cache`

## Irreversible categories

- `unavailable-simulators`: `xcrun simctl delete unavailable`
- `homebrew-cleanup`: `brew cleanup -s`

The executor accepts only exact command tuples from the built-in catalog.

## Report-only categories

- `huggingface-cache`
- `ollama-models`
- `lm-studio-models`
- `docker-data`
- `simulator-devices`
- `ios-device-backups`
- `android-sdk`
- `virtual-machine-data`
- `xcode-archives`
- `android-avds`
- `trash`
- `generic-user-caches`
- large home items discovered by the optional scanner

## Project artifacts

### Potentially plan-eligible when old enough

- `node_modules`
- `.next`
- `.nuxt`
- `.turbo`
- `.parcel-cache`
- `.vite`
- `.pytest_cache`
- `.mypy_cache`
- `.ruff_cache`
- `__pycache__`
- coverage cache directories

### Always review-only

- `dist`
- `build`
- `target`
- `.venv`
- `venv`
- `.tox`
- project `.gradle`

The scanner prunes discovered artifact directories and never deletes the repository root.
