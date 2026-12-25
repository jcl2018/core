# Run report: the flowchart and the table of decisions

## Summary

- **Goal:** "I want it to be showing a full flow chart. For example, including things like there can be a loop, right? If possible. Right now the flowchart is so simple that it's not useful at all. And the issue and what needs me is also very simple. I want to be a relatively structured way."
- **Result:** Finished after three passes. The first pass built a drawn flowchart in chat. Charlie asked for an artifact with what happened at each step, so Claude went back to step 2. The second pass built a page from the run report, but in Charlie's narrow pane it was a plain list, which broke a promise, so Claude went back to step 4. The third pass keeps the flowchart at every width, and Charlie said "Yes". All 22 promises pass the script. Nothing was deleted.
- **Files and lines:** `PRINCIPLES.md` 160, `CLAUDE.md` 8, `page.py` 326, `test.py` 575, `runs/TEMPLATE.md` 122, the three earlier reports 99, 102 and 99, and this file 114. The built page in `pages` is not kept in git.
- **Needs Charlie:** Nothing for this run. Built after his last yes and not shown to him for a verdict of its own: the row marked Dropped in the table of promises. Unchecked: no checker has read the files since the fixes of the second and third pass; nothing is pushed.
- **Now at:** Finished
- **Ways back taken:** the want is new: back to 2 (once); a promise was broken: back to 4 (once)
- **Page:** https://claude.ai/artifact/QUrL4hx4wvTvB4JGX3ag2L


## Step 1. Goal

- **Who:** Charlie
- **In short:** "I want it to be showing a full flow chart… including things like there can be a loop"; No numbering of runs; A structured list of what needs him; An easier way to review the promises
- **What happened:** Charlie started a new run with four wants in one message. No numbering of runs: "there shouldn't be any round number. I can start infinity rounds as possible." A full flowchart with the ways back, in the words quoted in the summary. A structured list of what needs him. And an easier way to review the promises: "in the premises section, you should use maybe an artifact or something." He asked Claude to choose the form: "Help me decide."
- **Evidence:** Charlie's chat message of 2026-12-24.
- **What changed:** Nothing on disk.
- **Problems and fixes:** The status printout built in the run before this one was a single row of steps and four lines of text. Charlie called the flowchart "so simple that it's not useful at all".
- **Still open:** Nothing.

## Step 2. Promises

- **Who:** Claude
- **In short:** Pass 1: Six promises: three new, three changed; A picture in chat was recommended | Pass 2: One promise changed: the flowchart is an artifact page; Two new: each step shows what happened, and a way back shows its passes | Pass 3: One promise changed on Charlie's yes: a dropped promise keeps its row, marked Dropped
- **What happened:** Pass 1: Claude recommended a drawn flowchart in chat with a text version as fallback, and advised against a separate artifact page. It drew the current stop that way as a sample, and showed six promise lines in a table that marked each as new or changed. Pass 2: Claude changed one promise and added two: each step shows what happened in this run, a way back and its passes are shown, and the flowchart is an artifact page. It showed all ten printout promises in a table marked new, changed or unchanged.
- **Evidence:** The table below. The script column is `python test.py` after the build. The checker column is the checker's verdict at step 6.
- **What changed:** Pass 1: the status printout had eight promises. Of the six lines from the run before, two are unchanged, two are changed, and two were merged into one changed line: "the issue in plain words" and "one recommended next step and the reply" became the table of decisions. Three lines are new. Pass 2: it has ten: one line changed and two are new.
- **Problems and fixes:** None.
- **Still open:** Nothing.

