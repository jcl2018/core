# Run report: <name of the run>

<!--
How to fill this in:
- Charlie does not read this file. It is the record. What he needs goes on the page, which is built from this file, and in the status printout in chat.
- Copy this file and name the copy YYYY-MM-DD-goal.md, with the date the report was written and the goal in a few words.
- Fill in every field. Replace every placeholder in angle brackets; `python test.py` fails while one is left.
- Keep every heading and every field name as written, because `python test.py` checks them.
- `python run.py open` makes this copy and starts the log of the run's times. Move the run with `python run.py step`, which also writes "Now at", and bring the report up to date every time: the page is built from it with `python page.py`. A step that has not happened yet says: Waiting for <what>.
- "In short" holds two to four short facts for the step's box on the page, split by "; ". After a way back, write: Pass 1: fact; fact | Pass 2: fact. Write - while there is nothing to show, and start with the word Skipped for a step that was skipped.
- "Skills" says for each skill of the step what it found, in a few words, split by "; ", or: not run, and why. After a way back: Pass 1: ... | Pass 2: ... . The run does not leave the step before that, and the chat and the page show it.
- Every hole the checker finds in the checks becomes an issue with `python run.py find`, and its number stands here.
- At step 3 describe the pictures of the run in the part "The pictures of this run": one ### part for each picture. A place is a row a to e and a column 1 to 3. An icon is one of the names in `page.py`. A number is a test case, or an issue such as #7, and stands at a box (a1) or on an arrow (a1>a2). A promise without a picture gets a line: Not drawn: 9, because ...
- At step 2 write one row in "Where each idea goes" for each idea and each bug, with the closest promise as `Topic, number`, or None: and why. Where it goes is one of: A part is missing: promise 1; The words don't fit: promise 1; Two say the same: promise 1; No promise: promise 1; Not sure. The number is the one the promise has in this run. The last four wait for Charlie's words before the build.
- At step 2 also list every old test case that would go, be merged or get weaker, or write: No old test case goes or changes. One that only moves begins with "Moved:". `python run.py step 4` refuses until each idea has its line and each of the others has Charlie's answer, yes or no.
- In "What went wrong" and "Test cases that go or change", leave the tables without rows while there is nothing to tell. From step 6 on, a run in which nobody found a bug says in the first one: No bug was found.
- Name every question put to Charlie and quote his answer, so that a one-word answer can be traced to its question.
- At step 2 draw each promise in the part "The promises of this run": one row for each promise, numbered like the table in step 2.
- At step 5 fill in the part "What was delivered": the new test cases of each promise first, then one row for each promise of the run. Until then, leave its tables without rows and write "Not yet" in its three fields.
- At step 6 run `python page.py message` on the report: it writes the four lines from "Faults not fixed" to "Warnings passed". Write the short list yourself. Until then these five say "Not yet".
- After the verdict, complete steps 6, 7, 8 and 9: his verdict in his words, any correction, what was deleted, the pull request and the merge.
- A step that did not happen says: Skipped because ..., with Charlie's words.
- When the loop went back, a repeated step's section tells every pass in order: "Pass 1: ..." then "Pass 2: ...".
-->

## Summary

- **Goal:** "<the goal in Charlie's own words>"
- **Result:** <waiting for Charlie's verdict at step 6; later, finished, or the step where the run stopped and why>
- **Files and lines:** <each file with its line count>
- **Needs Charlie:** <what Charlie must still decide, and what is unchecked, or Nothing>
- **Now at:** <Step N. Name of the step, written by `python run.py`, with ", stopped" or ", aborted" behind it; or Finished>
- **Ways back taken:** <None, or for example: the want is new: back to 2 (once)>
- **Changed in human-doc:** <None, or for example: `2-the-loop.md`: what changed. Yes: "their words">
- **Page:** <the link of the one page of the repo, from `CLAUDE.md`>
- **Checker:** <Not read yet; or: Read once, not since the last fix; or: Read again after the last fix>
- **Skill questions:** <each question a skill asked, with the answer Claude gave, or None>

