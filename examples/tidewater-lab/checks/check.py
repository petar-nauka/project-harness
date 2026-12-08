#!/usr/bin/env python3
"""Project Harness check, standard 0.1. Read-only: it never changes a file.

    python check.py                     all checks, from the project root or any folder below it
    python check.py --root DIR          check another folder
    python check.py --brief             only problems and the summary (for a session-start hook)
    python check.py --strict            warnings fail too
    python check.py --json              the same report as JSON
    python check.py --referrers PATH    which files mention PATH (run before moving or renaming it)

The project is described by harness.json in its root. A folder without harness.json is audited
with guessed names (AGENTS.md or CLAUDE.md, NOW.md or NEXT_STEPS.md, LOG.md or PROGRESS.md, ...;
letter case and the choice of -, _ or a space do not matter), so the script can measure a project
that has never heard of the standard.

What is checked, with the rule of STANDARD.md in brackets:
  entry      the entry file exists and is inside its budget of lines and KB; few dated statements (A1, A2, B6)
  pointers   tool files such as CLAUDE.md import the entry file and hold little else (A1)
  state      the "now" file and the log are inside their budgets; one of each (B2, B3)
  links      every relative markdown link and @import resolves; letter case matches the disk (A7).
             A file path in an inline code span (`docs/rules.md`, `docs/rules.md:42`) is looked for from its
             file's folder upwards; a missing one is a warning, since a mention is not always a link.
             Folders and open checklist items ("- [ ]", work still to come) are left alone. A page whose paths
             are examples, such as one that describes another project, is named in "exceptions" in harness.json
             with "rule": "A7" and a reason; its missing paths are then reported as examples (A3).
             Folders listed as "unprocessed_dirs" in harness.json (a pile not sorted yet) are skipped
  work       every task folder has a contract and a verdict with a valid first line (E2)
  folders    every folder named in "contract_dirs" states its job in a README.md (A5); routers stay short (A4)
  safety     .env is ignored by git, asked of git itself where it can answer; the keep-out list is ignored
             and not empty (F1, F3, E5)
  start      how many tokens every session reads before its task: the entry file, Claude's own notes, the "now" file;
             and, apart, what Claude Code loads from outside the folder: CLAUDE.md files in the folders above
             and the global CLAUDE.md (in CLAUDE_CONFIG_DIR, else ~/.claude). See references/layers.md

Exit code: 0 no failure; 1 a failure (or a warning with --strict); 2 nothing to check.

The link check adapts scripts/links.py of icm-architect (https://github.com/RinDig/icm-architect),
MIT License, Copyright (c) 2026 Jake Van Clief. See THIRD_PARTY_NOTICES.md. Standard library only.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import urllib.parse
from pathlib import Path

VERSION = "0.1"

DEFAULTS = {
    "level": 0,
    "entry": "AGENTS.md",
    "pointers": ["CLAUDE.md", "GEMINI.md"],
    "now": "NOW.md",
    "log": "LOG.md",
    "work_dirs": ["work"],
    "task_file": "task.md",
    "verdict_file": "verdict.md",
    "contract_dirs": [],
    "archive_dirs": ["_archive"],
    "unprocessed_dirs": [],
    "keep_out_list": "checks/keep-out.txt",
    "budgets": {
        "entry_lines": 150, "entry_kb": 16,
        "pointer_lines": 40, "pointer_kb": 4,
        "now_lines": 120, "now_kb": 12,
        "log_kb": 40,
        "router_lines": 100,
        "dated_statements": 10,
    },
    "exceptions": [],
}

# Names tried, in this order, when a folder has no harness.json.
GUESS = {
    "entry": ["AGENTS.md", "CLAUDE.md", "GEMINI.md"],
    "now": ["NOW.md", "NEXT_STEPS.md", "STATE.md", "TODO.md"],
    "log": ["LOG.md", "PROGRESS.md", "CHANGELOG.md"],
    "work_dirs": ["work", "rabota", "tasks", "article-work", "analysis-work"],
    "task_file": ["task.md", "zadacha.md"],
    "verdict_file": ["verdict.md", "proverka.md"],
    "keep_out_list": ["checks/keep-out.txt", "proverki/keep-out.txt"],
}

SKIP_ALWAYS = {".git", "node_modules", "__pycache__", ".venv", "venv", ".pytest_cache", ".mypy_cache"}
SKIP_GUESSED = {"_archive", "_arhiv", "archive", "history"}
TEXT_SUFFIXES = {".md", ".py", ".mjs", ".js", ".ts", ".sh", ".txt", ".json", ".yaml", ".yml", ".toml", ".csv", ".html"}

LINK = re.compile(r"\[[^\]]*\]\((<[^>]+>|(?:[^()\s]|\([^()\s]*\))+)\)")  # one level of brackets: "file (1).pdf"
IMPORT = re.compile(r"^@(\S+)\s*$")
CODE_SPAN = re.compile(r"(?<!`)`([^`\s]+)`(?!`)")
LINE_REF = re.compile(r"(?::\d+(?:-\d+)?|#L\d+(?:-L?\d+)?)$")  # file.md:42, file.md:42-51, file.md#L42
NOT_A_PATH = re.compile(r"[*?<>{}\[\]|$%=:;,'\"@…]")  # globs, placeholders, URLs, drive letters, code, "…/"
DOMAIN = re.compile(r"^\w[\w-]*(?:\.[\w-]+)*\.[a-z]{2,}$", re.I)  # docs.example.com/file.pdf
EXTENSION = re.compile(r"\.[a-z][a-z0-9]{0,7}$", re.I)
OPEN_ITEM = re.compile(r"^\s*[-*+]\s+\[ \]")  # "- [ ] ..." names work not done yet, and files still to come
CLAUDE_FILES = ("CLAUDE.md", "CLAUDE.local.md")  # what Claude Code loads from every folder above the working one
PLACEHOLDERS = {"url", "link", "path", "href", "file"}
VERDICT = re.compile(r"^(pass|fail: .+|waiting: .+)$")
MONTHS = "January|February|March|April|May|June|July|August|September|October|November|December"
DATED = re.compile(
    r"\b\d{4}-\d{2}-\d{2}\b"
    r"|\b\d{1,2}\.\d{1,2}\.\d{4}\b"
    r"|\b\d{1,2} (?:" + MONTHS + r") \d{4}\b"
    r"|(?<![\d.])(?:0[1-9]|[12]\d|3[01])\.(?:0[1-9]|1[0-2])(?![\d.])"
)

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass


class Report:
    """Collects the lines of the report and counts failures and warnings."""

    def __init__(self, brief: bool) -> None:
        self.brief, self.fails, self.warns = brief, 0, 0
        self.lines: list[tuple[str, str]] = []
        self.start: list[tuple[str, int]] = []  # what every session reads before the task: (file, tokens)

    def section(self, title: str) -> None:
        self.lines.append(("section", title))

    def ok(self, text: str) -> None:
        self.lines.append(("ok", text))

    def note(self, text: str) -> None:
        self.lines.append(("note", text))

    def warn(self, text: str) -> None:
        self.warns += 1
        self.lines.append(("warn", text))

    def fail(self, text: str) -> None:
        self.fails += 1
        self.lines.append(("FAIL", text))

    def print(self) -> None:
        shown = {"warn", "FAIL"} if self.brief else {"ok", "note", "warn", "FAIL"}
        pending = None
        for kind, text in self.lines:
            if kind == "section":
                pending = text
            elif kind in shown:
                if pending:
                    print(f"\n{pending}")
                    pending = None
                print(f"  {kind:<5} {text}")


def find_root(start: Path) -> Path:
    """The nearest folder, from start upwards, that holds harness.json, else an entry file, else start."""
    chain = [start, *start.parents]
    for marker in ("harness.json", *GUESS["entry"]):
        for folder in chain:
            if (folder / marker).is_file():
                return folder
    return start


def same_name(name: str) -> str:
    """A file name compared without letter case and without the difference between -, _ and a space."""
    return re.sub(r"[-_ ]", "_", name.lower())


def on_disk(root: Path, names: list[str]) -> list[str]:
    """The files in root that match one of names, spelled as on disk, in the order of names."""
    try:
        entries = sorted(entry for entry in os.listdir(root) if (root / entry).is_file())
    except OSError:
        return []
    found: list[str] = []
    for name in names:
        found += [entry for entry in entries if same_name(entry) == same_name(name) and entry not in found]
    return found


def load_config(root: Path) -> tuple[dict, bool]:
    """The configuration and whether it was guessed (no harness.json)."""
    config = json.loads(json.dumps(DEFAULTS))
    path = root / "harness.json"
    if path.is_file():
        given = json.loads(path.read_text(encoding="utf-8-sig"))
        budgets = {**config["budgets"], **given.get("budgets", {})}
        config.update(given)
        config["budgets"] = budgets
        return config, False
    for key in ("entry", "now", "log"):
        config[key] = next(iter(on_disk(root, GUESS[key])), config[key])
    for key in ("task_file", "verdict_file", "keep_out_list"):
        config[key] = next((name for name in GUESS[key] if (root / name).exists()), config[key])
    config["work_dirs"] = [name for name in GUESS["work_dirs"] if (root / name).is_dir()]
    config["pointers"] = [name for name in ("CLAUDE.md", "GEMINI.md") if name != config["entry"] and (root / name).is_file()]
    config["archive_dirs"] = sorted(SKIP_GUESSED)
    if not any((root / base / name / config["task_file"]).is_file()
               for base in config["work_dirs"] if (root / base).is_dir()
               for name in os.listdir(root / base)):
        for name in GUESS["task_file"]:
            for base in config["work_dirs"]:
                if any((root / base).glob(f"*/{name}")):
                    config["task_file"] = name
    if config["task_file"] == "zadacha.md":
        config["verdict_file"] = "proverka.md"
    return config, True


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig", errors="replace")


def measure(text: str) -> tuple[int, float, int]:
    """Lines, KB and a rough token count. Non-Latin text costs more tokens per character."""
    plain = sum(1 for ch in text if ord(ch) < 128)
    tokens = round(plain / 4 + (len(text) - plain) / 2)
    return len(text.splitlines()), len(text.encode("utf-8")) / 1024, tokens


def size(text: str) -> str:
    lines, kb, tokens = measure(text)
    return f"{lines} lines, {kb:.1f} KB, about {tokens:,} tokens"


def outside_fences(text: str):
    fence = None
    for line in text.splitlines():
        s = line.lstrip()
        if s.startswith("```") or s.startswith("~~~"):
            mark = s[:3]
            fence = None if fence == mark else (fence or mark)
            continue
        if fence is None:
            yield line


def exception_for(config: dict, name: str, rule: str | None = None) -> str | None:
    """The written exception for a file (A3). With rule, only an entry that names that rule;
    without, an entry for a budget: one that names no rule, or a rule other than A7."""
    for item in config.get("exceptions", []):
        if item.get("file") != name:
            continue
        if (item.get("rule") == rule) if rule else item.get("rule") != "A7":
            return f'{item.get("reason", "no reason given")} ({item.get("date", "no date")})'
    return None


def over(report: Report, config: dict, name: str, message: str, hard: bool) -> None:
    reason = exception_for(config, name)
    if reason:
        report.note(f"{message}. Written exception: {reason}")
    elif hard:
        report.fail(message)
    else:
        report.warn(message)


def imports_entry(text: str, entry: str) -> bool:
    for line in outside_fences(text):
        found = IMPORT.match(line.strip())
        if found and found.group(1).lstrip("./") == entry:
            return True
    return False


def check_entry(root: Path, config: dict, report: Report) -> bool:
    budgets, entry = config["budgets"], config["entry"]
    report.section("ENTRY")
    path = root / entry
    if not path.is_file():
        report.fail(f"no entry file ({entry}) in {root} (A1)")
        report.note("If this folder is a pile of documents, run survey.py for a map of it, then init.py. See references/from-a-mess.md")
        return False
    text = read(path)
    lines, kb, cost = measure(text)
    report.start.append((entry, cost))
    limit = f'budget {budgets["entry_lines"]} lines, {budgets["entry_kb"]} KB'
    if lines > budgets["entry_lines"] or kb > budgets["entry_kb"]:
        over(report, config, entry, f"{entry}: {size(text)}; over the {limit} (A2)", hard=True)
    else:
        report.ok(f"{entry}: {size(text)} ({limit})")
    dated = sum(len(DATED.findall(line)) for line in outside_fences(text))
    if dated > budgets["dated_statements"]:
        over(report, config, entry,
             f"{entry}: {dated} dates in the text. Decisions and history belong in the decisions file and the log, "
             f"with only the current rule here (A2, B6)", hard=False)
    if entry != "AGENTS.md":
        report.warn(f"the entry file is {entry}, so only one tool reads the rules. "
                    f"Move them to AGENTS.md and leave a pointer here (A1)")

    report.section("POINTERS")
    for name in config["pointers"]:
        pointer = root / name
        if not pointer.is_file():
            continue
        text = read(pointer)
        if not imports_entry(text, entry):
            message = f"{name} does not import {entry} (a line with only @{entry})"
            if name == "CLAUDE.md":
                report.fail(f"{message}: with both files present Claude Code reads CLAUDE.md and skips {entry} (A1)")
                report.start = [(f"{name}, which is all that Claude reads now", measure(text)[2])]
            else:
                report.warn(f"{message} (A1)")
            continue
        own = [line for line in text.splitlines() if line.strip() and not IMPORT.match(line.strip())]
        kb = len(text.encode("utf-8")) / 1024
        if name == "CLAUDE.md" and len(own) > 3:
            report.start.append((name, measure("\n".join(own))[2]))
        if len(own) > budgets["pointer_lines"] or kb > budgets["pointer_kb"]:
            over(report, config, name,
                 f"{name}: {len(own)} lines and {kb:.1f} KB beside the import (budget {budgets['pointer_lines']} lines, "
                 f"{budgets['pointer_kb']} KB). A pointer holds only what applies to that tool (A1)", hard=False)
        else:
            report.ok(f"{name} imports {entry}; {len(own)} line{'' if len(own) == 1 else 's'} of its own")
    return True


def check_state(root: Path, config: dict, guessed: bool, report: Report) -> None:
    budgets = config["budgets"]
    report.section("STATE")
    now, log = root / config["now"], root / config["log"]
    if now.is_file():
        text = read(now)
        lines, kb, cost = measure(text)
        report.start.append((config["now"], cost))
        if lines > budgets["now_lines"] or kb > budgets["now_kb"]:
            over(report, config, config["now"],
                 f"{config['now']}: {size(text)}; over the budget of {budgets['now_lines']} lines, {budgets['now_kb']} KB. "
                 f"Keep what is open; move the rest to the log or the archive (B3)", hard=False)
        else:
            report.ok(f"{config['now']}: {size(text)}")
    elif config["level"] or guessed:
        report.warn(f"no file for what is open now ({config['now']}) (B2)")
    if log.is_file():
        text = read(log)
        _, kb, _ = measure(text)
        if kb > budgets["log_kb"]:
            over(report, config, config["log"],
                 f"{config['log']}: {size(text)}; over {budgets['log_kb']} KB. Move the older months to the archive, verbatim (B3)",
                 hard=False)
        else:
            report.ok(f"{config['log']}: {size(text)}")
    for key in ("now", "log"):
        present = on_disk(root, GUESS[key])
        if len(present) > 1:
            report.warn(f"{' and '.join(present)} both exist: two homes for the same thing (B2)")
    plans = sorted(p.name for p in root.glob("PLAN*.md"))
    if len(plans) > 2:
        report.warn(f"{len(plans)} plan files in the root ({', '.join(plans)}): archive the finished ones and say in the entry file which one wins (B2)")


def walk(root: Path, skip: set[str]):
    for folder, dirs, files in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in skip)
        for name in sorted(files):
            yield Path(folder) / name


def case_differs(root: Path, path: Path) -> bool:
    """True if a part of an existing path is spelled with other letter case than on disk."""
    rel = os.path.relpath(os.path.abspath(path), root)  # not resolve(): on Windows it returns the case on disk
    if rel.startswith(".."):
        return False
    current = root
    for part in Path(rel).parts:
        try:
            names = os.listdir(current)
        except OSError:
            return False
        if part not in names:
            return True
        current = current / part
    return False


def code_path(span: str) -> str | None:
    """The relative path that an inline code span names, or None if the span does not look like one.

    Taken: a slash and a file extension (`docs/rules.md`, `docs/rules.md:42`).
    Left alone: folders (a missing one is usually still to come), bare file names, globs, placeholders
    such as YYYY, domains, home and absolute paths."""
    span = LINE_REF.sub("", span.replace("\\", "/"))
    if "/" not in span or NOT_A_PATH.search(span) or "YYYY" in span or span.startswith(("~", "/", "-")):
        return None
    parts = [part for part in span.split("/") if part not in ("", ".", "..")]
    if not parts or DOMAIN.match(parts[0]):
        return None
    return span if EXTENSION.search(parts[-1]) else None


def repo_chain(root: Path) -> list[Path]:
    """root and the folders above it up to the top of its repository (the first with .git); only root outside one."""
    chain = []
    for folder in (root, *root.parents):
        chain.append(folder)
        if (folder / ".git").exists():
            return chain
    return [root]


def found_upwards(source: Path, target: str, top: Path) -> bool:
    """True if target exists from the folder of source or from a folder above it, up to top.

    Paths in code are often written from the project root, or from a larger folder the project sits in.
    Above the top of the repository, a file of the same name is someone else's, such as ~/.claude/settings.json."""
    for folder in (source.parent, *source.parent.parents):
        if (folder / target).exists():
            return True
        if folder == top:
            return False
    return False


