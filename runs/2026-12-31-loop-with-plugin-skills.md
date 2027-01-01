# Run report: The loop with the plugin skills

## Summary

- **Goal:** "in step 1 to 9, automatcially aply these skills"
- **Result:** Approved on 2026-12-31, and being built
- **Files and lines:** None yet.
- **Needs Charlie:** Nothing
- **Now at:** Step 5. Evidence
- **Made with:** core 1.2.0, gstack 1.114.1.0; from step 4: core 1.3.0, gstack 1.114.1.0
- **Ways back taken:** None
- **Changed in human-doc:** `2-the-loop.md`: the skills of each step and the choice of the next run. Yes: "yes to both"; `loop.svg`: the picture that Charlie sent. Yes: "yes to both"; `promises.md`: `Shipping, 3` and `The principles file, 2` have other words, `Skills and messages, 1` and `Skills and messages, 2` are new. Yes: "yes to both"
- **Page:** https://claude.ai/artifact/RzwMpd4Nxo6newE6hTMqpn
- **Checker:** Not read yet
- **Skill questions:** None

## The promises of this run

| # | When | What must happen | What must never happen | Mark | Old wording |
| --- | --- | --- | --- | --- | --- |
| 1 | A run is at one of its nine steps | Claude uses the skills of that step by itself, without asking. Step 1, Goal: brainstorm and product-brainstorming when the idea is vague, competitive-brief when similar tools exist. Step 2, Promises: write-spec in every run, to find what the promises miss; synthesize-research when there are many notes. Step 3, Yes: none, Charlie decides. Step 4, Build: testing-strategy in every run, to choose the new test cases; system-design for a new part; architecture when there are two or more ways; debug when a cause is unclear; /build-check in every run. Step 5, Evidence: code-review and /review in every run, and what they find is fixed before step 6. Step 6, Real run: none, Charlie decides. Step 7, Correction: none, and debug then finds the cause at step 4. Step 8, Clean-up: tech-debt in every run, and what it finds beyond the approved cuts waits as an issue; documentation when the usage changed. Step 9, Ship: deploy-checklist in every run, before anything is pushed; stakeholder-update when others must know, and its text goes to nobody without Charlie's word; /gstack-ship in every run. Claude answers a skill's question itself with the choice that spends no money, connects no outside service, deletes nothing and sends nothing private, and the report records the question and the answer. For each step the report says which skills ran, what each found, and why one did not run | A skill that decides for Charlie at step 3 or 6, a skill that is named but did not run, one that is missing without a word, or a document of its own that nobody asked for | Changed | Claude runs /build-check at step 4, /review at step 5 and /gstack-ship at step 9. Claude answers a skill's question itself with the choice that spends no money, connects no outside service, deletes nothing and sends nothing private, and the report records the question and the answer. A shipped run's report says what each skill found. |
| 2 | A run begins or finishes a step | Claude says it in the chat, in at most three short lines. At the start: the name of the run, the number and name of the step, and which skills it will use. At the end: what was done, which skills ran and what each found, and the next step. At steps 3 and 6 it says what it needs from Charlie instead. The words are the same as on the page | A step that passes without a word in the chat, a skill that is named but did not run, or a long text | New | - |
| 3 | Charlie is outside the nine steps | Claude names the skills that fit, says in one line what each would give, and runs one only after Charlie's word. Before the next run: roadmap-update to sort the open issues, sprint-planning to pick the next runs, metrics-review to compare finished runs. When Charlie asks for the status: standup. In self-improvement, when a bug reached main: incident-response | A skill that runs there by itself, or the same offer again after a no | New | - |
| 4 | Charlie opens the second principle | The file shows the loop as the picture that Charlie sent: the choice of the next run, the nine steps, every way back and self-improvement, and beside each step its skills, with "every run" or the words that say when. Steps 3 and 6 say that there is no skill and that Charlie decides. Colours show who acts, and whether a skill belongs to Product Management, Engineering or gstack. The flowchart with both lanes stays under it and says the same | A skill in the picture that Claude does not use, one that Claude uses and the picture does not show, one beside the wrong step, or a picture that says something else than the words | Changed | The file shows the loop as a flowchart with both lanes, every step and both loop-backs. |

## Where each idea goes

| Idea or bug | Closest promise | Where it goes | Charlie |
| --- | --- | --- | --- |
| Use the skills of the two plugins by itself at steps 1 to 9 | Shipping, 3 | The words don't fit: promise 1 | Yes: "yes to both" |
| Say in the chat which step it is and what was done | Runs side by side, 1 | No promise: promise 2 | Yes: "yes to both" |
| Offer the skills outside the nine steps | The principles file, 10 | No promise: promise 3 | Yes: "yes to both" |
| The picture of the loop shows the skills | The principles file, 2 | The words don't fit: promise 4 | Yes: "yes to both" |

## The pictures of this run

### How the skills join the loop

Promises: 1, 2, 3, 4

