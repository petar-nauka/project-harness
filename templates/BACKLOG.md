# Backlog of {{DATE}}: open items carried over, not reviewed yet

Every line that was marked open in the old state files, carried over word for word by `carry_open.py` so that none is lost. Each item links to its line in {{FROZEN}}. Many of them were closed later in another place, and their mark stayed. Before acting on an item, look for a later record of it.

In all: **{{TOTAL}}**. {{SOURCES}}.

## How the review works

Each item gets one verdict, with a quotation of the later record that shows it, copied character for character, and the file that holds the quotation. `verify_quotes.py` checks that each quotation stands in its file.

| Verdict | Meaning | Where the item goes |
|---|---|---|
| open | no later record closes it | `NOW.md`, if it is still wanted |
| closed | a later record says it was done or decided | out of this file |
| superseded | a later decision replaced it | out of this file |
| elsewhere | it is handled in another project | out of this file, with a line in that project |
| unclear | the records disagree: a person decides | stays here, with the question |

The items that leave go out with one line in the log. The table of verdicts and quotations goes to the archive.

**End condition:** this file is removed when it is empty. It is a step of the migration, not a home for open items: that home is `NOW.md`.
