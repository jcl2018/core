# Run report: one live page and automatic shipping

## Summary

- **Goal:** "So after you finish, I want to start another round to kind of fix the issue in the sessions."
- **Result:** Charlie called the build right with his "Yes" at the third stop. All eight promises pass. The page is one artifact that Claude updates at every step, what was delivered and the promises are drawn as small flowcharts with the test cases first, and `python test.py merge` merges a run only when every check passes on its commit.
- **Files and lines:** `test.py` 1284, `breaks.py` 474, `page.py` 632, `PRINCIPLES.md` 199, `TESTS.md` 55, `CLAUDE.md` 13, `GAPS.md` 98, `TESTED.md` 88, `runs/TEMPLATE.md` 159. Against `main`: 975 lines added and 169 removed in ten files, of which this report is the one new file. The built page is not kept in git.
- **Needs Charlie:** Nothing in this run: after his "Yes", the clean-up, the ship and the merge need no other word. The app asks him to confirm the delete of each of the two old pages. Unchecked: the automatic ship and merge have not run on GitHub before this run; nobody but Claude looked at the pictures on a real phone; nobody looked at whether an open page reloads by itself; the outside second reader of /review did not run.
- **Now at:** Step 10. Ship
- **Ways back taken:** a promise was broken: back to 4 (once); the want is new: back to 2 (once)
- **Page:** https://claude.ai/artifact/RzwMpd4Nxo6newE6hTMqpn
- **Checker:** Read again after the last fix
- **Skill questions:** `/build-check` asked nothing. `/review` leaves it to Claude whether an outside second model also reads the change. Claude chose no, because that is an outside service that costs money.

## The promises of this run

| # | When | What must happen | What must never happen | Mark | Old wording |
| --- | --- | --- | --- | --- | --- |
| 1 | A run goes back to an earlier step. | The flowchart shows which way back was taken. A finished step shows what each pass did. | A step that is open again shows anything before it is done again. | Changed | After a way back, the flowchart shows which way back was taken and what each pass did. |
| 2 | A run in this repo moves to another step. | Claude updates the flowchart. It is one artifact page for the whole repo, always at the same link, and it shows the run in progress. Where no artifact can be made, it is a text flowchart in chat. | An update only at a stop. | Changed | The flowchart is an artifact page, one per run, updated at every stop, and the message gives its link. Where no artifact can be made, it is a text flowchart in chat. |
| 3 | Claude updates the page. | The steps and the lines that changed since the update before are highlighted, and one line at the top says what changed. | A change that is not marked. | New | - |
| 4 | A new run starts. | The page shows that run only, and a step that has not happened is empty. | Anything carried over from the run before. | New | - |
| 5 | The run reaches step 7. | The printout and the page have a part "What was delivered" above the decisions. For each promise the new checks come first, in plain words with what each would catch and their result, then what was built and what is still not covered. The page draws each promise as a small flowchart. It ends with the totals and Claude's reasons for and against accepting the build. | The part missing, or below the decisions. | New | - |
| 6 | Charlie says "right" at step 7. | Claude cleans up, ships and merges the pull request into main, with no other word from him. | A push or a merge before the verdict or after "not right". A merge of a commit on which the test command fails. | Changed | Nothing is shipped before Charlie says "ship" at step 7, in a row next to the verdict. Merging the pull request stays with Charlie. |
| 7 | Claude runs /build-check at step 5, /review at step 6 or /gstack-ship at step 10, and the skill asks a question. | Claude answers with the choice that spends no money, connects no outside service, deletes nothing and sends nothing private, and the report records it. A shipped report says what each skill found. | Claude answering a question that has no such choice. That one stops the run and goes to Charlie. | Changed | Claude runs /build-check at step 5, /review at step 6 and /gstack-ship at step 10. A skill's questions go into the one table of decisions, and a shipped run's report says what each skill found. |
| 8 | The run reaches step 3. | Each promise is drawn as a small flowchart: when it applies, what must happen and what must never happen. Each is marked new, changed, unchanged or dropped. From step 3 on the page shows the promises of the run this way. | A changed promise without its old wording. | Changed | At step 3 the promises are a table that marks each line as new, changed, unchanged or dropped, and a changed line shows its old wording. |

