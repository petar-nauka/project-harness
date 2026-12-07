#!/usr/bin/env python3
"""Self-test of the Project Harness scripts. Run it after changing a script or a template.

    python scripts/selftest.py

It builds projects at the three levels and with another naming set, builds the messy example
folder, and runs the checks on all of them and on the filled example. Everything happens in a
temporary folder that is removed at the end. Exit code 0 if every expectation holds.
Standard library only.
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
failed = []


def run(*args: str, cwd: Path | None = None) -> tuple[int, str]:
    done = subprocess.run([sys.executable, *args], cwd=cwd, capture_output=True, text=True, encoding="utf-8")
    return done.returncode, done.stdout + done.stderr


def expect(name: str, ok: bool, detail: str = "") -> None:
    print(f"  {'ok  ' if ok else 'FAIL'}  {name}")
    if not ok:
        failed.append(name)
        if detail:
            print("        " + detail.strip().replace("\n", "\n        ")[-600:])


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

    print(f"\n{'All expectations hold.' if not failed else str(len(failed)) + ' failed: ' + '; '.join(failed)}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
