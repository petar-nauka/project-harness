#!/usr/bin/env python3
"""Start a project from the templates, Project Harness standard 0.4.

    python init.py DEST --level 1|2|3 [--project "Name"] [--owner "Name"] [--gemini] [--names FILE.json]
                    [--add verify reviewer tools principles upkeep]

Copies the templates for the chosen level into DEST, fills in the project name, owner and date,
and copies the check scripts into the checks folder. It writes only files that do not exist yet
and lists the ones it skipped, so it is safe to run on a folder that already has content, and
to run again with a higher level when a project grows.

  level 1  one entry file, a pointer, "now", a log, decisions, the check, and a session-start hook
           that runs the check and the trend
  level 2  adds a plan, a task list, a knowledge router with templates, guides, folder contracts
  level 3  adds Step 0 and modes, lessons and reviews, task folders with contract and verdict,
           an inbox, a keep-out list, a skills catalogue and the walk test

--add writes optional files, at any level; without it none of them is written:
  verify      how an agent looks at its own result before it reports, and a pointer skill for Claude Code
  reviewer    an agent of Claude Code that applies the rubric to a draft it did not write
  tools       which tools this project relies on, and what to do when one is missing
  principles  what the project is always, what it protects and what it does not worry about
  upkeep      the monthly run that looks for what can be removed (rule G3), with the prompt to store
On a project that exists already, run it with the project's own level: it adds the files and prints the rows
for the routers.

--names FILE.json renames folders and files, for a team that works in another language:
{"knowledge": "znaniya", "lessons.md": "uroci.md", ...}. The names are replaced in the paths and
inside the copied files. A key named "_comment" is ignored. See references/naming.md.
--names claude-classic (or another name of a file scripts/names-*.json) takes a set that comes with
the scripts. claude-classic keeps the names many Claude Code users already have: CLAUDE.md as the
entry file, NEXT_STEPS.md for what is open, PROGRESS.md for the log. Then CLAUDE.md is the entry file
and no pointer is written, and harness.json records the choice as an exception to rule A1, with a date
for its review.
Standard library only.
"""

from __future__ import annotations

import argparse
import datetime
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TEMPLATES = HERE.parent / "templates"

LEVELS = {
    1: ["AGENTS.md", "CLAUDE.md", "NOW.md", "LOG.md", "harness.json", ".gitignore", ".env.example",
        ".gitattributes", "memory/decisions.md", ".claude/settings.json", ".claude/settings.local.json"],
    2: ["PLAN.md", "TASKS.md", "memory/README.md",
        "knowledge/README.md", "knowledge/traps.md", "knowledge/_templates/core.md",
        "knowledge/_templates/section.md", "knowledge/sources/README.md",
        "guides/README.md", "guides/harness-work.md", "checks/README.md"],
    3: ["memory/lessons.md", "memory/reviews/README.md", "guides/channels.md",
        "checks/rubric.md", "checks/walk-test.md", "checks/keep-out.example.txt",
        "work/README.md", "work/_templates/task.md", "work/_templates/verdict.md",
        "inbox/README.md", "skills/README.md"],
}
SCRIPTS = {1: ["check.py", "trend.py"], 2: [], 3: ["keep_out.py", "new_task.py"]}
CONTRACT_DIRS = {1: [], 2: ["knowledge", "guides", "checks", "memory"], 3: ["work", "inbox", "skills"]}
OPTIONS = {  # the files of --add; their templates are in templates/optional/, except the rubric of level 3
    "verify": ["checks/verify.md", ".claude/skills/verify/SKILL.md"],
    "reviewer": ["checks/rubric.md", ".claude/agents/reviewer.md"],
    "tools": ["guides/tools.md"],
    "principles": ["guides/principles.md"],
    "upkeep": ["guides/upkeep.md"],
}
ROUTERS = ("checks/README.md", "guides/README.md")  # where the rows of the optional files stand
SOURCE_NAME = {".gitignore": "gitignore.txt",  # a real .gitignore inside templates/ would hide templates from git
               ".gitattributes": "gitattributes.txt",
               ".claude/settings.local.json": "settings-local.json"}  # many people ignore this name in every repository
POINTER_ROW = "| `CLAUDE.md` | A pointer that loads this file for Claude Code"  # the folder map row of the pointer
A1_REVIEW_DAYS = 90
PATHLIKE = re.compile(r"(?<![\w/.-])((?:[\w.-]+/)+[\w.-]*|[\w-]+\.(?:md|txt|json))(?![\w-])")


