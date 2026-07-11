# Ready-to-use prompt for Codex, Claude Code, and other coding agents

Copy and paste the prompt below after installing the skill.

```text
Use the installed `macbook-cleanup-skill` to safely audit and clean storage on this MacBook.

Follow the skill's `SKILL.md` and safety rules exactly.

Required workflow:

1. Confirm this is macOS and that you are not running as root.
2. Run the skill's `doctor` command.
3. Run a read-only storage scan using the `audit` profile.
4. Identify the largest developer-related storage categories.
5. Present a table showing:
   - category
   - path or tool
   - estimated size
   - safety tier
   - whether it is rebuildable
   - consequence of removal
   - whether it is eligible for automated cleanup
6. Do not delete, move, quarantine, purge, or modify anything during the audit.
7. Highlight protected, report-only, ambiguous, or potentially important data separately.
8. Recommend a cleanup plan ordered from lowest risk to highest impact.
9. Stop after presenting the findings and wait for my explicit approval of the categories.
10. After approval, generate a saved cleanup plan and show me:
    - exact selected categories
    - estimated reclaimable storage
    - cleanup mode
    - confirmation token
11. Do not execute the plan until I provide the exact confirmation token.
12. Use quarantine mode by default.
13. Use permanent cleanup only when I explicitly approve permanent deletion.
14. Never remove personal files, credentials, repositories, databases, Docker volumes, virtual machines, AI models, Xcode archives, emulator user data, or project source code.
15. After execution, verify and report:
    - estimated bytes
    - measured moved or deleted bytes
    - free storage before
    - free storage after
    - net free-space change
    - skipped items
    - failed actions
    - rebuilds or downloads that may now be required

Begin with the read-only doctor and audit scan only.
```

## Short audit-only prompt

Use this when you only want a diagnosis and do not want the agent to prepare or execute cleanup:

```text
Use the installed `macbook-cleanup-skill` to run `doctor` and a read-only `audit` scan on this MacBook. Present the largest storage categories, their safety tiers, estimated sizes, consequences of removal, and recommended next actions. Do not create a cleanup plan and do not modify, move, quarantine, purge, or delete anything.
```
