#!/usr/bin/env python3
"""Move text between files word for word, with its links rebased, Project Harness standard 0.2.

    python move_text.py --map map.tsv [--root DIR]            show what would move, and check the map
    python move_text.py --map map.tsv [--root DIR] --apply    write the new files

The map is the table the owner approves in step 4 of references/migration.md: what was approved is
what is executed. One row per block, tab-separated, or as the rows of a markdown table:

    from_file    lines      to_file                     heading or reason
    CLAUDE.md    1-40       AGENTS.md                   # Project: entry point
    CLAUDE.md    41-120     memory/decisions/pricing.md # Decisions on pricing
    CLAUDE.md    121-122    -                           the old heading of that section, replaced

"lines" is "12-40" or "12". A to_file of "-" carries nothing, on purpose; its reason is required. The
heading, if any, is written once at the top of a new file. Lines starting with # are comments; a first
row whose first cell is "from" or "from_file" is the header.

Three checks, before anything is written:
  1. every line of every source in the map has exactly one place: no gap, no line taken twice;
  2. every relative link and @import is rebased so that, from the new folder, it points to the same file
     (web links, #anchors, absolute and home paths, and links inside code are left alone);
  3. the text written, with the link targets taken out, is the source text byte for byte, line endings included.
It then reports how many links resolved before and after the move.

The sources are only read: freeze them first (freeze.py) and replace or archive them yourself. A target
file that exists, or that is also a source, stops the run. Exit code 0; 1 when a check fails or a target
exists; 2 when the map is empty or unreadable. Standard library only.
"""

from __future__ import annotations

import argparse
import os
import posixpath
import re
import sys
from collections import OrderedDict
from pathlib import Path

LINK = re.compile(r"(\]\()(<[^>]+>|[^)\s]+)(\))")
REFERENCE = re.compile(r"^(\s{0,3}\[[^\]]+\]:\s*)(\S+)")
IMPORT = re.compile(r"^(@)(\S+)(\s*)$")
INLINE_CODE = re.compile(r"(`+)(?!`).+?(?<!`)\1(?!`)")
FIXED = re.compile(r"^([a-z][a-z0-9+.-]*:|#|/|~|\\|[A-Za-z]:)", re.I)

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass


def read_map(path: Path) -> list[tuple[str, int, int, str, str, int]]:
    rows = []
    for number, raw in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("|"):
            if re.fullmatch(r"\|[\s:|-]+\|?", line):
                continue
            cells = [c.strip().strip("`") for c in line.strip("|").split("|")]
        else:
            cells = [c.strip() for c in raw.split("\t")]
        if cells[0].lower() in ("from", "from_file", "old place", "source"):
            continue
        if len(cells) < 3:
            raise ValueError(f"map line {number}: needs from_file, lines and to_file")
        found = re.fullmatch(r"(\d+)(?:\s*[-–]\s*(\d+))?", cells[1])
        if not found:
            raise ValueError(f'map line {number}: "{cells[1]}" is not a line range such as 12-40')
        start, end = int(found.group(1)), int(found.group(2) or found.group(1))
        if end < start:
            raise ValueError(f"map line {number}: the range {cells[1]} runs backwards")
        note = cells[3] if len(cells) > 3 else ""
        if cells[2] == "-" and not note:
            raise ValueError(f"map line {number}: a block that is carried nowhere needs its reason")
        rows.append((cells[0], start, end, cells[2], note, number))
    return rows


def rebase_target(target: str, src_dir: str, dest_dir: str) -> str:
    bracketed = target.startswith("<") and target.endswith(">")
    bare = target[1:-1] if bracketed else target
    if FIXED.match(bare) or "{" in bare:
        return target
    path, hash_, anchor = bare.partition("#")
    if not path:
        return target
    full = posixpath.normpath(posixpath.join("/R", src_dir, path))
    new = posixpath.relpath(full, posixpath.join("/R", dest_dir) if dest_dir else "/R")
    new = new + hash_ + anchor
    return f"<{new}>" if bracketed else new


def outside_code(line: str, fix) -> str:
    """Apply fix to the parts of the line that are not inline code."""
    out, last = [], 0
    for m in INLINE_CODE.finditer(line):
        out.append(fix(line[last:m.start()]))
        out.append(m.group(0))
        last = m.end()
    out.append(fix(line[last:]))
    return "".join(out)


def rebase_lines(lines: list[str], src_dir: str, dest_dir: str, fence_state: list) -> tuple[list[str], list[tuple[str, str]]]:
    """Rebase the links of lines; returns the new lines and (old target, new target) pairs."""
    pairs = []
    out = []
    for line in lines:
        s = line.lstrip()
        if s.startswith("```") or s.startswith("~~~"):
            mark = s[:3]
            fence_state[0] = None if fence_state[0] == mark else (fence_state[0] or mark)
            out.append(line)
            continue
        if fence_state[0]:
            out.append(line)
            continue

        def fix(part: str) -> str:
            def one(m):
                new = rebase_target(m.group(2), src_dir, dest_dir)
                pairs.append((m.group(2), new))
                return m.group(1) + new + m.group(3)
            part = LINK.sub(one, part)
            ref = REFERENCE.match(part)
            if ref:
                new = rebase_target(ref.group(2), src_dir, dest_dir)
                pairs.append((ref.group(2), new))
                part = ref.group(1) + new + part[ref.end():]
            return part

        body, ending = (line[:-2], "\r\n") if line.endswith("\r\n") else ((line[:-1], "\n") if line.endswith("\n") else (line, ""))
        imp = IMPORT.match(body)
        if imp:
            new = rebase_target(imp.group(2), src_dir, dest_dir)
            pairs.append((imp.group(2), new))
            out.append("@" + new + imp.group(3) + ending)
        else:
            out.append(outside_code(body, fix) + ending)
    return out, pairs


