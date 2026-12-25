# Run report: three kinds of gaps

## Summary

- **Goal:** "how would you handle the findings like not covered with gaps in the loop with a proper handling?"
- **Result:** Charlie called the build right with his "yes". 41 of 41 promises pass; promise 3 of the run is only partly met. Every gap has one of three kinds, the page shows faults in full and the rest as counts, and Claude shipped the run with `/gstack-ship`. The merge is `python test.py merge` on the commit that holds this ending.
- **Files and lines:** `test.py` 1500, `breaks.py` 578, `page.py` 678, `PRINCIPLES.md` 199, `TESTS.md` 67, `CLAUDE.md` 13, `GAPS.md` 113, `TESTED.md` 112. Against `main`: twelve files changed, of which this report is the one new file; two older reports got one line each and one got two.
- **Needs Charlie:** Nothing. Unchecked: whether each gap has the right kind is Claude's judgment, read by separate readers and checked by no script.
- **Now at:** Finished
- **Ways back taken:** None
- **Page:** https://claude.ai/artifact/RzwMpd4Nxo6newE6hTMqpn
- **Checker:** Read again after the last fix
- **Skill questions:** `/build-check` asked nothing. `/review` leaves it to Claude whether an outside second model also reads the change. Claude chose no, because that is an outside service that costs money. `/gstack-ship` asked one thing: its reader of the tests rated 17 of 29 changed paths as well covered, just below gstack's floor, and the skill asks whether to write tests now or ship with low coverage. Claude chose to ship: the test cases are Charlie's, so Claude adds none without his yes, and the holes are on the list of gaps.

## The promises of this run

| # | When | What must happen | What must never happen | Mark | Old wording |
| --- | --- | --- | --- | --- | --- |
| 1 | A checker or Claude finds something the checks cannot see | It goes on the one list with its kind, who found it and whether Charlie accepted it. The kind is one of three: a fault that is not fixed, a check that is too weak, or something no script can see | An open gap without a kind, or a finding left only in a run report | Changed | Everything the checks cannot see is on one list of gaps in the repo, in plain words, with who found it and whether Charlie accepted it. Nothing a checker finds is left only in a run report. |
| 2 | Claude is about to stop at step 6 | A must-never-break promise has every break caught and no open gap. A fault that is not fixed is fixed, or it is a row in the decisions with the replies "fix" and "accept" | A known fault that is neither fixed nor put to Charlie, or a question to Charlie about a weak check or about something no script can see | Changed | Before Claude stops at step 6, a must-never-break promise has every break caught and no open gap. An ordinary promise may carry gaps, and Charlie is not asked about them. |
| 3 | A run changes a promise that has open weak checks | The run closes them before it adds new ones. At step 7 the page names each one still open on a changed promise, and gives both counts when more weak checks are open than when the run started | More weak checks open at the end of a run than at its start without the page saying so | New | - |
| 4 | Claude stops at step 7 | Each fault that is not fixed is shown in full. The weak checks are one count, and what no script can see is one standing line, "Rests on Claude", with its count | Weak checks or what rests on Claude listed row by row for Charlie, or put to him as decisions | New | - |

## What was delivered

| Promise | New test case | It would catch | Result |
| --- | --- | --- | --- |
| 1 | A row in the list of gaps without a kind, with a promise that does not exist, or missing from the middle must fail the test command. | A gap nobody can act on, or a row that quietly disappears | Pass |
| 2 | A made-up fault that nobody put to Charlie, or that was put to him without the replies "fix" and "accept", must fail; a made-up decision about a weak check must fail too. | A fault that stays hidden, and questions Charlie should not get | Pass |
| 3 | In a made-up run with 5 weak checks open against 4 at the start, the page must give both counts and name the two on changed promises; with 4 against 4 it must say nothing. | Weak checks that pile up unseen, and false alarms | Pass |
| 4 | In a made-up run, a fault that waits must stand on the page in full, an accepted one folded, one to be fixed apart, and no weak check may be listed. | A fault that is only a number, and a page full of things Charlie need not read | Pass |
| 4 | With one fault still to be fixed the page must not say "Healthy". | A green verdict over an open fault | Pass |

