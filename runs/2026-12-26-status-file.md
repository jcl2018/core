# Run report: Status file for Claude Duet

## Summary

- **Goal:** "they will be a proactive agent checking this one, checking the progress, and prompt me the progress. [...] If we simplify the design, it's like every time you meet something, you push the information and pass that to do it."
- **Result:** The two promises are built. A script keeps a message, only on your turn, and the full context for Claude Duet. The checker reads it next.
- **Files and lines:** New: `duet.py`, 237 lines. Changed: `run.py` (+18), `page.py` (+22), `test.py` (+213), `breaks.py` (+46), and a few lines in `PRINCIPLES.md` and `CLAUDE.md`.
- **Needs Charlie:** Nothing until step 7.
- **Now at:** Step 6. Evidence
- **Ways back taken:** None
- **Page:** https://claude.ai/artifact/RzwMpd4Nxo6newE6hTMqpn
- **Checker:** Not read yet
- **Skill questions:** None

## The promises of this run

| # | When | What must happen | What must never happen | Mark | Old wording |
| --- | --- | --- | --- | --- | --- |
| 1 | It is your turn: a yes, a verdict, or a question that stops a run | A script writes one message for Claude Duet: the run, each decision with my recommendation, and the words to answer with. After your answer it is gone | A message at any other time, such as for a step, a test or a merge, or one that stays after your answer | New | - |
| 2 | You ask Claude Duet about anything | The full context lies in the same folder, in plain words: the goal, the promises with old and new words, what was built, what is not covered, each decision with its reasons, the open issues, and where every run stands. It is written again at every step, with the time, and without a message | An answer that needs this chat, a context that is old or half written and looks new, or a decision that is not the one on the page | New | - |

## The pictures of this run

### Only when it is your turn, and always the full context

Promises: 1, 2

| Place | Icon | Name | Note | Look |
| --- | --- | --- | --- | --- |
| a1 | play | A run moves | any step | claude |
| a2 | pen | A script | writes both | claude |
| a3 | doc | Full context | at every step | store |
| b1 | person | You | answer here | you |
| b2 | gate | Message | only on your turn | store |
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
| 3 | b2>b3 | The message has the same decisions as the page, my advice and the words to answer with. | pass |
| 4 | b2>b3 | After your answer the message is gone. | pass |
| 5 | a2>a3 | At every step the context is written again, with the time. A reader never sees half of it. | pass |
| 6 | a3 | The context has the promises, what was built, what is not covered, the reasons and the state of every run. | pass |
| 7 | a2>a3 | When the folder cannot be written, the run goes on, and the page says since when the files are old. | pass |
| 8 | a3 | No path of this computer, e-mail address, key, block of code or test case is in it. | pass |

## What was delivered

| Promise | New test case | It would catch | Result |
| --- | --- | --- | --- |
| 1 | A run comes to step 3, to step 7, and to an abort that needs an answer: each time a message is there | A turn of Charlie that Claude Duet does not hear of | pass |
| 1 | The same run goes through every other step, a part of a step, a page, a pause and its end: no message, also with the table of decisions still in the report | A message at any other time | pass |
| 1 | The message has every decision with the advice, the reason and the reply, and the same words are on the page. With two runs that wait it is about the one the page opens on, and names the other in one line | A half message, or one that says something else than the page | pass |
| 1 | Charlie answers and the run moves on: the message is gone | A question that Charlie has already answered | pass |
| 2 | At a step, a part, a wait and a page the context is written again with the time, also while Dropbox holds the file open twice. The old file stays whole until the new one is ready | An old or half written context that looks new | pass |
| 2 | An open run is there with everything Charlie may ask about, a paused and a finished one with one line each, and a broken report is named | A question that Claude Duet cannot answer without the chat | pass |
| 2 | The folder is held open for good, is gone, or is not set: the step is done, and the page says so and since when | A run that stops because of Dropbox, or old files that nobody notices | pass |
| 2 | A path, an e-mail address, a key, a block of code and a test case in a report do not get into the context | Private things in the folder | pass |

| # | Promise | What was built | Not covered |
| --- | --- | --- | --- |
| 1 | A message only when it is Charlie's turn, and gone after the answer | `duet.py` writes `message.md` from the table of decisions, the same words as on the page. `run.py` calls it at every step and `page.py` with every page. After the answer the script takes its own file away | A run that comes back to step 7 with the old table of decisions still in its report has the old question in the message until Claude writes the new one. The runs that are open now write a message only when they have taken in this code. How often Claude Duet looks is set there |
| 2 | The full context in plain words, always up to date | `duet.py` writes `context.md`: what core is, how Claude Duet should act, every open run in full, the open issues by kind, and one line for each other run. The page says when the files are old and since when | The counts of the open issues are from the last time a script counted them; the links show the issues of now. The filter for private things is a light one. The queue is not there yet; it joins by itself when main holds it |

