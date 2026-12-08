# Changelog

What changed in each release of this repository, and why. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), so the newest release comes first; release numbers follow [Semantic Versioning](https://semver.org/). The standard carries its own version: release 0.1.0 carries the Project Harness Standard 0.1.

## [0.1.0] - 2026-12-08

The first public release.

### Added

- `STANDARD.md`: the Project Harness Standard 0.1, with 38 rules in seven groups (entry and routing, one home, evidence, memory, checks and approval, safety, upkeep) and three levels.
- `SKILL.md`: the skill that sets up, audits, migrates and grows a harness.
- `templates/`: the system files for levels 1, 2 and 3, with level markers.
- `scripts/`: `check.py` (the harness check, covering 12 rules), `init.py`, `survey.py`, `new_task.py`, `keep_out.py` and `selftest.py`. Python 3.10 or later, standard library only.
- `references/`: levels, layers, naming, system files, migration, working from a pile of documents, and the field notes behind the rules.
- `examples/`: Tidewater Lab, an invented project at level 3, and `make_mess.py`, which builds a messy folder to practise on.
- `README.md` and a Bulgarian page, `README.bg.md`.
- A workflow that runs the self-test on Linux, Windows and macOS with Python 3.10 and 3.13.
- `AGENTS.md`, `CLAUDE.md`, `NOW.md`, `harness.json` and this file, so that the repository passes its own check. The self-test now runs that check too. Reason: the first thing an outside reader did was run `check.py` on the repository itself, and it failed for want of an entry file.

[0.1.0]: https://github.com/petar-nauka/project-harness/releases/tag/v0.1.0
