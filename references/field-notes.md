# Field notes: what went wrong, and the rule that came of it

Each rule in the standard is there because something happened. These notes come from a few months of daily work in five projects of different kinds: an email outreach project built on documents and presentations, a search engine for an online shop, a pipeline that writes the product data of the same shop, an editorial harness for an association and its EU-funded projects, and one for a popular-science outlet. The agents were Claude Code, Codex and Gemini CLI. The projects are not named and the details are reduced to what a reader needs.

## Size

**1. An entry file of 179 lines weighed 75 KB.** The lines were paragraphs. A budget counted in lines would have passed it. Every session paid for all of it. *Rule A2: lines and kilobytes, whichever comes first.*

**2. Four rules about how a letter should open, each cancelling the one before, all in the entry file.** The agent had to read the chain to find the rule in force, and sometimes stopped one link early. *Rule B6: edit the rule where it lives; the history goes to the decisions file.*

**3. The next-steps file reached 95 KB and the progress file 87 KB.** Both were read at the start of every session. Most of the next steps were done. *Rule B3: open items only; older months to the archive, word for word, after their open items are carried over.*

**4. A catalogue that still held the books.** After a first tidy-up the entry file pointed to shelves of decisions by topic, and was still 38 KB, because the reporting format, the traps and the commands had stayed. *Rule A2 again, and the table "Where does this sentence go?"*

## One home

**5. A status column in the folder map drifted in two days.** The map said a tool was at version 3.0; the tool said 3.1.0. *Rule B2: no status in the entry file or in a map.*

**6. Two copies of a project folder, each edited by a different session.** *Rule B5, and the sentence at the top of the entry file that names the only working folder.*

**7. Numbers copied from one project into another, with a note that the original wins.** The note was right and nobody read it. *Rule B1: one home; the other place points.*

**8. Five skills existed in three places under the same name, and no two copies were identical.** The tool ran its personal copy; the harness had meant its own. *Rule B5 for skills; see [layers](layers.md).*

**9. Three plan files in one root.** Two were versions of the same plan. *Rule B2: say which one wins, archive the rest.*

## Evidence

**10. A fact audit scored 93 per cent, and an expert reviewer still returned the text with 22 comments.** The audit checked that every claim had a source. Nothing checked whether the text suited its readers or showed the whole purpose of the organisation it described. *Sensors for more than one thing: the rubric, and reviewers with different roles.*

**11. The audit made one claim worse.** It narrowed a sentence to match its cited source. The reviewer challenged exactly that wording, because another body had published the opposite a year earlier. The claim had been checked against its source, not against the field. *Rubric criterion 2: for every absolute claim, a search for a counter-example.*

**12. Conditions fell off.** "Only under the conditions of article..." became a plain statement on its way through two summaries. *Rule C2: the condition stays in the same entry, with the safe wording.*

**13. Something said in a meeting was written up as a result.** *Rule C1: "reported" is a status of its own, and it is not "delivered".*

**14. A converter silently dropped the tables from four documents.** *The sources rule: a converted file is accepted only after a completeness check.*

**15. The date in a file name and the date in the text disagreed, three times.** A wrong date would have put a decision in the wrong month. *"DATE TO CONFIRM" at the top, with the evidence.*

## Checks

**16. The end-of-session check ran when the agent remembered it.** *Rule E4: a hook runs it. At session start, not at session end, where the output never reaches the model.*

**17. A check that had nothing to check looked like a pass.** The keep-out list was empty, so no phrase was found. *Rule E5: exit code 2, "nothing was checked".*

**18. "Ready".** Agents wrote it under their own work. *Rules E1 and E2: the first line of the verdict is `pass`, `fail: <why>` or `waiting: <who>`, and `pass` belongs to the script or the person who made the check.*

**19. One wrong search result was fixed with a rule for that one word.** Ten such rules later nobody could predict the behaviour. *Rule E7: a new mistake becomes a test case; the fix is general or it is not made.*

**20. "A lot of text, and I understand nothing."** The owner's reaction to a correct, complete report. *Rule E6: one sentence, done yes or no, what is left and who does it.*

**21. A permission prompt held a session for hours.** The guard asked a yes-or-no question while the owner was away. *A guard that denies with a reason, and passes when the owner's last message contains the agreed word.*

## Safety

**22. Renaming a file to `README.md` overwrote `readme.md`.** The system ignored letter case and gave no warning. *Rule F5, step 3.*

**23. The shell ate backslashes.** Code passed through a here-document arrived with control characters where the escapes had been. A second trap: an in-place edit removed the carriage returns from a file that needed them. Both were measured, dated and turned into a guard. *Rule F6.*

