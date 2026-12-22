#!/usr/bin/env python3
"""Keep-out check, Project Harness standard 0.3. Read-only: it never changes a file.

    python keep_out.py FILE_OR_FOLDER [...]              check against the project's keep-out list
    python keep_out.py --list OTHER.txt FILE_OR_FOLDER   check against another list (for tests)

Fails when a text contains a phrase from the keep-out list: names, opinions about partners, embargoed
items and internal working names that must never leave the project. Fails also when a text holds what looks
like a key, a token or an address with a password (rule F1); the value is never printed. Run it on every text
and email before it leaves (STANDARD.md, rule F3).

The list is the file named by "keep_out_list" in harness.json (default checks/keep-out.txt).
List format: one phrase per line; lines starting with # are comments.
- Letter case is ignored and only whole words match, so "Ana" does not match "Banana".
- A phrase of several words matches across line breaks, tabs and punctuation.
- A word ending in * matches every word that starts with it: "Petrov*" matches Petrov, Petrova, Petrovi.
  Languages that change word endings need * or each form listed.
A script cannot catch a synonym or a paraphrase: that stays with the reviewer.

Before comparing, every text is made plain, so that a name cannot hide in its form:
- Encoding: UTF-8, UTF-16 and UTF-32 are recognised, with or without a byte order mark. A file that is
  none of these is read in each encoding of "keep_out_encodings" in harness.json (default cp1251 and
  cp1252), and a phrase found in any reading counts. The report says which file was not UTF-8.
- Unicode: letters are brought to one form (NFKC), so a letter written as a base and a separate mark
  matches the same letter written as one character, and a no-break space is a space. Invisible
  characters (zero-width spaces and joiners, soft hyphens, byte order marks) are removed.
- Markup: in .html and .md files the text is read twice, as written and with HTML tags removed (inline
  tags such as <b> join their text, other tags separate it), and a phrase found in either counts.
  Entities such as &nbsp; are decoded. The Markdown marks * ` and ~ are removed; an underscore separates
  words, so _Ivan_ is the word Ivan.
- Word, Excel, PowerPoint and OpenDocument: the text of every part, including footnotes, comments,
  headers, footers and text deleted with tracked changes. A tab or a line break inside a paragraph is a
  space.

Files read: .md, .markdown, .txt, .csv, .json, .html, .htm, .eml (every text part of the message),
.docx, .xlsx, .pptx, .odt, .ods and .odp. Files that may hold text but cannot be read here (.pdf, .doc,
.rtf, .msg and the like) are reported as not checked. In a folder, files of other types (pictures,
code, data) are counted in a note. In a folder the task and verdict files are skipped, because they are internal by
design; a file named on the command line is always checked.

Exit code: 1 a phrase or a key was found; 2 nothing was checked or something could not be checked: the list is
missing, empty or unreadable, harness.json is broken, or a file could not be read (rule E5); 0 otherwise.
A phrase or a key found wins over a file not checked: exit 1.

The idea and the list format come from icm-architect (assets/templates/keep-out.txt, scripts/quotes.py;
https://github.com/RinDig/icm-architect, MIT License, Copyright (c) 2026 Jake Van Clief).
The code is new. Standard library only.
"""

from __future__ import annotations

import argparse
import base64
import email
import email.policy
import html
import json
import re
import sys
import unicodedata
import zipfile
from collections import Counter
from pathlib import Path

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

PLAIN = {".md", ".markdown", ".txt", ".csv", ".json", ".html", ".htm"}
OFFICE = {".docx", ".xlsx", ".pptx", ".odt", ".ods", ".odp"}
SUFFIXES = PLAIN | OFFICE | {".eml"}
NOT_READABLE = {".pdf", ".doc", ".xls", ".ppt", ".rtf", ".msg", ".pages", ".numbers", ".key", ".epub", ".zip"}
FALLBACK = ["cp1251", "cp1252"]
KEY = "what looks like a key (value not shown)"

