#!/usr/bin/env python3
"""Freeze files before a migration: copy them and prove the copies, Project Harness standard 0.2.

    python freeze.py CLAUDE.md NEXT_STEPS.md PROGRESS.md --to _archive/2026-12-08 [--root DIR]

Step 1 of references/migration.md. Each file is copied to the folder given, under the same relative
path, and the copy's SHA-256 fingerprint is compared with the original's: the same fingerprint means
the same content. The copies are the "before" that every later link points to, so an existing copy is
never overwritten: the run stops instead. Prints one line per file with its size and fingerprint.
Exit code 0; 1 when a copy exists or differs; 2 when a file is missing. Standard library only.
"""

from __future__ import annotations

import argparse
import hashlib
import shutil
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass


def fingerprint(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description="Copy files to the archive and prove the copies.")
    parser.add_argument("files", nargs="+")
    parser.add_argument("--to", required=True, help="the archive folder, for example _archive/2026-12-08")
    parser.add_argument("--root", type=Path, default=Path.cwd())
    args = parser.parse_args()
    root = args.root.absolute()

    pairs = []
    for name in args.files:
        source = root / name
        if not source.is_file():
            print(f"{name} is not a file in {root}. Nothing was copied.")
            return 2
        target = root / args.to / name
        if target.exists():
            print(f"{(Path(args.to) / name).as_posix()} exists already: a frozen copy is never overwritten. Nothing was copied.")
            return 1
        pairs.append((name, source, target))
    bad = 0
    for name, source, target in pairs:
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
        before, after = fingerprint(source), fingerprint(target)
        same = before == after
        bad += not same
        print(f"  {'ok  ' if same else 'FAIL'}  {name}  {source.stat().st_size / 1024:.1f} KB  sha256 {before[:16]}"
              + ("" if same else f"  copy {after[:16]}"))
    print(f"{len(pairs) - bad} of {len(pairs)} files frozen in {Path(args.to).as_posix()}/, each copy the same as its original."
          if not bad else f"{bad} copies differ from their originals. Do not go on.")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
