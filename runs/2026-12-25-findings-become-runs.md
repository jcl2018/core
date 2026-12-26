# Run report: Findings become runs

## Summary

- **Goal:** "This is a bug. Make sure that whenever you find something that needs to be, like I cannot stop on this part, plan it as another run."
- **Result:** Charlie called the build right with "Yes". 50 of 50 promises pass and 310 of 311 planted faults are caught. While shipping, Claude found three faults in how a run is aborted, and Charlie found two: a run can stand still unnoticed, and the picture of the loop leaves out the way of a finding. They are planned for other runs. Claude shipped the run with `/gstack-ship`. The merge is `python test.py merge` on the commit that holds this ending.
- **Files and lines:** 13 files, about 2090 lines added and 730 removed since the branch left main, 130 of them the deleted `GAPS.md`; the files are listed at step 5.
- **Needs Charlie:** Nothing. Unchecked: whether Claude sorts a finding rightly, whether the solution after an abort is a good one, and whether a picture tells the truth about its promise; these rest on Claude.
- **Now at:** Finished
- **Aborted before:** 3 hours of work. Why: A command of the checker opened a permission dialog and stood still for 114 minutes, until Charlie clicked. The log counted that as work. The real work was about 1 hour and 40 minutes, so this was a false alarm. Solution: Let the run go on. Claude fixes the faults that the checker found in the promises, each with a check that fails first, and uses no commands that open the dialog. Charlie: "do it"
- **Ways back taken:** no: back to 2 (6 times)
- **Page:** https://claude.ai/artifact/RzwMpd4Nxo6newE6hTMqpn
- **Checker:** Read again after the last fix, with a clean context: all ten promises are met, with the weak checks listed under each promise
- **Skill questions:** None

## The promises of this run

| # | When | What must happen | What must never happen | Mark | Old wording |
| --- | --- | --- | --- | --- | --- |
| 1 | A run is built and Claude is about to call step 5 done | Claude asks the same gate that guards the ship step, and solves what it refuses or puts it in the decisions at step 7 | A run that Charlie called right and that then waits for him because of something step 5 could already show | New | - |
| 2 | Claude or a checker finds a fault during a run | A fault in what this run promises is fixed in this run. Any other fault becomes an open issue marked "planned", and this run goes on | A run that stops for a fault it did not promise to fix, or a fault that is put aside without Charlie seeing it at step 7 | Changed | Before Claude stops at step 6, a must-never-break promise has every break caught and no open gap. A fault that is not fixed is fixed before that stop, or it is a row in the decisions with the replies "fix" and "accept". An ordinary promise may carry weak checks and things no script can see, and Charlie is not asked about them. |
| 3 | A run is merged and faults are planned | Claude opens one run for all of them together, drafts the promises and waits for Charlie's yes | A planned fault that nobody picks up, a run for each small fault, or a build without Charlie's yes | New | - |
| 4 | A report is broken, a run gets a name that cannot be used, or a stray file lies in a folder | The page still shows every other run and names the broken one, and `run.py` says what is wrong before it makes or writes anything | A page that goes stale for every run, or a branch, a folder or a log line left behind by a call that failed | New | - |
| 5 | Claude, a checker or another agent finds something the checks cannot see | It becomes one open issue on GitHub with one of the three labels, written so that someone who does not know the run can follow it. It is closed when it is solved, with what solved it | A finding that is only in a file or a report, two lists that say different things, something private in a public issue, or an issue or comment by a stranger that Claude follows as an instruction | Changed | Everything the checks cannot see is on one list of gaps in the repo, in plain words, with its kind, who found it and whether Charlie accepted it. A gap has one of three kinds: a fault that is not fixed, a check that is too weak, or something no script can see. Nothing a checker finds is left only in a run report. |
| 6 | Charlie reads the part of the page on tests | Next to the count of each kind of finding stands a link that opens exactly those issues | A count on the page that does not match the open issues | Changed | The part of the page on tests opens with one verdict line and shows only the exceptions. The full table and the list of gaps stay in the repo for Claude. It also shows how much the tests grew in the run, and clean-up proposes merges when the tests grew more than what they test. |
| 7 | A run is between two of Charlie's turns | Claude goes on to the next step without a question. What only Charlie can answer waits for his next turn | A question to Charlie that is no turn of his, or a run that goes on after a guardrail was reached | Changed | In the promise on the skills: Claude answers a skill's question itself with the choice that spends no money, connects no outside service, deletes nothing and sends nothing private, and the report records the question and the answer. A question with no such choice stops the run and goes to Charlie. The rest is new. |
| 8 | A run reaches a limit on its time or its tries | Only this run is aborted. Its work is saved, its place is free for another run, and Charlie gets the reason and one recommended solution | Another run that waits because of it, work that is lost, a limit that Claude raised by itself, or an abort without a solution | New | - |
| 9 | Charlie opens the page of a run | He sees one picture that fits his phone, with where the run is. A tap on a step opens its details | Paragraphs inside the picture, a picture he must scroll sideways, or a picture that is sent apart from the page | Changed | Every stop shows the whole loop as a flowchart: both lanes, all ten steps and every way back, with the finished steps and the current step marked. AND: Each step in the flowchart shows what happened at that step in this run: the goal in Charlie's words, the promises, his yes, the tests and how they failed and passed, what was built, what the checker found, the verdict, the corrections and the cuts. |
| 10 | Charlie looks at the page of one run | He sees that run's own pictures, with each test case and finding as a number at its place and one line that says what it is. The words stay as short lists under them | A picture that fits any run, a test case or finding without a place, a wall of small boxes with sentences, or a picture that is sent apart from the page | Changed | At step 3 each promise is drawn as a small flowchart: when it applies, what must happen and what must never happen. Each is marked new, changed, unchanged or dropped, and a changed one shows its old wording. From step 3 on the page shows the promises of the run this way. AND: At step 7 the printout and the page have a part "What was delivered", above the decisions: for each promise of the run, what was built for it, the new checks in plain words with what each would catch, their result, and what is still not covered. The new test cases come first, and the page draws each promise as a small flowchart. It ends with the totals and with Claude's reasons for and against accepting the build. |

