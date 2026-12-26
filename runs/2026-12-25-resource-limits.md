# Run report: Resource limits for this computer

## Summary

- **Goal:** "start another run to add 2 more actually some resource requirements to the rail, for example memory or CPU. Help me figure out what necessary resources you need based on the the machine performance."
- **Result:** Heavy work waits when the processor or the memory of this computer is 90 percent full, and goes on by itself. Charlie said it is right.
- **Files and lines:** New: `machine.py` (137 lines) and `tests/machine.py` (331). Changed most: `run.py`, `breaks.py`, `page.py` and `test.py`.
- **Needs Charlie:** Nothing now. The decision below is answered.
- **Now at:** Finished
- **Aborted before:** 3 hours of work. Why: The work was done: the limit was reached while the run moved to Charlie's stop. From 21:04 to 22:19 the log counts 75 minutes as work, but most of that time the computer tried the planted faults and Claude worked on other runs (issue #134 is about the same kind of miscount). Solution: Go on. Only Charlie's verdict, the clean-up and the shipping are left. Charlie: "Like this building run limit, building time limit, idle hour. Should be a warning."
- **Ways back taken:** None
- **Page:** https://claude.ai/artifact/RzwMpd4Nxo6newE6hTMqpn
- **Checker:** Read again after the last fix
- **Skill questions:** None