def strip_levels(text: str, level: int) -> str:
    """Drop the blocks marked for a higher level and remove the markers of the ones that stay."""
    for mark in (2, 3):
        keep = (lambda m: m.group(1)) if level >= mark else ""
        inline = re.compile(rf"<!-- L{mark} -->([^\n]+?)<!-- /L{mark} -->")  # a marked phrase inside one line
        text = inline.sub(keep, text)
        block = re.compile(rf"^[ \t]*<!-- L{mark} -->\n(.*?)^[ \t]*<!-- /L{mark} -->\n", re.S | re.M)
        text = block.sub(keep, text)
    return text


def strip_options(text: str, added: list[str]) -> str:
    """Keep the rows of the optional files that were asked for, and drop the others with their markers."""
    for option in OPTIONS:
        block = re.compile(rf"^<!-- \+{option} -->\n(.*?)^<!-- /\+{option} -->\n", re.S | re.M)
        text = block.sub((lambda m: m.group(1)) if option in added else "", text)
    return text


def option_rows(router: str, option: str) -> str:
    """The rows that a router gets for one optional file."""
    found = re.search(rf"^<!-- \+{option} -->\n(.*?)^<!-- /\+{option} -->\n",
                      (TEMPLATES / router).read_text(encoding="utf-8-sig"), re.S | re.M)
    return found.group(1) if found else ""


def rename(path: str, names: dict[str, str]) -> str:
    if path.startswith(".claude/"):  # the names in this folder belong to Claude Code
        return path
    return "/".join(names.get(part, part) for part in path.split("/"))


def rename_in_text(text: str, names: dict[str, str]) -> str:
    if not names:
        return text
    return PATHLIKE.sub(lambda m: rename(m.group(1), names), text)


def rename_in_json(value, names: dict[str, str]):
    if isinstance(value, str):
        return rename(value, names)
    if isinstance(value, list):
        return [rename_in_json(item, names) for item in value]
    if isinstance(value, dict):
        return {key: rename_in_json(item, names) for key, item in value.items()}
    return value