## What was delivered

| Promise | New test case | It would catch | Result |
| --- | --- | --- | --- |
| 1 | A made-up run goes back to step 2: steps 3 to 10 must show nothing of the earlier pass | an old pass that still shows in a reopened step | Pass |
| 1 | In that run, a later step that held an earlier pass must say Open again | a reopened step that looks finished | Pass |
| 1 | The run goes on to step 9: step 8 must show its earlier pass again, with the whole quote | a finished step that lost a pass or cut a quote short | Pass |
| 2 | Two reports with different names are built: both must give the same one file | one page per run again | Pass |
| 2 | `CLAUDE.md` must hold exactly one page link and the rule to update at every step | a second link, or the rule dropped | Pass |
| 3 | An update adds one line at step 4: that line must be highlighted, and an older line of the step must not | everything highlighted, or nothing | Pass |
| 3 | The run moves from step 5 to step 6: steps 4, 5 and 6 must be marked, step 1 not, and the top line must name step 4 | a change that is not marked or not named | Pass |
| 3 | Nothing changed: nothing may be marked | a highlight on something old | Pass |
| 3 | A line is removed: the top line must say so | a line that vanishes without a word | Pass |
| 3 | The page is built twice in a row: the marks must stay | highlights lost when the page is built again | Pass |
| 4 | A new run is built right after a finished older one: nothing of the older run may appear | facts carried over from the run before | Pass |
| 4 | Steps 2 to 10 of the new run must be empty and marked as not started | a step that looks done before it happened | Pass |
| 4 | The top line must say that a new run started | a comparison with the wrong run | Pass |
| 4 | A run at step 5 with facts written ahead for step 9: step 9 must stay empty | a step that has not happened showing facts | Pass |
| 4 | A new run whose line of ways back is not filled in must show no way back as taken | a way back that never happened | Pass |
| 5 | At step 7 the page must show each test case, what it would catch, what was built, what is not covered, the totals and both reasons, above the decisions | a missing piece, or the part below the decisions | Pass |
| 5 | The boxes of a promise must come in this order: promise, new test cases, what was built, not covered | the test cases at the end again | Pass |
| 5 | The part must be boxes and not a table | one wide table that a phone cuts off | Pass |
| 5 | Before step 7 the page must show none of it | a claim of delivery before the build is checked | Pass |
| 5 | A report at step 7 that leaves a promise out, or names no test case for one, must fail | a promise that is quietly left out | Pass |
| 6 | A folder whose test command fails: the gate of the merge must refuse it. One where it passes: the gate must allow it | a merge of a commit with a failing check | Pass |
| 6 | The merge code must ask whether the checks pass before it makes the merge commit | a merge that checks too late | Pass |
| 6 | A shipped report must quote Charlie's verdict as right | shipping without his verdict | Pass |
| 6 | The rules must say that right, or a bare yes, starts the shipping and that nothing is pushed before | a push before the verdict | Pass |
| 7 | The rules must name the harmless choice and say when a question goes to Charlie, and `CLAUDE.md` must name the harmless choice | Claude answering a question that costs money or deletes something | Pass |
| 7 | The line of skill questions in a report must not be empty | a question answered and not recorded | Pass |
| 8 | At step 3 the page must draw a promise above the decisions, as boxes in the order when, must happen, must never happen | the promises as a table again, or below the decisions | Pass |
| 8 | A changed promise must show its mark and its old wording | a change that Charlie cannot see | Pass |
| 8 | After step 3 the page must hold the promises in a folded part below the decisions | the promises pushing the decisions down the page | Pass |
| 8 | A report whose changed promise shows no old wording must fail | an old wording that is quietly dropped | Pass |
| 8 | A report that leaves a promise of the run without a picture must fail | a promise that Charlie approves without seeing it drawn | Pass |