| # | Promise | Script | Checker |
| --- | --- | --- | --- |
| 1 | Nothing shown to Charlie has a round number. A run is named by its goal, and there can be any number of runs. | pass | Met. |
| 2 | Every stop shows the whole loop as a flowchart: both lanes, all nine steps and every way back, with the finished steps and the current step marked. | pass | Met, but the text flowchart was ambiguous in four places and the marking rules were incomplete. Fixed. |
| 3 | What needs Charlie is a table with one row per decision: the decision, Claude's recommendation, the reason, and the reply that accepts it. | pass | Met, but the meaning of a bare yes and the rule past the limit were unclear. Fixed. |
| 4 | At step 3 the promises are a table that marks each line as new, changed, unchanged or dropped, and a changed line shows its old wording. | pass | Partly met: nothing said what a line is compared with, and a dropped line has no mark. The first is fixed; the second is sent to Charlie. |
| 5 | The flowchart is an artifact page, one per run, updated at every stop, and the message gives its link. Where no artifact can be made, it is a text flowchart in chat. | pass | Pass 1, on the old wording: partly met, fixed. Pass 2: met in the files; the checker could not see the artifact itself. |
| 6 | A stop asks for at most four decisions; the number is a setting under the guardrails. | pass | Met, as the agreed stand-in until the guardrails exist. |
| 7 | Each step in the flowchart shows what happened at that step in this run: the goal in Charlie's words, the promises, his yes, the tests and how they failed and passed, what was built, what the checker found, the verdict, the corrections and the cuts. | pass | Pass 2: partly met: step 2 showed counts and not the promises, step 6 named no finding, step 9 was empty. Fixed. |
| 8 | After a way back, the flowchart shows which way back was taken and what each pass did. | pass | Pass 2: partly met: a step with one pass lost its pass label. Fixed. |

## Step 3. Yes

- **Who:** Charlie
- **In short:** Pass 1: "Here's a proof, and yeah, I want for the second one, yes. The third one, yes."; Read as approving all six promises | Pass 2: "yes" to four decisions; Approved the promises; Decisions in chat and on the page; Confirmed the earlier reading; Commit locally | Pass 3: "Yes" to three decisions at step 7, one of them the Dropped mark
- **What happened:** Pass 1: Claude asked three decisions in a table: approve the six promises; how the flowchart is shown, with a picture in chat recommended; and the limit that replaces the eight lines, with four decisions per stop recommended. Charlie answered: "Here's a proof, and yeah, I want for the second one, yes. The third one, yes." Claude read "Here's a proof" as his approval of the six promises and started the build. Pass 2: Claude asked four decisions in a table and said that a bare yes accepts all four. Charlie answered: "yes". That approved the three promises, put the table of decisions in chat and on the page, confirmed Claude's reading of "Here's a proof", and allowed a local commit.
- **Evidence:** Charlie's chat message.
- **What changed:** Pass 1: The six promises were approved: a picture in chat with a text fallback, and at most four decisions at one stop. Pass 2: three promises approved; the table of decisions goes in chat and on the page; the repo was committed locally before the build.
- **Problems and fixes:** The first words of the answer are unclear, and Claude built on its reading of them. Claude asks Charlie to confirm it at step 7.
- **Still open:** Nothing. Charlie confirmed the reading in pass 2.

## Step 4. Tests fail first

- **Who:** Claude
- **In short:** Pass 1: Eight checks rewritten; 14 of 20 passed before the build; Six failed: no text flowchart, no table of decisions, no table of promises, no rule for picture or text, no limit on decisions, no rule against round numbers | Pass 2: Two checks added and one rewritten; 19 of 22 passed before the build; Three failed: steps show no facts of the run, no page to show a way back and its passes, no rule for an artifact page; After the checker: two checks tightened, 20 of 22 until the fixes | Pass 3: One check added to the flowchart promise: no width may drop the lanes or the arrows; 21 of 22 passed before the fix; After the verdict: one check changed for the Dropped mark, 21 of 22 before the fix
- **What happened:** Pass 1: Claude rewrote the checks for the status printout: eight checks, one per promise. Pass 2: Claude wrote three checks that build a page from a made-up run and look for each step's facts, the passes and the way back taken. `python test.py` printed "19 of 22 promises pass" with the three new checks failing. Pass 3: Claude reproduced the fault at a width of 640 pixels, added a check that the page never drops the lanes or the arrows, and watched it fail: "21 of 22 promises pass".
- **Evidence:** Pass 1: `python test.py` printed "14 of 20 promises pass" before the build. The six checks for the new and changed promises failed, and the two unchanged ones passed. Pass 2: "19 of 22 promises pass" before the build, and "20 of 22 promises pass" after two checks were tightened for the checker's findings.
- **What changed:** Pass 1: `test.py` went from 392 lines to 465. The check that bans setting numbers from `PRINCIPLES.md` now allows the row numbers of an example table. Pass 2: `test.py` went from 465 lines to 565.
- **Problems and fixes:** None.
- **Still open:** Nothing.

## Step 5. Build

