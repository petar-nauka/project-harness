#!/usr/bin/env python3
"""Move the older months of a log to the archive, word for word, Project Harness standard 0.2.

    python rotate_log.py LOG.md --keep-from 2026-11-25 [--to _archive] [--apply] [--carried]
    python rotate_log.py LOG.md --keep-kb 40           [--to _archive] [--apply] [--carried]

Rule B3: past its budget, the older months of the log move to the archive, word for word, after their
open items are carried over. The log is split at its dated headings (## 2026-11-25, ### 25.11.2026,
## 2026-08-14/15, ## 25.11 morning: a heading without a year takes the year of the heading before it).
Everything from the kept date on stays; each older month goes to <to>/<log name>-YYYY-MM.md, and one
line at the top of the log names those files.

Before anything is written:
  - the months, put back together, must give the old log byte for byte, once link targets are set
    aside (links are rebased so that they still work from the archive folder);
  - open items in the months that leave ("- [ ]", the signs of carry_open.py) are listed. Carry them over
    with carry_open.py first; with open items, --apply needs --carried to say that this was done;
  - an archive file that exists already stops the run.

Without --apply nothing is written. Exit code 0; 1 when a check fails; 2 when there is nothing to
move. Standard library only.
"""

from __future__ import annotations

import argparse
import datetime
import posixpath
import re
import sys
from collections import OrderedDict
from pathlib import Path

ISO = re.compile(r"\b(20\d\d)-(\d\d)-(\d\d)\b")
DOT = re.compile(r"\b(\d{1,2})\.(\d{1,2})(?:\.(20\d\d))?\b")
HEADING = re.compile(r"^#{1,6}\s")
OPEN = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+\[ \]|[⬜\U0001f504⏸]")
LINK = re.compile(r"(\]\()([^)\s]+)(\))")
FIXED = re.compile(r"^([a-z][a-z0-9+.-]*:|#|/|~|[A-Za-z]:)", re.I)

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass


def heading_date(line: str, year: int | None) -> datetime.date | None:
    if not HEADING.match(line):
        return None
    m = ISO.search(line)
    if m:
        try:
            return datetime.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
        except ValueError:
            return None
    m = DOT.search(line)
    if m and (m.group(3) or year):
        try:
            return datetime.date(int(m.group(3) or year), int(m.group(2)), int(m.group(1)))
        except ValueError:
            return None
    return None


def rebase(text: str, dest_dir: str) -> str:
    def fix(m):
        target = m.group(2)
        if FIXED.match(target) or "{" in target:
            return m.group(0)
        path, hash_, anchor = target.partition("#")
        if not path:
            return m.group(0)
        new = posixpath.relpath(posixpath.normpath(posixpath.join("/R", path)), posixpath.join("/R", dest_dir))
        return m.group(1) + new + hash_ + anchor + m.group(3)
    return LINK.sub(fix, text)


def strip(text: str) -> str:
    return LINK.sub(r"\1\3", text)


