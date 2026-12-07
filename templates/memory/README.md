# Memory

What persists between sessions and between models. Built-in memory of one tool does not carry over to another, so what matters is kept here.

| File | Holds | Who may write |
|---|---|---|
| `decisions.md` | Decisions with date, reason and who | the agent, when the owner decides; proposals go under "Proposed" |
<!-- L3 -->
| `lessons.md` | Approved lessons from human reviews, numbered, with scope tags | only after the owner approves each lesson |
| `reviews/` | Human reviews, verbatim, one file per review | the agent, before it interprets the review |
<!-- /L3 -->

Rules here:

- Nothing in this folder is a model's own conclusion that no person has seen.
- An entry is never rewritten to look better later. A correction is a new row that names the old one.
- Read `decisions.md` when a question was decided before, or before changing the structure.<!-- L3 --> Read the lessons whose scope tag matches the task before any work of that kind.<!-- /L3 -->
