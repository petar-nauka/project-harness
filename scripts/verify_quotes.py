#!/usr/bin/env python3
"""Check the evidence of a review: every quotation stands in the file it names, Project Harness standard 0.2.

    python verify_quotes.py verdicts.tsv [more.tsv ...] [--root DIR] [--items BACKLOG.md]
                            [--verdicts "open,closed,superseded,elsewhere,unclear"] [--min 20] [--max 200]

A review of carried-over items (references/migration.md, step 5) gives each item a verdict and a
quotation of the later record that supports it. An agent can be persuasive in a paraphrase; it cannot
fake a quotation that a script finds character for character. The TSV files have a header row with at
least these columns, separated by tabs:

    id    verdict    evidence_file    evidence_quote

Each row passes when its verdict is in the list, its file exists (relative to --root), and its quotation
is as long as --min to --max characters and stands inside one line of that file. With --items, the ids
must be exactly those of the items in that file, "- [ ] [ID](...)" as carry_open.py writes them: none
missing, none twice, none foreign.

Only reads. Prints each failure and the count of each verdict. Exit code 0 when every row passes,
1 when one fails, 2 when there was nothing to check (E5). Standard library only.
"""

from __future__ import annotations

import argparse
import csv
import sys
from collections import Counter
from pathlib import Path
import re

ITEM = re.compile(r"^\s*- \[ \] \[([^\]]+)\]")
NEEDED = ("id", "verdict", "evidence_file", "evidence_quote")

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass


def main() -> int:
    parser = argparse.ArgumentParser(description="Check that every quotation of a review stands in its file.")
    parser.add_argument("tsv", nargs="+", type=Path)
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="the folder the evidence files are named from")
    parser.add_argument("--items", type=Path, help="the backlog whose ids the verdicts must match")
    parser.add_argument("--verdicts", default="open,closed,superseded,elsewhere,unclear")
    parser.add_argument("--min", type=int, default=20, help="shortest quotation, in characters")
    parser.add_argument("--max", type=int, default=200, help="longest quotation, in characters")
    args = parser.parse_args()

    allowed = {v.strip().lower() for v in args.verdicts.split(",") if v.strip()}
    rows, errors = [], []
    for tsv in args.tsv:
        if not tsv.is_file():
            errors.append(f"{tsv}: no such file")
            continue
        with tsv.open(encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f, delimiter="\t")
            missing = [c for c in NEEDED if c not in (reader.fieldnames or [])]
            if missing:
                errors.append(f"{tsv}: no column {', '.join(missing)}")
                continue
            rows += [(tsv.name, n, row) for n, row in enumerate(reader, 2)]
    if not rows:
        for error in errors:
            print(f"  FAIL  {error}")
        print("No verdict was read: nothing was checked (E5).")
        return 2

    lines_of: dict[Path, list[str] | None] = {}
    counts = Counter()
    for name, number, row in rows:
        where = f"{name}:{number} [{row['id']}]"
        verdict = (row["verdict"] or "").strip()
        counts[verdict] += 1
        if verdict.lower() not in allowed:
            errors.append(f'{where}: the verdict "{verdict}" is not one of {", ".join(sorted(allowed))}')
            continue
        quote = row["evidence_quote"] or ""
        if not args.min <= len(quote) <= args.max:
            errors.append(f"{where}: the quotation is {len(quote)} characters long, outside {args.min} to {args.max}")
        path = (args.root / (row["evidence_file"] or "").strip()).resolve()
        if path not in lines_of:
            try:
                lines_of[path] = path.read_text(encoding="utf-8-sig", errors="replace").splitlines() if path.is_file() else None
            except OSError:
                lines_of[path] = None
        if lines_of[path] is None:
            errors.append(f"{where}: no file {row['evidence_file']}")
        elif not any(quote in line for line in lines_of[path]):
            errors.append(f"{where}: the quotation is not in {row['evidence_file']}: {quote[:70]}")

    if args.items:
        try:
            want = [m.group(1) for line in args.items.read_text(encoding="utf-8-sig").splitlines() if (m := ITEM.match(line))]
        except OSError:
            want = []
            errors.append(f"{args.items}: cannot be read")
        got = Counter(row["id"] for _, _, row in rows)
        lost = sorted(set(want) - set(got))
        foreign = sorted(set(got) - set(want))
        twice = sorted(i for i, n in got.items() if n > 1)
        for kind, ids in (("without a verdict", lost), ("not in the backlog", foreign), ("judged twice", twice)):
            if ids:
                errors.append(f"{len(ids)} ids {kind}: {', '.join(ids[:8])}{' ...' if len(ids) > 8 else ''}")

    for error in errors[:60]:
        print(f"  FAIL  {error}")
    if len(errors) > 60:
        print(f"  ... and {len(errors) - 60} more")
    print(f"{len(rows)} verdicts, {len(errors)} failure{'' if len(errors) == 1 else 's'}. "
          + " · ".join(f"{k} {v}" for k, v in sorted(counts.items())))
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