**24. A case-insensitive search did not fold Cyrillic.** A session waited 25 minutes for a line that had already been written in capitals. *Rule F6: record it once.*

**25. A global rule said "back up everything"; the project said the keys are never uploaded.** *Rule F1 states it at both levels; see [layers](layers.md).*

**26. Opinions about partners sat in meeting minutes, two folders away from texts for the public.** The rule against quoting them depended on the agent's attention. *Rules F2 and F3: named zones, and a list checked by code.*

## Memory

**27. Three instructions from the owner lived only in one tool's memory.** The other two agents never saw them. *Rule D5.*

**28. Lessons written by the model after a review, unread by any person, would have become rules.** *Rule D3: proposed in the reply, entered after approval.*

**29. A lesson for one project was applied to another.** Rules about one organisation's mission shaped a text about a different one. *Rule D3: scope tags.*

**30. A second model read the same rules and behaved differently.** *Rule G2: the walk test, and the same two or three test tasks for every model.*

## The checks themselves

These three came from the first outside tests of this repository, in December 2026.

**31. The last guard before a text left said "clean" when it could not read the text.** The keep-out check found nothing in a name written in a UTF-16 file, in Markdown italics, split by an HTML tag, broken by a zero-width space or separated by a tab in a Word file. Every case returned the same code as a clean text. *Rule E5: a check that cannot read its input says so; and a text is made plain before it is compared.*

**32. A session-start hook failed in silence.** On Windows `python` was missing, and the `exit 0` meant to keep a failing hook from blocking the session hid the failure as well. The session started as if the check had passed. *A hook exits 0 but says what did not run; see [layers](layers.md).*

**33. The repository of the standard failed its own check.** The first thing an outside reader did was run `check.py` on the repository itself, and it stopped for want of an entry file. Once it had one, the new check of paths in code spans reported nine example paths in the reference pages as missing. *The repository follows level 1; rule A3 lets a page of example paths be written down as an exception.*

## A migration of a large working project

These came from moving one project to the standard in December 2026, after four and a half months of daily work: an entry file of 148 KB, a next-steps file of 282 KB and a log of 590 KB.

**34. 343 lines were marked open, and most of them were not.** An item marked open on one date was done two weeks later; the work was recorded in a newer section and in the log, and the old mark stayed. A review with evidence found that only 141 of the 343 had no later record that closed them. Sorting them by eye would have lost some and kept many finished ones. *Rule B3: a finished item leaves the list in the same session. Step 5 of the migration: carry everything, then review each item with a quotation that a script checks.*

**35. A verbatim move broke six links, and nobody saw it for two and a half months.** A section went word for word from the root into a subfolder; its relative links now pointed one folder too low. A move done by script, which rebased every link and checked that every old line had exactly one new place, broke none in 1,077 lines. Its last line, "1077 of 1077 lines have a place", was the owner's proof that nothing was lost. *`move_text.py`, and the map the owner approves as its input.*

**36. A folder was moved into the archive, and its .gitignore patterns stayed behind.** Patterns such as `tool/data/` hold only for that path. After the move, 122 MB of data and the logs of customers' questions could have been committed with one `git add -A`; a check by hand with `git check-ignore -v` found it. Months earlier, a comment written after a pattern on the same line had made git ignore nothing, and 159 MB of cache were tracked. *Rule F5, a new step; the check warns about a pattern whose folder moved and fails a comment on the line of a pattern.*

**37. The walk test was run by a sub-agent of the session that had done the migration.** It had loaded the old entry file at the start of the session, before the migration. Its answers were right because it also opened the new files, but the test proved nothing. *The walk test runs after the last change, in a new process.*

**38. A style block was copied into the project, against the rule of one home.** The agent read the global file at the start of the session, before the owner had moved that block into a hook. The reference pages described exactly this collision, and the description did not prevent it. *Rule B1 across layers, checked by code: the same paragraph in the project and in a file loaded from outside it is a warning.*

**39. The task list reached 191 KB, with 573 ticked items, and the check did not see it.** Its name was not one the check knew, and "a new task replaces the list" was a rule nobody enforced. *`TASKS.md` as a role with a budget; a large file in the root that no role declares is a warning.*

**40. The entry file grew to 148 KB, week after week, and nothing showed it.** No hook ran the check; the project had no session-start hook, which the standard gave only from level 2. A budget says when a file has passed its line, not that it is heading there. *Rule E4 from level 1; `trend.py` compares the sizes with the last record and with a month ago.*

**41. "Commit" was taken to mean "upload".** The project had a private repository with its first version only; the last local commit was three months old, and 1,683 files had no earlier version, among them the owner's approvals. The safety net existed and was not used. *Rule F4: a local commit after each step of a migration; [git for owners](git-for-owners.md); the check notes system files in no commit.*

