# Run report: Status file for Claude Duet

## Summary

- **Goal:** "they will be a proactive agent checking this one, checking the progress, and prompt me the progress. [...] If we simplify the design, it's like every time you meet something, you push the information and pass that to do it."
- **Result:** Charlie tried it with Claude Duet and it is not right yet: the printout says too little, and Claude Duet needs a setup of its own. Two promises are new and one is changed.
- **Files and lines:** New: `duet.py`, 284 lines. Changed: `run.py` (+59), `page.py` (+16), `test.py` (+281), `breaks.py` (+65), and a few lines in `PRINCIPLES.md` and `CLAUDE.md`.
- **Needs Charlie:** The decision below.
- **Now at:** Step 3. Yes
- **Ways back taken:** a fault in its own promises: back to 5 (2 times); the want is new: back to 2 (once)
- **Page:** https://claude.ai/artifact/RzwMpd4Nxo6newE6hTMqpn
- **Checker:** Read again after the last fix
- **Skill questions:** None

| # | Decision | Claude recommends | Why | Reply |
| --- | --- | --- | --- | --- |
| 1 | The promises 1, 3 and 4: a fixed printout, a one-time setup, and a look on your word. Promise 2 stays as it is | Approve | With your try, Claude Duet had to make up its own words. Now it copies a finished printout, and one text sets it up for good | "yes", or the number and what to change |

## The promises of this run

| # | When | What must happen | What must never happen | Mark | Old wording |
| --- | --- | --- | --- | --- | --- |
| 1 | It is your turn: a yes, a verdict, or a question that stops a run | Claude Duet gets one message, and it is the finished printout of promise 4. After your answer it is gone | A message at any other time, such as for a step, a test or a merge, or one that stays after your answer | Changed | It is your turn: a yes, a verdict, or a question that stops a run. A script writes one message for Claude Duet: the run, each decision with my recommendation, and the words to answer with. After your answer it is gone |
| 2 | You ask Claude Duet about anything | The full context lies in the same folder, in plain words: the goal, the promises with old and new words, what was built, what is not covered, each decision with its reasons, the open issues, and where every run stands. It is written again at every step, with the time, and without a message | An answer that needs this chat, a context that is old or half written and looks new, or a decision that is not the one on the page | Unchanged | - |
| 3 | You set up Claude Duet | You make the channel "claude-code-report" there and paste one short text, once. With it Claude Duet reads the setup file in the same folder, plans its own look at the folder, as often as it can, and learns the word "report": then it looks right away | A setup for every run, a text you have to change by hand, or a wait for the next look when you ask | New | - |
| 4 | Claude Duet prints, on your turn or when you say "report" | Always the same form, ready in the file and copied word for word: what needs you and the words to answer with, what you get, what is not covered, where the run stands and what comes next, one line for each other run, the link and the time | A printout in Claude Duet's own words, one that leaves out what you get or what to decide, or an empty "nothing has changed" | New | - |

## The pictures of this run

### Only when it is your turn, and always the full context

Promises: 1, 2, 4

| Place | Icon | Name | Note | Look |
| --- | --- | --- | --- | --- |
| a1 | play | A run moves | any step | claude |
| a2 | pen | A script | writes both | claude |
| a3 | doc | Full context | at every step | store |
| b1 | person | You | answer here | you |
| b2 | gate | Printout | only on your turn | store |
| b3 | eye | Claude Duet | any account | plain |

| From | To | Word | Look |
| --- | --- | --- | --- |
| a1 | a2 | - | good |
| a2 | a3 | - | good |
| a2 | b2 | - | good |
| b2 | b3 | - | good |
| a3 | b3 | looks up | good |
| b3 | b1 | tells you | good |
| b1 | a1 | - | good |