| # | Promise | What was built | Not covered |
| --- | --- | --- | --- |
| 1 | After a way back, a step that is open again is shown empty | After a way back, the step the run is at and every later step are shown empty, and the later ones that held an earlier pass say "Open again". A step that was done again shows what each pass did | Whether the step the run is at counts as open again is worked out from the words once and twice in a line Claude types (gap 80) |
| 2 | One page for the whole repo, at one link, updated at every step | `page.py` writes one file, `pages/live.html`, whichever run it is given. `CLAUDE.md` holds the one link and tells a session to update the page at every step | No script can see whether Claude really updates the page at every step (gap 73). The pages of two earlier runs still exist |
| 3 | Each update marks what is new | The page remembers what it showed last. New lines and changed steps get a highlight and the label "Updated", and one line at the top lists what changed | No check covers the top line for decisions, promise results and what was delivered (gap 87). The memory is a file on this machine (gap 82), and it compares with the last build, not the last one sent (gap 74) |
| 4 | A new run shows that run only | The page is built from the report of the current run alone. A step that has not happened is empty, an unfilled line of ways back counts as no way back, and the top line says that a new run started | The part on what is tested keeps the old numbers until the break script runs (gap 83) |
| 5 | At step 7, a part "What was delivered", test cases first | This part: for each promise, its new test cases first, then what was built and what is not covered. The page draws each promise as a small flowchart, and the boxes stand under each other on a phone. In chat it is a short list | No check reads whether what Claude writes here is true, and none reads the chat (gap 75). No check reads the phone layout or the arrows (gap 90) |
| 6 | "Right" at step 7 ships and merges, and only passing commits are merged | The rules: "right", or a bare yes when Claude recommends right, starts the clean-up, the shipping and the merge. `python test.py merge` merges only when every check passes on the commit, no file differs from it and the branch is pushed | The steps of the merge around the gate are run by no check (gap 77), and the verdict is read from a line Claude types (gap 76). The automatic ship has not run on GitHub yet |
| 7 | Claude answers a skill's harmless questions itself | The rules and `CLAUDE.md` say which choice Claude takes and when a question goes to Charlie. The report has a line for the questions and the answers | That Claude really takes the harmless choice is words (gap 78) |
| 8 | At step 3 each promise is drawn as a small flowchart | The report has a part that holds each promise as when it applies, what must happen and what must never happen. The page draws it: above the decisions at step 3, folded shut below them afterwards. The rules say that in chat each promise is a short list | The split into when, must and never is Claude's wording, and no check compares it with the promise as approved (gap 91). The check on the pictures has holes (gap 92). This run's own step 3 happened in chat before the pictures existed, so they have not been used at a real step 3 yet |

- **Totals:** 31 new test cases for the eight promises, all passing. 39 of 39 promises have a check and all 39 pass. Planted faults caught: 138 of 139; for the eight promises of this run, 56 of 56. Open gaps: 80. The tests grew by 328 lines and what they test by 253.
- **For accepting:** All eight promises pass, and each has planted faults that its check catches. Charlie's two corrections are built: what was delivered and the promises are drawn as small flowcharts, with the test cases first. In this run Claude updated the one page at every step. The merge ran for real on a throwaway copy of the repo. Checkers with a clean context read the result five times, the last time after the last fix. Every fault they found is fixed or on the list of gaps.
- **Against accepting:** Three things rest on what Claude does and no script sees them: updating the page at every step, taking the harmless choice for a skill, and telling the truth in this part. The automatic ship and merge have not run on GitHub yet, so the first real run is this run's own, right after "right". The pictures of the promises have not been used at a real step 3 yet, and how each promise is split into when, must and never is Claude's wording. Three statements here are Claude's own account and no file proves them: the page updates in this run, the merge on the throwaway copy, and that this part is printed in chat. This run stopped at step 7 three times and the checkers found thirteen faults, so another fault is likely. The fifth checker found six pictures that left out or added something against the approved promise. Claude corrected them, and no checker has read the corrected pictures. The tests grew more than what they test, 328 lines against 253.

## Step 1. Goal