**42. Keys lived in plain text files.** A shop's key and secret sat in a `.txt` in the root, unignored for weeks; a `.env` two folders down was invisible to the check, which looked only one level deep. *Rule F1, checked in every folder, by file name and by the shape of a key.*

**43. Six of 25 broken links were in reports that scripts write again on every run.** Fixing them by hand was pointless. *`generated_dirs` in `harness.json`: their links are counted apart, as a note.*

**44. A warning that would stand for ever.** Only one tool read the rules, so `CLAUDE.md` was the entry file on purpose; the check could not record that choice, and an exception for the size of the entry file had no date to look at it again. *Rule A3: an exception may name rule A1, and may carry a review date.*

**45. A rule's topic written as code, not as a link.** The walk-test agent found the history of a rule only by searching. When the topic became a link, it was one step. *Step 3 of the migration; the check notes a word in code that names a file in the knowledge or memory folders.*

**46. A README kept a section "Status (30 July)" four months later.** The check read only the entry file for status. *Rule B2: a status heading in a README is a warning.*

**47. The check reported an example as a broken link.** A link written inside inline code, to show its form, was read as a real one. The check already skipped code blocks, not code within a line. *The link check skips inline code too.*

## The first outside test

**48. The check measured a software repository as if it were a harness, and buried the real weight.** The entry file was small and clean: about 970 tokens at session start. But the check took the public list of releases for the agents' log, warned that it was over its budget, and reported 1,052 missing paths, most of them files that the list of releases named as they were in older versions. Fifteen of 17 broken links sat in one folder of generated reports. The real cost, three text files of 2 MB, 454 KB and 407 KB that agents searched and read in pieces, did not appear at all. *A list of releases is not the log, and the old paths it names are history; most broken links in one folder point to `generated_dirs`; large text files are named with the advice of rule A4. The same test showed what the standard is for: the agent that read the report proposed level 1, an `AGENTS.md` before a second agent arrived, and no full migration.*

## Evidence for lessons and for changes

These three came from setting a published framework that improves the harness of an agent automatically against what the standard asked until 0.2. The framework is credited under "Sources and credit" in [the standard](../STANDARD.md).

**49. A lesson could rest on nothing.** The review in note 34 worked because every verdict had to quote its evidence and a script checked the quotation: 343 of 343 passed. Lessons had no such demand. The template asked for a source, but not for the kind of situation a lesson applies to, nor how sure it was, and nothing stopped a lesson drawn from one remark. That framework keeps each lesson with its situation, the operation, the evidence and a confidence, and writes no lesson when the record shows no concrete difference. *Rule D3: a lesson names when it applies, the rule, its evidence and how sure it is; with no evidence there is no lesson. The check warns about a lesson with no evidence.*

**50. Rule G3 had nothing to measure.** It says to remove what does not improve the next result, but no project wrote down what a change did after it was used. Version 0.2 changed six rules and added a dozen checks in one release; nobody can now say which of them helped. The framework records each edit as helped, hurt, no observed effect or confounded, and prefers confounded whenever several components changed at once or one run is all there is: an invented attribution misleads every later task. *Rule G3: a change gets its effect in the decisions file once it has been used, with "unclear" as the honest verdict for several changes or one run.*

**51. A note on how to find a fact is not the fact.** The standard asked for a source and a date on each fact, but not that a fact once checked be written down as the fact. A note that says how to find which command works, or which column matches which, leaves the next session to pay for finding it again. The framework tells its editor to write the verified fact itself into the harness, marked as holding in this workspace, because a rule that says how to find a mapping leaves the hardest step to the agent. *Rule C1: a fact checked in the project is written down itself, not as the way to find it again.*

## A comparison with a memory tool

These four came from reading a published tool that archives an agent's conversations beside this standard, and then testing the scripts here on the same points. The tool is credited under "Sources and credit" in [the standard](../STANDARD.md).

**52. The check knew three of eight kinds of keys.** Eight invented keys were given to it. It found those of GitHub, Anthropic and Google, and missed a database address with its password, a signed service token, the same token on its own, and the keys of Stripe and Hugging Face. It also missed a key named `OPENAI_API_KEY`, because it looked for `API_KEY` only at the start of a word. On twelve public repositories the same pattern raised six alarms, all six about the name of a variable. *Rule F1: more shapes, names with a prefix, and no alarm for a variable, a public token or a stand-in password. On the same twelve repositories: none.*

**53. The last guard before a text left passed a text with a key in it.** The keep-out check compared the text with the list of phrases and nothing else. A draft with a key and a database password ended with "0 hits" and exit code 0. *Rules F1 and F3: the keep-out check also looks for keys. It names the line and never prints the value. Both scripts hold the same patterns, and the self-test fails if they differ.*

