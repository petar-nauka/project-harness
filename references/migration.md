# Migrating a project that has outgrown its instruction file

The usual starting point: one instruction file that has grown for months, a progress file and a next-steps file of comparable size, and versions kept in file names. Every session reads all of it. This procedure moves such a project to the standard without losing a sentence and without losing an open item.

Nothing is deleted at any step. The owner approves the map before anything moves. If the folder is a git repository, each step ends with a local commit (rule F4); a commit stays on the computer, and nothing is pushed unless the owner asks ([git for owners](git-for-owners.md)).

The scripts named below are in `scripts/` of this repository. Run them from the project folder with the path to them, as in step 0. Each one shows what it would do first and writes only with `--apply` (or, for `freeze.py` and `carry_open.py`, only new files).

## 0. Measure

From the project folder:

```
python path/to/project-harness/scripts/check.py --root .
```

Without a `harness.json` the script guesses the names and reports sizes, broken links and dated statements. Keep the output: it is the "before". If the folder is a git repository, look at its `HISTORY` lines too: the age of the last commit says how much work has no earlier version to go back to.

## 1. Freeze

```
python path/to/scripts/freeze.py CLAUDE.md NEXT_STEPS.md PROGRESS.md TASKS.md --to _archive/2026-12-08
```

It copies the current system files to the dated archive folder, compares each copy's fingerprint (SHA-256) with its original and never overwrites a copy. From now on the originals are edited, and the frozen copies are the record of how they were: every link to an old line points there.

## 2. Classify every paragraph of the old entry file

Go through it once and mark each paragraph with one kind. The table in [system files](system-files.md), "Where does this sentence go?", gives the destination.

| Kind | Typical signs | Destination |
|---|---|---|
| Rule for every task | "always", "never", applies whatever the task | stays in the entry file |
| Decision | a date, a name, "decided", "cancels" | `memory/decisions.md`, by topic if there are many |
| Trap | "on this machine", "silently", a measured failure | `knowledge/traps.md`; a hook if a command can catch it |
| Command | a code block used for one kind of task | a guide or the README of the folder where it is used |
| Fact | a number, a name, a price, an address | one knowledge section, with source and date |
| Status | "done", "waiting", "next" | `NOW.md` or `LOG.md` |
| File list | a table of files with what each is | the README of the folder that holds them |
| Rule for one folder or one kind of output | names a folder, a file type, a channel | that folder's README, a guide, or a channel profile |
| Rule for one tool | hooks, plugins, tool settings | that tool's pointer file |

## 3. Resolve the stacks

Look for chains: a rule, then "this cancels the rule of...", then another correction. For each chain, write the rule once, as it holds now, at its destination. Put the chain itself into the decisions file as dated rows, the earlier ones marked "superseded". This step is where most of the size goes, and where an agent most often followed a rule that had been cancelled three paragraphs later.

In the entry file, keep a short list of the rules in force. Each one ends with a link to the file that holds its history, not with the name of that file in code: a link is one step away, a name is a search.

## 4. Propose the map

Give the owner one table: old file, line range, new file, and a heading or reason. Add the list of outside consumers you know of and ask for the ones you do not: hooks that name the old files, scripts, skills, scheduled jobs, global tool settings, other projects that link here. Move after the "yes".

Write the table so that a script can execute it: it is the input of `move_text.py`, so what was approved and what is moved are the same file.

```
from_file    lines      to_file                         heading or reason
CLAUDE.md    1-40       AGENTS.md                       # Project: entry point
CLAUDE.md    41-120     memory/decisions/pricing.md     Decisions on pricing
CLAUDE.md    121-122    -                               the old heading of that section, replaced
```

Tabs between the columns, or the rows of a markdown table. A "-" in the third column carries nothing, and then the reason is required.

## 5. Rotate the state files

- The next-steps file becomes `NOW.md`: open items only, the owner's first. Every finished item goes to the log in one line.
- The progress file becomes `LOG.md`: the last weeks stay; older months go to `_archive/log-YYYY-MM.md` word for word, with `rotate_log.py` (below).
- A task list that has gathered finished tasks keeps only the task in progress (`TASKS.md`, budget 60 lines).

**The open items.** Before a month is archived, every item in it that is still open is carried over. In an old project that is often hundreds of lines with an open mark (an unticked `- [ ]`, ⬜, 🔄, ⏸, "waiting"), and most of them were closed long ago in another place while their mark stayed. In one migration only 141 of 343 such lines (41 %) had no later record that closed them. Sorted by eye, either an open item is lost or `NOW.md` fills up with finished ones. So:

1. **Carry all of them, mechanically.** If they fit in `NOW.md`, put them there. If not:

   ```
   python path/to/scripts/carry_open.py --from NEXT_STEPS.md TASKS.md PROGRESS.md --to BACKLOG.md --frozen _archive/2026-12-08
   ```

   It writes one new file with every open line, word for word, each with a label such as `NEXT_STEPS:412` and a link to that line in the frozen copy, grouped under its old heading, and prints how many it took from each file. Compare the counts with a plain search for the same marks. `BACKLOG.md` is a step of the migration, not a home: it goes when it is empty, and `check.py` warns 30 days after its date.
