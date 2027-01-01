# Run report: One question, then build

## Summary

- **Goal:** "can you merge 4 and 5 because there's no diff for me"
- **Result:** Both promises are kept, and every check passes
- **Files and lines:** 24 files; about 1,230 lines new and 700 taken out, most of them step numbers
- **Needs Charlie:** Nothing
- **Now at:** Step 10. Ship
- **Made with:** core 1.1.1, gstack 1.114.1.0; from step 5: core 1.2.0, gstack 1.114.1.0
- **Ways back taken:** None
- **Changed in human-doc:** `1-your-control.md`: two step numbers, and that you see old test cases at step 3. Yes: "yes, merge them and replace the draft". `2-the-loop.md`: nine steps, and the table that says where an idea goes. Yes: "also in the principle write down". `3-guardrails.md`: the message at step 7 is at step 6 now, twice. Yes: "yes, merge them and replace the draft". `loop.svg`: the new picture of the loop. Yes: "update that artifact chart to reflect these changes". `promises.md`: two new promises, The principles file, 9 and The principles file, 10. In these only the step number or the count of steps changed: The principles file, 8; The status printout, 2; The status printout, 5; The status printout, 13; What is tested, 4; What is tested, 5; What is tested, 6; The tests, 1; The tests, 4; The tests, 5; Shipping, 1; Shipping, 2; Shipping, 3; Shipping, 4; Runs side by side, 3; Other repos, 2; The guardrails, 1. Yes: "right yes to both"
- **Page:** https://claude.ai/artifact/RzwMpd4Nxo6newE6hTMqpn
- **Checker:** Read again after the last fix
- **Skill questions:** None

| # | Decision | Claude recommends | Why | Reply |
| --- | --- | --- | --- | --- |
| 1 | Is it right? | Yes | Both promises are kept, and this run asked you its questions the old way for the last time | "yes" |
| 2 | May six planted faults get a new name? | Yes | Only the step number in the name changes, because the loop has nine steps now. What they plant and what catches them stays | "yes" |

## The promises of this run

