#!/usr/bin/env python3
"""Self-test of the Project Harness scripts. Run it after changing a script or a template.

    python scripts/selftest.py

It builds projects at the three levels and with another naming set, builds the messy example
folder, and runs the checks on all of them, on the filled example and on this repository. Everything happens in a
temporary folder that is removed at the end. Exit code 0 if every expectation holds.
Standard library only.
"""

from __future__ import annotations

import base64
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
os.environ.pop("CLAUDE_CODE_REMOTE", None)  # the same result on a computer and in a cloud session
failed = []


def run(*args: str, cwd: Path | None = None, env: dict | None = None) -> tuple[int, str]:
    done = subprocess.run([sys.executable, *args], cwd=cwd, env=env, capture_output=True, text=True, encoding="utf-8")
    return done.returncode, done.stdout + done.stderr


def expect(name: str, ok: bool, detail: str = "") -> None:
    print(f"  {'ok  ' if ok else 'FAIL'}  {name}")
    if not ok:
        failed.append(name)
        if detail:
            print("        " + detail.strip().replace("\n", "\n        ")[-600:])


def git_repo(folder: Path) -> None:
    """A git repository in folder; without git, only the .git folder that marks one."""
    try:
        if subprocess.run(["git", "init", "-q", str(folder)], capture_output=True).returncode == 0:
            return
    except OSError:
        pass
    (folder / ".git").mkdir(exist_ok=True)


def has_git() -> bool:
    try:
        return subprocess.run(["git", "--version"], capture_output=True).returncode == 0
    except OSError:
        return False


def project(folder: Path, files: dict[str, str], harness: dict | None = None) -> Path:
    """A small project: an entry file and the files given; harness.json when given."""
    folder.mkdir(parents=True, exist_ok=True)
    files = {"AGENTS.md": "# Test\n\nRules here.\n", **files}
    for name, text in files.items():
        path = folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    if harness is not None:
        (folder / "harness.json").write_text(json.dumps(harness), encoding="utf-8")
    return folder


def check_lines(scripts: Path, root: Path, *extra: str, env: dict | None = None) -> tuple[int, list[str], str]:
    code, out = run(str(scripts / "check.py"), "--root", str(root), "--json", *extra, env=env)
    try:
        report = json.loads(out)
    except ValueError:
        return code, [], out
    return code, [f"{kind} {text}" for kind, text in report.get("lines", [])], out