- **Totals:** 58 of 58 promises pass, 2 of them new. 514 of 515 planted faults are caught, 44 of them new. The one miss is an old gap that you know (#14, #16). The tests grew by 257 lines, and what they test by 273.
- **For accepting:** It is one small script and two calls. The message has the words of the page and nothing else. Both files were written into the real folder and read the way Claude Duet reads them. Nothing that goes wrong there can stop a run.
- **Against accepting:** Nobody has tried it with Claude Duet itself yet. The context is long, about 60 thousand signs with four open runs.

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
- **In short:** two promises: a message only on Charlie's turn, and the full context always
- **What happened:** Claude drafted five promises, and two are left. The first design with a pull and a push over the internet is left out: one file in Dropbox is enough. On 2026-12-26 Charlie put this run first: "i actually want that duet one to be delivered first move it to the top of the queue pause all other ones". So it is built before the run queue, and promise 2 says when the queue joins the file. Then Charlie said: "i don't want to read info from chat anymore it's very pressure i want to mainly relly on the duet and the artifact". Promise 5 keeps the chat short. Charlie then gave the rule for the messages: "the duet only receive message when I need to get update in the current user loop. but it should have the full context. meaning I can just ask duet if I need some clarificaiton". Promises 1 and 2 say that now. About the other three Charlie asked: "are they necessary?" They are not. Nothing is built that reads an answer from Dropbox, the reports are searched for private things before they are committed, and the short chat goes to the run "Tidy up older promises", because it changes three older promises.
- **Evidence:** The table below. The columns Script and Checker are filled in at steps 5 and 6.
- **What changed:** Nothing.
- **Problems and fixes:** None.
- **Still open:** How often Claude Duet looks at the file is set in Claude Duet, not here.

| # | Promise | Script | Checker |
| --- | --- | --- | --- |
| 1 | Claude Duet gets a message only when it is Charlie's turn: at step 3, at step 7, or when a run is aborted and cannot go on without an answer. The message holds the run, each decision with Claude's recommendation, the reply that accepts it, and the link to the page. After the answer it is gone. No other step, test or merge writes one. | pass | not read yet |
| 2 | The same folder holds the full context in plain words, so that Claude Duet can answer Charlie's questions without the chat: for every open run its goal, its promises with the old and the new words, what was built, what is not covered, each decision with its reasons and the ones already answered, and the open issues by kind; and one line for every other run, also a paused one. A script writes it again at every step, without a message. It says when it was written, and a reader never sees half of it. The queue in its order joins it when the run "The run queue" is merged. | pass | not read yet |

## Step 3. Yes

- **Who:** Charlie
- **In short:** "yes, start building"
- **What happened:** Charlie looked at five promises, asked about three of them: "are they necessary?", and kept two. To those two and the folder "Core status" in Dropbox, under 06_Projects, he said: "yes, start building".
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
- **In short:** one small script writes both files; it was run for real and read; 58 of 58 promises pass; 514 of 515 planted faults are caught
- **What happened:** Claude built `duet.py`. `run.py` calls it at the end of every step, and `page.py` each time the page is built. The folder comes from the settings of git on this computer and is never committed. Three choices are Claude's. After the answer the message file is taken away, and not replaced by one that says "Nothing needs you now": Claude Duet speaks up when the file is there, so a file that is always there could be taken for a message. The script takes away only the two files that it writes itself. A message that says nothing new is not written again, so an old one never looks new. An abort now writes in the summary that an answer is needed, so that only a run that Charlie paused on purpose says "Nothing". Then both files were written into the real folder and read: the promises stood there twice, the open issues four times with different counts, and answered decisions still asked for an answer. All three are fixed.
- **Evidence:** "58 of 58 promises pass." One pass of all planted faults: 515 faults in 11 minutes, and 508 were caught. Six of the seven missed ones were tried again alone and are caught; the last one is the old gap "`CLAUDE.md` numbers a round in words". Their rows, the counts and the lines on how much the tests grew were put into `TESTED.md` by a script from what these tries showed, and not by a second full pass. Every one of the 58 checks also passes when it runs alone. A run of all checks did not touch the real folder: the time of the file there stayed the same.
- **Gate:** Refused: the new file `duet.py` is not in the settings of the gate on main, neither as an intentional file nor with a test lane (asked at step 7)
- **What changed:** New: `duet.py` 237 lines. `run.py` 760 lines (18 added, 2 removed), `page.py` 1163 lines (22 added, 7 removed), `test.py` 3275 lines (213 added, 0 removed), `breaks.py` 1009 lines (46 added, 2 removed), `PRINCIPLES.md` 227 lines (4 added, 0 removed), `CLAUDE.md` 17 lines (1 added, 0 removed). New: the numbers of the tests of this run.
- **Problems and fixes:** The context left one open run out while it was built, because one name was used twice in the script; the check caught it. One planted fault, a queue that is not merged, was missed at first because the check looked in the wrong folder; the check is changed and catches it. The full pass missed seven faults. Three older ones no longer fitted, because lines of `page.py` had moved; the lines stand again as the faults know them. One was missed because `CLAUDE.md` named a command twice; it names it once again. Two belong to the table `TESTED.md`, which had no row for the new promises yet.
- **Still open:** main has to name `duet.py` twice in `.gstack/pregate.json`, under `strays` and under `dependencies`. This run does not change that file, because the gate reads it only from main.

## Step 6. Evidence

- **Who:** Claude, with a checker that has a clean context
- **In short:** -
- **What happened:** Waiting for step 5.
- **Evidence:** None yet.
- **What changed:** Nothing.
- **Problems and fixes:** None.
- **Still open:** Nothing.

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
- **What happened:** No correction yet. Waiting for Charlie's verdict at step 7.
- **Evidence:** None yet.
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