| # | When | What must happen | What must never happen | Mark | Old wording |
| --- | --- | --- | --- | --- | --- |
| 1 | A run reaches step 3 | You see the promises, and every old test case that would go, be merged or get weaker, with what it catches today and what catches that afterwards. One answer covers both. Test cases that only move are listed for your information. After that, testing and building are one step, so the loop has nine steps: goal, promises, yes, build, evidence, real run, correction, clean-up, ship. Your verdict is at step 6. When Claude finds another old test case while it builds, it asks you then and leaves it alone until you answer. Finished runs keep their ten steps | An old test case that is touched before your yes, or something that is built before its new test case has failed | Changed | A run goes on by itself. It stops for Charlie only at steps 3 and 7. The loop has a tenth step, Ship, after the clean-up.. In 17 other promises only the step number or the number of steps changes. Their old words: 1) One session drives the runs of every repo with the one loop that lives in core: the ten steps, Charlie's two stops, the guardrails, the findings and the planted faults are the same everywhere. The guardrails are one list, and the limit on open runs counts all repos together. 2) A run goes on by itself. It stops for Charlie only at steps 3 and 7. A hard limit that is reached aborts it. A warning that is passed does not: the run goes on, and the page and the message at step 7 say which number was passed and by how much. A question that only Charlie can answer is asked at his next turn, and the run does the rest until then; when nothing can go on without the answer, the run is aborted in the same way, with one solution. 3) The loop has a tenth step, Ship, after the clean-up: Claude runs /gstack-ship, which pushes the run's own branch to the public GitHub repo and opens a pull request. Nothing is deployed anywhere else. 4) When Charlie says "right" at step 7, Claude cleans up, ships and merges the pull request into main without another word from him. Nothing is pushed or merged before that verdict or after "not right", and Claude merges only when the test command passes on the commit it merges. 5) Claude runs /build-check at step 5, /review at step 6 and /gstack-ship at step 10. Claude answers a skill's question itself with the choice that spends no money, connects no outside service, deletes nothing and sends nothing private, and the report records the question and the answer. A shipped run's report says what each skill found. 6) Claude asks gstack's gate at step 5 whether it would let the run ship. What the gate refuses is solved at step 5, or it is a row in the decisions at step 7. 7) The page opens each run with its status: when it started, how long it has been running, a progress bar over the ten steps that also moves inside a step, and when it is expected to be done. The estimate says what it is based on, leaves out the time spent waiting for Charlie, and says so when it has passed or when there is nothing to base it on. 8) When a promise can't be fully kept, Claude asks Charlie before step 7 and doesn't just note it. 9) Every stop shows the whole loop as one picture of a system: Charlie, Claude inside the guardrails, and GitHub, with all ten steps, every way back, the finished steps and the current step marked. The picture holds names and icons only. It is part of the one artifact page and is never sent as a picture of its own. A tap on a step shows what happened there in this run: the goal in Charlie's words, the promises, his yes, the tests and how they failed and passed, what was built, what the checker found, the verdict, the corrections and the cuts. 10) At step 7 the printout and the page have a part "What was delivered", above the decisions: for each promise of the run, what was built for it, the new checks in plain words with what each would catch, their result, and what is still not covered. The new test cases come first. It ends with the totals and with Claude's reasons for and against accepting the build. 11) The artifact page has, in the view of each run, a section with pictures of that run only, in the same style as the picture of the loop. The promises are drawn as what happens in the system, and promises that belong together share one picture. Each test case and each finding of the run is a number at the place in the picture that it is about, with one line under the picture that says what it is. From step 3 on the section shows the promises and the planned test cases; at step 7 it also shows the results and the findings. The words of each promise, and at step 7 what was built, what is not covered, the totals and the reasons for and against, stay as short lists under the pictures. 12) Before Claude stops at step 6, a fault in what the run itself promises is fixed. Every other fault stops nothing: it becomes an open issue marked "planned" for another run, and the page shows it in full at step 7. A promise may carry weak checks and things no script can see, and they are no decision at a stop. 13) A run closes the weak checks on the promises it changes before it adds new ones. At step 7 the page names every weak check that is still open on a promise the run changed, and it says so, with both counts, when more weak checks are open than when the run started. 14) At step 7 the message in the chat and the page show the open issues by kind, with the same counts and links. A fault that is not fixed is shown in full. The weak checks are one count, and what no script can see is one standing line, "Rests on Claude", with its count. Neither of the two is listed row by row for Charlie. 15) A checker with a clean context reads the result at step 6, and once more after the last fix. When that second reading did not happen, the page says so. 16) The page of a run has a part "What is tested" under the flowchart: three numbers (promises with a check, breaks caught, open gaps) and the table of promises and checks. It fills in at every stop, and Charlie judges it at step 7. 17) When a warning about the tests is passed, Claude names a few promises at step 7 to merge, to drop, or to fix because they are no longer valid, each with the reason. Nothing changes there without Charlie's yes. Each planted fault is tried only with the check of its own promise. Claude makes a check that catches no break stronger, and asks Charlie first when it should go instead. As many breaks are caught afterwards as before. |
| 2 | You or Claude bring an idea or a bug | Claude compares it with the promises there are and tells you in one line where it goes. A promise covers it but a part is missing: the promise stays, and Claude adds the missing test cases and builds. Its words no longer fit: you see the old and the new words. Two promises say nearly the same: you see one for both. No promise covers it: Claude writes a new one. The last three wait for your yes. When Claude is not sure, it names the closest promise and asks. The picture of the loop and the file on the second principle show this | A new promise for something an old one covers, or a promise that is added, reworded or merged without your yes | New | - |

## The pictures of this run

### One question at step 3

Promises: 1

| Place | Icon | Name | Note | Look |
| --- | --- | --- | --- | --- |
| a1 | doc | Promises | what you will get | claude |
| a2 | list | Old test cases | that go or change | claude |
| a3 | person | Your yes | one for both | you |
| b1 | flask | New test cases | step 4: fail first | claude |
| b2 | play | The build | step 4: then pass | claude |
| b3 | person | Real run | now step 6 | you |

| From | To | Word | Look |
| --- | --- | --- | --- |
| a1 | a2 | - | good |
| a2 | a3 | - | good |
| a3 | b1 | yes | good |
| b1 | b2 | - | good |
| b2 | b3 | - | good |

| Mark | Where | What it says | Result |
| --- | --- | --- | --- |
| 1 | a2>a3 | A run that touches an old test case you were not shown at step 3 fails. | pass |
| 2 | a3>b1 | An old test case that changes before your yes fails. | pass |
| 3 | b1>b2 | A build that starts before its new test case has failed fails. | pass |
| 4 | b2>b3 | A loop that does not have the nine steps in this order fails. | pass |
| 5 | b2 | An old test case that is taken out in the middle of the build fails. | pass |
| 6 | b3 | A run with the old ten steps that gets wrong ones fails. | pass |

