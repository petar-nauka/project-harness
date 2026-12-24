# Now: Project Harness

Updated 2026-12-24. This file lists what is open. What is finished goes to `CHANGELOG.md` and leaves this file.

## Waiting on Petar

1. Read version 0.4 on the branch `harness-0.4-unattended`: the change of meaning in rules E3, E4 and F4 in `STANDARD.md`, and `references/unattended.md`. After your "yes": the date in `CHANGELOG.md`, the pull request, the merge, the tag `v0.4.0`.
2. Protect the branch `main` on GitHub: Settings, Rules, Rulesets. The steps are in `references/unattended.md`. An agent cannot decide this.
3. A link to the posts that 0.4 follows, for "Sources and credit" in `STANDARD.md`. The text was read from a file, without its address.

## Next for the agent

1. Run `check.py --layers` and `trend.py` on two real projects, read-only, and compare with the morning's figures. Not done yet: the network drive that holds them could not be opened from the session that wrote 0.2.
2. Collect feedback from the first projects outside the five the standard came from. A finding that recurs becomes a field note, then a rule or a check (rule D4).
3. See the `compact` hook work in a real session: run `/compact` in a project made from the template and check that the agent reads `NOW.md` again. The self-test runs the command, not Claude Code.

4. Start one cloud thread of a project in a repository made from the template, and ask it the question at the end of `references/unattended.md`. That part of 0.4 rests on the documentation only.

## Later

- `check.py` could count a project's own `.claude/rules/` too; since the last change it counts only the global folder.
- `survey.py` could propose `generated_dirs` itself: folders with many files named by one pattern with a date. Since 0.2.1 the check points to a folder that holds most broken links.
- A plugin marketplace entry, so the skill can be installed with one command.
- A record of which rules fired, as evidence for rule G3. Since 0.3 the decisions file records what each change did; which check fired how often is not recorded yet.
- A packed version for agents that cannot open files (chat only). See `references/levels.md`.
