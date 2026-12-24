# Project Harness

[На български](README.bg.md)

A standard for the system files around an AI agent: `AGENTS.md`, `CLAUDE.md`, state, memory, knowledge and checks. It is for projects that have outgrown one instruction file: a lot of information, many requirements, several skills, more than one agent, and a person who has to approve what comes out.

The repository holds four things:

- **[The standard](STANDARD.md):** 38 short rules in seven groups, each with the level at which it starts.
- **[Templates](templates/):** every system file, ready to copy, for three sizes of project.
- **[Scripts](scripts/):** a survey that maps a folder full of documents, a check that measures a project against the standard, a trend of its sizes, a check of the texts that leave, for keys and for phrases that must stay in, five scripts that migrate an old project without losing a line or an open item, and two helpers. The survey and the check only read; the others write only new files, or only after their own checks pass. Python standard library only.
- **[A skill](SKILL.md):** so an agent can set up a new project, start from a pile of documents, audit an existing project, or migrate one that has grown too large.

![Project Harness: Claude Code, Codex and Gemini CLI read the same context, guides, memory and checks, with human review and approval at the end](assets/project-harness.jpg)

## New in 0.4

For work in the cloud, with several agents at once, or with nobody beside the agent.

- **A "no" that holds by itself.** Claude Code asks before a push to the main branch, a merge or a release, and on your own computer before every push. Until now that was only a sentence. A cloud thread of a project does not follow these rules; there the lock is a protected branch on the server.
- **A key that git would take is a failure.** Until now it was only a warning, because of a fault in how the check asked git. Run the new `check.py` once in every project you have.
- **When nobody can answer.** A stored prompt is not a "yes". The agent does what needs none, pushes to a branch of its own, prepares the rest and leaves it waiting for you.
- **The check says what is not there.** In a cloud copy it names the internal files that git did not bring, and an agent that sees no report runs the check itself.
- **Several agents at once** no longer change the same two files.
- **Optional files:** a look at one's own result, a reviewer, the tools, principles and risks, a monthly upkeep. `init.py --add` writes the ones you name; they are not rules.

What reaches which kind of session: [cloud, parallel agents and runs without a person](references/unattended.md). The ideas follow posts by the creator of Claude Code on how he works with it. See [CHANGELOG.md](CHANGELOG.md).

## New in 0.3

- **Lessons with evidence.** Each lesson says when it applies, what to do, what it rests on and how sure it is. With no evidence there is no lesson, and the check warns about one without.
- **What a change did.** A change to the harness gets its effect once it has been used: helped, hurt, no visible effect or unclear. That is what rule G3 needs to know what to remove.
- **The fact, not the way to find it.** A fact checked in the project is written down itself, so the next session does not pay to find it again.