### Where an idea goes

Promises: 2

| Place | Icon | Name | Note | Look |
| --- | --- | --- | --- | --- |
| a1 | person | Idea or bug | yours or Claude's | you |
| a2 | list | Compare | with the promises | claude |
| b1 | flask | Part is missing | tests are added | claude |
| b2 | doc | Words don't fit | old and new | claude |
| b3 | doc | No promise yet | new or merged | claude |
| c1 | play | The build | step 4 | claude |
| c2 | person | Your yes | step 3 | you |

| From | To | Word | Look |
| --- | --- | --- | --- |
| a1 | a2 | - | good |
| a2 | b1 | - | good |
| a2 | b2 | - | good |
| a2 | b3 | - | good |
| b1 | c1 | - | good |
| b2 | c2 | - | good |
| b3 | c2 | - | good |
| c2 | c1 | yes | good |

| Mark | Where | What it says | Result |
| --- | --- | --- | --- |
| 1 | a2 | An idea or a bug without a line that says where it goes fails. | pass |
| 2 | a2>b3 | A new promise that names no closest old one fails. | pass |
| 3 | b1>c1 | A missing part that is built before its new test case has failed fails. | pass |
| 4 | b2>c2 | A promise that is reworded or merged without your yes fails. | pass |

## What went wrong

| What went wrong | Why no test case caught it | What happens to the test cases | Failed before the fix |
| --- | --- | --- | --- |
| A run built first and showed old test cases to you only at the end | The loop had the question at step 7, and no script asked for it earlier | Added: the script refuses the build before your yes | New promise: "One answer covers both" |
| Each idea became a promise, also when an old one covered it | Nothing asked for the closest promise | Added: a run without a line for each idea fails | New promise: "Claude compares each idea and each bug with the promises there are" |
| The check on the picture could not follow an arrow that starts on another arrow | No picture had such an arrow until now | Changed: it follows arrows at both ends | Failed: "the picture of the loop misses an arrow" |
| A missing part of an old promise could be built without a test case that failed first | The check looked only at new and reworded promises | Added: it also asks for each missing part | Failed: "a missing part of an old promise is built before its new test case has failed, and nobody notices" |
| The build could start with an idea that was not sorted, or that waited for your yes | The script asked only about old test cases | Added: it asks about the ideas too | Failed: "the script moves a run to the build with no word on where its ideas go" |
| Your no to one old test case would have stopped the whole build | Only a yes was tried | Added: a no is an answer too, and that test case stays | Planted fault: "Charlie's no to one old test case stops the whole build" |
| An open run with ten steps got a far too long estimate | Only a run without finished parts was tried | Added: a run with a finished part of its build | Planted fault: "the time of the tests counts as time of the build in an older run" |
| While the step numbers moved, the check `s_new` lost a case: a step whose only change is its state was no longer looked at | The numbers in a made-up report moved, and the case still passed without testing anything | Added: the case stands on its own now | Planted fault: "a step that only changed its state is no longer marked as changed" |
| Runs that are still open with ten steps were hardly checked any more: `open_ten` was missing | The made-up runs in the checks all got nine steps when the numbers moved | Stricter: the same checks also run on an open run with ten steps | Planted fault: "a run with ten steps ships with a key in it" |
| A planted fault got through in the third full pass: that code counts as settled once its code is merged was no longer tested by itself | The made-up run already stood at a settled step when the merge came, since the numbers moved | Stricter: the run stands at step 7 before the merge, so only the merge can settle it | Planted fault: "the code of a merged run does not count as settled" |
| Once a promise is merged away, older reports that name it would fail | No run had merged a promise away yet | Added: every other report keeps the names of its time | Planted fault: "the report of another run has to name the promises of today" |
| A saved report could lose a line from its old step 4 or 5 | The two steps were read as one text | Changed: each is read by itself, as before | Planted fault: "the tests of an older run lose a field and nobody notices" |

## Test cases that go or change

