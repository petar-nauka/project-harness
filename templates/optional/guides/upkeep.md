# Monthly upkeep

Rule G3 of the standard asks that the harness shrinks too. Nobody remembers to do it, so a run once a month looks for what can go. It proposes; {{OWNER}} decides.

## The prompt to store

```
Read AGENTS.md, then guides/upkeep.md, and do the monthly upkeep.
Nobody can answer questions during this run.
```

## Result

At most five proposals, each with its evidence, as rows under "Proposed, awaiting confirmation" in `memory/decisions.md`, and one line under "Waiting on {{OWNER}}" in `NOW.md`. "Nothing to propose" is a good result. The run itself removes nothing and changes no rule.

## Where to look

- `python checks/check.py`, in full: a warning that also stood last month. It is either fixed, or written down as an exception.
- `python checks/trend.py --save --cloud`: which file grows every month.
- The exceptions in `harness.json`: which one is past its review date.
- "What changes to the harness did" in `memory/decisions.md`: a change that had no visible effect or did harm.
- The hard rules in `AGENTS.md`: search the log, the decisions<!-- L3 -->, the reviews<!-- /L3 --> and the tasks for a trace of each. No trace makes a rule a candidate; it does not prove that the rule is useless.
<!-- L2 -->
- The facts in `knowledge/` that were last checked more than six months ago.
<!-- /L2 -->
<!-- L3 -->
- The lessons in `memory/lessons.md` that came back in three reviews: they become a rule or a check (rule D4).
<!-- /L3 -->

## How to start it

Store the prompt as a scheduled task of your tool, on one day of the month. What such a run can and cannot reach: [cloud, parallel agents and runs without a person](https://github.com/petar-nauka/project-harness/blob/main/references/unattended.md).
