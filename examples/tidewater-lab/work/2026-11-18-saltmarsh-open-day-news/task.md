# Open day news

One job: a website news item about the open day of 15 November 2026.
Mode: writing. Voice: website news. Project: SALTMARSH.
Asked on 2026-11-18: "Write up the open day for the website. Short. People should want to come to the next one."

## Inputs

- Working (this task): the sign-in count and the route of the visit, already in `knowledge/saltmarsh/status.md`
- Reference (every task of this kind): `guides/channels.md`, profile "Website news"
- Reference (every task of this kind): `knowledge/saltmarsh.md`
- Reference (every task of this kind): `memory/lessons.md`, tags `[ALL]` and `[NEWS]`

Do not load: `inbox/`, `memory/reviews/` (internal; the lessons already carry what matters), the newsletter archive.

## Result

A reader who missed the open day knows what the visitors saw and when they can come themselves. 150 to 300 words, every figure and date from a row marked FACT or PLANNED.

Seen by: reading the draft beside the rows it uses, and listing each figure and date with its row in `verdict.md`.

## Steps

1. If an input is missing or empty, stop and say which.
2. Use the "safe wording" column where it is filled.
3. Run `python checks/keep_out.py work/2026-11-18-saltmarsh-open-day-news/draft.md` from the project root.

## Outputs

- `draft.md`: the news item, for the field ecologist and then Lena

## Check

Lena reads the draft and decides whether it is published. The result goes on the first line of `verdict.md`.

## Where it stands

- 2026-11-18, agent: draft written; facts and keep-out checked; waiting on Lena. Next: the newsletter version, after her answer.