2. **Review them with evidence.** One verdict per item: open, closed, superseded, elsewhere (another project) or unclear. Each verdict carries a quotation of the later record that supports it, copied character for character, and the file that holds it, in a table with the columns `id`, `verdict`, `evidence_file`, `evidence_quote`. Agents can do this in parts of 60 to 90 items each; a person reads a sample of the closed ones.
3. **Check the evidence with a script,** not with trust:

   ```
   python path/to/scripts/verify_quotes.py part1.tsv part2.tsv --items BACKLOG.md
   ```

   It fails a quotation that is not in its file, a verdict outside the list, and an item judged twice or not at all. An agent can be persuasive in a paraphrase; it cannot fake a quotation that a script finds.
4. **Apply the verdicts.** Open items that are still wanted go to `NOW.md`. Closed, superseded and elsewhere leave `BACKLOG.md` with one line in the log; the table of verdicts goes to the archive. Unclear items stay, each with the question for the owner.

**The log.**

```
python path/to/scripts/rotate_log.py PROGRESS.md --keep-from 2026-11-25 --to _archive
```

It splits the log at its dated headings, whatever form the dates take (`## 2026-11-25`, `### 25.11.2026`, `## 2026-08-14/15`), lists the open items of the months that leave, and checks that the months put back together give the old log byte for byte. With `--apply` it writes one archive file per month and one line at the top of the log; with open items in those months it also wants `--carried`, to say that they were carried over first.

## 6. Build the entry file, routers and contracts

Start from the template. Bring in only the paragraphs marked "rule for every task". Write the folder map without status. Add a router for the knowledge and a README for each folder that has rules of its own, naming every file in it. If the entry file still passes its budget for a reason you accept, write the exception in `harness.json`, with a date for its review.

Move the text with the approved map:

```
python path/to/scripts/move_text.py --map map.tsv            # shows the table and checks it
python path/to/scripts/move_text.py --map map.tsv --apply    # writes the new files
```

It checks that every line of every old file has exactly one place, rebases every relative link so that it points to the same file from its new folder, and checks that the text written is the old text byte for byte once the link targets are set aside. A paragraph moved by hand from the root into `knowledge/` keeps links that now point one folder too low; in one project six such links stayed broken for two and a half months. The script ends with a line such as "1077 of 1077 source lines have a place": that line, not your word, is what tells the owner that nothing was lost.

## 7. Update what pointed to the old files

`check.py --referrers <old file>` lists the mentions inside the folder. Typical ones outside it: a stop hook that reminds about the old progress file, a skill that opens the old instruction file, a global instruction that says every project must have files the project no longer has (see [layers](layers.md)).

When a folder moves, its `.gitignore` patterns do not follow it. A pattern with a slash in the middle, such as `tool/data/`, holds only for that path; after `tool/` moves to `_archive/tool/`, the data and logs inside it can be committed with one `git add -A`. Change the patterns that name the old path, then ask git about a file that was ignored before:

```
git check-ignore -v _archive/tool/data/some-file
```

No output means it is no longer ignored. `check.py` warns about a pattern whose folder it finds elsewhere, and fails a pattern with a comment after it on the same line (`data/  # 50 MB`), which git reads as part of the pattern.

## 8. Check, then walk

Run `check.py`: no failure, and no link broken that was not broken before. Then run the walk test, after the last change, in a new process started in the folder: a new conversation, another model, or `claude -p "<the questions>"`. A sub-agent of the session that did the migration may carry the old entry file it loaded at its start, and then its right answers prove nothing. Compare its reading list and the kilobytes it read with the "before".

## 9. Record

One row in `memory/decisions.md`: the date, what moved where in one sentence, why, who approved. One line in `LOG.md`. A local commit, if the folder is a git repository.

## One migration, in numbers

A project of four and a half months' daily work, with 1,532 links in its markdown files, measured on the morning and on the evening of the same day:

| | Before | After |
|---|---|---|
| Read at the start of every session | about 105,700 tokens | about 7,600 tokens |
| The entry file | 1,077 lines, 148 KB, 162 dates | about 200 lines, 21 KB, with a written exception |
| What is open | 282 KB | 9 KB, 25 items |
| The log | 590 KB | 38 KB; the older months in the archive |
| The task list | 191 KB: 573 ticked items, 62 open | 2 KB |
| Broken links | 25 | 0 |
| Items with an open mark, carried mechanically | | 343, of which 141 stayed after the review with evidence |
| Walk test, an agent with no memory | | 8 of 8 answers right, about 33 KB read |

## Moving a project into an existing harness

When a separate project becomes one line of work inside a harness:

- Decide which folder is the working copy from now on. The other one gets a notice at the top of its entry file: archived on this date, work continues there, what stayed only here.
- Bring knowledge that is useful to the whole harness into `knowledge/`; keep what belongs to that line of work in its own folder with its own state and decisions.
- A number that now exists in two places gets one home. Until the old register is retired, the copy says at its top which one wins.
- If scripts depend on the old paths, keep the old folder in place until they are changed, and say so in the notice.