These adapt ideas from [Harness²](https://github.com/google-research/harness2) of Google Research. See [CHANGELOG.md](CHANGELOG.md).

## A word on the name

Here, the harness is the set of files and checks around an agent in a project. The program that calls the model and runs its tools (Claude Code, Codex CLI, Gemini CLI) is sometimes called the harness too. This standard does not replace it: it says what that program finds in the folder. It is the sense in which OpenAI write of [harness engineering](https://openai.com/index/harness-engineering/), Anthropic of [harnesses for long-running agents](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents), and Google Research of the harness as prompts, guardrails, memory, skills and the rest around a model.

## New in 0.2

Learnt from moving one large working project to the standard, where what every session read fell from about 105,700 tokens to about 7,600 in a day, and from the first outside test. All of it in [CHANGELOG.md](CHANGELOG.md).

- **A migration that loses nothing, and proves it.** Freeze the old files, move the text by a map the owner approves, with every link rebased, and end with a line such as "1077 of 1077 lines have a place". [Migration](references/migration.md).
- **Open items reviewed with evidence.** Of 343 lines marked open in one project, 141 were. Each verdict quotes the record that closes the item, and a script checks the quotation.
- **A check that sees more:** finished items left in the list of what is open, keys in plain text files in any folder, `.gitignore` patterns that stopped working when a folder moved, the same paragraph in the project and in the global `CLAUDE.md`, large files that agents read in pieces.
- **Growth you can see:** from level 1, a session-start hook runs the check and shows the trend, such as "entry file +12 KB in 3 weeks".
- **The names you may already have:** `init.py --names claude-classic` for `CLAUDE.md`, `NEXT_STEPS.md` and `PROGRESS.md`.
- **[Git for owners](references/git-for-owners.md):** a commit is a snapshot on your computer, not an upload.

## Why

When an agent's work goes wrong in a long project, the model is rarely the cause. Three things are usually missing: the context in one place, a sensor for what a human reviewer would catch, and a memory for what the last review taught. And one thing is usually too much: an instruction file that has grown for months, read in full by every session, with decisions stacked on decisions.

In one real project the instruction file had 179 lines and weighed 75 KB. In another, the file of next steps reached 95 KB, most of them done. A status column in a folder map was wrong two days after it was written. Five skills existed under the same name in three places, and no two copies were identical. The [field notes](references/field-notes.md) list 60 such cases and the rule that came of each.

## The idea in one table

| Part | The question it answers | Where |
|---|---|---|
| Context | What does the agent know from the start? | `AGENTS.md`, `knowledge/` |
| Guides | What steers it before it acts? | `guides/`, `skills/` |
| Sensors | What checks the result afterwards? | `checks/`, hooks |
| Memory | What persists between sessions and between models? | `memory/`, `NOW.md`, `LOG.md` |

Around them: `work/`, one folder per task with a contract and a verdict, and `inbox/` for what nobody has processed yet. Everything is plain text, so Claude Code, Codex, Gemini CLI or any other agent reads the same files through one entry point.

## Three levels

| Level | Fits | Files |
|---|---|---|
| 1. Project | one deliverable, some weeks, one agent | entry file, pointer, `NOW.md`, `LOG.md`, decisions, the check and a session-start hook that runs it |
| 2. Catalogue and shelves | months of work, many decisions, much reference material | adds a knowledge router, guides, folder contracts, a plan, a task list |
| 3. Harness | several projects, agents and reviewers; outputs that go public | adds Step 0 and modes, approved lessons, task contracts, internal zones, a keep-out list, the walk test |

Pick the smallest that fits and move up when a trigger appears. See [levels](references/levels.md).

## Is it for you?

It fits best when several of these are true:

- The work runs for months and comes back every week: an editorial desk, the communication of a funded project, a product with its documentation, research built on sources.
- Facts must be right and carry their source: numbers, names, dates, obligations from an agreement.
- A person reviews what goes out, and their corrections should not be lost.
- More than one agent or model works in the same folder.
- Internal material lies next to material meant for the public.
- The instruction file has grown for months, or there are a hundred documents and nobody is sure which version is true.

It is the wrong tool for a single question, for a code repository whose tests already do the checking, for a fixed pipeline of stages, for searching thousands of documents, for a team that needs permissions, and for anything nobody will own. [Levels](references/levels.md) says what fits each of those instead.

## Quick start

A new project:

```
python scripts/init.py path/to/project --level 2 --project "My project" --owner "My name"
cd path/to/project
python checks/check.py
```

Then fill in the first paragraph, the folder map and the hard rules of `AGENTS.md`, open a new agent session and ask what the project is and what the agent must not do. If the answer is wrong, fix the files, not the prompt. From the first level on, a session-start hook runs the check and shows which way the sizes go, so the entry file cannot grow unseen.

If you work only with Claude Code and your global `CLAUDE.md` asks for `CLAUDE.md`, `NEXT_STEPS.md` and `PROGRESS.md` in every project, start with those names instead, so that the two do not argue:

```
python scripts/init.py path/to/project --level 2 --names claude-classic
```

Optional files, in a new project or in one that exists already:

```
python scripts/init.py path/to/project --level 2 --add verify upkeep
```

[System files](references/system-files.md#optional-files) says what each one is for and when to take it.

A folder full of documents, versions and copies:

```
python scripts/survey.py --root path/to/folder
```

It moves nothing. It shows the kinds of files, the identical copies, the names that differ only by a version word, the files that look like keys, and what to do first. [From a pile of documents](references/from-a-mess.md) has the rest, with a worked example: what every session had to read fell from about 8,950 tokens to about 2,100 in the first session, without moving a file. To practise, `python examples/make_mess.py /tmp/mess` builds such a folder.

An existing project, measured as it is:

```
python scripts/check.py --root path/to/project
```

Without a `harness.json` the script guesses the names (`CLAUDE.md`, `NEXT_STEPS.md`, `PROGRESS.md`, `TASKS.md` and so on) and reports sizes, broken links, dated statements in the entry file, missing pointers, finished items in the list of what is open, keys that git would take, and more. It never changes a file. [Migration](references/migration.md) says what to do with the result: freeze the old files, move the text with a map the owner approves, carry every open item over and review it with evidence. In one project that took what every session read from about 105,700 tokens to about 7,600 in a day, with every line accounted for.

As a skill: put this folder, named `project-harness`, where your agent looks for skills, and ask it to "set up a harness for this project" or "audit this folder against the harness standard".

## What the check reports

The output for the practice folder that `examples/make_mess.py` builds, placed inside a larger folder that has a `CLAUDE.md` of its own, with `--brief` (the paths are shortened):

```
Project Harness check 0.4  /projects/clients/outreach  (names guessed, no harness.json)

ENTRY
  FAIL  CLAUDE.md: 111 lines, 24.6 KB, about 6,289 tokens; over the budget 150 lines, 16 KB (A2)
  warn  CLAUDE.md: 164 dates in the text. Decisions and history belong in the decisions file and the log, with only the current rule here (A2, B6)
  warn  the entry file is CLAUDE.md, so only one tool reads the rules. Move them to AGENTS.md and leave a pointer here, or write the choice down as an exception with "rule": "A1" in harness.json (A1, A3)

STATE
  warn  TODO.md: 122 lines, 10.4 KB, about 2,675 tokens; over the budget of 120 lines, 12 KB. Keep what is open; move the rest to the log or the archive (B3)
  warn  TODO.md: 90 finished items in the list of what is open. Take each line out and put one line in PROGRESS.md, in the same session (B3)

LINKS
  FAIL  1 link in 17 files: 1 broken (A7)
  warn  5 paths in code spans: 1 not found, neither from their file's folder or above nor as the end of a path in this folder. A mention is not always a link: fix the path, or say that the file is gone or still to come (A7)

SAFETY
  warn  .env present and no .gitignore: add one before the folder is ever committed or uploaded (F1)

SUMMARY  2 failed, 6 warnings. Fix the failures.
START    every session reads about 8,964 tokens before its task: CLAUDE.md 6,289 + TODO.md 2,675
ABOVE    Claude Code also loads about 1,048 tokens from outside this folder, 10,012 in all: ../CLAUDE.md 710 + ~/.claude/CLAUDE.md 338 (references/layers.md)
```

Without `--brief`, every problem is listed by file. `ABOVE` counts what Claude Code reads from the folders above the project, from the global file and from the global `rules/` folder, which the project cannot see but pays for in every session; `--layers` adds the hooks, plugins, skills and the tool's memory, in every settings folder it finds. A real project after six weeks of daily work gave the same picture at a larger scale: an entry file of 179 lines and 75.5 KB, and about 29,000 tokens read before every task.

The letters in brackets are the rules of the standard. Token counts are rough estimates: characters divided by four, and by two for non-Latin text.

## What is in the repository

```
STANDARD.md            the rules
AGENTS.md              for contributors: how to add or change a rule; the repository passes its own check
CHANGELOG.md           what changed in each release, and why
SKILL.md               the skill: set up, audit, migrate, grow
references/
  system-files.md      each file: its job, its budget, what it never holds
  levels.md            three sizes, the triggers for moving between them, and when not to use this
  from-a-mess.md       from a pile of documents: survey, declare, then one task at a time
  migration.md         from one overgrown instruction file to the standard, with numbers from one migration
  layers.md            global, project, folder and tool: what loads when, and where they collide
  unattended.md        cloud, parallel agents, runs without a person: what is missing there and what takes its place
  naming.md            roles and names; other languages; the names Claude Code users already have
  git-for-owners.md    a snapshot is not an upload: git in plain words
  field-notes.md       60 things that went wrong and the rule that came of each
templates/             the system files, with level markers; optional/ for init.py --add
scripts/
  survey.py            the map of a folder that grew without a system; read-only
  init.py              start a project at level 1, 2 or 3; never overwrites
  check.py             the harness check; read-only
  trend.py             which way the sizes go, from one session to the next
  keep_out.py          fails a text that contains a phrase from the keep-out list or what looks like a key
  new_task.py          a dated task folder with contract and verdict
  freeze.py            copies the old files to the archive and proves each copy
  carry_open.py        carries every open item of the old state files into one BACKLOG.md
  verify_quotes.py     checks that every quotation of a review stands in its file
  move_text.py         moves text by an approved map: every line once, links rebased
  rotate_log.py        moves the older months of a log to the archive, word for word
  names-bg.json        an example of another naming set
  names-claude-classic.json  CLAUDE.md, NEXT_STEPS.md and PROGRESS.md
  selftest.py          runs all of the above on generated projects
examples/
  tidewater-lab/       a small invented project at level 3, filled in
  make_mess.py         builds a messy folder to practise on
```

## How it relates to other work

- **[AGENTS.md](https://agents.md)** is the format of the entry file. This standard says what goes into it, what stays out, and what stands around it.
- **[Agent Skills](https://agentskills.io/home)** (SKILL.md) is the format of the skills a harness uses. This repository is itself one.
- **[Interpretable Context Methodology](https://arxiv.org/abs/2603.16021)** and the [icm-architect](https://github.com/RinDig/icm-architect) skill treat folder structure as agent architecture, with numbered stage folders for pipelines. Several mechanisms here adapt ideas from that work: the task contract, the verdict line, the walk test, the keep-out list and the moving procedure. This standard differs in its focus: work organised by mode instead of by pipeline stage, a human reviewer and an approved memory at the centre, budgets measured by a script, and the layers above the project (global files, plugins, installed skills). The two fit together: a pipeline inside a harness can be an ICM workspace.

## Version and tests

Version 0.4. The rules come from daily use in five projects; the scripts and the templates are new. `scripts/selftest.py` tests them, and a workflow runs it on Linux, Windows and macOS at every push. On Windows, use `py` where these pages say `python` if that is how Python is started there. Releases and their notes are in [CHANGELOG.md](CHANGELOG.md). Expect changes. Rule G3 applies to the standard too: a rule that never fires will be removed.

## Licence

MIT. See [LICENSE](LICENSE) and [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

By Petar Teodosiev ([petar-nauka](https://github.com/petar-nauka)).

