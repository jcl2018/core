# The guardrails

Charlie keeps this list. Every line is a number that a script counts, and `run.py` reads it here. Claude changes a line only on his words, and writes them in the second table; the test command fails when a number is not the last one he gave.

## The limits

| Line | Number | What a script counts | At the limit |
| --- | --- | --- | --- |
| Work time in one run | 3 hours | Claude's work in the log of the run, without waiting for Charlie | The run is aborted |
| Tries on one failing check | 3 tries | Fixes in a row after which the same check still fails, logged with `python run.py try` | The run is aborted |
| Runs open at once | 4 runs | Runs that are not merged, stopped or aborted | No other run is opened |
| Decisions at one stop | 4 decisions | Rows in the table of decisions | The rest waits for the next stop |
| Private things going to GitHub | 0 things | Keys, passwords and Charlie's own e-mail address in a branch before it is pushed or merged, in a new issue, and in the work of an aborted run | It does not go out; the run goes on |
| Processor in use | 90 % | The processor of this computer over one second, for all programs together | Heavy work waits, no run is aborted |
| Memory in use | 90 % | The memory of this computer, for all programs together | Heavy work waits, no run is aborted |

## What an abort is

Only the run that reached the limit is aborted, and every other run goes on. The script saves its work: it is saved on its branch, nothing is pushed and main stays as it is. Its place is free for another run. The page and the message say what happened and why, and give one solution that Claude recommends. The run goes on when Charlie answers, with `python run.py go "his words"`: the limit it reached then allows as much again, in that run only.

## Room on this computer

The last two lines are about the computer and not about one run. Heavy work asks for room before it starts: a run of all checks, the planted faults, a browser and a new builder. At a limit it waits, and it starts by itself when both have been under their limits for ten seconds. No run is aborted for it, and the wait does not count as work time. The planted faults are tried side by side: another one starts only while there is room and no other heavy work waits, and one is always going.

## The changes

| Date | Line | Number | Charlie's words |
| --- | --- | --- | --- |
| 2026-12-25 | Work time in one run | 3 hours | "At this moment, we just need to keep the first one that the script can count to be deterministic." |
| 2026-12-25 | Tries on one failing check | 3 tries | "At this moment, we just need to keep the first one that the script can count to be deterministic." |
| 2026-12-25 | Lines added in one run | 2000 lines | "At this moment, we just need to keep the first one that the script can count to be deterministic." |
| 2026-12-25 | Runs open at once | 2 runs | "ye s" |
| 2026-12-25 | Decisions at one stop | 4 decisions | "ye s" |
| 2026-12-25 | Runs open at once | 4 runs | "Let's change the concurrent run number to 4 and start that" |
| 2026-12-25 | Lines added in one run | taken off | "Start another round to remove that guardrail for a number of lines." |
| 2026-12-25 | Private things going to GitHub | 0 things | "For 4, I'm thinking it's more like a guardrail" |
| 2026-12-25 | Processor in use | 90 % | "90% and90%", and "Yes" to waiting |
| 2026-12-25 | Memory in use | 90 % | "90% and90%", and "Yes" to waiting |