WORD = re.compile(r"[^\W_]+")
LIST_WORD = re.compile(r"[^\W_]+\*?")
INLINE_TAGS = r"b|i|u|s|em|strong|span|a|mark|small|sub|sup|code|kbd|abbr|font|ins|del|q|cite|tt|big|wbr"
INLINE_TAG = re.compile(rf"</?(?:{INLINE_TAGS})(?:\s[^<>]*)?/?>", re.I)
ANY_TAG = re.compile(r"<[^<>]+>")
COMMENT = re.compile(r"<!--.*?-->", re.S)
SCRIPT = re.compile(r"<(script|style)\b.*?</\1>", re.I | re.S)

# Office XML: which parts hold text, and which elements inside a paragraph are text or spacing.
PARTS = {
    ".docx": re.compile(r"word/(document|footnotes|endnotes|comments|header\d*|footer\d*)\.xml"),
    ".xlsx": re.compile(r"xl/(sharedStrings|worksheets/sheet\d+|comments\d*)\.xml"),
    ".pptx": re.compile(r"ppt/(slides/slide\d+|notesSlides/notesSlide\d+|comments/comment\d+)\.xml"),
    ".odt": re.compile(r"content\.xml|styles\.xml"),
    ".ods": re.compile(r"content\.xml"),
    ".odp": re.compile(r"content\.xml"),
}
PARAGRAPH_END = re.compile(r"</(?:w:p|a:p|text:p|text:h|si|c|row)>")
SPACING = re.compile(r"<(?:w:tab|w:br|w:cr|a:br|text:tab|text:line-break|text:s)\b[^>]*/?>")

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass


class Unreadable(Exception):
    """A file or a list that could not be read; it counts as not checked."""


def project(start: Path) -> tuple[Path, dict]:
    """The nearest folder with harness.json, from start upwards, and its settings."""
    for folder in (start, *start.parents):
        path = folder / "harness.json"
        if path.is_file():
            try:
                return folder, json.loads(path.read_text(encoding="utf-8-sig"))
            except (ValueError, UnicodeDecodeError) as error:
                raise Unreadable(f"{path} is not valid JSON: {error}") from error
    return start, {}


def decode(data: bytes, fallback: list[str]) -> tuple[list[str], str]:
    """The text of the bytes, and the name of the encoding. More than one text when the encoding had to be
    guessed: each fallback encoding gives one reading, and a phrase found in any of them counts."""
    for bom, name in ((b"\xef\xbb\xbf", "utf-8-sig"), (b"\xff\xfe\x00\x00", "utf-32"), (b"\x00\x00\xfe\xff", "utf-32"),
                      (b"\xff\xfe", "utf-16"), (b"\xfe\xff", "utf-16")):
        if data.startswith(bom):
            return [data.decode(name, errors="replace")], name
    try:
        utf8 = data.decode("utf-8")
    except UnicodeDecodeError:
        utf8 = None
    controls = sum(1 for c in utf8 if ord(c) < 32 and c not in "\t\n\r\f") if utf8 else 0
    if utf8 is not None and controls <= len(utf8) // 20:
        return [utf8], "utf-8"
    if len(data) % 2 == 0:  # UTF-16 without a byte order mark: ASCII text has zero bytes, Cyrillic text control bytes
        for name in ("utf-16-le", "utf-16-be"):
            try:
                text = data.decode(name)
            except UnicodeDecodeError:
                continue
            european = sum(1 for c in text if ord(c) < 0x0530 or 0x2000 <= ord(c) < 0x2070)
            if text and european / len(text) > 0.9:
                return [text], name
    if utf8 is not None:
        return [utf8], "utf-8"
    readings = [data.decode(name, errors="replace") for name in fallback]
    if not readings:
        raise Unreadable("not UTF-8, and no other encoding to try")
    return readings, " or ".join(fallback)


