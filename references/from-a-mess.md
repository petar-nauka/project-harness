# From a pile of documents

For a project that is already a mess: a hundred or a thousand documents, versions kept in file names, the same file in three folders, nobody sure which one is true. With or without an instruction file.

## The idea

Do not tidy. Declare the pile unprocessed, put the harness beside it, and bring documents across only when a real task needs them. The knowledge base grows along the paths the work walks. The rest of the pile costs nothing, because no session reads it.

Why not tidy first:

- **Moving breaks what still works:** links, scripts, and the habits of the people who know where things are.
- **You do not know yet which documents matter.** The tasks will tell you. Usually it is a tenth of the pile.
- **A big tidy does not finish.** It stops halfway, and then there are two systems.
- **An agent told to "read everything and understand the project" spends a lot and remembers nothing.** Understanding has to end up in files.

## Step by step

**0. Survey, with the owner, fifteen minutes.**

```
python path/to/project-harness/scripts/survey.py --root .
```

It moves nothing. Read three of its lists together: the keys (act today), the system files (what every session pays to start), and the versions (only to see the scale, not to solve them). The owner says which folders are alive and which material is internal.

**1. Put the harness beside the pile.**

```
python path/to/project-harness/scripts/init.py . --level 2 --project "..." --owner "..."
```

It writes only files that do not exist. If an instruction file was there already, copy it to `_archive/` with the date and replace it with the pointer; bring into the new entry file only the rules that every task needs. The rest stays in the archived copy, and the entry file says where it is. The full procedure for that file is in [migration](migration.md); it does not have to be finished on the first day.

**2. Declare the pile.** Two edits:

- In `harness.json`, the line that `survey.py` prints: `"unprocessed_dirs": [...]`. The check then leaves those folders alone.
- In the folder map of `AGENTS.md`, one row: "Everything else in this folder: unprocessed, as it was on {date}. Not knowledge: never cite it and never treat a file there as the true version. Go there only through `knowledge/sources/index-draft.md`."

**3. Protect the keys.** List the files that `survey.py` shows under KEYS in `.gitignore`. If any of them was ever uploaded or sent, the owner replaces the key itself.

**4. Write the draft index.**

```
python path/to/project-harness/scripts/survey.py --root . --index knowledge/sources/index-draft.md
```

One row per document, with a code, its date, which other file has the same content, and which version family it belongs to. Two columns are empty: "keep or archive" and "visibility". They are the owner's, and they are filled in a few rows at a time.

**5. Take the next real task.** The one due this week. Name the documents it needs. For each version family it touches, the owner names the true copy, and you mark it in the index. The newest file is not always the true one: a copy on someone's desktop is often the newest.

**6. Bring those documents in.** Copy the true copies to `knowledge/sources/`; do not move them. Convert them to text that keeps the page markers, and check that nothing was dropped. Write the core file and only the sections this task needs: each fact with a status label, a source code with a page, and the date.

**7. Do the task from the knowledge files, not from the pile.** Its result waits for the owner, as always.

**8. Record.** The true copies named, in `memory/decisions.md`. The questions the task raised, in `NOW.md`. One entry in `LOG.md`.

**9. Repeat, one task at a time.** After three to five tasks the knowledge base covers what the work really uses.

**10. Archive later, in batches.** When a family has a named true copy and `check.py --referrers` shows nothing pointing at the others, they go to `_archive/` after the owner's yes. Start with the identical copies: nothing can be lost there.

What is still untouched in the pile after a month or two is probably not needed. Leave it.

## A worked example

`examples/make_mess.py` builds such a folder: 119 invented files, 4.2 MB. Measured before anything was done and after the first session (steps 0 to 4):

| | Before | After the first session |
|---|---|---|
| What every session reads before its task | about 8,950 tokens (`CLAUDE.md`, `TODO.md`) | about 2,100 tokens (`AGENTS.md`, `NOW.md`) |
| The check | 2 failures, 4 warnings | no failure, no warning |
| Dates in the instruction file | 164 | 2; the old file is in `_archive/`, word for word |
| Documents with a code and a row in an index | 0 of 65 | 65 of 65 |
| Key files protected | 0 of 3 | 3 of 3 |
| Version families the owner can see in one list | not visible | 11 families, 34 files |
| Identical copies known | not visible | 10 groups, 16 extra files |
| Files moved or deleted | | none |

What the first session did not do, on purpose: it converted no document, and it named no true copy. Seven budget files with six different contents are still seven files. That waits for the first task that needs the budget, and for the owner's one sentence.

## What this does not do

- **It does not decide which version is true.** It makes the question visible and gives the answer a place to live.
- **It does not read your documents for you.** Conversion of tables, scans and slides is its own job, with its own errors; that is why the completeness check exists.
- **It does not search thousands of documents.** Past a few hundred sources that tasks really use, add a search tool. The harness then holds the rules, and the router names the search.
- **It does not manage who may see what.** It is a folder with one owner.
- **It does not replace the owner's fifteen minutes.** Without someone who answers "which one is true", nothing here helps.