def field_checks(work: Path, scripts: Path, env: dict) -> None:
    """The checks added after a migration of a large working project (field notes 34 to 47)."""
    git = has_git()
    today = __import__("datetime").date.today()

    # Open and done marks in the wrong file; a task list with a finished task; a large file no role declares.
    root = project(work / "marks", {
        "NOW.md": "# Now\n\n- [ ] still to do\n- [x] done already\n",
        "LOG.md": "# Log\n\n## 2026-11-01\n\n- did one thing\n- [ ] left open in the log\n",
        "TASKS.md": "# Tasks\n\n" + "".join(f"- [x] step {i}\n" for i in range(40)),
        "HANDOFF.md": "# Handoff\n\n" + "old notes\n" * 2600,
        "README.md": "# Marks\n\n## Status (2026-07-30)\n\nAll fine.\n",
    })
    code, lines, out = check_lines(scripts, root)
    text = "\n".join(lines)
    expect("check warns about a finished item in the list of what is open (B3)", "finished item" in text, text or out)
    expect("check warns about an item marked open in the log (B3)", "marked open in the log" in text, text or out)
    expect("check finds TASKS.md and warns about a finished task left in it", "TASKS.md: 40 ticked" in text, text or out)
    expect("check warns about a large root file that no role declares (B2)", "HANDOFF.md" in text and "no role declares" in text,
           text or out)
    expect("check warns about a status heading in README.md (B2)", "status heading" in text, text or out)

    # Written exceptions: rule A1, and a review date that has passed (A3, G3).
    root = project(work / "a1", {"CLAUDE.md": "# Claude only\n\nRules.\n", "NOW.md": "# Now\n"}, {
        "entry": "CLAUDE.md", "pointers": [], "exceptions": [
            {"file": "CLAUDE.md", "rule": "A1", "reason": "only Claude reads the rules", "date": "2026-12-08",
             "review_by": "2099-01-01"},
            {"file": "NOW.md", "reason": "test", "date": "2026-01-01", "review_by": "2026-02-01"}]})
    (root / "AGENTS.md").unlink()
    code, lines, out = check_lines(scripts, root)
    text = "\n".join(lines)
    expect("check takes a written exception to rule A1 as a choice, not a warning",
           not any(line.startswith("warn the entry file is") for line in lines) and "Written exception: only Claude" in text,
           text or out)
    expect("check warns when the review date of an exception has passed", "was to be reviewed by 2026-02-01" in text, text or out)
    expect("an exception to rule A1 does not excuse a budget", '"rule": "A1"' not in json.dumps(
        [l for l in lines if "over the budget" in l]), text or out)

    # A link written inside inline code is an example; links in generated folders are counted apart.
    root = project(work / "code-links", {
        "AGENTS.md": "# Test\n\nA link is written `[text](missing.md)`. Real: [now](NOW.md).\n",
        "NOW.md": "# Now\n",
        "output/report.md": "# Report\n\n[old](gone.xlsx)\n",
    }, {"generated_dirs": ["output"]})
    code, lines, out = check_lines(scripts, root)
    text = "\n".join(lines)
    expect("check does not take a link inside inline code for a broken link", "FAIL" not in text and "missing.md" not in text,
           text or out)
    expect("check counts broken links in generated folders apart, as a note",
           "1 broken links in folders that scripts write again" in text and code == 0, text or out)

    # A word in code that names a knowledge file is better a link; a folder whose router misses a file.
    root = project(work / "router", {
        "AGENTS.md": "# Test\n\nThe price rule holds (`pricing`).\n",
        "NOW.md": "# Now\n",
        "memory/pricing.md": "# Pricing decisions\n",
        "memory/README.md": "# Memory\n\nNothing listed here.\n",
    }, {"contract_dirs": ["memory"]})
    code, lines, out = check_lines(scripts, root)
    text = "\n".join(lines)
    expect("check notes a word in code that names a knowledge or memory file", "`pricing` in AGENTS.md names memory/pricing.md"
           in text, text or out)
    expect("check warns about a file that its folder's README does not name", "does not name 1" in text and "pricing.md" in text,
           text or out)

    # Keys: in any folder, by name and by their shape; .gitignore patterns that stopped working.
    key = "sk-" + "a1B2" * 8
    root = project(work / "keys", {
        "NOW.md": "# Now\n",
        "_archive/old/tool/.env": "KEY=1\n",
        "API-shop.txt": "see the vault\n",
        "notes/local-model.txt": f"token = {key}\n",
        "_archive/advisor/data/rows.csv": "a,b\n",
        ".gitignore": "advisor/data/\ncache/  # 50 MB\n",
    })
    if git:
        git_repo(root)
    code, lines, out = check_lines(scripts, root)
    text = "\n".join(lines)
    expect("check finds a .env two folders down", "_archive/old/tool/.env" in text, text or out)
    expect("check finds a key by its shape in a text file, without printing it",
           "notes/local-model.txt holds what looks like a key" in text and key not in out, text or out)
    expect("check finds a file named like a key", "API-shop.txt" in text, text or out)
    expect("check fails a .gitignore pattern with a comment on the same line", "comment after the pattern" in text and code == 1,
           text or out)
    if git:
        expect("check warns that a .gitignore pattern lost its folder to a move (F5)",
               "ignores advisor/data" in text and "_archive/advisor/data" in text, text or out)
        (root / ".gitignore").write_text(".env\nAPI-*.txt\nnotes/local-model.txt\n_archive/advisor/data/\ncache/\n", encoding="utf-8")
        code, lines, out = check_lines(scripts, root)
        text = "\n".join(lines)
        expect("check passes keys and moved folders once .gitignore covers them",
               code == 0 and "FAIL" not in text and "ignores advisor" not in text, text or out)
        expect("check notes system files that are in no commit (F4)", "in no commit" in text, text or out)

    # The same paragraph in the project and in the global file (B1 across layers).
    shared = ("Explain code in plain words: first what a thing does and why it matters, then the detail. "
              "Explain each term the first time it appears, with one sentence, and use a short example when the idea is abstract.")
    config = work / "config-layers"
    config.mkdir()
    (config / "CLAUDE.md").write_text(f"# Global\n\n{shared}\n", encoding="utf-8")
    (config / "style.md").write_text("Answer in Bulgarian.\n", encoding="utf-8")
    (config / "settings.json").write_text(json.dumps({"hooks": {"UserPromptSubmit": [{"hooks": [
        {"type": "command", "command": f'cat "{(config / "style.md").as_posix()}"'}]}]}}), encoding="utf-8")
    root = project(work / "layers", {"AGENTS.md": f"# Test\n\n{shared}\n", "NOW.md": "# Now\n"})
    layer_env = {**env, "CLAUDE_CONFIG_DIR": str(config)}
    code, lines, out = check_lines(scripts, root, env=layer_env)
    text = "\n".join(lines)
    expect("check warns about a paragraph that stands in the project and in the global file",
           "the same paragraph stands in AGENTS.md:3" in text, text or out)
    code, out = run(str(scripts / "check.py"), "--root", str(root), "--layers", env=layer_env)
    expect("check --layers measures a hook that adds a file to every message", "to every message" in out and "LAYERS" in out, out)

    # A migration backlog: a note while recent, a warning when the review is overdue.
    root = project(work / "backlog", {"NOW.md": "# Now\n",
                                      "BACKLOG.md": "# Backlog of 2026-01-02: open items carried over\n\n- [ ] [NOW:3](x.md) a\n"})
    code, lines, out = check_lines(scripts, root)
    expect("check warns about a migration backlog not reviewed within 30 days",
           any("items left" in line and line.startswith("warn") for line in lines), "\n".join(lines) or out)
    (root / "BACKLOG.md").write_text(f"# Backlog of {today.isoformat()}\n\n- [ ] [NOW:3](NOW.md) a\n", encoding="utf-8")
    code, lines, out = check_lines(scripts, root)
    expect("check notes a recent migration backlog", any("items left" in line and line.startswith("note") for line in lines),
           "\n".join(lines) or out)

    # The names many Claude Code users already have (init.py --names claude-classic).
    classic = work / "classic"
    code, out = run(str(scripts / "init.py"), str(classic), "--level", "2", "--names", "claude-classic")
    expect("init --names claude-classic makes CLAUDE.md the entry file, with NEXT_STEPS.md and PROGRESS.md",
           code == 0 and (classic / "CLAUDE.md").is_file() and not (classic / "AGENTS.md").exists()
           and (classic / "NEXT_STEPS.md").is_file() and (classic / "PROGRESS.md").is_file()
           and "@AGENTS.md" not in (classic / "CLAUDE.md").read_text(encoding="utf-8"), out)
    code, out = run("checks/check.py", "--strict", cwd=classic)
    expect("check passes a claude-classic project with --strict", code == 0, out)

    # The trend: the change since the last record.
    root = project(work / "trend", {"NOW.md": "# Now\n"})
    (root / "checks").mkdir()
    history = root / ".harness"
    history.mkdir()
    (history / "history.jsonl").write_text(json.dumps({"date": "2026-01-01", "entry_kb": 0.0, "now_kb": 0.0,
                                                       "start_tokens": 0, "failed": 0, "warnings": 0}) + "\n", encoding="utf-8")
    (root / "AGENTS.md").write_text("# Test\n\n" + "A rule that every task reads.\n" * 60, encoding="utf-8")
    code, out = run(str(scripts / "trend.py"), "--root", str(root), "--save")
    expect("trend says what grew since the last record and keeps today's",
           code == 0 and "TREND" in out and "entry file +" in out
           and len((history / "history.jsonl").read_text(encoding="utf-8").splitlines()) == 2, out)
    code, out = run(str(scripts / "trend.py"), "--root", str(root), "--save")
    expect("trend keeps at most one record a day",
           len((history / "history.jsonl").read_text(encoding="utf-8").splitlines()) == 2, out)

    # check.py and survey.py find key files by the same names.
    sources = {name: (scripts / name).read_text(encoding="utf-8") for name in ("check.py", "survey.py")}
    for pattern in ("SECRET = ", "CODE_SECRET = ", "NOT_SECRET = "):
        lines_of = {name: [l for l in text.splitlines() if l.startswith(pattern)] for name, text in sources.items()}
        expect(f"check.py and survey.py share {pattern.strip(' =')}", lines_of["check.py"] == lines_of["survey.py"] != [],
               str(lines_of))


