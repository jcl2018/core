# Run report: the status printout

## Summary

- **Goal:** "I just want you to print out what's what steps I'm at right now. For example, like a flow chart, I'm at step 6. What's the issue right now? And for example, what's the next step? Recommend the next step. Instead of let me read the run report."
- **Result:** Finished. One pass. Charlie said "Yes" at step 7 to a printout whose reply line said that yes means "right", keep the three proposed cuts, and confirm the leftover from the second run. A checker called three promises met and three partly met, and Claude fixed what it found. All 18 promises pass the script: six for the principles file, six for the run report, and six for the status printout. Nothing was deleted.
- **Files and lines:** `PRINCIPLES.md` 117, `CLAUDE.md` 8, `test.py` 392, `runs/TEMPLATE.md` 107, `runs/2026-12-24-principle-1-the-loop.md` 99, `runs/2026-12-24-run-report.md` 102, and this file 99.
- **Needs Charlie:** Nothing for this run. Unchecked: no script can check a printout in chat, so Charlie is the check; the checker has not re-read the files since its findings were fixed; nobody has seen the flowchart rendered; nothing is committed to git.
- **Now at:** Finished

## Step 1. Goal

- **Who:** Charlie
- **What happened:** Charlie stopped the second run before his verdict, because its report was too long to review: "the report is already very complicated for me to review." He asked for a short printout at every stop, in the words quoted in the summary, and said the report can stay as a file: "The run report you can save it somewhere, but I won't be directly reading that. I will rely on the print out to make decision."
- **Evidence:** Charlie's chat message of 2026-12-24.
- **What changed:** The second run stopped at step 6, and its report was saved with that result.
- **Problems and fixes:** The second run's report had grown to about a hundred lines, and Claude had pasted all of it into chat. That is what Charlie called too complicated.
- **Still open:** Nothing.

## Step 2. Promises

- **Who:** Claude
- **What happened:** Claude drafted six promises and said that the fifth replaces the second run's promise that Charlie reads the report at step 7. Claude also said that no script can check a printout in chat. Charlie questioned none of them.
- **Evidence:** The table below. The script column is `python test.py` after the build. The checker column is the checker's verdict at step 6.
- **What changed:** The second run's promise 1 was dropped, so the run report now has six promises.
- **Problems and fixes:** None.
- **Still open:** Nothing.

| # | Promise | Script | Checker |
| --- | --- | --- | --- |
| 1 | Every time Claude stops for Charlie, the message ends with a status printout. | pass | Met, but the file did not say how a card and a printout fit together. Fixed. |
| 2 | The printout shows the nine steps in one row, with the current step marked. | pass | Met, but two step names differed from the steps table. Fixed. |
| 3 | It says the issue right now, in plain words. | pass | Met. |
| 4 | It gives one recommended next step and the exact reply that accepts it. | pass | Partly met: nothing said how one reply carries several decisions. Fixed with numbered decisions and a stated meaning for a bare yes. |
| 5 | The run report is still saved as a file, and Charlie is never asked to read it. | pass | Partly met: one sentence still sent the report to Charlie, and this report failed the test command. Both fixed. |
| 6 | The printout is short; its line limit is a setting under the guardrails. | pass | Partly met: the file held a second, different limit written in words. Fixed. |

## Step 3. Yes

- **Who:** Charlie
- **What happened:** Claude's first status printout asked one thing: to approve the six promises with a limit of 8 lines for the printout, and it gave the reply that would accept that. Charlie answered: "Yes".
- **Evidence:** Charlie's chat message.
- **What changed:** The six promises were approved, with a limit of 8 lines.
- **Problems and fixes:** None. This yes answered one question, which is what the REPLY line is for.
- **Still open:** Nothing.

## Step 4. Tests fail first

- **Who:** Claude
- **What happened:** Claude wrote six checks for the printout and removed the check for the dropped promise.
- **Evidence:** `python test.py` printed "12 of 18 promises pass" before the build, with all six new checks failing.
- **What changed:** `test.py` went from 322 lines to 392.
- **Problems and fixes:** None.
- **Still open:** Nothing.

## Step 5. Build