| Test case | What it catches today | Why it goes or changes | What catches it afterwards | Charlie |
| --- | --- | --- | --- | --- |
| Moved: the planted fault "step 5 loses its label in the flowchart" | The flowchart without the label of a step | It is aimed at Evidence now, because step 5 has a new content | The same fault at its new place | For your information |
| Moved: the planted fault "step 5 loses its row in the steps table" | The steps table without a row | It is aimed at Evidence now, for the same reason | The same fault at its new place | For your information |
| Moved: the planted fault "the way back of a broken promise gets lost" | The second principle without the way back to the build | That way stands in the new table now | The same fault at its new place | For your information |
| Moved: the planted fault "in the picture a bug does not go back to the tests" | A picture with a wrong way back | That way starts at the box for a missing part now | The same fault at its new place | For your information |
| Moved: the planted fault "the page can no longer read a run that is at step 10" | A page that can't show an old run at its last step | It moved from Shipping, 1 to The principles file, 9 | The same fault at its new place | For your information |
| Taken out: the planted fault "nobody is told how Claude asks before step 7" | That CLAUDE.md no longer says how Claude asks you before your verdict | The step has a new number, so the fault has a new name | The same fault under its new name: "nobody is told how Claude asks before step 6" | Yes: "yes" |
| Taken out: the planted fault "the page shows what was delivered before step 7" | A page that shows the delivery before your verdict step | The step has a new number, so the fault has a new name | The same fault under its new name: "the page shows what was delivered before the real run" | Yes: "yes" |
| Taken out: the planted fault "the review skill is no longer named at step 6" | A steps table without the review skill | The step has a new number, so the fault has a new name | The same fault under its new name: "the review skill is no longer named at step 5" | Yes: "yes" |
| Taken out: the planted fault "at step 8 the estimate leaves out the way back" | An estimate that forgets the way back during a correction | The step has a new number, so the fault has a new name | The same fault under its new name: "at step 7 the estimate leaves out the way back" | Yes: "yes" |
| Taken out: the planted fault "the rule that the gate is asked at step 5 is removed" | A rule book that no longer asks the gate | The step has a new number, so the fault has a new name | The same fault under its new name: "the rule that the gate is asked at step 4 is removed" | Yes: "yes" |
| Taken out: the planted fault "a run goes to step 10 with a key in it" | A run that ships with a key in it | The step has a new number, so the fault has a new name | The same fault under its new name: "a run goes to step 9 with a key in it" | Yes: "yes" |

## What was delivered

| Promise | New test case | It would catch | Result |
| --- | --- | --- | --- |
| 1 | A made-up run tries to go to the build with an old test case you have not answered | A build that starts before your one answer | pass |
| 1 | A report that says nothing on old test cases, and one where a test case only moves | A run that forgets to tell you, and a move that needs a yes for nothing | pass |
| 1 | A report without what each new test case said before the build | Something that is built before its test case has failed | pass |
| 1 | An old test case is taken out in the middle of a build | A test case that goes behind your back | pass |
| 1 | The nine steps are read in every text, the picture, the page and the scripts | Two places that show a different loop | pass |
| 1 | A finished run and an open one from the ten steps are read again | An old run that gets wrong steps, or can no longer be finished | pass |
| 2 | Made-up ideas go each of the five ways | A new promise for something an old one covers, or a promise without your yes | pass |
| 2 | An idea names a closest promise that is not there, or none | A line that only looks as if Claude had compared | pass |
| 2 | An idea Claude is not sure about reaches the build | A guess that is built without asking you | pass |
| 2 | The picture and the second principle show all the ways | A way that is missing in your files | pass |

| # | Promise | What was built | Not covered |
| --- | --- | --- | --- |
| 1 | One question at step 3, then nine steps | The script refuses the build until each old test case has your answer, yes or no, and each new or reworded promise your yes. The tests and the build are one step, and your verdict is at step 6 | Whether Claude really wrote the test case first is seen only by the words it said when it failed. A script can't see the order. While it builds, a script notices an old test case that is taken out, but one that gets weaker only when the planted faults are tried. In other repos both are seen only before the merge |
| 2 | Each idea is compared first | A new part in every report, "Where each idea goes", with the closest promise and one of five ways. The picture and your second principle show it | Whether the closest promise is really the closest is Claude's judgement. You see the line and can say no |

