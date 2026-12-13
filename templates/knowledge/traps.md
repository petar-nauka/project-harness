# Traps of this machine and toolchain

Things that silently go wrong here: the shell, the operating system, encodings, a library, a service. Each is recorded once, with the date it was measured, so no session has to find it again. A trap that applies to every session and can be detected from a command is enforced by a hook; then this file says which.

Read the section for the tool you are about to use. Add a row when you measure a new trap; do not add a guess. Write what was found, not how to find it again: "on this machine, `python` opens the Store installer; use `py`", not "check which Python command works".

## {Shell, files and encodings}

| Measured | What goes wrong | Do this instead | Enforced by |
|---|---|---|---|
| {date} | {what happens, in one sentence, with the example that showed it} | {the safe way} | {hook file, or "nothing yet"} |

## {Services and tools}

| Measured | What goes wrong | Do this instead | Enforced by |
|---|---|---|---|