def key_shapes(work: Path, scripts: Path, env: dict) -> None:
    """Keys by their shape, in the project and in a text that leaves; the hook after a compaction; the global rules
    folder (field notes 52 to 55). Every key here is invented and put together from pieces, so that no scanner takes
    this file for one that holds a key."""
    part = "q8Zk2Lm9Xw4Rt7Yv1Bn5"

    def token(claims: dict) -> str:
        encode = lambda value: base64.urlsafe_b64encode(json.dumps(value).encode()).decode().rstrip("=")
        return ".".join((encode({"alg": "HS256", "typ": "JWT"}), encode(claims), part * 2))

    keys = {
        "GitHub": "gh" + "p_" + part * 2, "Anthropic": "sk" + "-ant-" + part * 2, "Google": "AI" + "za" + (part * 2)[:35],
        "Stripe": "sk" + "_live_" + part, "Hugging Face": "h" + "f_" + part * 2, "Supabase secret": "sb" + "_secret_" + part,
        "signed token": token({"role": "service_role"}),
        "database address": "postgresql" + "://postgres:" + part + "@db.internal.net:5432/postgres",
        "address without a user": "redis" + "://:" + part + "@cache.internal.net:6379",
        "named with a prefix": "OPENAI_API" + "_KEY=" + part,
    }
    not_keys = {
        "a public token": token({"role": "anon"}), "a variable name": "const apiKey = settings.OPENAI_API" + "_KEY;",
        "a stand-in password": "postgresql" + "://postgres:postgres@localhost:5432/app",
        "a password from a variable": "postgresql" + "://app:$DB_PASS@localhost/app",
        "a placeholder": "postgresql" + "://postgres:[YOUR-PASSWORD]@db.internal.net/app",
        "an example host": "https" + "://ana:" + part + "@example.com/", "a link with a port": "https://site.org:8080/@ana",
    }
    folder = project(work / "key-shapes", {"NOW.md": "# Now\n", "list.txt": "Castellan\n"})
    for name, value in keys.items():
        (folder / "text.md").write_text(f"A draft.\n\nUse {value} for now.\n", encoding="utf-8")
        code, out = run(str(scripts / "keep_out.py"), "--list", "list.txt", "text.md", cwd=folder)
        expect(f"keep_out finds a key and does not print it: {name} (exit 1)",
               code == 1 and "text.md:3: what looks like a key" in out and part not in out, out)
        code, out = run(str(scripts / "check.py"), "--root", str(folder))
        expect(f"check finds a key by its shape: {name}", "text.md holds what looks like a key" in out and part not in out, out)
    for name, value in not_keys.items():
        (folder / "text.md").write_text(f"A draft.\n\nUse {value} for now.\n", encoding="utf-8")
        code, out = run(str(scripts / "keep_out.py"), "--list", "list.txt", "text.md", cwd=folder)
        code_check, out_check = run(str(scripts / "check.py"), "--root", str(folder))
        expect(f"neither script takes {name} for a key", code == 0 and "looks like a key" not in out_check, out + out_check)

    blocks = []
    for name in ("check.py", "keep_out.py"):
        text = (scripts / name).read_text(encoding="utf-8")
        blocks.append(text[text.index("# --- the shape of a key"):text.index("# --- end of the shape of a key")])
    expect("check.py and keep_out.py share the shape of a key", blocks[0] == blocks[1])

    # After a compaction the agent is told to read the "now" file again, by the name it has in this project.
    bash = shutil.which("bash")
    for names, now in (((), "NOW.md"), (("--names", "claude-classic"), "NEXT_STEPS.md")):
        root = work / f"compact-{len(names)}"
        run(str(scripts / "init.py"), str(root), "--level", "1", *names)
        groups = json.loads((root / ".claude" / "settings.json").read_text(encoding="utf-8"))["hooks"]["SessionStart"]
        commands = [g["hooks"][0]["command"] for g in groups if g["matcher"] == "compact"]
        expect(f"the template has a hook for a compacted conversation that names {now}",
               len(commands) == 1 and f"read {now} again" in commands[0], str(commands))
        if bash and sys.platform != "win32" and commands:
            done = subprocess.run([bash, "-c", commands[0]], capture_output=True, text=True)
            expect("that hook prints its line", done.returncode == 0 and now in done.stdout and not done.stderr,
                   done.stdout + done.stderr)
        code, out = run("checks/check.py", "--layers", cwd=root, env=env)
        expect(f"check does not take a hook that only names {now} for one that prints it", "printed by a hook" not in out, out)

    # The global rules folder loads in every project, except rules that name the paths they are for.
    config = work / "config-rules"
    (config / "rules" / "more").mkdir(parents=True)
    root = project(work / "rules", {"NOW.md": "# Now\n"})
    rules_env = {**env, "CLAUDE_CONFIG_DIR": str(config)}
    code, out = run(str(scripts / "check.py"), "--root", str(root), env=rules_env)
    expect("check says nothing about an empty global rules folder", "rules/" not in out, out)
    (config / "rules" / "one.md").write_text("Say what you checked.\n" * 20, encoding="utf-8")
    (config / "rules" / "more" / "two.md").write_text("---\ndescription: x\n---\nKeep it short.\n", encoding="utf-8")
    (config / "rules" / "web.md").write_text("---\npaths:\n  - \"src/**\"\n---\nOnly for the site.\n", encoding="utf-8")
    code, out = run(str(scripts / "check.py"), "--root", str(root), env=rules_env)
    expect("check counts the global rules that load in every session, and not those with paths",
           "ABOVE" in out and "rules/ (2 files)" in out, out)


