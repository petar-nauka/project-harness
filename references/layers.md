# Layers: what loads when, and where the layers collide

A project's files are not the only instructions an agent receives. Global files, plugins, hooks, installed skills and a tool's own memory arrive too, and they were written at other times for other purposes. Most confusing behaviour in a well-built harness comes from a collision between layers, not from the harness.

This page describes a session on the owner's computer. A session in the cloud loads less: see [cloud, parallel agents and runs without a person](unattended.md).

The statements about Claude Code were checked against its documentation on 7 December 2026, and those on hooks and skills again on 8 and 24 December 2026 ([memory](https://code.claude.com/docs/en/memory), [skills](https://code.claude.com/docs/en/skills), [hooks](https://code.claude.com/docs/en/hooks)). Tools change; check again before relying on a detail. Statements about other tools are marked "test it".

## The layers, from widest to narrowest

| Layer | Example | Who sees it | Loaded |
|---|---|---|---|
| Global instructions of a tool | `~/.claude/CLAUDE.md` | that tool, in every project | every session |
| Global rules of a tool | `~/.claude/rules/*.md` | that tool, in every project | every session; a rule that names `paths` only with a matching file |
| Plugins and their hooks | a plugin that injects text at session start | that tool, where the plugin is enabled | every session |
| Skills list | personal, project, plugin and account skills | that tool | names and descriptions every session; the body when used |
| Project entry | `AGENTS.md`, through a pointer if needed | every agent | every session |
| Folder contract | `<folder>/README.md`; a `CLAUDE.md` or `AGENTS.md` in a subfolder | README: whoever opens it. The subfolder file: Claude Code, when it reads a file there | on demand |
| Task contract | `work/<task>/task.md` | whoever picks up the task | on demand |
| Tool memory | Claude Code's auto memory for the repository | that tool only | an index every session |

Rule D5 follows from the last row: what only one tool remembers does not exist for the next agent.

## Claude Code: the facts that matter here

**Entry files.**
- It reads `CLAUDE.md` at session start. Since version 2.1.277 it also reads `AGENTS.md` directly, but only when there is no `CLAUDE.md` in the working folder or above it.
- With both files present and no import, it reads `CLAUDE.md` and skips `AGENTS.md`. This is the failure `check.py` reports for a pointer without an import.
- A `CLAUDE.md` that contains the line `@AGENTS.md` loads both, and never loads `AGENTS.md` twice. The pointer is still worth keeping: it works in older versions and in sessions that cannot read `AGENTS.md` directly, and it is the place for Claude-only notes.
- An import path is relative to the file that contains it. Imports nest at most four levels deep. A path with spaces needs a backslash before each space, and an import inside backticks or a code block is not followed.
- The documentation suggests keeping each `CLAUDE.md` under 200 lines. The budget in this standard is stricter and also counts kilobytes.

**Skills.**
- Skills load from the personal folder (`~/.claude/skills/`), the project folder (`.claude/skills/`), plugins, and the account. A plain `skills/` folder in a project root is not one of these places.
- When a personal and a project skill share a name, the personal one wins. Plugin skills are namespaced and do not collide.
- A project skill replaces a skill that comes with Claude Code under the same name. The optional `verify` of this standard replaces the built-in one, which builds and runs an application; a personal skill named `verify` would win over both.
- A setting, `skillOverrides`, changes what Claude sees of a named skill: `on`, `name-only` (the name without the description), `user-invocable-only` (hidden from Claude, still in the `/` menu) or `off`. It does not reach plugin skills; those are managed through `/plugin`.
- Each skill's description is read at session start, cut at 1,536 characters. The full skill loads only when it is used.

So a harness that keeps its skills in `skills/`, as the one true copy for every agent, needs two things for Claude Code: the line in `AGENTS.md` that says "use the copies in `skills/`", and, for skills Claude should offer by itself, a small pointer skill in `.claude/skills/<distinct-name>/SKILL.md` whose body says "read and follow `skills/<name>/SKILL.md` in the project root". The distinct name matters because a personal skill of the same name would win.

**Hooks.**
- The output of a `SessionStart` hook is added to the context when the hook exits with code 0. That makes it the right place for the harness check: every session starts knowing which links are broken and which tasks wait.
- What a hook adds to the context is capped at 10,000 characters. Above that, Claude Code saves the output to a file and passes its path with the first 2,000 characters, and Claude is not asked to read the file. Run the check with `--brief`.
- `SessionStart` says how the session started: `startup`, `resume`, `clear`, `compact` or `fork`. The template runs the check for all but `compact`. Until 0.4 it left out `resume` and `fork`, so a session taken up again the next day began without a report.
- `SessionStart` fires again after a compaction, with the matcher `compact`. Claude Code then loads the project's `CLAUDE.md` again, but not the files the agent had read. The template has a second hook for this: one line that tells the agent to read the "now" file and its task again (checked on 22 December 2026).
- `SessionEnd` is the wrong place: those hooks share a budget of 1.5 seconds, and the documentation lists no output of theirs that reaches the model.
- A `Stop` hook can send the agent back to finish something, for example to record its work. It does so by returning `"decision": "block"` with a `"reason"`, which is what Claude reads next. A `systemMessage` is shown to the person and never reaches Claude, so a hook that only sets it changes nothing in the work.
- Guard a `Stop` hook against loops. Its input has `stop_hook_active`, which is true when Claude is already continuing because of a `Stop` hook: return nothing then. Ask for something at most once for the same set of files.
- A `PreToolUse` hook can allow, deny or ask. A guard that denies with a reason lets the agent pick the safe way by itself. A guard that asks opens a prompt and holds the session until a person answers: if the owner is away for hours, prefer a deny that passes only when the owner's last message contains the agreed word.
- A hook that fails must never stop the work, and must not look like a success either. Exit 0, but print one line that says what did not run: a silent exit 0 reads as a clean check.
- On Windows a command hook with `"shell": "bash"` runs in Git Bash, and without Git Bash the default shell is PowerShell. `python` is often missing there; the launcher is `py`. The template's session-start hook tries `python3`, `python` and `py`, and says so when none works.

Hooks exist for one tool. Every rule a hook enforces is also written in a file that every agent reads.

**Settings folders.**
- Claude Code keeps its global files in `~/.claude/` unless the variable `CLAUDE_CONFIG_DIR` names another folder. Someone with two accounts, for example a personal one and one for an organisation, often has two folders: `~/.claude` and `~/.claude-<name>`, with the variable set for the second.
- Each folder has its own global `CLAUDE.md`, its own `settings.json` with its own hooks, its own skills and its own memory of each project. A hook in one folder does nothing in a session of the other account: a style that a hook adds to every message must be in both, or the two accounts work under different instructions.
- `check.py --layers` measures, for each folder it finds (`CLAUDE_CONFIG_DIR`, `~/.claude`, `~/.claude-*`): the global `CLAUDE.md`, the project's memory index, the files that hooks print at session start or with every message, the plugins that have a session-start hook, and the descriptions of the skills. It prints names and sizes, never content, and warns when the folders differ in what they add to every message.

**Permission rules.**
- An `ask` rule stops for a person even in auto mode, also when the command is part of a longer line. It matches the command as it is usually written: `Bash(git push *)` does not see `git -C . push`.
- `.claude/settings.json` goes with the repository; `.claude/settings.local.json` stays on one computer. So the template asks before a push to the main branch, a merge and a release in the first, and before every push in the second.
- A rule for `Bash` does not cover PowerShell. The template names both for `git push` on the owner's computer.

## Other tools

- Codex and many other tools read `AGENTS.md` directly. Test it.
- Gemini CLI looks for `GEMINI.md` by default. A `GEMINI.md` with one import line makes the entry explicit. Test it.

The test is one question in a new session of that tool: "Which hard rules apply in this folder, and which file told you?"

## Collisions seen in practice

| Collision | What happens | Fix |
|---|---|---|
| The global file says every project must have certain files (a configuration block, a progress file) | The agent starts an onboarding the project does not want, or creates a second home for status | One sentence in the global file: if the project imports an `AGENTS.md`, that file is the configuration; create nothing else |
| The global file says "back up everything"; the project says `.env` is never uploaded | The wider rule wins by accident | An exception in the global file: secrets are never uploaded, anywhere |
| A style block is kept in the global file, in a hook that sends it with every message, and copied into each project | Three copies drift. Describing the collision here did not prevent it: an agent copied the block into a project while it migrated it | One home: what the hook sends. The others become a pointer or go. `check.py` warns about a paragraph of 200 characters or more that stands both in the project's entry file and in a file loaded from outside it; with `--layers`, also in the files hooks print |
| A plugin tells the agent at session start to invoke a skill before any reply | It overrides the owner's rule to ask first, and loads process skills meant for code into a writing project | Turn the plugin off for this project in the project's local settings |
| The same skill exists in the personal folder, in the account and in the project, all different | The tool runs a version the harness did not mean | One true copy; distinct names for project-only skills; the line in `AGENTS.md` |
| Procedures used once a month sit in the global file | Every session of every project pays for them | Move each to a skill; leave one line that names the trigger |
| A memory tool or another plugin installs its own rules, its own summary at session start and its own form of report | Two homes for status and decisions, and two forms of report; the rules are paid for in every project | Keep the tool as an archive to search. Turn off its rules and its summary where the harness has its own; `check.py` shows the cost of `rules/` under `ABOVE` |
| Notes live only in one tool's memory | Other agents never see them | Move the content into the harness; leave a one-line pointer in the memory |
| A hook names files the project has since renamed | The reminder fires for nothing, or never | `check.py --referrers` before a move; hooks are consumers too |

## A yearly look at the global files

Read each tool's global instruction file with one question per paragraph: does this belong to every project, or did one project teach it to me? Move the second kind into that project. What remains should be short: who the owner is, how to talk to them, and what is never done anywhere.
