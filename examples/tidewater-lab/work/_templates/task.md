# {{TITLE}}

One job: {the single thing this task produces}.
Mode: {mode}. Voice: {channel profile, or none}. Project: {project}.
Asked on 2026-12-07: "{the request, short, in the owner's words}".

## Inputs

- Working (this task): `{path to the raw document, the draft or the previous output}`
- Reference (every task of this kind): `{harness file, for example guides/channels.md}`
- Reference (every task of this kind): `{knowledge section}`

Do not load: {what an eager agent would wrongly pull in: all of the raw sources, other projects, earlier versions, internal material for anything that leaves the machine}.

## Result

{What is true when this is finished, in one or two sentences, with a number where there is one. For example "a reader who has never heard of the project can say in one sentence what it does", or "the page opens in under two seconds on a phone".}

Seen by: {how the agent looks at its own result before it reports: opens the page, runs the command, reads each figure beside its source}.

## Steps

1. If an input is missing or empty, stop and say which.

{Add a step only where the order matters or a command must be run exactly as written. Otherwise the way there is the agent's.}

## Outputs

- `{file}`: {what it is, and who it is for}

## Check

{One concrete act: who or what checks. For example "the owner reads the email and decides whether to send it", or "the test command passes and every failed case is resolved".} The result goes on the first line of `verdict.md`.

## Where it stands

- 2026-12-07, {agent}: {what was done; what is next}. Newest last, one line per session.