def path_ends(root: Path) -> set[str]:
    """Every tail of every file path under root, in lower case: a/b/c.md gives c.md, b/c.md and a/b/c.md.
    A path in code written from a subfolder ends one of these."""
    ends = set()
    for folder, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP_ALWAYS]
        above = Path(folder).relative_to(root).parts
        for name in files:
            parts = [*above, name]
            ends.update("/".join(parts[i:]).lower() for i in range(len(parts)))
    return ends


def tail(target: str) -> str:
    """A path in code without its leading ./ and ../, in lower case."""
    return "/".join(part for part in target.split("/") if part not in ("", ".", "..")).lower()


def check_links(root: Path, config: dict, report: Report) -> None:
    report.section("LINKS")
    skip = SKIP_ALWAYS | set(config["archive_dirs"]) | set(config["unprocessed_dirs"])
    files = [f for f in walk(root, skip) if f.suffix.lower() == ".md"]
    if config["unprocessed_dirs"]:
        report.note(f"{len(config['unprocessed_dirs'])} folders are declared unprocessed in harness.json and are not checked: "
                    + ", ".join(config["unprocessed_dirs"]))
    broken, case, checked = [], [], 0
    missing, spans, top = [], 0, repo_chain(root)[-1]

    def link(source: Path, target: str) -> None:
        nonlocal checked
        if re.match(r"^[a-z][a-z0-9+.-]*:", target, re.I) or target.startswith(("#", "~", "/")) or "{" in target:
            return
        if target.isdigit() or target.lower() in PLACEHOLDERS:  # a footnote number or "[text](url)" in an example
            return
        checked += 1
        path = source.parent / urllib.parse.unquote(target.split("#")[0])
        rel = source.relative_to(root).as_posix()
        if not path.exists():
            broken.append(f"{rel}: {target}")
        elif case_differs(root, path):
            case.append(f"{rel}: {target}")

    for f in files:
        for line in outside_fences(read(f)):
            found = IMPORT.match(line.strip())
            if found and found.group(1).endswith(".md"):
                link(f, found.group(1).replace("\\ ", " "))
            for m in LINK.finditer(line):
                target = m.group(1)
                link(f, target[1:-1] if target.startswith("<") else target)
            for m in CODE_SPAN.finditer("" if OPEN_ITEM.match(line) else line):
                target = code_path(m.group(1))
                if target:
                    spans += 1
                    if not found_upwards(f, target, top):
                        missing.append((f"{f.relative_to(root).as_posix()}: {m.group(1)}", tail(target)))
    excused = []
    if missing:
        ends = path_ends(root)
        missing = [item for item, end in missing if end not in ends]
        excused = [item for item in missing if exception_for(config, item.split(": ", 1)[0], "A7")]
        missing = [item for item in missing if item not in excused]

    summary = f"{checked} link{'' if checked == 1 else 's'} in {len(files)} files"
    if not checked and not spans:
        report.note(f"no links and no paths in code in {len(files)} files: nothing was checked (E5)")
    elif broken:
        report.fail(f"{summary}: {len(broken)} broken (A7)")
        for item in broken[:40]:
            report.note(f"broken  {item}")
        if len(broken) > 40:
            report.note(f"... and {len(broken) - 40} more")
    elif checked:
        report.ok(f"{summary}, none broken")
    for item in case[:20]:
        report.warn(f"letter case differs from the disk: {item}")
    if missing:
        report.warn(f"{spans} paths in code spans: {len(missing)} not found, neither from their file's folder or above "
                    f"nor as the end of a path in this folder. "
                    f"A mention is not always a link: fix the path, or say that the file is gone or still to come (A7)")
        for item in missing[:40]:
            report.note(f"not found  {item}")
        if len(missing) > 40:
            report.note(f"... and {len(missing) - 40} more")
    elif spans:
        report.ok(f"{spans} path{'' if spans == 1 else 's'} in code spans, all found"
                  + (f" or in files that name paths as examples" if excused else ""))
    if excused:
        named = sorted({item.split(": ", 1)[0] for item in excused})
        report.note(f"{len(excused)} paths in code spans are examples, by a written exception (A3, A7): {', '.join(named)}")