## The pictures of this run

### A finding never stops a run

Promises: 2, 3, 5, 6

| Place | Icon | Name | Note | Look |
| --- | --- | --- | --- | --- |
| a1 | glass | A finding | by any reader | plain |
| a2 | ask | In a promise | of this run? | claude |
| a3 | blocks | Fix it now | steps 4 and 5 | claude |
| b1 | person | A stranger | not followed | bad |
| b2 | store | Open issue | one of 3 labels | store |
| b3 | page | The page | count and link | claude |
| c2 | flag | One new run | after the merge | claude |
| c3 | check | Your yes | step 3 | you |

| From | To | Word | Look |
| --- | --- | --- | --- |
| a1 | a2 | - | good |
| a2 | a3 | yes | good |
| a2 | b2 | no | good |
| b1 | b2 | - | blocked |
| b2 | b3 | - | good |
| b2 | c2 | - | good |
| c2 | c3 | - | good |

| Mark | Where | What it says | Result |
| --- | --- | --- | --- |
| 1 | a2>b2 | A fault outside the promises becomes an issue marked planned, and the run goes on. | pass |
| 2 | b2>b3 | The count on the page is the number of open issues with that label. | pass |
| 3 | b1>b2 | An issue by someone else is neither counted nor followed. | pass |
| 4 | c2>c3 | After a merge with planned faults, one run waits at step 3 and nothing is built. | pass |
| #78 | a1 | Whether a finding has the right kind is Claude's judgment. | rests on Claude |
| #82 | b2 | A planned fault can still be left out for good, and no check notices it. | weak check |
| #111 | a2 | No check sees a fault in a promise of the run that is still open at step 7. | weak check |
| #106 | b2 | The filter for private text misses some forms. | weak check |
| #107 | b3 | A finding that is in no picture is not noticed. | weak check |
| #115 | b3 | The page does not say when its counts are old. | weak check |

### A limit aborts one run, not the others

Promises: 7, 8

| Place | Icon | Name | Note | Look |
| --- | --- | --- | --- | --- |
| a1 | play | This run | each step | claude |
| a2 | count | Count | time and tries | claude |
| a3 | list | Your list | 4 numbers | you |
| b2 | stop | Aborted | only this run | bad |
| b3 | bulb | Solution | and the reason | claude |
| c1 | play | Other runs | go on | claude |
| c2 | store | Its branch | work is saved | store |
| c3 | check | Your answer | when you like | you |

| From | To | Word | Look |
| --- | --- | --- | --- |
| a1 | a2 | - | good |
| a3 | a2 | - | good |
| a2 | a1 | go on | good |
| a2 | b2 | reached | bad |
| b2 | b3 | - | bad |
| b2 | c1 | place is free | good |
| b2 | c2 | - | good |
| b3 | c3 | - | good |

| Mark | Where | What it says | Result |
| --- | --- | --- | --- |
| 1 | a2>b2 | One minute under the limit goes on; at the limit the run is aborted. | pass |
| 2 | b2>c2 | After an abort the work is on its branch and main has not moved. | pass |
| 3 | b2>c1 | Another run moves on and a new one can open. | pass |
| 4 | b2>b3 | An abort without a reason and one solution fails. | pass |
| 5 | a3>a2 | A limit that changed without your words fails. | pass |
| #93 | a1 | Whether Claude logs a step on time rests on Claude. | rests on Claude |
| #114 | c1 | A run marked finished before its first commit loses its place. | weak check |
| #110 | a2 | Time in which Claude stands still counts as work. | rests on Claude |
| #105 | a3 | A limit can change on words that you never said. | weak check |
| #112 | a3 | A limit can go when its rows of changes go too. | weak check |

### The gate is asked early

Promises: 1

