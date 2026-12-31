# Run report: Charlie's control and self-improvement

## Summary

- **Goal:** "it's about human controal and self improvement"
- **Result:** All four promises are built and checked. The loop now has a picture with self-improvement in it, and what Claude always asks first stands at the top of the guardrails. Charlie's files lie in `human-doc`, no test case can go without a yes, and every repo gets one table of all its promises.
- **Files and lines:** 23 files, about 2060 lines added and 340 taken out. New: the folder `human-doc` with four files and the picture of the loop, and `tests/control.py`.
- **Needs Charlie:** Nothing
- **Now at:** Step 10. Ship
- **Made with:** core 1.0.0 while it was built, core 1.1.0 from its merge on, gstack 1.114.1.0; from step 6: core 1.1.0, gstack 1.114.1.0
- **Ways back taken:** a fault in its own promises: back to 5 (seven times); the want is new: back to 2 (twice)
- **Changed in human-doc:** `1-your-control.md`: new. Yes: "Right yes to both". `2-the-loop.md`: new, with a part on self-improvement. Yes: "Right yes to both". `loop.svg`: new, the picture of the loop with self-improvement in it. Yes: "Right yes to both". `3-guardrails.md`: the list of guardrails moved there whole, with no number changed, and above it what Claude always asks first. Yes: "Right yes to both". `promises.md`: new, all 70 promises of core. Nine of them are new or have other words in this run, all from the four promises above: Your control, 1; Your control, 2; Your control, 3; Your control, 4; The principles file, 1; What is tested, 6; The tests, 1; The tests, 2; The tests, 3. Yes: "yes, build the promises table in core".
- **Page:** https://claude.ai/artifact/RzwMpd4Nxo6newE6hTMqpn
- **Checker:** Nine fresh readings in all; the last repair, on the words and places in the picture, was tried by the test cases and by planted faults, and not read by somebody new
- **Skill questions:** None

| # | Decision | Claude recommends | Why | Reply |
| --- | --- | --- | --- | --- |
| 1 | Are the three texts and the picture of the loop in `human-doc` right? | Yes | They say what you said on 2026-12-29 and 2026-12-30, and nothing of your control is lost | "Right yes to both" |
| 2 | May the promise "The tests, 3" be merged with "Your control, 2"? | Yes, in the run "Tidy up older promises" | Both say that a fault gets a failing test case before it is fixed | "Right yes to both" |

## The promises of this run

| # | When | What must happen | What must never happen | Mark | Old wording |
| --- | --- | --- | --- | --- | --- |
| 1 | You want to read or change your principles | A folder `human-doc` at the top of core holds what is yours, with one file for each principle. The first principle is your control. The second is the loop, with self-improvement as a part of it and a picture that shows both. The third is the guardrails, with your numbers and what Claude always asks first. Each file is short enough to read in a few minutes. The first says that you decide what is promised, whether the result is right, and what can't be undone. A promise may stay broad, and the test cases make it exact. The detailed rules for Claude stay in files of their own, and every session reads both | A rule about your control that stands in two places or says two different things, a rule of yours that gets lost on the way, or a file in that folder that changes without your yes | Changed | One file holds principle 1 and nothing else: the loop. The second principle is the tests: Claude writes the tests and Charlie does not read them, and Charlie marks which promises must never break. (You never marked one, so that part goes.) In the test command: One file holds principle 1 and nothing else. Charlie marks which promises must never break. All other promises are ordinary. |
| 2 | You or Claude find a bug or a missing feature | Claude tells you in plain words what went wrong and why no test case caught it, and proposes what to do with the test cases: add, change, merge or take out. A bug gets a test case that fails before the fix. A missing feature first becomes a promise that you approve | A bug that is fixed without a test case that would catch it again, or one that you never hear about | Changed | A fault that Charlie finds and the checks missed becomes a failing check before it is fixed. |
| 3 | A test case would be taken out, merged or made weaker | Claude shows you first what it catches today, why it should go, and what catches that afterwards. It happens only after your yes. A script compares the test cases with the last finished run and lets no run finish with one gone that you were not shown. New and stricter test cases need no yes: you see them at step 7 | A test case that is deleted, switched off or made weaker without you knowing | Changed | When new work makes an older check fail, Claude fixes the new work. An older check is changed or removed only when Charlie changes or drops the promise it guards, and the page lists every older check that changed in the run. Also: Claude fixes or takes out a check that catches no break, and Charlie is not asked about test cases. In the test command: When a warning about the tests is passed, Claude names a few promises at step 7 to merge, to drop, or to fix because they are no longer valid, each with the reason. Nothing changes there without Charlie's yes. He is not asked about test cases: each planted fault is tried only with the check of its own promise, and Claude fixes or takes out a check that catches no break by itself. As many breaks are caught afterwards as before. Before Claude stops at step 6, a must-never-break promise has every break caught and no open gap. A fault in what the run itself promises is fixed before that stop. Every other fault stops nothing: it becomes an open issue marked "planned" for another run, and the page shows it in full at step 7. An ordinary promise may carry weak checks and things no script can see, and Charlie is not asked about them. |
| 4 | You want to see what a repo has promised | Every repo has the file `human-doc/promises.md`: one table with all its promises, sorted by topic. In core a script writes it from the list that the tests use. In every other repo the table is the list itself. Adoption creates the file, or moves the list there if the repo already has one | A promise that is missing from the table, a second list with other words, or a change to the table without your yes | New | - |

