#!/usr/bin/env python3
"""Self-test of the Project Harness scripts. Run it after changing a script or a template.

    python scripts/selftest.py

It builds projects at the three levels and with another naming set, builds the messy example
folder, and runs the checks on all of them, on the filled example and on this repository. Everything happens in a
temporary folder that is removed at the end. Exit code 0 if every expectation holds.
Standard library only.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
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
        for name in ("check.py", "keep_out.py", "new_task.py"):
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
        run(str(scripts / "init.py"), str(hooked), "--level", "2")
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

        code, out = run(str(scripts / "check.py"), "--root", str(REPO), "--strict")
        expect("the repository passes its own check", code == 0, out)

    print(f"\n{'All expectations hold.' if not failed else str(len(failed)) + ' failed: ' + '; '.join(failed)}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
