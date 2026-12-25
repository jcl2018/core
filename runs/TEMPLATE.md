# Run report: <name of the run>

<!--
How to fill this in:
- Charlie does not read this file. It is the record. What he needs goes on the run's page, which is built from this file, and in the status printout in chat.
- Copy this file and name the copy YYYY-MM-DD-goal.md, with the date the report was written and the goal in a few words.
- Fill in every field. Replace every placeholder in angle brackets; `python test.py` fails while one is left.
- Keep every heading and every field name as written, because `python test.py` checks them.
- Start the report at step 1 and bring it up to date before every stop: the run's page is built from it with `python page.py`. A step that has not happened yet says: Waiting for <what>.
- "In short" holds two to four short facts for the step's box on the page, split by "; ". After a way back, write: Pass 1: fact; fact | Pass 2: fact. Write - while there is nothing to show, and start with the word Skipped for a step that was skipped.
- Every hole the checker finds in the checks goes in `GAPS.md` as a row that names this run, not only here.
- Name every question put to Charlie and quote his answer, so that a one-word answer can be traced to its question.
- After the verdict, complete steps 7, 8, 9 and 10: his verdict in his words, any correction, what was deleted, and the pull request.
- A step that did not happen says: Skipped because ..., and only Charlie can skip a step.
- When the loop went back, a repeated step's section tells every pass in order: "Pass 1: ..." then "Pass 2: ...".
-->

## Summary

- **Goal:** "<the goal in Charlie's own words>"
- **Result:** <waiting for Charlie's verdict at step 7; later, finished, or the step where the run stopped and why>
- **Files and lines:** <each file with its line count>
- **Needs Charlie:** <what Charlie must still decide, and what is unchecked, or Nothing>
- **Now at:** <Step N. Name of the step the run waits at, or Finished>
- **Ways back taken:** <None, or for example: the want is new: back to 2 (once)>
- **Page:** <the link of the run's artifact page, or: none yet>
- **Checker:** <Not read yet; or: Read once, not since the last fix; or: Read again after the last fix>

<the table of decisions that wait for Charlie, with the columns #, Decision, Claude recommends, Why, Reply; leave it out when nothing waits>

## Step 1. Goal

- **Who:** Charlie
- **In short:** <two to four short facts for the page>
- **What happened:** <what Charlie asked for, with his words in quotes>
- **Evidence:** <where the words came from>
- **What changed:** <files or decisions, or Nothing>
- **Problems and fixes:** <each problem and what was done, or None>
- **Still open:** <what is unanswered, or Nothing>

## Step 2. Promises

- **Who:** Claude
- **In short:** <two to four short facts for the page>
- **What happened:** <how many promises were drafted, and any that Charlie questioned>
- **Evidence:** <the table below, and when each column was filled in>
- **What changed:** <files or decisions, or Nothing>
- **Problems and fixes:** <each problem and what was done, or None>
- **Still open:** <what is unanswered, or Nothing>

| # | Promise | Script | Checker |
| --- | --- | --- | --- |
| 1 | <the promise as Charlie approved it> | <pass or fail> | <met, partly met or not met, with one line of why> |

## Step 3. Yes

- **Who:** Charlie
- **In short:** <two to four short facts for the page>
- **What happened:** <Charlie's yes and his edits, with his words in quotes: "...">
- **Evidence:** <where the words came from>
- **What changed:** <promise lines that Charlie edited, or Nothing>
- **Problems and fixes:** <each problem and what was done, or None>
- **Still open:** <what Charlie did not answer, and what Claude did about it, or Nothing>

## Step 4. Tests fail first

- **Who:** Claude
- **In short:** <two to four short facts for the page>
- **What happened:** <which tests were written, or Skipped because ...>
- **Evidence:** <the test output that shows them failing>
- **What changed:** <files, or Nothing>
- **Problems and fixes:** <each problem and what was done, or None>
- **Still open:** <what is unanswered, or Nothing>

## Step 5. Build

- **Who:** Claude
- **In short:** <two to four short facts for the page>
- **What happened:** <what was built>
- **Evidence:** <the test output after the build, and what /build-check found>
- **What changed:** <each file, new or changed, with its line count>
- **Problems and fixes:** <each problem and what was done, or None>
- **Still open:** <what is unanswered, or Nothing>

## Step 6. Evidence

- **Who:** Claude, with a checker that has a clean context
- **In short:** <two to four short facts for the page>
- **What happened:** <what the checker read and found, the real run, and that this report was then written>
- **Evidence:** <the test output, what /review found, the checker's verdicts, and where the real output is>
- **What changed:** <fixes made after the checker's report>
- **Problems and fixes:** <each finding and whether it was fixed, sent to Charlie or left; the counts must add up>
- **Still open:** <each question for Charlie, with Claude's recommendation; later, his answers>

## Step 7. Real run

- **Who:** Charlie reads the status printout and the real output, and gives the verdict
- **In short:** <two to four short facts for the page>
- **What happened:** <Waiting for Charlie's verdict; later, what he read or ran, his verdict in his words, and his answer on shipping in his words>
- **Evidence:** <what Charlie read: the status printout and the real output named under step 6>
- **What changed:** <files or decisions, or Nothing>
- **Problems and fixes:** <each problem and what was done, or None>
- **Still open:** <what is unanswered, or Nothing>

## Step 8. Correction

- **Who:** Charlie says what is wrong; Claude goes back to step 4 or step 2
- **In short:** <two to four short facts for the page>
- **What happened:** <Waiting for Charlie's verdict; later, each correction in his words: "...", or No correction>
- **Evidence:** <the failing test written first, then the passing run>
- **What changed:** <files or promises, or Nothing>
- **Problems and fixes:** <each problem and what was done, or None>
- **Still open:** <what is unanswered, or Nothing>

## Step 9. Clean-up

- **Who:** Charlie approves the cuts at step 7; Claude deletes what he approved, brings this report up to date and commits the run on its branch
- **In short:** <two to four short facts for the page>
- **What happened:** <Waiting for Charlie's answer on the cuts; later, his answer in his words and what was deleted>
- **Evidence:** <None yet; later, the test output after the deletions>
- **What changed:** <Nothing until Charlie approves; later, each thing deleted>
- **Problems and fixes:** <each problem and what was done, or None>
- **Still open:** <Charlie's answer on the proposed deletions>
- **Proposed deletions:** <each cut or merge with a recommendation, or None: a test that proves no promise any more, catches no break or repeats another; code that no promise needs; a rule no step used; a question Charlie answered with a bare yes every time>
- **Breaks caught:** <the count from `python breaks.py` before and after the cuts, or: No cuts>

## Step 10. Ship

- **Who:** Claude, after Charlie's "ship" at step 7
- **In short:** <two to four short facts for the page>
- **What happened:** <Waiting for Charlie's "ship" at step 7; later, what /gstack-ship did, or Skipped because ...>
- **Evidence:** <None yet; later, the output of /gstack-ship>
- **What changed:** <Nothing until Charlie says "ship"; later, the branch that was pushed>
- **Problems and fixes:** <each problem and what was done, or None>
- **Still open:** <the merge of the pull request, which stays with Charlie>
- **Pull request:** <none yet; later, its link>