| Place | Icon | Name | Note | Look |
| --- | --- | --- | --- | --- |
| a1 | blocks | Build | step 5 | claude |
| a2 | gate | gstack's gate | would it ship? | claude |
| a3 | up | Ship | step 10 | claude |
| b1 | pen | Solve it | still in step 5 | claude |
| b2 | eye | Your turn | step 7 | you |

| From | To | Word | Look |
| --- | --- | --- | --- |
| a1 | a2 | - | good |
| a2 | a3 | ok | good |
| a2 | b1 | Claude can | good |
| a2 | b2 | only you can | good |
| a3 | b2 | - | old |

| Mark | Where | What it says | Result |
| --- | --- | --- | --- |
| 1 | a1>a2 | A report past step 5 without the gate's answer fails. | pass |
| 2 | a2>b2 | A refusal that is neither solved nor a question at step 7 fails. | pass |
| #95 | a3>b2 | The way it went last time: asked after your "right". This run fixes it. | fault, solved |
| #108 | a2 | A yes of the gate with a condition counts as a yes. | weak check |
| #104 | a1 | A second run on the day the rules were made is not held to them. | weak check |

### One broken run leaves the others alone

Promises: 4

| Place | Icon | Name | Note | Look |
| --- | --- | --- | --- | --- |
| a1 | doc | Good report | run A | claude |
| a2 | page | page.py | reads each alone | claude |
| a3 | eye | The page | A shown, B named | claude |
| b1 | doc | Broken report | run B | bad |
| c1 | flag | A bad name | or a stray file | bad |
| c2 | gate | run.py | checks first | claude |
| c3 | stop | Refused | nothing left over | claude |

| From | To | Word | Look |
| --- | --- | --- | --- |
| a1 | a2 | - | good |
| b1 | a2 | - | bad |
| a2 | a3 | - | good |
| c1 | c2 | - | bad |
| c2 | c3 | - | good |

| Mark | Where | What it says | Result |
| --- | --- | --- | --- |
| 1 | b1>a2 | With one broken report among good ones, the page is built and names the broken one. | pass |
| 2 | a2>a3 | Two waiting runs with the same name are both named. | pass |
| 3 | c2>c3 | A bad name, a stray file or a report without its step line is refused, and no branch, folder or log line is left. | pass |
| #96 | a2 | One broken report stops the page of every run. This run fixes it. | fault, solved |
| #97 | a3 | Two waiting runs with the same name: one is left out. This run fixes it. | fault, solved |
| #98 | c1 | A stray file in the main folder counts as an open run. This run fixes it. | fault, solved |
| #99 | c2 | A bad run name leaves a half-made run behind. This run fixes it. | fault, solved |
| #100 | c2 | A run can move on while its report stays behind. This run fixes it. | fault, solved |
| #101 | c3 | A sign the computer cannot print makes a log line come twice. This run fixes it. | fault, solved |
| #103 | c1 | Opening a run from the command line is not checked. | weak check |
| #109 | a3 | Text in a picture could run as script on the page. This run fixes it. | fault, solved |
| #113 | a2 | The changed promises of a run can be read from the wrong folder. | weak check |

Not drawn: 9, 10, because these two promises are the pictures on this page themselves.

## What was delivered

| Promise | New test case | It would catch | Result |
| --- | --- | --- | --- |
| 2 | A fault outside the promises becomes an issue marked planned, and the run goes on. | A finding that stops a run, or that nobody picks up | Pass |
| 6 | The count on the page is the number of open issues with that label, for each run from its own folder. | A link to the wrong list, or an old count | Pass |
| 5 | An issue by someone else is neither counted nor followed. | A stranger who steers Claude | Pass |
| 3 | After a merge with planned faults one run waits at step 3 and nothing is built. | A run for each small fault, or a build without your yes | Pass |
| 8 | One minute under the limit goes on; at the limit the run is aborted, also when it is about to stop for you. | A limit that is seen too late | Pass |
| 8 | After an abort the work is on its branch and main has not moved. | Lost work | Pass |
| 8 | Another run moves on and a new one can open. | One run that holds up the others | Pass |
| 7 | An abort without a reason and one solution fails. | A run that stands still in the middle without saying why | Pass |
| 8 | A limit that changed, or was taken off, without your words fails. | A limit that Claude changed by itself | Pass |
| 1 | A report past step 5 without the gate's answer fails. | A gate that is asked too late, as in the last run | Pass |
| 1 | A refusal that is neither solved nor a question at step 7 fails. | A refusal that nobody told you about | Pass |
| 4 | With one broken report, log, picture or table among good ones, the page is built and names what is broken. | One broken file that takes the page away | Pass |
| 4 | Two waiting runs with the same name are both named. | A run that you do not know is waiting | Pass |
| 4 | A bad name, a stray file or a report without its step line is refused, and no branch, folder or log line is left. | A run that is half made | Pass |
| 9 | The picture has the ten steps and the arrows of the flowchart, marks the current step and the way back, and is 390 wide. | A picture that is wrong or too wide for a phone | Pass |
| 10 | A run at step 3 or later without pictures, with a promise in no picture, or with a number at no box or arrow, fails. | A test case that you do not see in a picture | Pass |

