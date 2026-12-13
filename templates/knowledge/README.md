# Knowledge: router

Read this file first for any task that needs a fact. It says which file answers which question. Open only the files it sends you to, never the whole folder.

## How to read

1. Find your task or keyword in Table 1.
2. Read the core file named there, then only the sections listed for the task. A file over 15 KB is read by section: find the heading and read that section.
3. Raw documents in `sources/` are never read in full. Open them only to verify a specific fact, by page, through `sources/README.md`.
4. If a fact is not in these files, do not write it from memory. Find it in a source, record the locator and the status, and tell {{OWNER}} that a section needs an update.
5. For a topic marked "missing", say in your report that there is no knowledge base for it yet. Do not fill the gap from another topic's files.

## Table 1. Where things are

| Task or question | Read | Size |
|---|---|---|
| Any task: what {{PROJECT}} is, who it is for, what it does not do | `core.md` | {KB} |
| {a number, with its period and source} | `{register}.md`, by section | {KB} |
| {topic or project} | `{topic}.md`, then `{topic}/README.md` | {KB} |
| Something on this machine behaved strangely | `traps.md` | {KB} |

## Status labels

Every fact carries one of these, a source with a locator (page, section or URL) and the date it was checked. A fact checked in this project is written down itself, marked as holding here ("in this project, …"), not as the way to find it again.

| Label | Meaning |
|---|---|
| PLANNED | Upcoming, according to a named document |
| REPORTED | Said in a meeting or a message and not checked against a document. The source is the record, with date |
| FACT | An event with a date and a source |
| UNCONFIRMED | Not checked with anyone who would know |
| DRAFT | Wording that awaits approval |
| CONFIRMED (name, date) | Checked with a person |

## Maintenance

- A new fact goes into one section of one file, with source, status and date. Other files point to it; they do not repeat it.
- A fact that holds only under a condition keeps the condition in the same entry, in the source's words ("only where...", "unless..."). Where a short form would be wrong, add the safe wording to use.
- A change in status goes into the status file of that topic, with its date.
- A new file gets a row in Table 1. A section that grows beyond about 1,000 words is split.
- New topics start as copies of `_templates/core.md` and `_templates/section.md`.
- This file stays a router: questions and paths. Facts belong in the sections.
