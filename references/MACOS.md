# macOS adapter

The macOS adapter is implemented by `macbook_cleanup` and selected only when `platform.system()` returns `Darwin`.

## Core protections

- refuses root
- confines automatic path actions to the current home directory
- rejects symlinks and unsafe ancestors
- protects iCloud, CloudStorage, Keychains, Mail, Messages, browser/account data, credentials, and personal folders
- keeps Docker disks/volumes, VMs, Xcode archives, emulator data, AI models, and Time Machine snapshots report-only
- detects relevant active developer processes before applying a plan

## Primary coverage

Xcode DerivedData, documentation cache, SwiftPM, CoreSimulator caches/logs, Homebrew downloads/cleanup, npm/npx/pnpm/Yarn/Bun, pip/uv/Poetry/Conda package cache, CocoaPods, Gradle, Android tooling, Playwright/Puppeteer/Cypress, Maven, Cargo, project artifacts, Docker/model/VM/archive discovery.

Use `bin/macbook-cleanup` for backward compatibility or `bin/workstation-cleanup` for automatic routing.
