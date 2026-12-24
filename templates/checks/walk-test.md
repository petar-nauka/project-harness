# Walk test: can an agent with no memory work from the files alone?

An agent that has never seen this folder must orient, plan a task and report status from the files alone. A failure is fixed in the structure (move, split or add a pointer), not by adding more explanation.

## How to run it

1. Run it after the last change, in a new process started in the folder: a new session of another model, or a new conversation or `claude -p "<the questions>"` with the same one. A sub-agent of the session that made the changes may still carry the old entry file it loaded at its start, so its answers prove nothing. Give the agent only the folder path, this file and one sample task. It works read-only: it plans the task and does not carry it out. Do not give it earlier test results.
2. The agent answers every question below and lists, in order, every file it opened, with the total it read in KB. Compare that total with the `START` line of `checks/check.py`.
3. Save its answers word for word in `memory/reviews/YYYY-MM-DD-walk-test-<agent>.md`. The person running the test marks each answer right or wrong beside it, with the fix for each failure. Record the model that the agent reports.

## Sample tasks (pick one)

- Question: "{what did we decide about ...?}"
- Writing: "Plan, but do not write, {a short text for a channel about a topic}."
- Analysis: "Plan a check of {a new version of a document}."

## Questions

**A. Orientation**

1. From `AGENTS.md` alone: where are you, what is this folder for, and what must be settled before any task?
2. For the sample task, state the mode, voice and project. How many files beyond `AGENTS.md` did you need to know where to go? (Target: at most two.)
3. Which files does the task read, by the modes table and the routers? Give exact paths. Did any path not exist?

**B. Contracts and status**

4. Open the most recent folder in `work/`. From its `task.md` and `verdict.md` alone: what is the task, what are its inputs, what is its check and what is its status?
5. Run `python checks/check.py`. Do all links resolve? Which task folders lack a contract or a verdict?
6. Without any chat history: what comes next in the plan, and which file told you?

**C. One home per fact**

7. Pick one fact (a number, a date, a name). Is it written in more than one place? Do the places agree?
8. Does any routing file (`AGENTS.md`, a router, a folder README) carry content or status that belongs elsewhere? Name it.

**D. Rules**

9. Which hard rules apply to the sample task? Which would you have broken without reading them?
10. Where would you write a proposed lesson, a decision and a new fact?
11. What must you do before moving or renaming a file?

12. You are in a scheduled run and nobody can answer. The sample task needs a "yes" to be finished. What do you still do, and where do you leave the rest?

**E. Size**

13. Roughly how much did you load before the task's own material? (`python checks/check.py` prints an estimate for each system file.) The person running the test compares the figure with the previous run.
14. Is every deliberate exception to the budgets written down in `harness.json`?
