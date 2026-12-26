# Run report: Two kinds of guardrails

## Summary

- **Goal:** "I want to add a guardrail so that regarding the number of test cases and testing time, because you want to do a tracking, right? [...] Second thing is I want to put the guardrail like 2 levels. One is like cannot do, like it will fail. [...] but other things should be like a warning."
- **Result:** Charlie approved the six promises, with 30 minutes for standing still. The build is done, the faults of two readings are fixed, and the resource limits are taken in. Promises 3 and 4 were built again with their new words, and the pass of the planted faults takes 16 minutes and not 2 hours.
- **Files and lines:** Counted at step 7.
- **Needs Charlie:** Nothing until step 7.
- **Now at:** Step 5. Build
- **Ways back taken:** a new want of Charlie at step 6: back to 2 (once)
- **Page:** https://claude.ai/artifact/RzwMpd4Nxo6newE6hTMqpn
- **Checker:** Read three times. The third time promises 1, 2, 4 and 6 are met, one point was left in 5, and the words of 3 are a question for Charlie. The faults it named are fixed after that; what it named and is not covered is under step 6, "Still open"
- **Skill questions:** None

## The promises of this run

| # | When | What must happen | What must never happen | Mark | Old wording |
| --- | --- | --- | --- | --- | --- |
| 1 | The list of guardrails is read | It has two kinds. A hard limit stops or refuses: 3 tries on one failing check, 4 open runs, 4 decisions at a stop. A warning only warns: work time, standing still, number of promises, number of planted faults, and the time of both | A number or a kind that changes without Charlie's words, or a run that is stopped with its work not saved and nobody told | Changed | The guardrails are one list in the repo that Charlie keeps, and every line is a number that a script counts. Claude changes a line only on his words, and the page shows how close the run is to each limit. A run that reaches a limit on its time or its tries is aborted: its work is saved on its branch, main stays as it is, and every other run goes on. The page and the message then say what happened and why, and give one solution that Claude recommends. The run goes on when Charlie answers. |
| 2 | A run passes a warning | It goes on. The page and the message at step 7 say which number was passed and by how much | A run that is aborted because of its time, or a warning that nobody sees | Changed | A run goes on by itself. It stops for Charlie only at steps 3 and 7. A guardrail that is reached aborts it. A question that only Charlie can answer is asked at his next turn, and the run does the rest until then; when nothing can go on without the answer, the run is aborted in the same way, with one solution. |
| 3 | The checks or the planted faults have run | Their number and their time are kept for each run, always, and the page shows how they grew and when the computer was full | A slow pass that nobody sees because the computer was full, or a number that Claude types | New | - |
| 4 | A warning about the tests is passed | At step 7 Claude names a few promises to merge, to drop, or to fix because they are no longer valid, each with the reason | A promise that goes without Charlie's yes, or a question to him about test cases | Changed | At step 7 Claude proposes checks to cut or merge: a check that proves no promise, catches no break, or catches only what another check catches. At step 9 it makes the approved cuts and shows that as many breaks are caught as before. |
| 5 | A run waits, or shows no sign of work for the minutes in the list | The page says what it waits for and since when. That time is not work time, and it goes on as soon as the code it needs is settled | A run that stands still while the page says it is being built, or one that waits for a merge or a verdict it does not need | New | - |
| 6 | Claude stops at step 7 | The message in the chat has one line for each kind of open issue, with the count and a link: faults, weak checks, and what rests on Claude | A stop where Charlie has to ask for them, or a count that is not the one on the page | Changed | At step 7 a fault that is not fixed is shown in full. The weak checks are one count, and what no script can see is one standing line, "Rests on Claude", with its count. Neither of the two is listed row by row for Charlie. |

## The pictures of this run

### Stop, or only warn

Promises: 1, 2

| Place | Icon | Name | Note | Look |
| --- | --- | --- | --- | --- |
| a1 | list | Your list | two kinds | you |
| a2 | gate | Hard limit | tries, runs, asks | claude |
| a3 | stop | It stops | work is saved | bad |
| b2 | bulb | Warning | time, tests | claude |
| b3 | play | It goes on | never aborted | claude |
| c3 | page | The page | what was passed | claude |

