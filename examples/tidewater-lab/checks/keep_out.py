#!/usr/bin/env python3
"""Keep-out check, Project Harness standard 0.1. Read-only: it never changes a file.

    python keep_out.py FILE_OR_FOLDER [...]              check against the project's keep-out list
    python keep_out.py --list OTHER.txt FILE_OR_FOLDER   check against another list (for tests)

Fails when a text contains a phrase from the keep-out list: names, opinions about partners, embargoed
items and internal working names that must never leave the project. Run it on every text and email
before it leaves (STANDARD.md, rule F3).

The list is the file named by "keep_out_list" in harness.json (default checks/keep-out.txt).
List format: one phrase per line; lines starting with # are comments.
- Letter case is ignored and only whole words match, so "Ana" does not match "Banana".
- A phrase of several words matches across line breaks and punctuation.
- A word ending in * matches every word that starts with it: "Petrov*" matches Petrov, Petrova, Petrovi.
  Languages that change word endings need * or each form listed.
A script cannot catch a synonym or a paraphrase: that stays with the reviewer.

Files: .md, .txt, .html, .htm and .docx (body, footnotes, endnotes, comments, headers, footers).
In a folder the task and verdict files are skipped, because they are internal by design; a file
named on the command line is always checked.

Exit code: 1 a phrase was found; 2 the list is missing or empty, or a file could not be checked
(nothing was checked is never a pass, rule E5); 0 otherwise.

The idea and the list format come from icm-architect (assets/templates/keep-out.txt, scripts/quotes.py;
https://github.com/RinDig/icm-architect, MIT License, Copyright (c) 2026 Jake Van Clief).
The code is new. Standard library only.
"""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
import zipfile
from pathlib import Path

SUFFIXES = {".md", ".txt", ".html", ".htm", ".docx"}
WORD = re.compile(r"\w+")
DOCX_PART = re.compile(r"word/(document|footnotes|endnotes|comments|header\d*|footer\d*)\.xml")
DOCX_TEXT = re.compile(r"<w:t(?:\s[^>]*)?>([^<]*)</w:t>")

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass


def project(start: Path) -> tuple[Path, dict]:
    """The nearest folder with harness.json, from start upwards, and its settings."""
    for folder in (start, *start.parents):
        if (folder / "harness.json").is_file():
            return folder, json.loads((folder / "harness.json").read_text(encoding="utf-8-sig"))
    return start, {}


def load_list(path: Path) -> list[tuple[str, list[str]]]:
    """Every phrase in the list as (the line as written, its words in lower case, * kept)."""
    phrases = []
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            words = re.findall(r"\w+\*?", line.casefold())
            if words:
                phrases.append((line, words))
    return phrases


def files(targets: list[str], internal: set[str]) -> list[Path]:
    out = []
    for target in targets:
        path = Path(target)
        if path.is_dir():
            out += sorted(f for f in path.rglob("*") if f.is_file() and f.suffix.lower() in SUFFIXES
                          and f.name not in internal and not f.name.startswith("~$"))
        else:
            out.append(path)
    return out


def units(path: Path) -> list[tuple[str, str]]:
    """The text of a file as (part, text): one pair for a text file, one per part of a .docx."""
    if path.suffix.lower() != ".docx":
        return [("", path.read_text(encoding="utf-8-sig", errors="replace"))]
    out = []
    with zipfile.ZipFile(path) as z:
        for name in sorted(z.namelist()):
            if DOCX_PART.fullmatch(name):
                xml = z.read(name).decode("utf-8", errors="replace")
                paragraphs = ["".join(DOCX_TEXT.findall(p)) for p in xml.split("</w:p>")]
                out.append((name, html.unescape("\n".join(paragraphs))))
    return out


def same(word: str, pattern: str) -> bool:
    return word.startswith(pattern[:-1]) if pattern.endswith("*") else word == pattern


def hits(text: str, phrases: list[tuple[str, list[str]]]) -> list[tuple[int, str]]:
    """(line number, phrase) for every place where a phrase occurs."""
    tokens = []
    for number, line in enumerate(text.replace("­", "").splitlines(), 1):
        tokens += [(word.casefold(), number) for word in WORD.findall(line)]
    found = []
    for shown, words in phrases:
        for i in range(len(tokens) - len(words) + 1):
            if all(same(tokens[i + j][0], word) for j, word in enumerate(words)):
                found.append((tokens[i][1], shown))
    return sorted(found)


def main() -> int:
    root, config = project(Path.cwd())
    default = root / config.get("keep_out_list", "checks/keep-out.txt")
    parser = argparse.ArgumentParser(description="Keep-out check. Read-only.")
    parser.add_argument("targets", nargs="+", metavar="FILE_OR_FOLDER")
    parser.add_argument("--list", type=Path, default=default, help=f"keep-out list (default: {default})")
    args = parser.parse_args()

    if not args.list.is_file():
        print(f"No keep-out list at {args.list}: nothing was checked.")
        return 2
    phrases = load_list(args.list)
    if not phrases:
        print(f"The keep-out list {args.list} has no phrases yet: nothing was checked.")
        return 2

    internal = {config.get("task_file", "task.md"), config.get("verdict_file", "verdict.md")}
    checked, found, not_checked = 0, 0, []
    for path in files(args.targets, internal):
        if path.suffix.lower() not in SUFFIXES:
            not_checked.append(f"{path}: not a .md, .txt, .html or .docx file")
            continue
        try:
            parts = units(path)
        except (OSError, zipfile.BadZipFile) as error:
            not_checked.append(f"{path}: {error}")
            continue
        checked += 1
        for part, text in parts:
            for number, shown in hits(text, phrases):
                found += 1
                print(f"  HIT  {path} ({part}, paragraph {number}): {shown}" if part else f"  HIT  {path}:{number}: {shown}")
    for item in not_checked:
        print(f"  NOT CHECKED  {item}")
    print(f"Keep-out: {checked} files checked against {len(phrases)} phrases, {found} hits"
          + (f", {len(not_checked)} not checked" if not_checked else ""))
    return 1 if found else 2 if not_checked or not checked else 0


if __name__ == "__main__":
    sys.exit(main())
