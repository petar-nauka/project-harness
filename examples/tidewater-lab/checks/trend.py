#!/usr/bin/env python3
"""Which way the harness is going, Project Harness standard 0.4.

    python trend.py                 compare today with the last record and with a month ago
    python trend.py --save          the same, then add today's record (at most one a day)
    python trend.py --brief         print only what grew (for a session-start hook)
    python trend.py --root DIR      another project folder
    python trend.py --save --cloud  keep the record in a cloud copy too (for the monthly upkeep)

A budget tells when a file has passed its line; it does not tell that the file is heading there. This
script runs check.py (from its own folder) with --json, keeps a few numbers per day in
.harness/history.jsonl in the project, and says what changed: "AGENTS.md +12.0 KB in 3 weeks".

It writes nothing without --save, and with --save it writes only that one file, which is small and
belongs in git. In a cloud copy (CLAUDE_CODE_REMOTE is "true") --save compares and does not write:
each branch would add its own line, and the branches would conflict when they are merged. One run that
works alone, such as the monthly upkeep, adds --cloud. Exit code 0; 2 when check.py could not be run. Standard library only.
"""

from __future__ import annotations

import argparse
import datetime
import json
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
HISTORY = Path(".harness") / "history.jsonl"
FIELDS = {  # metric: (label, unit, change worth a line in --brief)
    "entry_kb": ("entry file", "KB", 1.0),
    "now_kb": ("open items", "KB", 1.0),
    "log_kb": ("log", "KB", 5.0),
    "start_tokens": ("read at session start", "tokens", 500),
    "broken_links": ("broken links", "", 1),
    "failed": ("failures", "", 1),
    "warnings": ("warnings", "", 1),
}

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass


def today_record(root: Path) -> dict | None:
    done = subprocess.run([sys.executable, str(HERE / "check.py"), "--root", str(root), "--json"],
                          capture_output=True, text=True, encoding="utf-8")
    try:
        report = json.loads(done.stdout)
    except ValueError:
        return None
    if not report.get("checked"):
        return None
    record = {"date": datetime.date.today().isoformat()}
    record.update({key: value for key, value in report.get("metrics", {}).items() if key in FIELDS})
    record["failed"], record["warnings"] = report.get("failed", 0), report.get("warnings", 0)
    return record


def load(path: Path) -> list[dict]:
    if not path.is_file():
        return []
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        try:
            row = json.loads(line)
        except ValueError:
            continue
        if isinstance(row, dict) and "date" in row:
            rows.append(row)
    return sorted(rows, key=lambda row: str(row["date"]))  # a merge of two branches can leave them out of order


def age(then: str, now: str) -> str:
    days = (datetime.date.fromisoformat(now) - datetime.date.fromisoformat(then)).days
    if days < 14:
        return f"{days} day{'' if days == 1 else 's'}"
    if days < 60:
        return f"{round(days / 7)} weeks"
    return f"{round(days / 30)} months"


def changes(old: dict, new: dict, brief: bool) -> list[str]:
    found = []
    for key, (name, unit, step) in FIELDS.items():
        if key not in old or key not in new:
            continue
        delta = new[key] - old[key]
        if not delta or (brief and (delta < step)):
            continue
        number = f"{delta:+.1f}" if isinstance(delta, float) else f"{delta:+,}"
        found.append(f"{name} {number}{' ' + unit if unit else ''}")
    return found


def main() -> int:
    parser = argparse.ArgumentParser(description="Which way the harness is going.")
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--save", action="store_true", help="add today's record to .harness/history.jsonl")
    parser.add_argument("--brief", action="store_true", help="print only what grew")
    parser.add_argument("--cloud", action="store_true", help="with --save: keep the record in a cloud copy too")
    args = parser.parse_args()
    root = args.root.absolute()

    record = today_record(root)
    if record is None:
        print("Project Harness trend: check.py gave no report, so nothing was compared.")
        return 2
    path = root / HISTORY
    rows = [row for row in load(path) if row["date"] < record["date"]]
    lines = []
    if rows:
        last = rows[-1]
        found = changes(last, record, args.brief)
        if found:
            lines.append(f"since {last['date']} ({age(last['date'], record['date'])}): " + ", ".join(found))
        month = [row for row in rows if (datetime.date.fromisoformat(record["date"])
                                         - datetime.date.fromisoformat(row["date"])).days >= 28]
        if month and month[-1] is not last:
            found = changes(month[-1], record, args.brief)
            if found:
                lines.append(f"since {month[-1]['date']} ({age(month[-1]['date'], record['date'])}): " + ", ".join(found))
    elif not args.brief:
        lines.append("no earlier record to compare with" + ("" if args.save else "; run with --save to keep one"))
    for line in lines:
        print(f"TREND    {line}")
    if args.save and os.environ.get("CLAUDE_CODE_REMOTE") == "true" and not args.cloud:
        if not args.brief:
            print("TREND    this is a cloud copy, so today's record was not added; --cloud adds it")
    elif args.save and not any(row["date"] == record["date"] for row in load(path)):
        path.parent.mkdir(exist_ok=True)
        with path.open("a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
        if not args.brief:
            print(f"TREND    today's record added to {HISTORY.as_posix()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
