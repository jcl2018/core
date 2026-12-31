# Changelog

Each shipped change to the loop gets a number, a tag with that number and a short note here. The newest version stands first.

## 1.1.1

`promises.md` of core stands under the three principles: Charlie's control, the loop, the guardrails, each sorted by topic. A new topic gets its principle in the list `PRINCIPLES` of `test.py`, or the script refuses to write the file. Two promises on bugs that said nearly the same are one now. Nothing changes for other repos.

## 1.1.0

What is Charlie's has a folder of its own, `human-doc`, with one short file for each principle: Charlie's control, the loop with self-improvement and a picture of both, and the guardrails with what Claude always asks first. A bug is written down with why no test case caught it. The folder also holds `promises.md`, one table with every promise. Each repo that adopts core has one of its own there, and its next run cannot be merged without it. No test case is taken out, merged or made weaker before Charlie's yes: a script compares the test cases with the last finished run, and no run finishes with one gone that Charlie was not shown. The marks for promises that must never break are gone; nobody used them.

## 1.0.0

The first version with a number. Other repos on the same computer can adopt the loop: they get a few lines in their `CLAUDE.md` and work with the last shipped version. Nothing private goes to GitHub: the list of guardrails has a line for it with the number 0. Two rules are new: Charlie controls what is promised, whether the result is right, and anything that can't be undone, and Claude controls the rest; and when a promise can't be fully kept, Claude asks Charlie before step 7.
