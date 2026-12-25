# Run report: showing what is tested and what is not

## Summary

- **Goal:** "how to build a good self-verification system to at least show what has been tested, what's the gap, and what's the coverage, and if it should be a fresh sub-agent, things like that."
- **Result:** Finished. Six promises are built: a table of what is tested, breaks on purpose, one list of gaps, a second reading by a checker, a part of the page, and cuts of checks. Charlie said "Yes" at step 7. All 28 promises pass the script, 67 of 68 breaks are caught, and 29 gaps are open and accepted by Charlie. Nothing was deleted.
- **Files and lines:** `test.py` 747, `breaks.py` 253, `page.py` 390, `PRINCIPLES.md` 171, `CLAUDE.md` 9, `GAPS.md` 36, `TESTED.md` 48, `runs/TEMPLATE.md` 125. The built pages are not kept in git.
- **Needs Charlie:** Nothing for this run. Still true: about half of the breaks only remove the words a check looks for, so the count of breaks caught says less than it seems (gap 19); nothing is pushed.
- **Now at:** Finished
- **Ways back taken:** Charlie says no: back to 2 (once)
- **Page:** https://claude.ai/artifact/XVt7ewPuH48BkHdXRTHAEa
- **Checker:** Read again after the last fix. The second reading found seven smaller things. Claude changed no script or rule after it and wrote all seven in `GAPS.md` as rows 24 to 30.



## Step 1. Goal

- **Who:** Charlie
- **In short:** "since I cannot control test cases, it's out of my context"; Show what is tested, the gaps and the coverage; Should it be a fresh sub-agent; "testing or you're checking is gonna explode"
- **What happened:** Charlie started a new run to consolidate the last one. He cannot read the tests, so he wants the system to show him what has been tested, what the gap is and what the coverage is, while Claude builds and after. He asked whether a fresh sub-agent should do it, and whether industry has a known solution: "is there any like good industrial solution to handle this issue?"
- **Evidence:** Charlie's chat message of 2026-12-24.
- **What changed:** Nothing on disk.
- **Problems and fixes:** The four runs so far left more than a dozen holes in the checks. Each is written only in a run report, which Charlie does not read, so he could not see them.
- **Still open:** Nothing.

## Step 2. Promises

- **Who:** Claude
- **In short:** Pass 1: Six promises, all new; A table of what is tested, breaks on purpose, one list of gaps, a second reading by the checker, three coverage numbers, a time limit | Pass 2: The time limit dropped on Charlie's word; The coverage promise now says where he sees it: a part of the run's page, judged at step 7; New: checks are cut or merged at clean-up, with the breaks caught before and after
- **What happened:** Pass 1: Claude named four industry practices that answer the goal: a table that traces each requirement to its tests, tests broken on purpose to see whether they notice, an independent reviewer, and a budget for the test run. It drafted six promises from them. Pass 2: Claude dropped the promise about a time limit, rewrote the coverage promise to say where Charlie sees it, and added a promise that checks are cut or merged at clean-up.
- **Evidence:** The table below.
- **What changed:** Nothing on disk.
- **Problems and fixes:** None.
- **Still open:** Nothing.

| # | Promise | Script | Checker |
| --- | --- | --- | --- |
| 1 | One table shows every promise with the checks that prove it, their last result, and how each check was shown able to fail. | pass | First reading: met in substance; the table is checked for its shape only (gap 18). Second reading: the fixes hold |
| 2 | A script breaks each promise on purpose, one break at a time, and the table shows how many of the breaks the checks caught. | pass | First reading: partly met: about half of the breaks only remove the words the check looks for (gap 19). Second reading: the fixes hold |
| 3 | Everything the checks cannot see is on one list of gaps in the repo, in plain words, with who found it and whether Charlie accepted it. Nothing a checker finds is left only in a run report. | pass | First reading: partly met: no rule said when Charlie is asked to accept a gap. Fixed; gap 20 stays. Second reading: the fixes hold |
| 4 | A checker with a clean context reads the result at step 6, and once more after the last fix. When that second reading did not happen, the page says so. | pass | First reading: met, on Claude's word (gap 21). Second reading: the fixes hold |
| 5 | The page of a run has a part "What is tested" under the flowchart: three numbers (promises with a check, breaks caught, open gaps) and the table of promises and checks. It fills in at every stop, and Charlie judges it at step 7. | pass | First reading: met in substance; the marking of weak rows misled. Fixed; gap 22 stays. Second reading: the fixes hold |
| 6 | At step 7 Claude proposes checks to cut or merge: a check that proves no promise, catches no break, or catches only what another check catches. At step 9 it makes the approved cuts and shows that as many breaks are caught as before. | pass | First reading: partly met: no cut has ever been made, and a cut would have crashed the scripts. Crash fixed; gap 23 stays. Second reading: the fixes hold |
| 7 | Dropped by Charlie: the whole test run stays under a time limit, which is a setting under the guardrails. | dropped | not read: dropped |

