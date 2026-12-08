# Now: Project Harness

Updated 2026-12-08. This file lists what is open. What is finished goes to `CHANGELOG.md` and leaves this file.

## Waiting on Petar

1. Review the pull request with standard 0.2 (`harness-0.2-field-feedback`): the rule changes in `STANDARD.md`, the new scripts and the new checks. Merge it when the workflow is green.
2. Then: move the "Unreleased" notes of `CHANGELOG.md` under 0.2.0, tag `v0.2.0` on the merge commit and publish the release.

## Next for the agent

1. Run `check.py --layers` and `trend.py` on two real projects, read-only, and compare with the morning's figures. Not done yet: the network drive that holds them could not be opened from the session that wrote 0.2.
2. Collect feedback from the first projects outside the five the standard came from. A finding that recurs becomes a field note, then a rule or a check (rule D4).

## Later

- `survey.py` could propose `generated_dirs` itself: folders with many files named by one pattern with a date.
- A plugin marketplace entry, so the skill can be installed with one command.
- A record of which rules fired, as evidence for rule G3 (remove what never fires). `trend.py` keeps the counts; the rules themselves are not recorded yet.
- A packed version for agents that cannot open files (chat only). See `references/levels.md`.