- **Who:** Claude
- **What happened:** Claude added the section "The status printout" to `PRINCIPLES.md` with an example, changed steps 6 and 7 so that Charlie reads the printout and not the report, and put the 8-line limit in `CLAUDE.md` until the guardrails exist.
- **Evidence:** `python test.py` printed "18 of 18 promises pass".
- **What changed:** `PRINCIPLES.md` 99 to 117 lines, and 117 after the checker's fixes; `CLAUDE.md` 7 to 8 lines; `runs/TEMPLATE.md` 106 to 107 lines; this file new.
- **Problems and fixes:** The promise says the line limit is a setting under the guardrails, and the guardrails are not built. Claude put the number in `CLAUDE.md` for now, and `PRINCIPLES.md` names no number.
- **Still open:** Nothing.

## Step 6. Evidence

- **Who:** Claude, with a checker that has a clean context
- **What happened:** A checker read `PRINCIPLES.md`, `CLAUDE.md`, the template, a draft of this report and `test.py`, and ran the checks once. It found the test command printing "17 of 18 promises pass": Claude had not rerun the checks after saving this report, so the "18 of 18" Claude gave Charlie in chat was wrong when it was said. The checker called three promises met and three partly met, and listed eight problems and three holes in the new checks. Claude fixed all eight problems. The real run for this build is the printout that ends Claude's message to Charlie.
- **Evidence:** "18 of 18 promises pass" on the real files after the fixes. A copy with one break aimed at each of the six new promises failed all six, each with a reason. The real output is the status printout in chat and the section "The status printout" in `PRINCIPLES.md`.
- **What changed:** The sections "The status printout" and "What a card is" in `PRINCIPLES.md` were rewritten, and two other sentences changed. This report was corrected.
- **Problems and fixes:** Fixed (eight of eight): this report failed the quote check at step 8 and claimed all checks passed; nothing said how one reply carries a verdict and an answer on each cut; the file gave a second size limit in words and no rule for items that do not fit; a card and a printout were not tied together; "decides from the printout alone" contradicted Charlie reading the promises and the real output; the checker row still sent the report to Charlie; what is unchecked was required only in the report; two step names in the example differed from the steps table. Holes left in the new checks (three): they only look for the lines and phrases, so the explanations could be deleted and pass; they look for the old wording in three places only; and no check reads a real printout in chat.
- **Still open:** The checker has not re-read the files since the fixes.

## Step 7. Real run

- **Who:** Charlie reads the status printout and the real output, and gives the verdict
- **What happened:** Claude stopped with a printout that listed three decisions: whether the printout is right, whether to keep or cut each of three unused rules, and whether his one-word answer in the second run meant that he answers cuts together with "right". The reply line said that "yes" means right, keep all three, and confirm the third. Charlie answered: "Yes".
- **Evidence:** The status printout in chat and Charlie's chat message.
- **What changed:** Nothing on disk.
- **Problems and fixes:** Just before this stop Claude had told Charlie "18 of 18" when the real result was 17 of 18. Claude said so in the same message as the printout.
- **Still open:** Nothing.

## Step 8. Correction

- **Who:** Charlie says what is wrong; Claude goes back to step 4 or step 2
- **What happened:** Skipped because Charlie's verdict was right. There was no correction.
- **Evidence:** Charlie's "Yes" under step 7.
- **What changed:** Nothing.
- **Problems and fixes:** None.
- **Still open:** Nothing.

## Step 9. Clean-up

- **Who:** Charlie answered on the cuts at step 7; Claude completes this report
- **What happened:** Charlie's "Yes" kept all three candidates, so Claude deleted nothing and completed this report.
- **Evidence:** `python test.py` printed "18 of 18 promises pass" after the report was completed.
- **What changed:** Nothing was deleted. This report was completed.
- **Problems and fixes:** None.
- **Still open:** Nothing.
- **Proposed deletions:** Three candidates, all rules in the files that no step used, and Charlie kept all three. (1) The step 6 rules for a product that runs and sends. (2) "Asks on a card" at step 1. (3) "says why each question is asked" in the section "What a card is".

## Step 10. Ship

- **Who:** Claude
- **In short:** Skipped: the loop had no ship step at the time of this run
- **What happened:** Skipped because the loop had no ship step at the time of this run. Nobody skipped it: this section was added later so that every report has ten sections.
- **Evidence:** None.
- **What changed:** Nothing.
- **Problems and fixes:** None.
- **Still open:** Nothing.
- **Pull request:** None.