def check_work(root: Path, config: dict, report: Report) -> None:
    rows = []
    for base in config["work_dirs"]:
        folder = root / base
        if not folder.is_dir():
            continue
        for task in sorted(p for p in folder.iterdir() if p.is_dir() and not p.name.startswith(("_", "."))):
            contract = (task / config["task_file"]).is_file()
            verdict = None
            if (task / config["verdict_file"]).is_file():
                first = read(task / config["verdict_file"]).strip().splitlines()
                verdict = first[0].strip() if first else "(empty)"
            rows.append((f"{base}/{task.name}", contract, verdict))
    if not rows:
        return
    report.section("WORK")
    without = [r for r in rows if not r[1] and r[2] is None]
    for name, contract, verdict in rows:
        if not contract and verdict is None:
            continue
        if verdict is None or not contract:
            missing = config["verdict_file"] if verdict is None else config["task_file"]
            report.warn(f"{name}: no {missing} (E2)")
        elif not VERDICT.match(verdict):
            report.warn(f"{name}: {config['verdict_file']} must start with pass, fail: <why> or waiting: <who> (now: {verdict[:60]}) (E2)")
        else:
            report.ok(f"{name}: {verdict}")
    if without:
        report.note(f"{len(without)} of {len(rows)} task folders have neither {config['task_file']} nor {config['verdict_file']}: "
                    f"add them when work on a folder resumes")


