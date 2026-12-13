# Working on the harness itself

For any change to the structure: a rule in `AGENTS.md`, a router, a template, a script, a folder. The plan and its status are in `PLAN.md`.

## Rules for a work session

- **One stage, no more.** Do not start the next stage, even if it looks quick.
- **Check before you change.** Other agents work in this folder. Before editing a file, look at its modification time and read it again.
- **Small always-read set.** If a change would add a file to "What every task reads" in `AGENTS.md`, say so and ask.
- **Status in one place.** Mark progress in `PLAN.md`. Do not describe status in `AGENTS.md`, a folder map or a README.
- **Write the decision.** Every change gets a dated row in `memory/decisions.md`: what, why, who.
- **Budgets.** If a file must pass its budget, write the exception and its reason in `harness.json`. Otherwise split the file.
- **End of session.** Run `python checks/check.py`. Fix any link you broke; report any other finding to {{OWNER}}.

## After a change has been used

1. **Change one thing at a time** where you can. Several changes at once leave no way to tell which one did what.
2. **Compare on the same task.** Run one sample task with the harness before and after the change, and look where the two runs part: which file was read, which step was skipped, which answer changed. The comparison is the evidence, not the final output alone.
3. **Write the effect** in `memory/decisions.md`, under "What changes to the harness did": helped, hurt, no visible effect, or unclear. One run, or several changes at once, is "unclear".
4. **A verified fact goes in as the fact.** When the work established something about this project (which column matches which, what a unit is, which of two values is right), write the fact itself in `knowledge/`, marked as holding here, not the way to find it again. The next session should not pay to discover it twice.
5. **A named part beats a paragraph.** A procedure that some tasks need becomes a guide, a skill or a script that is opened when needed. A paragraph in the entry file is read in every session.

## Moving, renaming or archiving a file

Apparent disuse is not proof that nothing needs a file.

1. **Find what points to it.** Run `python checks/check.py --referrers <path>`. It searches this folder only, so ask {{OWNER}} what else uses the file: global tool settings, installed skills, hooks, scheduled jobs, other projects.
2. **Propose before moving.** Give {{OWNER}} the list: old path, new path, why, and every referrer found. Move only after a "yes".
3. **Check the destination.** Some systems ignore letter case: renaming to `README.md` overwrites an existing `readme.md` without warning. Look for any name that differs only in case.
4. **Copy, verify, then remove.** Copy to the new place, compare a checksum of both copies, and only then remove the original. An old version goes to `_archive/` next to its successor; nothing is deleted.
5. **Update every referrer in the same session,** then run the check; it must show no new broken link. Record the move in `memory/decisions.md`.

## Changing a rule that replaced an earlier rule

Edit the rule where it lives, so that it states only what holds now. Put the history in `memory/decisions.md`: a new row, and "superseded by {date}" on the old one. A file that every session reads never carries a chain of "this cancels the rule of...".

## When a file grows

- An entry file over budget: move what only some tasks need to a guide or a folder README, and leave a pointer.
- A "now" file over budget: finished items go to the log; old open items are either still open (keep them, shorter) or closed (log them).
- A log over budget: older months to `_archive/`, word for word.
- A knowledge section over about 1,000 words: split it and add a row to the router.
