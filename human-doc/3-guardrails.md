# The third principle: the guardrails

First what Claude always asks you, then your limits.

## Always ask first

Anything that can't be undone: anything with money or keys, a message to somebody else, and a deletion of something you may want back. Claude asks first, every time.

## The limits

You keep this list. Every line is a number that a script counts and one of two kinds, and `run.py` reads both here. Claude changes a number or a kind only on your words, and writes them in the second table; the test command fails when a number or a kind is not the last one you gave.

Two words you will meet: a check is a test case that a script runs. A planted fault is a mistake that a script puts into a copy of the work on purpose, to see whether a check notices it.

## The list

A hard limit stops the run or refuses the next one; the one for private things only keeps them from going out, and the two for this computer only let the next heavy work wait. A warning only warns: the run goes on, and the page and the message at step 7 say which number was passed and by how much.

| Line | Number | Kind | What a script counts | At the limit |
| --- | --- | --- | --- | --- |
| Tries on one failing check | 3 tries | Hard limit | Fixes in a row after which the same check still fails, logged with `python run.py try` | The run is aborted |
| Runs open at once | 4 runs | Hard limit | Runs that are not merged, stopped or aborted | No other run is opened |
| Decisions at one stop | 4 decisions | Hard limit | Rows in the table of decisions | The rest waits for the next stop |
| Work time in one run | 3 hours | Warning | Claude's work in the log of the run, without waiting and without standing still | The page and the message say so |
| Standing still | 30 minutes | Warning | The longest time at Claude's turn in which neither the log nor a file in the folder of the run changed | The page and the message say so |
| Promises | 60 promises | Warning | Promises in `test.py`, counted when the faults are planted | A short list at step 7: promises to merge, to drop or to fix |
| Planted faults | 400 faults | Warning | Faults in the list of `breaks.py` | The same short list |
| Time for all checks | 30 seconds | Warning | One pass of `python test.py`, also on a full computer; the page says so | The same short list |
| Time for all planted faults | 30 minutes | Warning | One pass of `python breaks.py`, also on a full computer; the page says so | The same short list |
| Private things going to GitHub | 0 things | Hard limit | Keys, passwords and Charlie's own e-mail address in a branch before it is pushed or merged, in a new issue, and in the work of an aborted run | It does not go out; the run goes on |
| Processor in use | 90 % | Hard limit | The processor of this computer over one second, for all programs together | Heavy work waits, no run is aborted |
| Memory in use | 90 % | Hard limit | The memory of this computer, for all programs together | Heavy work waits, no run is aborted |

## What an abort is

A run is aborted when it reaches a hard limit, or when nothing can go on without an answer from you. Its time never aborts it. Only that run is aborted, and every other run goes on. The script saves its work: it is saved on its branch, which is a copy of its own, nothing goes to GitHub, and the finished work of the other runs stays as it is. When the work cannot be saved, the script leaves the folder as it is, and the page says that it is not saved and why. The place of the run is free for another run. The page and the message say what happened and why, and give one solution that Claude recommends. The run goes on when you answer: the limit it reached then allows as much again, in that run only.

## Room on this computer

The last two lines are about the computer and not about one run. Heavy work asks for room before it starts: a run of all checks, the planted faults, a browser and a new builder. At a limit it waits, and it starts by itself when both have been under their limits for ten seconds. No run is aborted for it, and the wait does not count as work time. The planted faults are tried side by side: another one starts only while there is room and no other heavy work waits, and one is always going.

## The changes

| Date | Line | Number | Kind | Charlie's words |
| --- | --- | --- | --- | --- |
| 2026-12-25 | Work time in one run | 3 hours | - | "At this moment, we just need to keep the first one that the script can count to be deterministic." |
| 2026-12-25 | Tries on one failing check | 3 tries | - | "At this moment, we just need to keep the first one that the script can count to be deterministic." |
| 2026-12-25 | Lines added in one run | 2000 lines | - | "At this moment, we just need to keep the first one that the script can count to be deterministic." |
| 2026-12-25 | Runs open at once | 2 runs | - | "ye s" |
| 2026-12-25 | Decisions at one stop | 4 decisions | - | "ye s" |
| 2026-12-25 | Runs open at once | 4 runs | - | "Let's change the concurrent run number to 4 and start that" |
| 2026-12-25 | Lines added in one run | taken off | - | "Start another round to remove that guardrail for a number of lines." |
| 2026-12-25 | Tries on one failing check | 3 tries | Hard limit | "Yes, let's do that." |
| 2026-12-25 | Runs open at once | 4 runs | Hard limit | "Yes, let's do that." |
| 2026-12-25 | Decisions at one stop | 4 decisions | Hard limit | "Yes, let's do that." |
| 2026-12-25 | Promises | 60 promises | Warning | "Yes, let's do that." |
| 2026-12-25 | Planted faults | 400 faults | Warning | "Yes, let's do that." |
| 2026-12-25 | Time for all checks | 30 seconds | Warning | "Yes, let's do that." |
| 2026-12-25 | Time for all planted faults | 30 minutes | Warning | "Yes, let's do that." |
| 2026-12-25 | Work time in one run | 3 hours | Warning | "Like this building run limit, building time limit, idle hour. Should be a warning." and, with the promises of this run, "yes, approve the six promises and 30 minutes" |
| 2026-12-25 | Standing still | 30 minutes | Warning | "Like this building run limit, building time limit, idle hour. Should be a warning." and, for the number, "yes, approve the six promises and 30 minutes" |
| 2026-12-25 | Private things going to GitHub | 0 things | Hard limit | "For 4, I'm thinking it's more like a guardrail". For the kind, at step 7: "Yes" |
| 2026-12-25 | Processor in use | 90 % | Hard limit | "90% and90%", and "Yes" to waiting. The kind was chosen by Claude |
| 2026-12-25 | Memory in use | 90 % | Hard limit | "90% and90%", and "Yes" to waiting. The kind was chosen by Claude |
| 2026-12-26 | Processor in use | 90 % | Hard limit | "right, yes to all", to keeping the kind |
| 2026-12-26 | Memory in use | 90 % | Hard limit | "right, yes to all", to keeping the kind |
