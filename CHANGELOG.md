# Changelog

What changed in each release of this repository, and why. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), so the newest release comes first; release numbers follow [Semantic Versioning](https://semver.org/). The standard carries its own version: release 0.1.0 carries the Project Harness Standard 0.1.

## [0.4.0] - 2026-12-24

Standard 0.4. For work in the cloud, with several agents at once, and without a person beside the agent. The ideas follow a series of posts by the creator of Claude Code on how he works with it; each was compared with the standard, and what could be tried was tried on a generated project (field notes 56 to 60). Still 38 rules: three changed, none was added.

A project that already uses the harness gets this by copying `check.py` and `trend.py` into its `checks/` folder; adding `permissions.ask` and the longer matcher from `templates/.claude/settings.json` to its own settings; copying `templates/settings-local.json` to `.claude/settings.local.json` and `templates/gitattributes.txt` to `.gitattributes`; listing `.claude/settings.local.json` in `.gitignore`; and taking the first bullet of "What every task reads", the last words of "Approval" and the section "When nobody can answer" from `templates/AGENTS.md`.

### Changed in the standard

- E3: the stored prompt of a scheduled run is not the owner's "yes"; when nobody can answer, the agent prepares the action, leaves it waiting and goes on. Reason: the rule assumed a conversation, and a run by the clock has none.
- E4: the entry file also tells the agent to run the check itself when it sees no report, and an action that needs a "yes" is held by a permission rule or by the server, where they can. Reason: a cloud thread of a project runs no hooks and applies no permission rules; and "never without a yes" was only a sentence, while in auto mode the tool may push to the main branch without asking.
- F4: in a copy that is thrown away afterwards, the agent pushes to a branch of its own once the check shows no failure. Reason: work that is not pushed is lost with the cloud computer.

### Added

- `references/unattended.md`: what reaches a session on the computer, in the cloud, in a thread of a project and in a scheduled run; three locks for the main branch and the hole in each; several agents at once; a prompt that works without its author.
- The template's `.claude/settings.json` asks before a push to the main branch, a merge, a release and a change of the repository. A new `.claude/settings.local.json`, ignored by git, asks before every push on the owner's computer only. Reason for two files: a question before every push would stop a run that nobody watches.
- `check.py` prints a line `CLOUD` in a cloud copy: which internal files git did not bring, and that a text written there waits for its keep-out check. Reason: a copy without them ended with "No failures".
- `check.py` notes a repository with a server copy where no rule or hook of Claude Code names `git push`.
- `init.py --add verify reviewer tools principles upkeep`: optional files that belong to no level. They are not rules, because no incident stands behind them yet.
- `.gitattributes` in the template joins the two ends of the log when git merges branches on a computer.
- The walk test asks what the agent does when nobody can answer.
- This repository has permission rules of its own in `.claude/settings.json`.

### Changed

- Several agents at once leave `NOW.md` and `LOG.md` alone; whoever brings the branches together updates them. Reason: two agents that followed the template to the letter stopped each other with a conflict in three files.
- `trend.py --save` keeps no record in a cloud copy unless `--cloud` is given, and reads records that a merge left out of order.
- `templates/work/_templates/task.md` asks for the result and how it is seen, and for steps only where their order matters. Reason: a list of steps tells a strong model how to work and leaves out how to know that the work is right.
- The warning about a missing keep-out list says what follows from it.

### Fixed

- `check.py` gets a real answer from git about what is ignored. Since 0.1.0 the question was put in a form that git refuses, and the script guessed from `.gitignore` without saying so. **A file with a key in it, in a repository that does not ignore it, is now a failure; until now it was a warning.** A `.env` ignored by its path is no longer reported as a failure. Run the new `check.py` once in every project you have.
- `check.py` warns when git refuses to answer in a repository, as it does for a folder on a network drive that belongs to another user. Reason: it guessed in silence, and a key looked less serious than it was.
- The session-start hook also runs for `resume` and `fork`. Reason: a session taken up again the next day began without a report.
- `README.md` and `README.bg.md` gave 51 field notes, and in another place 55. The self-test now compares the number with the notes.
- `init.py --names` leaves the folder names inside `.claude/` as they are.

## [0.3.1] - 2026-12-22

The rules of the standard do not change. Four fixes from a comparison with a memory tool for Claude Code (field notes 52 to 55).

A project that already uses the harness gets them by copying `check.py` and `keep_out.py` into its `checks/` folder, and the `compact` hook from `templates/.claude/settings.json` into its own settings.

### Fixed

- `check.py` finds more keys by their shape: Stripe, Hugging Face, Supabase, signed tokens, an address with a user and a password, and names with a prefix such as `OPENAI_API_KEY`. Reason: of eight kinds of invented keys it found three.
- `check.py` no longer takes the name of a variable (`settings.api_key`) for a key. Reason: six alarms on twelve public repositories, all of them false. A public Supabase token (`anon`) and a stand-in password (`postgres:postgres@localhost`) are not reported either.
- `check.py` counts the global `rules/` folder of Claude Code under `ABOVE`, without the rules that name `paths`, and looks there for paragraphs that also stand in the project (B1). Reason: another tool can add rules to every session, and the report did not show it.
- A hook that only echoes a sentence with a file name in it is not measured as if it printed that file.

### Added

- `keep_out.py` fails a text that holds what looks like a key. It names the line and never prints the value. Reason: a draft with a key and a database password passed with "0 hits".
- The template's `.claude/settings.json` has a second session-start hook, for a compacted conversation: it tells the agent to read the "now" file and its task again. Reason: only the entry file is loaded again.

### Changed

- `README.bg.md` catches up with the English page: what the check reports and how to read it, which reference page to read when, how the standard relates to other work (Harness² included), copies of data in the survey, and the first steps after `init.py`.

## [0.3.0] - 2026-12-13

Standard 0.3. Evidence for lessons and for changes to the harness, adapted from Harness² of Google Research (field notes 49 to 51).

### Changed in the standard

- D3: each lesson names the situation it applies to, the rule, its evidence and how sure it is; with no evidence there is no lesson. Reason: a lesson could rest on one remark or on none, while the review of open items in 0.2 showed what evidence checked by a script is worth.
- G3: a change to the harness gets its effect in the decisions file once it has been used: helped, hurt, no visible effect or unclear, and unclear whenever several things changed at once or one run is all there is. Reason: G3 asks to remove what does not help, and nothing recorded what helped.
- C1: a fact checked in the project is written down itself, marked as holding here, not as the way to find it again.
- `STANDARD.md` and both READMEs say what "harness" means here: the files and checks around the agent, not the program that runs it. Reason: a reader took the word in its other sense.

### Added

- `check.py` warns about a lesson in `memory/lessons.md` with no evidence, and notes when the lessons do not say when they apply.
- `templates/memory/lessons.md`: the columns When, Evidence and How sure, with an example of a lesson neither too general nor too specific.
- `templates/memory/decisions.md`: a table "What changes to the harness did".
- `templates/guides/harness-work.md`: "After a change has been used": one change at a time, compare two runs of the same task, write the effect, write the fact, prefer a named part to a paragraph.
- Field notes 49 to 51; the example project shows both tables filled in.

## [0.2.1] - 2026-12-08

Fixes from the first outside test of 0.2, on a software repository with one agent and a second on the way (field note 48). The standard does not change.

### Fixed

- `check.py` no longer takes a `CHANGELOG.md` that lists releases for the agents' log in a folder without `harness.json`, and does not count it as a second log beside `PROGRESS.md`. Reason: the check warned that a public changelog of 228 KB was over the log's budget.
- Paths in code in the log and in a list of releases are history and are no longer looked for. Reason: 1,052 "missing" paths, most of them files as they were named in older versions.

### Added

- When most broken links sit in one folder, the check says so and points to `generated_dirs`. Reason: 15 of 17 broken links were in one folder of generated reports.
- Text files over 100 KB anywhere outside the archive are named, with the advice to give them a table of contents with line ranges or split them (A4). Reason: the real weight of the project, files of 2 MB, 454 KB and 407 KB that agents read in pieces, did not appear in the report.
- `survey.py` shows identical data files (databases, tables, exports) apart from identical documents, and asks before any of them moves: a copy of data is often a deliberate snapshot. Reason: 334 MB of "copies" were mostly database and JSONL files.
- `README.md` and `README.bg.md` open with what is new in 0.2.

## [0.2.0] - 2026-12-08

Standard 0.2. Everything here comes from moving one large working project to the standard: what the migration needed and did with throwaway scripts, the mistakes that code would have caught and attention did not, and the numbers. The field notes 34 to 47 tell each case.

### Changed in the standard

- B3: when an item is done, its line leaves `NOW.md` in the same session and one line goes to the log. Reason: 343 lines of an old project were marked open; a review with evidence found that only 141 had no later record that closed them.
- E4 starts at level 1, and the session-start hook comes with level 1. Reason: an entry file grew to 148 KB, week after week, in a project that had no hook.
- E6: every file a report names is a link with a relative path.
- F4: in a git repository, each step of a migration ends with a local commit; nothing is pushed unless the owner asks. Reason: the owner took "commit" to mean "upload", and the last snapshot of the project was three months old.
- F5: after a move, the `.gitignore` patterns that name the old path are changed and checked with `git check-ignore -v`. Reason: after a folder moved into the archive, 122 MB of data and the logs of customers' questions could have been committed.
- A3: an exception may name rule A1 (an entry file that only one tool reads) and may carry a `review_by` date, after which it is a warning again.

### Added

- `scripts/freeze.py`, `carry_open.py`, `verify_quotes.py`, `move_text.py` and `rotate_log.py`: a migration that loses no line and no open item, and proves it. `move_text.py` executes the map the owner approves, rebases every link and checks that every old line has exactly one place; `carry_open.py` carries every open line into a `BACKLOG.md`; `verify_quotes.py` checks that each verdict of the review quotes its evidence character for character. They generalise the scripts written for one migration.
- `scripts/trend.py`: which way the sizes go, from one session to the next ("entry file +12.0 KB in 3 weeks"). The session-start hook runs it with `--save`; it keeps one line a day in `history.jsonl`, in the project's `.harness` folder.
- `check.py --layers`: what Claude Code adds at session start in every settings folder (`CLAUDE_CONFIG_DIR`, `~/.claude`, `~/.claude-*`): the global file, the project's memory, the files hooks print, plugins with hooks, skill descriptions. Names and sizes, never content.
- `init.py --names claude-classic` (`scripts/names-claude-classic.json`): `CLAUDE.md` as the entry file, `NEXT_STEPS.md`, `PROGRESS.md`, with the choice written as an exception to A1. `--names` also takes the name of a set that comes with the scripts.
- `templates/TASKS.md` (level 2) and `templates/BACKLOG.md` (the head of the file `carry_open.py` writes).
- `references/git-for-owners.md`: commit, push and ignore in plain words.
- `references/migration.md`: the scripts at each step, the review of open items with evidence, `.gitignore` after a move, the walk test in a new process, and the numbers of one migration (about 105,700 tokens read at the start of every session before, about 7,600 after).
- Field notes 34 to 47.

### Changed in the check

- Finished items in the list of what is open, and open items in the log, are warnings (B3). `TASKS.md` is found and has a budget: 60 lines, 6 KB, 30 ticked items. A `BACKLOG.md` is noted, and is a warning 30 days after its date. A large `.md` file in the root that no role declares is a warning (B2).
- Keys are looked for in every folder, by name (the list of `survey.py`, plus text files named for keys) and by the shape of a key in small text files; a file that holds one and that git does not ignore fails (F1). The values are never printed.
- A `.gitignore` pattern with a comment on the same line fails; a pattern whose folder moved elsewhere is a warning (F1, F5).
- A paragraph of 200 characters or more that stands both in the project and in a file loaded from outside it is a warning (B1).
- A folder's README that does not name everything in its folder, and a status heading in a README, are warnings (A4, B2).
- An exception to rule A1 turns its warning into a note; an exception past its `review_by` date is a warning (A3).
- A word in code in the entry file that names a file in the knowledge or memory folders is noted: a link is one step.
- In a git repository, system files in no commit and a last commit older than 30 days are noted (F4).
- A link written inside inline code is an example, not a broken link. Links in `generated_dirs` are counted apart, as a note.
- `templates/checks/walk-test.md`: run the test after the last change, in a new process; record the kilobytes the agent read.

## [0.1.0] - 2026-12-08

The first public release.

### Added

- `STANDARD.md`: the Project Harness Standard 0.1, with 38 rules in seven groups (entry and routing, one home, evidence, memory, checks and approval, safety, upkeep) and three levels.
- `SKILL.md`: the skill that sets up, audits, migrates and grows a harness.
- `templates/`: the system files for levels 1, 2 and 3, with level markers.
- `scripts/`: `check.py` (the harness check), `init.py`, `survey.py`, `new_task.py`, `keep_out.py` and `selftest.py`. Python 3.10 or later, standard library only.
- `references/`: levels, layers, naming, system files, migration, working from a pile of documents, and 33 field notes behind the rules.
- `examples/`: Tidewater Lab, an invented project at level 3, and `make_mess.py`, which builds a messy folder to practise on.
- `README.md` and a Bulgarian page, `README.bg.md`.
- A workflow that runs the self-test on Linux, Windows and macOS with Python 3.10 and 3.13.
- `AGENTS.md`, `CLAUDE.md`, `NOW.md`, `harness.json` and this file, so that the repository passes its own check. The self-test runs that check with `--strict`. Reason: the first thing an outside reader did was run `check.py` on the repository itself, and it failed for want of an entry file.

### Changed before the release, after testing on real folders

- `check.py` checks paths in inline code spans as well as links (looking above the project only up to the top of its repository), asks git whether `.env` and the keep-out list are ignored, finds `NEXT-STEPS.md` and other spellings of the usual names, and adds `ABOVE`: what Claude Code loads from the folders above the project and from the global `CLAUDE.md`.
- Rule A3 covers exceptions to a rule as well as to a budget: a page whose paths are only examples (A7), or a demo keep-out list published on purpose (F3).
- `keep_out.py` no longer reports a text as clean when a listed name hides in its form: UTF-16 or cp1251 encoding, Markdown italics, HTML tags and entities, zero-width characters, letters written as a base and a separate mark, tabs, breaks and tracked deletions in Word. It reads `.eml`, `.xlsx`, `.pptx` and OpenDocument files too. A broken `harness.json`, an unreadable list or an unexpected error gives exit 2 ("nothing was checked"), never 1 ("a phrase was found"), and files it cannot read are reported instead of skipped in silence.
- `survey.py` prints valid JSON with `--json --index`, stops with exit 2 before the map when the index file exists, and recognises more key files by name (`server.key`, `.p8`, `*_creds.py`) while no longer taking `.env.sample` for one.
- `new_task.py` transliterates a Cyrillic title and stops on letters it cannot write in Latin. `init.py` explains a destination that is a file instead of printing a traceback.
- The session-start hook in the templates tries `python3`, `python` and `py`, and says so when the check could not run, instead of hiding the failure behind `exit 0`.
- `references/layers.md`: what a Stop hook must return for Claude to continue, `stop_hook_active`, the 10,000-character cap on what a hook adds to the context, `skillOverrides` and plugin skills, and hooks on Windows.
- `README.md`: the example output shows the current report, and the scripts that write files are named as such. `STANDARD.md`: the list of rules the check covers matches the code.
- Workflow: one job's failure no longer cancels the others, a job stops after 15 minutes, and the actions run on Node.js 24.

[0.4.0]: https://github.com/petar-nauka/project-harness/releases/tag/v0.4.0
[0.3.1]: https://github.com/petar-nauka/project-harness/releases/tag/v0.3.1
[0.3.0]: https://github.com/petar-nauka/project-harness/releases/tag/v0.3.0
[0.2.1]: https://github.com/petar-nauka/project-harness/releases/tag/v0.2.1
[0.2.0]: https://github.com/petar-nauka/project-harness/releases/tag/v0.2.0
[0.1.0]: https://github.com/petar-nauka/project-harness/releases/tag/v0.1.0