- **Who:** Charlie
- **In short:** "just one artifact and it's live"; "You can just merge"; "tell me what is delivered"
- **What happened:** Right after the merge of the last run Charlie asked for a new run with three wants. First: "I want the artifact to be just one artifact and it's live, meaning it can be updated when have a highlight what is updated when we move to each step with up-to-date content, and when we just get restarted, the steps that haven't been finished will be clear up." Second: "in the ship it's automatic, so because it's managed by you, so I don't need to speak anything. You can just merge." Third: "in the seventh step, it's like I will rely on your information to tell me why should I the report, why should I kind of accept this is a good build. So I will need you to tell me what is delivered. [...] I want to know what's the new test cases and what deliver."
- **Evidence:** Charlie's chat message of 2026-12-25.
- **What changed:** Nothing on disk.
- **Problems and fixes:** None.
- **Still open:** Nothing.

## Step 2. Promises

- **Who:** Claude
- **In short:** Pass 1: Seven promises drafted; three are new; four change a line Charlie approved before | Pass 2: one promise changed for Charlie's yes: at step 3 each promise is drawn as a small flowchart; promise 5 gets a sentence on its shape; eight promises now
- **What happened:** Pass 1: Claude drafted seven promises from the three wants. Three are new: the highlight of what changed, the clean page of a new run, and the part "What was delivered" at step 7. Four change an approved line: the page becomes one for the repo and is updated at every step, a step that is open again is shown empty, Charlie's "right" starts the shipping and the merge, and Claude answers the harmless questions of a skill itself. Pass 2: After Charlie's second correction, Claude drafted a changed wording for the promise on step 3, which said the promises are a table, and a sentence for promise 5 on its shape. Claude sent him a sketch of two promises drawn as flowcharts with the wording.
- **Evidence:** The table below. The Script and Checker columns are filled in at steps 5 and 6.
- **What changed:** This report. The page of this run is shown at the link of the last run's page, which is renamed to the repo.
- **Problems and fixes:** The rule in force says one page per run. Charlie asked for one page in the same message that set the goal, so Claude reused the last run's link at once and made no new page. The last run's page can be rebuilt from its report.
- **Still open:** Charlie's yes. The pages of the two runs before still exist, and deleting them needs his word.

| # | Promise | Script | Checker |
| --- | --- | --- | --- |
| 1 | After a way back, the flowchart shows which way back was taken. A finished step shows what each pass did, and a step that is open again is shown empty until it is done again. | pass | met |
| 2 | The flowchart is one artifact page for the whole repo, always at the same link. It shows the run in progress, and Claude updates it every time the run moves to another step, not only at a stop. Where no artifact can be made, it is a text flowchart in chat. | pass | met: updating at every step rests on Claude |
| 3 | Each update of the page marks what is new since the update before: the steps and the lines that changed are highlighted, and one line at the top says what changed. | pass | partly met at the readings; the faults named are fixed |
| 4 | When a new run starts, the page shows that run only: a step that has not happened is empty and carries nothing over from the run before. | pass | met after the fix of gap 89; the part on what is tested keeps the old numbers until the break script runs |
| 5 | At step 7 the printout and the page have a part "What was delivered", above the decisions: for each promise of the run, what was built for it, the new checks in plain words with what each would catch, their result, and what is still not covered. The new test cases come first, and the page draws each promise as a small flowchart. It ends with the totals and with Claude's reasons for and against accepting the build. | pass | met: small sections and test cases first; the fourth checker calls the flowchart partly met, because the boxes hold long sentences |
| 6 | When Charlie says "right" at step 7, Claude cleans up, ships and merges the pull request into main without another word from him. Nothing is pushed or merged before that verdict or after "not right", and Claude merges only when the test command passes on the commit it merges. | pass | partly met: the merge has not run on GitHub yet |
| 7 | Claude runs /build-check at step 5, /review at step 6 and /gstack-ship at step 10. Claude answers a skill's question itself with the choice that spends no money, connects no outside service, deletes nothing and sends nothing private, and the report records the question and the answer. A question with no such choice stops the run and goes to Charlie. A shipped run's report says what each skill found. | pass | met so far: no skill has asked a question yet |
| 8 | At step 3 each promise is drawn as a small flowchart: when it applies, what must happen and what must never happen. Each is marked new, changed, unchanged or dropped, and a changed one shows its old wording. From step 3 on the page shows the promises of the run this way. | pass | met: not used at a real step 3 yet |

