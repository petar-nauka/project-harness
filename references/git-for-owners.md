# Git for owners: a snapshot is not an upload

This page is for the person who owns a project folder and does not use git every day. It explains the four words an agent will use, and what each one does to your files.

Git keeps the earlier versions of a whole folder. It is like the version history of an online document, with one difference that matters: the versions are stored in a hidden folder, `.git`, **on your computer**. Nothing goes anywhere unless someone sends it.

| Word | What it does | Leaves your computer? |
|---|---|---|
| **commit** | Takes a snapshot of the folder as it is now, with a short note. You can go back to any snapshot later | No |
| **push** | Sends your snapshots to a copy on a server, such as GitHub | Yes |
| **pull** | Brings the snapshots from the server copy to your folder | No (it receives) |
| **ignored** | A file listed in `.gitignore`: git never puts it in a snapshot, so it can never be pushed | No |

So an agent that commits after each step of its work gives you a way back, and uploads nothing. The standard asks for exactly that during a migration (rule F4). A push happens only when you ask for it, with one exception: an agent that works in the cloud pushes to a branch of its own, because the computer it works on is taken back afterwards. Your main branch does not change until you accept that branch ([more](unattended.md)).

## Is my folder a git repository, and does it have a copy on a server?

In the project folder:

```
git status
git remote -v
```

The first answers "not a git repository" if it is not one. The second prints nothing if the snapshots live only on your computer; otherwise it prints the address of the server copy. On GitHub, the page of that address says whether the copy is private.

## How old is my last snapshot?

```
git log -1 --format=%cd
```

`check.py` prints this too, in its `HISTORY` lines, with the system files that are in no snapshot at all. Work done since the last snapshot has no earlier version to go back to.

## Taking a snapshot

```
git add -A
git commit -m "What changed, in one line"
```

Before the first of these in a folder, check that `.gitignore` lists the keys and the large data, and run `python checks/check.py`: it fails a key file that git would take. `git add -A` takes everything that is not ignored.

## Going back

To see a file as it was in an earlier snapshot, without changing anything:

```
git log --oneline -- path/to/file
git show <the code of the snapshot>:path/to/file
```

To bring that version back into the folder, ask your agent, and say which file and which snapshot. It is a change like any other, and it can be undone the same way.

## What not to do

- Do not push a folder before you have looked at what is in it. Once a key has been pushed, deleting it later does not take it back: the key must be changed.
- Do not keep a second copy of the project "just in case". The snapshots are the copies.
