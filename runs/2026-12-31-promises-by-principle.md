# Run report: Promises by principle

## Summary

- **Goal:** "I wan to add the promised group by principle in promises Md for better understanding"
- **Result:** `promises.md` has three parts now: your control with 22 promises, the loop with 39, the guardrails with 8. Two promises on bugs are one, so there are 69
- **Files and lines:** 10 files, about 170 lines added and 110 taken out
- **Needs Charlie:** Nothing
- **Now at:** Step 10. Ship
- **Made with:** core 1.1.0, gstack 1.114.1.0; from step 7: core 1.1.1, gstack 1.114.1.0
- **Ways back taken:** a fault in its own promises: back to 5 (once)
- **Changed in human-doc:** `promises.md`: the promises stand under the three principles, one has other words and one is merged away: Your control, 4. Yes: "Just on promises by principle is needed". `1-your-control.md`: two lines on this folder, because the promises now stand under the principles. Yes: "right yes to both"
- **Page:** https://claude.ai/artifact/RzwMpd4Nxo6newE6hTMqpn
- **Checker:** Read again after the last fix
- **Skill questions:** None

| # | Decision | Claude recommends | Why | Reply |
| --- | --- | --- | --- | --- |
| 1 | May two lines in your file `1-your-control.md` change? They are: "This folder is yours, with one file for each principle and one for the promises:" and "`human-doc/promises.md`: every promise, under the three principles and sorted by topic. Every other repo has a table of its own." | Yes | The old lines say "one table, sorted by topic", and that is no longer true for core | "right yes to both" |
| 2 | May "The principles file, 4" be merged with "The principles file, 7" in a later run? | Yes | Both say who decides what | "right yes to both" |

## The promises of this run

| # | When | What must happen | What must never happen | Mark | Old wording |
| --- | --- | --- | --- | --- | --- |
| 1 | You read `promises.md` in core | The promises stand under the three principles: your control, the loop, the guardrails. Under each principle they are sorted by topic | A promise under two principles or under none, or a promise whose words change because it moved | Changed | Every repo has the file `human-doc/promises.md`: one table with all its promises, sorted by topic, that never changes without Charlie's yes. In core a script writes it from the list that the tests use. In every other repo the table is the list itself, and there is no second one. Adoption creates the file, or moves the list there. |
| 2 | You or Claude find a bug | The promise "Your control, 2" alone says what happens. "The tests, 3" says nearly the same and goes into it | A rule of the older one that gets lost, or a test case that goes without your yes | Changed | A fault that Charlie or Claude finds and the checks missed becomes a failing check before it is fixed. |

## The pictures of this run

### Your promises by principle

Promises: 1

| Place | Icon | Name | Note | Look |
| --- | --- | --- | --- | --- |
| a1 | list | All promises | from the tests | claude |
| a2 | doc | promises.md | three parts | you |
| b1 | list | A new topic | under no principle | bad |

| From | To | Word | Look |
| --- | --- | --- | --- |
| a1 | a2 | a script writes it | good |
| b1 | a2 | - | blocked |

| Mark | Where | What it says | Result |
| --- | --- | --- | --- |
| 1 | a1>a2 | A promise that is missing, stands twice or has other words after the move fails | pass |
| 2 | a1>a2 | A promise under another principle than planned, or not sorted by topic, fails | pass |
| 3 | b1>a2 | The script refuses a topic that stands under no principle or under two | pass |

### One promise on bugs

Promises: 2

| Place | Icon | Name | Note | Look |
| --- | --- | --- | --- | --- |
| a1 | person | A bug | yours or Claude's | you |
| a2 | doc | Your control, 2 | the only rule | claude |
| a3 | shield | A test case | fails first | claude |

| From | To | Word | Look |
| --- | --- | --- | --- |
| a1 | a2 | - | good |
| a2 | a3 | - | good |

| Mark | Where | What it says | Result |
| --- | --- | --- | --- |
| 1 | a2>a3 | The test case of the older promise goes on inside the one that stays | pass |

## What went wrong

| What went wrong | Why no test case caught it | What happens to the test cases | Failed before the fix |
| --- | --- | --- | --- |
| Most topics could stand under a wrong principle, and no test case said so. The file itself was right | The new test case knew the place of six topics and rules only | Stricter: it knows the place of all 13 topics | Planted fault: "the guardrails on this computer stand under the loop" |
| The script would have written a promise that stands twice in the list | The test case compared the file with that same list, so a double one counted as right | Stricter: the script gets a double promise and has to refuse it | Planted fault: "a promise may stand twice" |

## Test cases that go or change