| # | Promise | What was built | Not covered |
| --- | --- | --- | --- |
| 1 | Everything the checks cannot see is on one list of gaps in the repo, in plain words, with its kind, who found it and whether Charlie accepted it. A gap has one of three kinds: a fault that is not fixed, a check that is too weak, or something no script can see. Nothing a checker finds is left only in a run report. | The list has a Kind column and every row is sorted. | 2 weak checks; one of them is that rows taken off the end of the list are not missed. Whether a kind is right rests on Claude. |
| 2 | Before Claude stops at step 6, a must-never-break promise has every break caught and no open gap. A fault that is not fixed is fixed before that stop, or it is a row in the decisions with the replies "fix" and "accept". An ordinary promise may carry weak checks and things no script can see, and Charlie is not asked about them. | The test command fails when a fault was neither fixed nor put to Charlie. Seven older faults are fixed, and parts of three others. | Eight faults are left, and Charlie accepted them at step 7. 3 weak checks. That Charlie accepted a fault is typed by Claude. |
| 3 | A run closes the weak checks on the promises it changes before it adds new ones. At step 7 the page names every weak check that is still open on a promise the run changed, and it says so, with both counts, when more weak checks are open than when the run started. | The break script counts the weak checks at the start of the run and now, and the page names the ones on changed promises. | Closing the older weak checks first is a rule for Claude; in this run two were narrowed and none was closed. 3 weak checks. |
| 4 | At step 7 a fault that is not fixed is shown in full. The weak checks are one count, and what no script can see is one standing line, "Rests on Claude", with its count. Neither of the two is listed row by row for Charlie. | The page has a part "What the checks do not cover": faults in full, one count, one line "Rests on Claude". | 2 weak checks. The printout in chat rests on Claude. |

- **Totals:** 41 of 41 promises pass. 170 of 171 planted faults are caught. Faults not fixed: 12, all accepted by Charlie, 8 of them at step 7 of this run. Weak checks: 60 open, 50 when the run started. Rests on Claude: 14.
- **For accepting:** Every gap has a kind now, the faults Charlie should know about are eight and not hidden among the rest, and seven older faults are gone.
- **Against accepting:** Promise 3 is only partly met: the two older weak checks on changed promises are narrower but still open, and the readers found more weak checks than the run closed (60 open, 50 when the run started). The tests grew by 320 lines and what they test by 58; no check can be cut, because each one catches a fault that no other catches.

## Step 1. Goal

- **Who:** Charlie
- **In short:** "how would you handle the findings like not covered with gaps in the loop with a proper handling?"; chosen for this run with "Yes"; started with "Go"
- **What happened:** During the run before this one Charlie asked: "how would you handle the findings like not covered with gaps in the loop with a proper handling?" Claude answered with a handling in three kinds and asked whether to build it in that run or the next. Charlie said "Yes", which chose the next run. After that run was merged Claude offered to start this one, and Charlie said "Go".
- **Evidence:** Charlie's three messages in the chat of 2026-12-25: the question, the "Yes" to the row "The three-kind handling of gaps: build it in the next run, or in this one?", and the "Go".
- **What changed:** Nothing in the repo. The run got its branch, `run/2026-12-25-three-kinds-of-gaps`, and this report.
- **Problems and fixes:** None.
- **Still open:** Nothing.

## Step 2. Promises

- **Who:** Claude
- **In short:** 4 promises drafted; 2 change earlier promises; 2 are new; drawn as when, must and never
- **What happened:** Claude drafted four promises from the handling Charlie chose. Promise 1 changes "What is tested, 3": every gap gets one of three kinds. Promise 2 changes "The tests, 2": a fault that is not fixed is fixed before the stop or goes to Charlie as one row, and he is still not asked about the other two kinds. Promises 3 and 4 are new: weak checks do not pile up without the page saying so, and step 7 shows faults in full and the other two kinds as counts. The part "The promises of this run" draws each as when, must and never.
- **Evidence:** The table below. The columns Script and Checker are filled in at steps 5 and 6.
- **What changed:** This report. No rule, test or code yet.
- **Problems and fixes:** The handling cannot be built without changing two promises Charlie approved earlier, because one names no kind for a gap and the other says he is not asked about gaps. Both are shown to him as changed, with the old wording.
- **Still open:** Charlie's yes at step 3.

