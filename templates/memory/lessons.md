# Lessons from human reviews

Before any task, read the lessons whose scope tag matches it:

- `[ALL]`: always.
- `[{TAG}]`: {when the task concerns this project, channel or genre}.

Only lessons that come from a person and are approved by {{OWNER}} go here.

## How a lesson is added

1. The review is recorded verbatim in `memory/reviews/`.
2. The agent proposes lessons in its reply, each with four parts:
   - **When:** the kind of situation it applies to, so that it can fire on another task. Not the facts of this task: the pattern.
   - **Rule:** what to do, stated so that it can be applied and checked.
   - **Evidence:** the review file and comment number, or the run where the difference showed.
   - **How sure:** high, medium or low, and why. One comment or one run is low.
3. With no evidence there is no lesson: the agent writes "no lesson" instead of a guess.
4. {{OWNER}} approves, corrects or rejects.
5. An approved lesson gets the next number. Numbers are never reused.
6. A lesson that recurs in three reviews becomes a rule in `guides/` or a check in `checks/`. It stays here with a note on where it moved.

Too general changes nothing ("be careful"); too specific never fires again ("the fee rose to 250 on 1 January"). Aim between: "when a text quotes a figure from a meeting, give its document before it is published".

## Lessons

| No. | Scope | When | Rule | Evidence | How sure | Approved |
|---|---|---|---|---|---|---|
| L01 | `[ALL]` | {the kind of situation} | {a rule short enough to apply while working} | {review file, comment number} | {high, medium or low} | {date} |