## The pictures of this run

### A folder of your own

Promises: 1

| Place | Icon | Name | Note | Look |
| --- | --- | --- | --- | --- |
| a1 | person | You | read and decide | you |
| a2 | doc | human-doc | one file for each | you |
| a3 | play | Claude | reads both | claude |
| b2 | list | Rules for Claude | the details | claude |

| From | To | Word | Look |
| --- | --- | --- | --- |
| a1 | a2 | yes | good |
| a2 | a3 | - | good |
| b2 | a3 | - | good |

| Mark | Where | What it says | Result |
| --- | --- | --- | --- |
| 1 | a1>a2 | A file in your folder that changes without your yes fails. | pass |
| 2 | a2 | A principle without its own file, or a file that is too long, fails. | pass |
| 3 | b2 | A rule that says something else than your folder fails. | pass |
| 4 | a2>a3 | A picture of the loop that shows something else than the text fails. | pass |
| 5 | b2>a3 | A rule of yours that gets lost, or stands twice after a move, fails. | pass |

### Every bug makes the tests better

Promises: 2

| Place | Icon | Name | Note | Look |
| --- | --- | --- | --- | --- |
| a1 | bulb | Bug or wish | you or Claude | plain |
| a2 | person | You hear it | in plain words | you |
| a3 | doc | A promise | for a new wish | you |
| b2 | flask | A test case | fails first | claude |
| b3 | play | The fix | then it passes | claude |

| From | To | Word | Look |
| --- | --- | --- | --- |
| a1 | a2 | - | good |
| a2 | a3 | new wish | good |
| a2 | b2 | bug | good |
| b2 | b3 | - | good |

| Mark | Where | What it says | Result |
| --- | --- | --- | --- |
| 1 | a1>a2 | A bug that stands in no message to you fails. | pass |
| 2 | b2>b3 | A fix without a test case that failed before it fails. | pass |

### No test case goes quietly

Promises: 3

| Place | Icon | Name | Note | Look |
| --- | --- | --- | --- | --- |
| a1 | flask | A test case | goes or gets weak | claude |
| a2 | glass | A script | compares them | claude |
| a3 | person | Your yes | after the reasons | you |
| b2 | stop | No finish | not shown to you | bad |
| b3 | play | It goes | or gets weaker | claude |

| From | To | Word | Look |
| --- | --- | --- | --- |
| a1 | a2 | - | good |
| a2 | a3 | - | good |
| a3 | b3 | yes | good |
| a2 | b2 | not shown | bad |

| Mark | Where | What it says | Result |
| --- | --- | --- | --- |
| 1 | a2>b2 | A run that takes out a test case without showing it to you cannot finish. | pass |
| 2 | a2 | A test case that is switched off counts as taken out. | pass |
| 3 | a3>b3 | A planted fault that is caught no more needs a yes of its own. | pass |

### One table of all promises

Promises: 4

| Place | Icon | Name | Note | Look |
| --- | --- | --- | --- | --- |
| a1 | list | Core's tests | hold the promises | claude |
| a2 | doc | promises.md | sorted by topic | you |
| a3 | person | You | read it any time | you |
| b1 | play | Adoption | makes or moves it | claude |
| b2 | stop | No merge | table not right | bad |

| From | To | Word | Look |
| --- | --- | --- | --- |
| a1 | a2 | - | good |
| b1 | a2 | other repos | good |
| a2 | a3 | - | good |
| a2 | b2 | no yes | bad |

| Mark | Where | What it says | Result |
| --- | --- | --- | --- |
| 1 | a1>a2 | A promise that is missing from the table, or stands there in other words, fails. | pass |
| 2 | b1>a2 | A repo that adopts core without getting the table, or that loses a line of its own list, fails. | pass |
| 3 | a2>b2 | A second list, or a change to the table without your yes, cannot be merged. | pass |

## What was delivered

