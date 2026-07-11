# Architecture

## Routing layer

`workstation_cleanup` is deliberately small. It detects `platform.system()`, maps Darwin to `macbook_cleanup`, maps Windows to `windows_cleanup`, and rejects every other system before importing a cleanup engine.

The environment override used by tests requires both `WORKSTATION_CLEANUP_TEST_PLATFORM` and `WORKSTATION_CLEANUP_ALLOW_TEST_OVERRIDE=1`; it is not a user-facing platform-forcing feature.

## Isolated platform engines

The macOS and Windows packages retain independent implementations for:

- privilege detection
- protected paths
- symlink, junction, and reparse-point behavior
- process detection
- category catalogs
- official cleanup commands
- transaction storage
- restore semantics

This duplication is intentional at the destructive boundary. Platform-specific filesystem assumptions should remain obvious and reviewable rather than hidden behind an abstraction that lies politely.

## Shared contract

Both engines expose the same CLI lifecycle: doctor, scan, plan, apply, transactions, restore, purge, categories, and validate-skill. Reports and plan concepts are structurally compatible, while a plan is executed only by the engine that created it.

## Backward compatibility

`bin/macbook-cleanup` remains a forced macOS entrypoint. `bin/windows-cleanup*` remains a forced Windows entrypoint. `workstation-cleanup` is the preferred universal entrypoint.
