# Three levels

Pick the smallest level that fits. A harness is not a goal in itself: each file is a cost that every session pays in reading, and that someone pays in upkeep. Move up when a trigger appears, not before.

| | Level 1: project | Level 2: catalogue and shelves | Level 3: harness |
|---|---|---|---|
| Fits | One deliverable, some weeks, one agent, one person | Months of work; many decisions; a lot of reference material; code or content | An ongoing area with several projects, several agents or models, human reviewers and outputs that go public |
| System files | 11 | about 22 | about 37 |
| Entry | `AGENTS.md` and a pointer | the same, now a catalogue: it points, the shelves hold | the same, plus Step 0 and a table of modes |
| State | `NOW.md`, `LOG.md` | the same, plus `PLAN.md` for the harness itself and `TASKS.md` for a long task | the same, plus a verdict line in every task folder |
| Knowledge | in the entry file, while it fits | `knowledge/` with a router, core files, sections, raw sources apart | the same, one base per project |
| Memory | `memory/decisions.md` | the same | plus approved lessons with scope tags and reviews word for word |
| Checks | `check.py` and `trend.py`, run by a session-start hook | plus a table of what "done" means | plus rubric, keep-out check, task contracts, the walk test |
| Rules that start here | A1 A2 A3 A7, B1 B2 B3 B5, C3, D1 D5, E1 E3 E4 E6, F1, G3 | A4 A5, B4 B6 B7, C1 C2, E5 E7, F4 F5 F6, G1 | A6, D2 D3 D4, E2, F2 F3, G2 |

`python scripts/init.py DEST --level N` writes the files of a level and never overwrites, so the same command with a higher level grows a project. Optional files belong to no level: `--add verify reviewer tools principles upkeep` writes the ones you name ([system files](system-files.md#optional-files)).

The session-start hook belongs to level 1, although hooks are a tool's feature. It is the cheapest sensor there is, and an entry file starts to grow at level 1: without a hook nobody sees it grow until it is far past its budget.

## Triggers for level 2

Move up when one of these is true:

- The entry file is at its budget and you are about to add to it.
- The same question is decided a second time because nobody found the first decision.
- A session reads the whole of a long file to find one paragraph.
- A trap of the machine has cost you a second hour.
- A second folder appears whose rules differ from the first.

## Triggers for level 3

- A second agent or model starts working in the folder.
- A person who is not the owner reviews the output.
- A second project appears in the same area, sharing style, terms or people.
- A text leaves the building: published, or sent to someone outside.
- Internal material (meetings, agreements, opinions) sits next to material meant for the public.

## Signs that a level is too high

- Folders that have held nothing but their README for a month.
- A router with one row.
- A task contract that takes longer to fill in than the task.
- Rules nobody can remember firing.

Then go down: archive the empty parts, fold a section back into its core file, and record the decision. Rule G3 applies to the standard itself.

## When this standard is the wrong tool

| The situation | Why not | What fits instead |
|---|---|---|
| One question, one document, one afternoon | Nothing has to persist | Ask the agent directly |
| A code repository with good tests and a short instruction file that works | The tests are the sensors already | Keep it. Borrow `check.py` for size and links if the file starts to grow |
| A fixed pipeline: the same stages in the same order every time | Stages want numbered folders and a contract per stage | An ICM workspace. It can live inside a harness as one folder |
| Thousands of documents that must be searched | A router is a table a person keeps; it does not scale to a library | A search index. The harness can sit on top: rules in the entry file, and a router row that names the search tool |
| A team that needs permissions, simultaneous editing and a record of who changed what | This is a folder with one owner | A document system or a wiki, with the harness as the agents' entry to it |
| An agent that cannot open files (chat only) | Everything here assumes the agent reads the folder | Paste the entry file and the one section the question needs. A packed version is not part of this standard yet |
| Nobody will own it | Lessons need approval, and "which copy is true" needs an answer | Do not start. An unowned harness decays into a second mess |

What it costs to keep: a few minutes at the end of each session for `NOW.md` and `LOG.md`, the owner's answers when the agent asks, and a look every two or three months at what can be removed.

## One harness or several?

One harness per area, not per project. Projects in the same area share style, terminology, checks, lessons and often the same people and meetings; separate copies drift. Each project gets its own knowledge folder inside the one harness. A separate harness is right when the owner, the confidentiality or the voice is different.

A confidential line of work inside a harness gets its own folder with its own state, tasks and decisions, a guard on what leaves it, and one row in the entry file. It reads the shared knowledge; the shared files never quote it.
