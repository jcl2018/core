# Run report: the run report

## Summary

- **Goal:** "So let's start another round and help consolidate this report. Basically, I want it to be clearly generated at the end, and should follow step by step, and it can be more in detail."
- **Result:** Stopped at step 6 on Charlie's word, before his verdict: he found this report too complicated to review and started a third run for a short status printout. The loop went round twice. The first pass sent the report after "right". Charlie said "not right" and asked for the report before his verdict, so the second pass moved it to step 6. All 13 promises pass the script: six from the first run and seven from this one. A checker read each pass and called all seven promises met.
- **Files and lines:** `PRINCIPLES.md` 99, `CLAUDE.md` 7, `test.py` 322, `runs/TEMPLATE.md` 106, `runs/2026-12-24-principle-1-the-loop.md` 99, and this file 102.
- **Needs Charlie:** (1) Say "right" or "not right" on this report, `PRINCIPLES.md`, the template and the first report. (2) Approve or refuse each of the three proposed cuts under step 9; Claude recommends keeping all three. (3) Confirm two things Claude assumed, both under step 3: that the one-word "Yes" in pass 2 meant yes to all four questions listed there, and that pass 1 was acceptable although it was built without a separate yes on the promises. (4) Note one change made after that "Yes": the real run moved from step 7 to step 6, so that the output exists when Charlie reads the report. (5) Still open from the first run: whether the six cards go in the file, and four small points the first checker raised. Unchecked: nobody has seen the flowchart rendered; the script checks that every step and field is present, not that what Claude wrote in them is true, and the eight holes left are listed under step 6; the second checker has not re-read the files since its findings were fixed; nothing is committed to git.
- **Now at:** Step 6. Evidence
- **Ways back taken:** the want is new: back to 2 (once)

## Step 1. Goal

- **Who:** Charlie
- **What happened:** While the first run waited at step 6, Charlie asked for a report on the whole loop: "I want you to give me a run report for all of the steps. So I can see the full picture when at the end of the loop, because my context width is small, right?" He then asked for the promise results to sit under step 2: "The report should the premise results should be added to step premises 2." Then he started this run with the goal quoted in the summary.
- **Evidence:** Charlie's three chat messages of 2026-12-24.
- **What changed:** The first run stopped at step 6, and this run began. No file changed.
- **Problems and fixes:** None.
- **Still open:** Nothing.

## Step 2. Promises

- **Who:** Claude
- **What happened:** Pass 1: Claude drafted seven promises. Charlie asked where the report belongs: "Should it be after the cleanup or after when I checking the results, like the output?" Claude recommended after the clean-up, and Charlie chose otherwise: "before the cleanup." Claude changed promises 1 and 3. Charlie asked to see every promise and a flowchart of the changes, and Claude showed both. Pass 2: after Charlie's correction at step 8, Claude changed promises 1 and 3 again, so that the report reaches Charlie at step 7 before his verdict.
- **Evidence:** The table below, with the promises as they stand after pass 2. The wording of promises 1 and 3 that pass 1 was built on is under the table. The script column is `python test.py` after the second build. The checker column gives each checker's verdict.
- **What changed:** Nothing on disk at this step.
- **Problems and fixes:** Claude's recommendation on where the report belongs was wrong twice. It first put the report after the clean-up, and then after "right". Charlie wanted it before his verdict.
- **Still open:** Nothing.

