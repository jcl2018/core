# The second principle: the loop

All work goes through one loop of ten steps. Whatever is not right goes through self-improvement and comes back into the loop.

![The loop: ten steps, and self-improvement on the way back](loop.svg)

The same ten steps, sorted by who acts:

```mermaid
flowchart TD
    subgraph CHARLIE
        goal["Step 1: Say the goal"]
        yes["Step 3: Read the promises and say yes"]
        real["Step 7: Look at the real output"]
        wrong["Step 8: Say what is wrong"]
    end
    subgraph CLAUDE
        promises["Step 2: Write the promises"]
        tests["Step 4: Show the tests failing"]
        build["Step 5: Build until the tests pass"]
        evidence["Step 6: Save the run report and stop"]
        cleanup["Step 9: Delete the approved cuts and commit the run"]
        ship["Step 10: Ship the run and merge it"]
    end
    goal --> promises
    promises --> yes
    yes --> tests
    yes -. "no: back to 2" .-> promises
    tests --> build
    build --> evidence
    evidence --> real
    real -- "right, with an answer on each cut" --> cleanup
    real -- "not right" --> wrong
    cleanup --> ship
    wrong -. "a promise was broken: back to 4" .-> tests
    wrong -. "the want is new: back to 2" .-> promises
```

## Where you act

- **Step 1, Goal.** You say what you want, in a sentence or two.
- **Step 3, Yes.** You read the promises, change what you like and say yes. Nothing is built before.
- **Step 7, Real run.** You look at the page and the real output and say "right" or "not right". You also answer each thing that Claude proposes to delete.
- **Step 8, Correction.** You say what is wrong, as a result and not as a fix.

A run goes on by itself and stops for you only at steps 3 and 7. A question comes in between only when something is yours to decide: an old test case that has to go or get weaker, a promise that can't be fully kept, a change to this folder, or something that can't be undone. Claude asks you, leaves that part alone until you answer, and goes on with the rest. After your "right" Claude cleans up, ships and merges without another word from you.

## What Claude does in between

- **Step 2, Promises.** One plain line for each thing you will get. Each can pass or fail.
- **Step 4, Tests fail first.** A test case for each promise, shown failing, so that a later pass means something.
- **Step 5, Build.** Until one command shows that every promise passes.
- **Step 6, Evidence.** Somebody who did not build it reads the result against the promises. Then Claude runs it for real.
- **Step 9, Clean-up.** Only what you approved is deleted.
- **Step 10, Ship.** Claude puts it on GitHub and merges it.

## Self-improvement

Every mistake has to make the work better, so that it does not come back. You or Claude find a bug, or something is missing. Then:

1. Claude tells you in plain words what went wrong, and why no test case caught it.
2. Claude proposes what to do with the test cases: add, change, merge or take out.
3. A bug gets a test case that fails before the fix. Only then is it fixed.
4. A missing feature first becomes a promise that you approve.

After that the work goes back into the loop:

- A promise was broken: back to step 4.
- Claude or its checker finds a fault in what the run promises: back to step 5. The test case that fails comes first here too, and you read about it at step 7.
- You want something new: back to step 2.
- A bug that Claude finds in something the run did not promise waits as an open issue (a note on GitHub) for a run of its own, and you see it at step 7.

## Several runs

Several runs can be open at the same time. Every message about a run starts with its name and its step, and asks about that one run only.