def plain(text: str, markup: bool) -> str:
    """The text as a reader sees it: tags and entities resolved, one form for every letter, no invisible characters."""
    if markup:
        text = COMMENT.sub(" ", SCRIPT.sub(" ", text))
        text = INLINE_TAG.sub("", text)
        text = ANY_TAG.sub(" ", text)
    text = html.unescape(text)
    text = unicodedata.normalize("NFKC", text)
    text = "".join(c for c in text if unicodedata.category(c) != "Cf")
    return re.sub(r"[*`~]", "", text)


def load_list(path: Path, fallback: list[str]) -> list[tuple[str, list[str]]]:
    """Every phrase in the list as (the line as written, its words in lower case, * kept)."""
    try:
        readings, _ = decode(path.read_bytes(), fallback[:1])
    except OSError as error:
        raise Unreadable(f"the keep-out list {path} cannot be read: {error}") from error
    phrases = []
    for line in readings[0].splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            words = LIST_WORD.findall(unicodedata.normalize("NFKC", line).casefold())
            if words:
                phrases.append((line, words))
    return phrases


def files(targets: list[str], internal: set[str]) -> tuple[list[Path], list[Path]]:
    """The files to check, and the files of a folder that were passed over because this check does not read them."""
    out, passed = [], []
    for target in targets:
        path = Path(target)
        if path.is_dir():
            for f in sorted(p for p in path.rglob("*") if p.is_file()):
                if f.name in internal or f.name.startswith("~$"):
                    continue
                suffix = f.suffix.lower()
                (out if suffix in SUFFIXES or suffix in NOT_READABLE else passed).append(f)
        else:
            out.append(path)
    return out, passed


def office(path: Path) -> list[tuple[str, str]]:
    """The text of each part of an Office or OpenDocument file, a paragraph per line."""
    pattern, out = PARTS[path.suffix.lower()], []
    with zipfile.ZipFile(path) as z:
        for name in sorted(z.namelist()):
            if pattern.fullmatch(name):
                xml = z.read(name).decode("utf-8", errors="replace")
                xml = SPACING.sub(" ", xml)
                xml = PARAGRAPH_END.sub("\n", xml)
                out.append((name, plain(ANY_TAG.sub("", xml), markup=False)))
    if not out:
        raise Unreadable("no text parts found")
    return out


def message(path: Path, fallback: list[str]) -> list[tuple[str, str]]:
    """The subject and every text part of an email (.eml)."""
    msg = email.message_from_bytes(path.read_bytes(), policy=email.policy.default)
    out = [("subject", plain(str(msg.get("subject", "")), markup=False))]
    for part in msg.walk():
        if part.get_content_maintype() != "text":
            continue
        data = part.get_payload(decode=True) or b""
        charset = part.get_content_charset()
        try:
            texts = [data.decode(charset)] if charset else decode(data, fallback)[0]
        except (LookupError, UnicodeDecodeError):
            texts = decode(data, fallback)[0]
        for text in texts:
            out.append((part.get_content_type(), plain(text, markup=part.get_content_subtype() == "html")))
    return out


def units(path: Path, fallback: list[str]) -> tuple[list[tuple[str, str]], str]:
    """The text of a file as (part, text) pairs, and a note on its encoding when it was not UTF-8."""
    suffix = path.suffix.lower()
    if suffix in OFFICE:
        return office(path), ""
    if suffix == ".eml":
        return message(path, fallback), ""
    if suffix in NOT_READABLE or suffix not in PLAIN:
        raise Unreadable(f"{suffix or 'no extension'}: this check cannot read the text of such a file")
    readings, encoding = decode(path.read_bytes(), fallback)
    markup = suffix in {".html", ".htm", ".md", ".markdown"}
    pairs = []
    for name, text in zip(encoding.split(" or "), readings):
        label = f"read as {name}" if len(readings) > 1 else ""
        pairs.append((label, plain(text, markup=False)))
        if markup:  # also with the tags removed; a phrase found in either reading counts
            pairs.append((label, plain(text, markup=True)))
    note = "" if encoding.startswith("utf") else f"not UTF-8; read as {encoding}"
    return pairs, note


