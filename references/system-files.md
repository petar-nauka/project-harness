# The system files

What each file is for, how large it may grow, and what it must not hold. "Budget" is what `check.py` measures; the other sizes are guidance. The names are the defaults; see [naming](naming.md).

## Level 1

| File | Its one job | Budget | Never holds |
|---|---|---|---|
| `AGENTS.md` | The entry point for every agent: what the project is, what every task reads, the folder map, the hard rules, where the agent stops, how it reports, where memory is written | 150 lines, 16 KB | Status, history, a log of decisions, project facts, rules for one folder |
| `CLAUDE.md`, `GEMINI.md` | A pointer: one import line for `AGENTS.md`, then only what applies to that tool (its hooks, its plugins) | 40 lines, 4 KB beside the import | Rules that every agent needs |
| `NOW.md` | What is open: first what waits on the owner, then what the agent does next, then what waits on others | 120 lines, 12 KB | Finished items, history, decisions |
| `LOG.md` | The dated record of what was done, newest last | 40 KB, then older months go to `_archive/` | Open items, rules |
| `memory/decisions.md` | Decisions with date, reason and who; proposals kept apart | split by topic past about 15 KB | Lessons, status |
| `harness.json` | Names, budgets, written exceptions and the folders declared unprocessed, read by the scripts | | Anything an agent needs in order to work |
| `.gitignore`, `.env.example` | Which files never leave; the names of the keys | | Values of keys |
| `checks/check.py` | The harness check | | |
| `.claude/settings.json` | Hooks: the check and the trend at session start; a reminder to read the "now" file again after a compaction; guards for traps. Permission rules: a question before a push to the main branch, a merge and a release | | Rules that are not also written in a file every agent reads |
| `.claude/settings.local.json` | Permission rules for this computer only: a question before every push. Ignored by git, so that it does not stop a run in the cloud | | Anything the project needs elsewhere |
| `.gitattributes` | Joins the ends of `LOG.md` and of the trend's history when two branches are merged on a computer | | |
| `checks/trend.py`, `.harness/history.jsonl` | Which way the sizes go: a few numbers a day, compared with the last record and a month ago | one line a day | Content |

## Level 2 adds

| File | Its one job | Budget | Never holds |
|---|---|---|---|
| `PLAN.md` | The stages of building the harness, with checkboxes. The one home of its status | archive finished stages when they pass half the file | Rules |
| `TASKS.md` | The steps of the one long task in progress, so that they survive when a conversation is cut short. A new task replaces the list | 60 lines, 6 KB, at most 30 ticked items | Finished tasks, open items of other work |
| `knowledge/README.md` | The router: task or keyword to file, with sizes; the status labels; maintenance rules | 100 lines | Facts |
| `knowledge/<topic>.md` | The core file of a topic: identity, purpose, scope, our role | read for every task on that topic, so keep it under about 500 words | Events and milestones |
| `knowledge/<topic>/<section>.md` | One section of facts, each with status, source and date | about 1,000 words, then split | Facts that live in another section |
| `knowledge/sources/` | Raw documents and extracts with page markers, with an index | | Anything read in full |
| `knowledge/traps.md` | Traps of this machine and toolchain, each with the date it was measured | by section | Guesses |
| `guides/README.md` and guides | What steers the work before it starts: style, conventions, examples, how to change the harness | router 100 lines | Facts, status |
| `checks/README.md` | Which checks exist, their commands, when they run and their thresholds | router 100 lines | |
| `<folder>/README.md` | The folder contract: what the folder holds, what to read for which task, what may be written there | 100 lines | The content itself |
| `_archive/` | Earlier versions, next to their successors | | Anything an agent should read |

## Level 3 adds

| File | Its one job | Never holds |
|---|---|---|
| `memory/lessons.md` | Approved lessons from human reviews: numbered, scope-tagged, with source | Conclusions no person has approved |
| `memory/reviews/` | Human reviews, word for word, one file each | Interpretation mixed into the verbatim text |
| `guides/channels.md` | One profile per channel: who speaks, language, length, reviewer, mandatory statements | Format rules that a genre guide holds |
| `checks/rubric.md` | What a good result looks like, as criteria a reviewer can mark | A verdict |
| `checks/walk-test.md` | The questions for an agent with no memory | Earlier answers |
| `checks/keep-out.txt` | Phrases that must never leave; internal, ignored by git | |
| `work/<date>-<slug>/task.md` | The contract of one task: request, inputs, what not to load, the result and how it is seen, outputs, the one check. Steps only where their order matters | |
| `work/<date>-<slug>/verdict.md` | The status of that task on its first line, then the checks made and the decisions | "ready", "done" |
| `inbox/` | Unprocessed material from the owner, internal | Knowledge |
| `skills/README.md` and skills | The catalogue and the one true copy of each skill | Copies of unknown origin |

## Optional files

Written only when asked for: `python scripts/init.py DEST --level N --add verify reviewer`. Take one when its trigger has appeared.

| Name for `--add` | File | Its one job | Take it when |
|---|---|---|---|
| `verify` | `checks/verify.md`, and a pointer skill in `.claude/skills/verify/` | How an agent looks at its own result before it reports | a mistake came to you that one look at the page would have caught |
| `reviewer` | `.claude/agents/reviewer.md`, with `checks/rubric.md` | An agent that applies the rubric to a draft it did not write | the rubric exists and nobody applies it |
| `tools` | `guides/tools.md` | Which tools the project relies on, what each may change, what to do without it | an answer was thin because the agent could not see something |
| `principles` | `guides/principles.md` | What the project is always, what it protects, what it does not worry about | an agent asks or refuses where a colleague would know |
| `upkeep` | `guides/upkeep.md` | The monthly run that looks for what can be removed, with the prompt to store | the look every two or three months (rule G3) has been missed once |

## During a migration only

| File | Its one job | End condition |
|---|---|---|
| `BACKLOG.md` | Every item that was marked open in the old state files, carried over word for word by `carry_open.py`, each with a link to its line in the frozen copy, until a review with evidence sorts it | It is removed when it is empty. `check.py` warns 30 days after its date |

## Where does this sentence go?

When you are about to write something into a system file, find its kind first.

| It is... | It goes to... |
|---|---|
| A rule every task must follow | `AGENTS.md`, under "Hard rules" |
| A rule for one folder | that folder's `README.md` |
| A rule for one tool | that tool's pointer file |
| A rule for one kind of text or task | a guide, or the channel profile |
| A decision, with its date | `memory/decisions.md`; then edit the rule it changes |
| Something that is open | `NOW.md` |
| The next step of the long task in progress | `TASKS.md` |
| An open item from an old state file, in a migration, when there are more than `NOW.md` can hold | `BACKLOG.md`, until the review |
| A document nobody has processed yet | where it is; its folder is listed as unprocessed, and it gets a row in the draft index |
| Something that was done | `LOG.md`, or the "Where it stands" line of the task |
| How far a stage or a task has got | `PLAN.md`, or the first line of the task's `verdict.md` |
| A fact, a number, a name | one knowledge section, with status, source and date |
| A trap of the machine | `knowledge/traps.md`; a hook, if a command can detect it |
| A command used rarely | a guide or the folder README where it is used |
| A lesson from a review | proposed in the reply; `memory/lessons.md` after approval |
| A procedure of several steps | a guide or a skill, with one line in the router |
| Something that decides when no rule does | `guides/principles.md` |
| Which tool to use, and what to do without it | `guides/tools.md` |