| Place | Icon | Name | Note | Look |
| --- | --- | --- | --- | --- |
| a1 | doc | The picture | names the skills | you |
| b1 | play | Steps 1 to 9 | skills by itself | claude |
| b2 | person | Outside them | only on your word | you |
| c1 | list | Chat | three short lines | claude |
| c2 | doc | Run report | what each found | claude |

| From | To | Word | Look |
| --- | --- | --- | --- |
| a1 | b1 | - | good |
| a1 | b2 | - | good |
| b1 | c1 | - | good |
| b1 | c2 | - | good |

| Mark | Where | What it says | Result |
| --- | --- | --- | --- |
| 1 | b1>c2 | A skill of every run that is missing in the report fails. | planned |
| 2 | b1>c1 | A step without its message fails. | planned |
| 3 | a1>b2 | A skill that runs there without a word of Charlie fails. | planned |
| 4 | a1>b1 | A skill in the picture and not in the rules fails, and the other way round. | planned |

## What went wrong

| What went wrong | Why no test case caught it | What happens to the test cases | Failed before the fix |
| --- | --- | --- | --- |

## Test cases that go or change

No old test case goes or changes.

| Test case | What it catches today | Why it goes or changes | What catches it afterwards | Charlie |
| --- | --- | --- | --- | --- |

## What was delivered

| Promise | New test case | It would catch | Result |
| --- | --- | --- | --- |

| # | Promise | What was built | Not covered |
| --- | --- | --- | --- |

- **Totals:** Not yet
- **For accepting:** Not yet
- **Against accepting:** Not yet
- **Faults not fixed:** Not yet
- **Weak checks:** Not yet
- **Rests on Claude:** Not yet
- **Warnings passed:** Not yet
- **Short list:** Not yet

## Step 1. Goal

- **Who:** Charlie
- **In short:** two plugins join the loop; a message at each step
- **Skills:** brainstorm: not run, the wish and the picture were clear; product-brainstorming: not run, the wish was clear; competitive-brief: not run, no other tool was in question
- **What happened:** Charlie sent a picture of the loop with the skills of two plugins beside each step and wrote: "make it as the next round" and "in step 1 to 9, automatcially aply these skills".
- **Evidence:** Charlie's message in the chat of 2026-12-31.
- **What changed:** Nothing.
- **Problems and fixes:** None.
- **Still open:** Nothing.

## Step 2. Promises

- **Who:** Claude
- **In short:** two changed; two new
- **Skills:** write-spec: found three cases that nobody named, a step taken twice, a skill that cannot be called and a run of another repo; synthesize-research: not run, there was one message
- **What happened:** Claude compared the wish with the promises there are. The picture that Charlie sent is the plan: "every run" always runs, and the others run when the words beside them apply.
- **Evidence:** The table below.
- **What changed:** Nothing.
- **Problems and fixes:** The run began before the steps had their skills, so write-spec was read and followed during step 4, when nothing but the plan stood. Its three cases went into the new test cases. None of them changes a word of a promise.
- **Still open:** Nothing.

| # | Promise | Script | Checker |
| --- | --- | --- | --- |
| 1 | A run is at one of its nine steps: Claude uses the skills of that step by itself, without asking. Step 1, Goal: brainstorm and product-brainstorming when the idea is vague, competitive-brief when similar tools exist. Step 2, Promises: write-spec in every run, to find what the promises miss; synthesize-research when there are many notes. Step 3, Yes: none, Charlie decides. Step 4, Build: testing-strategy in every run, to choose the new test cases; system-design for a new part; architecture when there are two or more ways; debug when a cause is unclear; /build-check in every run. Step 5, Evidence: code-review and /review in every run, and what they find is fixed before step 6. Step 6, Real run: none, Charlie decides. Step 7, Correction: none, and debug then finds the cause at step 4. Step 8, Clean-up: tech-debt in every run, and what it finds beyond the approved cuts waits as an issue; documentation when the usage changed. Step 9, Ship: deploy-checklist in every run, before anything is pushed; stakeholder-update when others must know, and its text goes to nobody without Charlie's word; /gstack-ship in every run. Claude answers a skill's question itself with the choice that spends no money, connects no outside service, deletes nothing and sends nothing private, and the report records the question and the answer. For each step the report says which skills ran, what each found, and why one did not run. Never: a skill that decides for Charlie at step 3 or 6, a skill that is named but did not run, one that is missing without a word, or a document of its own that nobody asked for | no | - |
| 2 | A run begins or finishes a step: Claude says it in the chat, in at most three short lines. At the start: the name of the run, the number and name of the step, and which skills it will use. At the end: what was done, which skills ran and what each found, and the next step. At steps 3 and 6 it says what it needs from Charlie instead. The words are the same as on the page. Never: a step that passes without a word in the chat, a skill that is named but did not run, or a long text | no | - |
| 3 | Charlie is outside the nine steps: Claude names the skills that fit, says in one line what each would give, and runs one only after Charlie's word. Before the next run: roadmap-update to sort the open issues, sprint-planning to pick the next runs, metrics-review to compare finished runs. When Charlie asks for the status: standup. In self-improvement, when a bug reached main: incident-response. Never: a skill that runs there by itself, or the same offer again after a no | no | - |
| 4 | Charlie opens the second principle: The file shows the loop as the picture that Charlie sent: the choice of the next run, the nine steps, every way back and self-improvement, and beside each step its skills, with "every run" or the words that say when. Steps 3 and 6 say that there is no skill and that Charlie decides. Colours show who acts, and whether a skill belongs to Product Management, Engineering or gstack. The flowchart with both lanes stays under it and says the same. Never: a skill in the picture that Claude does not use, one that Claude uses and the picture does not show, one beside the wrong step, or a picture that says something else than the words | no | - |