def same(word: str, pattern: str) -> bool:
    return word.startswith(pattern[:-1]) if pattern.endswith("*") else word == pattern


def hits(text: str, phrases: list[tuple[str, list[str]]]) -> list[tuple[int, str]]:
    """(line number, phrase) for every place where a phrase occurs."""
    tokens = []
    for number, line in enumerate(text.splitlines(), 1):
        tokens += [(word.casefold(), number) for word in WORD.findall(line)]
    found = []
    for shown, words in phrases:
        for i in range(len(tokens) - len(words) + 1):
            if all(same(tokens[i + j][0], word) for j, word in enumerate(words)):
                found.append((tokens[i][1], shown))
    return sorted(set(found))


def key_lines(text: str) -> list[int]:
    """The numbers of the lines that hold what looks like a key."""
    return [number for number, line in enumerate(text.splitlines(), 1) if holds_key(line)]


def main() -> int:
    try:
        root, config = project(Path.cwd())
    except Unreadable as error:
        print(f"{error}. Nothing was checked.")
        return 2
    default = root / config.get("keep_out_list", "checks/keep-out.txt")
    fallback = [name for name in config.get("keep_out_encodings", FALLBACK) if isinstance(name, str)]
    parser = argparse.ArgumentParser(description="Keep-out check. Read-only.")
    parser.add_argument("targets", nargs="+", metavar="FILE_OR_FOLDER")
    parser.add_argument("--list", type=Path, default=default, help=f"keep-out list (default: {default})")
    args = parser.parse_args()

    if not args.list.is_file():
        print(f"No keep-out list at {args.list}: nothing was checked.")
        return 2
    try:
        phrases = load_list(args.list, fallback)
    except Unreadable as error:
        print(f"{error}. Nothing was checked.")
        return 2
    if not phrases:
        print(f"The keep-out list {args.list} has no phrases yet: nothing was checked.")
        return 2

    internal = {config.get("task_file", "task.md"), config.get("verdict_file", "verdict.md")}
    targets, passed = files(args.targets, internal)
    checked, found, keys, not_checked, notes = 0, 0, 0, [], []
    for path in targets:
        try:
            parts, note = units(path, fallback)
        except (OSError, zipfile.BadZipFile, Unreadable, ValueError, LookupError) as error:
            not_checked.append(f"{path}: {error}")
            continue
        checked += 1
        if note:
            notes.append(f"{path}: {note}")
        seen = set()
        for part, text in parts:
            for number, shown in [*hits(text, phrases), *((number, KEY) for number in key_lines(text))]:
                key = (number, shown) if path.suffix.lower() in PLAIN else (part, number, shown)
                if key in seen:
                    continue
                seen.add(key)
                found += 1
                keys += shown is KEY
                where = f"{path} ({part}, line {number})" if part else f"{path}:{number}"
                print(f"  HIT  {where}: {shown}")
    for item in notes:
        print(f"  NOTE  {item}")
    for item in not_checked:
        print(f"  NOT CHECKED  {item}")
    if passed:
        kinds = Counter(p.suffix.lower() or "(no extension)" for p in passed)
        print(f"  NOTE  {len(passed)} files of types this check does not read were passed over: "
              + ", ".join(f"{kind} {count}" for kind, count in sorted(kinds.items())))
    print(f"Keep-out: {checked} files checked against {len(phrases)} phrases, {found} hits"
          + (f", {keys} of them keys: take each one out, and change it if the text has already left (F1)" if keys else "")
          + (f", {len(not_checked)} not checked" if not_checked else ""))
    return 1 if found else 2 if not_checked or not checked else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        sys.exit(2)
    except Exception as error:  # an unexpected failure is "not checked", never "a phrase was found"
        print(f"The keep-out check stopped: {type(error).__name__}: {error}. Nothing was checked.")
        sys.exit(2)
