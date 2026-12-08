# Skills

The one true copy of each skill this project uses, in SKILL.md format. Open a skill through this catalogue and resolve its relative paths from the skill's own folder. The rules in `AGENTS.md` apply while a skill runs.

## Which skill first

| Task | Start with |
|---|---|
| {kind of task} | `{skill}/SKILL.md`: {what it coordinates} |

## Catalogue

| Skill | Use it when | Copied from, on | True copy |
|---|---|---|---|
| `{name}/` | {one line} | {source path or repository, date} | here |

## Rules here

- **One true copy.** For each skill, decide which copy is the true one: this folder, the tool's personal skills or the account's. The others are updated from it or removed. Until that is decided, the row says "undecided".
- **Same name, other version.** A tool may offer a skill of the same name from its own folders, and may prefer it over a project copy. For work in this project, read `skills/<name>/SKILL.md` here. A skill that exists only for this project gets a distinct name.
- **Not loaded by itself.** Most tools do not load a plain `skills/` folder. Either the agent opens the SKILL.md through this catalogue, or the tool's own skill folder holds a small pointer skill that says "read and follow `skills/<name>/SKILL.md` in the project root". See [references/layers.md](https://github.com/petar-nauka/project-harness/blob/main/references/layers.md) in the Project Harness repository.
- **Version on arrival.** A copied skill records where it came from and when. Local changes are listed in its folder, so an update from the source does not erase them.
- **Earlier versions** go to `_archive/` inside this folder.