**54. The session-start hook was silent after a compaction.** When a conversation is compacted, Claude Code loads the entry file again, but not the "now" file or the task file the agent had read. The template's hook ran only for a new or cleared session. This was found in the documentation, not seen in a project. *Rule E4: a second hook, for `compact`, tells the agent to read the "now" file and its task again.*

**55. A tool can add rules to every project without a trace in the report.** Claude Code loads every file in the global `rules/` folder in every session, unless the file names the paths it is for. The tool compared here writes five such files, 4.8 KB. The check counted the global `CLAUDE.md` and not the folder beside it. *The line `ABOVE` counts the folder, and the duplicate check of rule B1 reads it.*

## Work in the cloud, in parallel and without a person

These five came from setting a series of posts by the creator of a coding agent, on how he works with it, beside this standard. He works in the cloud, with several agents at once and with runs that start by the clock. The standard had one agent and its owner at the same computer. Nothing here was seen in a project: notes 56 and 57 come from reading the documentation beside the templates, notes 58 to 60 from tests on a generated project.

**56. The sensor that rule E4 rests on is missing in some sessions.** A cloud thread of a project in Claude Code loads the entry file, but runs no hook and applies no permission rule from the repository. The check at session start, the reminder after a compaction and the rule against reading `.env` all fall away, and nothing says so. The template told the agent to run the check at the end of a session and left the start to the hook. *Rule E4: the entry file also says it in words: if you see no report, run the check yourself.*

**57. "Never without a yes" was only a sentence.** The template's settings blocked the reading of `.env` and nothing else, while in auto mode the tool may push to the main branch without asking. This broke the standard's own rule that what matters is checked by code. The first idea, a question before every push, was wrong as well: a run that nobody watches would stop at it, and work that is not pushed is lost when the cloud computer is taken back. *Rules E3, E4 and F4: a question before what belongs to the owner, everywhere; a question before every push only on the owner's computer; a branch of its own for the agent in the cloud; and the lock on the server, which holds for all of them.*

**58. Two agents that finish at the same time stop each other.** Both followed the template to the letter and updated `NOW.md` and `LOG.md` at the end; the session-start hook had added a line to the trend's history on each branch. The merge stopped with a conflict in all three files. A setting of git (`merge=union`) joined the log and the history, but not `NOW.md`; and people report that the merge button of GitHub does not follow the setting. *The template: several agents at once leave the two files alone, and whoever brings the branches together updates them. `trend.py` keeps no record in a cloud copy.*

**59. A copy without the internal files passed the check with "No failures".** The keep-out list, the inbox and the raw sources are ignored by git, as they should be, so a copy made with git has none of them. `keep_out.py` said that nothing was checked. `check.py` gave one warning about a missing list, not a word about the two empty folders, and ended with "No failures". *Rule E5, for a whole copy: in a cloud copy the report names what is not there, and a text written there waits for its keep-out check.*

**60. The check had never had an answer from git.** Since the first version it asked git which files are ignored, with an option that git accepts only in another form. Git refused, the script took the refusal for "no repository here", and guessed from the lines of `.gitignore` instead. So a `.env` ignored by its path was reported as a failure; and a file with a key in it, in a repository that did not ignore it, was only a warning with exit code 0. The self-test passed all along, because its cases came out the same by guessing. A new test for note 59 needed the real answer and found it. *Rule E5: a check that got no answer must not go on as if it had one. The question is now put in the form git accepts, and the self-test has two cases in which guessing gives the wrong result. Trying the repaired check on a folder that belongs to another user, as on a network drive, showed the same silence once more: git does not trust such a folder and refuses. Now the check says so.*

## What did not need a rule

- **Numbered stage folders.** The work was organised by mode, not as one pipeline. Renaming folders would have broken the paths that skills and other agents held, for little gain.
- **A 60-line entry file.** The hard rules must be read on every task. They stayed, and the exception was written down.
- **More agents.** One agent that reads the right files at the right moment did the work. Orchestration was routing: Step 0 and the routers.
- **Approval by an agent.** The same posts say that most approvals at that company are made by an agent. Its own article on the subject is narrower: only changes of low risk pass without a person, and an agent's approval never counts as a person's. Rules E1 and E3 stayed as they were.
- **A look at one's own result, a reviewer, a list of tools, principles and risks, a monthly upkeep.** Good ideas from the same posts, with no incident here behind them yet. They are optional files (`init.py --add`), not rules. One that proves itself in a project can become a rule, with its own note.
- **More explanation.** When an agent went wrong, a longer paragraph rarely fixed it. Moving a file, splitting one, or adding a pointer did.