<the table of decisions that wait for Charlie, with the columns #, Decision, Claude recommends, Why, Reply; leave it out when nothing waits>

## Where each idea goes

| Idea or bug | Closest promise | Where it goes | Charlie |
| --- | --- | --- | --- |
| <the idea or the bug, in a few plain words> | <the closest promise as Topic, number; or None: why> | <A part is missing: promise 1; The words don't fit: promise 1; Two say the same: promise 1; No promise: promise 1; or Not sure> | <Yes: "their words"; or - when only a part is missing> |

## The promises of this run

| # | When | What must happen | What must never happen | Mark | Old wording |
| --- | --- | --- | --- | --- | --- |
| 1 | <when the promise applies> | <what must happen then> | <what must never happen> | <New, Changed, Unchanged or Dropped> | <the old wording of a changed promise, or -> |

## The pictures of this run

### <what the picture shows>

Promises: <the numbers of the promises that share it>

| Place | Icon | Name | Note | Look |
| --- | --- | --- | --- | --- |
| a1 | <icon> | <a name> | <a few words> | <claude, you, bad, plain or store> |

| From | To | Word | Look |
| --- | --- | --- | --- |
| a1 | a2 | <a word, or -> | <good, bad, old or blocked> |

| Mark | Where | What it says | Result |
| --- | --- | --- | --- |
| 1 | a1>a2 | <a test case, in one line> | <planned, pass or fail; for an issue its kind> |

## What went wrong

| What went wrong | Why no test case caught it | What happens to the test cases | Failed before the fix |
| --- | --- | --- | --- |
| <a bug or something missing, in plain words> | <why the test cases let it through> | <which ones are added, changed, merged or taken out> | <Failed: "what the new test case said before the fix"; when it passed because a planted fault was missing: Planted fault: "its name"; for something missing: New promise: "its words"> |

## Test cases that go or change

| Test case | What it catches today | Why it goes or changes | What catches it afterwards | Charlie |
| --- | --- | --- | --- | --- |
| <the words of "Test cases that need Charlie's yes" in TESTED.md> | <the fault it catches> | <why> | <the test case that catches it now, or nothing, and why that is right> | <Yes: "their words"; or No: "their words"> |

## What was delivered

| Promise | New test case | It would catch | Result |
| --- | --- | --- | --- |
| 1 | <a new test case in plain words> | <the fault it would catch> | <pass or fail> |

| # | Promise | What was built | Not covered |
| --- | --- | --- | --- |
| 1 | <promise of the run> | <what was built for it> | <what is still not covered, or Nothing; when the promise can't be fully kept: Not fully kept: what is missing. Charlie: "his words"> |

- **Totals:** <how many promises pass, the breaks caught, the open gaps, and how much the tests grew>
- **For accepting:** <Claude's reasons to call the build right>
- **Against accepting:** <Claude's reasons not to, or None>
- **Faults not fixed:** <written at step 6 by `python page.py message`>
- **Weak checks:** <written at step 6 by `python page.py message`>
- **Rests on Claude:** <written at step 6 by `python page.py message`>
- **Warnings passed:** <written at step 6 by `python page.py message`>
- **Short list:** <None when no warning about the tests is passed; else a few promises, split by "; ", such as: The tests, 7: merge with What is tested, 5, because ...; Shipping, 4: drop, because ...; or fix, because ...>

## Step 1. Goal

- **Who:** Charlie
- **In short:** <two to four short facts for the page>
- **Skills:** <brainstorm: what it found, or not run and why; product-brainstorming: what it found, or not run and why; competitive-brief: what it found, or not run and why>
- **What happened:** <what Charlie asked for, with his words in quotes>
- **Evidence:** <where the words came from>
- **What changed:** <files or decisions, or Nothing>
- **Problems and fixes:** <each problem and what was done, or None>
- **Still open:** <what is unanswered, or Nothing>

## Step 2. Promises

- **Who:** Claude
- **In short:** <two to four short facts for the page>
- **Skills:** <write-spec: what it found, or not run and why; synthesize-research: what it found, or not run and why>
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

## Step 4. Build