| # | Promise | Script | Checker |
| --- | --- | --- | --- |
| 1 | Everything the checks cannot see is on one list of gaps in the repo, in plain words, with its kind, who found it and whether Charlie accepted it. A gap has one of three kinds: a fault that is not fixed, a check that is too weak, or something no script can see. Nothing a checker finds is left only in a run report. | pass | met |
| 2 | Before Claude stops at step 6, a must-never-break promise has every break caught and no open gap. A fault that is not fixed is fixed before that stop, or it is a row in the decisions with the replies "fix" and "accept". An ordinary promise may carry weak checks and things no script can see, and Charlie is not asked about them. | pass | met: the eight faults that were left were put to Charlie with both replies, and he accepted them |
| 3 | A run closes the weak checks on the promises it changes before it adds new ones. At step 7 the page names every weak check that is still open on a promise the run changed, and it says so, with both counts, when more weak checks are open than when the run started. | pass | partly met: gaps 20 and 31 are narrower and still open |
| 4 | At step 7 a fault that is not fixed is shown in full. The weak checks are one count, and what no script can see is one standing line, "Rests on Claude", with its count. Neither of the two is listed row by row for Charlie. | pass | met |

## Step 3. Yes

- **Who:** Charlie
- **In short:** "ye s"; both rows accepted; no promise edited
- **What happened:** Claude put two rows to Charlie: approve the four promises as drawn, and fix the small faults found while sorting in this run and bring the others to him at step 7. The message said that a bare yes accepts both. Charlie answered "ye s", which Claude read as yes.
- **Evidence:** Charlie's message "ye s" in the chat of 2026-12-25, in answer to the status printout of step 3.
- **What changed:** Nothing: he edited no promise line.
- **Problems and fixes:** His answer has a space inside the word. Claude read it as yes because nothing else fits; said to him at step 7.
- **Still open:** Nothing.

## Step 4. Tests fail first

- **Who:** Claude
- **In short:** Pass 1: 4 checks written first; all 4 fail; 35 of 41 promises pass before the build | Pass 2: checks for the faults the first two readings found; they fail: 35 and then 37 of 41 pass before the fixes
- **What happened:** Claude wrote the checks before any rule, list or page changed: the two changed promises got their checks rewritten and the two new promises got new ones. All four fail. Two older checks fail with them, because the table of what is tested and the planted faults do not know the new promises yet. After the first and the second reading at step 6 Claude wrote checks for the faults they had found, again before the fixes: 35 and then 37 of 41 promises passed.
- **Evidence:** `python test.py` before the build: "35 of 41 promises pass". The four promises of the run fail with these reasons: "TESTS.md does not name this kind of gap: a fault that is not fixed"; "TESTS.md does not say that a fault that is not fixed is fixed before the stop or is a row with the replies fix and accept"; "TESTS.md does not say: closes the weak checks on the promises it changes"; "TESTS.md does not say: shown in full".
- **What changed:** `test.py`: the checks of "What is tested, 3" and "The tests, 2" rewritten, two new checks, and the wording of the four promises.
- **Problems and fixes:** None.
- **Still open:** Nothing.

## Step 5. Build

