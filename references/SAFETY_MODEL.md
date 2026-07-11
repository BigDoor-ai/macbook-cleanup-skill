# Safety Model

## Goal

Reclaim reproducible developer storage while minimizing the probability and impact of deleting valuable user data.

## Threats considered

### Over-broad deletion

A cache label does not prove that every descendant is disposable. The tool uses an explicit catalog of narrow targets and never recursively deletes the entire home directory, `~/Library`, or broad personal locations.

### Path traversal and symlink attacks

A malicious or accidentally modified plan could point outside the expected location or through a symlink. Execution:

- requires every path to remain under the current user's resolved home directory
- rejects the home directory itself
- rejects protected path prefixes
- rejects symlink targets and symlink ancestors
- rechecks paths immediately before moving them

### Plan tampering

Plans contain a SHA-256 digest over canonical JSON and a derived confirmation token. Execution rejects edited plans. The token is an acknowledgement mechanism, not cryptographic authentication against a malicious local administrator.

### Time-of-check to time-of-use changes

Each path plan item records device, inode, type, and existence metadata. Execution checks stable fingerprint fields. This reduces accidental substitution between scan and apply. It cannot eliminate all filesystem races, so the tool also avoids elevated privileges and broad targets.

### Active applications

Deleting caches during builds or package installations can corrupt ongoing work. The executor checks relevant process keywords and skips affected categories by default.

### Irreversible commands

Tool commands such as `brew cleanup -s` or `xcrun simctl delete unavailable` cannot be restored by this project. They require:

- exact category selection
- saved plan inclusion
- exact command allowlist match
- confirmation token
- separate `--allow-irreversible` flag

No command is executed through a shell.

### Quarantine conflicts

Applications can recreate a cache after cleanup. Restore refuses to overwrite a non-empty recreated target. Users must reconcile new and quarantined data manually.

### Misleading storage reporting

Visible file sizes do not equal reclaimable physical blocks on APFS. Reports distinguish estimates, moved bytes, and net free-space change.

## Protected data

The following classes are never eligible for automatic cleanup:

- personal user folders
- cloud-synced document stores
- credentials and keys
- account databases
- mail and messages
- browser user data
- source repository roots
- databases and Docker volumes
- virtual machine disks
- emulator user data
- Xcode archives
- local AI models

## Trust boundary

The skill and CLI run with the current user's permissions. A modified copy can access whatever that user can access. Users should review all files before installing third-party forks.

## Recovery model

Direct-path actions move targets into a transaction-specific quarantine. The original empty directory may be recreated for application compatibility. Restore is available until quarantine is purged.

Because quarantine remains on the same disk by default, it may not immediately reclaim physical storage. This is intentional: rollback and immediate physical reclamation are conflicting goals. After validation, a separately confirmed purge reclaims the quarantined blocks.

## Non-goals

The project does not:

- bypass macOS permissions
- manipulate SIP
- delete system-wide caches
- force Time Machine snapshot deletion
- promise to fix application performance
- automatically decide which user documents are unimportant
- claim permanent RAM cleanup
