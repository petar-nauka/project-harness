waiting: {who or what}

# Verdict for this task

The first line above is the status of the task, read by `checks/check.py`. It is exactly one of:

- `pass`: the check named in `task.md` was made and passed. Where that check is a person, only that person's decision makes it `pass`. An agent never writes `pass` for its own work.
- `fail: {why}`: a check failed; the reason in a few words.
- `waiting: {who or what}`: the agent's checks are done and a person or another step is next.

Never "ready" or "done".

## Checks made

| Date | Check | By | Result | Record |
|---|---|---|---|---|
| 2026-12-07 | {what was checked} | {script command, agent or person} | {pass / fail / info, in a few words} | {log path or file} |

## Not checked

- {what could not be checked, and why}

## Decisions

- {date, who}: {decision, for example "approved", "send", "changes asked for: ..."}