- **Who:** Claude
- **In short:** All gaps sorted into 3 kinds; 7 older faults fixed and parts of 3 others, 2 rows closed that needed no fix; 8 faults left for Charlie; 41 of 41 promises pass
- **What happened:** Claude sorted every row of `GAPS.md` into the three kinds, wrote the rules into `TESTS.md` with short sentences in `PRINCIPLES.md` and `CLAUDE.md`, and taught `breaks.py` and `page.py` the three kinds. As Charlie approved at step 3, the small faults were fixed in this run: a gap that names no real promise now fails the test command (27); the rules say in the right place that cuts of checks share one row (29); the break script says so when it cannot compare with the right starting point (32); a changed note no longer counts as a changed check, and the page names the right step for merges (41); the pages of three older reports can be built (57); the needed Python version is written down (59); the rules say where a run starts when the last one was not merged (79); a test case that failed no longer looks like one that passed (part of 90); before step 6 the page says that its numbers on the tests may be old (part of 83); and the merge no longer ends like a refusal when `main` already holds the commit (part of 93). Then Claude ran `/build-check`.
- **Evidence:** `python test.py`: "41 of 41 promises pass". `python breaks.py`: "Breaks caught: 170 of 171"; the one miss is an old one, a round numbered in words. `/build-check`: "CHECK verify PASS", "CHECK tests PASS", "READY_FOR_SHIP". The merge tried on a throwaway copy where `main` already held the commit: "nothing to merge: main already holds this commit", exit status 0.
- **What changed:** `GAPS.md` (a Kind column for every row, new rows from this run), `TESTS.md`, `PRINCIPLES.md`, `CLAUDE.md`, `test.py`, `breaks.py`, `page.py`, `TESTED.md`, and one or two lines in three older reports so that their page can be built.
- **Problems and fixes:** One made-up table in a new check was put together in the wrong order, so two planted faults got past it; it is repaired and both are caught. The full run of the planted faults took five minutes; Claude ran the same faults side by side from a script outside the repo, which took about one minute and writes the same table.
- **Still open:** Nothing.

## Step 6. Evidence

- **Who:** Claude, with a checker that has a clean context
- **In short:** 3 readings with a clean context; every fault they found in this build is fixed; 170 of 171 planted faults caught; promise 3 is only partly met
- **What happened:** Claude ran `/review` on the changes: gstack's scan found no loosened check. The first reader called one promise met and three partly met, and found that a fault Charlie had answered still showed as one without an answer, that the page would raise a false alarm when it knows no starting count, and that an honest reason in the decisions could fail a check. It would also sort ten rows differently; Claude followed it for nine and kept gap 60, because nothing is wrong there today. The second reader found that the page could say "Healthy" with a fault still open, and that older reports showed every step as skipped. All of that is fixed, each with a check that failed first. The third reader, after those fixes, found that the page of older reports still showed done steps as skipped and that a count such as 4 smaller ones was read as the name of a gap, and three small holes in the new checks. Claude fixed all five, the reader read the fixes again, and two small things it still found were fixed and read once more. The holes the readers found are on the list of gaps, with their kind. After Charlie's verdict the reader of the tests in `/gstack-ship` found two more small faults in the checks of this run; they were fixed and read again, as told under step 10.
- **Evidence:** `python test.py`: "41 of 41 promises pass". `TESTED.md`: breaks caught 170 of 171; weak checks 60 open, 50 when the run started; rests on Claude 14. gstack's scan: "listed=0 eligible=0". The page was looked at as a picture at phone width.
- **What changed:** `test.py`, `breaks.py`, `page.py`, `TESTS.md`, `GAPS.md` and this report, as told under step 5.
- **Problems and fixes:** The run changed two promises that each had an open weak check (gaps 20 and 31). Claude made both narrower and closed neither: what is left needs a decision on what a gap that touches every promise means, or a judgment no script makes.
- **Still open:** Nothing. The eight faults that were left went to Charlie at step 7.

## Step 7. Real run

- **Who:** Charlie reads the status printout and the real output, and gives the verdict
- **In short:** "yes": the build is right; the eight faults that are left are accepted
- **What happened:** Claude stopped with the page, what was delivered as a short list for each promise, and three decisions: is the build right, accept or fix five faults of the page (gaps 39, 81, 82, 88 and 91), and accept or fix three faults of the scripts (gaps 35, 55 and 101). Each fault was written out in the message. The message said that promise 3 is only partly met and that a bare "yes" accepts all three recommendations. Charlie answered "yes".
- **Evidence:** Charlie's "yes" in chat, in answer to the three rows. Claude also told Charlie that it had read "ye s" at step 3 as yes, and Charlie did not object.
- **What changed:** `GAPS.md`: the eight faults say "Accepted".
- **Problems and fixes:** None.
- **Still open:** Nothing.

