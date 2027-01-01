# The second principle: the loop

All work goes through one loop of nine steps. Whatever is not right goes through self-improvement and comes back into the loop.

![The loop: nine steps with their skills, and self-improvement on the way back](loop.svg)

The same nine steps, sorted by who acts:

```mermaid
flowchart TD
    subgraph CHARLIE
        goal["Step 1: Say the goal<br/>brainstorm, product-brainstorming, competitive-brief"]
        yes["Step 3: Read the promises and the old test cases that go, and say yes"]
        real["Step 6: Look at the real output"]
        wrong["Step 7: Say what is wrong"]
    end
    subgraph CLAUDE
        promises["Step 2: Write the promises<br/>write-spec, synthesize-research"]
        build["Step 4: Show the tests failing, then build until they pass<br/>testing-strategy, system-design, architecture, debug, /build-check"]
        evidence["Step 5: Save the run report and stop<br/>code-review, /review"]
        cleanup["Step 8: Delete the approved cuts and commit the run<br/>tech-debt, documentation"]
        ship["Step 9: Ship the run and merge it<br/>deploy-checklist, stakeholder-update, /gstack-ship"]
        next["Next run: Choose what to build<br/>roadmap-update, sprint-planning, metrics-review, standup"]
        better["Self-improvement, at any time<br/>incident-response"]
    end
    goal --> promises
    promises --> yes
    yes --> build
    yes -. "no: back to 2" .-> promises
    build --> evidence
    evidence --> real
    real -- "right, with an answer on each cut" --> cleanup
    real -- "not right" --> wrong
    cleanup --> ship
    ship --> next
    next --> goal
    wrong -. "a promise was broken: back to 4" .-> build
    wrong -. "the want is new: back to 2" .-> promises
    evidence -- "a fault" --> better
    wrong --> better
    better -.-> build
    better -.-> promises
    better --> next
```

## Where you act

- **Step 1, Goal.** You say what you want, in a sentence or two.
- **Step 3, Yes.** You see the promises, and every old test case that would go, be merged or get weaker, with what it catches today and what catches that afterwards. Test cases that only move are listed for your information. You change what you like and say yes. One answer covers both, and nothing is built before.
- **Step 6, Real run.** You look at the page and the real output and say "right" or "not right". You also answer each thing that Claude proposes to delete.
- **Step 7, Correction.** You say what is wrong, as a result and not as a fix.

A run goes on by itself and stops for you only at steps 3 and 6. A question comes in between only when something is yours to decide: a promise that can't be fully kept, a change to this folder, or something that can't be undone. Claude asks you, leaves that part alone until you answer, and goes on with the rest. When it finds another old test case while it builds, it asks you then and leaves it alone until you answer. After your "right" Claude cleans up, ships and merges without another word from you.

## What Claude does in between

- **Step 2, Promises.** One plain line for each thing you will get. Each can pass or fail.
- **Step 4, Build.** First a test case for each promise, shown failing, so that a later pass means something. Then Claude builds until one command shows that every promise passes.
- **Step 5, Evidence.** Somebody who did not build it reads the result against the promises. Then Claude runs it for real.
- **Step 8, Clean-up.** Only what you approved is deleted.
- **Step 9, Ship.** Claude puts it on GitHub and merges it.

A run that began when the loop had ten steps keeps them on the page.

## The skills

They come from two plugins, Product Management and Engineering, and from gstack. At the nine steps Claude uses them without asking: one marked "every run" always, another one when the words beside it apply. At steps 3, 6 and 7 there is none, because you decide. For the next run and in self-improvement Claude only offers them, and one runs after your word.

Each time a run comes to another step, Claude tells you in the chat, in at most three short lines, where it is, what was done, what each skill found and what comes next.

## Self-improvement

Every mistake and every idea has to make the work better, but not every one needs a new promise. It can come at any time: Claude finds a bug or a gap, you have an idea, or you say "not right". Then:

1. Claude tells you in plain words what it is. For a bug it also says what went wrong, and why no test case caught it.
2. Claude compares it with the promises we have and tells you in one line where it goes:

| Do we have a promise for it? | What happens | Your yes |
| --- | --- | --- |
| Yes, but a part is missing | The promise stays as it is. Claude adds the missing test cases, shows them failing, and builds: back to step 4. | Not needed, you see it at step 6 |
| Yes, but its words don't fit any more | You see the old and the new words: back to step 2. | Needed |
| Two promises say nearly the same | Claude shows you one promise for both: back to step 2. | Needed |
| No | Claude writes a new promise: back to step 2. | Needed |

3. When Claude is not sure where it goes, it names the closest promise and asks you.
4. Whatever is not part of the open run waits as an open issue (a note on GitHub) for a run of its own, and you see it at step 6.

A bug always gets a test case that fails before the fix. No test case goes or gets weaker without your yes, wherever the idea goes.

## Several runs

Several runs can be open at the same time. Every message about a run starts with its name and its step, and asks about that one run only.
