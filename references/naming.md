# Naming and language

The standard fixes roles, not names. A project may use any names, as long as `harness.json` says which file plays which role and the entry file's folder map lists them.

## Roles and default names

| Role | Default | Bulgarian set (`scripts/names-bg.json`) |
|---|---|---|
| Entry file | `AGENTS.md` | `AGENTS.md` |
| What is open | `NOW.md` | `NOW.md` |
| Dated record | `LOG.md` | `LOG.md` |
| Steps of the long task in progress | `TASKS.md` | `TASKS.md` |
| Knowledge | `knowledge/` | `znaniya/` |
| Raw sources | `knowledge/sources/` | `znaniya/iztochnici/` |
| Traps | `knowledge/traps.md` | `znaniya/kapani.md` |
| Guides | `guides/` | `pisane/` |
| Channel profiles | `guides/channels.md` | `pisane/kanali.md` |
| Checks | `checks/` | `proverki/` |
| Rubric | `checks/rubric.md` | `proverki/rubrika.md` |
| Walk test | `checks/walk-test.md` | `proverki/test-razhodka.md` |
| Memory | `memory/` | `pamet/` |
| Decisions | `memory/decisions.md` | `pamet/resheniya.md` |
| Lessons | `memory/lessons.md` | `pamet/uroci.md` |
| Reviews | `memory/reviews/` | `pamet/recenzii/` |
| Task folders | `work/` | `rabota/` |
| Task contract | `task.md` | `zadacha.md` |
| Task verdict | `verdict.md` | `proverka.md` |
| Inbox | `inbox/` | `vhod/` |
| Archive | `_archive/` | `_arhiv/` |
| Templates | `_templates/` | `_shabloni/` |

`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `README.md`, `SKILL.md` and `harness.json` keep their names in every set, because tools look for them. The one set that changes the entry file is below.

Projects that began with other names for the state files are covered too: when a folder has no `harness.json`, `check.py` also recognises `NEXT_STEPS.md`, `PROGRESS.md` and `TASKS.md`.

## The names Claude Code users already have

Many people who work only with Claude Code keep `CLAUDE.md`, `PROGRESS.md` and `NEXT_STEPS.md` in every project, often because their global `CLAUDE.md` asks for them. A new project made with the default names would then have two homes for one thing, or argue with that global file. For them there is a ready set:

```
python scripts/init.py DEST --level 2 --names claude-classic
```

| Role | Default | `claude-classic` |
|---|---|---|
| Entry file | `AGENTS.md` | `CLAUDE.md`, with no pointer beside it |
| What is open | `NOW.md` | `NEXT_STEPS.md` |
| Dated record | `LOG.md` | `PROGRESS.md` |
| Steps of the long task | `TASKS.md` | `TASKS.md` |

Only Claude Code reads a `CLAUDE.md` entry file, so `init.py` writes the choice into `harness.json` as an exception to rule A1, with a review date three months on. If another agent joins the project, move the rules to `AGENTS.md` and leave the pointer. The other way to settle it is one sentence in the global file: "if a project has a `harness.json`, its names are there". That is a change to the global file, and the owner decides it ([layers](layers.md)).

## Using another set

```
python scripts/init.py DEST --level 3 --names scripts/names-bg.json
```

`--names bg` and `--names claude-classic` find the sets that come with the scripts. The mapping file is plain JSON: default name to your name, for folders and for files. The names are replaced in the paths, inside the copied templates and in `harness.json`. To make a set for another language, copy `names-bg.json` and change the right-hand side.

## Rules for names

- **Latin letters, lower case, hyphens.** Folder and file names in Latin script work in every tool, shell and operating system. A name in another script is transliterated. Cyrillic, spaces and punctuation in a folder name have each broken a script at least once.
- **If names are not in English, the entry file translates them once,** in one line under the folder map: "`znaniya` = knowledge, `pamet` = memory...". A model handles transliterated names well when it has seen that line.
- **Task folders are dated:** `YYYY-MM-DD-<project>-<slug>`. Records too: `YYYY-MM-DD-<what>-<who>.md`. The ISO date sorts by itself.
- **Versions are not kept in file names** once the folder is under version control. Until then, an old version goes to `_archive/` with its date; the current file keeps the plain name, so links to it do not change.
- **Changing a name later is a move:** it follows the moving procedure in `guides/harness-work.md`, because skills, hooks and other agents hold the old path.

## Language of the files

Choose one language for the harness files and write it in the entry file. Three questions decide it:

1. **In which language are the outputs written?** If most outputs are in one language, the guides and examples are best in that language.
2. **Who reads the files besides agents?** The owner must be able to read and correct every rule.
3. **Will the files be shared?** A harness that other teams or tools will read is easier to share in English.

Whatever the choice: talk to the owner in the owner's language; quoted sources stay in their original language, with a marked translation if one is needed; and the language of a produced text is a property of its channel, not of the harness.

Non-Latin text costs more tokens per character than Latin text. `check.py` counts this in its estimates, which is one more reason to keep an entry file in a non-Latin script short.
