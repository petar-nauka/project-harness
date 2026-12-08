# Changelog

What changed in each release of this repository, and why. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), so the newest release comes first; release numbers follow [Semantic Versioning](https://semver.org/). The standard carries its own version: release 0.1.0 carries the Project Harness Standard 0.1.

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

[0.1.0]: https://github.com/petar-nauka/project-harness/releases/tag/v0.1.0
