# Now: Project Harness

Updated 2026-12-13. This file lists what is open. What is finished goes to `CHANGELOG.md` and leaves this file.

## Waiting on Petar

Nothing at the moment.

## Next for the agent

1. Run `check.py --layers` and `trend.py` on two real projects, read-only, and compare with the morning's figures. Not done yet: the network drive that holds them could not be opened from the session that wrote 0.2.
2. Collect feedback from the first projects outside the five the standard came from. A finding that recurs becomes a field note, then a rule or a check (rule D4).

## Later

- `survey.py` could propose `generated_dirs` itself: folders with many files named by one pattern with a date. Since 0.2.1 the check points to a folder that holds most broken links.
- A plugin marketplace entry, so the skill can be installed with one command.
- A record of which rules fired, as evidence for rule G3. Since 0.3 the decisions file records what each change did; which check fired how often is not recorded yet.
- A packed version for agents that cannot open files (chat only). See `references/levels.md`.
