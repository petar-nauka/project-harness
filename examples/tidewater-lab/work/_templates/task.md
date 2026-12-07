# {{TITLE}}

One job: {the single thing this task produces}.
Mode: {mode}. Voice: {channel profile, or none}. Project: {project}.
Asked on 2026-12-07: "{the request, short, in the owner's words}".

## Inputs

- Working (this task): `{path to the raw document, the draft or the previous output}`
- Reference (every task of this kind): `{harness file, for example guides/channels.md}`
- Reference (every task of this kind): `{knowledge section}`

Do not load: {what an eager agent would wrongly pull in: all of the raw sources, other projects, earlier versions, internal material for anything that leaves the machine}.

## Steps

1. If an input is missing or empty, stop and say which.
2. {Step. A step that is code names its command, run from the project root.}
3. {Step.}

## Outputs

- `{file}`: {what it is, and who it is for}

## Check

{One concrete act: who or what checks. For example "the owner reads the email and decides whether to send it", or "the test command passes and every failed case is resolved".} The result goes on the first line of `verdict.md`.

## Where it stands

- 2026-12-07, {agent}: {what was done; what is next}. Newest last, one line per session.