## Step 8. Correction

- **Who:** Charlie says what is wrong; Claude goes back to step 4 or step 2
- **In short:** No correction
- **What happened:** No correction: Charlie's "yes" accepted the build as it stands.
- **Evidence:** None yet.
- **What changed:** Nothing.
- **Problems and fixes:** None.
- **Still open:** Nothing.

## Step 9. Clean-up

- **Who:** Charlie approves the cuts at step 7; Claude deletes what he approved, brings this report up to date and commits the run on its branch
- **In short:** No cuts: Claude proposed none; the eight faults are marked accepted; the run is committed on its branch
- **What happened:** Charlie's "yes" at step 7 started the clean-up. Claude had proposed no cut, so nothing was deleted. Claude marked the eight faults as accepted, brought this report up to date and committed the run on its branch under the no-reply address.
- **Evidence:** `python test.py`: "41 of 41 promises pass". `python breaks.py`: "Promises with a check: 41 of 41. Breaks caught: 170 of 171. Open gaps: 86."
- **What changed:** Nothing was deleted. The run's twelve changed files are committed on the branch `run/2026-12-25-three-kinds-of-gaps`.
- **Problems and fixes:** None.
- **Still open:** Nothing.
- **Proposed deletions:** None. The tests grew more than what they test, 320 lines against 58, and `python breaks.py` finds no check that catches no break and none that only repeats another, so no merge is possible without losing a catch.
- **Breaks caught:** No cuts. 170 of 171 before and after.

## Step 10. Ship

- **Who:** Claude, after Charlie's "right" at step 7
- **In short:** `/gstack-ship`: tests pass, no weakened check, documentation current after four readings; two small faults in the new checks fixed; pull request open; the merge is `python test.py merge` on the commit that holds this ending
- **What happened:** `/gstack-ship` checked the branch against `main`, ran the test command, read the change for weakened checks, had a reader rate how well the tests cover the change, had a reader compare the documentation with the code, pushed the branch and opened the pull request into `main`. Charlie said nothing after his "yes" at step 7. The reader of the tests found two small faults in the checks of this run: a count such as "2 faults" was read as the name of a gap, and a table without a known count from the start of the run was refused. Claude fixed both, each after it was seen to fail, and the same reader confirmed the fixes. After the pull request opened, Claude added this ending and the link on the same branch. The one act left after this commit is the merge: `python test.py merge` runs every check on this commit and merges it into `main` only when all pass.
- **Evidence:** `gstack-ship-preflight`: "MERGE: up to date", "LANE: test pass (count unavailable) exit=0", "PREGATE: warn". `gstack-gate-diff`: "listed=0 eligible=0 inspected=0". The reader of the tests: 18 of 29 changed paths covered, 17 of them well. `gstack-docs-candidate result`: "DOCS_RESULT: ok status=current files_updated=0". `gstack-ship-release finish`: "EVIDENCE: FRESH label=test exit=0". `gstack-ship-release push`: "SECRETS: pass", "PUSH: pushed remote=origin". `gstack-post`: "POSTED: pr-create". `python test.py`: "41 of 41 promises pass". `python breaks.py`: "Breaks caught: 170 of 171".
- **What changed:** `/gstack-ship` changed no file in the repo. After Charlie's verdict Claude changed `test.py` (the two fixes), `GAPS.md` (three new weak checks, rows 105 to 107, and one old count) and this report. So the weak checks are 60 and not the 57 Charlie was shown at step 7. The pull request https://github.com/jcl2018/core/pull/3 is open.
- **Problems and fixes:** The reader of the documentation stopped three times on wrong counts and one wrong sentence in this report, and once named an old wrong count in the list of gaps. Claude corrected them, and the fourth reading found nothing. The reader of the tests proposed seven tests; Claude wrote none, because the test cases are Charlie's. They are in the pull request.
- **Still open:** Whether the merge ran is not in this report, because the report is part of the commit that is merged; the pull request shows it.
- **Pull request:** https://github.com/jcl2018/core/pull/3