def unattended(work: Path, scripts: Path, env: dict) -> None:
    """Cloud copies, parallel agents and runs without a person, since 0.4 (field notes 56 to 60)."""
    cloud = {**env, "CLAUDE_CODE_REMOTE": "true"}
    root = work / "unattended"
    run(str(scripts / "init.py"), str(root), "--level", "3", "--owner", "Owner")

    # What holds an action that needs a "yes": which question goes with the repository, and which stays here.
    shared = json.loads((root / ".claude" / "settings.json").read_text(encoding="utf-8"))
    local = json.loads((root / ".claude" / "settings.local.json").read_text(encoding="utf-8"))
    asks = shared["permissions"]["ask"]
    expect("the template asks before a push to the main branch, a merge and a release (E3)",
           {"Bash(git push * main)", "Bash(gh pr merge *)", "Bash(gh release *)"} <= set(asks), str(asks))
    expect("the question before every push stands only in the settings of one computer",
           "Bash(git push *)" in local["permissions"]["ask"] and "Bash(git push *)" not in asks, str(asks))
    started = "|".join(group["matcher"] for group in shared["hooks"]["SessionStart"]).split("|")
    expect("the session-start hooks cover every way a session starts",
           sorted(started) == ["clear", "compact", "fork", "resume", "startup"], str(started))
    entry = (root / "AGENTS.md").read_text(encoding="utf-8")
    expect("the entry file says what to do without a report and without a person (E3, E4)",
           "If you see none" in entry and "## When nobody can answer" in entry and "waiting: keep-out check" in entry)
    entry = (work / "level1" / "AGENTS.md").read_text(encoding="utf-8")
    expect("at level 1 it says so too, and names no file of level 3",
           "## When nobody can answer" in entry and "keep-out" not in entry and "task folder" not in entry)

    if not has_git():
        return

    def sh(folder: Path, *args: str) -> subprocess.CompletedProcess:
        return subprocess.run(["git", "-C", str(folder), "-c", "user.name=t", "-c", "user.email=t@example.com", *args],
                              capture_output=True, text=True, encoding="utf-8")

    # A copy made with git has none of the internal files, and says so in the cloud.
    (root / "checks" / "keep-out.txt").write_text("Castellan\n", encoding="utf-8")
    (root / "inbox" / "minutes.md").write_text("internal\n", encoding="utf-8")
    git_repo(root)
    sh(root, "checkout", "-q", "-b", "main")
    sh(root, "add", "-A")
    sh(root, "commit", "-q", "-m", "start")
    tracked = sh(root, "ls-files").stdout
    expect("git takes neither the keep-out list nor the settings of this computer",
           "keep-out.txt" not in tracked and "settings.local.json" not in tracked and ".claude/settings.json" in tracked, tracked)
    copy = work / "unattended-copy"
    subprocess.run(["git", "clone", "-q", str(root), str(copy)], capture_output=True)
    code, out = run("checks/check.py", "--brief", cwd=copy, env=cloud)
    line = next((l for l in out.splitlines() if l.startswith("CLOUD")), "")
    expect("check names what a cloud copy does not hold, also with --brief (E5)",
           all(name in line for name in ("checks/keep-out.txt", "inbox/", "knowledge/sources/", "waiting: keep-out check")), out)
    code, out = run("checks/check.py", cwd=copy, env=env)
    expect("check says nothing about the cloud on a computer, but why the list is missing",
           "CLOUD" not in out and "a copy made with git never holds it" in out, out)
    code, out = run("checks/check.py", cwd=root, env=cloud)
    expect("check does not call a folder missing that is there", "inbox/" not in next(
        (l for l in out.splitlines() if l.startswith("CLOUD")), ""), out)
    code, out = run("checks/keep_out.py", "work", cwd=copy, env=cloud)
    expect("keep_out says that nothing was checked in a copy without the list (exit 2)", code == 2, out)

    # Git itself says what is ignored; the lines of .gitignore alone give the wrong answer here (field note 60).
    asked = project(work / "ask-git", {"NOW.md": "# Now\n", "tool/.env": "KEY=1\n", ".gitignore": "tool/.env\n"})
    git_repo(asked)
    code, lines, out = check_lines(scripts, asked)
    expect("check asks git about a .env that is ignored by its path", code == 0 and "ok .env is ignored by git" in lines, out)
    (asked / "note.txt").write_text("token = sk-" + "a1B2" * 8 + "\n", encoding="utf-8")
    code, lines, out = check_lines(scripts, asked)
    expect("check fails a key in a repository that does not ignore the file (exit 1)",
           code == 1 and any(line.startswith("FAIL note.txt holds") for line in lines), out)

    # A repository in which git refuses to answer: the check says so instead of guessing in silence.
    refused = project(work / "git-refuses", {"NOW.md": "# Now\n", ".git": "gitdir: nowhere\n",
                                             "note.txt": "token = sk-" + "a1B2" * 8 + "\n"})
    code, lines, out = check_lines(scripts, refused)
    text = "\n".join(lines)
    expect("check says when git gives no answer in a repository (E5)",
           "warn git gave no answer in this repository" in text and "becomes a git repository" not in text, text or out)

    # A server copy and nothing that asks before a push.
    code, out = run("checks/check.py", cwd=copy, env=env)
    expect("check is quiet about pushes when a rule asks before them", "names git push" not in out, out)
    (copy / ".claude" / "settings.json").write_text("{}", encoding="utf-8")
    code, out = run("checks/check.py", cwd=copy, env=env)
    expect("check notes that nothing asks before a push (E3)", "names git push" in out, out)

    # The trend keeps no record in a cloud copy, where each branch would add its own.
    history = copy / ".harness" / "history.jsonl"
    run("checks/trend.py", "--save", cwd=copy, env=cloud)
    kept = history.exists()
    run("checks/trend.py", "--save", "--cloud", cwd=copy, env=cloud)
    expect("trend keeps no record in a cloud copy, unless --cloud is given", not kept and history.is_file())
    history.write_text("".join(json.dumps({"date": d, "entry_kb": kb}) + "\n"
                               for d, kb in (("2026-02-02", 1.0), ("2026-01-01", 0.0))), encoding="utf-8")
    code, out = run("checks/trend.py", cwd=copy, env=env)
    expect("trend compares with the latest record when a merge left them out of order",
           "since 2026-02-02" in out.splitlines()[0], out)

    # Two agents that finish at once: the log is joined on a computer.
    for name in ("a", "b"):
        sh(root, "checkout", "-q", "-b", name, "main")
        with (root / "LOG.md").open("a", encoding="utf-8", newline="\n") as f:
            f.write(f"\n## 2026-12-25\n\n- Agent {name}: finished.\n")
        sh(root, "commit", "-q", "-am", name)
    done = sh(root, "merge", "-q", "a", "-m", "both")
    log = (root / "LOG.md").read_text(encoding="utf-8")
    expect("git joins the log of two branches on a computer",
           done.returncode == 0 and "Agent a: finished." in log and "Agent b: finished." in log, done.stdout + done.stderr)


def optional_files(work: Path, scripts: Path, env: dict) -> None:
    """init.py --add: files that belong to no level."""
    names = ("verify", "reviewer", "tools", "principles", "upkeep")
    files = ("checks/verify.md", ".claude/skills/verify/SKILL.md", ".claude/agents/reviewer.md", "checks/rubric.md",
             "guides/tools.md", "guides/principles.md", "guides/upkeep.md")
    for level in (1, 2, 3):
        root = work / f"optional{level}"
        code, out = run(str(scripts / "init.py"), str(root), "--level", str(level), "--owner", "Owner", "--add", *names)
        expect(f"init --add writes the optional files at level {level}",
               code == 0 and all((root / name).is_file() for name in files), out)
        text = "".join((root / name).read_text(encoding="utf-8") for name in files)
        expect(f"they hold no marker and no empty field at level {level}", "<!--" not in text and "{{" not in text, text)
        code, out = run("checks/check.py", cwd=root, env=env)
        expect(f"check passes with them at level {level}, and every router names them",
               code == 0 and "does not name" not in out and "not found" not in out, out)
    text = (work / "level3" / "checks" / "README.md").read_text(encoding="utf-8")
    expect("without --add no router names them", "verify.md" not in text and "<!--" not in text, text)
    code, out = run(str(scripts / "init.py"), str(work / "level2"), "--level", "2", "--add", "verify")
    expect("init --add on a project that exists prints the row for its router",
           code == 0 and "in checks/README.md:" in out and "| `verify.md`" in out, out)
    root = work / "optional-names"
    naming = work / "naming.json"
    naming.write_text(json.dumps({"skills": "umeniya", "checks": "proverki"}), encoding="utf-8")
    code, out = run(str(scripts / "init.py"), str(root), "--level", "3", "--add", "verify", "--names", str(naming))
    skill = root / ".claude" / "skills" / "verify" / "SKILL.md"
    expect("another naming set leaves the folders of Claude Code alone, and the skill follows the new name",
           skill.is_file() and "`proverki/verify.md`" in skill.read_text(encoding="utf-8"), out)


def numbers_in_pages() -> None:
    """The pages give the number of rules and field notes; both had drifted before 0.4."""
    page = {name: (REPO / name).read_text(encoding="utf-8")
            for name in ("README.md", "README.bg.md", "STANDARD.md", "references/field-notes.md")}
    notes = [int(n) for n in re.findall(r"^\*\*(\d+)\. ", page["references/field-notes.md"], re.M)]
    rules = len(re.findall(r"^- \*\*[A-G]\d+ \(L\d\)", page["STANDARD.md"], re.M))
    expect("the field notes are numbered without a gap", notes == list(range(1, len(notes) + 1)), str(notes))
    said = [re.search(pattern, page[name]) for name, pattern in (
        ("README.md", r"list (\d+) such cases"), ("README.md", r"(\d+) things that went wrong"), ("README.bg.md", r"описват (\d+) такива"))]
    expect("the pages give the right number of field notes", all(m and int(m.group(1)) == len(notes) for m in said),
           f"{len(notes)} notes; the pages say {[m and m.group(1) for m in said]}")
    said = [re.search(pattern, page[name]) for name, pattern in (
        ("README.md", r"(\d+) short rules"), ("README.bg.md", r"(\d+) кратки правила"))]
    expect("the pages give the right number of rules", all(m and int(m.group(1)) == rules for m in said),
           f"{rules} rules; the pages say {[m and m.group(1) for m in said]}")