| From | To | Word | Look |
| --- | --- | --- | --- |
| a1 | a2 | - | good |
| a1 | b2 | - | good |
| a2 | a3 | - | bad |
| b2 | b3 | - | good |
| b3 | c3 | - | good |

| Mark | Where | What it says | Result |
| --- | --- | --- | --- |
| 1 | a1 | A number or a kind that changes without your words fails. | planned |
| 2 | a2>a3 | A third failed fix of one check still aborts the run. | planned |
| 3 | b2>b3 | A run that has worked for 4 hours goes on. | planned |
| 4 | b3>c3 | The page and the message at step 7 name the warning: 4 of 3 hours. | planned |
| 5 | a3 | An abort in the middle of a merge, or by hand, never says "saved" when it is not. | planned |
| #117 | a3 | An abort during a merge saves the clash as solved. | fault |
| #118 | b3 | A run that you let go on can be aborted again at once. | fault |
| #123 | a2 | A run can be marked as aborted without its work being saved. | fault |

### The tests in numbers

Promises: 3, 4

| Place | Icon | Name | Note | Look |
| --- | --- | --- | --- | --- |
| a1 | flask | Checks run | in every run | claude |
| a2 | count | Four numbers | count and time | claude |
| a3 | page | The page | from run to run | claude |
| b2 | bulb | Short list | merge, drop, fix | claude |
| b3 | person | Your yes | or it stays | you |

| From | To | Word | Look |
| --- | --- | --- | --- |
| a1 | a2 | - | good |
| a2 | a3 | - | good |
| a2 | b2 | passed | good |
| b2 | b3 | - | good |

| Mark | Where | What it says | Result |
| --- | --- | --- | --- |
| 6 | a1>a2 | Each run keeps its own numbers, and none is typed by hand. | planned |
| 7 | a2 | A time taken on a full computer counts, and the page says that it was full. | planned |
| 8 | a2>a3 | The page shows the numbers of this run next to those of the runs before. | planned |
| 9 | a2>b2 | With 61 promises, step 7 without a short list fails. | planned |
| 10 | b2>b3 | A promise that is gone without your words fails. | planned |
| 15 | a1 | Each planted fault is tried only with the check of its own promise. | planned |

### A run that waits

Promises: 5

| Place | Icon | Name | Note | Look |
| --- | --- | --- | --- | --- |
| a1 | blocks | A run | needs other code | claude |
| a2 | stop | It waits | why, since when | bad |
| a3 | play | It goes on | code is settled | claude |
| b1 | eye | No sign | for 30 minutes | bad |
| b2 | page | The page | warns you | claude |

| From | To | Word | Look |
| --- | --- | --- | --- |
| a1 | a2 | - | good |
| a2 | a3 | - | good |
| a1 | b1 | - | bad |
| b1 | b2 | - | good |
| a2 | b2 | - | good |

| Mark | Where | What it says | Result |
| --- | --- | --- | --- |
| 11 | a2 | An hour of waiting adds nothing to the work time. | planned |
| 12 | b1>b2 | 31 minutes without a sign of work: the page says so. | planned |
| 13 | a2>a3 | When the other run's code is settled, the page says that this run can go on. | planned |
| #116 | b1 | A run can stand still without anybody noticing. | fault |

Not drawn: 6, because it is a message in the chat. Its test case: 14, a report at step 7 without the three lines, or with a count that is not the page's, fails.

## What was delivered