| # | Decision | Claude recommends | Why | Reply |
| --- | --- | --- | --- | --- |
| 1 | Is this what you want? | Right | All 54 promises pass, and 367 of 368 planted faults are caught. The one miss is an old gap that you know (#14, #16) | "right", or what is wrong |

## The promises of this run

| # | When | What must happen | What must never happen | Mark | Old wording |
| --- | --- | --- | --- | --- | --- |
| 1 | Work runs on Charlie's computer | Two lines in the list of guardrails say how much of the processor and of the memory may be in use. A script measures both, over all programs | A number that Claude types, or a line that Charlie did not give | New | - |
| 2 | Heavy work is about to start: all checks, the planted faults, a browser or a new builder | It starts only while both are under their limits. At a limit it waits, and goes on by itself when there is room | A run that is aborted because the computer is busy, or work that Charlie has to start again | New | - |
| 3 | Something waits for the computer | The log says so, the page shows what waits and since when, and both bars stand with the other guardrails | Waiting that uses up the three hours of a run, or a run that stands still while nobody knows why | New | - |
| 4 | The planted faults are tried | Several are tried at once, as many as the limits allow, and Charlie's own programs go first | Another result than one after the other, or a computer that is slow for Charlie | New | - |

## The pictures of this run

### Heavy work waits for room

Promises: 1, 2, 3

| Place | Icon | Name | Note | Look |
| --- | --- | --- | --- | --- |
| a1 | play | Heavy work | wants to start | claude |
| a2 | gate | Room? | measured now | claude |
| a3 | check | It starts | in any run | claude |
| b1 | list | Your list | 90% and 90% | you |
| b2 | stop | It waits | not aborted | bad |
| b3 | page | The page | what waits, why | claude |

| From | To | Word | Look |
| --- | --- | --- | --- |
| a1 | a2 | - | good |
| b1 | a2 | - | good |
| a2 | a3 | yes | good |
| a2 | b2 | no | bad |
| b2 | b3 | - | good |

| Mark | Where | What it says | Result |
| --- | --- | --- | --- |
| 1 | a3 | With both under their limit the work starts at once. | pass |
| 2 | a2>b2 | With one at its limit the work waits, and starts when there is room. | pass |
| 3 | b2 | An hour of waiting adds nothing to the work time of the run. | pass |
| 4 | b2>b3 | The page names what waits and since when. | pass |
| 5 | b1>a2 | A number that is not the last one you gave fails. | pass |

### Planted faults side by side

Promises: 4

| Place | Icon | Name | Note | Look |
| --- | --- | --- | --- | --- |
| a1 | flask | Planted faults | 368 of them | claude |
| a2 | blocks | Side by side | as room allows | claude |
| a3 | count | One table | same result | claude |
| b2 | person | Your programs | go first | you |

| From | To | Word | Look |
| --- | --- | --- | --- |
| a1 | a2 | - | good |
| a2 | a3 | - | good |
| b2 | a2 | - | good |

| Mark | Where | What it says | Result |
| --- | --- | --- | --- |
| 6 | a2>a3 | Side by side gives the same table as one after the other. | pass |
| 7 | b2>a2 | While you use the computer, fewer are tried at once. | pass |

## What was delivered

| Promise | New test case | It would catch | Result |
| --- | --- | --- | --- |
| 1 | A number that is not the last one you gave fails. | A limit that Claude changes | Pass |
| 2 | With both under their limit the work starts at once. | Work that waits for nothing | Pass |
| 2 | With one at its limit the work waits, and starts when there is room. | A computer that you cannot use any more | Pass |
| 3 | An hour of waiting adds nothing to the work time of the run. | Waiting that looks like work | Pass |
| 3 | The page names what waits and since when. | A run that stands still and nobody knows why | Pass |
| 4 | Side by side gives the same table as one after the other. | A faster pass with other results | Pass |
| 4 | While you use the computer, fewer are tried at once. | Tests that take your computer away | Pass |

| # | Promise | What was built | Not covered |
| --- | --- | --- | --- |
| 1 | The guardrails hold two lines for this computer: the processor in use and the memory in use, each with a number that Charlie gave. A script measures both from the computer itself, over all programs and not only Claude's. | Two lines in the list: processor 90 percent, memory 90 percent. `machine.py` measures both over all programs. | It only knows Windows. On a computer it cannot measure, the work starts and says so. |
| 2 | Heavy work starts only while both are under their limits. Heavy work is a run of all checks, the planted faults, a browser or a new builder. At a limit it waits, and it starts by itself when both have been under for ten seconds. | All checks, the planted faults and the merge ask for room by themselves. Claude asks for a browser and a new builder. | Whether Claude asks before a browser or a builder rests on Claude. |
| 3 | Waiting for the computer is logged and does not count as work time. The page shows how much of each is in use, what waits and since when. | The log and the page say what waits, for what and since when. Both bars stand with the other guardrails. | When two jobs wait at once, some work beside them is not counted (#134, planned for its own run). |
| 4 | The planted faults are tried side by side, as many at once as the limits allow, and they give way to Charlie's own programs. The result is the same as one after the other. | `breaks.py` tries several faults at once, with a lower priority than your programs. One always goes on, so that the pass ends. | A full computer slows your other heavy work a little: new faults wait for it, those that run do not. |

- **Totals:** 54 of 54 promises pass, 4 of them new. 367 of 368 planted faults are caught, 57 of them new. Test code grew by 435 lines and what it tests by 279.
- **For accepting:** 31 planted faults gave the same result side by side and one after the other, in 1085 seconds against 1743. Three readings by a checker that did not build it; its faults are fixed.
- **Against accepting:** On a full day the planted faults of one run still take about an hour. When the computer is full, runs wait for each other.

## Step 1. Goal

- **Who:** Charlie
- **In short:** limits for the computer itself: memory and processor; Claude proposes the numbers
- **What happened:** Charlie raised the number of open runs from 2 to 4 and asked for limits on the computer itself in the same message: "start another run to add 2 more actually some resource requirements to the rail, for example memory or CPU."
- **Evidence:** Charlie's messages in the chat of 2026-12-25.
- **What changed:** Nothing.
- **Problems and fixes:** None.
- **Still open:** Nothing.

## Step 2. Promises

- **Who:** Claude
- **In short:** four promises; two new limits, measured on this computer; heavy work waits instead of an abort
- **What happened:** Claude measured the computer while two agents and the planted faults were working, and drafted four promises from it. Left out: a limit on disk space, because a try takes some megabytes and 36 GB are free; and a limit on the graphics card, because nothing uses it.
- **Evidence:** This computer has 4 cores (8 threads) and 15.9 GB of memory. With the planted faults five at a time the processor was at 94 to 100%, four at a time at 69 to 92%. They need 0.2 GB together. Memory in use was 69 to 70% all the time; an idle test browser alone held 0.9 GB. One run of all checks takes 14 seconds alone and 34 seconds next to the planted faults.
- **What changed:** Nothing.
- **Problems and fixes:** None.
- **Still open:** Nothing.

| # | Promise | Script | Checker |
| --- | --- | --- | --- |
| 1 | The guardrails hold two lines for this computer: the processor in use and the memory in use, each with a number that Charlie gave. A script measures both from the computer itself, over all programs and not only Claude's. | passes | met |
| 2 | Heavy work starts only while both are under their limits. Heavy work is a run of all checks, the planted faults, a browser or a new builder. At a limit it waits, and it starts by itself when both have been under for ten seconds. | passes, after the fixes | met at the second reading |
| 3 | Waiting for the computer is logged and does not count as work time. The page shows how much of each is in use, what waits and since when. | passes, after the fixes | met at the second reading |
| 4 | The planted faults are tried side by side, as many at once as the limits allow, and they give way to Charlie's own programs. The result is the same as one after the other. | passes | met; its check had one hole, now closed |

## Step 3. Yes

- **Who:** Charlie
- **In short:** both numbers are Charlie's: 90% and 90%; "Yes" to a pause instead of an abort, and to the four promises
- **What happened:** Claude recommended 85% for the processor and 85% for the memory. Charlie answered: "90% and90%". That sets both numbers. It does not say yes to a pause instead of an abort, or to the four promises, so nothing was built and Claude asked for these two again: wait instead of abort, and the four promises with 90% and 90%. Charlie answered: "Yes".
- **Evidence:** Charlie's two messages in the chat of 2026-12-25.
- **What changed:** Nothing.
- **Problems and fixes:** None.
- **Still open:** Nothing.

## Step 4. Tests fail first

- **Who:** Claude, with a builder that works only in the folder of this run
- **In short:** four promises added to the checks; all four failed before the code; written in two parts, around the merge of the run "Findings become runs"
- **What happened:** The checks were written in two parts, because the run "Findings become runs" changed the same files. Part A: the checks on measuring, on work that waits and on faults side by side. Part B, after that run was merged into this branch: the checks on the two lines of the list, on who asks for room, on the log and the page, and on `breaks.py`.
- **Evidence:** Before part A: "40 of 49 promises pass", with "there is no machine.py that measures this computer", "there is no machine.py that waits for room", "this promise has no check yet" and "there is no machine.py that tries the faults side by side". After the merge and before part B: "48 of 54 promises pass". Then the checks of part B failed with "the guardrails have no line that a script reads and that lets heavy work wait: processor in use", "a run of all checks does not ask for room first, or the checks on a copy ask too", "PRINCIPLES.md does not say that heavy work waits for room on this computer, and that this does not count as work time" and "the planted faults do not look at both limits before another one starts".
- **What changed:** New: `tests/machine.py`. `test.py` loads it and lists the four promises.
- **Problems and fixes:** Two places in `test.py` that older checks use had to follow promise 3 and the two new lines: the check on the log accepts "the computer" as a third turn next to Charlie and Claude, and the made-up list of guardrails has the two lines too.
- **Still open:** Nothing.

## Step 5. Build

- **Who:** Claude, with a builder that works only in the folder of this run
- **In short:** the computer is measured; heavy work waits for room and the log says so; both bars are on the page; planted faults go side by side
- **What happened:** `machine.py` measures the processor and the memory over all programs, lets work wait until both were under their limits for ten seconds, and tries faults side by side at a lower priority. `run.py room` uses it with the numbers of `GUARDRAILS.md` and writes in the log what waits. `python test.py` and `python breaks.py` ask by themselves; Claude calls the command for a browser and a new builder. The page shows both bars, and what waits, why and since when. After the reading of step 6 the build got notes: each job that waits keeps one small locked file in the ignored `pages/` folder of the first folder, so that all runs see it, and a file whose program is gone is no wait. The first real wait came at once: "all checks: waits for the computer, at its limit: Processor in use".
- **Evidence:** `python test.py`: "53 of 54 promises pass"; the one that fails asks for a row in `TESTED.md` for each new promise, which the full pass of `breaks.py` writes at step 6. 31 planted faults over 22 checks were tried on a frozen copy, at least two at once and then one after the other, each with a full check run: "different: 0 of 31", 1085 seconds against 1743. Another run kept the processor at 100% then, so the script of the builder allowed the second one without room. When the computer was freer, 14 faults were tried with the real rule: up to 5 at once, with room at 12 of 203 looks. The 42 new planted faults, one at a time and each with the check it is aimed at: 42 caught. The wait of a full check run is in the log of this run, with the turn "the computer". A run of all checks waited from 19:10 to 19:54 while another run filled the computer, and then started by itself. `/build-check`: its check "verify" fails on that same row in `TESTED.md`; its check "tests" says that `machine.py` and `tests/machine.py` have no test lane, and it did not certify the result because the log of this run changed meanwhile.
- **Gate:** Refused: `machine.py` and `tests/machine.py` are new files that its settings on main do not know (solved: pull request 136 added them to the settings on main, after Charlie's "yes to all three")
- **What changed:** New: `machine.py` and `tests/machine.py`. Changed: `GUARDRAILS.md`, `run.py`, `page.py`, `breaks.py`, `test.py`, `PRINCIPLES.md`, `TESTS.md` and `CLAUDE.md`. The branch took in the run "Findings become runs", with one clash in `test.py`: both sides had added checks at the same place, and both stayed. Nothing was deleted.
- **Problems and fixes:** On a full computer a program with a lower priority can stand still for many seconds, so a check that waited ten seconds for something could give up too early: it now counts its looks and not the seconds. `.gstack/pregate.json` now says that the test command covers `machine.py` and `tests/machine.py`, as it does for the other scripts; gstack reads that only from `main`.
- **Still open:** The full pass of `breaks.py` and the answer of gstack's gate, which asks GitHub and so was left to the session. Work that waits writes in the log, so a file changes while gstack's check runs, and gstack then does not certify that check: it has to be asked again when there is room. While work waits in the background and Claude does something else, that time is not counted as work either. The planted faults keep the processor near its limit, so other heavy work can wait until they are done: fixed at step 6. `breaks.py` looks for changed older checks only in `test.py`, not in `tests/machine.py`.

## Step 6. Evidence

- **Who:** Claude, with a checker that has a clean context
- **In short:** read three times by a checker; all four promises met; `/review` clean; 367 of 368 planted faults caught
- **What happened:** A reader with a clean context read the run against the promises and named eight points. All eight are fixed. 1: the merge waited without a word; now it asks for room itself, on the screen and with the time, and a merge that is ended leaves no job behind that waits. 2: two jobs that waited shared one line in the log; now the log goes back to work only when the last one has its room, also when a part is logged meanwhile. 3: planted faults held up other heavy work; now no new one starts while other work waits. 4: a killed wait stayed in the log; now its end is the last moment its program was seen, and the page no longer shows it. 5: a line about a wait could abort and commit; now it never does. 6: a log that could not be written let work start at the limit; now the work goes on waiting for room and says so. 7: nothing checked that `breaks.py` passes on its look at the computer; now a check does. 8: a report that is not there is refused. The second reading, of `b6c7b29`, found all eight gone and all four promises met. It named one thing that the fixes broke: while a job of the run had to wait, no line of the log was held against the two limits, so five failing tries did not abort a run. Now a try, a part or a step that Claude logs is its own line, held against both limits, and only the lines that a wait itself writes never abort. What Claude does beside such a job counts as work from the line it logs until the next line. The third reading, of `35b5a11`, found this repair good and nothing left to fix. `/review` read the whole change at the same commit and found nothing.
- **Evidence:** Before the fixes the changed checks failed with "the merge does not ask for room itself, on the screen, or the checks it starts ask once more where nobody sees it" and "another planted fault starts at one of the two limits, or while other heavy work waits"; the check of promise 3 stopped at the first call that did not exist yet. Each point then has a planted fault that is caught. A real program that held a note and was killed: held before, not held after. A real run of all checks was stopped while it waited, at 20:44: the next one put the end of that wait in the log by itself, at 20:44:57, and took its note away. The whole test command after the fixes: 52 of 54 promises pass. The two that fail are "What is tested, 1" (no full pass of `breaks.py` yet) and "Shipping, 4" (gstack's gate not asked yet). For the second reading both halves of the check failed first, with "what Claude does while a job waits in the background does not count as work from the line it logs" and "while a job waits, a try or a part that Claude logs is not held against the limits", and each half has a planted fault that is caught. The whole test command after this repair: again 52 of 54, with the same two that fail. The full pass of planted faults, one fresh copy for each: 365 of 368 caught. Two of the three misses can only be caught once `TESTED.md` has its rows for the new promises; they were tried again with the new table and are caught, and their row was written with that result. The third is the old gap of #14 and #16. No older promise changed: all 50 of main are here word for word.
- **What changed:** `run.py`, `machine.py`, `test.py`, `breaks.py`, `page.py`, one sentence in `GUARDRAILS.md`, and `tests/machine.py`.
- **Problems and fixes:** One new planted fault was missed at first, because the check did not look at the log while a job still waits: it does now. The check of promise 3 takes under 1 second in place of 4 to 7, and all four together 3 to 5 seconds: the check of promise 3 no longer makes real git folders.
- **Still open:** When two jobs wait at the same time, some work of Claude beside them is not counted (#134). It is part of the planned run "Fix the open issues that matter".

## Step 7. Real run

- **Who:** Charlie reads the status printout and the real output, and gives the verdict
- **In short:** Charlie: "right" (typed as "riht")
- **What happened:** Charlie read the message with what was delivered and answered the one decision. The message asked for the word "right", and Charlie typed "riht".
- **Evidence:** The page and the message in the chat.
- **What changed:** Nothing.
- **Problems and fixes:** None.
- **Still open:** Nothing.

## Step 8. Correction

- **Who:** Charlie says what is wrong; Claude goes back to step 4 or step 2
- **In short:** No correction
- **What happened:** No correction was needed: Charlie called the build right.
- **Evidence:** Step 7.
- **What changed:** Nothing.
- **Problems and fixes:** None.
- **Still open:** Nothing.

## Step 9. Clean-up

- **Who:** Charlie approves the cuts at step 7; Claude deletes what he approved, brings this report up to date and commits the run on its branch
- **In short:** nothing is cut; the run is committed on its branch
- **What happened:** Claude looked for checks to cut or merge and found none. No code changed after the full pass of planted faults, so its results still hold.
- **Evidence:** `TESTED.md`, under "Checks to cut or merge": None. `git log` on the branch `run/2026-12-25-resource-limits`.
- **What changed:** This report.
- **Problems and fixes:** None.
- **Still open:** Nothing.
- **Proposed deletions:** None. The tests grew more than what they test, 435 lines against 279, but the break script finds no check that catches no break and none that only repeats another.
- **Breaks caught:** 367 of 368. The one that is missed is the weak check #16.

## Step 10. Ship

- **Who:** Claude, after Charlie's "right" at step 7
- **In short:** `/gstack-ship`: tests pass, documents match the code; five faults found after the verdict are planned; pull request open
- **What happened:** `/gstack-ship` checked the branch against `main` and ran the test command. One reader rated the tests and another compared the documents with the code. The reader of the tests found five faults in how work waits for room, which Claude had not known at step 7. None gives a wrong verdict on a promise or changes a file of the product. By the rule in `TESTS.md` a fault that Claude finds after step 7 is planned for another run, so they did not stop this one, and Charlie was told at once.
- **Evidence:** The reader of the tests: 30 changed paths, 22 covered well, 3 weakly and 5 not at all. The reader of the documents found two wrong numbers in this report, which are corrected. gstack: "PREGATE: warn", "LANE: test pass". `python test.py`: "54 of 54 promises pass". The planted faults were not tried again, because no code changed since the full pass.
- **What changed:** `TESTED.md` and this report. Planned faults #138, #139, #140, #141 and #142; weak checks #137 and #143. So 12 faults are planned and 84 weak checks are open, and not the 7 and 82 that Charlie was shown at step 7.
- **Problems and fixes:** Claude had written here that the test command passes before it had run. The second reader of the documents saw it. The command then failed on three points of this report, which are corrected. It also waited ten minutes for the processor, because Claude tried the planted faults of another run with a tool of its own that does not give way.
- **Still open:** The five planned faults. Whether the merge ran is not in this report, because the report is part of the commit that is merged; the pull request shows it.
- **Pull request:** https://github.com/jcl2018/core/pull/144
