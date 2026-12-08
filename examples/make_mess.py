#!/usr/bin/env python3
"""Build a messy project folder to try the scripts on. Everything in it is invented.

    python examples/make_mess.py DEST

Creates about 150 files the way a real folder looks after a year of work without a system:
versions kept in file names, identical copies in several folders, meeting notes named three
different ways, an instruction file that every session reads in full, keys lying in the open.
The same command always builds the same folder, so results can be compared.

Then try:
    python scripts/survey.py --root DEST
    python scripts/check.py --root DEST

Office and PDF files here are filler bytes with the right extension, not real documents.
Standard library only.
"""

from __future__ import annotations

import os
import random
import sys
import time
from pathlib import Path

DAY = 86400
NOW = 1796601600  # 7 December 2026, fixed so that file ages are the same on every run


def main() -> int:
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    dest = Path(sys.argv[1])
    if dest.exists() and any(dest.iterdir()):
        sys.exit(f"{dest} is not empty. Nothing was changed.")
    rnd = random.Random(7)
    made: dict[str, bytes] = {}

    def blob(kb: float) -> bytes:
        return rnd.randbytes(int(kb * 1024))

    def put(path: str, data: bytes | str, age_days: int) -> None:
        raw = data.encode("utf-8") if isinstance(data, str) else data
        target = dest / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
        stamp = NOW - age_days * DAY
        os.utime(target, (stamp, stamp))
        made[path] = raw

    def copy(source: str, path: str, age_days: int) -> None:
        put(path, made[source], age_days)

    # --- the documents: versions in names ------------------------------------------------
    for i, age in enumerate((300, 280, 150, 149), 1):
        put(f"Budget_v{i}.xlsx", blob(18 + i), age)
    put("Budget_v4_FINAL.xlsx", blob(23), 120)
    copy("Budget_v4_FINAL.xlsx", "Budget_v4_FINAL (1).xlsx", 119)
    put("docs/FINAL/Budget final NEW.xlsx", blob(24), 40)
    for i, age in enumerate((210, 200, 190, 185), 1):
        put(f"reports/Report_Q1_v{i}.docx", blob(30 + i * 2), age)
    put("reports/Report Q1 final.docx", blob(41), 180)
    put("reports/Report Q1 final2.docx", blob(42), 175)
    copy("reports/Report Q1 final2.docx", "Desktop/Report Q1 final2.docx", 174)
    for name, age in (("Report_Q2_draft.docx", 95), ("Report_Q2_draft_edited.docx", 90), ("Report_Q2_FINAL.docx", 80)):
        put(f"reports/{name}", blob(38), age)
    for name, age in (("Plan 2026.docx", 60), ("Plan 2026 - Copy.docx", 59), ("Plan 2026 - Copy (2).docx", 30)):
        put(f"New folder/{name}", blob(27), age)
    for month, age in (("March", 270), ("June", 180), ("September", 90), ("November", 20)):
        put(f"newsletter/Newsletter_{month}_draft.docx", blob(15), age + 6)
        put(f"newsletter/Newsletter_{month}_FINAL.docx", blob(16), age)
        put(f"newsletter/Newsletter_{month}_FINAL.pdf", blob(60), age)

    # --- the agreement and its copies ----------------------------------------------------
    put("Grant Agreement.pdf", blob(220), 400)
    copy("Grant Agreement.pdf", "docs/contract/Grant Agreement - signed copy.pdf", 398)
    copy("Grant Agreement.pdf", "from Maria/GA_signed.pdf", 380)
    put("docs/contract/Annex 1.pdf", blob(140), 400)
    copy("docs/contract/Annex 1.pdf", "docs/old/Annex 1.pdf", 399)
    put("docs/contract/Amendment 1 draft.docx", blob(22), 70)
    put("docs/contract/Amendment 1 signed.pdf", blob(90), 50)

    # --- meeting notes, named three ways -------------------------------------------------
    for i in range(10):
        age = 330 - i * 30
        put(f"meetings/meeting {10 + i}.{(i % 9) + 1:02d}.md", f"# Meeting\n\nNotes of meeting {i}.\n" + "Point discussed. " * 60, age)
    for i in range(8):
        age = 240 - i * 28
        put(f"Meeting notes 2026/2026-{(i % 9) + 3:02d}-{10 + i} partners call.docx", blob(12), age)
    for i in range(6):
        put(f"docs/Meeting_notes_{('Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun')[i]}26.docx", blob(11), 320 - i * 30)

    # --- presentations, data, pictures ---------------------------------------------------
    for name, age in (("Kickoff.pptx", 390), ("Kickoff_v2.pptx", 388), ("Midterm review.pptx", 100), ("Midterm review NEW.pptx", 98)):
        put(f"docs/{name}", blob(120), age)
    for i in range(6):
        put(f"data/export_{i + 1}.csv", f"id,name,value_{i}\n" + "".join(f"{n},item {n},{n * 3 + i}\n" for n in range(200)), 200 - i * 20)
    copy("data/export_6.csv", "tmp/export_6.csv", 99)
    copy("data/export_6.csv", "New folder (2)/export_6.csv", 98)
    for i in range(14):
        put(f"docs/photos/IMG_{4100 + i}.jpg", blob(45), 150 - i)
    for i in range(4):
        copy(f"docs/photos/IMG_{4100 + i}.jpg", f"Desktop/IMG_{4100 + i}.jpg", 100)
    put("tmp/old site backup.zip", blob(300), 500)
    for i in range(5):
        put(f"from Maria/scan{i + 1}.pdf", blob(70), 260)

    # --- text an agent can read ----------------------------------------------------------
    put("notes.txt", "call the printer\nask about the logo\n" * 40, 12)
    put("docs/readme.md", "# docs\n\nold notes about this folder\n", 420)
    put("docs/README.md", "# Docs\n\nNewer notes about this folder. See [the plan](../Plan.md).\n", 100)
    put("docs/style notes.md", "# Style\n\n" + "Write short sentences. " * 150, 210)
    put("docs/partners.md", "# Partners\n\n" + "".join(f"- Partner {n}: role, contact person, what we owe them.\n" for n in range(1, 13)), 130)
    for i in range(6):
        put(f"docs/old/draft notes {i + 1}.txt", "half an idea\n" * 30, 450 + i)

    # --- the instruction file and the state files ----------------------------------------
    rules = ["# CLAUDE.md\n\nProject notes. Read everything before you start.\n\n## Decisions\n\n"]
    for i in range(70):
        day, month = (i * 3) % 27 + 1, (i // 9) % 9 + 2
        rules.append(
            f"- **{day:02d}.{month:02d}.2026.** The newsletter opens with the funding line. "
            f"(This cancels the rule of {max(1, day - 1):02d}.{month:02d}.2026.) The budget total is in Budget_v{(i % 4) + 1}.xlsx, "
            "sheet 2; use that figure everywhere. Reports go to the coordinator first and to the partners after that. "
            "Never send before Elena has seen it. Photos only with consent forms.\n"
        )
    rules.append("\n## Facts\n\n" + "".join(
        f"- Partner {n} joined in month {n}; their contact changed on {n:02d}.05.2026; the old address still appears in two reports.\n" for n in range(1, 25)))
    rules.append("\n## Files\n\n" + "".join(f"- `reports/Report_Q1_v{n}.docx`: version {n}, status: in progress\n" for n in range(1, 5))
                 + "- `docs/price-list-2025.md`: the prices to quote, status: final\n")  # a file that was renamed long ago
    put("CLAUDE.md", "".join(rules), 3)
    progress = ["# PROGRESS\n\n"]
    for i in range(150):
        progress.append(f"## {(i % 27) + 1:02d}.{(i // 17) % 9 + 2:02d}.2026\n\n- Worked on the report. Changed section {i % 7 + 1}. Sent a question to the partners. "
                        "Waiting for the numbers. Fixed the table that broke last time.\n\n")
    put("PROGRESS.md", "".join(progress), 2)
    todo = ["# TODO\n\n"]
    for i in range(120):
        todo.append(f"- [{'x' if i % 4 else ' '}] {(i % 27) + 1:02d}.{(i // 14) % 9 + 2:02d}: item {i + 1}: ask, check, send or fix something for the report or the newsletter\n")
    put("TODO.md", "".join(todo), 1)

    # --- keys in the open, and names that break tools ------------------------------------
    put(".env", "MAIL_API_KEY=not-a-real-key\n", 200)
    put("Desktop/passwords.txt", "site: not-a-real-password\n", 300)
    put("tmp/api_key.txt", "not-a-real-key\n", 150)
    put("Изпратени/Писмо до партньорите.docx", blob(14), 45)
    put("Изпратени/Писмо до партньорите (2).docx", blob(14), 44)
    put("New folder (2)/" + "a very long file name that somebody typed in a hurry and never shortened " * 2 + ".docx", blob(9), 33)

    print(f"{len(made)} files in {dest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