## Step 3. Yes

- **Who:** Charlie
- **In short:** Pass 1: "Remove the premise 6 first, because we haven't talked about the guardrail"; "how can I see the things you are building?"; "step 9 cleanup shall try to kind of remove unnecessary tasks or merge them to control the explosion"; Read as no: back to 2 | Pass 2: "Yes" to four decisions; Six promises approved; The checker reads twice; Breaks from a plain list for now; Charlie approves cuts of checks in one row
- **What happened:** Pass 1: Claude asked three decisions. Charlie did not approve. He said: "Remove the premise 6 first, because we haven't talked about the guardrail." He asked "how can I see the things you are building?" and whether that is at step 6 or step 7, and said the clean-up should remove or merge what is unnecessary "to control the explosion". Claude read "tasks" as the checks. Pass 2: Claude asked four decisions and said that a bare "yes" accepts all four recommendations. Charlie answered: "Yes". That approves promises 1 to 6, a second reading by the checker after the last fix, breaks from a plain list until real product code exists, and his approval of every cut or merge of checks in one row.
- **Evidence:** Charlie's chat message.
- **What changed:** Six promises approved. The seventh line, the time limit, stays dropped.
- **Problems and fixes:** None.
- **Still open:** Nothing.

## Step 4. Tests fail first

- **Who:** Claude
- **In short:** Six checks added, one per promise; 22 of 28 passed before the build; All six failed: no rule yet for the table, the breaks, the gaps, the second reading, the part of the page, or the cuts
- **What happened:** Claude wrote one check for each of the six promises in a new group, "What is tested", and ran the test command before building anything. The six new checks failed and the 22 older ones passed.
- **Evidence:** `python test.py` printed "22 of 28 promises pass" before the build.
- **What changed:** `test.py` gained six checks.
- **Problems and fixes:** None.
- **Still open:** Nothing.

## Step 5. Build

- **Who:** Claude
- **In short:** breaks.py new: 68 breaks, at least one per promise; GAPS.md new: 17 gaps moved out of the old run reports, 16 open; The page gained the part "What is tested" and a warning when no checker re-read; 28 of 28 passed; 63 of 68 breaks caught at first, 67 after four checks were tightened
- **What happened:** Claude wrote `breaks.py`, which copies the repo, makes one break, runs the test command on the copy and writes `TESTED.md`. It moved the holes that earlier checkers had found out of three run reports into `GAPS.md`. It added the section "What is tested" to `PRINCIPLES.md`, a line to `CLAUDE.md`, two fields to the template, and the new part and the checker warning to `page.py`. The first run of the breaks caught 63 of 68. Four of the five misses showed checks that were too loose, and Claude tightened them: the flowchart check now looks for every arrow, the owners check looks at the owner, the page check counts the arrows, and the check on ways back looks for the whole sentence. The fifth miss, a round numbered in words, was already a known gap and stays on the list.
- **Evidence:** `python test.py` printed "28 of 28 promises pass". `python breaks.py` printed "Promises with a check: 28 of 28. Breaks caught: 67 of 68. Open gaps: 16."
- **What changed:** New: `breaks.py`, `GAPS.md`, `TESTED.md`. Changed: `test.py`, `page.py`, `PRINCIPLES.md`, `CLAUDE.md`, `runs/TEMPLATE.md`.
- **Problems and fixes:** The first run of the breaks crashed because the table it breaks did not exist yet. A break on a missing file now counts as missed.
- **Still open:** Nothing.

## Step 6. Evidence

