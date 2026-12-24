---
name: project-harness
description: Set up, survey, audit, migrate or grow the system files around an AI agent in a project (AGENTS.md, CLAUDE.md, NOW and LOG files, knowledge routers, memory, checks, task contracts) by the Project Harness Standard. Use when someone asks to "set up a harness", "structure this project for agents", "write the CLAUDE.md or AGENTS.md for this project", "my CLAUDE.md is too long", "audit this folder", "this folder is a mess", "too many versions of the same document", "why does the agent ignore my rules", "clean up PROGRESS and NEXT_STEPS", or wants several agents (Claude Code, Codex, Gemini) to work from the same files. Works for content, research and code projects.
license: MIT
---

# Project Harness

Build and maintain the files around an agent so that any model can work from them: one entry point, knowledge behind routers, memory that a person approves, and checks that run as code. The method is in [STANDARD.md](STANDARD.md). Read it once before the first use; it is short.

Five jobs. Find which one the request is, then follow that section.

| The request sounds like | Job |
|---|---|
| A new project, or a folder with no instruction file | [Set up](#set-up) |
| A folder full of documents, versions and copies, with nobody sure what is true | [From a mess](#from-a-mess) |
| "Is this project in good shape?", "why is the agent slow or confused here?" | [Audit](#audit) |
| An instruction file that has grown for months; state files nobody can read | [Migrate](#migrate) |
| A project that hit a trigger: a second agent, a reviewer, a second project | [Grow](#grow) |

## Rules for every job

- **The owner decides.** Propose before you create, move or change. Show the list of files and wait for "yes". Nothing is deleted; old versions go to `_archive/`.
- **Smallest level that fits.** Do not build level 3 for a level 1 project. If unsure between two levels, take the lower one and name the trigger that would raise it.
- **Their content, their words.** The templates give structure. The project's facts, rules and names come from the owner or from the project's files, never from you. A field you cannot fill stays as a visible placeholder.
- **Scripts are read-only** except `init.py`, `new_task.py`, `freeze.py` and `carry_open.py`, which only create files that do not exist; `survey.py --index`, which writes the one file you name; `trend.py --save`, which adds one line a day to `history.jsonl` in the project's `.harness` folder; and `move_text.py` and `rotate_log.py`, which write only with `--apply`, after their checks pass.
- **Without a shell,** do by hand what the scripts do: copy the templates listed for the level in `scripts/init.py`, and check the items listed at the top of `scripts/check.py`.
- **Work inside the folder you were given.** Global tool files (`~/.claude/`, `~/.gemini/`, `~/.codex/`) are outside it: report what you find there and change them only when the owner asks for that change.

## Set up

1. **Ask what is needed to pick the level,** in one message, only what the files do not already answer: What does the project produce, and for whom? How long will it run? Which agents or tools will work in it? Will some of the work run in the cloud, or with nobody watching? Does a person other than the owner review the output? Does anything leave the building: published, or sent outside? Is there material that must stay internal?
2. **Pick the level** with [references/levels.md](references/levels.md) and say why in one sentence.
3. **Pick the names and the language** with [references/naming.md](references/naming.md). Default: English names. Ask only if the project's other files are clearly in another language.
4. **Create the files:** `python scripts/init.py DEST --level N --project "..." --owner "..."`, with `--gemini` if Gemini CLI will be used, `--add` for an optional file whose trigger has already appeared ([system files](references/system-files.md#optional-files)), and `--names FILE` for another naming set. If the owner's global `CLAUDE.md` asks for `CLAUDE.md`, `NEXT_STEPS.md` and `PROGRESS.md` in every project and only Claude Code will work here, use `--names claude-classic` ([references/naming.md](references/naming.md)).
5. **Fill the entry file with the owner:** the first paragraph, the folder map, the hard rules, the table "what you do alone and where you stop". Delete every row and rule that does not apply. An entry file full of placeholders is worse than a short one.
6. **Run** `python checks/check.py` in the project. No failure.
7. **If work will run in the cloud or without a person,** read [references/unattended.md](references/unattended.md) with the owner and set the lock on the main branch. That is a change on the server: the owner makes it, or says "yes" to it.
8. **Test with a fresh agent:** a new session, one question: "What is this project, what must you never do here, and which files told you?" Fix the files until the answer is right.
9. **Report** in the form of rule E6, and name the next step in `PLAN.md` or `NOW.md`.

## From a mess

Follow [references/from-a-mess.md](references/from-a-mess.md). The order matters more than the speed:

1. `python scripts/survey.py --root DEST` first. Show the owner the keys, the system files and the scale of versions and copies. Move nothing.
2. Put the harness beside the pile with `init.py`, declare the pile unprocessed (the `unprocessed_dirs` line that the survey prints, and one row in the folder map), protect the keys, and write the draft index with `survey.py --index`.
3. Then work from the next real task: only the documents it needs, only the version families it touches, with the owner naming each true copy.

Never choose a true copy yourself, and never tidy the pile "while you are there". The newest file is often a stray copy.

## Audit

1. Run `python scripts/check.py --root DEST`. Without `harness.json` it guesses the names.
2. Read the entry file and the state files yourself. The script measures size and links; you judge content. Look for:
   - status, history or dated decisions in the entry file (A2, B2, B6);
   - the same fact, number or rule in two files (B1);
   - rules that only one tool sees: hooks with no written rule, notes in tool memory (D5);
   - a second copy of the project or of a skill (B5);
   - "ready" or "done" written by an agent about its own work (E1);
   - secrets, internal material next to public material (F1, F2);
   - an action that needs a "yes" and has only a sentence to hold it (E3, E4).
3. Check the layers above the project with [references/layers.md](references/layers.md): is there a pointer file, does a global file ask for something the project replaced, do installed skills share names with project skills? `check.py --layers` measures what the tool adds (settings folders, hooks, plugins, skills, memory) without printing content. Read global files only if the owner gives access; otherwise list the questions for the owner.
4. **Report:** the level the project is at now, the findings in order of cost (what every session pays first), and for each the rule, the evidence (file and line or size) and the smallest fix. End with what you did not check.

Do not fix during an audit. The owner chooses what to act on.

## Migrate

Follow [references/migration.md](references/migration.md) step by step. The three steps that matter most:

- **Classify every paragraph** of the old entry file with the table "Where does this sentence go?" in [references/system-files.md](references/system-files.md), and give the owner the map before moving anything. Write the map so that `move_text.py` can execute it: the approved table is what moves.
- **Carry the open items** out of every state file before its older part is archived. If they do not fit in `NOW.md`, carry all of them with `carry_open.py`, review each with a quotation, and check the quotations with `verify_quotes.py`. Never close an item on a paraphrase.
- **Prove that nothing was lost:** `freeze.py` before, the coverage line of `move_text.py` and the byte-for-byte check of `rotate_log.py` during, and the walk test in a new process after.

Migrate in sessions: freeze and map in the first, move in the second, check and walk test in the third. Stop at a boundary when a session grows long, and write in `NOW.md` where you stopped.

## Grow

1. Name the trigger that appeared, from [references/levels.md](references/levels.md).
2. Run `init.py` again with the higher level. It writes only what is missing.
3. Set the level in `harness.json` and add the new folders to `contract_dirs`.
4. Add to the entry file what the new level brings: at level 2 the router line and the plan; at level 3, Step 0 with the modes this project really has, the internal zones, the skills rule. The level markers in `templates/AGENTS.md` show which blocks belong to which level.
5. Record the decision, run the check and, at level 3, run the walk test in [templates/checks/walk-test.md](templates/checks/walk-test.md).

## When the harness seems to be ignored

Before adding a rule, find out why the existing one did not work:

1. Is the rule loaded at all? Check the pointer file and [references/layers.md](references/layers.md). A hook or a permission rule does not reach every session: [references/unattended.md](references/unattended.md).
2. Does another layer say the opposite? Global file, plugin, a skill of the same name.
3. Is the rule in a file the task had no reason to open? Move it or add a pointer.
4. Is it stated twice with different wording? Give it one home.
5. Can code check it? Then write the check instead of a longer paragraph.

A longer explanation is the last resort. Usually the fix is to move a file, split one or add a pointer.

## Files in this skill

- [STANDARD.md](STANDARD.md): the rules.
- [references/](references/): system files, levels, from a mess, migration, layers, cloud and unattended runs, naming, field notes. Read one when a step sends you there.
- [templates/](templates/): the system files. `init.py` copies them, and those in `optional/` only with `--add`; open one directly to see its form.
- [scripts/](scripts/): `survey.py`, `init.py`, `check.py`, `trend.py`, `keep_out.py`, `new_task.py`; for a migration `freeze.py`, `carry_open.py`, `verify_quotes.py`, `move_text.py`, `rotate_log.py`; `selftest.py`.
- [examples/tidewater-lab/](examples/tidewater-lab/): a small invented project, filled in. `examples/make_mess.py` builds a messy folder to practise on.