def outside_test(work: Path, scripts: Path) -> None:
    """What the first outside test of 0.2 showed (field note 48): a software repository with a list of releases,
    generated reports with broken links, large text files, and copies of data."""
    releases = "# Changelog\n\n" + "".join(f"## [1.{i}.0] - 2026-11-{10 + i}\n\n- moved `old/module{i}.py` to `src/`\n\n"
                                           for i in range(8)) + "x" * 45000
    reports = {f"Claude outputs/audit-{i}.md": f"# Audit {i}\n\n[data](audit-{i}.xlsx)\n" for i in range(6)}
    root = project(work / "software", {
        "CLAUDE.md": "# Repo\n\nRules.\n", "PROGRESS.md": "# Progress\n\n## 2026-12-01\n\n- did a thing\n",
        "CHANGELOG.md": releases, "docs/volume-1.md": "# Volume 1\n\n" + "A paragraph of the book.\n" * 6000,
        **reports})
    (root / "AGENTS.md").unlink()
    code, lines, out = check_lines(scripts, root)
    text = "\n".join(lines)
    expect("check does not count a list of releases as a second log beside PROGRESS.md",
           "PROGRESS.md: " in text and "two homes" not in text and "CHANGELOG.md:" not in text, text or out)
    (root / "PROGRESS.md").unlink()
    code, lines, out = check_lines(scripts, root)
    text = "\n".join(lines)
    expect("check does not take a list of releases for the agents' log", "is a list of releases" in text
           and "over 40 KB" not in text, text or out)
    expect("check does not look for the old paths that a changelog names", "old/module" not in text, text or out)
    expect("check says when most broken links sit in one folder", "6 of the 6 broken links are in Claude outputs/" in text,
           text or out)
    expect("check names a large text file that agents read in pieces", "docs/volume-1.md" in text and "table of contents" in text,
           text or out)
    code, out = run(str(scripts / "survey.py"), "--root", str(root))
    data = project(work / "data-copies", {"db/snapshot.sqlite": "rows\n", "backup/snapshot.sqlite": "rows\n",
                                          "notes.md": "same\n", "old/notes.md": "same\n"})
    code, out = run(str(scripts / "survey.py"), "--root", str(data))
    expect("survey shows copies of data apart from copies of documents",
           "DATA COPIES: 1 groups" in out and "COPIES: 1 groups of documents" in out, out[-800:])


def lesson_evidence(work: Path, scripts: Path) -> None:
    """Rule D3 since 0.3: a lesson names its evidence (field note 49)."""
    head = "# Lessons\n\n| No. | Scope | When | Rule | Evidence | How sure | Approved |\n|---|---|---|---|---|---|---|\n"
    root = project(work / "lessons", {"NOW.md": "# Now\n", "memory/lessons.md": head
                                      + "| L01 | `[ALL]` | a figure from a meeting | Publish it with its document | review 2026-10-14, K02 | high | 2026-10-16 |\n"
                                      + "| L02 | `[ALL]` | any text | Be careful |  | low | 2026-10-16 |\n"})
    code, lines, out = check_lines(scripts, root)
    text = "\n".join(lines)
    expect("check warns about a lesson with no evidence (D3)", "L02 has no evidence" in text and "L01" not in text, text or out)
    old = project(work / "lessons-old", {"NOW.md": "# Now\n", "memory/lessons.md":
                  "# Lessons\n\n| No. | Scope | Rule | Source | Approved |\n|---|---|---|---|---|\n"
                  "| L01 | `[ALL]` | Say what was measured | review 2026-10-14, K01 | 2026-10-16 |\n"})
    code, lines, out = check_lines(scripts, old)
    text = "\n".join(lines)
    expect("check reads the old Source column as evidence and notes the missing When",
           "no evidence" not in text and "do not say when they apply" in text, text or out)
    fresh = work / "lessons-new"
    run(str(scripts / "init.py"), str(fresh), "--level", "3")
    code, lines, out = check_lines(scripts, fresh)
    expect("check passes the placeholder row of a new lessons file", not any("lessons.md" in l and l.startswith("warn")
                                                                            for l in lines), "\n".join(lines) or out)