| Test case | What it catches today | Why it goes or changes | What catches it afterwards | Charlie |
| --- | --- | --- | --- | --- |
| Taken out: "A fault that Charlie or Claude finds and the checks missed becomes a failing check before it is fixed." | A bug that is fixed without a test case that failed first | "Your control, 2" promises the same | The test case of "Your control, 2": the whole older one stands inside it, and its three planted faults are caught there | Yes: "Right yes to both" |

## What was delivered

| Promise | New test case | It would catch | Result |
| --- | --- | --- | --- |
| 1 | The file is read back: each promise once and in the same words | A promise that is lost, doubled or changed by the move | pass |
| 1 | Each of the 13 topics stands under the principle you wanted, sorted by topic | A topic that slips under another principle | pass |
| 1 | The script gets a topic with no principle or two, a promise that stands twice, and a name without a promise | A new topic that is missing or stands twice in your file | pass |
| 2 | The older test case on bugs moved, as it was, into the one of "Your control, 2" | A bug that is fixed without a test case that failed first | pass |

| # | Promise | What was built | Not covered |
| --- | --- | --- | --- |
| 1 | Your promises by principle | `promises.md` has three parts: your control with 22 promises, the loop with 39, the guardrails with 8 | Whether a topic fits its principle is your judgement. The test case holds each of the 13 topics where it is now |
| 2 | One promise on bugs | "The tests, 3" is gone, and its whole test case stands inside the one of "Your control, 2", whose words did not change | Nothing |

