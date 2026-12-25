# Run report: principle 1, the loop

## Summary

- **Goal:** "Let's just build the principle 1 and with no test cases." and "I just want to use this as the first example and see what will happen in this run the entire loop."
- **Result:** This first run through the loop stopped at step 6, because Charlie started a second run (the run report) before step 7. All six promises passed the script. The checker called four met and two partly met. Charlie answered the open questions in the second run and has not yet read the file.
- **Files and lines:** At the end of this run: `PRINCIPLES.md` 84, `CLAUDE.md` 7, `test.py` 120. The second run has changed `PRINCIPLES.md` and `test.py` since then.
- **Needs Charlie:** Read `PRINCIPLES.md` and say whether it is right; that is step 7, and it now covers both runs. Say what belongs on the list of cuts. Two things are unchecked: nobody has seen the flowchart rendered, and four small points from the checker were left as they are.
- **Now at:** Step 6. Evidence

## Step 1. Goal

- **Who:** Charlie
- **What happened:** Charlie asked for principle 1 alone as the first build: "Can we just build the first principle? The principle 1. Because let's build things step by step, okay?" He asked for no tests first: "with no test cases", with "simple test cases" at the end.
- **Evidence:** Charlie's chat message of 2026-12-24.
- **What changed:** The earlier plan of eight builds for the whole core was set aside for this one build. No file changed.
- **Problems and fixes:** None.
- **Still open:** Nothing.

## Step 2. Promises

- **Who:** Claude
- **What happened:** Claude drafted six promises. Charlie asked what step 6 means and what promise 6 means, and Claude explained both. No line was changed.
- **Evidence:** The table below. The script column is the result of `python test.py` at step 6. The checker column is the checker's first reading, before the fixes.
- **What changed:** Nothing on disk.
- **Problems and fixes:** None.
- **Still open:** Nothing.

| # | Promise | Script | Checker |
| --- | --- | --- | --- |
| 1 | One file holds principle 1 and nothing else. | pass | Met. The guardrails appear only as a pointer. |
| 2 | The file shows the loop as a flowchart with both lanes, every step and both loop-backs. | pass | Partly met. The logic matched the table, but labels that start with a number and a period can fail to render. Fixed after the reading and not read again by the checker. |
| 3 | For every step, the file says who acts, what they do and what must hold. | pass | Partly met. Every row was filled in, but step 9 contradicted other parts of the file, and steps 6 and 7 could not be acted on. Steps 6 and 7 were fixed. Step 9 went to Charlie. |
| 4 | The file says who owns the promises, the tests and the code, and who does the work. | pass | Met. The builder's list of steps had a gap, which was fixed. |
| 5 | The file has no setting numbers; step labels are the only digits. | pass | Met. Soft sizes in words, such as "a sentence or two", were left as a judgement call. |
| 6 | A new Claude session in the repo is told to read the file first. | pass | Met. It relies on Claude Code loading `CLAUDE.md`. |

## Step 3. Yes

- **Who:** Charlie
- **What happened:** Charlie approved the six promises and named the repo: "Okay, sounds good. I want to have a new repo called core." He did not answer the question about putting the six cards in the file, so Claude kept its recommendation and left them out.
- **Evidence:** Charlie's chat message.
- **What changed:** The repo name became `core`, in place of the name Claude had suggested.
- **Problems and fixes:** None.
- **Still open:** Whether the six cards go in the file. The cards are the fixed lists of questions Claude asks at each of Charlie's steps. Charlie did not answer, and Claude left them out on its own recommendation.

## Step 4. Tests fail first

- **Who:** Claude
- **What happened:** Skipped because Charlie asked for this run to have no tests first: "with no test cases".
- **Evidence:** Charlie's goal message.
- **What changed:** Nothing.
- **Problems and fixes:** Without tests first, nothing showed a check failing before the build. Claude covered this at step 6 by running the checks on a copy broken on purpose.
- **Still open:** Nothing.