| # | Promise | Script | Checker |
| --- | --- | --- | --- |
| 1 | `PRINCIPLES.md` says Claude gives Charlie the run report at step 7, together with the real output, before he says "right" or "not right". Claude completes the report after his verdict. | pass | Pass 1, on the old wording: met. Pass 2: met, with one gap: the file did not say when the real run happens. Fixed. |
| 2 | The report opens with a summary: the goal in Charlie's words, the result, the file and line counts, and what still needs Charlie. | pass | Pass 1: met, but a paragraph sat before the summary. Fixed. Pass 2: met, but the summary left out its own line count and some open items. Fixed. |
| 3 | The report has one section per step, in step order, and no step is left out. A skipped step says why, and a step that has not happened yet says what it is waiting for. The clean-up section lists what Claude proposes to delete, and nothing is deleted before Charlie approves it. | pass | Pass 1, on the old wording: met, with a weak point: what goes on the list of cuts was not defined. Pass 2: met. |
| 4 | Every step section has the same fields: who acted, what happened, the evidence, what changed, problems and fixes, and what is still open. | pass | Pass 1: met. Step 9 has a seventh field for the proposed deletions. Pass 2: met, with two fields thinly filled. Fixed. |
| 5 | The step 2 section lists every promise with its script result and the checker's result. | pass | Pass 1: met. Pass 2: met. It lists the seven promises of this run; the six from the first run are in the first report. |
| 6 | The report quotes Charlie's own words for the goal, the yes and each correction. | pass | Pass 1: met, as far as a checker that cannot see the conversation can judge. Pass 2: met. It matched seven quotes word for word and could not verify three. |
| 7 | Each report is saved as one file in the repo, and the test command fails when a saved report misses a step or a field. | pass | Pass 1: met by reading the code. Pass 2: met. Saved means on disk, since nothing is committed. |

Pass 1 was built on this wording. Promise 1: "`PRINCIPLES.md` says Claude writes a run report after Charlie says "right" at step 7 and before the clean-up." Promise 3: the same as today without the words "and a step that has not happened yet says what it is waiting for".

## Step 3. Yes

- **Who:** Charlie
- **What happened:** Pass 1: Claude asked for a yes on the seven promises three times and never got a separate one. Charlie answered three other questions in one message: "1. Yes 2. No should ask me for approval in the report 3. What does it mean". The first answer made the report a saved file. The second made every deletion wait for his approval. Claude explained the third, then asked two things at once: whether a broken promise goes back to step 4, and whether he approved the seven promises. Charlie answered: "Yes step 4". Claude read that as yes to both and started the build. Pass 2: Claude asked four questions on one card, each with a recommendation of yes: (a) whether he approves promises 1 and 3 as changed; (b) whether the report replaces the step 6 card, so that he gets one stop and not two; (c) whether he approves the cuts in the same answer as "right"; (d) whether the list of cuts is the four kinds, and whether Claude's three assumptions are fine. The three assumptions were: that "Yes step 4" also approved the seven promises; that his approval is needed for deletions in the clean-up and not for Claude rewriting its own tests and code during a build; and that only Charlie can skip a step. Charlie answered with one word: "Yes". Claude read that as yes to all four.
- **Evidence:** Charlie's chat messages.
- **What changed:** A broken promise now goes back to step 4. Deletions need Charlie's approval. In pass 2: the report replaces the step 6 card, Charlie answers on the cuts together with "right", and four kinds of thing go on the list of cuts.
- **Problems and fixes:** Pass 1 was built without a separate yes on the promises, which stretches the rule "Nothing is built before the yes". Twice Claude asked several things at once and took a short answer as yes to all of them. No fix yet beyond recording it here and asking Charlie to confirm.
- **Still open:** Charlie's confirmation that "Yes" in pass 2 meant yes to all four, and that the pass 1 build was acceptable.

## Step 4. Tests fail first

- **Who:** Claude
- **What happened:** Pass 1: Claude wrote seven checks for the report and changed the old flowchart check to expect "back to 4". After the first checker's report, Claude tightened four checks before fixing the files. Pass 2: Claude changed the checks for promises 1 and 3 before rebuilding. After the second checker's report, Claude widened the rule for steps that have not happened yet.
- **Evidence:** Pass 1: `python test.py` printed "5 of 13 promises pass" before the build. After the four checks were tightened it printed "11 of 13 promises pass": the checks for promises 1 and 2 failed on the real files, and the other two tightened checks had nothing to fail on there, so Claude showed them failing on copies broken on purpose. Pass 2: it printed "12 of 13 promises pass", with promise 1 failing because the flowchart did not show the report at step 6.
- **What changed:** `test.py` went from 120 lines to 303 in pass 1, to 316 after the tightening, and to 322 in pass 2.
- **Problems and fixes:** In pass 2 the new rule for promise 3, that a step which has not happened says what it waits for, had nothing to fail on, because no report had such a step yet. Claude ran it on a copy broken on purpose at step 6, and it failed there.
- **Still open:** Nothing.