- **Totals:** 69 of 69 promises pass; 821 of 822 planted faults caught; 164 open gaps, all listed
- **For accepting:** Every promise is there once and in the same words, only "Your control, 4" says something new. A script compared all of them with the last run. The older test case on bugs still runs whole
- **Against accepting:** Some open issues point at the wrong promise, because numbers move when a promise goes. This was so before, and this run moves three more numbers
- **Faults not fixed:** [42 planned](https://github.com/jcl2018/core/issues?q=is%3Aissue%20is%3Aopen%20author%3Ajcl2018%20label%3Afault%20-label%3Aaccepted), [11 accepted](https://github.com/jcl2018/core/issues?q=is%3Aissue%20is%3Aopen%20author%3Ajcl2018%20label%3Afault%20label%3Aaccepted)
- **Weak checks:** [90 open](https://github.com/jcl2018/core/issues?q=is%3Aissue%20is%3Aopen%20author%3Ajcl2018%20label%3A%22weak%20check%22)
- **Rests on Claude:** [22 things no script can see](https://github.com/jcl2018/core/issues?q=is%3Aissue%20is%3Aopen%20author%3Ajcl2018%20label%3A%22rests%20on%20Claude%22)
- **Warnings passed:** Promises: 69 of 60 promises, 9 more; Planted faults: 822 of 400 faults, 422 more; Time for all checks: 234.3 of 30 seconds, 204.3 more; Time for all planted faults: 42.2 of 30 minutes, 12.2 more
- **Short list:** The principles file, 4: merge with The principles file, 7, because both say who decides what

## Step 1. Goal

- **Who:** Charlie
- **In short:** your promises, sorted by principle
- **What happened:** Charlie asked: "Show me the promises for tidy up also I wan to add the promised group by principle in promises Md for better understanding"
- **Evidence:** Charlie's message in the chat of 2026-12-31.
- **What changed:** Nothing.
- **Problems and fixes:** None.
- **Still open:** Nothing.

## Step 2. Promises

- **Who:** Claude
- **In short:** 70 promises become 69
- **What happened:** Claude showed seven rows: the order by principle, a merge of two promises, and five more changes of older promises.
- **Evidence:** The table below. The columns Script and Checker are filled in at steps 5 and 6.
- **What changed:** Nothing.
- **Problems and fixes:** None.
- **Still open:** Nothing.

| # | Promise | Script | Checker |
| --- | --- | --- | --- |
| 1 | You read `promises.md` in core: The promises stand under the three principles: your control, the loop, the guardrails. Under each principle they are sorted by topic. Never: a promise under two principles or under none, or a promise whose words change because it moved | pass | met |
| 2 | You or Claude find a bug: The promise "Your control, 2" alone says what happens. "The tests, 3" says nearly the same and goes into it. Never: a rule of the older one that gets lost, or a test case that goes without your yes | pass | met |

## Step 3. Yes

- **Who:** Charlie
- **In short:** "Just on promises by principle is needed"
- **What happened:** Charlie wanted only the first of the seven rows: "Just on promises by principle is needed". The merge of the two promises on bugs had its yes in the same message: "Right yes to both". The other five rows are out.
- **Evidence:** Charlie's message in the chat of 2026-12-31.
- **What changed:** Nothing.
- **Problems and fixes:** None.
- **Still open:** Nothing.

## Step 4. Tests fail first

- **Who:** Claude
- **In short:** one new test case, seen to fail | one moved into another
- **What happened:** The test case for the table now looks for the three principles, for each promise once and in the same words, and for the order by topic. It also gives the script a topic without a principle and one with two. The test case of "The tests, 3" moved as it is into the one of "Your control, 2".
- **Evidence:** Pass 1: "human-doc/promises.md does not have the three principles as its three parts, with one table each": fail, before the build.
- **What changed:** `tests/control.py` and `test.py`
- **Problems and fixes:** None.
- **Still open:** Nothing.

## Step 5. Build

- **Who:** Claude
- **In short:** three parts in `promises.md` | ten new planted faults
- **What happened:** A short list in `test.py` says which topic stands under which principle. The script writes the file from it and refuses a promise that has no principle or two.
- **Evidence:** `python test.py`: 69 of 69 promises pass. `python breaks.py`: 821 of 822 planted faults caught. `/build-check`: green, nothing left out
- **Gate:** Would ship
- **What changed:** `test.py`, `tests/control.py`, `breaks.py`, `CHANGELOG.md`, `human-doc/promises.md`, `human-doc/1-your-control.md` (two lines), `CLAUDE.md` (one line)
- **Problems and fixes:** None.
- **Still open:** Nothing.

## Step 6. Evidence

- **Who:** Claude, with a checker that has a clean context
- **In short:** read twice by somebody new | both promises met | 821 of 822 planted faults caught
- **What happened:** A checker with a clean context read the change, compared all promises with the last run by a script, and tried wrong tables on a copy. After the fixes the same checker read it again and tried 27 planted faults: all were caught.
- **Evidence:** `python test.py`: 69 of 69. `python breaks.py`: 821 of 822; the one that is missed is an older weak check, that `CLAUDE.md` could number a round in words. `/review`: nothing left open. The verdicts of the checker stand in the table of step 2. The real output is `human-doc/promises.md`.
- **What changed:** `tests/control.py`, `test.py`, `breaks.py`, `CHANGELOG.md` and this report
- **Problems and fixes:** The first reading found nine things. Fixed: two gaps in the new test case, see "What went wrong"; narrower words in "Your control, 2", which has its old ones again, and which no script would have seen; the note on the version; three small ones in the report and a comment. Planned as issue 191: open issues point at a wrong promise when the numbers move. The two lines in `1-your-control.md` wait for Charlie. The second reading found three more: this report said that no bug was found, corrected; the report was behind its log, corrected; a new topic needs a second entry that nobody is told about, planned as issue 192.
- **Still open:** Nothing.

## Step 7. Real run

- **Who:** Charlie reads the status printout and the real output, and gives the verdict
- **In short:** "right yes to both"
- **What happened:** Claude sent `promises.md` as a file and asked whether the list, grouped by principle, is right, and the two questions of the table at the top. On 2026-12-31 Charlie answered: "right yes to both".
- **Evidence:** `human-doc/promises.md`, sent as a file, and Charlie's message in the chat of 2026-12-31.
- **What changed:** Nothing.
- **Problems and fixes:** None.
- **Still open:** Nothing.

## Step 8. Correction

- **Who:** Charlie says what is wrong; Claude goes back to step 4 or step 2
- **In short:** no correction
- **What happened:** Nothing came back.
- **Evidence:** None yet.
- **What changed:** Nothing.
- **Problems and fixes:** None.
- **Still open:** Nothing.

## Step 9. Clean-up

- **Who:** Charlie approves the cuts at step 7; Claude deletes what he approved, brings this report up to date and commits the run on its branch
- **In short:** nothing is cut; the run is committed on its branch
- **What happened:** No cut was proposed, so nothing is deleted. Merging "The principles file, 4" with "The principles file, 7" belongs to a later run, and Charlie reads the new words there first.
- **Evidence:** `TESTED.md`. `git log` on the branch `run/2026-12-31-promises-by-principle`.
- **What changed:** This report.
- **Problems and fixes:** None.
- **Still open:** Nothing.
- **Proposed deletions:** None
- **Breaks caught:** 811 of 812 before, 821 of 822 now

## Step 10. Ship

- **Who:** Claude, after Charlie's "right" at step 7
- **In short:** `/gstack-ship`: nothing private and no check made weaker; version 1.1.1 goes to main
- **What happened:** `/gstack-ship` compared the branch with `main`, listed every check that changed, searched the branch for private things and ran the test command. The changed check of the table asks for more than the old one: three parts, each promise once, each under its own principle. `python test.py merge` runs every check once more and merges only when all pass; it sets the tag 1.1.1.
- **Evidence:** `python test.py merge` merges only when all 69 promises pass. `python loop/scripts/adopt.py check .` finds nothing private. The pull request below.
- **What changed:** Only this report.
- **Problems and fixes:** None.
- **Still open:** Nothing.
- **Pull request:** https://github.com/jcl2018/core/pull/193
