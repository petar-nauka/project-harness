#!/usr/bin/env python3
"""Carry every open item of the old state files into one new BACKLOG.md, Project Harness standard 0.2.

    python carry_open.py --from NEXT_STEPS.md TASKS.md PROGRESS.md --to BACKLOG.md
                         [--frozen _archive/2026-12-08] [--markers "⬜,🔄,⏸,waiting,TODO"] [--root DIR]

When a migration finds more open items than NOW.md can hold, they are not sorted by eye: every line
marked open is carried over word for word, each with a link to its line in the frozen copy, and then
reviewed with evidence (references/migration.md, step 5; verify_quotes.py checks the evidence).

A line counts as open when it is an unticked checklist item ("- [ ]") or holds one of the markers.
A marker made of letters ("waiting", "чака", "TODO") must stand as a word; letter case does not matter.
Lines inside code blocks are left alone.

The sources are only read. The script writes one new file and refuses if it exists. Each item is
written as

    - [ ] [SOURCE:LINE](frozen/SOURCE.md#LLINE) the line, word for word

under the nearest heading of its source, and the counts per source are printed at the end. The heading
of the new file comes from templates/BACKLOG.md next to this folder. Exit code 0; 1 when the target
exists; 2 when nothing was found or a source is missing. Standard library only.
"""

from __future__ import annotations

import argparse
import datetime
import os
import re
import sys
from collections import OrderedDict
from pathlib import Path

HERE = Path(__file__).resolve().parent
TEMPLATE = HERE.parent / "templates" / "BACKLOG.md"
DEFAULT_MARKERS = "⬜,\U0001f504,⏸,waiting,TODO"
UNTICKED = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+\[ \]")

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass


def marker_pattern(markers: str) -> re.Pattern:
    parts = []
    for marker in (m.strip() for m in markers.split(",")):
        if not marker:
            continue
        if re.fullmatch(r"\w+", marker):
            parts.append(rf"(?<!\w){re.escape(marker)}(?!\w)")
        else:
            parts.append(re.escape(marker))
    return re.compile("|".join(parts), re.I) if parts else re.compile(r"(?!x)x")


def collect(lines: list[str], marker: re.Pattern) -> "OrderedDict[str, list[tuple[int, str]]]":
    groups: OrderedDict[str, list[tuple[int, str]]] = OrderedDict()
    heading, fence = "(before the first heading)", None
    for number, raw in enumerate(lines, 1):
        line = raw.rstrip("\r\n")
        s = line.lstrip()
        if s.startswith("```") or s.startswith("~~~"):
            mark = s[:3]
            fence = None if fence == mark else (fence or mark)
            continue
        if fence:
            continue
        is_heading = re.match(r"^#{1,6}\s", line)
        if is_heading:
            heading = line.lstrip("#").strip()
        if UNTICKED.match(line) or marker.search(line):
            text = f"(the heading) {line.strip()}" if is_heading else line.strip()
            groups.setdefault(heading, []).append((number, text))
    return groups


def main() -> int:
    parser = argparse.ArgumentParser(description="Carry every open item into one new BACKLOG.md.")
    parser.add_argument("--from", dest="sources", nargs="+", required=True, help="the old state files")
    parser.add_argument("--to", required=True, help="the new file, for example BACKLOG.md")
    parser.add_argument("--frozen", help="the folder with the frozen copies; links point to their lines")
    parser.add_argument("--markers", default=DEFAULT_MARKERS, help=f'comma-separated, default "{DEFAULT_MARKERS}"')
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="the project folder (default: here)")
    args = parser.parse_args()

    root = args.root.absolute()
    target = root / args.to
    if target.exists():
        print(f"{args.to} exists already. Nothing was written: review or archive it first.")
        return 1
    marker = marker_pattern(args.markers)
    stems = [Path(s).stem for s in args.sources]
    blocks, counts = [], []
    for source, stem in zip(args.sources, stems):
        path = root / source
        if not path.is_file():
            print(f"{source} is not in {root}. Nothing was written.")
            return 2
        lines = path.read_bytes().decode("utf-8-sig", "replace").splitlines()
        label = stem if stems.count(stem) == 1 else Path(source).as_posix()
        linked = Path(args.frozen) / source if args.frozen else Path(source)
        href = Path(os.path.relpath(root / linked, target.parent)).as_posix()
        groups = collect(lines, marker)
        found = sum(len(items) for items in groups.values())
        counts.append((source, found))
        if not found:
            continue
        out = [f"## From {source} ({found})\n"]
        for heading, items in groups.items():
            out.append(f"\n### {heading}\n\n")
            out += [f"- [ ] [{label}:{n}]({href}#L{n}) {text}\n" for n, text in items]
        blocks.append("".join(out))
    total = sum(n for _, n in counts)
    if not total:
        print("No line marked open in " + ", ".join(args.sources) + ". Nothing was written (E5).")
        return 2
    if not TEMPLATE.is_file():
        print(f"The template {TEMPLATE} is missing. Nothing was written.")
        return 2
    head = TEMPLATE.read_text(encoding="utf-8")
    fill = {
        "{{DATE}}": datetime.date.today().isoformat(),
        "{{TOTAL}}": str(total),
        "{{SOURCES}}": " · ".join(f"{name} {n}" for name, n in counts),
        "{{FROZEN}}": f"`{Path(args.frozen).as_posix()}/`" if args.frozen else "the source files, whose line numbers change once they are edited",
    }
    for key, value in fill.items():
        head = head.replace(key, value)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(head.rstrip("\n") + "\n\n" + "\n".join(blocks), encoding="utf-8", newline="\n")
    print(f"{args.to}: {total} items carried over, word for word.")
    for name, n in counts:
        print(f"  {n:>5}  {name}")
    if not args.frozen:
        print("No --frozen folder was given: the links point to the sources, whose line numbers change once they are edited.")
    print("Next: review each item with evidence, then check the evidence with verify_quotes.py (references/migration.md, step 5).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
