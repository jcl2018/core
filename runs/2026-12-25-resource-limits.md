# Run report: Resource limits for this computer

## Summary

- **Goal:** "start another run to add 2 more actually some resource requirements to the rail, for example memory or CPU. Help me figure out what necessary resources you need based on the the machine performance."
- **Result:** Charlie approved the four promises, with 90% for the processor and 90% for the memory. The build has started.
- **Files and lines:** Counted at step 7.
- **Needs Charlie:** Nothing until step 7.
- **Now at:** Step 5. Build
- **Ways back taken:** None
- **Page:** https://claude.ai/artifact/RzwMpd4Nxo6newE6hTMqpn
- **Checker:** Not read yet
- **Skill questions:** None

## The promises of this run

| # | When | What must happen | What must never happen | Mark | Old wording |
| --- | --- | --- | --- | --- | --- |
| 1 | Work runs on Charlie's computer | Two lines in the list of guardrails say how much of the processor and of the memory may be in use. A script measures both, over all programs | A number that Claude types, or a line that Charlie did not give | New | - |
| 2 | Heavy work is about to start: all checks, the planted faults, a browser or a new builder | It starts only while both are under their limits. At a limit it waits, and goes on by itself when there is room | A run that is aborted because the computer is busy, or work that Charlie has to start again | New | - |
| 3 | Something waits for the computer | The log says so, the page shows what waits and since when, and both bars stand with the other guardrails | Waiting that uses up the three hours of a run, or a run that stands still while nobody knows why | New | - |
| 4 | The planted faults are tried | Several are tried at once, as many as the limits allow, and Charlie's own programs go first | Another result than one after the other, or a computer that is slow for Charlie | New | - |

## The pictures of this run

### Heavy work waits for room

Promises: 1, 2, 3

| Place | Icon | Name | Note | Look |
| --- | --- | --- | --- | --- |
| a1 | play | Heavy work | wants to start | claude |
| a2 | gate | Room? | measured now | claude |
| a3 | check | It starts | in any run | claude |
| b1 | list | Your list | 90% and 90% | you |
| b2 | stop | It waits | not aborted | bad |
| b3 | page | The page | what waits, why | claude |

| From | To | Word | Look |
| --- | --- | --- | --- |
| a1 | a2 | - | good |
| b1 | a2 | - | good |
| a2 | a3 | yes | good |
| a2 | b2 | no | bad |
| b2 | b3 | - | good |

| Mark | Where | What it says | Result |
| --- | --- | --- | --- |
| 1 | a3 | With both under their limit the work starts at once. | planned |
| 2 | a2>b2 | With one at its limit the work waits, and starts when there is room. | planned |
| 3 | b2 | An hour of waiting adds nothing to the work time of the run. | planned |
| 4 | b2>b3 | The page names what waits and since when. | planned |
| 5 | b1>a2 | A number that is not the last one you gave fails. | planned |

### Planted faults side by side

Promises: 4

| Place | Icon | Name | Note | Look |
| --- | --- | --- | --- | --- |
| a1 | flask | Planted faults | 306 of them | claude |
| a2 | blocks | Side by side | as room allows | claude |
| a3 | count | One table | same result | claude |
| b2 | person | Your programs | go first | you |

| From | To | Word | Look |
| --- | --- | --- | --- |
| a1 | a2 | - | good |
| a2 | a3 | - | good |
| b2 | a2 | - | good |

| Mark | Where | What it says | Result |
| --- | --- | --- | --- |
| 6 | a2>a3 | Side by side gives the same table as one after the other. | planned |
| 7 | b2>a2 | While you use the computer, fewer are tried at once. | planned |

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
- **In short:** limits for the computer itself: memory and processor; Claude proposes the numbers
- **What happened:** Charlie raised the number of open runs from 2 to 4 and asked for limits on the computer itself in the same message: "start another run to add 2 more actually some resource requirements to the rail, for example memory or CPU."
- **Evidence:** Charlie's messages in the chat of 2026-12-25.
- **What changed:** Nothing.
- **Problems and fixes:** None.
- **Still open:** Nothing.

## Step 2. Promises

- **Who:** Claude
- **In short:** four promises; two new limits, measured on this computer; heavy work waits instead of an abort
- **What happened:** Claude measured the computer while two agents and the planted faults were working, and drafted four promises from it. Left out: a limit on disk space, because a try takes some megabytes and 36 GB are free; and a limit on the graphics card, because nothing uses it.
- **Evidence:** This computer has 4 cores (8 threads) and 15.9 GB of memory. With the planted faults five at a time the processor was at 94 to 100%, four at a time at 69 to 92%. They need 0.2 GB together. Memory in use was 69 to 70% all the time; an idle test browser alone held 0.9 GB. One run of all checks takes 14 seconds alone and 34 seconds next to the planted faults.
- **What changed:** Nothing.
- **Problems and fixes:** None.
- **Still open:** Nothing.