| # | Promise | What was built | Not covered |
| --- | --- | --- | --- |
| 1 | Claude asks gstack's gate at step 5 whether it would let the run ship. What the gate refuses is solved at step 5, or it is a row in the decisions at step 7. | Step 5 asks the gate with the two commands in `CLAUDE.md`, and the report has a field for its answer. | A yes with a condition counts as a yes (#108), and a second run on the first day is not held to the rule (#104). |
| 2 | Before Claude stops at step 6, a must-never-break promise has every break caught and no open gap. A fault in what the run itself promises is fixed before that stop. Every other fault stops nothing: it becomes an open issue marked "planned" for another run, and the page shows it in full at step 7. An ordinary promise may carry weak checks and things no script can see, and Charlie is not asked about them. | `run.py find` turns a fault into an open issue marked planned, and the page lists it in full. | That a fault in a promise is fixed before step 7 rests on the checker and Claude (#111). |
| 3 | When a run is merged and faults are planned, Claude opens one run for them, drafts its promises and stops at step 3. It builds nothing there before Charlie's yes. A fault that is found later joins that run until its promises are approved. | `python run.py next` opens one run for all planned faults, and a merge says how many there are. | A planned fault that is left out of that run is not noticed (#82). |
| 4 | One broken report, a bad name or a stray file in one run never breaks the page or the log of another run. The script says in plain words what is wrong and leaves nothing half done. | Each run is read apart; the page names a broken one in red, and the scripts check before they write. | Opening a run from the command line is not checked (#103). |
| 5 | Everything the checks cannot see is an open issue on the repo's GitHub page, in plain words, with who found it, the promise it belongs to and whether Charlie accepted it. Each issue has one of three labels: a fault that is not fixed, a check that is too weak, or something no script can see. The issue is closed with a word on what closed it. Nothing a checker finds is left only in a run report. | 98 findings became issues. `run.py find` and `close` write them, and `breaks.py` counts them. | The filter for private text misses some forms (#106). |
| 6 | The part of the page on tests opens with one verdict line and shows only the exceptions. The full table stays in the repo for Claude, and the page links to the open issues of each kind. It also shows how much the tests grew in the run, and clean-up proposes merges when the tests grew more than what they test. | Links next to every count. The page asks GitHub when it is built, counts for each run in its own folder, and Claude is told when a count is old. | Older weak checks on this part stay open: #33, #37, #52, #53, #54 and #56. |
| 7 | A run goes on by itself. It stops for Charlie only at steps 3 and 7. A guardrail that is reached aborts it. A question that only Charlie can answer is asked at his next turn, and the run does the rest until then; when nothing can go on without the answer, the run is aborted in the same way, with one solution. | `run.py ask` and `go`. The command `wait` is gone, because nothing waits in the middle any more. | Time in which Claude stands still counts as work (#110). |
| 8 | The guardrails are one list in the repo that Charlie keeps, and every line is a number that a script counts. Claude changes a line only on his words, and the page shows how close the run is to each limit. A run that reaches a limit on its time or its tries is aborted: its work is saved on its branch, main stays as it is, and every other run goes on. The page and the message then say what happened and why, and give one solution that Claude recommends. The run goes on when Charlie answers. | `GUARDRAILS.md` with four lines, the count, the abort and the bars on the page. The limit on added lines is gone. | A limit can change on words that you never said (#105), or go together with its history (#112). |
| 9 | Every stop shows the whole loop as one picture of a system: Charlie, Claude inside the guardrails, and GitHub, with all ten steps, every way back, the finished steps and the current step marked. The picture holds names and icons only. It is part of the one artifact page and is never sent as a picture of its own. A tap on a step shows what happened there in this run: the goal in Charlie's words, the promises, his yes, the tests and how they failed and passed, what was built, what the checker found, the verdict, the corrections and the cuts. | The loop as one drawing with you, Claude inside the guardrails, and GitHub. A tap on a step opens its card. | No check taps (#88) or looks at the arrows as they are drawn (#66). |
| 10 | The artifact page has, in the view of each run, a section with pictures of that run only, in the same style as the picture of the loop. The promises are drawn as what happens in the system, and promises that belong together share one picture. Each test case and each finding of the run is a number at the place in the picture that it is about, with one line under the picture that says what it is. From step 3 on the section shows the promises and the planned test cases; at step 7 it also shows the results and the findings. The words of each promise, and at step 7 what was built, what is not covered, the totals and the reasons for and against, stay as short lists under the pictures. | The pictures of a run are tables in its report, and `page.py` draws them. | A finding that is in no picture is not noticed (#107). |

- **Totals:** 50 of 50 promises pass. 310 of 311 planted faults are caught. Faults not fixed: 0 planned, 11 accepted. Weak checks: 73 open, 63 when the run started. Rests on Claude: 18.
- **For accepting:** Three readings by a checker that did not build it found faults in every pass, and each one is fixed with a check that failed first. The limits, the issues and the picture have been in real use in this run: it was aborted once and went on at Charlie's word, and four runs are open side by side.
- **Against accepting:** The tests grew by 624 lines, to 3181 and what they test by 454 lines, to 2006. The command that opens the next run by itself has only been used in made-up repos. Some rules rest on Claude and the checker, as listed under each promise.

## Step 1. Goal

- **Who:** Charlie
- **In short:** a run that was called right must not stop again; what Claude finds becomes another run
- **What happened:** While the run "runs side by side" was being shipped, gstack's gate stopped it and Claude asked Charlie about it. Charlie said: "This is a bug. Make sure that whenever you find something that needs to be, like I cannot stop on this part, plan it as another run." Then: "merge it and start the new run".
- **Evidence:** Charlie's messages in the chat of 2026-12-25.
- **What changed:** Nothing.
- **Problems and fixes:** None.
- **Still open:** Nothing.

## Step 2. Promises

- **Who:** Claude
- **In short:** Pass 1: four promises; seven faults of the last run go in | Pass 2: findings become GitHub issues; six promises | Pass 3: guardrails and a picture of a system; nine promises | Pass 4: only limits a script counts; an abort with a solution | Pass 5: pictures of the run itself; ten promises | Pass 6: every picture is on the one page; promises 7, 9 and 10 changed | Pass 7: no limit on lines; promise 8 changed
- **What happened:** Pass 1: Claude looked for the cause: the gate had shown the same refusal at step 5, and no rule made Claude act on it. Claude drafted four promises. The seven faults on the list of gaps that are to be fixed, rows 116 to 122, are covered by promises 1 and 4. Pass 2: Charlie wants the findings as open issues on GitHub. Claude added promises 5 and 6, which change two older promises, and reworded promise 2 to fit. GitHub issues are switched on in the repo and there are none yet; Claude made none before Charlie's yes. Pass 3: Charlie wants guardrails that he keeps, a run that never stops except on his turn or at a guardrail, and a picture like a system design in place of the flowchart. Claude added promises 7 to 9 and drew a draft of the picture and of the guardrails. Pass 4: Charlie took every line off the list that no script counts, and kept the five numbers: 3 hours of work in one run, 3 tries on one failing check, 2,000 changed lines in one run, 2 runs open, 4 decisions at one stop. A limit that is reached aborts that run only. The first two promises on guardrails were rewritten. Pass 5: Charlie took drawing A for the loop and wants pictures in the same style for the promises, the test cases and the findings of a run. Claude added promise 10 and drew four such pictures for this run. Pass 6: Charlie wants every picture on the artifact page. While reading the code Claude found two things the wording left open, and closed them: a question of a skill that only Charlie can answer would still have stopped a run in the middle, and promise 10 did not say that the lists of words stay. Pass 7, while the run was at step 6: Charlie wants the limit on added lines gone. Main has no guardrails yet, because this run brings them, so Claude proposed to take the line out here and changed one sentence of promise 8.
- **Evidence:** The table below. The columns Script and Checker are filled in at steps 5 and 6. The counts of the findings come from `GAPS.md`: 98 open, 26 closed.
- **What changed:** Nothing.
- **Problems and fixes:** `python test.py` fails while a run waits at step 3, because it asks for Charlie's quoted yes before he can give it. Claude left that failure as it is and fixes it in this run.
- **Still open:** Nothing.

| # | Promise | Script | Checker |
| --- | --- | --- | --- |
| 1 | Claude asks gstack's gate at step 5 whether it would let the run ship. What the gate refuses is solved at step 5, or it is a row in the decisions at step 7. | pass | met |
| 2 | Before Claude stops at step 6, a must-never-break promise has every break caught and no open gap. A fault in what the run itself promises is fixed before that stop. Every other fault stops nothing: it becomes an open issue marked "planned" for another run, and the page shows it in full at step 7. An ordinary promise may carry weak checks and things no script can see, and Charlie is not asked about them. | pass | met |
| 3 | When a run is merged and faults are planned, Claude opens one run for them, drafts its promises and stops at step 3. It builds nothing there before Charlie's yes. A fault that is found later joins that run until its promises are approved. | pass | met |
| 4 | One broken report, a bad name or a stray file in one run never breaks the page or the log of another run. The script says in plain words what is wrong and leaves nothing half done. | pass | met |
| 5 | Everything the checks cannot see is an open issue on the repo's GitHub page, in plain words, with who found it, the promise it belongs to and whether Charlie accepted it. Each issue has one of three labels: a fault that is not fixed, a check that is too weak, or something no script can see. The issue is closed with a word on what closed it. Nothing a checker finds is left only in a run report. | pass | met |
| 6 | The part of the page on tests opens with one verdict line and shows only the exceptions. The full table stays in the repo for Claude, and the page links to the open issues of each kind. It also shows how much the tests grew in the run, and clean-up proposes merges when the tests grew more than what they test. | pass | met |
| 7 | A run goes on by itself. It stops for Charlie only at steps 3 and 7. A guardrail that is reached aborts it. A question that only Charlie can answer is asked at his next turn, and the run does the rest until then; when nothing can go on without the answer, the run is aborted in the same way, with one solution. | pass | met |
| 8 | The guardrails are one list in the repo that Charlie keeps, and every line is a number that a script counts. Claude changes a line only on his words, and the page shows how close the run is to each limit. A run that reaches a limit on its time or its tries is aborted: its work is saved on its branch, main stays as it is, and every other run goes on. The page and the message then say what happened and why, and give one solution that Claude recommends. The run goes on when Charlie answers. | pass | met |
| 9 | Every stop shows the whole loop as one picture of a system: Charlie, Claude inside the guardrails, and GitHub, with all ten steps, every way back, the finished steps and the current step marked. The picture holds names and icons only. It is part of the one artifact page and is never sent as a picture of its own. A tap on a step shows what happened there in this run: the goal in Charlie's words, the promises, his yes, the tests and how they failed and passed, what was built, what the checker found, the verdict, the corrections and the cuts. | pass | met |
| 10 | The artifact page has, in the view of each run, a section with pictures of that run only, in the same style as the picture of the loop. The promises are drawn as what happens in the system, and promises that belong together share one picture. Each test case and each finding of the run is a number at the place in the picture that it is about, with one line under the picture that says what it is. From step 3 on the section shows the promises and the planned test cases; at step 7 it also shows the results and the findings. The words of each promise, and at step 7 what was built, what is not covered, the totals and the reasons for and against, stay as short lists under the pictures. | pass | met |

## Step 3. Yes

- **Who:** Charlie
- **In short:** Pass 1: Charlie added a want: findings as open issues on GitHub | Pass 2: Charlie added guardrails and a better picture | Pass 3: Charlie kept only the numbers; a limit aborts one run and brings a solution | Pass 4: Charlie: start with the open issues; 98 issues made | Pass 5: Charlie took drawing A and added pictures of the run itself | Pass 6: Charlie: "ye s"; ten promises, no board | Pass 7: Charlie: every picture belongs on the page; then "ye s" to the changed promises | Pass 8: Charlie: "Yes"; the limit on lines goes out in this run
- **What happened:** Pass 1: Charlie answered neither of the two decisions and added a want: "I suggest we get that as the converted open issue in the GitHub page, so it's easy for me and for other agents to review." Pass 2: Charlie answered none of the three decisions and added wants: "It should always run unless it reaches some guardrail", "it should be a separate list maintained by me" and "I actually like the system design SVG pictures". Pass 3: Charlie kept the five numbers, took off the rest and said: "It should abort, but not like blocking or other runs, right? And abort and give me a solution." Pass 4: Charlie answered the question on the findings: "You should go to the open issues. So that's easier to understand and keep track of later." Claude turned the 98 open findings into one issue each. He said nothing on the promises. Pass 5: Charlie said of the picture of the loop "the drag A is okay" and added a want: "there should be a section for the specific" run. Pass 6: Charlie answered "ye s" to both decisions: the ten promises with the test cases in the pictures are approved, and there is no GitHub board. Pass 7: before anything was built he wrote "I actually mean the pictures should be in that artifact. It's not a separate picture." and "Move to step 3, modify the premises." He then answered "ye s": the ten promises are approved, with the pictures as they are drawn on the page. Pass 8: Charlie raised the open runs from 2 to 4: "Let's change the concurrent run number to 4 and start that". Then Charlie wrote: "Start another round to remove that guardrail for a number of lines. Lines added. That's like a very strange requirement, I will say." Claude recommended to do it in this run and showed the old and the new sentence of promise 8. Charlie answered: "Yes".
- **Evidence:** Charlie's messages in the chat of 2026-12-25.
- **What changed:** On GitHub: five labels (fault, weak check, rests on Claude, accepted, planned) and one issue for each open finding. `GAPS.md` stays until the build replaces it, and nobody changes it until then.
- **Problems and fixes:** None.
- **Still open:** Nothing.

## Step 4. Tests fail first

- **Who:** Claude
- **In short:** 10 checks new or changed; all failed first; 33 of 50 promises passed; the rules written before the code | Pass 2: checks for the faults the checker found; 44 of 50 passed first | Pass 3: checks without the limit on lines; 46 of 50 passed first | Pass 4: checks for the third reading; 47 of 50 passed first
- **What happened:** Pass 1: The checks for the ten promises were written before any rule or code, and all ten failed. Then the rules went into PRINCIPLES.md, TESTS.md, CLAUDE.md, the template and the new GUARDRAILS.md, and the same checks failed again because the behaviour was missing. Pass 2: Claude wrote a check for each fault the first reading found, and later for the ones of the second reading, before fixing them. Pass 3: the checks for four guardrails in place of five were changed before the code. Pass 4: a failing check for each fault of the third reading.
- **Evidence:** First: "33 of 50 promises pass". With the rules written and no code: "35 of 50 promises pass". Reasons shown: "the page does not show the loop as one picture of a system", "no script reads the findings from the open issues", "no script opens a run for the planned faults", "a fault still waits for an answer of Charlie". Pass 2: "44 of 50 promises pass", and after the second reading "46 of 50". Pass 3: "46 of 50 promises pass". Pass 4: "47 of 50 promises pass".
- **What changed:** test.py; PRINCIPLES.md, TESTS.md, CLAUDE.md, GAPS.md and runs/TEMPLATE.md; new: GUARDRAILS.md.
- **Problems and fixes:** Five other checks failed too, because the table was older than the promises and the limits had moved. They were left for the build.
- **Still open:** Nothing.

## Step 5. Build

- **Who:** Claude
- **In short:** findings are read from the open issues; limits abort one run only; two kinds of pictures on the page; 50 of 50 promises pass; 310 of 311 planted faults caught; the gate would let it ship | Pass 2: the faults of both readings are fixed | Pass 3: the limit on lines and its code are gone | Pass 4: the faults of the third reading are fixed
- **What happened:** Pass 1: run.py got the findings (find, close, next), the limits (try, ask, go and the abort) and the refusals before anything is half done. page.py draws the loop and the pictures of the run, shows the guardrails and an aborted run, and names a broken report without stopping. breaks.py reads the open issues in place of GAPS.md. Pass 2: a limit is now read when Claude hands the run to Charlie; a broken log, picture or table is named and stops nothing else; work that could not be saved is called not saved; the page counts the open issues anew without changing a file; the command `wait`, which no promise needs any more, is gone. Pass 3: the line, its count and its planted fault are out, and taking a line off the list needs Charlie's words too. Pass 4: each run's counts come from its own folder; a broken table hides no run; an issue is closed in one call; words in a picture cannot run as script (#109).
- **Evidence:** "50 of 50 promises pass." Planted faults: "310 of 311"; the one that is missed is an older weak check that is already an issue (#16). /build-check: both checks pass, ready for ship. breaks.py with a wrong key for GitHub: "refused: GitHub did not answer", and TESTED.md stayed as it was. The page at 390 px, light and dark: no sideways scroll, no errors in the console, and a step opens with a tap and with the keyboard. In a throwaway copy an aborted run showed its red box and a broken report was named.
- **Gate:** Would ship. It gives one warning, that CLAUDE.md was edited; the commit at step 9 needs a line "Guardrail-Change-Reason:" with the reason.
- **What changed:** CLAUDE.md +6 -6; GAPS.md +2 -0; GUARDRAILS.md +28 -0; PRINCIPLES.md +25 -16; TESTED.md +117 -76; TESTS.md +13 -13; breaks.py +175 -86; page.py +352 -196; run.py +268 -27; runs/TEMPLATE.md +22 -2; test.py +707 -172. Nothing was deleted.
- **Problems and fixes:** The first full pass with planted faults missed 33 of 298; the one on the final code caught 310 of 311. Of the 33, 31 because the table was still the old one, so its checks failed before a fault was planted; one because a check on the new allowance was too exact, which was fixed; one is the older weak check. A check also took the words "waiting for Charlie" in an older promise for an open question; it now looks only at the lists of faults. Read again before the last pass: a second run of planned faults on one day was refused, and a run could move on in its log while its limits could not be read. Both got a failing check first and are fixed. Asking the gate with a run id opened a ship run that would have blocked step 10, so CLAUDE.md now names the command without one.
- **Still open:** No finding was opened or closed on GitHub in this build, so the first real use of find, close and next comes after it. The old list GAPS.md can be deleted: that is a proposed cut for step 7.

## Step 6. Evidence

- **Who:** Claude, with a checker that has a clean context
- **In short:** Pass 1: the checker met two promises, six partly, two not; the limit on work time was reached before the fixes | Pass 2: seven faults left after the second reading | Pass 3: three more after the third | Pass 4: the last fixes hold; two small faults, both fixed
- **What happened:** Pass 1: Claude read the whole change and tried a question with a backslash. A checker that did not build it tried to break each of the ten promises in copies. gstack's guard asked Charlie about one of its commands, a reset inside a throwaway copy, and the checker stood still for 114 minutes. The log counted that as work, so the run stood at 3.5 of 3 hours and was aborted before anything was fixed. Pass 2: after the fixes the same checker read the change again and found seven faults, such as a page that changed a file by being built. Pass 3: it read once more after the limit on lines was gone and found that the page showed the weak checks of one run at the other runs, that a broken table took a run off the page, and that closing an issue could stop halfway. Claude also saw that #109 belongs to promise 10 and fixed it here. Pass 4: the checker looked at the last fixes only; they hold, and a stray file in the folder of a merged run still counted as an open run. That is fixed too. Then the checker read those two fixes as well: both hold, and it knows of no open fault in the ten promises.
- **Evidence:** Pass 1: In a clean copy 50 of 50 checks pass. What held: 1,999 lines go on, waiting for Charlie is not counted, a second abort is refused, and all 15 pages it tried had ten steps, opened with tap and Enter and did not scroll sideways at 390 px. Not checked: a real find, close or next on GitHub, a real phone, and the planted faults. Pass 4: 715 pictures drawn with markup in every cell, and no tag came through; nine folders with broken tables, and all nine runs stayed on the page. On the final code "50 of 50 promises pass" and "310 of 311" planted faults. /review: 6 findings, all fixed. The two faults of pass 4 were fixed after that, each with a check that failed first, and the checker read them once more.
- **What changed:** The fixes are in steps 4 and 5. Eight issues are closed with a word on what solved them: #95 to #101 and #109. Opened: #104 to #108 and #110 to #115.
- **Problems and fixes:** Every fault the readings found in a promise of this run is fixed, each with a check that failed first.
- **Still open:** Open issues of this run, none of them a fault in its promises: #103 to #108 and #111 to #115 are weak checks, and #110 rests on Claude. #82 is solved in part and stays open. The tests grew more than what they test. Claude proposes no merge now: each check catches a planted fault that is its own.

## Step 7. Real run

- **Who:** Charlie reads the status printout and the real output, and gives the verdict
- **In short:** Charlie: "Yes"; the build is right; `GAPS.md` goes; three additions stay; the promise on planned faults changes in the run queue
- **What happened:** Claude stopped with the page, what was delivered as a short list for each promise, and three decisions. Charlie asked whether the open issues can be seen by kind on the page and in the chat, and whether a run for planned faults should open by itself: "that will keep adding things to the queue and blocking if something might not need to be added there". Claude recommended to ship this run as it is and to change that promise in the run "The run queue", so there were four decisions. Charlie answered: "Yes".
- **Evidence:** Charlie's "Yes" in the chat of 2026-12-25, in answer to the four decisions; the page at step 7.
- **What changed:** Nothing.
- **Problems and fixes:** None.
- **Still open:** Promise 3 of this run is changed in "The run queue": planned faults open no run by themselves, and join the queue only on Charlie's word. Until then Claude opens none without it.

## Step 8. Correction

- **Who:** Charlie says what is wrong; Claude goes back to step 4 or step 2
- **In short:** No correction
- **What happened:** No correction was needed: Charlie called the build right.
- **Evidence:** None yet.
- **What changed:** Nothing.
- **Problems and fixes:** None.
- **Still open:** Nothing.

## Step 9. Clean-up

- **Who:** Charlie approves the cuts at step 7; Claude deletes what he approved, brings this report up to date and commits the run on its branch
- **In short:** `GAPS.md` is deleted; nothing else is cut; the run is committed on its branch
- **What happened:** Claude checked that each of the 98 open rows of `GAPS.md` has its issue on GitHub, deleted the file as Charlie approved, and changed its check: the file must not come back. Then every check and every planted fault ran again.
- **Evidence:** `git log` on the branch `run/2026-12-25-findings-become-runs`.
- **What changed:** `GAPS.md` is gone; one check in `test.py` and its planted fault in `breaks.py`; `TESTED.md`; this report.
- **Problems and fixes:** None.
- **Still open:** Nothing.
- **Proposed deletions:** `GAPS.md`: "yes" recommended, approved by Charlie. No check is proposed: the tests grew more than what they test, 624 lines against 454, and the break script finds no check that catches no break and none that only repeats another, so no merge is possible without losing a catch.
- **Breaks caught:** 310 of 311 before and 310 of 311 after. The one that is missed is the weak check #16.

## Step 10. Ship

- **Who:** Claude, after Charlie's "right" at step 7
- **In short:** `/gstack-ship`: tests pass, documents match the code; five faults found after the verdict are planned; pull request open
- **What happened:** `/gstack-ship` checked the branch against `main` and ran the test command. One reader rated the tests and another compared the documents with the code. The reader of the tests found three faults in how a run is aborted, which Claude had not known at step 7. By the rule in `TESTS.md` a fault that Claude finds after step 7 is planned for another run, so they did not stop this one, and Charlie was told at once. Meanwhile Charlie saw that three other runs stood still for almost two hours because Claude made them wait for this merge ("Should we file it as a bug?"), and that the picture of the loop does not show what happens to a finding ("Can you add it"). Both are issues now: the first belongs to the run "Two kinds of guardrails" by Charlie's word, the second to "The run queue".
- **Evidence:** gstack: "PREGATE: warn", "LANE: test pass". The reader of the tests: 30 changed paths, 18 covered well, 7 weakly and 5 not at all. The readers of the documents: "current" after the third reading; the second found one wrong number in this report, which is corrected. `python test.py`: "50 of 50 promises pass". Planted faults after the clean-up: 310 of 311 caught.
- **What changed:** `TESTED.md` and this report. Planned faults #116, #117, #118, #123 and #124; weak checks #119, #120, #121 and #122, so 5 faults are planned and 77 weak checks are open, and not the 0 and 73 Charlie was shown at step 7.
- **Problems and fixes:** The last round of planted faults took an hour instead of ten minutes, because other runs were built and tested on the same computer. The run "Resource limits for this computer" is about that.
- **Still open:** The five planned faults. Whether the merge ran is not in this report, because the report is part of the commit that is merged; the pull request shows it.
- **Pull request:** https://github.com/jcl2018/core/pull/125
