#!/usr/bin/env python3
"""Start a task folder from the templates, Project Harness standard 0.1.

    python new_task.py "open day news" [--project saltmarsh] [--dir work]

Creates <dir>/YYYY-MM-DD[-project]-open-day-news/ with a copy of the contract and the verdict
templates (rules E2 and G1 of STANDARD.md), and prints the path. It never overwrites a folder.

The work folder, the template folder and the file names come from harness.json:
"work_dirs" (the first one is the default), "task_templates", "task_file" and "verdict_file".
Folder names use lower-case Latin letters, digits and hyphens, so they work in every tool
and operating system. Standard library only.
"""

from __future__ import annotations

import argparse
import datetime
import json
import re
import sys
from pathlib import Path


def project(start: Path) -> tuple[Path, dict]:
    for folder in (start, *start.parents):
        if (folder / "harness.json").is_file():
            return folder, json.loads((folder / "harness.json").read_text(encoding="utf-8-sig"))
    sys.exit("No harness.json found from here upwards. Run this inside a project that follows the standard.")


def slug(text: str) -> str:
    out = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    if not out:
        sys.exit(f'"{text}" has no Latin letters or digits. Give the name in Latin letters, for example "open-day-news".')
    return out


def main() -> int:
    root, config = project(Path.cwd())
    work_dirs = config.get("work_dirs", ["work"])
    parser = argparse.ArgumentParser(description="Start a task folder from the templates.")
    parser.add_argument("title", help="two to five words, Latin letters")
    parser.add_argument("--project", help="project slug, placed after the date")
    parser.add_argument("--dir", default=work_dirs[0], choices=work_dirs, help="work folder")
    args = parser.parse_args()

    today = datetime.date.today().isoformat()
    parts = [today, slug(args.project)] if args.project else [today]
    folder = root / args.dir / "-".join([*parts, slug(args.title)])
    if folder.exists():
        sys.exit(f"{folder} exists already. Nothing was changed.")

    templates = root / config.get("task_templates", f"{work_dirs[0]}/_templates")
    names = [config.get("task_file", "task.md"), config.get("verdict_file", "verdict.md")]
    missing = [name for name in names if not (templates / name).is_file()]
    if missing:
        sys.exit(f"Missing template(s) in {templates}: {', '.join(missing)}. Nothing was changed.")

    folder.mkdir(parents=True)
    for name in names:
        text = (templates / name).read_text(encoding="utf-8-sig")
        text = text.replace("{{DATE}}", today).replace("{{TITLE}}", args.title)
        (folder / name).write_text(text, encoding="utf-8", newline="\n")
    print(folder.relative_to(root).as_posix())
    print(f"Fill in {names[0]} before the work starts. The first line of {names[1]} is the status of the task.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