def main() -> int:
    parser = argparse.ArgumentParser(description="Move the older months of a log to the archive, word for word.")
    parser.add_argument("log", type=Path)
    keep = parser.add_mutually_exclusive_group(required=True)
    keep.add_argument("--keep-from", help="the first date that stays, 2026-11-25")
    keep.add_argument("--keep-kb", type=float, help="keep the newest entries up to this size")
    parser.add_argument("--to", default="_archive", help="the archive folder, relative to the log's folder")
    parser.add_argument("--apply", action="store_true", help="write the files")
    parser.add_argument("--carried", action="store_true", help="the open items of the months that leave were carried over")
    args = parser.parse_args()

    if not args.log.is_file():
        print(f"{args.log} does not exist. Nothing was written.")
        return 2
    lines = args.log.read_bytes().decode("utf-8").splitlines(keepends=True)
    dates: list[tuple[int, datetime.date]] = []
    year = None
    for i, line in enumerate(lines):
        when = heading_date(line, year)
        if when:
            dates.append((i, when))
            year = when.year
    if not dates:
        print(f"{args.log} has no dated heading. Nothing was moved (E5).")
        return 2
    first = dates[0][0]

    if args.keep_from:
        try:
            keep_from = datetime.date.fromisoformat(args.keep_from)
        except ValueError:
            print(f'"{args.keep_from}" is not a date such as 2026-11-25. Nothing was written.')
            return 2
        cut = next((i for i, when in dates if when >= keep_from), len(lines))
    else:
        limit = args.keep_kb * 1024
        cut = len(lines)
        for i, _ in reversed(dates):
            if len("".join(lines[i:]).encode("utf-8")) > limit:
                break
            cut = i
    if cut <= first:
        print("Every dated entry stays. Nothing was moved.")
        return 2

    months: "OrderedDict[str, list[str]]" = OrderedDict()
    current, problems, open_items = None, [], OrderedDict()
    starts = dict(dates)
    for i in range(first, cut):
        if i in starts:
            key = starts[i].strftime("%Y-%m")
            if current and key < current:
                problems.append(f"line {i + 1}: {key} comes after {current}. Put the entries in order by hand first")
            current = key
        months.setdefault(current, []).append(lines[i])
        if OPEN.search(lines[i]):
            open_items.setdefault(current, []).append(f"{i + 1}: {lines[i].strip()[:100]}")

    rebuilt = lines[:first] + [line for chunk in months.values() for line in chunk] + lines[cut:]
    if rebuilt != lines:
        problems.append("the months do not put the log back together")

    base = args.log.parent
    stem = args.log.stem.lower()
    dest_dir = Path(args.to)
    files = OrderedDict()
    for key, chunk in months.items():
        name = (dest_dir / f"{stem}-{key}.md").as_posix()
        if (base / name).exists():
            problems.append(f"{name} exists already")
        body = "".join(chunk)
        moved = rebase(body, dest_dir.as_posix())
        if strip(moved) != strip(body):
            problems.append(f"{name}: the text changed beyond the link targets")
        header = (f"# {args.log.name}, {key} (archive)\n\n> Moved word for word from {args.log.name} on "
                  f"{datetime.date.today().isoformat()}; the links point to the same files from this folder.\n\n")
        files[name] = header + moved

    links = " · ".join(f"[{key}]({name})" for key, name in zip(months, files))
    since = starts[cut].isoformat() if cut in starts else "the last entry"
    note = f"> The entries before {since} are in the archive, word for word: {links}.\n\n"
    new_log = "".join(lines[:first]) + note + "".join(lines[cut:])

    moved_kb = sum(len("".join(c).encode("utf-8")) for c in months.values()) / 1024
    print(f"{args.log.name}: {len(lines)} lines; {cut - first} lines ({moved_kb:.0f} KB) in {len(months)} months leave, "
          f"{len(lines) - cut} stay.")
    for key, chunk in months.items():
        print(f"  {key}  {len(chunk):>6} lines  -> {(dest_dir / f'{stem}-{key}.md').as_posix()}")
    if open_items:
        count = sum(len(v) for v in open_items.values())
        print(f"\n{count} open items in the months that leave. Carry them over first (carry_open.py):")
        for key, items in open_items.items():
            for item in items[:5]:
                print(f"  {key}  line {item}")
            if len(items) > 5:
                print(f"  {key}  ... and {len(items) - 5} more")
        if args.apply and not args.carried:
            problems.append("open items in the months that leave: carry them over, then run with --carried")
    if problems:
        print("\nNothing was written:")
        for problem in problems:
            print(f"  FAIL  {problem}")
        return 1
    print("The months put the log back together byte for byte.")
    if not args.apply:
        print("Run again with --apply to write.")
        return 0
    for name, text in files.items():
        path = base / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text.encode("utf-8"))
        print(f"  +  {name}")
    args.log.write_bytes(new_log.encode("utf-8"))
    print(f"  ~  {args.log.name}: {len(new_log.encode('utf-8')) / 1024:.0f} KB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
