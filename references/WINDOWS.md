# Windows adapter

The Windows adapter is implemented by `windows_cleanup` and selected only when `platform.system()` returns `Windows`.

## Core protections

- refuses Administrator/elevated execution
- confines automatic path actions to the current user profile
- rejects unsafe reparse points, junctions, and path escapes
- protects OneDrive, credentials, browser profiles, personal folders, source repositories, and databases
- keeps Docker Desktop data, WSL disks, VM disks, emulator user data, AI models, archives, and Recycle Bin report-only
- reports locked or access-denied targets instead of requesting elevation
- detects relevant active developer processes before applying a plan

## Primary coverage

Windows Temp and error reports, WinGet cache, Visual Studio caches, VS Code caches, .NET/NuGet, npm/npx/pnpm/Yarn/Bun, pip/uv/Poetry/Conda package cache, Gradle/Android, Playwright/Puppeteer/Cypress, Maven, Cargo, project artifacts, and report-only Docker/WSL/VM/model discovery.

Use `bin/workstation-cleanup.ps1`, `bin/workstation-cleanup.cmd`, or the installed `workstation-cleanup` console command.