## Step 3. Yes

- **Who:** Charlie
- **In short:** Pass 1: "yes"; all seven promises approved as written; a bare yes at step 7 counts as "right"; a step that is open again is shown empty | Pass 2: "Yes"
- **What happened:** Pass 1: Claude showed the seven promises in a table, three marked new and four marked changed with their old wording, and asked three decisions: approve the promises, whether a bare "yes" at step 7 counts as "right" so that Claude ships and merges on it, and whether a step that is open again after a way back is shown empty. The message said that a bare "yes" accepts all three recommendations. Charlie answered: "yes". Pass 2: Charlie answered "Yes" to three rows: the promises as pictures in this run with the changed promise, the fix of gap 89 now, and the three-kind handling of gaps in the next run.
- **Evidence:** The status printout in chat and Charlie's chat message of 2026-12-25.
- **What changed:** Nothing on disk. The seven promises are approved as written.
- **Problems and fixes:** None.
- **Still open:** Nothing.

## Step 4. Tests fail first

- **Who:** Claude
- **In short:** Pass 1: A check written for each of the seven promises; all seven fail; 30 of 39 promises pass; two older checks fail with them until the table of what is tested is written again | Pass 2: the check on what was delivered rewritten for the new shape; it fails: 38 of 39 promises pass | Pass 3: checks written for the promise pictures and for the unfilled line of ways back; both fail: 36 of 39 promises pass
- **What happened:** Pass 1: Claude wrote a check for each of the seven promises in `test.py`: three new checks and four rewritten ones, and reworded the four changed promises as Charlie approved them. The test command then showed all seven failing. Two older checks failed with them, because the table of what is tested has no row yet for a reworded promise and no planted fault is aimed yet at a new one. Pass 2: After Charlie's correction, Claude rewrote the check on what was delivered before touching the page: the new test cases must come first, each promise must be drawn as boxes in the order promise, test cases, built, not covered, and the part must not be a table. The test command then showed that check fail. Pass 3: Claude rewrote the check on the promises at step 3 and added one case to the check on a new run, before touching the page. The test command then showed both fail, and the table of what is tested fail with them until it is written again.
- **Evidence:** Pass 1: `python test.py`: "30 of 39 promises pass". Each of the seven failures names its promise and the reason, for example "the section does not say: open again is shown empty" and "the steps table does not make Charlie's verdict at step 7 the only word that shipping needs". Pass 2: `python test.py`: "38 of 39 promises pass", with the reason "the section does not say: the new test cases come first". Pass 3: `python test.py`: "36 of 39 promises pass", with the reasons "the section does not say: at step 3 each promise is drawn as a small flowchart" and "a new run whose line of ways back is not filled in shows a way back as taken".
- **What changed:** `test.py`.
- **Problems and fixes:** Claude's first edit of `test.py` doubled a block of the file and the script did not start. Claude removed the doubled block and ran the command again. One older check, the one for what each step of the flowchart shows, had to change the made-up run it reads: it read steps that the new promise empties, and it now reads a finished run.
- **Still open:** Nothing.

## Step 5. Build