def check_folders(root: Path, config: dict, report: Report) -> None:
    names = [name for name in config["contract_dirs"] if (root / name).is_dir()]
    if not names:
        return
    report.section("FOLDERS")
    limit = config["budgets"]["router_lines"]
    for name in names:
        readme = root / name / "README.md"
        if not readme.is_file():
            report.warn(f"{name}/ has no README.md that states its job (A5)")
            continue
        lines = len(read(readme).splitlines())
        if lines > limit:
            over(report, config, f"{name}/README.md", f"{name}/README.md: {lines} lines; a router stays under {limit} (A4)", hard=False)
        else:
            report.ok(f"{name}/README.md: {lines} lines")


def git_ignored(root: Path, paths: list[str]) -> set[str] | None:
    """The paths, relative to root, that git ignores. None when git cannot tell: no git, or no repository.

    Git knows every .gitignore, also those in the folders above root, and does not count a file that is
    already committed as ignored."""
    try:
        done = subprocess.run(["git", "-C", str(root), "check-ignore", "-z", "--", *paths],
                              capture_output=True, timeout=10)
    except (OSError, subprocess.SubprocessError):
        return None
    if done.returncode not in (0, 1):
        return None
    return {path.decode("utf-8", "replace") for path in done.stdout.split(b"\0") if path}


