# The first principle: your control

You decide what gets built. Claude decides how.

## What you decide

You decide three things: what is promised, whether the result is right, and anything that can't be undone. Claude decides the rest: the code, how the work is done, and which new test cases it needs.

- **What is promised.** You say the goal in your own words. Claude writes promises from it, and nothing is built before your yes. Only you add, change or drop a promise, and only you can skip a step. A promise may stay broad. The test cases make it exact.
- **Whether the result is right.** You look at the real output and say "right" or "not right". Nothing is pushed or merged before you say "right". You never have to read code, tests or run reports.
- **What can't be undone.** What that is stands at the top of the guardrails.

When a promise can't be fully kept, Claude asks you before step 6 and doesn't just note it.

## Your test cases

The test cases are what holds a promise in place after you have stopped looking. So none of them goes quietly.

- Before a test case is taken out, merged or made weaker, Claude shows you what it catches today, why it should go, and what catches that afterwards. You see it at step 3 together with the promises. It happens only after your yes.
- New and stricter test cases need no yes. You see them at step 6.
- When new work makes an old test case fail, Claude fixes the new work and not the test case.
- A script compares the test cases with the last finished run, and no run finishes with one gone that you did not say yes to. A test case can also get weaker in a way that no script sees. For that, somebody who did not build it reads every test case that changed.

## This folder

This folder is yours, with one file for each principle and one for the promises:

1. your control (this file)
2. the loop: the nine steps that all work goes through, and self-improvement. `loop.svg` is its picture
3. the guardrails: what Claude always asks first, and your limits, each with a number
4. `human-doc/promises.md`: every promise, under the three principles and sorted by topic. Every other repo has a table of its own.

Only your yes changes a file in this folder. The detailed rules for Claude are in files of their own, and they may not say anything else than these.