| Mark | Where | What it says | Result |
| --- | --- | --- | --- |
| 1 | a2>b2 | When a run needs your yes, your verdict or an answer, a message is written. | pass |
| 2 | b2 | At any other step, and after a merge, no message is written. | pass |
| 3 | b2>b3 | The message is the finished printout, and Claude Duet copies it. | planned |
| 4 | b2>b3 | After your answer the message is gone. | pass |
| 5 | a2>a3 | At every step the context is written again, with the time. A reader never sees half of it. | pass |
| 6 | a3 | The context has the promises, what was built, what is not covered, the reasons and the state of every run. | pass |
| 7 | a2>a3 | When the folder cannot be written, the run goes on, and the page says since when the files are old. | pass |
| 8 | a3 | No path of this computer, e-mail address, key, block of code or test case is in it. | pass |

### Set up once, then ask any time

Promises: 3, 4

| Place | Icon | Name | Note | Look |
| --- | --- | --- | --- | --- |
| a1 | person | You | paste one text | you |
| a2 | eye | Claude Duet | in its own channel | plain |
| a3 | doc | Setup file | in your Dropbox | store |
| b1 | ask | "report" | any time you want | you |
| b2 | play | Hourly look | by itself | plain |
| c1 | page | Printout | always one form | claude |
| c2 | doc | Status files | in your Dropbox | store |

| From | To | Word | Look |
| --- | --- | --- | --- |
| a1 | a2 | once | good |
| a2 | a3 | reads | good |
| a2 | b2 | plans | good |
| b1 | c1 | right away | good |
| b2 | c2 | - | good |
| c2 | c1 | - | good |

| Mark | Where | What it says | Result |
| --- | --- | --- | --- |
| 9 | a1>a2 | One text for one channel, and never again for a new run. | planned |
| 10 | a2>b2 | Claude Duet looks as often as it can. Today that is once an hour. | planned |
| 11 | b1>c1 | You say "report", and it looks and prints at once. | planned |
| 12 | c1 | What needs you, what you get, what is not covered, what comes next, the other runs. | planned |
| 13 | c2>c1 | The printout is ready in the file and is copied word for word. | planned |

## What was delivered

| Promise | New test case | It would catch | Result |
| --- | --- | --- | --- |
| 1 | A run comes to step 3, to step 7, and to an abort that needs an answer: each time a message is there | A turn of Charlie that Claude Duet does not hear of | pass |
| 1 | The same run goes through every other step, a part of a step, a page, a pause and its end: no message, also with the table of decisions still in the report | A message at any other time | pass |
| 1 | The message has every decision with the advice, the reason and the reply, and the same words are on the page. With two runs that wait it is about the one that has waited longest, whichever folder writes it, and names the other in one line | A half message, or one that says something else than the page | pass |
| 1 | Charlie answers and the run moves on: the message is gone. The answered questions do not come back at the next stop, and not when two folders write at once | A question that Charlie has already answered | pass |
| 2 | At a step, a part, a wait and a page the context is written again with the time, also while Dropbox holds the file open twice. The old file stays whole until the new one is ready | An old or half written context that looks new | pass |
| 2 | An open run is there with everything Charlie may ask about, a paused and a finished one with one line each, and a broken report is named. The line of a paused run has its goal, its step and the words on the pause | A question that Claude Duet cannot answer without the chat | pass |
| 2 | The folder is held open for good, is gone, or is not set: the step is done, and the page and the scripts say so and since when | A run that stops because of Dropbox, or old files that nobody notices | pass |
| 2 | A path, an e-mail address, a key, a block of code and a test case in a report do not get into the context | Private things in the folder | pass |

| # | Promise | What was built | Not covered |
| --- | --- | --- | --- |
| 1 | A message only when it is Charlie's turn, and gone after the answer | `duet.py` writes `message.md` from the table of decisions, the same words as on the page. `run.py` calls it at every step and `page.py` with every page. After the answer the script takes its own file away, and the log keeps a mark of the answered table, so that it is not asked again | The folders of the other open runs have older code: a message about such a run stays until a folder with this code writes again, and that ends when those runs take in main. A stop that was answered before this code is not marked as answered. A plan that has no folder of its own yet gives no message; that comes with the run "The run queue". How often Claude Duet looks is set there |
| 2 | The full context in plain words, always up to date | `duet.py` writes `context.md`: what core is, how Claude Duet should act, every open run in full, the open issues by kind, and one line for each other run, also a paused one. The page and the scripts say when the files are old and since when, and when it is Charlie's turn but the questions are not written yet | The counts of the open issues are from the last time a script counted them; the links show the issues of now. The filter for private things is a light one. The queue is not there yet; it joins by itself when main holds it. A plan that has no folder of its own yet, a draft, is not in the context; that comes with the run "The run queue" |

