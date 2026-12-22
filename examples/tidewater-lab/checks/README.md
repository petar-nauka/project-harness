# Checks

What checks the work after it is done. The scripts are read-only.

| Check | Command, from this project's root | When | Passes when |
|---|---|---|---|
| The harness | `python checks/check.py` | start and end of every session | no line marked FAIL |
| The trend | `python checks/trend.py`, run by the session-start hook with `--save` | every session | nothing grows week after week without a reason |
| Keep-out | `python checks/keep_out.py <file or folder>` | before any text leaves: phrases from the list, and keys | exit code 0. Exit code 2 means nothing was checked |
| Facts | every figure and date in the draft has a FACT or PLANNED row in `knowledge/saltmarsh/status.md` | before the draft goes to Lena | the reviewer agent lists each one with its row |

Rules here:

- No self-certification: a script or a person gives the verdict.
- `new_task.py` is not a check: it starts a task folder from `work/_templates/`.
- `keep-out.demo.txt` is committed only because this project is invented. In a real project the list is named `keep-out.txt`, is listed in `.gitignore` and never leaves the machine.