- **Who:** Claude, with a checker that has a clean context
- **In short:** First checker: two promises met, four partly met; Eight problems, all fixed: a crash credited fifteen checks with a break, a check that already failed got credit, a cut check would crash the scripts, a wrong colour on the page, a loose match on the checker line, two contradictions in the rules, cache files could break the test command; Six new gaps written in GAPS.md; Honest limit: about half of the breaks only remove the words a check looks for; Second checker, after the fixes: all eight fixes hold, seven smaller things found and written as gaps 24 to 30, no script or rule changed after it
- **What happened:** A checker with a clean context read the files and the built page and ran the test command once. It called two promises met and four partly met, listed eight problems and proposed six gaps. Claude fixed the eight problems and wrote the six gaps in `GAPS.md` as rows 18 to 23. The checker's main warning stays true and is on the list: about half of the breaks only remove the exact words a check looks for, so "67 of 68" says less than it seems. The real output of this run is the part "What is tested" on the run's page. A second checker with a clean context then read the fixes. It confirmed all eight and found seven smaller things: four new problems and three loose ends. So that the second reading stays the last word on the scripts and rules, Claude changed none of them afterwards and wrote the seven in `GAPS.md` as rows 24 to 30.
- **Evidence:** `python test.py` printed "28 of 28 promises pass" and `python breaks.py` printed "Promises with a check: 28 of 28. Breaks caught: 67 of 68. Open gaps: 29." after the second reading.
- **What changed:** `test.py`: a crashing check no longer stops the others, a promise without a check fails by name, cache files are skipped. `breaks.py`: a check gets credit only when it passed before the break and failed after it, and a break aimed at a missing check stops the script. `page.py`: weak rows first with the cause in colour, covered rows folded, one line that says what a break and a gap are, and a strict match on the checker line. `PRINCIPLES.md`: when Charlie is asked about gaps, what a gap row names, where the breaks of a cut check go, and two contradictions removed.
- **Problems and fixes:** Fixed (eight of eight): the eight problems above. Not fixed and written as gaps 18 to 23 in `GAPS.md`: the six gaps the checker proposed. One break is still missed, a round numbered in words, which is gap 12. Second reading: seven findings, none fixed, all written as gaps 24 to 30.
- **Still open:** Nothing.

## Step 7. Real run

- **Who:** Charlie reads the status printout and the real output, and gives the verdict
- **In short:** "Yes"; Right; The 29 open gaps accepted as known for now
- **What happened:** Claude gave the link to the page and asked two decisions: whether the part "What is tested" is right, and whether Charlie accepts the 29 open gaps for now. Claude said that a bare "yes" accepts both recommendations. Charlie answered: "Yes".
- **Evidence:** The run's page and the status printout in chat.
- **What changed:** The 29 open gaps in `GAPS.md` now say "Accepted".
- **Problems and fixes:** None.
- **Still open:** Nothing.

## Step 8. Correction

- **Who:** Charlie says what is wrong; Claude goes back to step 4 or step 2
- **In short:** No correction
- **What happened:** No correction. Charlie's verdict was "Yes".
- **Evidence:** None yet.
- **What changed:** Nothing.
- **Problems and fixes:** None.
- **Still open:** Nothing.

## Step 9. Clean-up

- **Who:** Charlie approves the cuts at step 7; Claude deletes what he approved and completes this report
- **In short:** No cuts or merges proposed; Nothing deleted; Breaks caught stay at 67 of 68; Report completed and committed locally
- **What happened:** No check was proposed for a cut or merge, so nothing was deleted. Claude marked the open gaps as accepted, completed this report, rebuilt the page as finished, updated the artifact and committed the repo locally.
- **Evidence:** `python test.py` printed "28 of 28 promises pass" and `python breaks.py` printed "Breaks caught: 67 of 68" after the report was completed.
- **What changed:** Nothing has been deleted.
- **Problems and fixes:** None.
- **Still open:** Nothing.
- **Proposed deletions:** None. `python breaks.py` lists no check that catches no break and none that only repeats another.
- **Breaks caught:** No cuts. 67 of 68 before and after.

## Step 10. Ship

- **Who:** Claude
- **In short:** Skipped: the loop had no ship step at the time of this run
- **What happened:** Skipped because the loop had no ship step at the time of this run. Nobody skipped it: this section was added later so that every report has ten sections.
- **Evidence:** None.
- **What changed:** Nothing.
- **Problems and fixes:** None.
- **Still open:** Nothing.
- **Pull request:** None.
