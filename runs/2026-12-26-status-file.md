# Run report: Core status

## Summary

- **Goal:** "then the second run handesl adding core status to fit in this format"
- **Result:** Charlie said it is right. The task Core status is built, read three times by an independent checker, and joined to the core scheduler on this computer. Its answer is in the status file and in the email of every 30 minutes. All 59 promises pass.
- **Files and lines:** New: `schedule/task.py` 235 lines and `schedule/task.toml` 5 lines. Changed: `test.py`, `breaks.py` and one line in `CLAUDE.md`. The files and messages of the first design are taken out: `duet.py` is gone, and `run.py`, `page.py` and `PRINCIPLES.md` are as they are in main.
- **Needs Charlie:** Nothing now. The decisions below are answered.
- **Now at:** Finished
- **Made with:** core without a version number, gstack 1.114.1.0
- **Ways back taken:** a fault in its own promises: back to 5 (4 times); the want is new: back to 2 (once); from scratch: back to 1 (once)
- **Page:** https://claude.ai/artifact/RzwMpd4Nxo6newE6hTMqpn
- **Checker:** Read again after the last fix
- **Skill questions:** `/review` offers a second model of another company: not used, because it costs money and Charlie was not asked for it

| # | Decision | Claude recommends | Why | Reply |
| --- | --- | --- | --- | --- |
| 1 | Is Core status what you want? Look at the part Core status in the email or in status.txt | Right | All three promises are met, and nothing in core waits for it. After "right" it goes to GitHub and stays joined | "right" or "not right", and what is wrong |
| 2 | May I first merge a tiny change of two lines on GitHub, so that the ship gate knows the two new files? | Yes | The gate refuses new files that it does not know, and it reads its list only from GitHub. The same was done for the earlier scripts | "yes" or "no" |

## The promises of this run

| # | When | What must happen | What must never happen | Mark | Old wording |
| --- | --- | --- | --- | --- | --- |
| 1 | Core joins the core scheduler | It uses the template, and its answer fits the form: what needs you with my advice and the words to answer with, one line for each run also when you paused it, the last events, and the link. The same state of the runs gives the same words | An answer that an AI words, a form of its own, or one that leaves out what you have to decide | New | - |
| 2 | Somebody asks a question about a run | The background in the same answer has it in plain words: the goal, the promises with old and new words, what was built, what is not covered, each decision with its reasons, and the open issues | An answer that needs this chat, or a decision that is not the one on the page | Changed | The full context lies in the same folder, in plain words: the goal, the promises with old and new words, what was built, what is not covered, each decision with its reasons, the open issues, and where every run stands. It is written again at every step, with the time, and without a message |
| 3 | The task runs | It only looks. No step, test, merge or page of core waits for it or changes because of it | A run that stops or gets slow because of a report | New | - |
| 4 | It is your turn | No message of its own any more. Your turn stands under NEEDS YOU in the status file, for every task of every repo | Two places that tell you what to do | Dropped | It is your turn: a yes, a verdict, or a question that stops a run. A script writes one message for Claude Duet: the run, each decision with my recommendation, and the words to answer with. After your answer it is gone |

## The pictures of this run

### Core joins the scheduler

Promises: 1, 2, 3, 4

| Place | Icon | Name | Note | Look |
| --- | --- | --- | --- | --- |
| a1 | play | Runs of core | reports and logs | plain |
| a2 | glass | Core status | only looks | claude |
| a3 | list | One answer | fits the form | claude |
| b2 | flask | Core scheduler | the first run | plain |
| b3 | store | Status file | in your Dropbox | store |

| From | To | Word | Look |
| --- | --- | --- | --- |
| a2 | a1 | reads | good |
| a2 | a3 | - | good |
| b2 | a2 | starts | good |
| b2 | b3 | - | good |