def migration_scripts(work: Path, scripts: Path) -> None:
    """freeze, carry_open, verify_quotes, move_text and rotate_log on a small old project."""
    old = project(work / "migrate", {
        "CLAUDE.md": "# Old entry\n\nRead [rules](docs/rules.md) and [web](https://example.org).\n\n## Decisions\n\n"
                     "- 2026-07-01 we decided X, see [the rules](docs/rules.md#top)\n- 2026-07-02 another, [ref]\n\n"
                     "[ref]: docs/rules.md\n",
        "docs/rules.md": "# Rules\n",
        "NEXT_STEPS.md": "# Next\n\n## Week 1\n- [ ] write the thing\n- [x] done thing\n- ⬜ call the printer\n"
                         "## Week 2\n- waiting on the board for X\n- TODOS is not a marker\n```\n- [ ] in code\n```\n",
        "PROGRESS.md": "# Progress\n\nIntro.\n\n## 2026-07-28 morning\n- did a, see [r](docs/rules.md)\n- [ ] still open\n"
                       "### 14.08.2026\n- did b\r\n## 2026-08-20/21\n- did c\n## 25.11 evening\n- did d\n## 2026-12-01\n- did e\n",
    })
    (old / "AGENTS.md").unlink()
    names = ("CLAUDE.md", "NEXT_STEPS.md", "PROGRESS.md")
    code, out = run(str(scripts / "freeze.py"), *names, "--to", "_archive/frozen", "--root", str(old))
    expect("freeze copies the files and proves each copy", code == 0 and "3 of 3 files frozen" in out
           and all((old / "_archive" / "frozen" / n).read_bytes() == (old / n).read_bytes() for n in names), out)
    code, out = run(str(scripts / "freeze.py"), "CLAUDE.md", "--to", "_archive/frozen", "--root", str(old))
    expect("freeze never overwrites a frozen copy (exit 1)", code == 1, out)

    code, out = run(str(scripts / "carry_open.py"), "--from", "NEXT_STEPS.md", "PROGRESS.md", "--to", "BACKLOG.md",
                    "--frozen", "_archive/frozen", "--root", str(old))
    backlog = (old / "BACKLOG.md").read_text(encoding="utf-8") if (old / "BACKLOG.md").is_file() else ""
    items = [l for l in backlog.splitlines() if l.startswith("- [ ] [")]
    expect("carry_open carries every open line, word for word, with a link to its frozen line, and nothing else",
           code == 0 and len(items) == 4 and "](_archive/frozen/NEXT_STEPS.md#L4) - [ ] write the thing" in backlog
           and "waiting on the board" in backlog and "done thing" not in backlog and "TODOS" not in backlog
           and "in code" not in backlog, out + backlog[-600:])
    code, out = run(str(scripts / "carry_open.py"), "--from", "NEXT_STEPS.md", "--to", "BACKLOG.md", "--root", str(old))
    expect("carry_open refuses to overwrite a backlog (exit 1)", code == 1, out)

    rows = [("NEXT_STEPS:4", "closed", "PROGRESS.md", "- did a, see [r](docs/rules.md)"),
            ("NEXT_STEPS:6", "open", "NEXT_STEPS.md", "- ⬜ call the printer"),
            ("NEXT_STEPS:8", "unclear", "NEXT_STEPS.md", "waiting on the board for X"),
            ("PROGRESS:7", "closed", "PROGRESS.md", "## 2026-08-20/21")]
    tsv = old / "verdicts.tsv"

    def write_rows(table):
        tsv.write_text("id\tverdict\tevidence_file\tevidence_quote\n" + "".join("\t".join(r) + "\n" for r in table),
                       encoding="utf-8")

    write_rows(rows)
    code, out = run(str(scripts / "verify_quotes.py"), str(tsv), "--root", str(old), "--items", str(old / "BACKLOG.md"), "--min", "10")
    expect("verify_quotes passes quotations that stand in their files", code == 0, out)
    write_rows([rows[0], (rows[1][0], "open", "NEXT_STEPS.md", "- – call the printer"), *rows[2:]])
    code, out = run(str(scripts / "verify_quotes.py"), str(tsv), "--root", str(old), "--items", str(old / "BACKLOG.md"), "--min", "10")
    expect("verify_quotes fails a quotation with one character changed (exit 1)", code == 1 and "NEXT_STEPS:6" in out, out)
    write_rows(rows[:3])
    code, out = run(str(scripts / "verify_quotes.py"), str(tsv), "--root", str(old), "--items", str(old / "BACKLOG.md"), "--min", "10")
    expect("verify_quotes fails when an item has no verdict", code == 1 and "without a verdict" in out, out)
    tsv.write_text("id\tverdict\tevidence_file\tevidence_quote\n", encoding="utf-8")
    code, out = run(str(scripts / "verify_quotes.py"), str(tsv), "--root", str(old))
    expect("verify_quotes says that nothing was checked for an empty table (exit 2)", code == 2, out)

    plan = old / "map.tsv"
    plan.write_text("from\tlines\tto\theading\nCLAUDE.md\t1-4\tAGENTS.md\t# New entry\nCLAUDE.md\t5-6\t-\tthe old heading\n"
                    "CLAUDE.md\t7-9\tmemory/decisions/general.md\tDecisions\n", encoding="utf-8")
    code, out = run(str(scripts / "move_text.py"), "--map", str(plan), "--root", str(old))
    expect("move_text finds a line without a place and writes nothing", code == 1 and "have no place" in out
           and not (old / "AGENTS.md").exists(), out)
    plan.write_text(plan.read_text(encoding="utf-8").replace("7-9", "7-10"), encoding="utf-8")
    code, out = run(str(scripts / "move_text.py"), "--map", str(plan), "--root", str(old), "--apply")
    moved = (old / "memory" / "decisions" / "general.md").read_text(encoding="utf-8") if code == 0 else ""
    expect("move_text moves every line once and rebases the links", code == 0 and "10 of 10 source lines" in out
           and "](../../docs/rules.md#top)" in moved and "[ref]: ../../docs/rules.md" in moved, out + moved)
    code, out = run(str(scripts / "check.py"), "--root", str(old))
    expect("no link is broken after move_text", "broken" not in out.split("LINKS", 1)[-1].split("\n\n", 1)[0] or "none broken" in out,
           out)

    original = (old / "PROGRESS.md").read_bytes()
    code, out = run(str(scripts / "rotate_log.py"), str(old / "PROGRESS.md"), "--keep-from", "2026-11-25", "--apply")
    expect("rotate_log stops when open items would leave without --carried", code == 1 and "carry them over" in out
           and (old / "PROGRESS.md").read_bytes() == original, out)
    code, out = run(str(scripts / "rotate_log.py"), str(old / "PROGRESS.md"), "--keep-from", "2026-11-25", "--apply", "--carried")
    archive = old / "_archive"
    parts = [archive / "progress-2026-07.md", archive / "progress-2026-08.md"]
    ok = code == 0 and all(p.is_file() for p in parts) and "## 25.11 evening" in (old / "PROGRESS.md").read_text(encoding="utf-8")
    if ok:
        body = b"".join(p.read_bytes().split(b"\n\n", 2)[2] for p in parts)
        ok = body.replace(b"../docs/", b"docs/") in original
    expect("rotate_log moves the older months word for word, mixed date formats and line endings included", ok, out)


