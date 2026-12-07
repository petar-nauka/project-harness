# Channels

A channel is where a text is published and who speaks in it. Step 0 in `AGENTS.md` picks the channel. Read the overview and the profile of your channel.

## Overview

| Channel | Speaks for | Length | Reviewer before publication | Lessons |
|---|---|---|---|---|
| Website news | Tidewater Lab | 150 to 300 words | the field ecologist, then Lena | `[ALL]`, `[NEWS]` |
| Newsletter | Tidewater Lab | 80 to 150 words per item | Lena | `[ALL]`, `[NEWS]` |

## Website news

- **Speaks for:** the lab, in the third person. "We" only in a quotation.
- **Reader:** people who live near the estuary. No specialist terms without a plain explanation.
- **Mandatory line:** the funding line from `knowledge/saltmarsh.md`, as the last sentence.
- **Facts from:** `knowledge/saltmarsh.md`, then `knowledge/saltmarsh/status.md`. Only rows marked FACT or PLANNED, with the "safe wording" where one is given.
- **Checks:** facts against the status file; `python checks/keep_out.py <draft>`.

## Newsletter

- **Speaks for:** the lab. Goes out on the last Friday of the month.
- **Format:** a shorter version of a website item, same facts, with a link to the full text.
- **Mandatory line:** the funding line once, at the foot of the newsletter, not under each item.