def strip_targets(text: str) -> str:
    text = LINK.sub(r"\1\3", text)
    text = re.sub(r"(?m)^(\s{0,3}\[[^\]]+\]:\s*)\S+", r"\1", text)
    return re.sub(r"(?m)^@\S+", "@", text)


def resolves(root: Path, folder: str, target: str) -> bool:
    bare = target[1:-1] if target.startswith("<") else target
    path = bare.split("#")[0]
    return Path(os.path.normpath(root / folder / path)).exists() if path else True


def main() -> int:
    parser = argparse.ArgumentParser(description="Move text word for word, with its links rebased.")
    parser.add_argument("--map", type=Path, required=True)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--apply", action="store_true", help="write the new files")
    args = parser.parse_args()
    root = args.root.absolute()

    try:
        rows = read_map(args.map)
    except (OSError, ValueError) as error:
        print(f"The map cannot be used: {error}. Nothing was written.")
        return 2
    if not rows:
        print("The map has no row. Nothing was written (E5).")
        return 2

    sources: dict[str, list[str]] = {}
    problems = []
    for src, *_ in rows:
        if src not in sources:
            path = root / src
            if not path.is_file():
                print(f"{src} is not in {root}. Nothing was written.")
                return 1
            sources[src] = path.read_bytes().decode("utf-8").splitlines(keepends=True)

    placed: dict[str, dict[int, str]] = {src: {} for src in sources}
    for src, start, end, dest, _, number in rows:
        size_ = len(sources[src])
        if end > size_:
            problems.append(f"map line {number}: {src} has {size_} lines, the range ends at {end}")
            continue
        for i in range(start, end + 1):
            if i in placed[src]:
                problems.append(f"{src} line {i} is taken twice: to {placed[src][i]} and to {dest} (map line {number})")
                break
            placed[src][i] = dest
    for src, lines in sources.items():
        gaps = [i for i in range(1, len(lines) + 1) if i not in placed[src]]
        if gaps:
            problems.append(f"{src}: {len(gaps)} lines have no place, the first at line {gaps[0]}")

    targets: "OrderedDict[str, list[str]]" = OrderedDict()
    headings: dict[str, str] = {}
    before = after = moved_links = 0
    fences: dict[tuple[str, str], list] = {}
    for src, start, end, dest, note, _ in rows:
        if dest == "-" or end > len(sources[src]):
            continue
        if dest in sources:
            problems.append(f"{dest} is a source and a target: write to a new file, then replace the old one")
        if (root / dest).exists():
            problems.append(f"{dest} exists already")
        if dest not in targets:
            targets[dest] = []
            if note:
                headings[dest] = note if note.startswith("#") else f"# {note}"
        block = sources[src][start - 1:end]
        src_dir, dest_dir = posixpath.dirname(src), posixpath.dirname(dest)
        new, pairs = rebase_lines(block, src_dir, dest_dir, fences.setdefault((src, dest), [None]))
        for old_target, new_target in pairs:
            if old_target == new_target:
                continue
            moved_links += 1
            if resolves(root, src_dir, old_target):
                before += 1
                after += resolves(root, dest_dir, new_target)
        if strip_targets("".join(new)) != strip_targets("".join(block)):
            problems.append(f"{src} {start}-{end}: the text changed beyond the link targets")
        if targets[dest] and not targets[dest][-1].endswith("\n"):
            targets[dest][-1] += "\n"
        targets[dest] += new

    total = sum(len(lines) for lines in sources.values())
    covered = sum(len(p) for p in placed.values())
    print(f"{'from':<28} {'lines':>11}   to")
    for src, start, end, dest, note, _ in rows:
        kb = len("".join(sources[src][start - 1:end]).encode("utf-8")) / 1024
        where = dest if dest != "-" else f"(not carried: {note})"
        print(f"{src:<28} {f'{start}-{end}':>11}   {where}  {kb:.1f} KB")
    print(f"\n{covered} of {total} source lines have a place; {moved_links} links rebased, "
          f"{after} of {before} that resolved before resolve after the move.")
    if before != after:
        problems.append(f"{before - after} links that resolved before would not resolve after the move")
    if problems:
        print("\nNothing was written:")
        for problem in problems[:40]:
            print(f"  FAIL  {problem}")
        return 1
    if not args.apply:
        print("Every line has one place and the text is the same. Run again with --apply to write.")
        return 0
    for dest, lines in targets.items():
        path = root / dest
        path.parent.mkdir(parents=True, exist_ok=True)
        head = (headings[dest] + "\n\n") if dest in headings else ""
        path.write_bytes((head + "".join(lines)).encode("utf-8"))
        print(f"  +  {dest}")
    print("The sources were not changed: replace or archive them, then run check.py (references/migration.md).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
