# Plan: building the harness for {{PROJECT}}

This file is the one home of the harness's status: what is built, what is next. Work through it from the top, one stage per session, and mark what is done here. Rules for the work are in `guides/harness-work.md`.

## How to start a work session

Connect the working folder and give this first request:

```
Read AGENTS.md, then PLAN.md. Tell me in three sentences which stage comes next
and what you need from me. Then do that one stage only, following
guides/harness-work.md. At the end, mark what is done in PLAN.md, record the
decisions in memory/decisions.md, and tell me what changed and how to test it.
```

## Stage 0. Skeleton

- [x] Entry file, pointer, `NOW.md`, `LOG.md`, `memory/decisions.md`, `harness.json` ({{DATE}}).
- [ ] {{OWNER}} fills in the first paragraph, the folder map and the hard rules of `AGENTS.md`.
- [ ] `python checks/check.py` shows no failure.

## Stage 1. Knowledge

- [ ] List the projects or topics in `knowledge/README.md`.
- [ ] For the first one: sources indexed in `knowledge/sources/`, a core file, and only the sections the next real task needs.
- [ ] {{OWNER}} confirms the core file.

## Stage 2. Guides and checks

- [ ] What a good result looks like: `checks/rubric.md`, with thresholds where a number exists.
- [ ] One approved example of a real input and a good output.
- [ ] The session-start hook runs the check (`.claude/settings.json`).

## Stage 3. First real task, then the walk test

- [ ] One real task, from request to verdict.
- [ ] The walk test (`checks/walk-test.md`) with an agent that has never seen this folder. Fix every failure in the structure.

## Keeping it alive

- [ ] Every two or three months: remove rules that never fired; script a check that never fails, or drop it; split a file that keeps growing; re-check facts last verified more than six months ago.

## Open questions for {{OWNER}}

- {question}