## Step 5. Build

- **Who:** Claude
- **What happened:** Claude created the local folder `core`, started an empty git repo on the branch `main`, and wrote the principles file and the pointer file for new sessions. Nothing was committed and nothing went to GitHub.
- **Evidence:** The two files on disk. There was no test output yet, because step 4 was skipped and the checks were written at step 6.
- **What changed:** `PRINCIPLES.md` (new, 82 lines), `CLAUDE.md` (new, 7 lines).
- **Problems and fixes:** None at this step.
- **Still open:** Nothing.

## Step 6. Evidence

- **Who:** Claude, with a checker that has a clean context
- **What happened:** Claude wrote one check per promise in `test.py` and ran it. A checker with no view of the conversation then read both files against the six promises. It also read `test.py` and opened the four cited pages. It listed twelve problems. Claude fixed seven in full, sent three to Charlie in two questions, and fixed two in part, which left four small points.
- **Evidence:** `python test.py` printed "6 of 6 promises pass". On a copy with every promise broken on purpose it printed "0 of 6 promises pass", with a reason for each. The checker's verdicts are in the table under step 2.
- **What changed:** `test.py` (new, 120 lines). `PRINCIPLES.md` went from 82 to 84 lines with eighteen wording replacements. The flowchart check in `test.py` changed with the new labels.
- **Problems and fixes:** Fixed in full (seven): flowchart labels that could fail to render; step 6 contradicting itself on whether Charlie reads there, and not saying what restarts the work; step 7 for a build whose output is a file; the claim that Charlie reads only the promises and the output; the builder role skipping the cards and step 7; no path for a "no" at step 3; a draft line and a promise not told apart. Sent to Charlie (three): who decides deletions at step 9, what counts as "caught nothing", and where a broken promise goes back to. Fixed in part (two): the sources, where one overstated claim was reworded, and the minor wording, where the test command and "the sizes" were reworded. Left from those two (four points): "Deciding the outcome takes minutes" has no source; the December handover it cites is not in the repo; the guardrails it points to are not built; `CLAUDE.md` says "show the output" without saying to whom.
- **Still open:** Charlie answered two of the three points in the second run. On deletions: "No should ask me for approval in the report". On the loop-back: "Yes step 4". Both are applied in the second run. Claude never asked him what counts as "caught nothing", so that question goes on the card of the second run. Nobody has seen the flowchart rendered.

## Step 7. Real run

- **Who:** Charlie
- **What happened:** Skipped because Charlie started the second run before reading the file: "So let's start another round and help consolidate this report."
- **Evidence:** Charlie's chat message.
- **What changed:** Nothing.
- **Problems and fixes:** None.
- **Still open:** Charlie has not read `PRINCIPLES.md`. He reads it at step 7 of the second run.

## Step 8. Correction

- **Who:** Charlie
- **What happened:** Skipped because step 7 did not happen. No correction was given in this run.
- **Evidence:** None.
- **What changed:** Nothing.
- **Problems and fixes:** None.
- **Still open:** Nothing.

## Step 9. Report and clean-up

- **Who:** Claude writes the report; Charlie approves the cuts
- **What happened:** Skipped because the run stopped at step 6, so there was no clean-up. Only the report half of this step happened: this report was written afterwards, as the first real example of the format.
- **Evidence:** This file.
- **What changed:** Nothing has been deleted.
- **Problems and fixes:** None.
- **Still open:** Nothing.
- **Proposed deletions:** None. Each of the six checks failed on the broken copy, so each one can catch something.

## Step 10. Ship

- **Who:** Claude
- **In short:** Skipped: the loop had no ship step at the time of this run
- **What happened:** Skipped because the loop had no ship step at the time of this run. Nobody skipped it: this section was added later so that every report has ten sections.
- **Evidence:** None.
- **What changed:** Nothing.
- **Problems and fixes:** None.
- **Still open:** Nothing.
- **Pull request:** None.