- **Who:** Claude
- **In short:** Pass 1: PRINCIPLES.md 117 to 157 lines; Limit changed from 8 lines to 4 decisions; 20 of 20 passed | Pass 2: page.py new, 322 lines; Template and report gained short facts per step; PRINCIPLES.md 157 to 159 lines; 22 of 22 passed | Pass 3: The page keeps both lanes and every arrow at any width; Below the smallest readable width it scrolls sideways; 22 of 22 passed; After the verdict: the Dropped mark added to the table of promises, 22 of 22
- **What happened:** Pass 1: Claude rewrote the section "The status printout" in `PRINCIPLES.md`: no round numbers, a text flowchart with both lanes and three ways back, a table of decisions, and a table of promises for step 3. It added the way back from step 3 to step 2 to the flowchart of the loop, and changed the limit in `CLAUDE.md` from eight lines to four decisions. Pass 2: Claude wrote `page.py`, which builds the page from the run report, added the short facts and three summary lines to the template and to this report, and changed the section on the status printout. `python test.py` printed "22 of 22 promises pass". Pass 3: Claude removed the rule that turned the page into a list on a narrow screen. The flowchart now tightens its gaps and type, and scrolls sideways below its smallest readable width.
- **Evidence:** Pass 1: `python test.py` printed "20 of 20 promises pass". Pass 2: `python test.py` printed "22 of 22 promises pass".
- **What changed:** Pass 1: `PRINCIPLES.md` 117 to 147 lines, and 157 after the checker's fixes; `CLAUDE.md` stays at 8 lines; this file new. Pass 2: `page.py` new, 322 lines; `PRINCIPLES.md` 157 to 159 lines; `runs/TEMPLATE.md` 107 to 122 lines; `.gitignore` new.
- **Problems and fixes:** None.
- **Still open:** Nothing.

## Step 6. Evidence

- **Who:** Claude, with a checker that has a clean context
- **In short:** Pass 1: Checker: four promises met, two partly met; Seven problems fixed: the limit against "every decision", a miscount, an unclear text flowchart, missing marking rules, no order of parts, an unclear bare yes, a repeated card; One sent to Charlie: a dropped promise has no mark | Pass 2: Checker: one promise met, two partly met; Eight problems, all fixed: boxes without the promises or the findings, a lost pass label, a wrong count of checks, a page that showed Finished for a report without a step, loose matching of ways back, six contradictions in the report, two missing instructions, two short arrow labels; Real output: the artifact page | Pass 3: No checker read this small fix; Claude looked at the page at a narrow width before updating the artifact
- **What happened:** Pass 1: A checker read `PRINCIPLES.md`, `CLAUDE.md`, the template, a draft of this report and `test.py`, and ran the checks once: "20 of 20 promises pass". It called four promises met and two partly met, and listed eight problems and three holes in the checks. Claude fixed seven problems and sent one to Charlie. The real run for this build is the status printout that ends Claude's message to Charlie. Pass 2: A second checker read the files and the built page and ran the checks once. It called one promise met and two partly met, and listed eight problems and three holes in the new checks. Claude fixed all eight. The real run is the page built from this report, which Claude looked at once before putting it in an artifact. Pass 3: the fix is a few lines of layout, so Claude did not send it to a checker. It looked at the page at a narrow width and updated the artifact.
- **Evidence:** "20 of 20 promises pass" on the real files. A copy with one break aimed at each of the six new and changed promises failed five of them, each with a reason; the sixth, the limit on decisions, was hidden by another break and failed on a copy of its own. The real output is the status printout in chat and the section "The status printout" in `PRINCIPLES.md`.
- **What changed:** The section "The status printout" was rewritten again with a clearer text flowchart, marking rules, the order of the parts and the rule past the limit. "What a card is" was shortened. One line changed in `CLAUDE.md`. This report was corrected.
- **Problems and fixes:** Pass 1: Fixed (seven of eight): the limit contradicted "every decision goes in the table", so the ones that wait are now named and asked at the next stop; this report miscounted the old promise lines; the text flowchart was ambiguous about where "no" leads and had no arrows between steps 4, 5 and 6; nothing said how to mark a skipped step, a way back, or the stop at the end of step 6; the drawing tool and the order of the parts were not given; a bare yes and the reply of the first row had the same word; "What a card is" repeated the table. Sent to Charlie (one): a dropped promise has no mark. Holes left in the checks (three): they look for words in the example flowchart and do not check lanes, order or arrows; they catch a numbered round only when a digit follows the word; and they accept any number as the limit. Pass 2, fixed (eight of eight): step 2 on the page showed counts and not the promises, step 6 named no finding and step 9 was empty; a step with one pass lost its pass label; the count of new checks was wrong; a report without a step in its Now at line built a page that said Finished; a way back was matched on one loose word; this report contradicted itself in six places; a new session was not told to update the same artifact or to keep its link; two arrow labels were shortened. Holes left in the new checks (three): they test a made-up run and not the saved report; they do not test the drawing of the arrows or the states of a finished run; they accept a report whose Page line stays empty.
- **Still open:** No checker has read the files since the fixes of pass 2 and pass 3.

