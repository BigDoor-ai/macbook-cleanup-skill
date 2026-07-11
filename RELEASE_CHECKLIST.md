# Release Checklist

## Automated checks

- [x] Python compilation
- [x] Unit and integration tests
- [x] Shell syntax validation
- [x] Internal skill validation
- [x] Official `agentskills validate` reference validation
- [x] Wheel build without runtime dependencies
- [x] Fresh virtual-environment installation
- [x] CLI version and category smoke tests
- [x] Temporary-fixture scan and plan
- [x] Temporary-fixture quarantine and restore
- [x] Temporary-fixture permanent cleanup
- [x] Dangerous-pattern source scan

## Repository checks

- [x] README
- [x] SKILL.md under recommended progressive-disclosure limit
- [x] License
- [x] Security policy
- [x] Contribution guide
- [x] Code of conduct
- [x] Changelog
- [x] Agent-specific OpenAI metadata
- [x] Generic installer and uninstaller
- [x] GitHub Actions workflow
- [x] Issue and pull-request templates
- [x] Dependabot configuration
- [x] Release packaging script

## Required before public release

- [ ] Run read-only audit on an Apple Silicon Mac
- [ ] Run quarantine, restore, and permanent cleanup on an Apple Silicon test account
- [ ] Run read-only audit on an Intel Mac, if support is claimed
- [ ] Validate Xcode and Simulator categories on currently supported Xcode versions
- [ ] Validate Homebrew paths on Apple Silicon and Intel installations
- [ ] Validate package-manager paths with installed npm, pnpm, Yarn, Bun, pip, uv, Poetry, CocoaPods, and Gradle examples
- [ ] Test at least one 10 GB+ plan and one 100,000+ file cache fixture
- [ ] Review performance and memory use on very large directory trees
- [ ] Review all README commands from a clean clone
- [ ] Review GitHub repository settings and enable private vulnerability reporting
- [ ] Create local commit and inspect final diff
- [ ] Push only after explicit approval
- [ ] Let CI pass on GitHub-hosted Ubuntu and macOS runners
- [ ] Create signed or checksummed release artifact

## Current release decision

**Status: Release candidate, not production-proven.**

The package is ready for local review and a first GitHub push. Physical macOS hardware validation and hosted CI have not yet occurred.
