# Run report: Status file for Claude Duet

## Summary

- **Goal:** "they will be a proactive agent checking this one, checking the progress, and prompt me the progress. [...] If we simplify the design, it's like every time you meet something, you push the information and pass that to do it."
- **Result:** Charlie approved the two promises. The build has started.
- **Files and lines:** None yet.
- **Needs Charlie:** Nothing until step 7.
- **Now at:** Step 4. Tests fail first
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
| 1 | a2>b2 | When a run needs your yes, your verdict or an answer, a message is written. | planned |
| 2 | b2 | At any other step, and after a merge, no message is written. | planned |
| 3 | b2>b3 | The message has the same decisions as the page, my advice and the words to answer with. | planned |
| 4 | b2>b3 | After your answer the message is gone. | planned |
| 5 | a2>a3 | At every step the context is written again, with the time. A reader never sees half of it. | planned |
| 6 | a3 | The context has the promises, what was built, what is not covered, the reasons and the state of every run. | planned |

## What was delivered

| Promise | New test case | It would catch | Result |
| --- | --- | --- | --- |

| # | Promise | What was built | Not covered |
| --- | --- | --- | --- |

- **Totals:** Not yet
- **For accepting:** Not yet
- **Against accepting:** Not yet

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
| 1 | Claude Duet gets a message only when it is Charlie's turn: at step 3, at step 7, or when a run is aborted and cannot go on without an answer. The message holds the run, each decision with Claude's recommendation, the reply that accepts it, and the link to the page. After the answer it is gone. No other step, test or merge writes one. | not built yet | not read yet |
| 2 | The same folder holds the full context in plain words, so that Claude Duet can answer Charlie's questions without the chat: for every open run its goal, its promises with the old and the new words, what was built, what is not covered, each decision with its reasons and the ones already answered, and the open issues by kind; and one line for every other run, also a paused one. A script writes it again at every step, without a message. It says when it was written, and a reader never sees half of it. The queue in its order joins it when the run "The run queue" is merged. | not built yet | not read yet |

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
- **In short:** -
- **What happened:** Not started yet: the first pass is being written.
- **Evidence:** None yet.
- **What changed:** Nothing.
- **Problems and fixes:** None.
- **Still open:** Nothing.

## Step 5. Build

- **Who:** Claude
- **In short:** -
- **What happened:** Waiting for step 4.
- **Evidence:** None yet.
- **Gate:** Not asked yet
- **What changed:** Nothing.
- **Problems and fixes:** None.
- **Still open:** Nothing.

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
- **What happened:** Waiting for Charlie's verdict at step 7.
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
