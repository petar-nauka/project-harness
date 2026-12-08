#!/usr/bin/env python3
"""Survey of a folder that has grown without a system, Project Harness standard 0.2.
Read-only: it never moves, renames or deletes anything.

    python survey.py --root DIR                 print the map
    python survey.py --root DIR --index FILE    also write a draft index of the documents to FILE
    python survey.py --root DIR --json          the same numbers as JSON

Run it before anything else when a project is a pile of documents: versions in file names,
copies in several folders, nobody sure which file is the true one. It answers:

  size        how many files, of which kinds, and which of them an agent can read as they are
  copies      files with identical content, wherever they lie and whatever they are called
  versions    names that differ only by a version word (v2, final, copy, draft, new, (1), ...)
  system      instruction and state files already present, with what they cost a session
  names       names that break tools: other scripts, spaces, very long, differing only in case
  keys        files that look like secrets, by name; their content is never read or shown
  age         what was touched lately and what has been lying for more than a year
  first moves what to do next, in order

It does not decide which version is the true one, read the documents, or judge their content:
the owner does. The index written by --index is a draft table for the owner to fill in
(keep, archive, internal), meant to become knowledge/sources/README.md.

Exit code: 0; 2 if the folder does not exist or holds no files, or if the file named by --index exists
already (then nothing is surveyed or written). With --json the output is JSON only; messages go to stderr.
Standard library only.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import time
from collections import defaultdict
from pathlib import Path

SKIP = {".git", "node_modules", "__pycache__", ".venv", "venv", ".pytest_cache", ".mypy_cache"}
KINDS = {
    "text": {".md", ".txt", ".csv", ".tsv", ".json", ".yaml", ".yml", ".html", ".htm", ".xml", ".rst", ".tex", ".srt", ".vtt", ".log"},
    "document": {".docx", ".doc", ".odt", ".rtf", ".pages"},
    "pdf": {".pdf"},
    "sheet": {".xlsx", ".xls", ".ods", ".numbers"},
    "slides": {".pptx", ".ppt", ".odp", ".key"},
    "mail": {".eml", ".msg"},
    "image": {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".heic", ".tif", ".tiff", ".bmp"},
    "media": {".mp3", ".wav", ".m4a", ".mp4", ".mov", ".mkv", ".webm"},
    "archive": {".zip", ".7z", ".rar", ".tar", ".gz"},
    "code": {".py", ".js", ".mjs", ".ts", ".sh", ".ps1", ".toml", ".ini", ".css", ".sql", ".ipynb"},
}
NEEDS_CONVERSION = ("document", "pdf", "sheet", "slides", "mail")
# Data files: a copy of one is often a deliberate snapshot or backup, not a stray copy of a document.
DATA_SUFFIXES = {".sqlite", ".sqlite3", ".db", ".jsonl", ".ndjson", ".parquet", ".feather", ".csv", ".tsv", ".pkl", ".pickle",
                 ".npy", ".npz", ".h5", ".hdf5", ".arrow", ".duckdb"}
SYSTEM_NAMES = {"agents.md", "claude.md", "gemini.md", ".cursorrules", "copilot-instructions.md", "harness.json",
                "now.md", "next_steps.md", "todo.md", "state.md", "log.md", "progress.md", "changelog.md", "archive.md", "tasks.md"}
# Words that mark a version, in English and Bulgarian. Dates are left alone: a dated file is usually a record, not a version.
VERSION_WORD = re.compile(
    r"(?<![a-zа-я0-9])("
    r"v(?:er(?:sion)?)?[ ._-]?\d+|rev[ ._-]?\d+|final\d*|new|old|copy|draft|edited|ed|clean|latest|last|signed|backup|"
    r"копие|нов[ао]?|стар[ао]?|финал(?:ен|на|но)?|окончател(?:ен|на|но)|последен|последна|чернова|редакция|подписан[ао]?"
    r")(?![a-zа-я])", re.I)
COPY_NUMBER = re.compile(r"\(\d+\)")  # "name (1).docx". A plain trailing number is a series, not a copy.
SECRET = re.compile(r"(^\.env($|\.)|\.env$|\.pem$|\.p12$|\.pfx$|\.p8$|\.ppk$|\.jks$|\.keystore$|\.kdbx$|^id_rsa|^id_ed25519|"
                    r"passw|парол|secret|credential|api[_-]?key|^auth\.json$|^tokens?\.(json|txt)$)", re.I)
# Code and configuration files are left out by kind, unless the name says that they hold credentials.
CODE_SECRET = re.compile(r"(^|[_.-])(creds?|credentials?|secrets?|passwords?|tokens?)\.(py|js|ts|json|ya?ml|toml|ini|cfg|conf|php|rb)$", re.I)
NOT_SECRET = re.compile(r"^(\.env\.(example|sample|template|dist|defaults)|(example|sample)\.env)$", re.I)
SMALL_KEY = 16 * 1024  # a .key file this small is a private key; a Keynote deck is far larger

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass


def kind_of(path: Path) -> str:
    suffix = path.suffix.lower()
    return next((kind for kind, suffixes in KINDS.items() if suffix in suffixes), "other")


def family_key(path: Path) -> str:
    """The name with version words removed: files that share it are probably versions of one thing."""
    stem = path.stem.lower()
    stem = COPY_NUMBER.sub(" ", stem)
    stem = VERSION_WORD.sub(" ", stem)
    return re.sub(r"[\s._-]+", " ", stem).strip() + path.suffix.lower()


def sha(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def tokens(path: Path) -> int:
    text = path.read_text(encoding="utf-8-sig", errors="replace")
    plain = sum(1 for ch in text if ord(ch) < 128)
    return round(plain / 4 + (len(text) - plain) / 2)


def survey(root: Path) -> dict:
    files = []
    for folder, dirs, names in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in SKIP)
        for name in sorted(names):
            path = Path(folder) / name
            try:
                stat = path.stat()
            except OSError:
                continue
            files.append({"path": path, "rel": path.relative_to(root).as_posix(), "size": stat.st_size,
                          "mtime": stat.st_mtime, "kind": kind_of(path)})
    now = time.time()
    result: dict = {"root": str(root), "files": len(files), "bytes": sum(f["size"] for f in files)}
    if not files:
        return result

    by_kind: dict[str, list] = defaultdict(list)
    for f in files:
        by_kind[f["kind"]].append(f)
    result["kinds"] = {kind: {"files": len(items), "bytes": sum(f["size"] for f in items)}
                       for kind, items in sorted(by_kind.items(), key=lambda kv: -len(kv[1]))}
    result["readable_as_is"] = len(by_kind["text"]) + len(by_kind["code"])
    result["need_conversion"] = sum(len(by_kind[kind]) for kind in NEEDS_CONVERSION)

    # Identical content: same size first, then the same SHA-256.
    by_size: dict[int, list] = defaultdict(list)
    for f in files:
        if f["size"] > 0:
            by_size[f["size"]].append(f)
    by_hash: dict[str, list] = defaultdict(list)
    for same in by_size.values():
        if len(same) > 1:
            for f in same:
                try:
                    f["sha"] = sha(f["path"])
                    by_hash[f["sha"]].append(f)
                except OSError:
                    pass
    copies = sorted((group for group in by_hash.values() if len(group) > 1), key=lambda g: -g[0]["size"] * (len(g) - 1))
    is_data = lambda g: all(f["path"].suffix.lower() in DATA_SUFFIXES for f in g)
    result["copy_groups"] = [{"bytes": g[0]["size"], "files": [f["rel"] for f in g], "data": is_data(g)} for g in copies]
    result["copy_files_extra"] = sum(len(g) - 1 for g in copies)
    result["copy_bytes_extra"] = sum(g[0]["size"] * (len(g) - 1) for g in copies)
    result["data_copy_files_extra"] = sum(len(g) - 1 for g in copies if is_data(g))
    result["data_copy_bytes_extra"] = sum(g[0]["size"] * (len(g) - 1) for g in copies if is_data(g))

    # Version families: names that differ only by a version word, counted once per distinct content.
    name_folders: dict[str, set] = defaultdict(set)
    for f in files:
        name_folders[f["path"].name.lower()].add(f["path"].parent)
    families: dict[str, list] = defaultdict(list)
    for f in files:
        name = f["path"].name.lower()
        if f["kind"] in ("image", "other", "code") or name in SYSTEM_NAMES:
            continue
        if len(name_folders[name]) >= 3:  # draft.md or report.json in every task folder is a convention, not a version
            continue
        key = family_key(f["path"])
        if key != f["path"].suffix.lower():  # a name made only of version words, like final.md, has no family
            families[key].append(f)
    versions = []
    for key, members in families.items():
        distinct = {f.get("sha", f["rel"]) for f in members}
        names = {f["path"].name.lower() for f in members}
        if len(distinct) > 1 and len(names) > 1:
            newest = max(members, key=lambda f: f["mtime"])
            versions.append({"family": key, "files": sorted(f["rel"] for f in members), "contents": len(distinct), "newest": newest["rel"]})
    versions.sort(key=lambda v: (-v["contents"], v["family"]))
    result["version_families"] = versions
    result["version_files"] = sum(len(v["files"]) for v in versions)

    # Instruction and state files, with what they cost.
    system, deeper = [], 0
    for f in files:
        if f["path"].name.lower() in SYSTEM_NAMES or re.match(r"plan.*\.md$", f["path"].name, re.I):
            if "/" in f["rel"]:
                deeper += 1
                continue
            entry = {"file": f["rel"], "kb": round(f["size"] / 1024, 1)}
            if f["path"].suffix.lower() == ".md":
                entry["tokens"] = tokens(f["path"])
            system.append(entry)
    result["system_files"] = system
    result["system_files_deeper"] = deeper
    result["has_entry"] = any(s["file"].lower() in ("agents.md", "claude.md", "gemini.md") for s in system)

    # Names that break tools.
    non_latin = [f["rel"] for f in files if any(ord(ch) > 127 for ch in f["rel"])]
    spaced = [f["rel"] for f in files if " " in f["rel"]]
    long_names = [f["rel"] for f in files if len(f["path"].name) > 100 or len(f["rel"]) > 200]
    seen: dict[str, str] = {}
    case = []
    for f in files:
        key = f["rel"].lower()
        if key in seen and seen[key] != f["rel"]:
            case.append(f"{seen[key]}  /  {f['rel']}")
        seen.setdefault(key, f["rel"])
    result["names"] = {"non_latin": len(non_latin), "with_spaces": len(spaced), "very_long": long_names, "case_collisions": case}

    def secret(f: dict) -> bool:
        name = f["path"].name
        if NOT_SECRET.match(name):
            return False
        if CODE_SECRET.search(name) or (name.lower().endswith(".key") and f["size"] < SMALL_KEY):
            return True
        return bool(SECRET.search(name)) and f["kind"] != "code" and f["path"].suffix.lower() not in {".md", ".html"}

    result["secrets"] = sorted(f["rel"] for f in files if secret(f))

    ages = {"last_30_days": 0, "last_year": 0, "older": 0}
    for f in files:
        days = (now - f["mtime"]) / 86400
        ages["last_30_days" if days <= 30 else "last_year" if days <= 365 else "older"] += 1
    result["age"] = ages

    top: dict[str, dict] = defaultdict(lambda: {"files": 0, "bytes": 0, "newest": 0.0, "readme": False})
    for f in files:
        parts = Path(f["rel"]).parts
        name = parts[0] + "/" if len(parts) > 1 else "(root)"
        entry = top[name]
        entry["files"] += 1
        entry["bytes"] += f["size"]
        entry["newest"] = max(entry["newest"], f["mtime"])
        if len(parts) == 2 and parts[1].lower() == "readme.md":
            entry["readme"] = True
    result["folders"] = {name: {"files": e["files"], "bytes": e["bytes"], "readme": e["readme"],
                                "newest": time.strftime("%Y-%m-%d", time.localtime(e["newest"]))}
                         for name, e in sorted(top.items(), key=lambda kv: -kv[1]["files"])}

    big_text = sorted((f for f in by_kind["text"] if f["size"] > 15 * 1024 and f["path"].suffix.lower() in {".md", ".txt", ".rst"}),
                      key=lambda f: -f["size"])[:8]
    result["big_text"] = [{"file": f["rel"], "kb": round(f["size"] / 1024, 1)} for f in big_text]
    result["_files"] = files
    return result


def mb(size: int) -> str:
    return f"{size / 1048576:.1f} MB" if size >= 1048576 else f"{size / 1024:.0f} KB"


def show(result: dict, limit: int) -> None:
    files = result["files"]
    print(f"Survey of {result['root']}: {files} files, {mb(result['bytes'])}\n")

    print("SIZE")
    for kind, entry in result["kinds"].items():
        print(f"  {kind:<9} {entry['files']:>5} files  {mb(entry['bytes']):>9}")
    print(f"  An agent can read {result['readable_as_is']} of {files} files as they are. "
          f"{result['need_conversion']} need conversion before a fact in them can be cited by page.")

    documents = [g for g in result["copy_groups"] if not g["data"]]
    data = [g for g in result["copy_groups"] if g["data"]]
    print(f"\nCOPIES: {len(documents)} groups of documents and other files with identical content; "
          f"{result['copy_files_extra'] - result['data_copy_files_extra']} files and "
          f"{mb(result['copy_bytes_extra'] - result['data_copy_bytes_extra'])} are extra")
    for group in documents[:limit]:
        print(f"  {mb(group['bytes']):>8}  " + "  =  ".join(group["files"]))
    if len(documents) > limit:
        print(f"  ... and {len(documents) - limit} more groups")
    if data:
        print(f"\nDATA COPIES: {len(data)} groups of identical data files (databases, tables, exports); "
              f"{result['data_copy_files_extra']} files and {mb(result['data_copy_bytes_extra'])} are extra. "
              f"A copy of data is often a deliberate snapshot or backup: ask before moving any")
        for group in data[:limit]:
            print(f"  {mb(group['bytes']):>8}  " + "  =  ".join(group["files"]))
        if len(data) > limit:
            print(f"  ... and {len(data) - limit} more groups")

    print(f"\nVERSIONS: {len(result['version_families'])} families of names that differ only by a version word; "
          f"{result['version_files']} files in them")
    for family in result["version_families"][:limit]:
        print(f"  {family['family']}: {len(family['files'])} files, {family['contents']} different contents; newest: {family['newest']}")
    if len(result["version_families"]) > limit:
        print(f"  ... and {len(result['version_families']) - limit} more families")
    if result["version_families"]:
        print("  The newest file is not always the true one. The owner says which is.")

    print("\nSYSTEM FILES")
    if not result["system_files"]:
        print("  none: no instruction file, no state file")
    for item in result["system_files"]:
        cost = f", about {item['tokens']:,} tokens" if "tokens" in item else ""
        print(f"  {item['file']}: {item['kb']} KB{cost}")
    if result["system_files_deeper"]:
        print(f"  and {result['system_files_deeper']} more with such names deeper in the tree (folder contracts, plans or copies)")
    if not result["has_entry"]:
        print("  No entry file (AGENTS.md or CLAUDE.md): every session starts from nothing.")

    names = result["names"]
    print(f"\nNAMES: {names['non_latin']} with non-Latin letters, {names['with_spaces']} with spaces, "
          f"{len(names['very_long'])} very long, {len(names['case_collisions'])} that differ only in letter case")
    for item in names["case_collisions"][:limit]:
        print(f"  case    {item}")
    for item in names["very_long"][:3]:
        print(f"  long    {item[:110]}...")

    print(f"\nKEYS: {len(result['secrets'])} files look like secrets by their name (content not read)")
    for item in result["secrets"][:limit]:
        print(f"  {item}")

    age = result["age"]
    print(f"\nAGE: {age['last_30_days']} files touched in the last 30 days, {age['last_year']} in the last year, {age['older']} older than a year")

    print("\nFOLDERS")
    for name, entry in list(result["folders"].items())[:limit + 4]:
        print(f"  {name:<28} {entry['files']:>4} files  {mb(entry['bytes']):>9}  newest {entry['newest']}  "
              f"{'README' if entry['readme'] else 'no README'}")

    if result["big_text"]:
        print("\nLARGE TEXT FILES, over 15 KB (read by section, or split)")
        for item in result["big_text"]:
            print(f"  {item['file']}: {item['kb']} KB")

    print("\nFIRST MOVES")
    harnessed = (Path(result["root"]) / "AGENTS.md").is_file()
    moves = ["This folder has an entry file already: run check.py for the system files. The lists above show what piled up around them."] if harnessed else [
        "Do not move, rename or delete anything yet. A pile that is declared unprocessed costs a session nothing."]
    if not harnessed:
        moves.append("Put the harness beside the pile: python init.py <this folder> --level 2. It writes only files that do not exist. "
                     "Level 3 if a text leaves the building or a second agent works here.")
    if result["secrets"]:
        moves.append(f"List the {len(result['secrets'])} key files in .gitignore today, and never upload them.")
    if result["version_families"]:
        moves.append(f"Take the next real task. For the version families it touches (of {len(result['version_families'])}), ask the owner which file is the true one. Leave the others.")
    if result["need_conversion"]:
        moves.append(f"Convert only the documents that task needs (of {result['need_conversion']}), keep the page markers, and index them.")
    extra_documents = result["copy_files_extra"] - result["data_copy_files_extra"]
    if extra_documents:
        moves.append(f"The {extra_documents} extra copies of documents can go to _archive/ after the owner's yes. They are identical, so nothing is lost.")
    if result["data_copy_files_extra"]:
        moves.append(f"Ask the owner whether the {result['data_copy_files_extra']} extra copies of data files are snapshots or backups "
                     f"they keep on purpose, before any of them moves.")
    if not harnessed:
        moves.append("Then follow references/from-a-mess.md, one task at a time.")
    for number, move in enumerate(moves, 1):
        print(f"  {number}. {move}")
    if not harnessed:
        tops = [name.rstrip("/") for name in result["folders"] if name != "(root)"]
        print("\n  To declare the pile unprocessed after init, put this line in harness.json:")
        print('    "unprocessed_dirs": ' + json.dumps(tops, ensure_ascii=False))


def write_index(result: dict, target: Path) -> int:
    """A draft table of the documents that need conversion, for the owner to fill in. Returns how many."""
    documents = sorted((f for f in result["_files"] if f["kind"] in NEEDS_CONVERSION), key=lambda f: f["rel"])
    code = {f["rel"]: f"S{n:03d}" for n, f in enumerate(documents, 1)}
    first_of: dict[str, str] = {}
    families = {path: v["family"] for v in result["version_families"] for path in v["files"]}
    lines = ["# Sources: draft index", "",
             f"Written by survey.py on {time.strftime('%Y-%m-%d')} for {len(documents)} documents. Nothing was moved.",
             "The owner fills in the last two columns: keep (true copy), archive (older version or copy), or internal.",
             "", "| Code | File | Kind | Modified | KB | Same content as | Version family | Keep or archive | Visibility |",
             "|---|---|---|---|---|---|---|---|---|"]
    for f in documents:
        same = ""
        if "sha" in f:
            same = first_of.get(f["sha"], "")
            first_of.setdefault(f["sha"], code[f["rel"]])
        lines.append(f"| {code[f['rel']]} | `{f['rel']}` | {f['kind']} | {time.strftime('%Y-%m-%d', time.localtime(f['mtime']))} "
                     f"| {f['size'] / 1024:.0f} | {same} | {families.get(f['rel'], '')} | | |")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return len(documents)


def main() -> int:
    parser = argparse.ArgumentParser(description="Survey of a folder that has grown without a system. Read-only.")
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="folder to survey (default: the current folder)")
    parser.add_argument("--index", type=Path, metavar="FILE", help="also write a draft index of the documents to FILE")
    parser.add_argument("--json", action="store_true", help="print the numbers as JSON")
    parser.add_argument("--limit", type=int, default=12, help="how many rows to show per list (default 12)")
    args = parser.parse_args()

    root = args.root.absolute()
    if not root.is_dir():
        print(f"No such folder: {root}", file=sys.stderr)
        return 2
    if args.index and args.index.exists():
        print(f"{args.index} exists already. Nothing was surveyed and nothing was written.", file=sys.stderr)
        return 2
    result = survey(root)
    if not result["files"]:
        print(f"{root} holds no files. Nothing to survey.", file=sys.stderr)
        return 2
    written = write_index(result, args.index) if args.index else None
    if args.json:
        numbers = {key: value for key, value in result.items() if not key.startswith("_")}
        if args.index:
            numbers["index"] = {"file": str(args.index), "documents": written}
        print(json.dumps(numbers, indent=2, ensure_ascii=False))
    else:
        show(result, args.limit)
        if args.index:
            print(f"\nDraft index of {written} documents written to {args.index}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