def gitignore_lines(root: Path) -> list[str] | None:
    """The lines of every .gitignore from root up to the top of its repository (only root's own outside one).
    None when there is no .gitignore."""
    files = [folder / ".gitignore" for folder in repo_chain(root) if (folder / ".gitignore").is_file()]
    return [line.strip() for f in files for line in read(f).splitlines()] if files else None


def check_safety(root: Path, config: dict, report: Report) -> None:
    report.section("SAFETY")
    ignore = root / ".gitignore"
    patterns = [line.strip() for line in read(ignore).splitlines()] if ignore.is_file() else []
    env = [p.relative_to(root).as_posix() for p in (root / ".env", *root.glob("*/.env")) if p.is_file()]
    if env:
        ignored = git_ignored(root, env)
        lines = gitignore_lines(root) if ignored is None else []
        if ignored is not None:
            left = [p for p in env if p not in ignored]
            if left:
                report.fail(f"{', '.join(left)} present and git does not ignore it: list .env in .gitignore, "
                            f"and if it was ever committed, take it out of git and change the keys (F1)")
            else:
                report.ok(".env is ignored by git")
        elif lines is None:
            report.warn(f"{', '.join(env)} present and no .gitignore: add one before the folder is ever committed or uploaded (F1)")
        elif not any(p in {".env", "*.env", ".env*", "**/.env"} for p in lines):
            report.fail(f"{', '.join(env)} present and .gitignore does not list .env (F1)")
        else:
            report.ok(".env is ignored by git")
    keep = root / config["keep_out_list"]
    if keep.is_file():
        phrases = [line for line in read(keep).splitlines() if line.strip() and not line.strip().startswith("#")]
        if not phrases:
            report.warn(f"{config['keep_out_list']} is empty: the keep-out check will report that nothing was checked (E5)")
        listed = config["keep_out_list"]
        ignored = git_ignored(root, [listed])
        if ignored is not None:
            leaks = listed not in ignored
        else:
            lines = gitignore_lines(root)
            leaks = lines is not None and not any(p.lstrip("/") in {listed, Path(listed).name, f"**/{Path(listed).name}"}
                                                  for p in lines)
        excused = exception_for(config, listed, "F3")
        if leaks and excused:
            report.note(f"{listed} is not ignored by git. Written exception: {excused}")
        elif leaks:
            report.fail(f"{listed} is not ignored by git: the list itself is internal (F3)")
        elif phrases:
            report.ok(f"{listed}: {len(phrases)} phrases, ignored by git" if ignored is not None else f"{listed}: {len(phrases)} phrases")
    elif config["level"] >= 3:
        report.warn(f"no keep-out list at {config['keep_out_list']} (F3)")
    if not env and not keep.is_file() and config["level"] < 3:
        report.ok("no .env and no keep-out list to protect")