- **Who:** Claude
- **In short:** <two to four short facts for the page>
- **Skills:** <testing-strategy: what it found, or not run and why; system-design: what it found, or not run and why; architecture: what it found, or not run and why; debug: what it found, or not run and why; /build-check: what it found, or not run and why>
- **What happened:** <which tests were written and what was built>
- **Failed first:** <what the new test case of each promise that is new, changed or misses a part said before the build, as 1: "its words"; 2: "its words">
- **Evidence:** <the test output after the build, and what /build-check found>
- **Gate:** <Not asked yet; later: Would ship; or: Refused: X (solved: how); Y (asked at step 6)>
- **What changed:** <each file, new or changed, with its line count>
- **Problems and fixes:** <each problem and what was done, or None>
- **Still open:** <what is unanswered, or Nothing>

## Step 5. Evidence

- **Who:** Claude, with a checker that has a clean context
- **In short:** <two to four short facts for the page>
- **Skills:** <code-review: what it found, or not run and why; /review: what it found, or not run and why>
- **What happened:** <what the checker read and found, the real run, and that this report was then written>
- **Evidence:** <the test output, what /review found, the checker's verdicts, and where the real output is>
- **What changed:** <fixes made after the checker's report>
- **Problems and fixes:** <each finding and whether it was fixed, sent to Charlie or left; the counts must add up>
- **Still open:** <each question for Charlie, with Claude's recommendation; later, his answers>

## Step 6. Real run

- **Who:** Charlie reads the status printout and the real output, and gives the verdict
- **In short:** <two to four short facts for the page>
- **What happened:** <Waiting for Charlie's verdict; later, what he read or ran, and his verdict in his words>
- **Evidence:** <what Charlie read: the status printout and the real output named under step 5>
- **What changed:** <files or decisions, or Nothing>
- **Problems and fixes:** <each problem and what was done, or None>
- **Still open:** <what is unanswered, or Nothing>

## Step 7. Correction

- **Who:** Charlie says what is wrong; Claude goes back to step 4 or step 2
- **In short:** <two to four short facts for the page>
- **What happened:** <Waiting for Charlie's verdict; later, each correction in his words: "...", or No correction>
- **Evidence:** <the failing test written first, then the passing run>
- **What changed:** <files or promises, or Nothing>
- **Problems and fixes:** <each problem and what was done, or None>
- **Still open:** <what is unanswered, or Nothing>

## Step 8. Clean-up

- **Who:** Charlie approves the cuts at step 6; Claude deletes what he approved, brings this report up to date and commits the run on its branch
- **In short:** <two to four short facts for the page>
- **Skills:** <tech-debt: what it found, or not run and why; documentation: what it found, or not run and why>
- **What happened:** <Waiting for Charlie's answer on the cuts; later, his answer in his words and what was deleted>
- **Evidence:** <None yet; later, the test output after the deletions>
- **What changed:** <Nothing until Charlie approves; later, each thing deleted>
- **Problems and fixes:** <each problem and what was done, or None>
- **Still open:** <Charlie's answer on the proposed deletions>
- **Proposed deletions:** <each cut with a recommendation, or None: code or a file that no promise needs; a rule no step used; a question Charlie answered with a bare yes every time>
- **Breaks caught:** <the count from `python breaks.py` before and after, when a promise or a check was merged or taken out, or: No cuts>

## Step 9. Ship

- **Who:** Claude, after Charlie's "right" at step 6
- **In short:** <two to four short facts for the page>
- **Skills:** <deploy-checklist: what it found, or not run and why; stakeholder-update: what it found, or not run and why; /gstack-ship: what it found, or not run and why>
- **What happened:** <Waiting for Charlie's verdict at step 6; later, what /gstack-ship and the merge did, or Skipped because ...>
- **Evidence:** <None yet; later, the output of /gstack-ship>
- **What changed:** <Nothing until Charlie says "right"; later, the branch that was pushed and the merge into main>
- **Problems and fixes:** <each problem and what was done, or None>
- **Still open:** <what is unanswered, or Nothing>
- **Pull request:** <none yet; later, its link>