- **Who:** Claude
- **In short:** Pass 1: 39 of 39 promises pass; the page script builds one page and marks what changed; `python test.py merge` merges only when every check passes; `/build-check`: ready | Pass 2: what was delivered is drawn as a small flowchart for each promise, test cases first; the template and the rules say so; 39 of 39 promises pass; `/build-check`: ready | Pass 3: the page draws each promise as when, must happen, must never happen; above the decisions at step 3, folded below them later; gap 89 fixed; 39 of 39 promises pass
- **What happened:** Pass 1: Claude rewrote the rules in `PRINCIPLES.md`, `CLAUDE.md` and one sentence of `TESTS.md`, gave the template a line for skill questions and a part for what was delivered, and rebuilt `page.py`: it writes one page, `pages/live.html`, marks the steps and lines that changed since the build before, shows a reopened step empty, and shows what was delivered from step 7 on. The merge is a mode of the test command, `python test.py merge`, so that nothing is merged unless every check passes on that commit. Claude added 26 planted faults to `breaks.py` for the seven promises and replaced six that the changed promises made pointless. `/build-check` ran last and reported the tree ready. Pass 2: Claude rebuilt the part on what was delivered. The report now holds the new test cases of each promise first, then what was built. The page draws each promise as four boxes joined by arrows, and on a narrow screen the boxes stand under each other. The rules say that in chat the part is a short list and never a wide table. Pass 3: Claude gave the report a part that holds each promise as when it applies, what must happen and what must never happen, and the page draws it as three boxes joined by arrows. The rules and the template follow. The template's example line of ways back is no longer read as a way back.
- **Evidence:** Pass 1: `python test.py`: "39 of 39 promises pass". `/build-check`: "CHECK verify PASS", "CHECK tests PASS", "READY_FOR_SHIP tree=5d67db15422f checks=verify,tests not_covered=none". `python breaks.py`, before the last two fixes: "Breaks caught: 120 of 126". Pass 2: `python test.py`: "39 of 39 promises pass". `/build-check`: see step 6. Pass 3: `python test.py`: "39 of 39 promises pass". `/build-check`: see step 6.
- **What changed:** `PRINCIPLES.md`, `CLAUDE.md`, `TESTS.md`, `runs/TEMPLATE.md`, `page.py`, `test.py`, `breaks.py`, `GAPS.md`, `TESTED.md` and this report.
- **Problems and fixes:** Pass 1: First the merge was a script of its own, `merge.py`. `/build-check` refused it: gstack accepts a new script at the top of the repo only when the settings on `main` already name it, and that would have stopped this run's own shipping. Claude moved the merge into the test command and deleted the new file, which was never committed. Second, a new sentence about a bare yes made an older check weaker: a planted fault that removes the rule on what a bare yes covers was no longer caught. Claude reworded the new sentence and left the older check as it was. Pass 2: The first layout of the boxes tripped an older check, which forbids a style that turns the flowchart of the loop into a list on a narrow screen. Claude laid the boxes out another way and left the older check as it was. One planted fault that Claude wrote did not really move the test cases, so it was rewritten. Pass 3: Claude first put the pictures into the step 2 section, where an older check on the numbering of the promises tripped on the second table. Claude moved the pictures into a part of their own and left the older check as it was.
- **Still open:** A later run that adds a script at the top of the repo meets the same refusal by gstack. This is on the list of ideas for Charlie.

## Step 6. Evidence