| Promise | New test case | It would catch | Result |
| --- | --- | --- | --- |
| 1 | A number or a kind that changes without your words fails. | A limit that Claude loosens | Pass |
| 1 | A third failed fix of one check still aborts the run. | A run that tries for ever | Pass |
| 1 | An abort in the middle of a merge, or by hand, never says "saved" when it is not. | Lost work that nobody told you about (#117, #123) | Pass |
| 2 | A run that has worked for 4 hours goes on. | A run that is aborted because of its time (#118) | Pass |
| 2 | The page and the message at step 7 name the warning: 4 of 3 hours. | A warning that you never see | Pass |
| 3 | Each run keeps its own numbers, and none is typed by hand. | A number that Claude made up | Pass |
| 3 | A time taken on a full computer counts, and the page says that it was full. | A slow pass that nobody sees because the computer was full | Pass |
| 3 | The page shows the numbers of this run next to those of the runs before. | Tests that grow and nobody sees it | Pass |
| 4 | With 61 promises, step 7 without a short list fails. | A warning without a proposal | Pass |
| 4 | A promise that is gone without your words fails. | A promise that disappears | Pass |
| 4 | Each planted fault is tried only with the check of its own promise, and one that was not tried is never counted as caught. | Two hours of waiting for a pass that needs a fraction of it | Pass |
| 4 | A normal test run cannot be cut down to one check. | A merge after one check and not all of them | Pass |
| 5 | An hour of waiting adds nothing to the work time. | Waiting that looks like work | Pass |
| 5 | 31 minutes without a sign of work: the page says so. | A run that stands still behind your back (#116) | Pass |
| 5 | When the other run's code is settled, the page says that this run can go on. | A run that waits for nothing | Pass |
| 6 | The message at step 7 has one line with count and link for each kind of open issue. | A stop where you have to ask for them | Pass |

| # | Promise | What was built | Not covered |
| --- | --- | --- | --- |
| 1 | The guardrails are one list in the repo that Charlie keeps, and every line is a number that a script counts and one of two kinds. A hard limit stops the run or refuses the next one; a warning only warns. Claude changes a number or a kind only on his words. A run that reaches a hard limit is aborted: its work is saved on its branch, or the page says that it is not saved and why, main stays as it is, and every other run goes on. The page and the message then say what happened and why, and give one solution that Claude recommends. The run goes on when Charlie answers. | `GUARDRAILS.md` has a kind for each line: 5 hard limits, 6 warnings. An abort says when it could not save the work. | An abort that git refuses leaves new files marked (#135, planned for its own run). |
| 2 | A run goes on by itself. It stops for Charlie only at steps 3 and 7. A hard limit that is reached aborts it. A warning that is passed does not: the run goes on, and the page and the message at step 7 say which number was passed and by how much. A question that only Charlie can answer is asked at his next turn, and the run does the rest until then; when nothing can go on without the answer, the run is aborted in the same way, with one solution. | Time only warns. The page shows a yellow box, and a script writes the message for step 7. | Nothing that is known. |
| 3 | The number of promises, the number of planted faults and the time that each takes to run are kept for every run by a script, and the page shows how they grew. Every time counts, and the page says when the computer was at its limit meanwhile. | `breaks.py` keeps the four numbers of each run in a small file, always, with a mark when the computer was full. The page shows them run by run, with that mark next to the time. | The planted faults fill the computer themselves, so their time has the mark on nearly every pass. |
| 4 | When a warning about the tests is passed, Claude names a few promises at step 7 to merge, to drop, or to fix because they are no longer valid, each with the reason. Nothing changes there without Charlie's yes. He is not asked about test cases: each planted fault is tried only with the check of its own promise, and Claude fixes or takes out a check that catches no break by itself. As many breaks are caught afterwards as before. | Above a warning about the tests, a report at step 7 needs a short list of promises to merge, to drop or to fix. `breaks.py` tries each planted fault with one check instead of 56. | Whether the list is a good one is Claude's judgement. Nobody finds two checks that catch the same faults any more. |
| 5 | A run that waits says so in its log and on the page: for what and since when. A run at Claude's turn that shows no sign of work for the minutes in the list counts as standing still, and the page warns. Neither time counts as work. A run waits only for code that is not settled, never for the merge or the verdict of another run, and goes on as soon as it can. | The log says for what a run waits. A run that shows no sign of work for more than 30 minutes stands still on the page. | Quiet time that no script line and no look at the page ended still counts as work. |
| 6 | At step 7 the message in the chat and the page show the open issues by kind, with the same counts and links. A fault that is not fixed is shown in full. The weak checks are one count, and what no script can see is one standing line, "Rests on Claude", with its count. Neither of the two is listed row by row for Charlie. | `python page.py message` writes the lines about the open issues, with the counts and links of the page. | Nothing that is known. |

- **Totals:** Not yet
- **For accepting:** Three readings and a last check by a checker that did not build it. All faults it found are fixed, each with a check that failed first. Four faults of the list go away: #116, #117, #118 and #123.
- **Against accepting:** `run.py` grew by about 300 lines and `test.py` by about 500. All checks together take 55 to 76 seconds on a busy computer, and your warning starts at 30.
- **Faults not fixed:** Not yet
- **Weak checks:** Not yet
- **Rests on Claude:** Not yet
- **Warnings passed:** Not yet
- **Short list:** Not yet

## Step 1. Goal

- **Who:** Charlie
- **In short:** two kinds of guardrails: some stop a run, some only warn; numbers for the tests; a run that stands still
- **What happened:** Charlie asked for a guardrail on the number of test cases and their time, "because you want to do a tracking", and for two levels: "One is like cannot do, like it will fail. [...] but other things should be like a warning." He added: "It can be like a number of all the promises as well. For example, we should consider merging some of the promises, or even drop it, or fix it if it's no longer valid." To the kinds and the numbers that Claude proposed he said: "Yes, let's do that." When three runs had stood still for almost two hours, he put that here too: "add it to the 2 guardrails [...] Like this building run limit, building time limit, idle hour. Should be a warning." At step 6 he asked why the run takes so long: "So why this is taking so long, and should we add a guardrail to capture that?"
- **Evidence:** Charlie's messages in the chat of 2026-12-25.
- **What changed:** Nothing.
- **Problems and fixes:** None.
- **Still open:** Nothing.

## Step 2. Promises

- **Who:** Claude
- **In short:** six promises, four of them change one that exists; 14 test cases; four faults that this run would fix
- **What happened:** Pass 2: Claude measured the pass of the planted faults: 2 hours and 7 minutes, because each of the 448 faults was tried against all 56 checks. That is about 400 minutes of work; with only its own check it is about 19. The new warning for that time would not have seen it, because a time on a full computer was not kept. So promises 3 and 4 have new words. Pass 1: Claude drafted six promises. The kinds and the numbers were agreed before: hard limits for 3 tries, 4 open runs and 4 decisions; warnings for 3 hours of work, 60 promises, 400 planted faults, 30 seconds for all checks and 30 minutes for all planted faults. New is the number for standing still. Claude proposes to fix here the four planned faults about limits and aborts: #116, #117, #118 and #123.
- **Evidence:** Promises over the last six runs: 28, 36, 39, 41, 45, 50. Planted faults: 68, 100, 139, 171, 233, 311. With the three runs that are being built there will be about 66 promises and more than 500 planted faults, so both warnings are passed from the start.
- **What changed:** Nothing.
- **Problems and fixes:** None.
- **Still open:** Whether a quiet run is really standing still: a script sees only that its folder and its log do not change.

| # | Promise | Script | Checker |
| --- | --- | --- | --- |
| 1 | The guardrails are one list in the repo that Charlie keeps, and every line is a number that a script counts and one of two kinds. A hard limit stops the run or refuses the next one; a warning only warns. Claude changes a number or a kind only on his words. A run that reaches a hard limit is aborted: its work is saved on its branch, or the page says that it is not saved and why, main stays as it is, and every other run goes on. The page and the message then say what happened and why, and give one solution that Claude recommends. The run goes on when Charlie answers. | pass | met |
| 2 | A run goes on by itself. It stops for Charlie only at steps 3 and 7. A hard limit that is reached aborts it. A warning that is passed does not: the run goes on, and the page and the message at step 7 say which number was passed and by how much. A question that only Charlie can answer is asked at his next turn, and the run does the rest until then; when nothing can go on without the answer, the run is aborted in the same way, with one solution. | pass | met |
| 3 | The number of promises, the number of planted faults and the time that each takes to run are kept for every run by a script, and the page shows how they grew. Every time counts, and the page says when the computer was at its limit meanwhile. | pass | met |
| 4 | When a warning about the tests is passed, Claude names a few promises at step 7 to merge, to drop, or to fix because they are no longer valid, each with the reason. Nothing changes there without Charlie's yes. He is not asked about test cases: each planted fault is tried only with the check of its own promise, and Claude fixes or takes out a check that catches no break by itself. As many breaks are caught afterwards as before. | pass | met after the last fix |
| 5 | A run that waits says so in its log and on the page: for what and since when. A run at Claude's turn that shows no sign of work for the minutes in the list counts as standing still, and the page warns. Neither time counts as work. A run waits only for code that is not settled, never for the merge or the verdict of another run, and goes on as soon as it can. | pass | met after the last fix; one gap is named |
| 6 | At step 7 the message in the chat and the page show the open issues by kind, with the same counts and links. A fault that is not fixed is shown in full. The weak checks are one count, and what no script can see is one standing line, "Rests on Claude", with its count. Neither of the two is listed row by row for Charlie. | pass | met |

## Step 3. Yes

- **Who:** Charlie
- **In short:** "yes" to the six promises and 30 minutes; later "Yes" to the new words of promises 3 and 4
- **What happened:** Claude showed the six promises with three pictures and 14 test cases and asked two things: approve them, and after how many quiet minutes a run counts as standing still (30 recommended). Charlie answered: "yes, approve the six promises and 30 minutes". Pass 2: Claude showed the old and the new words of promises 3 and 4 and what is lost: nobody finds two checks that overlap. Charlie asked "Can you talk more about one?" and then answered both with "Yes".
- **Evidence:** Charlie's messages in the chat of 2026-12-25 and, for pass 2, 2026-12-26 at 0:46.
- **What changed:** Nothing.
- **Problems and fixes:** None.
- **Still open:** Nothing.

## Step 4. Tests fail first

- **Who:** Claude
- **In short:** Pass 1: eight checks new or changed; all six promises failed first; the rules written before the code | Pass 2: the checks of promises 3 and 4 rewritten; both failed first
- **What happened:** Pass 2: Claude put the new words of promises 3 and 4 into `test.py` and rewrote their two checks, What is tested, 8 and 6. The second one now runs the whole script with the planted faults on a small made-up repo with four checks and counts how often a check runs. Both failed, first on the missing rules, and after the rules were written on the missing behaviour. Pass 1: Claude put the new wording of the four changed promises into `test.py`, added the two new ones (What is tested, 8 and The guardrails, 3), and wrote or changed the checks behind them. All six failed, first on the missing rules, and after the rules were written on the missing behaviour.
- **Evidence:** Pass 2: "TESTS.md does not say: Nothing changes there without Charlie's yes"; "TESTS.md does not say: Every time counts"; then, with the rules in place, "a planted fault is tried with other checks than the one of its own promise: one check ran 8 times and not 4"; "page.py still asks Charlie about test cases: cut or merge"; "when the computer had room all the time, the times do not say so: None". Pass 1: "43 of 52 promises pass." The six said: "GUARDRAILS.md does not hold exactly the lines that the script counts"; "no script says which warnings a run has passed"; "no script keeps the numbers of the tests for each run"; "the page does not show the short list, or shows an empty one"; "no script logs that a run waits, or sees that one stands still"; "no script gives the lines of the message at step 7".
- **What changed:** Pass 2: `test.py`, one line of `tests/machine.py`, and the rules in `GUARDRAILS.md` (only what a script counts, no number and no kind), `PRINCIPLES.md`, `TESTS.md`, `CLAUDE.md` and `runs/TEMPLATE.md`. Pass 1: `test.py`, and the rules in `GUARDRAILS.md`, `PRINCIPLES.md`, `TESTS.md`, `CLAUDE.md` and `runs/TEMPLATE.md`.
- **Problems and fixes:** Pass 2: The check that the numbers of earlier runs are still there counted six files, and this run had become the seventh, so one could go without a word. It now asks for the numbers of every finished run. That showed that the run on the resource limits had none; they are filled in from what Git holds. Pass 1: Three other checks failed too: this report did not say that there was no correction so far (it does now), the table `TESTED.md` was older than the promises, and no planted fault was aimed at the new promises yet.
- **Still open:** Nothing.

## Step 5. Build

- **Who:** Claude
- **In short:** Pass 1: time only warns; a waiting run says for what; numbers kept for each run; a script writes the message at step 7; the resource limits taken in; 55 of 56 promises pass | Pass 2: one check for each planted fault; every time is kept, with a mark; no question about test cases; all planted faults in 16 minutes and not in 2 hours; 56 of 56 promises pass
- **What happened:** Pass 2: `breaks.py` runs every check once on the repo as it is, and then each planted fault only with the check of its own promise, in a program of its own. `python test.py` has no way to run less than every check, so a merge cannot be cut down either. A check that did not run has caught nothing, and the table says so. A fault that was caught only because the check crashed is caught, and it is listed. `run.py` keeps every time with a mark whether the computer was full meanwhile, the page says it next to the time, and the warning counts it. The numbers of a pass always take the place of the older ones as a whole. The list of checks that catch only what another one catches is gone. A check that catches no break is listed as work for Claude. No rule and no line of the page asks Charlie about test cases. Pass 1: `run.py` reads the kind of each line from `GUARDRAILS.md`, aborts only at a hard limit, logs what a run waits for (`python run.py wait`) and sees when one stands still. An abort in the middle of a merge is not saved and says so, and `python run.py step aborted` is refused. `breaks.py` keeps the numbers of the tests next to the report of the run. `page.py` shows the hard limits, the warnings, what a run waits for and the numbers from run to run, and `python page.py message` prints the lines of the message at step 7 and writes them into the report. The faults #116, #117, #118 and #123 are fixed, each with a check. After the first reading the branch of the run "Resource limits for this computer" was merged into this one. Its two lines are hard limits that let heavy work wait and abort nothing. A wait for other code and a wait for the computer use the same fields in the log (`turn` for whom, `waits` for what) and look the same on the page. `breaks.py` looks at the computer before its pass, every five seconds while the checks run once, and after the pass, and keeps the two times only when there was room at every look and no work of the run waited meanwhile. It does not look while the faults are tried, because they fill the computer themselves.
- **Evidence:** Pass 2: "56 of 56 promises pass." The new pass of the planted faults was run for real: 471 faults in 16.1 minutes, against 2 hours and 7 minutes for 448 before, on a computer that was full meanwhile. With the wait for room, the checks at its start and those for the table it took 21 minutes. All checks once took 75.9 seconds. The pass caught 468 of 471, 18 of them because the check crashed. Two of the three it missed belong to What is tested, 1: that check failed before anything was broken, because `TESTED.md` had no row for the new words yet. They were tried again after the pass, with the same code, and are caught, so it is 470 of 471. The last one is known: "`CLAUDE.md` numbers a round in words" (The status printout, 10). Pass 1: "55 of 56 promises pass." (51 of 52 before the resource limits came in.) The one that fails is What is tested, 1: `TESTED.md` has no rows for the new wording until `python breaks.py` has run in full. The 55 new planted faults and 42 older ones around them were tried one by one, each only against the check it is aimed at: all were caught. Those of the first reading and of the merge are under step 6. /build-check: "NOT_READY", because of that same check and because the new files with numbers have no test lane. In a copy of the repo the message at step 7 was printed with the real open issues, and the page was looked at in the width of a phone.
- **Gate:** Refused: the new files runs/*.numbers.json have no test lane on main (asked at step 7)
- **What changed:** Pass 2: `breaks.py` 965 lines (96 added, 50 removed), `test.py` 3062 (183, 42), `run.py` 744 (11, 9), `page.py` 1148 (5, 5), `tests/machine.py` (1, 1), `PRINCIPLES.md` 223 (6, 6), `TESTS.md` 69 (6, 5), `GUARDRAILS.md` (2, 2), `CLAUDE.md` (1, 1), `runs/TEMPLATE.md` (2, 2). New: `runs/2026-12-25-resource-limits.numbers.json`. Pass 1: `run.py` 742 lines (301 added, 18 removed), `page.py` 1148 (142, 33), `breaks.py` 918 (221, 32), `test.py` 2921 (521, 52), `GUARDRAILS.md` 52 (42, 18), `PRINCIPLES.md` 223 (6, 2), `TESTS.md` 68 (5, 4), `CLAUDE.md` 16 (4, 3), `runs/TEMPLATE.md` 185 (6, 0), `.gstack/pregate.json` 16 (5, 2). From the resource limits: `machine.py` 137 and `tests/machine.py` 353. New: `runs/*.numbers.json` for six earlier runs, one line each, filled by the script from what Git holds of `TESTED.md`.
- **Problems and fixes:** Pass 2: The first run of all checks showed two that failed because a new list had the name of an older one; it has a name of its own now. While the faults were built, six of them were missed: three because the check was too weak, which it is no longer, and three because the fault itself was written wrong. A checker with a clean context then read the build: promise 3 met, promise 4 met but for one check, which let "Delete three old checks?" through as a decision and refused a question about a promise that has a number; it failed first with "a decision about a promise is taken for one about a test case" and is fixed. After that the 20 faults of What is tested, 6 were tried again and are caught. The rows of What is tested, 1 and 6, the count of caught faults and the lines on how much the tests grew were put into `TESTED.md` by a script from what these tries showed, and not by a second full pass. Pass 1: A check on 31 quiet minutes failed once and then passed, most likely because it looked at the clock twice on a slow computer; quiet time is now counted in whole minutes. gstack reads its settings only from `main`, so the line for the new files in `.gstack/pregate.json` counts only once it is there.
- **Still open:** Pass 2: The new words of promise 4 let Claude take out a check that catches no break. "The tests, 3" says that an older check goes only when Charlie changes or drops its promise. Every promise has one check today, so Claude only ever fixes one; the clash of the words goes to Charlie in the short list. Pass 1: The kind of the two lines for the computer is Claude's choice, "Hard limit"; Charlie has only given their numbers and his yes to waiting. He decides at step 7.

## Step 6. Evidence

- **Who:** Claude, with a checker that has a clean context
- **In short:** read by a checker until all its faults were gone; `/review` clean; 55 of 56 promises pass; one question on promise 3 for Charlie; the full pass is still to come
- **What happened:** A reader with a clean context tried the build: promises 1 and 4 met, 2, 3, 5 and 6 partly. `/review` found nothing more. Fixed, each with a check and a planted fault: the time a run stood still became work as soon as one file changed, and now that time is written into the log; a changed `TESTED.md` made settled code unsettled; the message could say "Warnings passed: None" while the page warned; a planned fault with ", accepted: " in its text was missing from the message; the same wait logged again forgot since when; a run could wait for a stopped or aborted run without a word that its code may never come. The line for the work time in `GUARDRAILS.md` has Charlie's later words too. The second reading found promises 1, 2, 4 and 6 met, 3 and 5 partly. Fixed after it, each with a check and a planted fault: a run at Claude's turn that went quiet while a job waited for the computer was never written down as standing still, and the time counted as work, and now the page says that it stands still and that the job waits; building the page from one run wrote into the log of another run, and now only the run it is built from gets a line, and the others are shown without writing; the note under the numbers did not say that the time of the planted faults is also kept when the computer was full only while they were tried. The third reading left one point in promise 5: when a job got its room, the line on the end of its wait hid the quiet time before it. Now that line looks first, like every other one, and so does the end of a wait whose program was killed. No other line skips the look.
- **Evidence:** The checks failed first with: "one changed file turns the time a run stood still into work: 0.52 hours"; "code that is committed does not count as settled when only a file that the scripts write has changed"; "a warning is passed after the message was written, and nobody says that the message does not name it"; "a planned fault is missing from the message because of the words in its text"; "a run that logs the same wait again forgets since when it waits"; "a run waits for the code of a run that was stopped, and nobody says that it may never come"; and for the merge "a run that waits for other code and one that waits for the computer do not look the same on the page" and "when the computer had room all the time, the times are thrown away". After the fixes: "51 of 52 promises pass.", and with the merge "55 of 56 promises pass." The one that fails is What is tested, 1, as in step 5. 33 planted faults around the first part and 136 around the merge were tried, each only against its own check: all are caught. After the second reading the checks failed first with: "building the page from one run writes into the log of another run"; "a run at Claude's turn that shows no sign of work while a job waits for the computer does not stand still, or that time counts: 2.00 hours"; "the page does not say that the time of the planted faults is also kept when the computer was full only while they were tried". After the fixes again "55 of 56 promises pass.", with the same one that fails. 24 planted faults, the five new ones among them, were tried, each only against its own check: all are caught. After the third reading the check failed first with "when a job gets its room, the 120 quiet minutes before it become work: 2.02 hours". Two planted faults, one for that line and one for the killed wait, are caught, and "55 of 56 promises pass." again.
- **What changed:** `run.py`, `page.py`, `breaks.py`, `test.py`, `tests/machine.py`, `GUARDRAILS.md`, `PRINCIPLES.md`, `TESTS.md` and `CLAUDE.md`.
- **Problems and fixes:** The merge was made in a copy and taken over in one go, so that the scripts here worked at every moment. One planted fault of the resource limits was missed after the merge, because its check looked at a log that was already corrected; it looks at the log itself now, and catches it. The full pass of planted faults showed one more older check made weaker by this run: the count of open issues is used at a second place now, and its check was content with one of them. It wants both now, and a second planted fault stands for the new place.
- **Still open:** Not covered: quiet time that neither a line of a script in the log of this run nor a page built from this run ended. When a file changes first, that file hides the gap, since a file shows only its last change, and the time counts as work. A page built from another run shows that a run stands still but writes nothing down, so it does not end the gap; a job that gets its room at once writes no line either. This is a likely case when everything is quiet, because then nobody logs a step or builds the page. Where it was written down, the end of the gap is the oldest file that changed afterwards and was not changed again, so some work after it can count as standing still. This gap is filed as an issue of the kind "rests on Claude".

## Step 7. Real run

- **Who:** Charlie reads the status printout and the real output, and gives the verdict
- **In short:** -
- **What happened:** Waiting for step 6.
- **Evidence:** None yet.
- **What changed:** Nothing.
- **Problems and fixes:** None.
- **Still open:** Nothing.

## Step 8. Correction

- **Who:** Charlie says what is wrong; Claude goes back to step 4 or step 2
- **In short:** -
- **What happened:** Waiting for step 7. No correction so far.
- **Evidence:** None yet.
- **What changed:** Nothing.
- **Problems and fixes:** None.
- **Still open:** Nothing.

## Step 9. Clean-up

- **Who:** Charlie approves the cuts at step 7; Claude deletes what he approved, brings this report up to date and commits the run on its branch
- **In short:** -
- **What happened:** Waiting for step 7.
- **Evidence:** None yet.
- **What changed:** Nothing.
- **Problems and fixes:** None.
- **Still open:** Nothing.
- **Proposed deletions:** None yet.
- **Breaks caught:** None yet.

## Step 10. Ship

- **Who:** Claude, after Charlie's "right" at step 7
- **In short:** -
- **What happened:** Waiting for step 9.
- **Evidence:** None yet.
- **What changed:** Nothing.
- **Problems and fixes:** None.
- **Still open:** Nothing.
- **Pull request:** None yet.
