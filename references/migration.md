# Migrating a project that has outgrown its instruction file

The usual starting point: one instruction file that has grown for months, a progress file and a next-steps file of comparable size, and versions kept in file names. Every session reads all of it. This procedure moves such a project to the standard without losing a sentence.

Nothing is deleted at any step. The owner approves the map before anything moves.

## 0. Measure

From the project folder:

```
python path/to/project-harness/scripts/check.py --root .
```

Without a `harness.json` the script guesses the names and reports sizes, broken links and dated statements. Keep the output: it is the "before".

## 1. Freeze

Copy the current system files to `_archive/` with the date in the name. From now on the originals are edited, and the archive is the record of how they were.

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

## 4. Propose the map

Give the owner one table: old place, new place, kind, and anything you could not classify. Add the list of outside consumers you know of and ask for the ones you do not: hooks that name the old files, scripts, skills, scheduled jobs, global tool settings, other projects that link here. Move after the "yes".

## 5. Rotate the state files

- The next-steps file becomes `NOW.md`: open items only, the owner's first. Every finished item goes to the log in one line.
- The progress file becomes `LOG.md`: the last weeks stay; older months go to `_archive/log-YYYY-MM.md` word for word.
- Before a month is archived, list every item in it that is still open and carry it to `NOW.md`. Put that list in the report: these are the items most easily lost.

## 6. Build the entry file, routers and contracts

Start from the template. Bring in only the paragraphs marked "rule for every task". Write the folder map without status. Add a router for the knowledge and a README for each folder that has rules of its own. If the entry file still passes its budget for a reason you accept, write the exception in `harness.json`.

## 7. Update what pointed to the old files

`check.py --referrers <old file>` lists the mentions inside the folder. Typical ones outside it: a stop hook that reminds about the old progress file, a skill that opens the old instruction file, a global instruction that says every project must have files the project no longer has (see [layers](layers.md)).

## 8. Check, then walk

Run `check.py`: no failure, and no link broken that was not broken before. Then run the walk test with an agent that has never seen the folder. Compare its reading list and its token estimate with the "before".

## 9. Record

One row in `memory/decisions.md`: the date, what moved where in one sentence, why, who approved. One line in `LOG.md`.

## Moving a project into an existing harness

When a separate project becomes one line of work inside a harness:

- Decide which folder is the working copy from now on. The other one gets a notice at the top of its entry file: archived on this date, work continues there, what stayed only here.
- Bring knowledge that is useful to the whole harness into `knowledge/`; keep what belongs to that line of work in its own folder with its own state and decisions.
- A number that now exists in two places gets one home. Until the old register is retired, the copy says at its top which one wins.
- If scripts depend on the old paths, keep the old folder in place until they are changed, and say so in the notice.