| Mark | Where | What it says | Result |
| --- | --- | --- | --- |
| 1 | b3 | A run at step 3 or at step 7 stands under NEEDS YOU with each decision and how to answer. After the answer it is gone. | pass |
| 2 | a3 | Questions that are not written yet: the run stands there all the same and says so. | pass |
| 3 | a3 | One line for each run. A paused one asks nothing. | pass |
| 4 | a2>a3 | The same runs give the same words: no clock, no internet and no AI. | pass |
| 5 | a2 | The full background of every open run, for questions. | pass |
| 6 | a2>a3 | No path, address, key or test case gets into the answer. | pass |
| 7 | a2>a1 | It writes nothing in core, and no run waits for it. | pass |
| 8 | a1 | A report or a log that cannot be read stands under FAILED, and the other runs are still told. | pass |
| 9 | b3 | An aborted run asks its question here. There is no message of its own any more. | pass |

## What was delivered

| Promise | New test case | It would catch | Result |
| --- | --- | --- | --- |
| 1 | A run comes to step 3 and to step 7: each time it stands under NEEDS YOU with each decision, the advice, the reason and the words to answer with, and after the answer it is gone | A decision that you do not hear of, or one that asks on | pass |
| 1 | The questions of a stop are not written yet: the run stands there all the same and says so | A stop that nobody tells you about | pass |
| 1 | A paused run has its line and asks nothing; a finished one stands by when it ended | A paused run that looks as if it goes on | pass |
| 1 | The same runs are looked at twice: the same words. The task has no clock, no internet and no AI in it | Words that change while nothing happened | pass |
| 2 | A run with everything in it: its goal, promises, old words, pictures, what is not covered, reasons and your answers are all in the background | A question that needs the chat | pass |
| 2 | A path, an e-mail address, a key, a block of code and a test case in a report do not get into the answer | Private things in the status file | pass |
| 3 | The task runs in a copy as the scheduler starts it: no file is new or changed, and no script of core knows the task | A task that writes in core, or a run that waits for it | pass |
| 3 | One report and one log cannot be read: both stand under FAILED, and every other run is still told | One bad file that hides all runs | pass |
| 4 | A run is aborted: its question, the solution and the words to answer with stand under NEEDS YOU, with the decisions on its table | A turn of yours that you do not hear of, now that there is no message of its own | pass |

| # | Promise | What was built | Not covered |
| --- | --- | --- | --- |
| 1 | Core joins the core scheduler, and its answer fits the form | The template with two files, every 30 minutes. NEEDS YOU has the table of decisions of the report, the same rows as on the page | A text of more than 300 signs is cut there, and the page has all of it. The report shows ten runs, the open ones first; the others are in the record |
| 2 | The background for questions is in the same answer | For every run that is not over the full background in plain words, for the others one line, and the open issues by kind | The counts of the open issues are from the last time a script counted them; the links show the issues of now |
| 3 | The task only looks | It uses the scripts of core to read, and writes nothing. No script of core calls it | How many files it reads grows with the runs; now it takes half a second |
| 4 | No message of its own any more: your turn stands under NEEDS YOU | Dropped. The script and the messages of the first design are taken out, and NEEDS YOU takes their place | Nothing |

