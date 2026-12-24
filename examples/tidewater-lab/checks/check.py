#!/usr/bin/env python3
"""Project Harness check, standard 0.4. Read-only: it never changes a file.

    python check.py                     all checks, from the project root or any folder below it
    python check.py --root DIR          check another folder
    python check.py --brief             only problems and the summary (for a session-start hook)
    python check.py --strict            warnings fail too
    python check.py --json              the same report as JSON
    python check.py --layers            also measure what the tool adds at session start: settings folders,
                                        hooks, plugins, skills, the tool's memory (names and sizes, never content)
    python check.py --referrers PATH    which files mention PATH (run before moving or renaming it)

The project is described by harness.json in its root. A folder without harness.json is audited
with guessed names (AGENTS.md or CLAUDE.md, NOW.md or NEXT_STEPS.md, LOG.md or PROGRESS.md, ...;
letter case and the choice of -, _ or a space do not matter), so the script can measure a project
that has never heard of the standard.

What is checked, with the rule of STANDARD.md in brackets:
  entry      the entry file exists and is inside its budget of lines and KB; few dated statements (A1, A2, B6).
             A word in code that names a file in the knowledge or memory folders is better a link (A4)
  pointers   tool files such as CLAUDE.md import the entry file and hold little else (A1)
  exceptions a written exception names its file and, unless it is a budget, its rule (A1 included); one with
             a "review_by" date that has passed is a warning (A3, G3)
  state      the "now" file and the log are inside their budgets; one of each (B2, B3). No finished item in
             "now", no open item in the log (B3). The task list (TASKS.md) holds one task: under its budget,
             few ticked items. A BACKLOG.md left by a migration is reviewed within 30 days, and goes when empty.
             A large .md file in the root that no role declares is a warning (B2). Each lesson in
             memory/lessons.md names its evidence; one without is a warning (D3). A CHANGELOG.md that lists
             releases is not taken for the log of a folder without harness.json. Text files over 100 KB anywhere
             are named, with the advice to give them a table of contents or split them (A4)
  links      every relative markdown link and @import resolves; letter case matches the disk (A7).
             A link inside inline code is an example, not a link. A file path in an inline code span
             (`docs/rules.md`, `docs/rules.md:42`) is looked for from its file's folder upwards; a missing one is
             a warning, since a mention is not always a link.
             Folders and open checklist items ("- [ ]", work still to come) are left alone. A page whose paths
             are examples, such as one that describes another project, is named in "exceptions" in harness.json
             with "rule": "A7" and a reason; its missing paths are then reported as examples (A3).
             Folders listed as "unprocessed_dirs" in harness.json (a pile not sorted yet) are skipped. Links in
             "generated_dirs" (reports that scripts write again on every run) are counted apart, as a note; when
             most broken links sit in one folder, the report says so. Paths in code in the log and in a list of
             releases are history and are not looked for
  work       every task folder has a contract and a verdict with a valid first line (E2)
  folders    every folder named in "contract_dirs" states its job in a README.md (A5) that names every file and
             folder in it (A4); routers stay short (A4). No status heading in a README (B2)
  safety     .env, wherever it is, and every file that holds a key or is named like one are ignored by git,
             asked of git itself where it can answer (F1). A .gitignore pattern with a comment on the same
             line does not work; a pattern whose folder was moved no longer protects it (F1, F5). The keep-out
             list is ignored and not empty (F3, E5). Keys are found by name and by their shape, also inside an
             address with a user and a password; their values are never printed. A note when a repository with a
             server copy has no permission rule or hook of Claude Code that names git push (E3)
  cloud      in a cloud copy (CLAUDE_CODE_REMOTE is "true"): which internal files are not here, because git ignores
             them, and what that means for a text written here (E5, F2, F3). See references/unattended.md
  history    in a git repository: system files and folder contracts that are in no commit; the age of the last
             commit (F4)
  start      how many tokens every session reads before its task: the entry file, Claude's own notes, the "now" file;
             and, apart, what Claude Code loads from outside the folder: CLAUDE.md files in the folders above
             the global CLAUDE.md and the global rules/ folder (in CLAUDE_CONFIG_DIR, else ~/.claude), without the
             rules that load on demand because they name "paths". See references/layers.md.
             A paragraph that stands both in the project and in a file loaded from outside it is a warning (B1)

Exit code: 0 no failure; 1 a failure (or a warning with --strict); 2 nothing to check.

The link check adapts scripts/links.py of icm-architect (https://github.com/RinDig/icm-architect),
MIT License, Copyright (c) 2026 Jake Van Clief. See THIRD_PARTY_NOTICES.md. Standard library only.
"""

from __future__ import annotations

import argparse
import base64
import datetime
import json
import os
import re
import subprocess
import sys
import urllib.parse
from pathlib import Path

VERSION = "0.4"