## Step 3. Yes

- **Who:** Charlie
- **In short:** yes to all four; yes to the two plugins
- **What happened:** Charlie first asked for more detail: "promisese be more detailed, not just say the skills, mention whch step uses what". Claude then named the skills of each step. Asked whether the four promises are right, and whether the two plugins may come onto this computer with their connections off, Charlie answered: "yes to both".
- **Evidence:** Charlie's messages in the chat of 2026-12-31.
- **What changed:** Promises 1, 3 and 4 name each skill with its step.
- **Problems and fixes:** None.
- **Still open:** Nothing.

## Step 4. Build

- **Who:** Claude
- **In short:** each step has its skills in the rules, the report, the chat and the picture
- **Skills:** testing-strategy: found two gaps; system-design: found that one list serves all; architecture: found that the script can read that list; debug: not run, each cause was clear; /build-check: found nothing, all checks are green
- **What happened:** Claude wrote the four checks first and saw them fail. Then it put the 22 skills of the picture into one table in the rules, which the script reads. The report has a field for them, and the script lets no run leave a step before the field is filled. It prints the lines for the chat, and the page shows the same words. The picture is drawn again after the one that Charlie sent. testing-strategy found that a run of another repo and a question too long for the chat had no test case. This session began before the plugins were installed and cannot call their skills by name, so Claude read the file of each one and followed it.
- **Evidence:** All 73 checks pass, and each of the 79 new or changed planted faults is caught.
- **Failed first:** 1: "the script does not know the skills of the steps"; 2: "PRINCIPLES.md does not say about the chat: at most three short lines"; 3: "PRINCIPLES.md does not say about the skills outside the nine steps: only after Charlie's word"; 4: "the picture of the loop does not show the skills that Claude uses, each beside its step"
- **Gate:** Would ship. It took no new file of checks from the branch of a run, so the new checks moved into `tests/control.py`
- **What changed:** `PRINCIPLES.md`, `CLAUDE.md`, `run.py`, `page.py`, `runs/TEMPLATE.md`, `test.py`, `breaks.py`, `tests/control.py`, `tests/adopt.py`, `CHANGELOG.md` (1.3.0), and `2-the-loop.md`, `loop.svg` and `promises.md` in `human-doc`. The finished report of the run before came along.
- **Problems and fixes:** The gate takes no new file of checks from the branch of a run, so the new checks stand in `tests/control.py`. Older checks that use a made-up run now give it a form without skills, and they still look at the same things. Older planted faults on the picture kept their names and were aimed at the new one.
- **Still open:** Nothing.

## Step 5. Evidence

- **Who:** Claude, with a checker that has a clean context
- **In short:** -
- **Skills:** -
- **What happened:** Waiting for the build.
- **Evidence:** None yet.
- **What changed:** Nothing.
- **Problems and fixes:** None.
- **Still open:** Nothing.

## Step 6. Real run

- **Who:** Charlie reads the status printout and the real output, and gives the verdict
- **In short:** -
- **What happened:** Waiting for Charlie's verdict.
- **Evidence:** None yet.
- **What changed:** Nothing.
- **Problems and fixes:** None.
- **Still open:** Nothing.

## Step 7. Correction

- **Who:** Charlie says what is wrong; Claude goes back to step 4 or step 2
- **In short:** -
- **What happened:** Waiting for Charlie's verdict. There is no correction yet.
- **Evidence:** None yet.
- **What changed:** Nothing.
- **Problems and fixes:** None.
- **Still open:** Nothing.

## Step 8. Clean-up

- **Who:** Charlie approves the cuts at step 6; Claude deletes what he approved, brings this report up to date and commits the run on its branch
- **In short:** -
- **Skills:** -
- **What happened:** Waiting for Charlie's answer on the cuts.
- **Evidence:** None yet.
- **What changed:** Nothing.
- **Problems and fixes:** None.
- **Still open:** Nothing.
- **Proposed deletions:** None
- **Breaks caught:** No cuts

## Step 9. Ship

- **Who:** Claude, after Charlie's "right" at step 6
- **In short:** -
- **Skills:** -
- **What happened:** Waiting for Charlie's verdict at step 6.
- **Evidence:** None yet.
- **What changed:** Nothing.
- **Problems and fixes:** None.
- **Still open:** Nothing.
- **Pull request:** None yet.