- **Totals:** 58 of 58 promises pass, 2 of them new. 533 of 534 planted faults are caught, 63 of them new. The one miss is an old gap that you know (#14, #16). The tests grew by 342 lines, and what they test by 355.
- **For accepting:** It is one small script and two calls. The message has the words of the page and nothing else. Both files were written into the real folder and read the way Claude Duet reads them. Nothing that goes wrong there can stop a run.
- **Against accepting:** Nobody has tried it with Claude Duet itself yet. The context is long: about 25 thousand signs with one open run, and it was 60 thousand with four.
- **Faults not fixed:** [22 planned](https://github.com/jcl2018/core/issues?q=is%3Aissue%20is%3Aopen%20author%3Ajcl2018%20label%3Afault%20-label%3Aaccepted), [11 accepted](https://github.com/jcl2018/core/issues?q=is%3Aissue%20is%3Aopen%20author%3Ajcl2018%20label%3Afault%20label%3Aaccepted)
- **Weak checks:** [86 open](https://github.com/jcl2018/core/issues?q=is%3Aissue%20is%3Aopen%20author%3Ajcl2018%20label%3A%22weak%20check%22)
- **Rests on Claude:** [22 things no script can see](https://github.com/jcl2018/core/issues?q=is%3Aissue%20is%3Aopen%20author%3Ajcl2018%20label%3A%22rests%20on%20Claude%22)
- **Warnings passed:** Planted faults: 534 of 400 faults, 134 more; Time for all checks: 93.5 of 30 seconds, 63.5 more
- **Short list:** The tests, 1: drop, because no promise carries the mark "must never break"; the other proposals are the ones in the run "Tidy up older promises", so nothing new is asked here

## Step 1. Goal

- **Who:** Charlie
- **In short:** one status file in Dropbox; Claude Duet reads it and tells Charlie; Charlie answers in this chat
- **What happened:** Charlie asked for an agent outside of this session that checks the progress and tells him: "right now a lot of things need to accept by me, which is okay, and later I will use Claude Code to handle my situation." It is Claude Duet, "From another account even". Then Charlie made it simpler: "every time you meet something, you push the information and pass that to do it. You can use Dropbox", "and I will always come back to you to finish the stuff."
- **Evidence:** Charlie's messages in the chat of 2026-12-25.
- **What changed:** Nothing.
- **Problems and fixes:** None.
- **Still open:** Nothing.

## Step 2. Promises

- **Who:** Claude
- **In short:** Pass 2: a fixed printout, a one-time setup, and a look on Charlie's word | Pass 1: two promises: a message only on Charlie's turn, and the full context always
- **What happened:** Pass 2: Charlie tried it with Claude Duet and wants it "to be more sepeific". Promises 3 and 4 are new, promise 1 now names the printout, and promise 2 stays. Pass 1: Claude drafted five promises, and two are left. The first design with a pull and a push over the internet is left out: one file in Dropbox is enough. On 2026-12-26 Charlie put this run first: "i actually want that duet one to be delivered first move it to the top of the queue pause all other ones". So it is built before the run queue, and promise 2 says when the queue joins the file. Then Charlie said: "i don't want to read info from chat anymore it's very pressure i want to mainly relly on the duet and the artifact". Promise 5 keeps the chat short. Charlie then gave the rule for the messages: "the duet only receive message when I need to get update in the current user loop. but it should have the full context. meaning I can just ask duet if I need some clarificaiton". Promises 1 and 2 say that now. About the other three Charlie asked: "are they necessary?" They are not. Nothing is built that reads an answer from Dropbox, the reports are searched for private things before they are committed, and the short chat goes to the run "Tidy up older promises", because it changes three older promises.
- **Evidence:** The table below. The columns Script and Checker are filled in at steps 5 and 6.
- **What changed:** Nothing.
- **Problems and fixes:** None.
- **Still open:** How often Claude Duet looks at the file is set in Claude Duet, not here.

| # | Promise | Script | Checker |
| --- | --- | --- | --- |
| 1 | Claude Duet gets a message only when it is Charlie's turn: at step 3, at step 7, or when a run is aborted and cannot go on without an answer. The message is the finished printout of promise 4. After the answer it is gone. No other step, test or merge writes one. | not built yet | not read yet |
| 2 | The same folder holds the full context in plain words, so that Claude Duet can answer Charlie's questions without the chat: for every open run its goal, its promises with the old and the new words, what was built, what is not covered, each decision with its reasons and the ones already answered, and the open issues by kind; and one line for every other run, also a paused one. A script writes it again at every step, without a message. It says when it was written, and a reader never sees half of it. The queue in its order joins it when the run "The run queue" is merged. | pass | met after the last fix |
| 3 | Charlie sets up Claude Duet once: they make the channel "claude-code-report" there and paste one short text. A script keeps the setup file in the same folder. It tells Claude Duet to plan its own look at the folder, as often as it can, to say something only when there is a message, and to look right away when Charlie says "report". Nothing in it changes from run to run. | not built yet | not read yet |
| 4 | The printout always has the same form, and a script writes it ready into the folder, so that Claude Duet copies it word for word: what needs Charlie with the recommendation and the words to answer with; what Charlie gets, from the promises of the run; what is not covered; where the run stands and what comes next; one line for each other run; the link and the time. When nothing needs Charlie, "report" prints the same form, and its first line says so. | not built yet | not read yet |

## Step 3. Yes

- **Who:** Charlie
- **In short:** Pass 1: "yes, start building"
- **What happened:** Waiting for Charlie's yes to promises 1, 3 and 4. Pass 1: Charlie looked at five promises, asked about three of them: "are they necessary?", and kept two. To those two and the folder "Core status" in Dropbox, under 06_Projects, he said: "yes, start building".
- **Evidence:** Charlie's message in the chat of 2026-12-26, about 10:28.
- **What changed:** Nothing.
- **Problems and fixes:** None.
- **Still open:** Nothing.

## Step 4. Tests fail first

- **Who:** Claude
- **In short:** two new checks, one for each promise; both failed first
- **What happened:** Claude wrote a check for each promise in a new group, "Claude Duet", in `test.py`. The checks work in a made-up repo with a folder of its own, so they never write into the real folder. Both failed, first on the missing rules, and after the rules were written on the missing script.
- **Evidence:** Before the rules: "PRINCIPLES.md does not say when the message is there, or CLAUDE.md does not say where the folder is set"; "PRINCIPLES.md does not say: the full context". With the rules in place: "no script writes a message for Claude Duet"; "no script writes the full context for Claude Duet".
- **What changed:** `test.py`, and the rules in `PRINCIPLES.md` and `CLAUDE.md`.
- **Problems and fixes:** None.
- **Still open:** Nothing.

## Step 5. Build

- **Who:** Claude
- **In short:** Pass 1: one small script writes both files; it was run for real and read; 58 of 58 promises pass; 514 of 515 planted faults are caught | Pass 2: what the checker found is fixed; 58 of 58 promises pass; 528 of 529 planted faults are caught | Pass 3: three small things from the second reading are fixed; 58 of 58 promises pass; 533 of 534 planted faults are caught
- **What happened:** Pass 3: the second reading found three small things, and Claude went back to step 5 again. The words on a pause that were left in the summary silenced a real stop; now `run.py` takes them out when the run moves to a step, and a part, a wait or a page leaves them in. Only a line that begins with "Nothing: Charlie paused this run" is a pause. When the questions in the report were answered already, the context and the scripts say that, and not that they are not written in full. Pass 2: the checker found eight faults and four small ones, and Claude went back to step 5. The answered questions of step 3 came back at step 7; now the log keeps a mark of the table that was answered, and the same table is not asked again. A paused run is one that says so in its summary, aborted or not; it has one line, and that line says that its result is older. After an abort and after the answer to it the files are written when the summary is changed, and not before. When it is Charlie's turn and the questions are not written in full, the context, the page and the scripts say so. When several runs wait for Charlie, the message is about the one that has waited longest. Right before a file is put, the reports are read again, and once more after it. A crossed arrow is told as "is blocked at". A file with odd bytes is replaced, a link that is not filled in is left out, git gets five seconds, and three more kinds of paths are hidden. Pass 1: Claude built `duet.py`. `run.py` calls it at the end of every step, and `page.py` each time the page is built. The folder comes from the settings of git on this computer and is never committed. Three choices are Claude's. After the answer the message file is taken away, and not replaced by one that says "Nothing needs you now": Claude Duet speaks up when the file is there, so a file that is always there could be taken for a message. The script takes away only the two files that it writes itself. A message that says nothing new is not written again, so an old one never looks new. An abort now writes in the summary that an answer is needed, so that only a run that Charlie paused on purpose says "Nothing". Then both files were written into the real folder and read: the promises stood there twice, the open issues four times with different counts, and answered decisions still asked for an answer. All three are fixed.
- **Evidence:** Pass 3: before the fixes the check on the message failed, one after the other, with "at step 7 the table that Charlie answered at step 3 is asked again, or nobody says that the new questions are missing", "a run that goes on still says that Charlie paused it" and "words about the pause of other runs count as a pause of this one". With the fixes: "58 of 58 promises pass." A full pass of all planted faults took 13 minutes: 533 of 534 are caught. Every one of the 58 checks also passes when it runs alone. Pass 2: before the fixes the two checks failed with "with two runs that wait the message is not about the one that waited longest, or does not name the other in one line" and "the line of a paused run does not say its goal, its step, the words on the pause, and that its result is older". Each check stops at its first fault; for the rest a planted fault shows that the check fails without the fix. With the fixes: "58 of 58 promises pass." A second full pass of all planted faults took 12 minutes: 528 of 529 are caught, and the one that is missed is the old gap "`CLAUDE.md` numbers a round in words". `TESTED.md` is written by that pass, and nothing in it is patched. Every one of the 58 checks also passes when it runs alone. Pass 1: "58 of 58 promises pass." One pass of all planted faults: 515 faults in 11 minutes, and 508 were caught. Six of the seven missed ones were tried again alone and are caught; the last one is the old gap "`CLAUDE.md` numbers a round in words". Their rows, the counts and the lines on how much the tests grew were put into `TESTED.md` by a script from what these tries showed, and not by a second full pass. Every one of the 58 checks also passes when it runs alone. A run of all checks did not touch the real folder: the time of the file there stayed the same.
- **Gate:** Refused: the new file `duet.py` (asked at step 7)
- **What changed:** New: `duet.py` 284 lines. `run.py` 800 lines (59 added, 3 removed), `page.py` 1158 lines (16 added, 6 removed), `test.py` 3341 lines (281 added, 2 removed), `breaks.py` 1028 lines (65 added, 2 removed), `PRINCIPLES.md` 227 lines (4 added, 0 removed), `CLAUDE.md` 17 lines (1 added, 0 removed). New: the numbers of the tests of this run.
- **Problems and fixes:** Pass 3: one older planted fault no longer fitted a line of `run.py` that had moved; it is adjusted and caught. Pass 2: one line failed when no run waits, and the check caught it. Two planted faults were missed at first: one no longer fitted the changed line, and for the other the check let the run itself write the file, which ends the wait first; now another run writes it. The first full pass of the planted faults could not be used: it caught 267 of 529. The scripts print now that no folder is set, and `breaks.py` took each such line for the title of a new group of checks. What a check prints is left out of the results now, a check watches that, and the full pass was done again. Pass 1: The context left one open run out while it was built, because one name was used twice in the script; the check caught it. One planted fault, a queue that is not merged, was missed at first because the check looked in the wrong folder; the check is changed and catches it. The full pass missed seven faults. Three older ones no longer fitted, because lines of `page.py` had moved; the lines stand again as the faults know them. One was missed because `CLAUDE.md` named a command twice; it names it once again. Two belong to the table `TESTED.md`, which had no row for the new promises yet.
- **Still open:** main has to name `duet.py` twice in `.gstack/pregate.json`, under `strays` and under `dependencies`. This run does not change that file, because the gate reads it only from main.

## Step 6. Evidence

- **Who:** Claude, with a checker that has a clean context
- **In short:** Pass 3: the three last fixes are read, and both promises are met | Pass 1: the checker found eight faults and four small ones; back to step 5 | Pass 2: seven faults are fixed; three small things are left; back to step 5
- **What happened:** Pass 3: the checker tried every way a paused run can go on, and compared the reports before and after. All three are fixed. Two small faults can wait and are planned: the page still says that a paused run waits for Charlie (#161), and a table that is written too early counts as answered (#162). Pass 2: the checker read the fixes. Seven faults are fixed. Three small things were left. The words on an old pause kept a run silent at step 7 with new questions. A line that only spoke of the pause of other runs counted as a pause. A table that was answered already was told as one that is not written in full. All three are fixed at step 5. Pass 1: a checker with a clean context read the code and tried it in a made-up repo. It found eight faults. The answered questions of step 3 were asked again at step 7. A run that Charlie paused without an abort was not told as paused. Right after an abort the context said that nothing needs Charlie. A folder with older code does not take an old message away. A turn without written questions was silent. When two runs waited, the message changed with the folder that wrote it. Two folders that write at once could bring an answered message back. A crossed arrow was told in wrong words. The four small ones: a file with odd bytes was never replaced, a link that was not filled in was shown, git had no time limit, and three kinds of paths were not hidden. All are fixed but the one on older code: that cannot be fixed here, and it ends when the other runs take in main.
- **Evidence:** The list of the checker, and what step 5 says about each fix.
- **What changed:** See step 5.
- **Problems and fixes:** See step 5.
- **Still open:** Claude Duet itself has not read the files yet, and nobody has seen how fast Dropbox brings them to another account.

## Step 7. Real run

- **Who:** Charlie reads the status printout and the real output, and gives the verdict
- **In short:** Pass 1: not right: the printout says too little, and Claude Duet needs a setup of its own
- **What happened:** Pass 1: Charlie pasted a first text into Claude Duet. It read the folder, found the message and named both decisions, but it said nothing on what was built. Charlie: "it doesn't work. I want it to be more sepeific".
- **Evidence:** A picture of the chat with Claude Duet, 2026-12-26, about 13:13.
- **What changed:** Nothing.
- **Problems and fixes:** None.
- **Still open:** Nothing.

## Step 8. Correction

- **Who:** Charlie says what is wrong; Claude goes back to step 4 or step 2
- **In short:** Pass 1: two new wants, so back to step 2
- **What happened:** Pass 1: Charlie: "it should give me a one-time setup for a claude-code-report channel, that shecule a task and ways to one time pull the states files in dropbox", and "it should also have a templated printout. right now it doesn't printout any useful information in the duet chat?" No promise was broken. The wants are new, so the run goes back to step 2.
- **Evidence:** Charlie's message in the chat of 2026-12-26, about 13:15.
- **What changed:** Nothing.
- **Problems and fixes:** None.
- **Still open:** Nothing.

## Step 9. Clean-up

- **Who:** Charlie approves the cuts at step 7; Claude deletes what he approved, brings this report up to date and commits the run on its branch
- **In short:** -
- **What happened:** Waiting for Charlie's verdict at step 7.
- **Evidence:** None yet.
- **What changed:** Nothing.
- **Problems and fixes:** None.
- **Still open:** Nothing.
- **Proposed deletions:** None yet.
- **Breaks caught:** None yet.

## Step 10. Ship

- **Who:** Claude, after Charlie's "right" at step 7
- **In short:** -
- **What happened:** Waiting for Charlie's verdict at step 7.
- **Evidence:** None yet.
- **What changed:** Nothing.
- **Problems and fixes:** None.
- **Still open:** Nothing.
- **Pull request:** None yet.