DEFAULTS = {
    "level": 0,
    "entry": "AGENTS.md",
    "pointers": ["CLAUDE.md", "GEMINI.md"],
    "now": "NOW.md",
    "log": "LOG.md",
    "task_list": "TASKS.md",
    "backlog": "BACKLOG.md",
    "lessons": "memory/lessons.md",
    "work_dirs": ["work"],
    "task_file": "task.md",
    "verdict_file": "verdict.md",
    "contract_dirs": [],
    "archive_dirs": ["_archive"],
    "unprocessed_dirs": [],
    "generated_dirs": [],
    "declared_files": [],
    "keep_out_list": "checks/keep-out.txt",
    "budgets": {
        "entry_lines": 150, "entry_kb": 16,
        "pointer_lines": 40, "pointer_kb": 4,
        "now_lines": 120, "now_kb": 12,
        "log_kb": 40,
        "task_list_lines": 60, "task_list_kb": 6, "task_list_done": 30,
        "root_file_kb": 20,
        "backlog_days": 30,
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
    "task_list": ["TASKS.md", "TASK.md"],
    "backlog": ["BACKLOG.md"],
    "work_dirs": ["work", "rabota", "tasks", "article-work", "analysis-work"],
    "task_file": ["task.md", "zadacha.md"],
    "verdict_file": ["verdict.md", "proverka.md"],
    "keep_out_list": ["checks/keep-out.txt", "proverki/keep-out.txt"],
}
# Root files that describe a repository rather than steer a session; never "a large file no role declares".
# A list of releases ("## [1.2.0]", "## v1.2", "## 1.2.0 - 2026-01-01"), as a software repository keeps it.
RELEASE_HEADING = re.compile(r"^#{1,3}\s+\[?v?\d+\.\d+(?:\.\d+)?\b", re.M)
REPOSITORY_PAGES = re.compile(r"^(readme|changelog|license|licence|contributing|code_of_conduct|security|third_party_notices)\b", re.I)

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
ISO_DATE = re.compile(r"\b(\d{4})-(\d{2})-(\d{2})\b")
DOT_DATE = re.compile(r"\b(\d{1,2})\.(\d{1,2})\.(\d{4})\b")
INLINE_CODE = re.compile(r"(`+)(?!`).+?(?<!`)\1(?!`)")
# "Open" and "done" marks of a checklist line: "- [ ]", "- [x]", and the signs people use for them.
OPEN_MARK = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+\[ \]|[⬜\U0001f504⏸]")
DONE_MARK = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+\[[xX]\]|✅|☑")
STATUS_HEADING = re.compile(r"^#{1,6}\s.*?(\b(?:status(?! label)|state of play|where it stands|progress)\b"
                            r"|(?<![\w])(?:състояние|статус|прогрес|напредък)(?![\w]))", re.I)

# Key files by name. SECRET, CODE_SECRET and NOT_SECRET are the lists of survey.py, copied word for word:
# each script runs alone in a project's checks folder. scripts/selftest.py fails if the copies differ.
SECRET = re.compile(r"(^\.env($|\.)|\.env$|\.pem$|\.p12$|\.pfx$|\.p8$|\.ppk$|\.jks$|\.keystore$|\.kdbx$|^id_rsa|^id_ed25519|"
                    r"passw|парол|secret|credential|api[_-]?key|^auth\.json$|^tokens?\.(json|txt)$)", re.I)
CODE_SECRET = re.compile(r"(^|[_.-])(creds?|credentials?|secrets?|passwords?|tokens?)\.(py|js|ts|json|ya?ml|toml|ini|cfg|conf|php|rb)$", re.I)
NOT_SECRET = re.compile(r"^(\.env\.(example|sample|template|dist|defaults)|(example|sample)\.env)$", re.I)
KEY_TEXT_NAME = re.compile(r"(^|[^a-z])(api|keys?|tokens?)([^a-z]|$).*\.txt$", re.I)  # "API-shop.txt", "keys.txt"
CODE_SUFFIXES = {".py", ".js", ".mjs", ".ts", ".sh", ".ps1", ".rb", ".php", ".go", ".java", ".cs"}
# --- the shape of a key: check.py and keep_out.py hold the same lines; scripts/selftest.py fails if they differ
# Written in pieces so that this file does not match itself.
KEY_SHAPE = re.compile(
    r"\bsk-(?:ant-|proj-)?[A-Za-z0-9_-]{20,}"
    r"|\bgh[pousr]_[A-Za-z0-9]{30,}|\bgithub_pat_[A-Za-z0-9_]{30,}"
    r"|\bAKIA[0-9A-Z]{16}\b|\bAIza[0-9A-Za-z_-]{35}\b|\bxox[abprs]-[A-Za-z0-9-]{10,}"
    r"|\b[sr]k_live_[A-Za-z0-9]{16,}|\bhf_[A-Za-z0-9]{30,}|\bsb_secret_[A-Za-z0-9_-]{20,}"  # Stripe, Hugging Face, Supabase
    r"|" + "-" * 5 + r"BEGIN [A-Z ]*PRIVATE KEY" + "-" * 5 +
    r"|\bBearer\s+[A-Za-z0-9_\-.=]{20,}"
    r"|(?<![A-Za-z0-9])(?:client_secret|api[_-]?key|x-auth-token|secret[_-]?key|access[_-]?token|auth[_-]?token|password)"
    r"[\"']?\s*[:=]\s*[\"']?(?![A-Za-z]+(?:[._][A-Za-z]+)+(?![A-Za-z0-9_\-./+=]))"  # settings.api_key names a key, it is not one
    r"[A-Za-z0-9_\-./+=]{16,}", re.I)
PLACEHOLDER = re.compile(r"your|example|sample|placeholder|change.?me|dummy|here|xxx|\.\.\.|<|\{|\*{3}", re.I)
SIGNED_TOKEN = re.compile(r"\beyJ[A-Za-z0-9_-]{8,}\.(eyJ[A-Za-z0-9_-]{8,})\.[A-Za-z0-9_-]{16,}")  # a JSON web token
ADDRESS = re.compile(r"\b[a-z][a-z0-9+.-]{1,20}://([^\s:/@\"'<>]{0,100}):([^\s:/@\"'<>]{3,200})@([\w.-]+)", re.I)  # user:password@host
STAND_IN = re.compile(r"\W*(?:db|my|the)?[_-]?(?:password|passwd|pass|pwd|pw|secret|postgres|root|admin|user|username|test)\W*", re.I)


def holds_key(text: str) -> bool:
    """Whether the text holds the shape of a key. Not taken for one: a placeholder, a token that says it is
    public (the "anon" role of Supabase), and an address whose password is a stand-in, a variable or the user name."""
    if any(not PLACEHOLDER.search(m.group(0)) for m in KEY_SHAPE.finditer(text)):
        return True
    for m in SIGNED_TOKEN.finditer(text):
        body = m.group(1)
        try:
            claims = json.loads(base64.urlsafe_b64decode(body + "=" * (-len(body) % 4)))
        except ValueError:
            continue
        if isinstance(claims, dict) and claims.get("role") != "anon":
            return True
    for user, password, host in ADDRESS.findall(text):
        if not (PLACEHOLDER.search(password) or STAND_IN.fullmatch(password) or password == user or password[0] in "$%["
                or re.search(r"(?:^|\.)example(?:\.\w+)?$", host, re.I)):
            return True
    return False
# --- end of the shape of a key


SCAN_SUFFIXES = {"", ".txt", ".md", ".json", ".ini", ".cfg", ".conf", ".yaml", ".yml", ".toml", ".env", ".properties",
                 ".py", ".js", ".mjs", ".ts", ".sh", ".ps1", ".bat", ".cmd", ".xml", ".csv"}
SCAN_LIMIT = 64 * 1024  # files larger than this are data, not notes with a key in them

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
        self.metrics: dict[str, float] = {}  # sizes and counts that trend.py compares from run to run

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
        config["release_list"] = release_list(root, config)
        return config, False
    for key in ("entry", "now", "log", "task_list", "backlog"):
        config[key] = next(iter(on_disk(root, GUESS[key])), config[key])
    if same_name(config["log"]) == "changelog.md" and (root / config["log"]).is_file() and is_release_list(root / config["log"]):
        config["release_list"] = config["log"]  # a list of releases, not the agents' log: no log budget
        config["release_list_skipped"] = True
        config["log"] = DEFAULTS["log"]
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
    config["release_list"] = config.get("release_list") or release_list(root, config)
    return config, True


def release_list(root: Path, config: dict) -> str | None:
    """The CHANGELOG.md beside the log that lists releases, if there is one and it is not the log itself."""
    name = next(iter(on_disk(root, ["CHANGELOG.md"])), None)
    if name and same_name(name) != same_name(config["log"]) and is_release_list(root / name):
        return name
    return None


def is_release_list(path: Path) -> bool:
    """A changelog of releases, which people read when a version comes out, not the agents' log of their work."""
    try:
        with path.open(encoding="utf-8-sig", errors="replace") as f:
            head = f.read(64 * 1024)
    except OSError:
        return False
    return len(RELEASE_HEADING.findall(head)) >= 2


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
    without, an entry for a budget: one that names no rule, or a rule that sets a budget (A2, A4, B3)."""
    for item in config.get("exceptions", []):
        if item.get("file") != name:
            continue
        if (item.get("rule") == rule) if rule else item.get("rule") in (None, "A2", "A4", "B3"):
            review = f', review by {item["review_by"]}' if item.get("review_by") else ""
            return f'{item.get("reason", "no reason given")} ({item.get("date", "no date")}{review})'
    return None


def parse_date(text: str) -> datetime.date | None:
    """The first date in text, written 2026-12-08 or 8.12.2026."""
    for pattern, order in ((ISO_DATE, (1, 2, 3)), (DOT_DATE, (3, 2, 1))):
        for m in pattern.finditer(text):
            try:
                return datetime.date(*(int(m.group(i)) for i in order))
            except ValueError:
                continue
    return None


def check_exceptions(config: dict, report: Report, today: datetime.date) -> None:
    """A written exception may carry a date for its review. Past that date it is a warning (A3, G3)."""
    rows = [item for item in config.get("exceptions", []) if "review_by" in item]
    if not rows:
        return
    report.section("EXCEPTIONS")
    upcoming = []
    for item in rows:
        what = f'{item.get("file", "?")}' + (f' ({item["rule"]})' if item.get("rule") else "")
        when = parse_date(str(item["review_by"]))
        if when is None:
            report.warn(f'the exception for {what} has a review date that is not a date: "{item["review_by"]}" (A3)')
        elif when < today:
            report.warn(f"the exception for {what} was to be reviewed by {when.isoformat()}: keep it with a new date, "
                        f"change it or remove it (A3, G3)")
        else:
            upcoming.append((when, what))
    if upcoming:
        when, what = min(upcoming)
        report.note(f"{len(upcoming)} written exception{'' if len(upcoming) == 1 else 's'} with a review date; "
                    f"the next is {what}, by {when.isoformat()}")


def over(report: Report, config: dict, name: str, message: str, hard: bool) -> None:
    reason = exception_for(config, name)
    if reason:
        report.note(f"{message}. Written exception: {reason}")
    elif hard:
        report.fail(message)
    else:
        report.warn(message)


def code_words_naming_files(root: Path, config: dict, text: str) -> list[tuple[str, str]]:
    """Words in inline code in the entry file, such as `store-pages`, that name a file in the knowledge,
    memory or guides folders while the line carries no link to it. A rule in force that ends with a link
    to its history is one step from it; a word in code is a search."""
    folders = {"knowledge", "memory", "guides", *config["contract_dirs"]} - set(config["work_dirs"])
    names: dict[str, set[str]] = {}
    for name in sorted(folders):
        base = root / name
        if not base.is_dir():
            continue
        for f in walk(base, SKIP_ALWAYS | {"_templates", "sources"}):
            if f.suffix.lower() != ".md" or f.name.lower() == "readme.md":
                continue
            rel = f.relative_to(root).as_posix()
            for key in (f.stem.lower(), f.name.lower()):
                names.setdefault(key, set()).add(rel)
    found, seen = [], set()
    for line in outside_fences(text):
        targets = [m.group(1) for m in LINK.finditer(line)]
        for m in CODE_SPAN.finditer(line):
            word = m.group(1)
            key = word.lower()
            if "/" in word or len(word) < 3 or key in seen or len(names.get(key, ())) != 1:
                continue
            target = next(iter(names[key]))
            if any(t.split("#")[0].endswith(Path(target).name) for t in targets):
                continue
            seen.add(key)
            found.append((word, target))
    return found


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
    report.metrics["entry_kb"] = round(kb, 1)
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
        message = f"the entry file is {entry}, so only one tool reads the rules"
        excused = exception_for(config, entry, "A1")
        if excused:
            report.note(f"{message}. Written exception: {excused}")
        else:
            report.warn(f"{message}. Move them to AGENTS.md and leave a pointer here, or write the choice down as an "
                        f'exception with "rule": "A1" in harness.json (A1, A3)')
    unlinked = code_words_naming_files(root, config, text)
    for word, target in unlinked[:10]:
        report.note(f"`{word}` in {entry} names {target}: a link opens it in one step (A4)")
    if len(unlinked) > 10:
        report.note(f"... and {len(unlinked) - 10} more words in code that name a file")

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


def marked(text: str, mark: re.Pattern) -> int:
    """How many lines outside code blocks carry the mark."""
    return sum(1 for line in outside_fences(text) if mark.search(line))


def check_state(root: Path, config: dict, guessed: bool, report: Report, today: datetime.date) -> None:
    budgets = config["budgets"]
    report.section("STATE")
    now, log = root / config["now"], root / config["log"]
    if now.is_file():
        text = read(now)
        lines, kb, cost = measure(text)
        report.start.append((config["now"], cost))
        report.metrics["now_kb"] = round(kb, 1)
        if lines > budgets["now_lines"] or kb > budgets["now_kb"]:
            over(report, config, config["now"],
                 f"{config['now']}: {size(text)}; over the budget of {budgets['now_lines']} lines, {budgets['now_kb']} KB. "
                 f"Keep what is open; move the rest to the log or the archive (B3)", hard=False)
        else:
            report.ok(f"{config['now']}: {size(text)}")
        done = marked(text, DONE_MARK)
        if done:
            report.warn(f"{config['now']}: {done} finished item{'' if done == 1 else 's'} in the list of what is open. "
                        f"Take each line out and put one line in {config['log']}, in the same session (B3)")
    elif config["level"] or guessed:
        report.warn(f"no file for what is open now ({config['now']}) (B2)")
    if config.get("release_list_skipped"):
        report.note(f"{config['release_list']} is a list of releases, so it is not taken for the agents' log and has no "
                    f"budget. If the agents do write their log there, name it in harness.json under \"log\"")
    if log.is_file():
        text = read(log)
        _, kb, _ = measure(text)
        report.metrics["log_kb"] = round(kb, 1)
        if kb > budgets["log_kb"]:
            over(report, config, config["log"],
                 f"{config['log']}: {size(text)}; over {budgets['log_kb']} KB. Move the older months to the archive, verbatim "
                 f"(scripts/rotate_log.py) (B3)", hard=False)
        else:
            report.ok(f"{config['log']}: {size(text)}")
        still = marked(text, OPEN_MARK)
        if still:
            report.warn(f"{config['log']}: {still} line{'' if still == 1 else 's'} marked open in the log. An open item lives in "
                        f"{config['now']}; when it is done, its line there goes and the log gets one line (B3)")
    check_task_list(root, config, report)
    check_lessons(root, config, report)
    check_backlog(root, config, report, today)
    check_big_texts(root, config, report)
    for key in ("now", "log"):
        present = [name for name in on_disk(root, GUESS[key]) if not (key == "log" and is_release_list(root / name))]
        if len(present) > 1:
            report.warn(f"{' and '.join(present)} both exist: two homes for the same thing (B2)")
    plans = sorted(p.name for p in root.glob("PLAN*.md"))
    if len(plans) > 2:
        report.warn(f"{len(plans)} plan files in the root ({', '.join(plans)}): archive the finished ones and say in the entry file which one wins (B2)")
    roles = {config["entry"], *config["pointers"], config["now"], config["log"], config["task_list"], config["backlog"],
             *config["declared_files"]}
    roles = {same_name(name) for name in roles}
    limit = budgets["root_file_kb"]
    for name in sorted(os.listdir(root)):
        path = root / name
        if not name.lower().endswith(".md") or not path.is_file() or same_name(name) in roles or REPOSITORY_PAGES.match(name):
            continue
        kb = path.stat().st_size / 1024
        if kb > limit:
            over(report, config, name,
                 f"{name}: {kb:.0f} KB in the root, and no role declares it. Does a session read it at the start? "
                 f"Archive it, split it, or name it in harness.json under \"declared_files\" (B2)", hard=False)


BIG_TEXT_KB = 100
BIG_TEXT_SUFFIXES = {".md", ".txt", ".rst", ".markdown"}


def check_big_texts(root: Path, config: dict, report: Report) -> None:
    """Large text files that agents search and read in pieces. A router and a table of contents with line
    ranges send an agent to the part it needs; without them it reads blind (A4)."""
    skip = SKIP_ALWAYS | set(config["archive_dirs"]) | set(config["generated_dirs"]) | set(config["unprocessed_dirs"])
    skip |= {Path(d).name for d in (*config["archive_dirs"], *config["generated_dirs"], *config["unprocessed_dirs"])}
    known = {same_name(name) for name in (config["entry"], config["now"], config["log"], config.get("release_list") or "")}
    found = []
    for f in walk(root, skip):
        if f.suffix.lower() not in BIG_TEXT_SUFFIXES or (f.parent == root and same_name(f.name) in known):
            continue
        try:
            kb = f.stat().st_size / 1024
        except OSError:
            continue
        if kb > BIG_TEXT_KB:
            found.append((kb, f.relative_to(root).as_posix()))
    if not found:
        return
    found.sort(reverse=True)
    sizes = ", ".join(f"{name} {kb / 1024:.1f} MB" if kb >= 1024 else f"{name} {kb:.0f} KB" for kb, name in found[:5])
    report.note(f"{len(found)} text file{'' if len(found) == 1 else 's'} over {BIG_TEXT_KB} KB that agents search and read in "
                f"pieces: {sizes}{' ...' if len(found) > 5 else ''}. Give each a table of contents with line ranges at its top, "
                f"or split it by chapter, and name it in a router (A4)")


EVIDENCE_COLUMNS = ("evidence", "source", "доказателство", "източник")
WHEN_COLUMNS = ("when", "cue", "кога", "ситуация")


def table_rows(text: str) -> list[list[str]]:
    rows = []
    for line in outside_fences(text):
        s = line.strip()
        if s.startswith("|") and not re.fullmatch(r"\|[\s:|-]+\|?", s):
            rows.append([cell.strip() for cell in s.strip("|").split("|")])
    return rows


def check_lessons(root: Path, config: dict, report: Report) -> None:
    """Each approved lesson names its evidence, and says when it applies (D3). A lesson with no evidence is a guess."""
    path = root / config["lessons"]
    if not path.is_file():
        return
    rows = table_rows(read(path))
    header = next((row for row in rows if row and row[0].lower().strip("*") in ("no.", "no", "№", "#")), None)
    lessons = [row for row in rows if row and re.fullmatch(r"[A-Za-zА-Яа-я]{0,3}\d+", row[0]) and not
               any(cell.startswith("{") for cell in row[1:])]
    if not lessons:
        return
    name = config["lessons"]
    titles = [cell.lower().strip("* ") for cell in (header or [])]
    evidence = next((i for i, t in enumerate(titles) if t.startswith(EVIDENCE_COLUMNS)), None)
    if evidence is None:
        report.warn(f"{name}: {len(lessons)} lessons, and no column for their evidence. Each lesson names the review "
                    f"comment or the run it rests on (D3)")
        return
    bare = [row[0] for row in lessons if len(row) <= evidence or row[evidence] in ("", "-", "—", "?")]
    if bare:
        report.warn(f"{name}: {', '.join(bare[:8])} {'has' if len(bare) == 1 else 'have'} no evidence. With no evidence "
                    f"there is no lesson: add the review comment or the run, or take it out (D3)")
    if not any(t.startswith(WHEN_COLUMNS) for t in titles):
        report.note(f"{name}: the lessons do not say when they apply. A column \"When\" lets a lesson fire on another "
                    f"task (D3, templates/memory/lessons.md)")
    elif not bare:
        report.ok(f"{name}: {len(lessons)} lessons, each with its evidence")


def check_task_list(root: Path, config: dict, report: Report) -> None:
    """The task list holds the steps of the one long task in progress (B3). A finished task leaves it."""
    path = root / config["task_list"]
    if not path.is_file():
        return
    budgets, name = config["budgets"], config["task_list"]
    text = read(path)
    lines, kb, _ = measure(text)
    done = marked(text, DONE_MARK)
    if lines > budgets["task_list_lines"] or kb > budgets["task_list_kb"]:
        over(report, config, name, f"{name}: {size(text)}; over the budget of {budgets['task_list_lines']} lines, "
             f"{budgets['task_list_kb']} KB. It holds one task: archive the finished ones (B3)", hard=False)
    elif done > budgets["task_list_done"]:
        report.warn(f"{name}: {done} ticked items. A new task replaces the list: archive the finished task (B3)")
    else:
        report.ok(f"{name}: {size(text)}, {done} ticked")


def check_backlog(root: Path, config: dict, report: Report, today: datetime.date) -> None:
    """A BACKLOG.md is a step of a migration, not a role: every item carried over and not yet reviewed.
    It goes when it is empty (references/migration.md, step 5)."""
    path = root / config["backlog"]
    if not path.is_file():
        return
    name, text = config["backlog"], read(path)
    items = sum(1 for line in outside_fences(text) if OPEN_ITEM.match(line))
    heading = next((line for line in text.splitlines() if line.startswith("#")), "")
    since = parse_date(heading) or parse_date("\n".join(text.splitlines()[:5]))
    if not items:
        report.warn(f"{name} has no item left to review: archive it, as its end condition says (B3)")
        return
    if since is None:
        report.warn(f"{name}: {items} items not reviewed, and no date in its title to tell since when (B3)")
        return
    days = (today - since).days
    message = f"{name}: {items} items left of those carried over on {since.isoformat()}"
    if days > config["budgets"]["backlog_days"]:
        report.warn(f"{message}, {days} days ago. Finish the review: what is still wanted to {config['now']}, "
                    f"the rest out with one line in {config['log']}, then archive the file (B3)")
    else:
        report.note(f"{message}. It goes when it is empty (references/migration.md, step 5)")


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
    generated = [root / name for name in config["generated_dirs"]]
    in_generated: list[str] = []

    def link(source: Path, target: str) -> None:
        nonlocal checked
        if re.match(r"^[a-z][a-z0-9+.-]*:", target, re.I) or target.startswith(("#", "~", "/")) or "{" in target:
            return
        if target.isdigit() or target.lower() in PLACEHOLDERS:  # a footnote number or "[text](url)" in an example
            return
        path = source.parent / urllib.parse.unquote(target.split("#")[0])
        rel = source.relative_to(root).as_posix()
        if any(folder in source.parents for folder in generated):
            if not path.exists():
                in_generated.append(f"{rel}: {target}")
            return
        checked += 1
        if not path.exists():
            broken.append(f"{rel}: {target}")
        elif case_differs(root, path):
            case.append(f"{rel}: {target}")

    # A log or a list of releases names files as they were then; later renames are history, not errors.
    history = {root / name for name in (config["log"], config.get("release_list")) if name}
    for f in files:
        made = any(folder in f.parents for folder in generated) or f in history
        for line in outside_fences(read(f)):
            found = IMPORT.match(line.strip())
            if found and found.group(1).endswith(".md"):
                link(f, found.group(1).replace("\\ ", " "))
            for m in LINK.finditer(INLINE_CODE.sub("", line)):  # a link written inside inline code is an example
                target = m.group(1)
                link(f, target[1:-1] if target.startswith("<") else target)
            for m in CODE_SPAN.finditer("" if OPEN_ITEM.match(line) or made else line):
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

    report.metrics["broken_links"] = len(broken)
    if in_generated:
        report.note(f"{len(in_generated)} broken links in folders that scripts write again on every run "
                    f"({', '.join(config['generated_dirs'])}): not counted, since the next run replaces them")
    summary = f"{checked} link{'' if checked == 1 else 's'} in {len(files)} files"
    if not checked and not spans:
        report.note(f"no links and no paths in code in {len(files)} files: nothing was checked (E5)")
    elif broken:
        report.fail(f"{summary}: {len(broken)} broken (A7)")
        folders: dict[str, int] = {}
        for item in broken:
            top = item.split(": ", 1)[0].split("/")[0] if "/" in item.split(": ", 1)[0] else "(root)"
            folders[top] = folders.get(top, 0) + 1
        top, count = max(folders.items(), key=lambda pair: pair[1])
        if top != "(root)" and count >= 5 and count * 2 >= len(broken):
            report.note(f"{count} of the {len(broken)} broken links are in {top}/. If a script writes that folder again on "
                        f"every run, name it in harness.json under \"generated_dirs\": its links are then counted apart")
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


def status_headings(text: str) -> list[str]:
    """Headings that announce a status or a date: a README describes, and status lives in one place (B2)."""
    return [line.strip() for line in outside_fences(text)
            if line.startswith("#") and (STATUS_HEADING.match(line) or DATED.search(line))]


def orphans(folder: Path, text: str, skip: set[str]) -> list[str]:
    """Files and folders directly in folder that its README never names."""
    lowered = text.lower()
    left = []
    for entry in sorted(os.listdir(folder)):
        if entry.lower() == "readme.md" or entry.startswith(".") or entry in skip:
            continue
        if entry.lower() not in lowered and urllib.parse.quote(entry).lower() not in lowered:
            left.append(entry + ("/" if (folder / entry).is_dir() else ""))
    return left


def check_folders(root: Path, config: dict, report: Report) -> None:
    names = [name for name in config["contract_dirs"] if (root / name).is_dir()]
    report.section("FOLDERS")
    readme = root / "README.md"
    if readme.is_file():
        for heading in status_headings(read(readme))[:3]:
            report.warn(f'README.md has a status heading, "{heading[:70]}". A description that carries a status drifts: '
                        f"move it to {config['now']} or the log, and leave a pointer (B2)")
    limit = config["budgets"]["router_lines"]
    # Folders whose content is meant to be unlisted: one folder per task, an unsorted pile, generated reports.
    open_ended = {*config["work_dirs"], *config["unprocessed_dirs"], *config["generated_dirs"], *config.get("internal_dirs", [])}
    for name in names:
        readme = root / name / "README.md"
        if not readme.is_file():
            report.warn(f"{name}/ has no README.md that states its job (A5)")
            continue
        text = read(readme)
        lines = len(text.splitlines())
        if lines > limit:
            over(report, config, f"{name}/README.md", f"{name}/README.md: {lines} lines; a router stays under {limit} (A4)", hard=False)
        else:
            report.ok(f"{name}/README.md: {lines} lines")
        for heading in status_headings(text)[:2]:
            report.warn(f'{name}/README.md has a status heading, "{heading[:70]}" (B2)')
        if name in open_ended:
            continue
        skip = {Path(d).name for d in (*config["archive_dirs"], *open_ended) if Path(d).parent.as_posix() == name}
        left = orphans(root / name, text, skip)
        if left:
            report.warn(f"{name}/README.md does not name {len(left)} of what is in its folder: {', '.join(left[:8])}"
                        f"{' ...' if len(left) > 8 else ''}. Nobody will find what the router does not list (A4)")


def git_ignored(root: Path, paths: list[str]) -> set[str] | None:
    """The paths, relative to root, that git ignores. None when git cannot tell: no git, or no repository.

    Git knows every .gitignore, also those in the folders above root, and does not count a file that is
    already committed as ignored."""
    try:
        done = subprocess.run(["git", "-C", str(root), "check-ignore", "-z", "--stdin"],  # -z works only with --stdin
                              input="\0".join(paths).encode("utf-8"), capture_output=True, timeout=10)
    except (OSError, subprocess.SubprocessError):
        return None
    if done.returncode not in (0, 1):
        return None
    return {path.decode("utf-8", "replace") for path in done.stdout.split(b"\0") if path}


def git_refusal(root: Path) -> str | None:
    """Why git gives no answer in a folder that is in a repository: git is not installed, or it does not trust a
    folder that belongs to another user, as on a network drive. None when it answers, or when there is no repository."""
    if not any((folder / ".git").exists() for folder in (root, *root.parents)):
        return None
    try:
        done = subprocess.run(["git", "-C", str(root), "rev-parse", "--is-inside-work-tree"], capture_output=True, timeout=10)
    except (OSError, subprocess.SubprocessError) as error:
        return f"git did not start ({type(error).__name__})"
    if done.returncode == 0:
        return None
    said = done.stderr.decode("utf-8", "replace").strip().splitlines()
    return said[0].removeprefix("fatal: ") if said else f"exit code {done.returncode}"


def gitignore_lines(root: Path) -> list[str] | None:
    """The lines of every .gitignore from root up to the top of its repository (only root's own outside one).
    None when there is no .gitignore."""
    files = [folder / ".gitignore" for folder in repo_chain(root) if (folder / ".gitignore").is_file()]
    return [line.strip() for f in files for line in read(f).splitlines()] if files else None


def is_env(name: str) -> bool:
    return not NOT_SECRET.match(name) and (name == ".env" or name.startswith(".env.") or name.endswith(".env"))


def key_by_name(path: Path, size: int) -> bool:
    """A file whose name says that it holds a key; the rule of survey.py, plus text files named for keys."""
    name = path.name
    if NOT_SECRET.match(name) or is_env(name):
        return False
    if CODE_SECRET.search(name) or (name.lower().endswith(".key") and size < 16 * 1024) or KEY_TEXT_NAME.search(name):
        return True
    return bool(SECRET.search(name)) and path.suffix.lower() not in CODE_SUFFIXES | {".md", ".html"}


def find_keys(root: Path, config: dict) -> tuple[list[str], list[str], list[str]]:
    """Files under root, in every folder: .env files; files named like keys; files whose text holds the shape of a key.
    Content is read only from small text files, and never printed."""
    env, named, shaped = [], [], []
    quiet = {root / name for name in (*config["generated_dirs"], *config["unprocessed_dirs"])}
    for f in walk(root, SKIP_ALWAYS):
        rel = f.relative_to(root).as_posix()
        try:
            size_bytes = f.stat().st_size
        except OSError:
            continue
        if is_env(f.name):
            env.append(rel)
            continue
        if key_by_name(f, size_bytes):
            named.append(rel)
            continue
        if (f.suffix.lower() in SCAN_SUFFIXES and size_bytes <= SCAN_LIMIT and not NOT_SECRET.match(f.name)
                and not any(folder in f.parents for folder in quiet)):
            try:
                if holds_key(read(f)):
                    shaped.append(rel)
            except OSError:
                continue
    return env, named, shaped


def check_gitignores(root: Path, report: Report) -> None:
    """Two ways a .gitignore pattern stops working without a sign: a comment on the same line,
    and a folder that moved away from the path the pattern names (F1, F5)."""
    files = [folder / ".gitignore" for folder in repo_chain(root)[1:] if (folder / ".gitignore").is_file()]
    files += [f for f in walk(root, SKIP_ALWAYS) if f.name == ".gitignore"]
    commented, moved_from = [], []
    for f in files:
        for number, line in enumerate(read(f).splitlines(), 1):
            s = line.strip()
            if not s or s.startswith("#"):
                continue
            where = os.path.relpath(f, root).replace("\\", "/")
            if re.search(r"(?<!\\)\s#", s):
                commented.append(f"{where}:{number}  {s[:60]}")
                continue
            body = s.strip("/")
            if (s.startswith("!") or "/" not in body or re.search(r"[*?\[\]]", body)
                    or root not in (f.parent, *f.parent.parents)):
                continue
            if not (f.parent / body).exists():
                moved_from.append((f.parent, body, f"{where}:{number}"))
    if commented:
        report.fail(f"{len(commented)} .gitignore line{'' if len(commented) == 1 else 's'} with a comment after the pattern. "
                    f"Git reads the comment as part of the pattern, which then matches nothing. Put the comment on its own line (F1)")
        for item in commented[:10]:
            report.note(f"comment on the line  {item}")
    if not moved_from:
        return
    tails: dict[str, list[str]] = {}
    for folder, dirs, names in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP_ALWAYS]
        rel = Path(folder).relative_to(root).as_posix()
        for entry in (*dirs, *names):
            path = f"{rel}/{entry}" if rel != "." else entry
            tails.setdefault(entry.lower(), []).append(path)
    found = []
    for base, body, where in moved_from:
        prefix = Path(os.path.relpath(base, root)).as_posix()
        own = f"{prefix}/{body}" if prefix != "." else body
        last = body.split("/")[-1].lower()
        for path in tails.get(last, []):
            if path.lower().endswith("/" + body.lower()) and path.lower() != own.lower():
                found.append((path, body, where))
    if not found:
        return
    ignored = git_ignored(root, [path for path, _, _ in found])
    for path, body, where in found:
        if ignored is not None and path in ignored:
            continue
        report.warn(f"{where} ignores {body}, which is not there; {path} is, and git "
                    f"{'does not ignore it' if ignored is not None else 'may not ignore it'}. The folder was moved: "
                    f"change the pattern and confirm with git check-ignore -v (F5)")


def check_safety(root: Path, config: dict, report: Report) -> None:
    report.section("SAFETY")
    check_gitignores(root, report)
    refusal = git_refusal(root)
    if refusal:
        report.warn(f"git gave no answer in this repository: {refusal}. So this check cannot tell which files git takes, and a "
                    f"key named below may be in a commit already. Run git status here: it says what to do. Then check again (E5)")
    env, named, shaped = find_keys(root, config)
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
    others = sorted(set(named) | set(shaped))
    if others:
        ignored = git_ignored(root, others)
        if ignored is None:
            for rel in others[:20]:
                why = "holds what looks like a key" if rel in shaped else "is named like a key file"
                (report.warn if rel in shaped else report.note)(
                    f"{rel} {why}. Never upload it; list it in .gitignore"
                    f"{'' if refusal else ' before the folder becomes a git repository'} (F1)")
        else:
            left = [rel for rel in others if rel not in ignored]
            for rel in left[:20]:
                if rel in shaped:
                    report.fail(f"{rel} holds what looks like a key, and git does not ignore it. List it in .gitignore; "
                                f"if it was ever committed, take it out of git and change the key (F1)")
                else:
                    report.warn(f"{rel} is named like a key file, and git does not ignore it (F1)")
            if len(others) > len(left):
                report.ok(f"{len(others) - len(left)} other file{'' if len(others) - len(left) == 1 else 's'} that hold "
                          f"or look like keys {'is' if len(others) - len(left) == 1 else 'are'} ignored by git")
        if len(others) > 20:
            report.note(f"... and more: {len(others)} files in all")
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
        listed = config["keep_out_list"]
        cloned = "" if listed not in (git_ignored(root, [listed]) or set()) else (
            " Git ignores it, so a copy made with git never holds it: write it here, or bring it from the owner's computer.")
        report.warn(f"no keep-out list at {listed}: keep_out.py checks nothing, so no text leaves from here (F3, E5).{cloned}")
    check_push_rule(root, report)
    if not env and not others and not keep.is_file() and config["level"] < 3:
        report.ok("no .env, no key files and no keep-out list to protect")


def check_push_rule(root: Path, report: Report) -> None:
    """Whether a rule of Claude Code holds a push until a person answers. In auto mode it may push to the repository
    it works in, the main branch included, without asking (E3). A note only: the server may protect the branch."""
    if not any((root / name).exists() for name in (*CLAUDE_FILES, ".claude")) or not git_lines(root, "remote"):
        return
    files = [root / ".claude" / name for name in ("settings.json", "settings.local.json")]
    for path in (*files, *(folder / "settings.json" for folder in config_dirs())):
        try:
            data = json.loads(read(path))
            rules = data.get("permissions") or {}
            held = [*(rules.get("ask") or []), *(rules.get("deny") or []), (data.get("hooks") or {}).get("PreToolUse")]
        except (OSError, ValueError, AttributeError, TypeError):
            continue
        if "git push" in json.dumps(held):
            return
    report.note("no permission rule or hook of Claude Code names git push. In auto mode it may push to the main branch "
                "without asking: add the rules of templates/.claude/settings.json, and protect the branch on the server (E3)")


def not_in_this_copy(root: Path, config: dict) -> list[str]:
    """In a cloud copy: the keep-out list and the internal folders that git ignores and that hold nothing here but a
    README. The check would otherwise read as if they had been looked at (E5)."""
    if os.environ.get("CLAUDE_CODE_REMOTE") != "true" or config["level"] < 3:
        return []
    listed, folders = config["keep_out_list"], config.get("internal_dirs", [])
    ignored = git_ignored(root, [listed, *(f"{name}/any-file" for name in folders)]) or set()
    missing = [listed] if listed in ignored and not (root / listed).is_file() else []
    for name in folders:
        folder = root / name
        held = [f for f in folder.rglob("*") if f.is_file() and f.name.lower() != "readme.md"] if folder.is_dir() else []
        if f"{name}/any-file" in ignored and not held:
            missing.append(f"{name}/")
    return missing


def inherited(root: Path) -> tuple[list[tuple[str, int]], list[tuple[str, str]]]:
    """What Claude Code loads at session start from outside the project, with a rough token count:
    the CLAUDE.md files of every folder above it (its AGENTS.md files, when no CLAUDE.md is in the
    folder or above), the global CLAUDE.md and the global rules folder beside it. See references/layers.md.
    Also returns the texts."""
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
    settings = Path(home) if home else Path.home() / ".claude"
    user = settings / "CLAUDE.md"
    if user.is_file() and user.resolve() not in {path.resolve() for path in found}:
        found.append(user)
        try:
            names.append("~/" + user.relative_to(Path.home()).as_posix())
        except ValueError:
            names.append(user.as_posix())
    rows, texts = [], []
    for path, name in zip(found, names):
        try:
            text = read(path)
        except OSError:
            continue
        rows.append((name, measure(text)[2]))
        texts.append((name, text))
    rules = []
    for path in sorted((settings / "rules").rglob("*.md")):
        try:
            text = read(path)
        except OSError:
            continue
        if not re.match(r"---\s*\n(?:(?!---).*\n)*?paths\s*:", text):  # with "paths" a rule loads on demand
            rules.append((label(path), text))
    if rules:
        rows.append((f"{label(settings / 'rules')}/ ({len(rules)} file{'' if len(rules) == 1 else 's'})",
                     sum(measure(text)[2] for _, text in rules)))
        texts += rules
    return rows, texts


def git_lines(root: Path, *args: str) -> list[str] | None:
    """The output of a git command in root, split on NUL or newlines. None when git cannot answer."""
    try:
        done = subprocess.run(["git", "-C", str(root), *args], capture_output=True, timeout=20)
    except (OSError, subprocess.SubprocessError):
        return None
    if done.returncode != 0:
        return None
    out = done.stdout.decode("utf-8", "replace")
    return [part for part in re.split(r"[\0\n]", out) if part]


def check_history(root: Path, config: dict, report: Report, today: datetime.date) -> None:
    """In a git repository: which system files and folder contracts are in no commit, and how old the last
    commit is. A commit is a snapshot kept on this computer; it uploads nothing (F4, references/git-for-owners.md)."""
    if git_lines(root, "rev-parse", "--is-inside-work-tree") != ["true"]:
        return
    report.section("HISTORY")
    names = [config["entry"], *config["pointers"], config["now"], config["log"], config["task_list"], "harness.json",
             "memory/decisions.md"]
    wanted = [name for name in names if (root / name).is_file()]
    for folder in config["contract_dirs"]:
        if (root / folder).is_dir() and folder not in {*config["work_dirs"], *config.get("internal_dirs", [])}:
            wanted += [f.relative_to(root).as_posix() for f in walk(root / folder, SKIP_ALWAYS)]
    tracked = set(git_lines(root, "ls-files", "-z", "--", ".") or [])
    ignored = git_ignored(root, wanted) or set()
    loose = [name for name in dict.fromkeys(wanted) if name not in tracked and name not in ignored]
    if loose:
        report.note(f"{len(loose)} system file{'' if len(loose) == 1 else 's'} in no commit: {', '.join(loose[:6])}"
                    f"{' ...' if len(loose) > 6 else ''}. Without a commit there is no earlier version to go back to. "
                    f"A commit stays on this computer; only a push uploads (F4)")
    last = git_lines(root, "log", "-1", "--format=%cs")
    if not last:
        report.note("the repository has no commit yet (F4)")
        return
    when = parse_date(last[0])
    days = (today - when).days if when else 0
    if days > 30:
        report.note(f"the last commit is from {when.isoformat()}, {days} days ago: work since then has no snapshot (F4)")
    elif not loose:
        report.ok(f"every system file is in a commit; the last is from {last[0]}")


def paragraphs(text: str) -> list[tuple[int, str]]:
    """Paragraphs of at least 200 characters, with the line they start on and their spaces made even."""
    found, block, start = [], [], 0
    for number, line in enumerate(text.splitlines() + [""], 1):
        if line.strip():
            if not block:
                start = number
            block.append(line.strip())
        elif block:
            joined = re.sub(r"\s+", " ", " ".join(block))
            if len(joined) >= 200:
                found.append((start, joined))
            block = []
    return found


def shared_paragraphs(ours: list[tuple[str, str]], theirs: list[tuple[str, str]]) -> list[str]:
    """Paragraphs that stand both in a project file and in a file loaded from outside the project."""
    seen: dict[str, str] = {}
    for name, text in theirs:
        for start, para in paragraphs(text):
            seen.setdefault(para, f"{name}:{start}")
    return [f"{name}:{start} and {seen[para]}" for name, text in ours for start, para in paragraphs(text) if para in seen]


def config_dirs() -> list[Path]:
    """The folders where Claude Code keeps its settings: CLAUDE_CONFIG_DIR, ~/.claude and ~/.claude-* (a second account)."""
    found = []
    given = os.environ.get("CLAUDE_CONFIG_DIR")
    if given and Path(given).is_dir():
        found.append(Path(given))
    home = Path.home()
    try:
        found += sorted(p for p in home.iterdir() if p.is_dir() and (p.name == ".claude" or p.name.startswith(".claude-")))
    except OSError:
        pass
    unique = []
    for path in found:
        if path.resolve() not in {p.resolve() for p in unique}:
            unique.append(path)
    return unique


def hook_files(settings: Path, events: tuple[str, ...]) -> list[tuple[str, str]]:
    """(event, command) for the hooks of a settings file on the given events."""
    try:
        data = json.loads(read(settings))
    except (OSError, ValueError):
        return []
    rows = []
    for event in events:
        for group in (data.get("hooks") or {}).get(event, []) or []:
            for hook in group.get("hooks", []) or []:
                if hook.get("type") == "command" and hook.get("command"):
                    rows.append((event, hook["command"]))
    return rows


def printed_file(command: str, base: Path) -> Path | None:
    """The text file a hook command prints, when the command names one that exists: `cat ~/style.md`.
    A command that only echoes a sentence prints no file, even when the sentence names one."""
    if re.match(r"\s*echo\b", command):
        return None
    for token in re.findall(r"[\"']([^\"']+\.(?:md|txt))[\"']|(\S+\.(?:md|txt))\b", command):
        raw = next(t for t in token if t)
        raw = raw.replace("$HOME", str(Path.home())).replace("${HOME}", str(Path.home()))
        raw = raw.replace("$CLAUDE_PROJECT_DIR", str(base)).replace("${CLAUDE_PROJECT_DIR}", str(base))
        path = Path(os.path.expanduser(raw))
        if not path.is_absolute():
            path = base / path
        if path.is_file():
            return path
    return None


def label(path: Path) -> str:
    try:
        return "~/" + path.relative_to(Path.home()).as_posix()
    except ValueError:
        return path.as_posix()


def measure_hooks(settings: Path, name: str, root: Path, rows: list, texts: list, per_message: dict, report: Report) -> int:
    """Measure the files that the hooks of one settings file print. Returns how many hook commands print
    something that cannot be measured without running them."""
    if not settings.is_file():
        return 0
    unmeasured = 0
    for event, command in hook_files(settings, ("SessionStart", "UserPromptSubmit")):
        printed = printed_file(command, root)
        if printed is None:
            unmeasured += "check.py" not in command  # the harness check prints its brief report, which is short
            continue
        text = read(printed)
        cost = measure(text)[2]
        texts.append((label(printed), text))
        if event == "UserPromptSubmit":
            per_message[name] = per_message.get(name, 0) + cost
            report.note(f"{label(settings)}: a hook adds {label(printed)} to every message, about {cost:,} tokens")
        else:
            rows.append((f"{label(printed)} (printed by a hook at session start)", cost))
    return unmeasured


def layers(root: Path, report: Report) -> tuple[list[tuple[str, int]], list[tuple[str, str]]]:
    """What Claude Code adds at session start beside the project's files, by settings folder: the global
    CLAUDE.md, the project's memory index, the text of hooks that print a file, plugins with hooks and the
    descriptions of skills. Names and sizes only. Returns the rows of START and the texts read, for the
    duplicate check."""
    report.section("LAYERS")
    rows, texts = [], []
    dirs = config_dirs()
    if not dirs:
        report.note("no Claude Code settings folder found (CLAUDE_CONFIG_DIR, ~/.claude, ~/.claude-*)")
    per_message: dict[str, int] = {}
    encoded = re.sub(r"[^A-Za-z0-9]", "-", str(root))
    for folder in dirs:
        name = label(folder)
        report.note(f"settings folder {name}")
        memory = folder / "projects" / encoded / "memory" / "MEMORY.md"
        if not memory.is_file() and (folder / "projects").is_dir():
            match = [p for p in (folder / "projects").iterdir() if p.name.lower() == encoded.lower()]
            memory = match[0] / "memory" / "MEMORY.md" if match else memory
        if memory.is_file():
            text = read(memory)
            rows.append((f"{name} memory index of this project", measure(text)[2]))
            texts.append((label(memory), text))
        counted = measure_hooks(folder / "settings.json", name, root, rows, texts, per_message, report)
        if counted:
            report.note(f"{name}/settings.json: {counted} hook command{'' if counted == 1 else 's'} at session start or on "
                        f"every message whose output cannot be measured without running {'it' if counted == 1 else 'them'}")
        plugins = sorted({p.parent.parent.name for p in (folder / "plugins").glob("**/hooks/hooks.json")
                          if "SessionStart" in read(p)}) if (folder / "plugins").is_dir() else []
        if plugins:
            report.note(f"{name}: plugins with a session-start hook: {', '.join(plugins[:10])}")
        skills = list((folder / "skills").glob("*/SKILL.md")) if (folder / "skills").is_dir() else []
        if skills:
            cost = 0
            for skill in skills:
                head = read(skill)[:4000]
                found = re.search(r"^description:\s*(.+?)(?=^\w[\w-]*:|^---)", head, re.M | re.S)
                cost += measure(found.group(1)[:1536] if found else "")[2]
            rows.append((f"{name} descriptions of {len(skills)} personal skills", cost))
    for settings_file in (root / ".claude" / "settings.json", root / ".claude" / "settings.local.json"):
        measure_hooks(settings_file, "this project", root, rows, texts, per_message, report)
    local = list((root / ".claude" / "skills").glob("*/SKILL.md"))
    if local:
        report.note(f"{len(local)} project skills in .claude/skills/: their descriptions load every session")
    if len(dirs) > 1 and len(set(per_message.get(label(d), 0) for d in dirs)) > 1:
        report.warn("the settings folders differ in what they add to every message: "
                    + ", ".join(f"{label(d)} {per_message.get(label(d), 0):,} tokens" for d in dirs)
                    + ". A session started with one account gets other instructions than with the other (B1)")
    for name, cost in per_message.items():
        rows.append((f"{name}: text a hook adds to every message", cost))
    return rows, texts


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
    parser.add_argument("--layers", action="store_true",
                        help="also measure what Claude Code adds at session start: settings folders, hooks, plugins, skills, memory")
    parser.add_argument("--referrers", metavar="PATH", help="list the files that mention PATH, then stop")
    args = parser.parse_args()
    today = datetime.date.today()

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
    check_exceptions(config, report, today)
    check_state(root, config, guessed, report, today)
    check_links(root, config, report)
    check_work(root, config, report)
    check_folders(root, config, report)
    check_safety(root, config, report)
    check_history(root, config, report, today)
    total = sum(cost for _, cost in report.start)
    above, outside = inherited(root)
    extra: list[tuple[str, int]] = []
    if args.layers:
        extra, more = layers(root, report)
        outside += more
    ours = [(name, read(root / name)) for name in (config["entry"], *config["pointers"]) if (root / name).is_file()]
    shared = shared_paragraphs(ours, outside)
    if shared:
        report.section("LAYERS" if not args.layers else "LAYERS, ONE HOME")
        for pair in shared[:10]:
            report.warn(f"the same paragraph stands in {pair}. One home: keep it in one layer and let the other point "
                        f"to it, or drop it (B1, references/layers.md)")
    failed = report.fails or (args.strict and report.warns)
    above_total = sum(cost for _, cost in above)
    extra_total = sum(cost for _, cost in extra)
    report.metrics["start_tokens"] = total
    absent = not_in_this_copy(root, config)
    if args.json:
        print(json.dumps({"root": str(root), "checked": True, "guessed": guessed, "level": config["level"],
                          "failed": report.fails, "warnings": report.warns,
                          "session_start_tokens": total, "session_start": report.start,
                          "inherited_tokens": above_total, "inherited": above,
                          "layers_tokens": extra_total, "layers": extra, "not_in_this_copy": absent,
                          "metrics": report.metrics, "lines": report.lines},
                         indent=2, ensure_ascii=False))
        return 1 if failed else 0
    report.print()
    parts = " + ".join(f"{name} {cost:,}" for name, cost in report.start)
    print(f"\nSUMMARY  {report.fails} failed, {report.warns} warnings. {'Fix the failures.' if report.fails else 'No failures.'}")
    if absent:
        print(f"CLOUD    this is a cloud copy, and git does not bring the internal files: {', '.join(absent)} "
              f"{'is' if len(absent) == 1 else 'are'} not here. A task that needs them stops and says so."
              + (f" A text written here is not checked against the keep-out list: its verdict stays "
                 f"\"waiting: keep-out check\" (E5, F3)" if config["keep_out_list"] in absent else ""))
    print(f"START    every session reads about {total:,} tokens before its task: {parts}")
    if above:
        parts = " + ".join(f"{name} {cost:,}" for name, cost in above)
        print(f"ABOVE    Claude Code also loads about {above_total:,} tokens from outside this folder, "
              f"{total + above_total:,} in all: {parts} (references/layers.md)")
    if args.layers:
        parts = " + ".join(f"{name} {cost:,}" for name, cost in extra) or "nothing more found"
        print(f"LAYERS   with what the tool adds, about {total + above_total + extra_total:,} tokens before the first "
              f"message: {parts}")
    elif not args.brief:
        print("         Hooks, plugins, skills and the tool's memory are not counted: run with --layers to measure them.")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
