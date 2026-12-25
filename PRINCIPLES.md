# The first principle: the loop

Charlie owns what gets built. Claude owns how it gets built. All work moves through one loop, and the loop says who acts at each step and what must hold before the next step starts.

```mermaid
flowchart TD
    subgraph CHARLIE
        goal["Step 1: Say the goal"]
        yes["Step 3: Read the promises and say yes"]
        real["Step 7: Read the status printout and the real output"]
        wrong["Step 8: Say what is wrong"]
    end
    subgraph CLAUDE
        promises["Step 2: Write the promises"]
        tests["Step 4: Show the tests failing"]
        build["Step 5: Build until the tests pass"]
        evidence["Step 6: Save the run report and stop"]
        cleanup["Step 9: Delete the approved cuts and finish the report"]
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
    wrong -. "a promise was broken: back to 4" .-> tests
    wrong -. "the want is new: back to 2" .-> promises
```

Charlie decides at steps 1, 3, 7 and 8. Charlie's yes at step 3 is the only gate before a build. Steps 4, 5 and 6 run without him, and step 6 ends with a status printout, which waits for his verdict at step 7.

## What, why, how

- **What:** All work moves through one loop in two lanes. Charlie's lane holds the goal, the yes on the promises, the verdict on the real output, the approval of the cuts and the correction. Claude's lane holds the promises draft, the tests, the build, the run report and the clean-up. Only Charlie changes a promise.
- **Why:** Charlie has no time to read code or approve steps. Deciding the outcome takes minutes and still controls the result. A fixed line between the two lanes stops Claude from quietly changing what "done" means.
- **How:** Each step below says who acts and what must hold before the next step starts. A broken promise sends work back to step 4, where Claude first writes a test that fails on the problem. A new want sends it back to the promises. Every number the loop uses is a setting kept with the guardrails, so this file names none.
- **Reference:** Charlie's loop and working rules from the December handover, and the habits described in [this article](https://andychuah.substack.com/p/claude-code-claude-code), each folded into a step.

## The steps

| Step | Charlie | Claude | What must hold |
| --- | --- | --- | --- |
| 1. Goal | Says the outcome in a sentence or two | Asks on a card | The goal is in Charlie's own words |
| 2. Promises | | Writes the promises, one plain line each | Each line can pass or fail |
| 3. Yes | Reads the lines, edits them, says yes | Asks on a card, and rewrites the lines until Charlie says yes | Nothing is built before the yes |
| 4. Tests fail first | | Writes a test for each promise and shows them all failing | Every promise has a test |
| 5. Build | | Builds until the one test command passes | One session does the writing; one command proves every promise |
| 6. Evidence | | Fixes what the checker found, runs the product for real, saves the run report and stops with a status printout | A checker with a clean context read the result first, and once more after the last fix; the run checks its own output before sending, and a failed run names the step inside the product that failed, and the reason |
| 7. Real run | Reads the status printout and the real output, says "right" or "not right", and approves or refuses each cut | | The printout has a row for the verdict and for every proposed cut; the cuts and merges of checks share one row |
| 8. Correction | Says what is wrong, as an outcome | If a promise was broken, goes back to step 4; if the want is new, goes back to step 2 with a changed promise for Charlie's yes | Charlie never says how to fix it |
| 9. Clean-up | | Deletes and merges only what Charlie approved, and completes the report | Nothing is deleted before Charlie approves it |

A goal is what Charlie wants, in his own loose words. A promise is one line written from that goal that a test can pass or fail. Claude's lines at step 2 are a draft, and they become promises only with Charlie's yes at step 3.

When the thing built is a file and not a program, the real output at step 7 is the file itself.

## The run report

Claude starts a run report at step 1 and brings it up to date before every stop, because the run's page is built from it. At step 6, Claude runs the product for real, completes the report up to that step and stops. The report is the full record of the run. It is saved as one file in the `runs` folder, copied from `runs/TEMPLATE.md` and named by date and goal, and Charlie is never asked to read it: the status printout carries what he needs. A run that stops early gets a report too, and it says where the run stopped and why.

