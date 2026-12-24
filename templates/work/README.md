# Work

One folder per task. Reference material is not kept here, and nothing here is reference for another task: when a result becomes knowledge, it moves to `knowledge/` through {{OWNER}}'s approval.

## Naming

`YYYY-MM-DD[-project]-<slug>/`: the day the work started, the project if there are several, and two to five words in lower-case Latin letters joined by hyphens. `python checks/new_task.py "slug words" --project name` creates the folder with both task files.

## Task files

Every task folder starts with copies of `_templates/task.md` and `_templates/verdict.md`.

- `task.md`, the contract: the request in the owner's words, the inputs (exact paths; this task's own material against reference), what not to load, the result and how it is seen, the outputs and the one check. Steps are written only where their order matters. Fill it in before the work starts; add one line under "Where it stands" at the end of each session.
- `verdict.md`, the status: its first line is `pass`, `fail: <why>` or `waiting: <who>`, never "ready" or "done". Below it, the checks made and the owner's decisions.

An agent picking up a task reads these two files first. `python checks/check.py` lists the status of every task folder.

## Rules here

- Several agents at once: each works in its own task folder and leaves `NOW.md` and `LOG.md` alone. Whoever brings the branches together updates the two files.
- An agent never writes `pass` for a check that a person makes. Until that person decides, the first line stays `waiting: <who>`.
- Everything here is internal until it is published through its channel.
- A brainstorm keeps ideas apart from facts. Every fact used carries its source.
- An analysis gives a page for every claim and lists contradictions with what `knowledge/` already holds. Proposed changes to `knowledge/` are listed in the analysis and made only after {{OWNER}} approves them.