def main() -> int:
    parser = argparse.ArgumentParser(description="Start a project from the Project Harness templates.")
    parser.add_argument("dest", type=Path)
    parser.add_argument("--level", type=int, choices=(1, 2, 3), required=True)
    parser.add_argument("--project", default="{{PROJECT}}", help="project name")
    parser.add_argument("--owner", default="{{OWNER}}", help="the person who approves")
    parser.add_argument("--gemini", action="store_true", help="add a GEMINI.md pointer")
    parser.add_argument("--names", help="JSON file that maps the default names to yours, or the name of a set in "
                                         "scripts/names-*.json, such as claude-classic")
    parser.add_argument("--add", nargs="+", choices=sorted(OPTIONS), default=[], metavar="NAME",
                        help="optional files: " + ", ".join(OPTIONS))
    args = parser.parse_args()

    if args.dest.exists() and not args.dest.is_dir():
        print(f"{args.dest} is a file, not a folder. Give the folder where the project lives, or a new one. Nothing was written.")
        return 2
    names_file = Path(args.names) if args.names else None
    if names_file and not names_file.is_file() and (HERE / f"names-{args.names}.json").is_file():
        names_file = HERE / f"names-{args.names}.json"
    try:
        names = json.loads(names_file.read_text(encoding="utf-8-sig")) if names_file else {}
    except (OSError, ValueError) as error:
        print(f"The naming file {args.names} cannot be read: {error}. Nothing was written.")
        return 2
    names.pop("_comment", None)
    wanted = [name for level in range(1, args.level + 1) for name in LEVELS[level]]
    wanted += [name for option in args.add for name in OPTIONS[option] if name not in wanted]
    if args.gemini:
        wanted.append("GEMINI.md")
    claude_entry = rename("AGENTS.md", names) == "CLAUDE.md"  # the entry file is CLAUDE.md: no pointer beside it
    if claude_entry:
        wanted.remove("CLAUDE.md")
    today = datetime.date.today()
    scripts = [name for level in range(1, args.level + 1) for name in SCRIPTS[level]]
    fill = {"{{PROJECT}}": args.project, "{{OWNER}}": args.owner,
            "{{DATE}}": today.isoformat(), "{{LEVEL}}": str(args.level)}

    written, skipped = [], []

    def put(target: str, text: str) -> None:
        path = args.dest / rename(target, names)
        if path.exists():
            skipped.append(path.relative_to(args.dest).as_posix())
            return
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")
        written.append(path.relative_to(args.dest).as_posix())

    for name in wanted:
        source = TEMPLATES / SOURCE_NAME.get(name, name)
        if not source.is_file():  # without the dot, so that Claude Code does not load the templates while someone works on them
            source = TEMPLATES / "optional" / name.replace(".claude/", "claude/")
        if not source.is_file():
            sys.exit(f"Template missing: {source}")
        text = source.read_text(encoding="utf-8-sig")
        if name == "harness.json":
            config = json.loads(text)
            config["level"] = args.level
            config["pointers"] = ["CLAUDE.md", "GEMINI.md"] if args.gemini else ["CLAUDE.md"]
            if claude_entry:
                config["pointers"].remove("CLAUDE.md")
                config["exceptions"].append({
                    "file": "AGENTS.md", "rule": "A1",
                    "reason": "Only Claude Code reads the rules here, and the names follow the owner's global "
                              "instruction file (init.py --names)",
                    "date": today.isoformat(),
                    "review_by": (today + datetime.timedelta(days=A1_REVIEW_DAYS)).isoformat()})
            config["contract_dirs"] = [d for level in range(1, args.level + 1) for d in CONTRACT_DIRS[level]]
            if args.level < 3:
                for key in ("work_dirs", "task_file", "verdict_file", "task_templates", "keep_out_list", "internal_dirs"):
                    config.pop(key, None)
            text = json.dumps(rename_in_json(config, names), indent=2, ensure_ascii=False) + "\n"
        else:
            text = strip_options(strip_levels(text, args.level), args.add)
            if claude_entry:
                text = "".join(line for line in text.splitlines(keepends=True) if not line.startswith(POINTER_ROW))
            for key, value in fill.items():
                text = text.replace(key, value)
            text = rename_in_text(text, names)
        put(name, text)
    for name in scripts:
        put(f"checks/{name}", (HERE / name).read_text(encoding="utf-8"))

    print(f"Level {args.level} in {args.dest}: {len(written)} files written, {len(skipped)} skipped because they exist.")
    for name in written:
        print(f"  +  {name}")
    for name in skipped:
        print(f"  =  {name} (kept as it was)")
    if "CLAUDE.md" in skipped and "AGENTS.md" in written:
        print("\nCLAUDE.md was here already and was kept. With both files present Claude Code reads only CLAUDE.md, so the new "
              "AGENTS.md is not loaded yet. Copy the old file to _archive/ with today's date, then replace it with the two lines of "
              "templates/CLAUDE.md. What to do with its content: references/migration.md.")
    if "harness.json" in skipped:
        dirs = ", ".join(f'"{rename(d, names)}"' for level in range(1, args.level + 1) for d in CONTRACT_DIRS[level])
        print(f'\nharness.json was kept as it was. Set "level" to {args.level} in it and make "contract_dirs" [{dirs}]; '
              f'at level 3 also add "work_dirs", "task_file", "verdict_file", "task_templates" and "keep_out_list" '
              f'as in templates/harness.json.')
    rows, unnamed = [], []
    for option in args.add:
        for router in ROUTERS:
            if option_rows(router, option) and rename(router, names) not in written:
                if (args.dest / rename(router, names)).is_file():
                    rows.append((rename(router, names), rename_in_text(option_rows(router, option), names).strip()))
                else:
                    unnamed += [rename(target, names) for target in OPTIONS[option] if not target.startswith(".claude/")]
    if rows:
        print("\nNobody finds a file that no router names. Add these rows by hand:")
        for router, text in rows:
            print(f"  in {router}:\n    {text}")
    if unnamed:
        print(f"\nThis level has no router yet, so name the new files in the folder map of "
              f"{rename('AGENTS.md', names)}: {', '.join(unnamed)}")
    checks = rename("checks/check.py", names)
    print("\nNext:\n"
          "  1. Fill in the first paragraph, the folder map and the hard rules of AGENTS.md. Delete what does not apply.\n"
          f"  2. From the project folder run: python {checks}\n"
          "  3. Open a new session and ask the agent what this project is and what it must not do. "
          "If the answer is wrong, fix the files, not the prompt.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