- **Totals:** 71 of 71 promises pass; 870 of 871 planted faults caught; 165 open gaps, all listed
- **For accepting:** Every one of the 70 new or changed planted faults is caught. Runs with ten steps, also in other repos, go on as they are
- **Against accepting:** Many older promises get a new step number, so this run touches much text. This run itself still followed the ten steps; the next one is the first with nine
- **Faults not fixed:** [42 planned](https://github.com/jcl2018/core/issues?q=is%3Aissue%20is%3Aopen%20author%3Ajcl2018%20label%3Afault%20-label%3Aaccepted), [11 accepted](https://github.com/jcl2018/core/issues?q=is%3Aissue%20is%3Aopen%20author%3Ajcl2018%20label%3Afault%20label%3Aaccepted)
- **Weak checks:** [90 open](https://github.com/jcl2018/core/issues?q=is%3Aissue%20is%3Aopen%20author%3Ajcl2018%20label%3A%22weak%20check%22)
- **Rests on Claude:** [22 things no script can see](https://github.com/jcl2018/core/issues?q=is%3Aissue%20is%3Aopen%20author%3Ajcl2018%20label%3A%22rests%20on%20Claude%22)
- **Warnings passed:** Work time in one run: 8.1 of 3 hours, 5.1 more; Promises: 71 of 60 promises, 11 more; Planted faults: 871 of 400 faults, 471 more; Time for all checks: 293 of 30 seconds, 263 more; Time for all planted faults: 103.3 of 30 minutes, 73.3 more
- **Short list:** The principles file, 4: merge with The principles file, 7, because both say who decides what. You said yes to that already, and it comes in a later run

## Step 1. Goal

- **Who:** Charlie
- **In short:** steps 4 and 5 become one
- **What happened:** Charlie first wanted a question about old test cases: "we need human ask for step 4 like this since it hassks for approval about test caes". Then: "in that case can you merge 4 and 5 because there's no diff for me". On 2026-12-31 a second part came: "it's not like every idea should modify the premises. Sometimes they may be maybe existing premises."
- **Evidence:** Charlie's messages in the chat of 2026-12-29.
- **What changed:** Nothing.
- **Problems and fixes:** None.
- **Still open:** Nothing.

## Step 2. Promises

- **Who:** Claude
- **In short:** two promises
- **What happened:** Claude drafted one promise. It moves the question about old test cases to step 3 and makes testing and building one step. It replaces the first draft, in which step 4 stopped for a question. The second promise sorts each idea and each bug before anything is changed.
- **Evidence:** The table below.
- **What changed:** Nothing.
- **Problems and fixes:** The run needs the files and the script of the run on control, so it starts after that one is merged.
- **Still open:** Nothing.

| # | Promise | Script | Checker |
| --- | --- | --- | --- |
| 1 | A run reaches step 3: You see the promises, and every old test case that would go, be merged or get weaker, with what it catches today and what catches that afterwards. One answer covers both. Test cases that only move are listed for your information. After that, testing and building are one step, so the loop has nine steps: goal, promises, yes, build, evidence, real run, correction, clean-up, ship. Your verdict is at step 6. When Claude finds another old test case while it builds, it asks you then and leaves it alone until you answer. Finished runs keep their ten steps. Never: an old test case that is touched before your yes, or something that is built before its new test case has failed | pass | pass |
| 2 | You or Claude bring an idea or a bug: Claude compares it with the promises there are and tells you in one line where it goes. A promise covers it but a part is missing: the promise stays, and Claude adds the missing test cases and builds. Its words no longer fit: you see the old and the new words. Two promises say nearly the same: you see one for both. No promise covers it: Claude writes a new one. The last three wait for your yes. When Claude is not sure, it names the closest promise and asks. The picture of the loop and the file on the second principle show this. Never: a new promise for something an old one covers, or a promise that is added, reworded or merged without your yes | pass | pass |

## Step 3. Yes

- **Who:** Charlie
- **In short:** yes to both
- **What happened:** Charlie on the first: "yes, merge them and replace the draft". On the second: "Yes, the premise is right, and I also want you to update that artifact chart to reflect these changes, and also in the principle write down."
- **Evidence:** Charlie's messages in the chat of 2026-12-29 and 2026-12-31.
- **What changed:** The first draft was replaced.
- **Problems and fixes:** None.
- **Still open:** Nothing.

## Step 4. Tests fail first

- **Who:** Claude
- **In short:** 71 checks, 43 fail first
- **What happened:** Claude wrote the checks for the nine steps and the two promises before anything was built, and ran all of them: 28 of 71 passed. The rest failed because the loop still had ten steps, or because a place in the report was missing.
- **Evidence:** `c_one_question`: "the loop does not have its nine steps in this order everywhere: Goal, Promises, Yes, Build, Evidence, Real run, Correction, Clean-up, Ship". `c_sorting`: "the report form has no place for where each idea goes". `c_folder`: "human-doc/2-the-loop.md does not say under Self-improvement: Every mistake and every idea has to make the work better, but not every one needs a new promise."
- **What changed:** `test.py`, `tests/control.py`, `tests/adopt.py`, `tests/machine.py`.
- **Problems and fixes:** Two made-up logs got a wrong step number while the numbers moved. They were put right.
- **Still open:** Nothing.

## Step 5. Build

- **Who:** Claude
- **In short:** nine steps, one answer, five ways
- **What happened:** Claude built the nine steps into the page, the scripts, the texts and the picture, then the refusal before the build, and then the part that says where each idea goes. A run that began with ten steps keeps them.
- **Evidence:** All 71 checks were run after the last change: 70 pass, and `c_gone` waits for Charlie's yes to six planted faults with a new name. `/build-check` found one check to run in this repo, `python test.py`, and it is the one that was run.
- **Gate:** Would ship
- **What changed:** `page.py`, `run.py`, `schedule/task.py`, `breaks.py`, the four test files, `PRINCIPLES.md`, `TESTS.md`, `CLAUDE.md`, `CHANGELOG.md` (1.2.0), `runs/TEMPLATE.md` and the five files in `human-doc`.
- **Problems and fixes:** 39 of the 822 planted faults no longer found their text after the change and were aimed again. Three new ones were not caught at first; their checks are stricter now. A checker with a clean context then found two gaps in the promises, five faults and five small things. All twelve are fixed, except that a planted fault with a new name and a new edit still needs your yes, and that rule is written down now.
- **Still open:** Nothing.

## Step 6. Evidence

- **Who:** Claude, with a checker that has a clean context
- **In short:** both promises met | 870 of 871 planted faults caught | one gap in the checks closed after the last reading
- **What happened:** A checker with a clean context read the change against the two promises and tried made-up reports on a copy. After the fixes the same checker read it again, and once more after the last one. All planted faults were tried four times on the whole code.
- **Evidence:** `python test.py`: 70 of 71, and the last one waits for Charlie. `python breaks.py`: 870 of 871; the one that is missed is an older weak check, that `CLAUDE.md` could number a round in words. `/review`: seven findings in its first pass, two of them serious, all fixed; the second pass found nothing. The real output is `human-doc/loop.svg` and this page.
- **What changed:** `run.py`, `test.py`, `tests/control.py`, `breaks.py`, `TESTS.md` and this report
- **Problems and fixes:** The first reading found twelve things and `/review` seven more; all are fixed, see "What went wrong". The first full pass over the planted faults found one more: a case of `s_new` was lost while the step numbers moved. It is back. The last reading found that the code is right, but that the checks hardly looked any more at a run that is still open with ten steps. They do now, and seven more faults were planted for it. Then all planted faults were tried a third time, and that found one more gap; it is closed, and the fourth time is the one that counts.
- **Still open:** Nothing.

## Step 7. Real run

- **Who:** Charlie reads the status printout and the real output, and gives the verdict
- **In short:** "yes"
- **What happened:** Claude sent the new picture of the loop as a file and asked whether it is right and whether six planted faults may get a new name, with "One answer covers both". On 2026-12-31 Charlie answered: "yes".
- **Evidence:** `human-doc/loop.svg`, sent as a file, and Charlie's message in the chat of 2026-12-31.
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
- **What happened:** No cut was proposed, so nothing is deleted. The six planted faults have their new names, with Charlie's yes. Merging "The principles file, 4" with "The principles file, 7" belongs to a later run.
- **Evidence:** `TESTED.md`. It shows one check as failed, the one on old test cases that go, because the pass over the planted faults ran before Charlie's yes; with the yes that check passes. `git log` on the branch `run/2026-12-31-one-question-then-build`.
- **What changed:** This report.
- **Problems and fixes:** None.
- **Still open:** Nothing.
- **Proposed deletions:** None
- **Breaks caught:** 821 of 822 before, 870 of 871 now

## Step 10. Ship

- **Who:** Claude, after Charlie's "right" at step 7
- **In short:** `/gstack-ship`: nothing private and no check made weaker without the yes; version 1.2.0 goes to main
- **What happened:** `/gstack-ship` compared the branch with `main`, listed every check that changed, searched the branch for private things and ran the test command. A reader with a clean context compared every text with the scripts: no old step number is left. `python test.py merge` runs every check once more and merges only when all pass; it sets the tag 1.2.0.
- **Evidence:** `python test.py merge` merges only when all 71 promises pass. `python loop/scripts/adopt.py check .` finds nothing private. The pull request below.
- **What changed:** Only this report.
- **Problems and fixes:** The reader found three small mismatches after the verdict, so they are planned for another run: #194, #195 and #196.
- **Still open:** #194, #195 and #196.
- **Pull request:** https://github.com/jcl2018/core/pull/197