## Step 5. Build

- **Who:** Claude
- **What happened:** Pass 1: Claude added the section "The run report" to `PRINCIPLES.md`, wrote the template, and wrote the report for the first run as a real example. Pass 2: Claude moved the report to step 6 in the flowchart, the steps table and the report section, defined the four kinds of cuts, and updated the template so that steps 7, 8 and 9 can wait for the verdict.
- **Evidence:** `python test.py` printed "13 of 13 promises pass" after each build.
- **What changed:** Pass 1: `PRINCIPLES.md` 84 to 99 lines; `runs/TEMPLATE.md` new, 96 lines; `runs/2026-12-24-principle-1-the-loop.md` new, 101 lines. Pass 2: `PRINCIPLES.md` 101 to 99 lines; `runs/TEMPLATE.md` 104 to 105 lines; this file new.
- **Problems and fixes:** In pass 1 the first run of the checks on the real report failed five of them. The cause was a bug in Claude's own check, which read a whole report as one section. Claude fixed the check.
- **Still open:** Nothing.

## Step 6. Evidence

- **Who:** Claude, with a checker that has a clean context
- **What happened:** Pass 1: a checker read `PRINCIPLES.md`, the template, the first report, `test.py` and `CLAUDE.md`, and ran the checks once. It listed nine problems and eight holes in the checks. Claude fixed eight problems, closed four holes, and showed Charlie a card with two questions: what goes on the list of cuts, and whether any of Claude's three assumptions was wrong. Pass 2: a second checker read all six files, including a draft of this report, and ran the checks once. It called all seven promises met, listed eight problems and five holes, and named four things missing from the proposed deletions. Claude fixed all eight problems, closed one hole, and rewrote this report. The real run for this build is the report itself, so there was nothing further to run.
- **Evidence:** Pass 1: "13 of 13 promises pass" on the real files. Three copies broken on purpose each failed with a reason: an unfilled template saved as a report, a report with step 5 removed, and a copy with one break aimed at each promise. Pass 2: "13 of 13 promises pass" before and after the fixes. A copy with one break aimed at each of the 13 promises failed 12; the quote check for promise 6 passed there because other quotes were left in the section, and it had failed on an earlier copy. A copy with a bare "Waiting." failed promise 3. The checkers' verdicts are in the table under step 2. The real output is this file, the first report, the template and `PRINCIPLES.md`.
- **What changed:** Pass 1: `PRINCIPLES.md` 99 to 101 lines; the first report 101 to 99 lines; the template 96 to 104 lines; `test.py` 303 to 316 lines. Pass 2: `PRINCIPLES.md` stays at 99 lines with five sentences changed; the template 105 to 106 lines; one rule changed in `test.py`; this report rewritten.
- **Problems and fixes:** Pass 1, fixed (eight of nine): the first report's counts of the earlier findings did not add up; Charlie's approval at step 9 was missing from the flowchart and from three sentences; the rule on deletions did not say whether it covers code or the build; the file did not allow a report for a run that stops early; the steps table and the flowchart disagreed on where a fix happens, and the template had no place for a second pass; the report could not record what was deleted; the template named the wrong person at steps 7 and 8; five small errors in the first report. Sent to Charlie (one): what counts as "caught nothing". He approved the four kinds in pass 2. Pass 2, fixed (eight of eight): the files did not say when the real run happens, so Claude moved it from step 7 to step 6; this report credited one "Yes" with several things without naming the questions; step 3 said Claude got a yes on the promises when it had not; the first proposed cut did not fit any of the four kinds and was in no file; the template kept four leftovers of the old design; "Needs Charlie" left out open items; four small points on numbers and wording in this report; nothing said what happens when Charlie says "right" and refuses a cut. Holes closed: four of eight in pass 1, one of five in pass 2. Holes left (eight): the script cannot tell whether a field's content is true or belongs there; it does not know how many promises a run has; it cannot verify a quote; it only recognises a skipped step by the word "Skipped"; it reads two flowchart labels, one arrow and two phrases, so other parts of `PRINCIPLES.md` could describe an old design and pass; it accepts the phrase "completes the report" anywhere in the section; it does not catch a report that is left waiting for good; it does not compare the line counts in the summary with the real ones. One more problem: the second checker reported that eight of Charlie's messages were visible to it, so its context was not fully clean.
- **Still open:** The second checker has not re-read the files since the fixes. The two confirmations listed under step 3.