- **Totals:** 59 of 59 promises pass, 3 of them new. 531 of 532 planted faults are caught in one full pass, 61 of them new. The one miss is an old gap that you know (#14, #16). The tests grew by 325 lines, and what they test by 236.
- **For accepting:** It is one small script that only reads. The scheduler's own rules accept its answer. A checker that did not build it tried it with about 45 made-up states and 11 older versions of real reports, and every decision on the page was in the answer.
- **Against accepting:** The table shows ten runs and cuts long names. The other runs are only in the record. Each record keeps the full background, about 70 thousand signs now, so Dropbox grows by about 3 MB a day while five runs are open.
- **Faults not fixed:** [25 planned](https://github.com/jcl2018/core/issues?q=is%3Aissue%20is%3Aopen%20author%3Ajcl2018%20label%3Afault%20-label%3Aaccepted), [11 accepted](https://github.com/jcl2018/core/issues?q=is%3Aissue%20is%3Aopen%20author%3Ajcl2018%20label%3Afault%20label%3Aaccepted)
- **Weak checks:** [86 open](https://github.com/jcl2018/core/issues?q=is%3Aissue%20is%3Aopen%20author%3Ajcl2018%20label%3A%22weak%20check%22)
- **Rests on Claude:** [22 things no script can see](https://github.com/jcl2018/core/issues?q=is%3Aissue%20is%3Aopen%20author%3Ajcl2018%20label%3A%22rests%20on%20Claude%22)
- **Warnings passed:** Work time in one run: 3.1 of 3 hours, 0.1 more; Planted faults: 532 of 400 faults, 132 more; Time for all checks: 51.1 of 30 seconds, 21.1 more
- **Short list:** The tests, 1: drop, because no promise carries the mark "must never break"; the other proposals are the ones in the run "Tidy up older promises", so nothing new is asked here

## Step 1. Goal

- **Who:** Charlie
- **In short:** Pass 2: from scratch: core only answers, and a scheduler of its own brings the answer to Charlie | Pass 1: one status file in Dropbox; Claude Duet reads it and tells Charlie; Charlie answers in this chat
- **What happened:** Pass 2: Charlie wants a scheduler for all recurring scripts, where "this core build run status can be a 15min task", and said: "i want you to restart this run from scratch it needs a another full design". Pass 1: Charlie asked for an agent outside of this session that checks the progress and tells him: "right now a lot of things need to accept by me, which is okay, and later I will use Claude Code to handle my situation." It is Claude Duet, "From another account even". Then Charlie made it simpler: "every time you meet something, you push the information and pass that to do it. You can use Dropbox", "and I will always come back to you to finish the stuff."
- **Evidence:** Charlie's messages in the chat of 2026-12-25. Pass 2: the chat of 2026-12-26, about 13:55 and 14:04.
- **What changed:** Nothing.
- **Problems and fixes:** None.
- **Still open:** Nothing.

## Step 2. Promises

- **Who:** Claude
- **In short:** Pass 4: the second of two runs: core joins the core scheduler with three promises | Pass 3: a new design with four promises; one goes to the core scheduler | Pass 2: a fixed printout, a one-time setup, and a look on Charlie's word | Pass 1: two promises: a message only on Charlie's turn, and the full context always
- **What happened:** Pass 4: Charlie said: "i want it to be two runs." The first one builds the repo core-scheduler, "then the second run handesl adding core status to fit in this format". This is the second one. Everything about Claude Duet and email is out. Pass 3: the first design let core write files and messages at each step. The new one has three pieces with one form between them: core answers, the core scheduler runs, keeps and reports, and Claude Duet shows. So the setup, the printout and the message on Charlie's turn are promises of the core scheduler now, for every task. The design of all three pieces is written for the session that builds the scheduler. Pass 2: Charlie tried it with Claude Duet and wants it "to be more sepeific". Promises 3 and 4 are new, promise 1 now names the printout, and promise 2 stays. Pass 1: Claude drafted five promises, and two are left. The first design with a pull and a push over the internet is left out: one file in Dropbox is enough. On 2026-12-26 Charlie put this run first: "i actually want that duet one to be delivered first move it to the top of the queue pause all other ones". So it is built before the run queue, and promise 2 says when the queue joins the file. Then Charlie said: "i don't want to read info from chat anymore it's very pressure i want to mainly relly on the duet and the artifact". Promise 5 keeps the chat short. Charlie then gave the rule for the messages: "the duet only receive message when I need to get update in the current user loop. but it should have the full context. meaning I can just ask duet if I need some clarificaiton". Promises 1 and 2 say that now. About the other three Charlie asked: "are they necessary?" They are not. Nothing is built that reads an answer from Dropbox, the reports are searched for private things before they are committed, and the short chat goes to the run "Tidy up older promises", because it changes three older promises.
- **Evidence:** The table below. The columns Script and Checker are filled in at steps 5 and 6.
- **What changed:** Nothing.
- **Problems and fixes:** None.
- **Still open:** Nothing.

| # | Promise | Script | Checker |
| --- | --- | --- | --- |
| 1 | Core joins the core scheduler with its template, and the answer fits the form: what needs Charlie with Claude's advice, the words to answer with and where; one line for each run with its step and what comes next, also a paused one; the last events; and the link to the page. The same state of the runs gives the same words, and no AI writes them. | pass | met |
| 2 | The background in the same answer has the full context in plain words: for every open run its goal, its promises with the old and the new words, what was built, what is not covered, each decision with its reasons and the ones already answered, and the open issues by kind. No key, e-mail address or path of the computer is in it. | pass | met |
| 3 | The task only looks: it writes nothing in core, and no step, test, merge or page of core waits for it or changes because of it. | pass | met |
| 4 | Claude Duet gets a message only when it is Charlie's turn. Dropped: the part NEEDS YOU of the status file takes its place. | pass | met |

## Step 3. Yes

- **Who:** Charlie
- **In short:** Pass 2: "yes, 30 min" | Pass 1: "yes, start building"
- **What happened:** Pass 2: Charlie was asked for a yes to three promises and to dropping the fourth, and for the time between two looks, and said: "yes, 30 min". Asked on 2026-12-26, after the first run was shipped. Pass 1: Charlie looked at five promises, asked about three of them: "are they necessary?", and kept two. To those two and the folder "Core status" in Dropbox, Charlie said: "yes, start building".
- **Evidence:** Charlie's message in the chat of 2026-12-26, about 10:28. Pass 2: the chat of 2026-12-26, about 19:42.
- **What changed:** Nothing.
- **Problems and fixes:** None.
- **Still open:** Nothing.

## Step 4. Tests fail first

- **Who:** Claude
- **In short:** Pass 2: three new checks, one for each promise; all three failed first | Pass 1: two new checks, one for each promise; both failed first
- **What happened:** Pass 2: the checks of the first design are out, because its promises are dropped or changed. Claude wrote one check for each new promise in the group "Core status" in `test.py`. They work in made-up repos, so they never look at the real runs. Pass 1: Claude wrote a check for each promise in a new group, "Claude Duet", in `test.py`. The checks work in a made-up repo with a folder of its own, so they never write into the real folder. Both failed, first on the missing rules, and after the rules were written on the missing script.
- **Evidence:** Pass 2: "no task tells the core scheduler how the runs stand"; "no task holds the background"; "there is no task that looks". Pass 1: Before the rules: "PRINCIPLES.md does not say when the message is there, or CLAUDE.md does not say where the folder is set"; "PRINCIPLES.md does not say: the full context". With the rules in place: "no script writes a message for Claude Duet"; "no script writes the full context for Claude Duet".
- **What changed:** Pass 2: `test.py`. Pass 1: `test.py`, and the rules in `PRINCIPLES.md` and `CLAUDE.md`.
- **Problems and fixes:** None.
- **Still open:** Nothing.

## Step 5. Build

- **Who:** Claude
- **In short:** Pass 7: words only, after the readers at step 10; `/build-check` passes | Pass 6: an answered decision is not asked again | Pass 5: no decision is lost | Pass 4: a task of two files that only looks; tried once with the real scheduler | Pass 1: one small script writes both files; it was run for real and read; 58 of 58 promises pass; 514 of 515 planted faults are caught | Pass 2: what the checker found is fixed; 58 of 58 promises pass; 528 of 529 planted faults are caught | Pass 3: three small things from the second reading are fixed; 58 of 58 promises pass; 533 of 534 planted faults are caught
- **What happened:** Pass 7, after Charlie's "right": `/build-check` ran the test command and passed. Two sentences on who calls the task are more exact now, and no line of the script that runs has changed. Pass 6: the second reading found that the task asked again for decisions that Charlie had already answered, because real reports keep the table. Now a table between two stops counts only while the summary does not say that nothing is needed. A decision without a plain number is told too, and the filter for paths no longer takes a question along. Pass 5: the first reading found five faults. One row that was not right hid all decisions, words behind the page link broke the form, of two runs with the same name one was lost, the background told an older build as the new one, and an aborted run left out its question. All are fixed. Pass 4: the new design. The scripts of core are as in main again, so nothing calls the task. Of the first script the looking parts stay, and everything that wrote files and messages is gone. Then the task ran on the real runs, and the scheduler's own rules for the form accepted the answer. Pass 3: the second reading found three small things, and Claude went back to step 5 again. The words on a pause that were left in the summary silenced a real stop; now `run.py` takes them out when the run moves to a step, and a part, a wait or a page leaves them in. Only a line that begins with "Nothing: Charlie paused this run" is a pause. When the questions in the report were answered already, the context and the scripts say that, and not that they are not written in full. Pass 2: the checker found eight faults and four small ones, and Claude went back to step 5. The answered questions of step 3 came back at step 7; now the log keeps a mark of the table that was answered, and the same table is not asked again. A paused run is one that says so in its summary, aborted or not; it has one line, and that line says that its result is older. After an abort and after the answer to it the files are written when the summary is changed, and not before. When it is Charlie's turn and the questions are not written in full, the context, the page and the scripts say so. When several runs wait for Charlie, the message is about the one that has waited longest. Right before a file is put, the reports are read again, and once more after it. A crossed arrow is told as "is blocked at". A file with odd bytes is replaced, a link that is not filled in is left out, git gets five seconds, and three more kinds of paths are hidden. Pass 1: Claude built `duet.py`. `run.py` calls it at the end of every step, and `page.py` each time the page is built. The folder comes from the settings of git on this computer and is never committed. Three choices are Claude's. After the answer the message file is taken away, and not replaced by one that says "Nothing needs you now": Claude Duet speaks up when the file is there, so a file that is always there could be taken for a message. The script takes away only the two files that it writes itself. A message that says nothing new is not written again, so an old one never looks new. An abort now writes in the summary that an answer is needed, so that only a run that Charlie paused on purpose says "Nothing". Then both files were written into the real folder and read: the promises stood there twice, the open issues four times with different counts, and answered decisions still asked for an answer. All three are fixed.
- **Evidence:** Pass 6: "59 of 59 promises pass", and the planted faults as in the totals. Before the fixes the checks failed with "the finished run or the link to the page is missing" and "the background cuts a long decision"; for each of the other faults a planted fault shows that a check fails without the fix. Pass 4: the scheduler tried the task on the real runs and kept nothing: "0 need you · 0 blocked · 0 failed", with every run in its line. Pass 3: before the fixes the check on the message failed, one after the other, with "at step 7 the table that Charlie answered at step 3 is asked again, or nobody says that the new questions are missing", "a run that goes on still says that Charlie paused it" and "words about the pause of other runs count as a pause of this one". With the fixes: "58 of 58 promises pass." A full pass of all planted faults took 13 minutes: 533 of 534 are caught. Every one of the 58 checks also passes when it runs alone. Pass 2: before the fixes the two checks failed with "with two runs that wait the message is not about the one that waited longest, or does not name the other in one line" and "the line of a paused run does not say its goal, its step, the words on the pause, and that its result is older". Each check stops at its first fault; for the rest a planted fault shows that the check fails without the fix. With the fixes: "58 of 58 promises pass." A second full pass of all planted faults took 12 minutes: 528 of 529 are caught, and the one that is missed is the old gap "`CLAUDE.md` numbers a round in words". `TESTED.md` is written by that pass, and nothing in it is patched. Every one of the 58 checks also passes when it runs alone. Pass 1: "58 of 58 promises pass." One pass of all planted faults: 515 faults in 11 minutes, and 508 were caught. Six of the seven missed ones were tried again alone and are caught; the last one is the old gap "`CLAUDE.md` numbers a round in words". Their rows, the counts and the lines on how much the tests grew were put into `TESTED.md` by a script from what these tries showed, and not by a second full pass. Every one of the 58 checks also passes when it runs alone. A run of all checks did not touch the real folder: the time of the file there stayed the same.
- **Gate:** Refused: two new files (solved: main knows them since pull request 167)
- **What changed:** Pass 4: see Files and lines in the summary. Before that: New: `duet.py` 284 lines. `run.py` 800 lines (59 added, 3 removed), `page.py` 1158 lines (16 added, 6 removed), `test.py` 3341 lines (281 added, 2 removed), `breaks.py` 1028 lines (65 added, 2 removed), `PRINCIPLES.md` 227 lines (4 added, 0 removed), `CLAUDE.md` 17 lines (1 added, 0 removed). New: the numbers of the tests of this run.
- **Problems and fixes:** Pass 4: the real runs showed four things that the checks had missed: finished runs stood in the order of their names, an old run without a log stopped the task, the text on what comes next was too long, and the names of the runs were cut because the table had a column too many. The first two are in the checks now. One planted fault, a task that writes into a log, was missed at first; the made-up runs had no log that would show it, and now one has. Pass 3: one older planted fault no longer fitted a line of `run.py` that had moved; it is adjusted and caught. Pass 2: one line failed when no run waits, and the check caught it. Two planted faults were missed at first: one no longer fitted the changed line, and for the other the check let the run itself write the file, which ends the wait first; now another run writes it. The first full pass of the planted faults could not be used: it caught 267 of 529. The scripts print now that no folder is set, and `breaks.py` took each such line for the title of a new group of checks. What a check prints is left out of the results now, a check watches that, and the full pass was done again. Pass 1: The context left one open run out while it was built, because one name was used twice in the script; the check caught it. One planted fault, a queue that is not merged, was missed at first because the check looked in the wrong folder; the check is changed and catches it. The full pass missed seven faults. Three older ones no longer fitted, because lines of `page.py` had moved; the lines stand again as the faults know them. One was missed because `CLAUDE.md` named a command twice; it names it once again. Two belong to the table `TESTED.md`, which had no row for the new promises yet.
- **Still open:** Nothing.

## Step 6. Evidence

- **Who:** Claude, with a checker that has a clean context
- **In short:** Pass 7: `/review`, with one more reader; no fault that breaks a promise in a real run; three small faults are planned | Pass 6: read a third time; all three promises are met; four small faults are planned | Pass 5: one serious fault, answered decisions were asked again; back to step 5 | Pass 4: five faults; back to step 5 | Pass 3: the three last fixes are read, and both promises are met | Pass 1: the checker found eight faults and four small ones; back to step 5 | Pass 2: seven faults are fixed; three small things are left; back to step 5
- **What happened:** Pass 7: `/review` read the whole change against main, with one more reader who had a clean context. They found nothing that stops the merge. Pass 6: the checker tried everything again, also with the real older reports, and all three promises are met. Four small faults can wait and are planned (#163, #164, #165, #166). Pass 5: the five faults were fixed, and one of the fixes brought in a new one. Pass 4: a checker with a clean context read the task of the new design and found five faults that break a promise. Pass 3: the checker tried every way a paused run can go on, and compared the reports before and after. All three are fixed. Two small faults can wait and are planned: the page still says that a paused run waits for Charlie (#161), and a table that is written too early counts as answered (#162, closed since, because that part went out with the first design). Pass 2: the checker read the fixes. Seven faults are fixed. Three small things were left. The words on an old pause kept a run silent at step 7 with new questions. A line that only spoke of the pause of other runs counted as a pause. A table that was answered already was told as one that is not written in full. All three are fixed at step 5. Pass 1: a checker with a clean context read the code and tried it in a made-up repo. It found eight faults. The answered questions of step 3 were asked again at step 7. A run that Charlie paused without an abort was not told as paused. Right after an abort the context said that nothing needs Charlie. A folder with older code does not take an old message away. A turn without written questions was silent. When two runs waited, the message changed with the folder that wrote it. Two folders that write at once could bring an answered message back. A crossed arrow was told in wrong words. The four small ones: a file with odd bytes was never replaced, a link that was not filled in was shown, git had no time limit, and three kinds of paths were not hidden. All are fixed but the one on older code: that cannot be fixed here, and it ends when the other runs take in main.
- **Evidence:** The list of the checker, and what step 5 says about each fix.
- **What changed:** See step 5.
- **Problems and fixes:** See step 5.
- **Still open:** The small faults at step 10. The second model of `/review` was not asked, because it costs money.

## Step 7. Real run

- **Who:** Charlie reads the status printout and the real output, and gives the verdict
- **In short:** Pass 3: Charlie: "right, merge yes" | Pass 2: Charlie reads what was delivered and asks for the exact status file | Pass 1: not right: the printout says too little, and Claude Duet needs a setup of its own
- **What happened:** Pass 3: Charlie saw the exact email of the 30 minutes, asked what an agent can read in the file, settled how Claude Duet prints it, and then answered "right, merge yes": the build is right, and the change of the gate's settings may be merged. Pass 2: Charlie read what was delivered and asked for the exact status file of the 30 minutes. Charlie also wrote "Do not parse the dummies.", which can mean the printout or the pause, so nothing was paused and the three made-up tasks go on until Charlie says otherwise. Pass 1: Charlie pasted a first text into Claude Duet. It read the folder, found the message and named both decisions, but it said nothing on what was built. Charlie: "it doesn't work. I want it to be more sepeific".
- **Evidence:** Pass 3: Charlie's message in the chat of 2026-12-27, about 20:05. Pass 1: a picture of the chat with Claude Duet, 2026-12-26, about 13:13.
- **What changed:** The gate's settings on main know the two new files: https://github.com/jcl2018/core/pull/167.
- **Problems and fixes:** None.
- **Still open:** Nothing.

## Step 8. Correction

- **Who:** Charlie says what is wrong; Claude goes back to step 4 or step 2
- **In short:** Pass 2: no correction | Pass 1: two new wants, so back to step 2
- **What happened:** Pass 2: No correction was needed: Charlie called the build right. Pass 1: Charlie: "it should give me a one-time setup for a claude-code-report channel, that shecule a task and ways to one time pull the states files in dropbox", and "it should also have a templated printout. right now it doesn't printout any useful information in the duet chat?" No promise was broken. The wants are new, so the run goes back to step 2.
- **Evidence:** Charlie's message in the chat of 2026-12-26, about 13:15.
- **What changed:** Nothing.
- **Problems and fixes:** None.
- **Still open:** Nothing.

## Step 9. Clean-up

- **Who:** Charlie approves the cuts at step 7; Claude deletes what he approved, brings this report up to date and commits the run on its branch
- **In short:** nothing is cut; the run is committed on its branch
- **What happened:** Nothing is deleted in this run. The files of the first design were already taken out at step 5. Main was taken in, which brought only the new settings of the gate.
- **Evidence:** `TESTED.md`. `git log` on the branch `run/2026-12-26-status-file`.
- **What changed:** This report.
- **Problems and fixes:** None.
- **Still open:** Nothing.
- **Proposed deletions:** None.
- **Breaks caught:** 531 of 532. The one that is missed is the old gap #14, #16.

## Step 10. Ship

- **Who:** Claude, after Charlie's "right" at step 7
- **In short:** `/gstack-ship`: tests pass; the code and the documents read once more; three small faults and one group of weak checks are planned; pull request open
- **What happened:** `/gstack-ship` checked the branch against `main` and ran the test command. Three readers with a clean context worked at the same time: one looked for faults in the code, one compared the documents with the code, and one traced which paths have a check. They found three small faults and one group of weak checks. By the rule in `TESTS.md` a fault that Claude finds after step 7 is planned for another run, so they did not stop this one.
- **Evidence:** The reader of the tests: 39 paths, 22 covered well, 12 weakly and 5 not at all. `python test.py`: "59 of 59 promises pass". All planted faults were tried once more after the last change of words: 531 of 532 are caught.
- **What changed:** This report, `TESTED.md`, three sentences in `CLAUDE.md` and one at the top of `schedule/task.py`. Planned faults #168, #169 and #171; weak checks #170. So 28 faults are planned and 87 weak checks are open, and not the 25 and 86 that Charlie was shown at step 7.
- **Problems and fixes:** The table of what is tested had one row, "The tests, 7", that said fail, because the report was changed after that check had run. The new full pass says pass. During that pass the local main was one commit behind GitHub, so it could not say which older checks changed. The answer of the pass before, "None", is put back by hand, because no check has changed since. The reader of the documents also found a few sentences in this report that were out of date, and they are corrected.
- **Still open:** The findings above. Whether the merge ran is not in this report, because the report is part of the commit that is merged; the pull request shows it.
- **Pull request:** https://github.com/jcl2018/core/pull/172
