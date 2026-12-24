# Cloud, parallel agents and runs without a person

The standard grew up with one agent on the owner's computer and the owner beside it. Tools now offer three other ways to work: a session on a rented computer in the cloud, several agents at once, and a run that starts by the clock. The files of the harness work there too, but not all of what stands around them. This page says what is missing and what takes its place.

The statements about Claude Code come from its documentation, read on 24 December 2026 ([what reaches a cloud session](https://code.claude.com/docs/en/cloud-environments), [projects](https://code.claude.com/docs/en/projects), [scheduled tasks](https://code.claude.com/docs/en/routines), [permissions](https://code.claude.com/docs/en/permissions), [auto mode](https://code.claude.com/docs/en/auto-mode-config)). Projects and scheduled tasks are still previews and will change. What was tried here and what was only read is said at the end.

## What reaches which session

| | On your computer | Cloud session, one repository | Cloud thread of a project | Scheduled run in the cloud |
|---|---|---|---|---|
| `CLAUDE.md`, and through its import `AGENTS.md` | yes | yes | yes | yes |
| Hooks in `.claude/settings.json` | yes | yes | **no** | as the session it runs in |
| `ask` and `deny` rules in `.claude/settings.json` | yes | yes | **no** | as the session it runs in |
| `.claude/settings.local.json`, and all of `~/.claude/` | yes | no | no | no |
| Skills and agents in `.claude/` | yes | yes | yes, with exceptions | yes |
| Servers in `.mcp.json` | yes | yes | **no**; connectors of the account instead | as the session it runs in |
| Files that git ignores: the keep-out list, the inbox, raw sources, `.env` | yes | **no** | **no** | **no** |
| Somebody who can say "yes" | usually | when you look | when you look | **no** |

A cloud session with several repositories reads the hooks and rules of none of them.

## What follows

**1. The check may not have run.** The session-start hook is the first thing to go. So the entry file says it in words: if you see no report, run `python checks/check.py --brief` yourself (rule E4).

**2. "Never without a yes" needs a lock, not only a sentence.** In auto mode Claude Code may push to the repository it works in, the main branch included, without asking. There are three locks, and each has a hole that another one covers:

| Lock | Holds | Does not hold |
|---|---|---|
| `.claude/settings.json`: asks before a push to the main branch, a merge, a release | on your computer, and in a cloud session with one repository | in a thread of a project; for a command written another way, such as `git -C . push`, or a bare `git push` from the main branch |
| `.claude/settings.local.json`: asks before every push | on your computer | anywhere else: git ignores the file, on purpose. A question before every push would stop a run that nobody is watching |
| A protected main branch on the server | everywhere, against a direct push | against the merge of a pull request by an agent that works with your account; in a private repository on the free plan of GitHub, which does not offer it |

The third does not depend on the tool, so set it first. On GitHub: Settings, Rules, Rulesets, a new branch ruleset with enforcement set to Active, for the default branch, with "Require a pull request before merging". If you work alone, leave the number of required approvals at 0: nobody can approve their own pull request. Leave the list of those who may bypass it empty, or the lock does not hold for an agent that works with your account.

**3. The stored prompt is not a "yes".** The documentation says so too: a prompt that starts by the clock cannot approve what the run does. A run that meets an `ask` rule stops and waits. So the entry file has a section "When nobody can answer": do what needs no "yes", prepare the rest, and leave it waiting (rule E3).

**4. Work that is not pushed can be lost.** The cloud computer is taken back after a while, and the commits that were not pushed go with it. This is the one exception to "nothing is pushed unless the owner asks": there the agent pushes to a branch of its own (rule F4).

**5. The internal files are not there.** That is what `.gitignore` is for, and it is right. But a check that finds nothing in a missing folder reads like a clean one. In a cloud copy `check.py` prints a line `CLOUD` with what is missing, and a text written there waits for the keep-out check on the owner's computer (rules E5, F2, F3).

## Several agents at once

Every session ends by writing to `NOW.md` and `LOG.md`. Two agents that finish on two branches change the same lines, and git stops with a conflict.

- Each agent writes only in its own task folder, and in the description of its pull request.
- Whoever brings the branches together updates `NOW.md` and `LOG.md`, in the same session. That is one agent or one person, never each of them.
- `trend.py --save` does not add a record in a cloud copy. The monthly upkeep, which works alone, adds it with `--cloud`.
- `.gitattributes` joins the two versions of `LOG.md` when git merges on a computer. People report that the merge button of GitHub [does not follow it](https://github.com/orgs/community/discussions/9288), so it is a help and not the solution. It does nothing for `NOW.md`, whose lines change places.

## A prompt that works without you

The run cannot ask, so the prompt holds what a colleague would need before you leave for a week:

- **the result,** not the steps: "every broken link in `knowledge/` is fixed or listed", with a number where there is one;
- **where the facts are:** the folder, the page, the tool;
- **how it is seen:** what the agent opens or runs to look at its own result;
- **what stays for you:** the files or actions it only prepares.

```
Fix the broken links in knowledge/. The list is in the report of checks/check.py.
A link whose page is gone for good: do not guess a new one, list it.
Look at every link you changed by opening it. One draft pull request at the end.
Nobody can answer questions during this run.
```

`init.py --add upkeep` writes such a run for the harness itself.

## What not to send there

- A task that reads internal files. They are not in the copy, and that is the point.
- A text that must leave the same day. Its keep-out check is on your computer.
- The first task of a new kind. Do it once with the agent beside you; then you know what the prompt must say.

## Tried here, and only read

Tried: a level 3 project copied with git, with the check and the keep-out check run in the copy; two agents simulated on two branches and merged; the variable `CLAUDE_CODE_REMOTE` seen as `true` in a cloud session. Only read in the documentation: everything about threads of projects, scheduled runs and the behaviour of auto mode. To test a thread, start one with a single question: "Did you see a report of the harness check, and which file told you what you must never do here?"