## Step 7. Real run

- **Who:** Charlie reads this report and the real output, and gives the verdict
- **What happened:** Pass 1: Charlie asked for the steps as they stood: "What's the full steps right now". Claude showed the table, and Charlie gave his verdict: "Not right I want to see the report in step 7 because I need the whole picture to identify whether it's right or not". Pass 2: waiting for Charlie's verdict.
- **Evidence:** Pass 1: the step 6 card and the steps table in chat. Pass 2: this report and the real output named under step 6.
- **What changed:** Nothing at this step.
- **Problems and fixes:** In pass 1 Charlie was asked for a verdict with only a short card in front of him, and the report was to come after "right". That was the thing he called not right.
- **Still open:** Charlie's verdict on pass 2.

## Step 8. Correction

- **Who:** Charlie says what is wrong; Claude goes back to step 4 or step 2
- **What happened:** Pass 1: one correction, in Charlie's words: "I want to see the report in step 7 because I need the whole picture to identify whether it's right or not". The want was new, so Claude went back to step 2 with promises 1 and 3 changed. Pass 2: waiting for Charlie's verdict.
- **Evidence:** The changed promises under step 2, and the failing check under step 4.
- **What changed:** Promises 1 and 3.
- **Problems and fixes:** None.
- **Still open:** Nothing until Charlie's verdict.

## Step 9. Clean-up

- **Who:** Charlie approves the cuts at step 7; Claude deletes what he approved and completes this report
- **What happened:** Waiting for Charlie's answer on the cuts.
- **Evidence:** None yet.
- **What changed:** Nothing has been deleted.
- **Problems and fixes:** None.
- **Still open:** Charlie's answer on each of the three proposed deletions.
- **Proposed deletions:** Three candidates, all of the kind "a rule in the files that no step used". Claude recommends keeping all three. (1) The step 6 rules for a product that runs: "runs the product for real", "the run checks its own output before sending", and "a failed run names the step inside the product that failed, and the reason". Nothing built so far runs or sends. Keep, because the first product that runs needs them. (2) "Asks on a card" at step 1. Charlie stated both goals unprompted. Keep, because Charlie asked for cards at his steps and a vague goal will need one. (3) "says why each question is asked" in the section "What a card is". Two of Claude's cards in this run left the reason out. Keep, and Claude puts the reason back. Nothing qualifies under the other three kinds: each of the 13 checks proves a promise, no code is unused, and no question got a bare yes more than once; the bare-yes answers are listed under step 3. One thing sits outside the four kinds: Claude asked "Can you picture the result of every line?" in both runs and Charlie never answered it. It is in no file, so there is nothing to delete, and Claude will stop asking it unless Charlie objects.

## Step 10. Ship

- **Who:** Claude
- **In short:** Skipped: the loop had no ship step at the time of this run
- **What happened:** Skipped because the loop had no ship step at the time of this run. Nobody skipped it: this section was added later so that every report has ten sections.
- **Evidence:** None.
- **What changed:** Nothing.
- **Problems and fixes:** None.
- **Still open:** Nothing.
- **Pull request:** None.