## Step 7. Real run

- **Who:** Charlie reads the status printout and the real output, and gives the verdict
- **In short:** Pass 1: "the flowchart itself is good, but it just lists out like the basic procedures"; Read as not right | Pass 2: "The page is not right at all"; "why the artifact doesn't visualize like the picture?"; In a narrow pane the page was a list without lanes or arrows | Pass 3: "Yes"; Right; A dropped promise gets its own row; Claude may commit after every finished run
- **What happened:** Pass 1: Claude stopped with the drawn flowchart, the text flowchart and a table of four decisions. Charlie answered: "I think I will prefer the artifact first, because I want the flowchart itself is good, but it just lists out like the basic procedures. I want it to combine information specific for this run." Claude read that as not right. He did not answer rows 2, 3 and 4 of the table. Pass 2: Claude gave the link and three decisions. Charlie answered: "The page is not right at all." He said the picture Claude had taken of the page was "okayish" and asked: "why the artifact doesn't visualize like the picture?" He did not answer rows 2 and 3. Pass 3: Claude gave the link again with three decisions and said that a bare yes accepts all three recommendations: the page is right, a dropped promise gets its own row marked Dropped, and Claude may commit locally after every finished run. Charlie answered: "Yes".
- **Evidence:** The status printout in chat.
- **What changed:** Nothing.
- **Problems and fixes:** Claude looked at the page only at a wide size before giving Charlie the link, so it did not see what he would see in a narrow pane.
- **Still open:** Nothing.

## Step 8. Correction

- **Who:** Charlie says what is wrong; Claude goes back to step 4 or step 2
- **In short:** Pass 1: "I wanted to draw what kind of test cases like inside that specific artifact run"; The want is new: back to 2 | Pass 2: "why the artifact doesn't visualize like the picture?"; A promise was broken: back to 4 | Pass 3: No correction
- **What happened:** Pass 1: one correction, in Charlie's words: "we are at step 4, right? You add a couple of test cases. I wanted to draw what kind of test cases like inside that specific artifact run, so it's easier to get a whole picture". The want is new, so Claude went back to step 2 with changed promises. Pass 2: one correction, in Charlie's words: "why the artifact doesn't visualize like the picture?" The page Claude had looked at was wide. In a narrow pane the same page dropped the lanes and the arrows, which breaks the promise that every stop shows the whole loop as a flowchart. Claude went back to step 4. Pass 3: no correction. Charlie's yes changed one promise, the mark for a dropped line, and Claude built it with a failing check first: "21 of 22 promises pass", then "22 of 22 promises pass".
- **Evidence:** None yet.
- **What changed:** Nothing.
- **Problems and fixes:** None.
- **Still open:** Nothing.

## Step 9. Clean-up

- **Who:** Charlie approves the cuts at step 7; Claude deletes what he approved and completes this report
- **In short:** No cuts proposed; Nothing deleted; Report completed; Committed locally
- **What happened:** No cuts were proposed, so nothing was deleted. Claude completed this report, rebuilt the page as finished, updated the artifact and committed the repo locally, which Charlie allowed for every finished run.
- **Evidence:** `python test.py` printed "22 of 22 promises pass" after the report was completed.
- **What changed:** Nothing has been deleted.
- **Problems and fixes:** None.
- **Still open:** Nothing.
- **Proposed deletions:** None. The old four-line printout was replaced during the build, which Charlie's yes on the promises covered. Each of the 22 checks proves a promise, no code is unused, and the three unused rules Charlie chose to keep in the run before are not asked again.

## Step 10. Ship

- **Who:** Claude
- **In short:** Skipped: the loop had no ship step at the time of this run
- **What happened:** Skipped because the loop had no ship step at the time of this run. Nobody skipped it: this section was added later so that every report has ten sections.
- **Evidence:** None.
- **What changed:** Nothing.
- **Problems and fixes:** None.
- **Still open:** Nothing.
- **Pull request:** None.