| Promise | New test case | It would catch | Result |
| --- | --- | --- | --- |
| 1 | Each file of yours that changed is named in the report with a yes of its own | One of your files that changes without your yes | pass |
| 1 | The folder holds one short file for each principle | A principle without its own file, or a file that is too long | pass |
| 1 | The picture of the loop shows the same steps in the same hands as the flowchart, and each arrow leads where the text says | A picture that is missing, cannot be shown, or tells you something else than the text | pass |
| 1 | Self-improvement stands in the loop and what Claude always asks first in the guardrails, each once | A rule that gets lost or stands twice when a text moves | pass |
| 1 | Claude's files say nothing of their own about your control | A rule that stands twice, or one that lets Claude decide alone what is yours | pass |
| 2 | Each bug in a report says why no test case caught it, and what happens to the test cases | A bug that is fixed and that you never hear about | pass |
| 2 | The new test case of a bug says what it said before the fix | A fix without a test case that failed first | pass |
| 3 | A run finishes only when each test case that goes stands in the report with your yes | A test case that is deleted, merged or made weaker without your yes | pass |
| 3 | A test that is skipped, commented out or emptied counts as taken out, in core and in other repos | A test case that is still there but tests nothing | pass |
| 4 | Core's table holds every promise that the tests use, word for word | A promise that is missing or says something else in the table | pass |
| 4 | A run of another repo is merged only when its table is right: 41 made-up tables, 14 of them right | A missing promise, a second list, or a change without your yes | pass |
| 4 | Adoption makes the table, or moves the list there that a repo has | A list that is lost, changed or doubled | pass |
| 3 | Each planted fault that is caught no more is listed by its name | A yes to one change that is used for another one | pass |