- **Who:** Claude, with a checker that has a clean context
- **In short:** Pass 1: `/review` and three checkers: 12 faults found, 8 fixed and 4 on the list of gaps; 10 leftovers of the old rules removed; wording of what was delivered corrected; the merge ran for real on a throwaway copy; a third checker read again after the last fix | Pass 2: the new shape looked at as a picture at desktop and phone width; planted faults for the seven promises: 50 of 50 caught; a fourth checker read after the last fix | Pass 3: the promise pictures looked at at desktop and phone width; planted faults for the eight promises: 56 of 56 caught; a fifth checker read after the last fix
- **What happened:** Pass 1: Claude ran `/review` on the changes of the run: gstack's scan found no loosened check, Claude read its own changes, and a checker with a clean context read the result against the seven promises. The checker called promises 1, 2 and 7 met and promises 3, 4, 5 and 6 partly met. It found eight faults. Claude fixed five: the line at the top said nothing changed when a line was removed, a decision was answered, a promise's result changed or a row of what was delivered changed; a later step with facts was marked "Open again" in a run that never went back; the part on what was delivered vanished without a word when the report had no valid row; the merge moved the local `main` without looking; and the table of what is tested was stale. Three are on the list of gaps: a line with the same words in two passes is highlighted twice, an edited title looks like a new run, and the check on the verdict can refuse an honest report. It also found ten leftovers of the old rules in the template, the rules and this report, such as "Waiting for Charlie's ship", and two sentences in the rules that disagreed. Claude removed them all and reworded the two sentences. Every hole the first checker found in the checks is in `GAPS.md`, rows 81 to 86. For the real run, Claude built and updated the one page at every step of this run, and tried the merge on a throwaway copy of the repo with a local stand-in for GitHub. The outside second reader of `/review` did not run, because it is an outside service that costs money. A second checker then read the fixed result. It confirmed the fixes and found three more faults in the page, which Claude fixed: a step that had not happened showed facts written ahead; a change in the totals or the reasons of what was delivered was not named at the top; and what was delivered was named as changed before step 7, while it was still hidden. It also found wording in the part on what was delivered that said more than is true, and Claude corrected it: what an emptied step shows, how many of the planted faults are new, and which statements are Claude's own account. Its other holes are in `GAPS.md`, rows 87 and 88. A third checker read the result after the last fix. It confirmed the three fixes and corrected numbers and wording in the part on what was delivered. It found one more fault, which is not fixed and is gap 89, together with three smaller ones. Pass 2: Claude built the page again, looked at the part on what was delivered as a picture at desktop width and at phone width, and sent the phone picture to Charlie. The break script ran again with four more planted faults for the new shape. A fourth checker read the new shape after the last fix. It called the small sections and the test cases at the front met, and the flowchart partly met, because the boxes still hold long sentences. It found no fault in the page. It found four holes in the checks, which are gap 90, and four test cases worded more strongly than their checks, which Claude reworded in this report. Pass 3: Claude built the page again and looked at the promises as pictures, at step 3 in a made-up run and folded below the decisions in this run, at desktop and phone width. The break script ran again with six more planted faults. A fifth checker read the promise pictures and the fix of gap 89. It found no fault in the page. It found holes in the new check, which are gap 92, and six pictures that left out or added something against the approved promise, which Claude corrected in this report. While it read and afterwards, Claude changed no code of the page: it repaired two planted faults, renamed one, and added one line to the check on a new run.
- **Evidence:** Pass 1: `python test.py`: "39 of 39 promises pass". `python breaks.py`: "130 of 131" planted faults caught. gstack's scan of loosened checks: "listed=0 eligible=0". The merge on the throwaway copy: unpushed, "refused: git fetch origin main run/try failed"; passing, "merged 77c1d28 into main as cfc78cc; every check passed on it", and after the last fix of the merge "merged a946648 into main as 9c9fdef; every check passed on it"; again, "nothing to merge: main already holds this commit"; with a broken promise, "refused: the test command fails on this commit: 38 of 39 promises pass". In the real repo with uncommitted files: "refused: a file differs from the last commit". The page: the artifact at the link in `CLAUDE.md`, updated at steps 3, 4, 5, 6 and 7. Pass 2: `python test.py`: "39 of 39 promises pass". `python breaks.py`: "134 of 135" planted faults caught. The pictures of the page at both widths. Pass 3: `python test.py`: "39 of 39 promises pass". `python breaks.py`: "138 of 139" planted faults caught. `/build-check`: "READY_FOR_SHIP". The pictures of the page at both widths.
- **What changed:** `page.py`, `test.py`, `breaks.py`, `PRINCIPLES.md`, `CLAUDE.md`, `runs/TEMPLATE.md`, `GAPS.md`, `TESTED.md` and this report.
- **Problems and fixes:** The checker's faults and leftovers, as told above. A first try of the failing case on the throwaway copy was refused for another reason, because its `main` had moved; Claude merged `main` into the branch there and tried again.
- **Still open:** Charlie's verdict. The break script proposes no check to cut or merge.

## Step 7. Real run