def main() -> int:
    scripts = REPO / "scripts"
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)

        for level in (1, 2, 3):
            dest = work / f"level{level}"
            code, out = run(str(scripts / "init.py"), str(dest), "--level", str(level), "--project", "Test", "--owner", "Owner")
            expect(f"init level {level}", code == 0, out)
            code, out = run("checks/check.py", cwd=dest)
            expect(f"check passes on a new level {level} project", code == 0, out)
            expect(f"a new level {level} project names no file that is missing", "not found" not in out, out)

        dest = work / "grow"
        run(str(scripts / "init.py"), str(dest), "--level", "1")
        code, out = run(str(scripts / "init.py"), str(dest), "--level", "3")
        expect("init again with a higher level keeps what exists", code == 0 and "kept as it was" in out, out)

        dest = work / "names"
        code, out = run(str(scripts / "init.py"), str(dest), "--level", "3", "--gemini", "--names", str(scripts / "names-bg.json"))
        expect("init with another naming set", code == 0 and (dest / "znaniya" / "README.md").is_file(), out)
        code, out = run("proverki/check.py", cwd=dest)
        expect("check passes with another naming set", code == 0, out)
        code, out = run("proverki/new_task.py", "first task", cwd=dest)
        expect("new_task makes a folder with contract and verdict", code == 0 and any((dest / "rabota").glob("*-first-task/zadacha.md")), out)
        code, out = run("proverki/keep_out.py", "rabota", cwd=dest)
        expect("keep_out says that nothing was checked when there is no list (exit 2)", code == 2, out)

        example = REPO / "examples" / "tidewater-lab"
        code, out = run("checks/check.py", cwd=example)
        expect("check passes on the filled example", code == 0, out)
        code, out = run("checks/keep_out.py", "work/2026-11-18-saltmarsh-open-day-news/draft.md", cwd=example)
        expect("keep_out passes the example draft", code == 0, out)
        code, out = run("checks/keep_out.py", "memory/reviews", cwd=example)
        expect("keep_out fails the internal review (exit 1)", code == 1, out)
        for name in ("check.py", "keep_out.py", "new_task.py", "trend.py"):
            same = (example / "checks" / name).read_bytes() == (scripts / name).read_bytes()
            expect(f"the example's copy of {name} is the current one", same)

        mess = work / "mess"
        code, out = run(str(REPO / "examples" / "make_mess.py"), str(mess))
        expect("make_mess builds the messy folder", code == 0, out)
        code, out = run(str(scripts / "survey.py"), "--root", str(mess), "--json")
        found = json.loads(out) if code == 0 else {}
        expect("survey finds the copies, the versions and the keys",
               found.get("copy_groups") and len(found["copy_groups"]) >= 8 and len(found.get("version_families", [])) >= 8
               and len(found.get("secrets", [])) == 3, out[:400])
        code, out = run(str(scripts / "check.py"), "--root", str(mess))
        expect("check fails the messy folder (exit 1)", code == 1 and "over the budget" in out, out)
        code, out = run(str(scripts / "survey.py"), "--root", str(mess), "--index", str(work / "index.md"))
        expect("survey writes a draft index", code == 0 and (work / "index.md").read_text(encoding="utf-8").count("| S0") >= 60, out)
        code, out = run(str(scripts / "check.py"), "--root", str(work / "empty-nothing"))
        expect("check says that nothing was checked for a folder that does not exist (exit 2)", code == 2, out)

        # A real project that never heard of the standard: a workstream folder inside a larger one,
        # .gitignore above it, NEXT-STEPS.md with a hyphen, paths in code spans, CLAUDE.md files above.
        top = work / "real"
        sub = top / "workstream"
        (sub / "docs").mkdir(parents=True)
        git_repo(top)
        (top / ".gitignore").write_text("*.env\n", encoding="utf-8")
        (top / "CLAUDE.md").write_text("# Above\n\nRules for every workstream below this folder.\n", encoding="utf-8")
        (sub / "CLAUDE.md").write_text(
            "# Workstream\n\nRead `docs/here.md` (at `docs/here.md:3`), `workstream/docs/here.md` and `../CLAUDE.md`, "
            "`deep/note.md` (written from docs/), then `docs/gone.md`.\nNot paths: `<task>/task.md`, "
            "`docs.example.com/a.pdf`, `items_*.json`, `Next.js`, `~/.claude/CLAUDE.md`, `C:/Users/x.md`, `…/a.png`, "
            "`_archive/log-YYYY-MM.md`, a folder still to come `docs/planned/`.\n- [ ] write `docs/later.md`\n",
            encoding="utf-8")
        (sub / "docs" / "here.md").write_text("# Here\n", encoding="utf-8")
        (sub / "docs" / "deep").mkdir()
        (sub / "docs" / "deep" / "note.md").write_text("# Note\n", encoding="utf-8")
        (sub / "NEXT-STEPS.md").write_text("# Open\n\n- one thing\n", encoding="utf-8")
        (sub / ".env").write_text("KEY=1\n", encoding="utf-8")
        config_dir = work / "config"
        config_dir.mkdir()
        (config_dir / "CLAUDE.md").write_text("# Global\n\nRules for every project on this machine.\n", encoding="utf-8")
        env = {**os.environ, "CLAUDE_CONFIG_DIR": str(config_dir)}
        code, out = run(str(scripts / "check.py"), "--root", str(sub), "--json", env=env)
        report = json.loads(out) if out.strip().startswith("{") else {}
        lines = [text for _, text in report.get("lines", [])]
        missing = [text for text in lines if text.startswith("not found")]
        expect("check reads paths in code spans and names only the missing one",
               len(missing) == 1 and "docs/gone.md" in missing[0], "\n".join(lines) or out)
        expect("check finds NEXT-STEPS.md as the file for what is open now",
               any(name == "NEXT-STEPS.md" for name, _ in report.get("session_start", []))
               and not any("no file for what is open now" in text for text in lines), "\n".join(lines) or out)
        expect("check sees that a .gitignore above the folder ignores .env",
               ".env is ignored by git" in lines and not any("no .gitignore" in text for text in lines), "\n".join(lines) or out)
        inherited = [name for name, _ in report.get("inherited", [])]
        expect("check counts the CLAUDE.md files above the folder and the global one at session start",
               "../CLAUDE.md" in inherited and any(name.endswith("CLAUDE.md") and "config" in name for name in inherited)
               and report.get("inherited_tokens", 0) > 0, out)
        code, out = run(str(scripts / "check.py"), "--root", str(sub), env=env)
        expect("check prints what Claude Code loads from above the folder", "\nABOVE" in out, out)

        leaky = work / "leaky"
        leaky.mkdir()
        git_repo(leaky)
        (leaky / ".gitignore").write_text("*.log\n", encoding="utf-8")
        (leaky / "AGENTS.md").write_text("# Leaky\n\nNo links here.\n", encoding="utf-8")
        (leaky / ".env").write_text("KEY=1\n", encoding="utf-8")
        code, out = run(str(scripts / "check.py"), "--root", str(leaky), env=env)
        expect("check fails a .env that git does not ignore (exit 1)", code == 1 and "does not" in out and ".env" in out, out)
        expect("check says that nothing was checked when a folder has no links (E5)", "nothing was checked" in out, out)

        # A path in code counts as found above the project only inside the same repository:
        # the .claude/settings.json in someone's home folder is not the one the project means.
        outer = work / "outer"
        (outer / ".claude").mkdir(parents=True)
        (outer / ".claude" / "settings.json").write_text("{}\n", encoding="utf-8")
        alone = outer / "alone"
        alone.mkdir()
        (alone / "AGENTS.md").write_text("# Alone\n\nThe hooks are in `.claude/settings.json`.\n", encoding="utf-8")
        code, out = run(str(scripts / "check.py"), "--root", str(alone), env=env)
        expect("check looks above the project for a path only up to the top of its repository",
               "not found" in out and ".claude/settings.json" in out, out)

        # The keep-out check must not call a text clean when a name hides in its form (F3, E5).
        keep = work / "keep-out"
        keep.mkdir()
        (keep / "list.txt").write_text("Ivan Petrov\nИван Петров\nЙордан*\n", encoding="utf-8")
        hidden = {
            "utf16.txt": "Среща с Иван Петров".encode("utf-16"),
            "utf16-no-bom.txt": "Среща с Иван Петров".encode("utf-16-le"),
            "cp1251.txt": "Среща с Иван Петров".encode("cp1251"),
            "italic.md": b"Met _Ivan_ Petrov today",
            "tags.html": b"<p>Iv<b>an</b> Petrov</p>",
            "entity.html": b"<p>Ivan&nbsp;Petrov</p>",
            "zero-width.md": "Iv\u200ban Petrov".encode("utf-8"),
            "decomposed.md": "Среща с И\u0306орданка".encode("utf-8"),
            "mail.eml": b"Subject: Notes\nContent-Type: text/plain; charset=utf-8\nContent-Transfer-Encoding: base64\n\n"
                        + __import__("base64").b64encode("Иван Петров".encode("utf-8")) + b"\n",
        }
        for name, data in hidden.items():
            (keep / name).write_bytes(data)
        ns = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
        word = {
            "tab.docx": "<w:p><w:r><w:t>Ivan</w:t></w:r><w:r><w:tab/></w:r><w:r><w:t>Petrov</w:t></w:r></w:p>",
            "break.docx": "<w:p><w:r><w:t>Ivan</w:t></w:r><w:r><w:br/></w:r><w:r><w:t>Petrov</w:t></w:r></w:p>",
            "deleted.docx": '<w:p><w:del w:id="1" w:author="x"><w:r><w:delText>Иван Петров</w:delText></w:r></w:del></w:p>',
        }
        for name, body in word.items():
            with zipfile.ZipFile(keep / name, "w") as z:
                z.writestr("word/document.xml", f"<w:document {ns}><w:body>{body}</w:body></w:document>")
        with zipfile.ZipFile(keep / "sheet.xlsx", "w") as z:
            z.writestr("xl/sharedStrings.xml", "<sst><si><t>Ivan Petrov</t></si></sst>")
        for name in [*hidden, *word, "sheet.xlsx"]:
            code, out = run(str(scripts / "keep_out.py"), "--list", "list.txt", name, cwd=keep)
            expect(f"keep_out finds the name in {name} (exit 1)", code == 1, out)
        (keep / "list-cp1251.txt").write_bytes("Иван Петров\n".encode("cp1251"))
        code, out = run(str(scripts / "keep_out.py"), "--list", "list-cp1251.txt", "cp1251.txt", cwd=keep)
        expect("keep_out reads a list that is not UTF-8", code == 1, out)
        (keep / "fine.md").write_text("Banana and Ivanka met Petrova.\n", encoding="utf-8")
        code, out = run(str(scripts / "keep_out.py"), "--list", "list.txt", "fine.md", cwd=keep)
        expect("keep_out matches whole words only (exit 0)", code == 0, out)
        (keep / "broken.docx").write_bytes(b"not a zip")
        code, out = run(str(scripts / "keep_out.py"), "--list", "list.txt", "broken.docx", cwd=keep)
        expect("keep_out says a broken .docx was not checked (exit 2)", code == 2 and "NOT CHECKED" in out, out)
        folder = keep / "outgoing"
        folder.mkdir()
        (folder / "letter.md").write_text("Nothing to hide.\n", encoding="utf-8")
        (folder / "scan.pdf").write_bytes(b"%PDF-1.4")
        (folder / "photo.png").write_bytes(b"\x89PNG")
        code, out = run(str(scripts / "keep_out.py"), "--list", "list.txt", "outgoing", cwd=keep)
        expect("keep_out names a .pdf it cannot read and counts the rest (exit 2)",
               code == 2 and "scan.pdf" in out and "passed over" in out, out)
        bad = keep / "bad-config"
        bad.mkdir()
        (bad / "harness.json").write_text("{not json", encoding="utf-8")
        (bad / "text.md").write_text("Ivan Petrov\n", encoding="utf-8")
        code, out = run(str(scripts / "keep_out.py"), "text.md", cwd=bad)
        expect("keep_out says nothing was checked when harness.json is broken (exit 2)", code == 2, out)

        # survey.py: JSON stays JSON, an existing index stops early, key files by name.
        keys = work / "keys"
        keys.mkdir()
        for name in ("server.key", "cert.p8", "zoho_creds.py", ".env", ".env.sample", "notes.md"):
            (keys / name).write_text("x\n", encoding="utf-8")
        code, out = run(str(scripts / "survey.py"), "--root", str(keys), "--json", "--index", str(work / "keys-index.md"))
        try:
            numbers = json.loads(out)
        except ValueError:
            numbers = {}
        expect("survey --json --index prints valid JSON that names the index", code == 0 and "index" in numbers, out[-400:])
        found = set(numbers.get("secrets", []))
        expect("survey finds server.key, cert.p8 and zoho_creds.py, and not .env.sample",
               {"server.key", "cert.p8", "zoho_creds.py", ".env"} <= found and ".env.sample" not in found, out[-400:])
        code, out = run(str(scripts / "survey.py"), "--root", str(keys), "--index", str(work / "keys-index.md"))
        expect("survey stops before the map when the index file exists already (exit 2)",
               code == 2 and "exists already" in out and "KEYS" not in out, out[-400:])

        # new_task.py keeps a Cyrillic title; init.py explains a file given as the project folder.
        tasks = work / "tasks"
        run(str(scripts / "init.py"), str(tasks), "--level", "3")
        code, out = run("checks/new_task.py", "Отчет Q3", cwd=tasks)
        expect("new_task transliterates a Cyrillic title", code == 0 and any((tasks / "work").glob("*-otchet-q3")), out)
        code, out = run("checks/new_task.py", "Αναφορά", cwd=tasks)
        expect("new_task stops on letters it cannot write in Latin, instead of dropping them", code != 0 and "Latin" in out, out)
        (work / "a-file.txt").write_text("x\n", encoding="utf-8")
        code, out = run(str(scripts / "init.py"), str(work / "a-file.txt"), "--level", "1")
        expect("init explains that the destination is a file (exit 2, no traceback)",
               code == 2 and "is a file" in out and "Traceback" not in out, out)

        # The session-start hook of the template says so when it cannot run the check.
        bash = shutil.which("bash")
        hooked = work / "hooked"
        run(str(scripts / "init.py"), str(hooked), "--level", "1")
        expect("a level 1 project gets the session-start hook and the trend script",
               (hooked / ".claude" / "settings.json").is_file() and (hooked / "checks" / "trend.py").is_file())
        command = json.loads((hooked / ".claude" / "settings.json").read_text(encoding="utf-8"))["hooks"]["SessionStart"][0]["hooks"][0]["command"]
        if bash and sys.platform != "win32":
            done = subprocess.run([bash, "-c", command], capture_output=True, text=True,
                                  env={**os.environ, "CLAUDE_PROJECT_DIR": str(hooked)})
            expect("the session-start hook runs the check", done.returncode == 0 and "SUMMARY" in done.stdout, done.stdout + done.stderr)
            empty = work / "no-python"
            empty.mkdir()
            done = subprocess.run([bash, "-c", command], capture_output=True, text=True,
                                  env={"PATH": str(empty), "CLAUDE_PROJECT_DIR": str(hooked)})
            expect("the session-start hook says so when no Python is found",
                   done.returncode == 0 and "did not run" in done.stdout, done.stdout + done.stderr)

        # The keep-out list is internal: git must ignore it, also through a .gitignore above the folder (F3).
        private = work / "private"
        run(str(scripts / "init.py"), str(private / "project"), "--level", "3")
        git_repo(private)
        (private / "project" / "checks" / "keep-out.txt").write_text("Castellan\n", encoding="utf-8")
        (private / "project" / ".gitignore").write_text("*.pyc\n", encoding="utf-8")
        code, out = run("checks/check.py", cwd=private / "project")
        expect("check fails a keep-out list that git does not ignore (exit 1)", code == 1 and "not ignored by git" in out, out)
        (private / ".gitignore").write_text("keep-out.txt\n", encoding="utf-8")
        code, out = run("checks/check.py", cwd=private / "project")
        expect("check sees that a .gitignore above the folder ignores the keep-out list", "not ignored by git" not in out, out)

        examples = work / "examples-page"
        run(str(scripts / "init.py"), str(examples), "--level", "1")
        (examples / "guide.md").write_text("Another project keeps its rules in `rules/house.md`.\n", encoding="utf-8")
        code, out = run("checks/check.py", "--strict", cwd=examples)
        expect("check warns about a path in code that names a file nowhere in the folder", code == 1 and "rules/house.md" in out, out)
        config = json.loads((examples / "harness.json").read_text(encoding="utf-8"))
        config["exceptions"].append({"file": "guide.md", "rule": "A7", "reason": "describes another project", "date": "2026-12-08"})
        (examples / "harness.json").write_text(json.dumps(config), encoding="utf-8")
        code, out = run("checks/check.py", "--strict", cwd=examples)
        expect("check reports a page of example paths as examples once the exception is written (A3)",
               code == 0 and "by a written exception" in out, out)

        field_checks(work, scripts, env)
        key_shapes(work, scripts, env)
        outside_test(work, scripts)
        lesson_evidence(work, scripts)
        migration_scripts(work, scripts)
        unattended(work, scripts, env)
        optional_files(work, scripts, env)
        numbers_in_pages()

        code, out = run(str(scripts / "check.py"), "--root", str(REPO), "--strict")
        expect("the repository passes its own check", code == 0, out)

    print(f"\n{'All expectations hold.' if not failed else str(len(failed)) + ' failed: ' + '; '.join(failed)}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