def inherited(root: Path) -> list[tuple[str, int]]:
    """What Claude Code loads at session start from outside the project, with a rough token count:
    the CLAUDE.md files of every folder above it (its AGENTS.md files, when no CLAUDE.md is in the
    folder or above), and the global CLAUDE.md. See references/layers.md."""
    above = list(root.parents)
    found = [folder / name for folder in above for name in CLAUDE_FILES if (folder / name).is_file()]
    if not found and not any((root / name).is_file() for name in CLAUDE_FILES):
        found = [folder / "AGENTS.md" for folder in above if (folder / "AGENTS.md").is_file()]
    names = []
    for path in found:
        near = os.path.relpath(path, root).replace("\\", "/")
        try:
            far = "~/" + path.relative_to(Path.home()).as_posix()
        except ValueError:
            far = path.as_posix()
        names.append(near if near.count("../") <= 2 else far)
    home = os.environ.get("CLAUDE_CONFIG_DIR")
    user = (Path(home) if home else Path.home() / ".claude") / "CLAUDE.md"
    if user.is_file() and user.resolve() not in {path.resolve() for path in found}:
        found.append(user)
        try:
            names.append("~/" + user.relative_to(Path.home()).as_posix())
        except ValueError:
            names.append(user.as_posix())
    rows = []
    for path, name in zip(found, names):
        try:
            rows.append((name, measure(read(path))[2]))
        except OSError:
            continue
    return rows


