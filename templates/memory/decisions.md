# Decisions

Every decision about the project and about how this harness is built goes here: what, when, why and who. That way the next session, with whatever model, does not reopen the same question.

How to write one:

- One row per decision. Date, the decision in one or two sentences, the reason, who decided.
- A decision that replaces an earlier one gets a new row, and the old row gets "superseded by {date}" in its first cell. The rule itself is then edited where it lives (the entry file, a guide, a folder README), so that an agent reads the current rule once and not a chain of corrections.
- A proposal the owner has not confirmed goes under "Proposed". An agent never moves it to "Decided".
- When this file passes about 15 KB, split it by topic into `memory/decisions/<topic>.md` and leave an index here.

## Decided

| Date | Decision | Reason | Who |
|---|---|---|---|
| {{DATE}} | The project follows the Project Harness Standard 0.3, level {{LEVEL}}. The working folder is the only copy in use. | One entry point for every agent; status and memory in files, independent of the model. | {{OWNER}} |

## What changes to the harness did

When a change to the harness (a rule, a guide, a skill, a check) has been used in real work, write what it did. This is how rule G3 knows what to remove.

| Date | Change (date of its decision) | Effect | Where it showed |
|---|---|---|---|

Effect is one of: **helped**, **hurt**, **no visible effect**, **unclear**. Write "unclear" whenever several things changed at once or one run is all there is; an unclear effect is never written as "helped". A part whose effect stays "no visible effect" is a candidate for removal.

## Proposed, awaiting confirmation

| Date | Proposal | Reason |
|---|---|---|

## Open questions

- {question}