| # | Promise | What was built | Not covered |
| --- | --- | --- | --- |
| 1 | A folder of your own | `human-doc` with three short files and the picture of the loop. A run can only finish when each changed file has a yes of its own in the report | A sentence in Claude's files that takes a decision away from you in quite new words (#185). The checker reads for it |
| 2 | Every bug makes the tests better | A part "What went wrong" in each report and on the page. A fault that is filed for later needs a line on why no test case caught it | That the reason is a good one: a script only sees that it is there |
| 3 | No test case goes quietly | The list "Test cases that need Charlie's yes", written by the script. A run cannot be merged while one of them has no yes | A test case that is made weaker and still catches its planted faults: a fresh reader has to see it. Some ways to switch off a test in other repos (#184) |
| 4 | One table of all promises | `human-doc/promises.md` with all 70 promises of core. Adoption makes the table in another repo or moves the list there. A run there cannot be merged while its table is not right | A repo that adopted an older version gets its table by hand in its next run (#187). The table of core is long until the older promises are tidied up |

- **Totals:** 70 of 70 promises pass; 811 of 812 planted faults caught; 160 open gaps, all listed
- **For accepting:** Nine fresh readings found faults in it, and all are repaired. The rules on your control stand in one place. The script has already found older test cases that Claude had made weaker by mistake in this very run
- **Against accepting:** The last repair was not read by somebody new. The checks are slower than your warning allows
- **Faults not fixed:** [37 planned](https://github.com/jcl2018/core/issues?q=is%3Aissue%20is%3Aopen%20author%3Ajcl2018%20label%3Afault%20-label%3Aaccepted), [11 accepted](https://github.com/jcl2018/core/issues?q=is%3Aissue%20is%3Aopen%20author%3Ajcl2018%20label%3Afault%20label%3Aaccepted)
- **Weak checks:** [90 open](https://github.com/jcl2018/core/issues?q=is%3Aissue%20is%3Aopen%20author%3Ajcl2018%20label%3A%22weak%20check%22)
- **Rests on Claude:** [22 things no script can see](https://github.com/jcl2018/core/issues?q=is%3Aissue%20is%3Aopen%20author%3Ajcl2018%20label%3A%22rests%20on%20Claude%22)
- **Warnings passed:** Work time in one run: 20.3 of 3 hours, 17.3 more; Promises: 70 of 60 promises, 10 more; Planted faults: 812 of 400 faults, 412 more; Time for all checks: 220.7 of 30 seconds, 190.7 more; Time for all planted faults: 41.5 of 30 minutes, 11.5 more
- **Short list:** The tests, 3: merge with Your control, 2, because both say that a fault gets a failing test case before it is fixed

## What went wrong

| What went wrong | Why no test case caught it | What happens to the test cases | Failed before the fix |
| --- | --- | --- | --- |
| Any quoted word of yours counted as a yes, also "no" | The test case tried only a missing answer, never a no | Stricter: it now tries eight ways to say yes and eleven that are no yes | Failed: "a run can finish with a test case gone although Charlie did not say yes" |
| In another repo a test case that got weaker was not listed | Only core itself was tried | New: a made-up repo in which one test case goes and one gets weaker | Failed: "a test case of another repo that went or got weaker does not ask for Charlie's yes" |
| A run of core could be merged before the clean-up, after an abort, or from a branch without a report | The merge was only tried in other repos | New: six made-up branches, of which one may be merged | Failed: "a run of core can be merged at any step" |
| A test case could change after the planted faults were tried, and nobody noticed | The table did not keep which test files it had tried | New: the table keeps a sign of the test files, and a later change is refused | Failed: "nobody notices a test case that changes after the planted faults were tried" |
| A bug that Claude found and fixed could stay out of the report | Only bugs that you find were tested | Stricter: from step 7 on every run lists its bugs or says that there was none | Failed: "a bug that Claude found and fixed can stay out of the report" |
| Four rules on your control still stood in Claude's files, too | The test case looked for other sentences | Stricter: it looks for these sentences as well | Failed: "CLAUDE.md says something of its own about Charlie's control" |
| A limit, or a part on the guardrails, could be written into the wrong file and nobody saw it. Two older test cases had become weaker when the files moved | The planted faults for them were missing | Both look at the old and the new file again, each with a new planted fault | Planted fault: "a limit stands in the file on the loop" and "the guardrails stand in the detailed rules again" show that they fail when they should |
| The first fixes refused honest runs: "approve" was no yes, a fault with other words counted as gone, and a new promise needed two full passes | The new test cases tried only what has to be refused | Stricter: each of them now also tries what has to go through | Failed: "a test case that only has another name asks for Charlie's yes" and "a planted fault of another repo that only has other words counts as gone" |
| The checks emptied the table of what is tested, each time they ran, so two older test cases looked weaker than they are | No test case looked whether a check changes a real file | New: the check that tries the pass now does it in another folder and looks at the table afterwards | Failed: "a check writes into the real table of what is tested" |
| A no inside an answer still counted as a yes, such as "ok, no", and "remove it" was no yes | The test case had none of these answers | Stricter: twelve more answers | Failed: "an answer with a no in it counts as a yes: ok, no" |
| A yes to one of your files also let a second one through, even one you had said no to | Only one changed file was ever tried | New: two changed files, each with an answer of its own | Failed: "a yes to one of Charlie's files counts for another one" |
| Two test cases could be merged, or one emptied, and the list did not show it | Only test cases that were taken out or got weaker were tried | New: one that is merged, and one that is emptied while another takes over its planted faults | Failed: "two test cases that were merged are not listed" |
| When the script had nothing to compare with, it said that nothing was gone, and a line could be taken out of its list by hand | Every made-up run had a proper `main` | New: six states of `main`, and a list that is changed by hand | Failed: "a run can finish although the script had nothing to compare the test cases with" and "a line can be taken out of the table of what is tested by hand" |
| In another repo a deleted test was not seen when no planted fault pointed to it | The made-up repo had a planted fault for each test | New: tests in three languages that are deleted or only moved | Failed: "a test that is deleted in another repo is not found when no planted fault points to it" |
| A yes to "weaker" also counted for "taken out", and any word was enough for "Failed before the fix" | Only empty words were tried | Stricter: the whole line has to match, and words such as "No" and "It was not tested" are refused | Failed: "a bug counts as tested before its fix with these words: No" |
| A rule such as "Claude may delete a test case that catches no break" could be written into Claude's files | The test case looked for fixed sentences | Stricter: it looks for what Claude would do alone, in any of the files | Planted fault: "the rules on tests let Claude delete a test case alone" and "the detailed rules let Claude drop a promise alone" show that it fails when it should |
| One older test case had become weaker without your yes: `CLAUDE.md` could again tell Claude to only note a promise that is not fully kept | Its planted faults were changed along with it, so the comparison saw nothing | It is as strict as before, with two more planted faults | Planted fault: "a new session only notes a promise that can't be fully kept" shows that it fails when it should |
| The script guessed from your words whether an answer was a yes, and each reader found new words that it got wrong, both ways | The test cases listed words, and there are always more | Changed: Claude writes `Yes:` or `No:` next to your words, and the script looks for that mark. The lists of words are gone | Failed: "a report is refused although no test case went, or although Charlie said yes" |
| In another repo a test that is skipped, commented out, or one of two with the same name could go unseen | Only deleted tests were tried | New: six ways to switch a test off, in Python, JavaScript and Go | Planted fault: "a skipped test of another repo goes unseen" |
| Two test cases could be merged into one with a new name, and the list did not show it | Only a merge into one of the two was tried | New: a merge into a third one | Planted fault: "two test cases can be merged into one with a new name" |
| A commit on this computer that GitHub does not have stopped every run, and an old `main` made earlier changes look new | The test cases expected the `main` of this computer to count first | Changed: the `main` on GitHub counts first | Planted fault: "a local main with work of its own counts as the last finished run" |
| A second older test case had become weaker without your yes: `CLAUDE.md` only had to name your file, no longer to say that a session reads it first | Its planted fault was changed along with it, so the comparison saw nothing | Stricter again: the sentence has to stand there, and no other one may say something else, with two more planted faults | Planted fault: "a new session need not read what Charlie controls" |
| A rule in new words, such as "Delete a test case that catches no break; no yes is needed", could still be written into the files for Claude | The test case looked for what Claude "may" do | Stricter: every sentence on taking out a test case or a promise has to name you | Failed: "a rule that lets Claude act alone is not found" |
| Some answers of yours were refused although they are a yes, such as "no problem, take it out" and "not needed any more, remove it" | The test case had no yes that begins with "no" or "not" | Stricter: eight more answers, four of them a yes. Only a bare no is refused | Failed: "an answer that is not written down as a yes counts as one: Yes: "Nope."" |
| A yes to one of your files was refused when the line about it also named another file | Every made-up line named only one file | Stricter: a line that names two | Failed: "a file with Charlie's yes is refused" |
| In another repo a test that only tries the word "skip" counted as switched off, and one that is skipped over several lines or with its whole file did not | Only a skip on one line was tried | Stricter: two tests that still run, and two more ways to switch one off | Planted fault: "a test that tries the word skip counts as switched off" |
| A test file with an accent in its name could change after the planted faults were tried | The accent was only tried for a deleted file | Stricter: the same file, changed | Planted fault: "a test file with an accent in its name can change unseen" |
| The last repair opened two gaps: a written "No" to one of your files could pass when another file was named first, and a deleted test went unseen in a file that is only sometimes skipped | The new cases tried only the honest line and only a file that is always skipped | Stricter: three more lines that are no yes, three more marks on a file, each with a test that still runs and one that is deleted. The rules are simpler now: each file has an entry of its own, and only an answer that is nothing but a no is refused | Failed: "a yes to one of Charlie's files counts for another one" |
| A promise of another repo could get lost when its old list had just moved, or when the report dropped one in other words. In core a promise could get other words without being named to you | The test cases only knew lists with the right columns, and only counted what was gone | Stricter: 41 made-up tables instead of 17, and each new or changed promise of core has to be named in the report | Failed: "a promise of core gets other words, and nobody has to tell Charlie which one" |
| The first test case for the picture of the loop mostly read marks that nobody sees, so the picture could show a wrong step or a wrong arrow | It was written from how the picture is built, not from what you see | Stricter: it reads the words in each box, whose box it is, and where each arrow and its label lead. Whether it looks right is for a reader | Planted fault: "in the picture the arrow of a bug leads to another step" |
| A yes to the picture could also count for the text of the loop | The picture is the first file in the folder that is no text | New: a yes to one of the two is none to the other | Failed: "a yes to the picture of the loop counts for its text, or the other way round" |
| `TESTS.md` still sent Claude to the first file for self-improvement after it had moved | No test case looked at that sentence | New: the sentence has to name the file on the loop | Planted fault: "the tests principle points to the wrong file on self-improvement" |

## Test cases that go or change

| Test case | What it catches today | Why it goes or changes | What catches it afterwards | Charlie |
| --- | --- | --- | --- | --- |
| Only a real promise can be marked as must never break. Taken out: "Charlie marks which promises must never break. All other promises are ordinary." | A mark on something that is no promise | The marks were never used, and they go | Nothing: there are no marks any more. That a session reads `TESTS.md` is still tested, now with the folder `human-doc` | Yes: "yes, and then you plan naother urn after about the loop" |
| A marked promise is tested in full. Taken out: the planted fault "a must-never-break promise has a break that its check missed"; Taken out: the planted fault "a must-never-break promise has an open gap in the table"; Taken out: the planted fault "the bar for a must-never-break promise is lowered in the rules" | A marked promise that is badly tested | The same: the marks go | Nothing for the marks. Every promise keeps its own test cases, and the rest of this test case stays | Yes: "yes, and then you plan naother urn after about the loop" |
| Claude never asks Charlie about a test case, turned around. Taken out: the planted fault "what adopt.py writes into another repo asks Charlie about test cases"; Taken out: the planted fault "the rules ask Charlie about test cases again"; Taken out: the planted fault "the template asks Charlie about test cases again"; Taken out: the planted fault "the page calls a check that catches no break a proposal to Charlie"; Taken out: the planted fault "a report asks Charlie to cut a test case" | Claude asking Charlie to cut a test case | Charlie wants the opposite: to be asked first | The same test case, now failing when a rule lets Claude take one out alone, and the new promise "No test case goes quietly" | Yes: "yes, and then you plan naother urn after about the loop" |
| Only two files are made when a repo adopts core: "A repo on this computer adopts core with one sentence". Changed, as strict as before | Adoption that touches any other file of the repo | The approved promise makes adoption write a second file, the table | The same test case: it now expects exactly these two files | No yes is needed, because it is not weaker. Claude had named only the next one |
| A run in another repo gets no copy of core's files: "One session drives the runs of every repo". Changed | Any folder `human-doc` in another repo | Each repo now has that folder, with its own table | The same test case: only `promises.md` may lie in that folder, and everything else from core is still refused. A new planted fault shows it | Yes: "yes, build the promises table in core" |

## Step 1. Goal

- **Who:** Charlie
- **In short:** your control and getting better each time, in a folder of your own
- **What happened:** Charlie wants the principles put together into a second one, next to the loop: "it's about human controal and self improvement". Promises may be vague. When there is a bug or a missing feature, Claude has to say so, and Charlie may ask to consolidate, remove, update or add test cases. And: "test cases are importatnt and should nver be deleted without noticd or in the back". Charlie: "this is another round in core". Then: "maybe this the first principle. and one folder in root, says human-doc for my stuff, add each principle as one md".
- **Evidence:** Charlie's three messages in the chat of 2026-12-29.
- **What changed:** Nothing.
- **Problems and fixes:** None.
- **Still open:** Nothing.

## Step 2. Promises

- **Who:** Claude
- **In short:** Pass 1: three promises, all in place of older ones | Pass 2: a fourth one, a table of all promises in each repo
- **What happened:** Charlie changed the first draft: the new principle comes first, and each one gets its own file in `human-doc`. Claude read what the repo says today about promises, control and tests, and drafted three promises. On 2026-12-25 Charlie wanted to decide only the promises and not the test cases. The new words change that for test cases that go away or get weaker, so the third promise asks about these and about nothing else. Pass 2: at step 7 Charlie wanted one more thing: "Also it's good to have a promises table Md file in the human doc", and it should come to the other repos "as part of adoption". Claude drafted the fourth promise and named the one old test case that would change for it.
- **Evidence:** The table below. The columns Script and Checker are filled in at steps 5 and 6.
- **What changed:** Nothing.
- **Problems and fixes:** The paused run "Needs your yes" says that only promises need a yes. If the third promise is approved, that run has to be brought in line before it goes on.
- **Still open:** Nothing.

| # | Promise | Script | Checker |
| --- | --- | --- | --- |
| 1 | You want to read or change your principles: A folder `human-doc` at the top of core holds what is yours, with one file for each principle. The first principle is your control. The second is the loop, with self-improvement as a part of it and a picture that shows both. The third is the guardrails, with your numbers and what Claude always asks first. Each file is short enough to read in a few minutes. The first says that you decide what is promised, whether the result is right, and what can't be undone. A promise may stay broad, and the test cases make it exact. The detailed rules for Claude stay in files of their own, and every session reads both. Never: a rule about your control that stands in two places or says two different things, a rule of yours that gets lost on the way, or a file in that folder that changes without your yes | pass | met: the three files and the picture are there, each rule stands once, and no rule got lost when the texts moved |
| 2 | You or Claude find a bug or a missing feature: Claude tells you in plain words what went wrong and why no test case caught it, and proposes what to do with the test cases: add, change, merge or take out. A bug gets a test case that fails before the fix. A missing feature first becomes a promise that you approve. Never: a bug that is fixed without a test case that would catch it again, or one that you never hear about | pass | met: every fault in this run has its test case |
| 3 | A test case would be taken out, merged or made weaker: Claude shows you first what it catches today, why it should go, and what catches that afterwards. It happens only after your yes. A script compares the test cases with the last finished run and lets no run finish with one gone that you were not shown. New and stricter test cases need no yes: you see them at step 7. Never: a test case that is deleted, switched off or made weaker without you knowing | pass | met: with the two gaps that are filed as #184 and that only a reader closes |
| 4 | You want to see what a repo has promised: Every repo has the file `human-doc/promises.md`: one table with all its promises, sorted by topic. In core a script writes it from the list that the tests use. In every other repo the table is the list itself. Adoption creates the file, or moves the list there if the repo already has one. Never: a promise that is missing from the table, a second list with other words, or a change to the table without your yes | pass | met: core has its table, and the checker tried the merge in another repo with right and wrong tables |

## Step 3. Yes

- **Who:** Charlie
- **In short:** Pass 1: yes, and the guardrails are the third principle | Pass 2: yes to the table, and to one old test case that changes for it
- **What happened:** Charlie: "yes, the gaurdail should be the thire principle i forgot it." That is a yes to the three promises and to waiting for a yes before a test case goes or gets weaker. The list of guardrails is not only put into the folder, it is the third principle. Pass 2: "yes, build the promises table in core". That covers the fourth promise and the test case "One session drives the runs of every repo", which from now on allows the file `promises.md` in the folder `human-doc` of another repo and still refuses everything else from core there.
- **Evidence:** Charlie's message in the chat of 2026-12-29.
- **What changed:** Promise 1 names three principles: control, the loop, the guardrails.
- **Problems and fixes:** None.
- **Still open:** Nothing.

## Step 4. Tests fail first

- **Who:** Claude
- **In short:** Pass 1: 3 new test cases, all failing first; 3 old ones shown to you first | Pass 2: 1 new test case for the table, failing first; 2 old ones changed for it
- **What happened:** Claude is writing the test cases. First it showed Charlie the three old ones that go or change: only a real promise can be marked as must never break (goes), a marked promise has every planted fault caught and no open gap (goes), and Claude never asks about a test case (turned around: now it fails when Claude does not ask first). Charlie: 'yes'.
- **Evidence:** Pass 2: 'no script writes the table of all promises', 'in another repo the table of promises is not held to: no table' and 'a repo that adopts core gets no empty table for its promises'. Pass 1: The first run of the new test cases: 'the folder human-doc does not hold one file for each principle: it is missing', 'the report form has no place for what went wrong and why no test case caught it', 'no script compares the test cases with the last finished run'.
- **What changed:** `tests/control.py` is new, and `test.py` runs it.
- **Problems and fixes:** Charlie also wants the loop itself to stop at step 4 for such a yes. That is a run of its own, after this one.
- **Still open:** Nothing.

## Step 5. Build

- **Who:** Claude
- **In short:** Pass 1: built | Pass 2: 9 faults of the checker | Pass 3: its second reading | Pass 4: 8 faults of a new checker | Pass 5: 4 faults, and three sentences that said too much | Pass 6: 4 faults, two of them opened by the repair before | Pass 7: the table of all promises
- **What happened:** Pass 1: Claude built the three files in `human-doc`, the script that compares the test cases, and the two new parts on the page. Pass 2: Claude fixed what the checker found, each with a test case that failed first. Pass 3: the same for what its second reading found. Pass 4: a new checker, who had not seen the work before, found 8 ways past the script and one older test case that had become weaker. Pass 5: another new checker found four faults, two of them answers of yours that were wrongly refused. The texts of `human-doc` no longer promise more than the script does, and say "you" everywhere; Claude fixed them the same way. Pass 6: another fresh reader looked at the last repair and found that it had opened two gaps, and that two answers were still judged wrongly. The rules are simpler now instead of longer. Pass 7: the table of all promises. In core `python test.py promises` writes it. In another repo adoption makes it, and the merge compares it with the promises of the run and with the table before. A fresh reader found ways to lose a promise quietly; they are closed, each with a test case first. The reader looked again and found five smaller ones, two of them opened by the repair; they are closed the same way. One planted fault of an older pass pointed to a line that had moved, so it tested nothing; it points to the right line again.
- **Evidence:** `python test.py`: 70 of 70 promises pass. `python breaks.py`: 811 of 812 planted faults caught. `/build-check`: green, nothing left out
- **Gate:** Would ship
- **What changed:** New: `human-doc/1-your-control.md`, `human-doc/2-the-loop.md`, `tests/control.py`. Moved: `GUARDRAILS.md` to `human-doc/3-guardrails.md`. Changed: `breaks.py`, `test.py`, `run.py`, `page.py`, `machine.py`, `loop/scripts/adopt.py`, `PRINCIPLES.md`, `TESTS.md`, `CLAUDE.md`, `runs/TEMPLATE.md`, `CHANGELOG.md` and two older files of tests.
- **Problems and fixes:** Three older test cases had become weaker by mistake, and the pass over the planted faults showed it: they catch as much as before again. A fourth one was found by the new checker and is restored.
- **Still open:** One question, left open by Charlie on 2026-12-29: how do you control an older test case that gets weaker without a planted fault that shows it? Until then the checker reads the old and the new text, and no script makes sure that it read every one. The full answer (a verdict for each changed test case, enforced by the script) is not built. Look for something easier.

## Step 6. Evidence

- **Who:** Claude, with a checker that has a clean context
- **In short:** nine fresh readings, every fault repaired | 811 of 812 planted faults caught | three small things filed for later
- **What happened:** Four checkers who had not seen the work read it, one of them twice, and the later ones also read the repairs of those before. Each found faults, and each fault got a test case first. `/review` read the whole change against the last finished version. The real run is this report: it went through the new rules itself, with its three test cases that go, its three texts and one picture that wait for your yes and its list of what went wrong. Then two fresh readings of the table of all promises: the first found 12 faults, the second 5 and some small ones, and all are repaired with a test case first. Then this report was written. After your correction a new reader compared the moved texts with the old ones: no rule was lost and no older test case got weaker. The reader found one wrong pointer, a part of the picture that differed from the flowchart, and that the new test cases looked too little at what you see. All of it is repaired. A second new reader read the repairs: "right" and "not right" could change places without a test case seeing it, and this report asked for a yes to three files although four wait. Both are repaired.
- **Evidence:** `python test.py`: 70 of 70. `python breaks.py`: 811 of 812; the one that is missed is an older weak check, that `CLAUDE.md` could number a round in words. `/review`: one note left, that an old list with unusual column headings can count a heading as a line. The verdicts of the checker stand in the table of step 2. The real output is the folder `human-doc`.
- **What changed:** The repairs of passes 2 to 7, listed under step 5 and under "What went wrong".
- **Problems and fixes:** All that was found in the four promises is repaired. Left for later, as open issues: #184, #185 and #186.
- **Still open:** The question at step 5 on a test case that gets weaker quietly. An easier way than the first idea: one line in the report for each older test case that changed, saying the same, stricter or weaker, and why.

## Step 7. Real run

- **Who:** Charlie reads the status printout and the real output, and gives the verdict
- **In short:** "Right yes to both"
- **What happened:** Claude sent the picture and the three texts as files, and asked: "are the three texts and the picture right, and may two promises that say the same be merged in the tidy-up?" On 2026-12-31 Charlie answered: "Right yes to both". Before that Charlie had asked for one correction: see step 8.
- **Evidence:** The page, the three texts and the picture in `human-doc`, and Charlie's message in the chat of 2026-12-31.
- **What changed:** Nothing.
- **Problems and fixes:** None.
- **Still open:** Nothing.

## Step 8. Correction

- **Who:** Charlie says what is wrong; Claude goes back to step 4 or step 2
- **In short:** your correction is built: a picture of the loop, self-improvement in the loop, what Claude always asks first in the guardrails
- **What happened:** Charlie looked at the first file: "So I want to change it. Firstly, the first one should go to the guardrails, and the second one should go into loop. Basically, the loop will mention, because everything happens in the loop, right? So I want you to give me a loop, not just in the flowchart, but in a picture, like what can be seen, and adding a session like self-improvement, pushing the self-improvement logic there." Claude showed the picture and the new words of promise 1, and Charlie said "Yes". The run went back to step 2, and from there through the tests and the build again.
- **Evidence:** The new test cases failed first: "the folder human-doc does not hold one file for each principle, the picture of the loop and the table of all promises" and "the guardrails do not name this as something that can't be undone: money".
- **What changed:** Promise 1 has new words. New: `human-doc/loop.svg`. The part on how the work gets better moved from the first file into the loop, and the list of what can't be undone moved to the top of the guardrails, both with their words.
- **Problems and fixes:** None.
- **Still open:** Nothing.

## Step 9. Clean-up

- **Who:** Charlie approves the cuts at step 7; Claude deletes what he approved, brings this report up to date and commits the run on its branch
- **In short:** nothing is cut; the run is committed on its branch
- **What happened:** No cut was proposed, so nothing is deleted. The one planted fault that is missed stands in #16 already. Merging "The tests, 3" with "Your control, 2" belongs to the run "Tidy up older promises", and Charlie's yes to it is written in the table at the top.
- **Evidence:** `TESTED.md`. `git log` on the branch `run/2026-12-29-control-and-self-improvement`.
- **What changed:** This report.
- **Problems and fixes:** None.
- **Still open:** Nothing.
- **Proposed deletions:** None
- **Breaks caught:** 811 of 812. The one that is missed is the weak check #16.

## Step 10. Ship

- **Who:** Claude, after Charlie's "right" at step 7
- **In short:** `/gstack-ship`: one check failed and is repaired; three faults are planned; version 1.1.0 goes to main
- **What happened:** `/gstack-ship` compared the branch with `main` and ran the test command. A reader with a clean context searched the branch for private things and compared the texts with the scripts. The branch goes out as one commit, because older commits named a private project of Charlie's; the words are out of this report. `python test.py merge` runs every check once more and merges only when all pass; it sets the tag 1.1.0.
- **Evidence:** `python test.py merge` merges only when all 70 promises pass. `python loop/scripts/adopt.py check .` finds nothing private. The pull request below.
- **What changed:** Only this report.
- **Problems and fixes:** The first run of the checks said 69 of 70: two new test cases were in the list and not in the pictures. They came into the report after the last run of the checks, so "70 of 70" was not true for the report that Charlie saw at step 7. Both are drawn now, and that the page can say so is planned (#189). The reader also found that a repo that adopted an older version gets no table when it adopts again (#187), and three places where a text says something else than the scripts (#188).
- **Still open:** Nothing.
- **Pull request:** https://github.com/jcl2018/core/pull/190