| # | Promise | Script | Checker |
| --- | --- | --- | --- |
| 1 | The guardrails hold two lines for this computer: the processor in use and the memory in use, each with a number that Charlie gave. A script measures both from the computer itself, over all programs and not only Claude's. | not built yet | not read yet |
| 2 | Heavy work starts only while both are under their limits. Heavy work is a run of all checks, the planted faults, a browser or a new builder. At a limit it waits, and it starts by itself when both have been under for ten seconds. | not built yet | not read yet |
| 3 | Waiting for the computer is logged and does not count as work time. The page shows how much of each is in use, what waits and since when. | not built yet | not read yet |
| 4 | The planted faults are tried side by side, as many at once as the limits allow, and they give way to Charlie's own programs. The result is the same as one after the other. | not built yet | not read yet |

## Step 3. Yes

- **Who:** Charlie
- **In short:** both numbers are Charlie's: 90% and 90%; "Yes" to a pause instead of an abort, and to the four promises
- **What happened:** Claude recommended 85% for the processor and 85% for the memory. Charlie answered: "90% and90%". That sets both numbers. It does not say yes to a pause instead of an abort, or to the four promises, so nothing was built and Claude asked for these two again: wait instead of abort, and the four promises with 90% and 90%. Charlie answered: "Yes".
- **Evidence:** Charlie's two messages in the chat of 2026-12-25.
- **What changed:** Nothing.
- **Problems and fixes:** None.
- **Still open:** Nothing.

## Step 4. Tests fail first

- **Who:** Claude, with a builder that works only in the folder of this run
- **In short:** four promises added to the checks; all four failed first; 40 of 49 promises passed
- **What happened:** Pass 1: The builder wrote the checks for measuring, for heavy work that waits, and for the planted faults side by side, before any code. The third promise, the log and the page, is listed without a check: it belongs to part B, which waits for the run "Findings become runs" to be merged.
- **Evidence:** `python test.py` before the build: "40 of 49 promises pass". Reasons shown: "there is no machine.py that measures this computer", "there is no machine.py that waits for room", "this promise has no check yet", "there is no machine.py that tries the faults side by side". The other five that failed: three ask for wording in steps 3, 8 and 10 of this report and failed before this step too; two ask for a row in `TESTED.md` and a planted fault for each new promise.
- **What changed:** New: `tests/machine.py`. `test.py` loads it and lists the four promises.
- **Problems and fixes:** None.
- **Still open:** The check of the third promise.

## Step 5. Build

- **Who:** Claude, with a builder that works only in the folder of this run
- **In short:** part A is built: measuring, room and faults side by side; part B waits for the other run; the four promises still fail until then
- **What happened:** Pass 1, part A: `machine.py` measures the processor and the memory over all programs, lets work wait until both were under their limits for ten seconds, and tries faults side by side at a lower priority with the answers in the order of the list. Nothing uses it yet. Part B is not built, because it changes files that the run "Findings become runs" changes too: it starts when that run is merged and taken into this branch.
- **Evidence:** The checks of promises 1, 2 and 4 now get through everything in part A and stop at their last line: "part B is not built: the guardrails have no lines for the processor and the memory, with Charlie's words", "part B is not built: no heavy work asks for room before it starts", "part B is not built: breaks.py still tries the faults one after the other". The last line of `python test.py`: "40 of 49 promises pass". 24 faults planted in `machine.py`, one at a time by a script of the builder: "missed 0". Measured next to Windows' own numbers: memory 65.6 and 65.8%; the processor between 81 and 96% where Windows' counter showed 81 to 95%.
- **Gate:** Not asked yet
- **What changed:** New: `machine.py`. `tests/machine.py` and `test.py` as in step 4. Nothing was deleted.
- **Problems and fixes:** The check of the lower priority starts from the normal one, because a check that runs inside a planted fault already has the lower priority and would miss its own fault. The first version of the check on work that stands still would have hung on that fault: it now fails.
- **Still open:** Part B: the two lines in `GUARDRAILS.md` with Charlie's words, the log and the page for work that waits, heavy work that asks for room, and `breaks.py` side by side. Until then no test case of this run is complete.

## Step 6. Evidence

- **Who:** Claude, with a checker that has a clean context
- **In short:** -
- **What happened:** Waiting for the build.
- **Evidence:** None yet.
- **What changed:** Nothing.
- **Problems and fixes:** None.
- **Still open:** Nothing.

## Step 7. Real run

- **Who:** Charlie reads the status printout and the real output, and gives the verdict
- **In short:** -
- **What happened:** Waiting for the evidence of step 6.
- **Evidence:** None yet.
- **What changed:** Nothing.
- **Problems and fixes:** None.
- **Still open:** Nothing.

## Step 8. Correction

- **Who:** Charlie says what is wrong; Claude goes back to step 4 or step 2
- **In short:** -
- **What happened:** Waiting for Charlie's verdict at step 7. No correction so far.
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