def referrers(root: Path, target: str) -> None:
    path = Path(target)
    names = {path.name, urllib.parse.quote(path.name)}
    try:
        names.add((path if path.is_absolute() else Path.cwd() / path).resolve().relative_to(root.resolve()).as_posix())
    except ValueError:
        pass
    lowered = {name.lower() for name in names}  # Windows file names ignore letter case
    hits = []
    for f in walk(root, SKIP_ALWAYS):
        if f.suffix.lower() not in TEXT_SUFFIXES:
            continue
        try:
            text = read(f)
        except OSError:
            continue
        for number, line in enumerate(text.splitlines(), 1):
            if any(name in line.lower() for name in lowered):
                hits.append(f"  {f.relative_to(root).as_posix()}:{number}  {line.strip()[:140]}")
    print(f"Files under {root} that mention {', '.join(sorted(names))}: {len(hits)} line(s)")
    print("\n".join(hits))
    print("Nothing outside this folder is searched. Ask the owner what else uses the file: global tool settings, "
          "installed skills, hooks, scheduled jobs, other projects.")


def main() -> int:
    parser = argparse.ArgumentParser(description="Project Harness check. Read-only.")
    parser.add_argument("--root", type=Path, help="project folder (default: found from the current folder upwards)")
    parser.add_argument("--brief", action="store_true", help="only problems and the summary")
    parser.add_argument("--strict", action="store_true", help="warnings fail too")
    parser.add_argument("--json", action="store_true", help="print the report as JSON")
    parser.add_argument("--referrers", metavar="PATH", help="list the files that mention PATH, then stop")
    args = parser.parse_args()

    root = (args.root or find_root(Path.cwd())).absolute()
    if args.referrers:
        referrers(root, args.referrers)
        return 0
    if not root.is_dir():
        print(f"No such folder: {root}. Nothing was checked.")
        return 2
    config, guessed = load_config(root)
    report = Report(args.brief)
    source = "names guessed, no harness.json" if guessed else f"harness.json, level {config['level']}"
    if not args.json:
        print(f"Project Harness check {VERSION}  {root}  ({source})")

    if not check_entry(root, config, report):
        if args.json:
            print(json.dumps({"root": str(root), "checked": False, "lines": report.lines}, indent=2, ensure_ascii=False))
            return 2
        report.brief = False
        report.print()
        print("\nNothing else was checked: there is no entry file.")
        return 2
    check_state(root, config, guessed, report)
    check_links(root, config, report)
    check_work(root, config, report)
    check_folders(root, config, report)
    check_safety(root, config, report)
    failed = report.fails or (args.strict and report.warns)
    total = sum(cost for _, cost in report.start)
    above = inherited(root)
    above_total = sum(cost for _, cost in above)
    if args.json:
        print(json.dumps({"root": str(root), "checked": True, "guessed": guessed, "level": config["level"],
                          "failed": report.fails, "warnings": report.warns,
                          "session_start_tokens": total, "session_start": report.start,
                          "inherited_tokens": above_total, "inherited": above, "lines": report.lines},
                         indent=2, ensure_ascii=False))
        return 1 if failed else 0
    report.print()
    parts = " + ".join(f"{name} {cost:,}" for name, cost in report.start)
    print(f"\nSUMMARY  {report.fails} failed, {report.warns} warnings. {'Fix the failures.' if report.fails else 'No failures.'}")
    print(f"START    every session reads about {total:,} tokens before its task: {parts}")
    if above:
        parts = " + ".join(f"{name} {cost:,}" for name, cost in above)
        print(f"ABOVE    Claude Code also loads about {above_total:,} tokens from outside this folder, "
              f"{total + above_total:,} in all: {parts} (references/layers.md)")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
