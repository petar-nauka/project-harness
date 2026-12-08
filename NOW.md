# Now: Project Harness

Updated 2026-12-08. This file lists what is open. What is finished goes to `CHANGELOG.md` and leaves this file.

## Waiting on Petar

1. Review pull request 1 (`fix/check-real-folders`) with the commits added to it, and merge it when the workflow is green.
2. Tag `v0.1.0` on the merge commit and publish a GitHub release with the notes from `CHANGELOG.md`.
3. Add the repository topics: `agents-md`, `claude-code`, `ai-agents`.

## Next for the agent

1. `check.py` counts what Claude Code loads from the folders above, but not yet the text that plugin hooks add at session start, the skill descriptions, a hook that runs on every message, or `MEMORY.md`. Measure them, then decide which belong in `ABOVE`.
2. Collect feedback from the first projects outside the four the standard came from. A finding that recurs becomes a field note, then a rule or a check (rule D4).

## Later

- A plugin marketplace entry, so the skill can be installed with one command.
- A record of which rules fired, as evidence for rule G3 (remove what never fires).
- A before-and-after case with numbers, once a real project has been tidied with the standard.
- A packed version for agents that cannot open files (chat only). See `references/levels.md`.
