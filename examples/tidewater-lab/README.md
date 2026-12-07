# Example: Tidewater Lab

A small invented project at level 3 of the Project Harness Standard, filled in. A coastal research group writes website news and a newsletter; a field ecologist reviews; the site lead approves. Nothing here is real.

Start at [AGENTS.md](AGENTS.md), as an agent would.

## What to look at

| To see | Open |
|---|---|
| An entry file with Step 0, modes, hard rules and no status | [AGENTS.md](AGENTS.md) |
| Facts with status labels, sources and a kept condition | [knowledge/saltmarsh/status.md](knowledge/saltmarsh/status.md) |
| A review saved word for word, then interpreted | [memory/reviews/2026-10-14-newsletter-field-ecologist.md](memory/reviews/2026-10-14-newsletter-field-ecologist.md) |
| Lessons that came from it, approved and scoped | [memory/lessons.md](memory/lessons.md) |
| A task contract, and a verdict that waits on a person | [work/2026-11-18-saltmarsh-open-day-news/](work/2026-11-18-saltmarsh-open-day-news/task.md) |
| What is open, the owner's items first | [NOW.md](NOW.md) |

The thread to follow: the reviewer's comment K02 (a figure from a meeting was printed as a result) became lesson L02, a status label REPORTED, a hard rule, and a row in the status file that the next draft was checked against.

## Try the checks

From this folder:

```
python checks/check.py
python checks/keep_out.py work/2026-11-18-saltmarsh-open-day-news/draft.md
python checks/keep_out.py memory/reviews
```

The first reports no failure. The second passes: the draft contains no phrase from the keep-out list. The third fails with a hit, because the review names its reviewer; that is why reviews are an internal zone.

The keep-out list here is `checks/keep-out.demo.txt` and is committed, because the project is invented. A real project keeps its list out of git.