- It opens with a summary: the goal in Charlie's words, the result, the file and line counts, and what still needs Charlie.
- It has one section per step, in step order. A step is skipped only on Charlie's word, and a skipped step says why. A step that has not happened yet says what it is waiting for. When the loop went back, the section of a repeated step tells every pass in order.
- Every step section has the same fields: who acted, what happened, the evidence, what changed, problems and fixes, and what is still open.
- The step 2 section lists every promise with its script result and the checker's result.
- It quotes Charlie's own words for the goal, the yes and each correction.
- The step 9 section lists what Claude proposes to delete.

Four kinds of thing go on the list of cuts: a test that proves no promise any more, catches no break or repeats another test; code that no promise needs; a rule in the files that no step used, and a question that Charlie answered with a bare yes every time.

Charlie approves or refuses each cut in the same answer as "right", and Claude deletes only the cuts he approved. After his verdict Claude completes the report: the verdict in his words, any correction with its later pass, and what was deleted. This rule covers the clean-up: while it builds, Claude still rewrites its own tests and code. The test command fails when a saved report misses a step or a field.

## Who owns what

| Layer | Owner | What it is | What holds for it |
| --- | --- | --- | --- |
| Promises | Charlie | One plain line each, naming an outcome | Only Charlie adds, changes or drops one |
| Tests | Claude | Working tools that prove the promises | Claude adds them freely; what they cover and miss is shown in `TESTED.md`; a test that proves no promise any more, catches no break or repeats another goes on the list of cuts |
| Code | Claude | Whatever makes the tests pass | Its size is printed on every run |

Charlie reads the promises, the cards, the status printouts and the real output. He never reads tests, code or run reports: a proposed cut reaches him as one row in a printout.

## Who does the work

| Role | Does | Sees | Cannot |
| --- | --- | --- | --- |
| Builder | Everything in Claude's lane, and every card to Charlie | The whole conversation | Change a promise without Charlie's yes |
| Checker | Reads the result against the promises before Claude stops for Charlie at step 6, and once more after the last fix | The promises, the test output and the result, and none of the builder's reasoning | Write or send |

Charlie talks to one Claude session, the builder. Helpers report to the builder, never to Charlie. The loop does not get one agent per step:

