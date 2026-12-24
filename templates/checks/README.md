# Checks

What checks the work after it is done. A rule that matters is checked by code, not by memory. The scripts are read-only: they report and never change a file.

| Check | Command, from the project root | When | Passes when |
|---|---|---|---|
| The harness | `python checks/check.py` | start and end of every session | no line marked FAIL |
| The trend | `python checks/trend.py`, run by the session-start hook with `--save` | every session | nothing grows week after week without a reason |
<!-- L3 -->
| Keep-out | `python checks/keep_out.py <file or folder>` | before any text or email leaves: phrases from the list, and keys | exit code 0. Exit code 2 means nothing was checked: that is not a pass |
| The rubric | `rubric.md`, applied by a reviewer who did not write the text | before a text goes to its human reviewer | every criterion has a mark and a reason |
| The walk test | `walk-test.md`, with an agent that has never seen this folder | after a larger change to the structure | the answers match the files |
<!-- /L3 -->
<!-- +verify -->
| The agent's own look | `verify.md`, by the agent that made the result | before every report | nothing from the last column of its table is left, and what was not looked at is named |
<!-- /+verify -->
<!-- +reviewer -->
| The reviewer | the agent `reviewer` of Claude Code (in `.claude/agents/`), which applies `rubric.md` to a draft it did not write | before a text goes to its human reviewer | every finding is fixed, or has a reason |
<!-- /+reviewer -->
| {tests, evaluation set} | `{command}` | {before every change to ...} | {threshold: a number} |

## What "done" means here

{One table: each check, its command and its threshold. "The tests pass" and "it is live and verified" are different states; say which one a report means.}

## Rules here

- No self-certification: a script or a person gives the verdict, never the agent that did the work.
- A check with nothing to check reports that, with its own exit code. It is never shown as a pass.
- A new kind of mistake becomes a test case or a check, not a one-off patch for that one case.
- A check that has never failed in three months is either scripted to run by itself or dropped.
<!-- L3 -->
- `new_task.py` is not a check: it starts a task folder from `work/_templates/`.
- `keep-out.txt` is internal. It is listed in `.gitignore` and never copied into a pack or quoted. So it is missing in every copy made with git, a cloud session included: a text written there waits for the check on {{OWNER}}'s computer. `keep-out.example.txt` shows the format.
<!-- /L3 -->