- **Who:** Charlie reads the status printout and the real output, and gives the verdict
- **In short:** Pass 1: Charlie could not see what was delivered on his phone; he asked for small sections, the test cases first, and pictures | Pass 2: the part was redrawn; Charlie asked why the promises were not pictures too, and how gaps are handled | Pass 3: the promises are drawn; "Yes": the build is right
- **What happened:** Pass 1: Charlie read the first stop on his phone and asked: "Why I didn't see what is delivered?" The part was a table six columns wide, which the phone cut off. He gave no verdict and asked for another shape, as told under step 8. Pass 2: Charlie read the redrawn part and gave no verdict. He asked why the promises were not drawn and how the gaps should be handled, as told under step 8. Pass 3: Charlie read the third stop, with the promises drawn, and answered "Yes". That one word accepted both rows: the build is right, and the two old pages may be deleted. A bare yes counts as "right" when that is what Claude recommends, and it was.
- **Evidence:** None yet.
- **What changed:** Nothing.
- **Problems and fixes:** None.
- **Still open:** Nothing.

## Step 8. Correction

- **Who:** Charlie says what is wrong; Claude goes back to step 4 or step 2
- **In short:** Pass 1: "make it small sessions"; test cases "at the front"; "like a flow chart" | Pass 2: "Why you don't show the promises and picture"; "how would you handle the findings like not covered" | Pass 3: no correction
- **What happened:** Pass 1: Charlie corrected the shape of what was delivered: "Can you like split the table for a bit for better review? For example, make it small sessions. Also include the test cases you added here. I think right now it's at the end, but I want to put it at the front." And then: "for each delivered what's delivered, make it a very like a flow chart, also like a flow chart. I prefer the pictures for review other than the pure test. You may do that also for promises as well." Claude took this as promise 5 broken for him, because he could not review the part, and went back to step 4. Claude wrongly parked the promises as pictures for a later run. Pass 2: Charlie asked: "Why you don't show the promises and picture, even if I ask you to do that in this back loop? And also, how would you handle the findings like not covered with gaps in the loop with a proper handling?" The pictures change a promise he had approved, so Claude went back to step 2 with a changed wording, and he said "Yes". For the gaps Claude proposed three kinds of finding, each with its own rule, and he chose the next run for it. Pass 3: no correction. Charlie called the build right.
- **Evidence:** The failing checks first, under step 4, passes 2 and 3; then the passing runs under step 5.
- **What changed:** `test.py`, `page.py`, `breaks.py`, `PRINCIPLES.md`, `CLAUDE.md`, `GAPS.md`, `runs/TEMPLATE.md` and this report.
- **Problems and fixes:** None.
- **Still open:** Nothing.

## Step 9. Clean-up

- **Who:** Charlie approves the cuts at step 7; Claude deletes what he approved, brings this report up to date and commits the run on its branch
- **In short:** No cuts in the repo: Claude proposed none; The report is up to date; The run is committed on its branch; 39 of 39 promises pass, 138 of 139 planted faults caught
- **What happened:** Charlie's "Yes" at step 7 started the clean-up. Claude had proposed no cut in the repo, so nothing in the repo was deleted. Claude brought this report up to date and committed the run on its branch, as one commit under the no-reply address. The two old pages are artifacts outside the repo, and Claude deletes them after the merge, because the app asks Charlie to confirm each delete and that must not hold up the shipping.
- **Evidence:** `python test.py`: "39 of 39 promises pass". `python breaks.py`: "Promises with a check: 39 of 39. Breaks caught: 138 of 139. Open gaps: 80." `git status` after the commit shows no changed file.
- **What changed:** Nothing was deleted. The run's ten changed files are one commit on the branch `run/2026-12-25-one-live-page-and-automatic-shipping`.
- **Problems and fixes:** None.
- **Still open:** Nothing.
- **Proposed deletions:** None. The tests grew more than what they test, 328 lines against 253, and `python breaks.py` finds no check that catches no break and none that only repeats another, so no merge is possible without losing a catch.
- **Breaks caught:** No cuts. 138 of 139 before and after.

## Step 10. Ship

- **Who:** Claude, after Charlie's "right" at step 7
- **In short:** `/gstack-ship` is running
- **What happened:** Waiting for `/gstack-ship` to open the pull request. Claude started the skill after the clean-up, on Charlie's "Yes" at step 7.
- **Evidence:** None yet.
- **What changed:** Nothing.
- **Problems and fixes:** None.
- **Still open:** Nothing.
- **Pull request:** None yet.