- Most coding work has few parts that can run side by side, and several agents use several times the tokens of one ([Anthropic](https://www.anthropic.com/engineering/multi-agent-research-system)).
- Several agents work when one does all the writing and the others only add analysis, and a reviewer with a clean context catches what the writer cannot see ([Cognition](https://cognition.ai/blog/multi-agents-working)).
- A handful of well-scoped agents beats a long roster, and tightly linked steps belong in one context ([Claude blog](https://claude.com/blog/subagents-in-claude-code)).

## What is tested

Charlie does not read the tests, so the repo shows him what they cover and what they miss.

- **The table.** `TESTED.md` is one table that shows every promise with the checks that prove it, their last result, and how each check was shown able to fail. `python breaks.py` writes it, and nobody edits it by hand.
- **Breaks on purpose.** `breaks.py` holds a list of breaks for every promise. It copies the repo, makes one break at a time, runs the test command on the copy and records whether the check of that promise failed. A break the checks miss is fixed in the same run or goes on the list of gaps.
- **The gaps.** `GAPS.md` is the one list of gaps: everything the checks cannot see, in plain words, with who found it and whether Charlie accepted it. Nothing a checker finds is left only in a run report. Each row names the promise it belongs to, by its group and its number as the test command prints them, or says All. Charlie is asked to accept the open gaps together in one row at step 7; until then a gap says "Not asked".
- **The checker.** A checker with a clean context reads the result at step 6, and once more after the last fix. It reads, and it may run the test command; it does not write. When that second reading did not happen, the page says so.
- **The page.** The page of a run has a part "What is tested" under the flowchart: three numbers (promises with a check, breaks caught, open gaps) and the table. It fills in at every stop, and Charlie judges it at step 7.
- **Cuts and merges.** At step 7 Claude proposes checks to cut or merge: a check that proves no promise, a check that catches no break, and a check that catches only what another check catches. Charlie answers them together in one row, which shows the breaks caught before and after. At step 9 Claude makes the approved cuts and shows that as many breaks are caught as before. The breaks of a cut check are aimed at the check that takes over, so the two counts can be compared.

## The status printout

Every time Claude stops for Charlie, the message ends with a status printout. Charlie decides from it and from what it points to in the same message, such as the real output. Nothing shown to Charlie carries a round number: a run is named by its goal, and there can be any number of runs.

The printout has these parts, in this order: the flowchart; at step 3, the table of promises; and last, the table of decisions.

### The flowchart

The flowchart shows the whole loop: both lanes, all nine steps with the names from the steps table, and every way back. Each step in the flowchart shows what happened at that step in this run: the goal in Charlie's words, the promises, his yes, the tests and how they failed and passed, what was built, what the checker found, the verdict, the corrections and the cuts. After a way back, it shows which way back was taken and what each pass did.

The flowchart is an artifact page, one per run, updated at every stop, and the message gives its link. `python page.py` builds the page from the run report, so Claude writes the short facts of each step in the report first. Claude updates the same artifact at every stop and keeps its link in the run report. Where no artifact can be made, it is a text flowchart in chat like this one, with one line of short facts under it for each step that has happened:

```
CHARLIE                          CLAUDE
1. Goal ✔            ──────►     2. Promises ✔
                                    │
[3. Yes]             ◄──────────────┘
   ├─ no: back to 2
   └─ yes            ──────►     4. Tests fail first
                                    ▼
                                 5. Build
                                    ▼
                                 6. Evidence
                                    │
7. Real run          ◄──────────────┘
   ├─ not right: 8. Correction
   │     ├─ a promise was broken: back to 4
   │     └─ the want is new: back to 2
   └─ right, cuts answered ──►   9. Clean-up
```

- Finished steps have a tick. On the page they have their own colour and the word "Done", and a step that was done in an earlier pass and is not redone yet says so.
- The current step is in brackets. It is the step whose owner acts next: when Claude stops at the end of step 6, the bracket is on step 7.
- A step that Charlie skipped is marked "skipped".
- After a way back, every step from the one gone back to loses its tick, and one line under the flowchart says which way back was taken.

### What needs Charlie

Everything open goes in one table, in the chat message and on the page, with one row per decision: every question, every proposed cut and every assumption Claude wants confirmed. At step 7 the first row is the verdict, "right" or "not right".

| # | Decision | Claude recommends | Why | Reply |
| --- | --- | --- | --- | --- |
| 1 | Approve the promises in the table of promises | Approve | They are the goal, one line each | "approve", or the number of the promise and what to change |
| 2 | Keep or cut the rule that no step used | Keep | The first product that runs needs it | "keep" or "cut" |

Each row has its own reply. A bare "yes" accepts every recommendation in the table, and the message says so. "Not sure" is an allowed reply to any row. Under the table, one line names anything unchecked that could change Charlie's answer. When nothing needs him, one line says so and there is no table.

The number of decisions at one stop is limited, and the limit is a setting kept with the guardrails. When more are open, Claude asks about the ones that block the most work first, names the ones that wait in one line under the table, and asks them at the next stop. A proposed cut that waits is not deleted.

### The promises, at step 3

At step 3 the promises are a table that marks each line as new, changed, unchanged or dropped, compared with the promises Charlie approved last. A changed line shows its old wording, and a dropped line keeps its row so that Charlie sees it go.

| # | Promise | Status |
| --- | --- | --- |
| 1 | The page lists every order of the day. | Unchanged |
| 2 | An order shows its total with tax. | Changed. Was: "An order shows its total." |
| 3 | A failed payment is marked in red. | New |
| 4 | The page prints on one sheet. | Dropped |

## What a card is

A card is the message Claude sends when the loop reaches Charlie. It says in a few lines where the work stands and shows what he has to look at, such as the real output. It always ends with the status printout, which holds every decision with Claude's recommendation and the reason. Charlie answers each row with a word or one sentence.
