# Changelog

Each shipped change to the loop gets a number, a tag with that number and a short note here. The newest version stands first.

## 1.3.0

Each step has its skills, from the plugins Product Management and Engineering next to gstack. Claude uses them by itself at the nine steps, and only offers them for the next run and in self-improvement. The report has a new field, "Skills", and no run leaves a step before it says what each skill found or why it did not run. Each time a run comes to another step, the script prints at most three lines for the chat: where the run is, what was done, and what comes next. The picture of the loop shows the skills beside each step. No step can be jumped over any more unless Charlie says so, a second pass through a step needs words of its own, and a stop has to say what it needs from Charlie. Runs that began before this keep their form.

## 1.2.0

One question, then build. At step 3 Charlie sees the promises and every old test case that would go, be merged or get weaker, and one answer covers both; the script does not let a run go on to the build before. The tests and the build are one step now, so the loop has nine steps, and Charlie's verdict is at step 6. Each idea and each bug is first compared with the promises there are: a missing part only gets test cases, and a promise that is new, reworded or merged waits for the yes. The report has two new places, "Where each idea goes" and "Failed first". Runs that began with ten steps, also in other repos, keep them to the end.

## 1.1.1

`promises.md` of core stands under the three principles: Charlie's control, the loop, the guardrails, each sorted by topic. A new topic gets its principle in the list `PRINCIPLES` of `test.py`, or the script refuses to write the file. Two promises on bugs that said nearly the same are one now. Nothing changes for other repos.

## 1.1.0

What is Charlie's has a folder of its own, `human-doc`, with one short file for each principle: Charlie's control, the loop with self-improvement and a picture of both, and the guardrails with what Claude always asks first. A bug is written down with why no test case caught it. The folder also holds `promises.md`, one table with every promise. Each repo that adopts core has one of its own there, and its next run cannot be merged without it. No test case is taken out, merged or made weaker before Charlie's yes: a script compares the test cases with the last finished run, and no run finishes with one gone that Charlie was not shown. The marks for promises that must never break are gone; nobody used them.

## 1.0.0

The first version with a number. Other repos on the same computer can adopt the loop: they get a few lines in their `CLAUDE.md` and work with the last shipped version. Nothing private goes to GitHub: the list of guardrails has a line for it with the number 0. Two rules are new: Charlie controls what is promised, whether the result is right, and anything that can't be undone, and Claude controls the rest; and when a promise can't be fully kept, Claude asks Charlie before step 7.
