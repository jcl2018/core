# Run report: The loop with the plugin skills

## Summary

- **Goal:** "in step 1 to 9, automatcially aply these skills"
- **Result:** All four promises are kept, and every check passes
- **Files and lines:** 18 files; about 1,020 lines new and 215 gone, close to half of them test cases
- **Needs Charlie:** Nothing
- **Now at:** Step 9. Ship
- **Made with:** core 1.2.0, gstack 1.114.1.0; from step 4: core 1.3.0, gstack 1.114.1.0
- **Ways back taken:** None
- **Changed in human-doc:** `2-the-loop.md`: the skills of each step and the choice of the next run. Yes: "yes to both"; `loop.svg`: the picture that Charlie sent. Yes: "yes to both"; `promises.md`: `Shipping, 3` and `The principles file, 2` have other words, `Skills and messages, 1` and `Skills and messages, 2` are new. Yes: "yes to both"
- **Page:** https://claude.ai/artifact/RzwMpd4Nxo6newE6hTMqpn
- **Checker:** Read once, not since the last fix
- **Skill questions:** None

| # | Decision | Claude recommends | Why | Reply |
| --- | --- | --- | --- | --- |
| 1 | Is it right? | Yes | All four promises are kept, and this run already sent you its messages in the new way | "Yes" |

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
| A run could jump over a step and its skills | Shipping, 3 | A part is missing | - |
| "Skipped, no time" counted as a skill that ran | Shipping, 3 | A part is missing | - |
| After a way back the old findings were told as new ones | Shipping, 3 | A part is missing | - |
| A new run began without a message | Skills and messages, 1 | A part is missing | - |
| The message of an aborted run said that it goes on | Skills and messages, 1 | A part is missing | - |
| A stop could ask you for nothing, or for what it had asked at the stop before | Skills and messages, 1 | A part is missing | - |
| The picture had lost the ways from a fault and from a correction into self-improvement | The principles file, 2 | A part is missing | - |
| Words or a box that belong to nobody could stand in the picture, and wrong arrows in the flowchart | The principles file, 2 | A part is missing | - |
| The page did not mark it when a skill found something new | The status printout, 7 | A part is missing | - |
| The skills for the next run were offered twice, and the one for the status without being asked | Skills and messages, 2 | A part is missing | - |

## The pictures of this run

### The skills of each step

Promises: 1, 4

| Place | Icon | Name | Note | Look |
| --- | --- | --- | --- | --- |
| a1 | doc | The picture | you said yes | you |
| a2 | list | The rules | the same skills | claude |
| b1 | play | Steps 1 to 9 | skills by itself | claude |
| b2 | person | Steps 3 and 6 | you decide | you |
| c1 | doc | Run report | what each found | claude |

| From | To | Word | Look |
| --- | --- | --- | --- |
| a1 | a2 | - | good |
| a2 | b1 | - | good |
| a2 | b2 | none | good |
| b1 | c1 | - | good |

| Mark | Where | What it says | Result |
| --- | --- | --- | --- |
| 1 | a2 | A skill at another step than you said yes to fails. | pass |
| 2 | b1>c1 | A step that ends with a skill left out, and no reason, fails. | pass |
| 3 | b1 | A run that jumps over a step, or over a skill of every run, fails. | pass |
| 4 | a2>b2 | A skill that takes part where you decide fails. | pass |
| 5 | c1 | Old findings that are told again after a way back fail. | pass |
| 6 | a1>a2 | A skill that stands only in the picture or only in the rules fails. | pass |
| 7 | a1 | A box, a word or an arrow that belongs to nobody fails. | pass |

### What you hear in the chat

Promises: 2, 3

| Place | Icon | Name | Note | Look |
| --- | --- | --- | --- | --- |
| a1 | play | Steps 1 to 9 | start and end | claude |
| a2 | list | Other moments | next run, a bug | claude |
| b1 | doc | Three lines | as on the page | claude |
| b2 | list | The offer | what each gives | claude |
| c1 | person | Steps 3 and 6 | what you decide | you |
| c2 | person | Your word | then it runs | you |

| From | To | Word | Look |
| --- | --- | --- | --- |
| a1 | b1 | - | good |
| a2 | b2 | - | good |
| b1 | c1 | - | good |
| b2 | c2 | - | good |

| Mark | Where | What it says | Result |
| --- | --- | --- | --- |
| 1 | a1>b1 | A step without its message, or a fourth line, fails. | pass |
| 2 | b1 | A new or aborted run with no word, or the wrong next step, fails. | pass |
| 3 | b1>c1 | A stop that does not say what it needs from you fails. | pass |
| 4 | b2>c2 | A skill that runs there without your word fails. | pass |
| 5 | a2>b2 | An offer that is missing after a merge, or comes twice, fails. | pass |

## What went wrong

| What went wrong | Why no test case caught it | What happens to the test cases | Failed before the fix |
| --- | --- | --- | --- |
| A run could jump over a step and its skills | Only the step that a run leaves was looked at | Added: each step in between is looked at too, and a skipped one needs your words | Failed: "the script lets a run jump over a step" |
| "Skipped, no time" counted as a skill that ran | The script knew only the words "not run" | Stricter: each skill says "found" and what, or "not run" and why | Failed: "its report says in other words that one did not run: skipped, no time" |
| After a way back the old findings were told as new ones | The made-up run took the same words for both passes, and the check expected it to pass | Changed: a second pass needs words of its own | Failed: "after a way back the script takes the words of the first pass for those of the second" |
| A new run began without a message | The check began with a run that was already open | Added: a run is opened and its first words are read | Planted fault: "a run is opened and the chat does not hear it" |
| The message of an aborted run said that it goes on | No made-up run reached a limit while it moved | Added: a run that is aborted on the way | Planted fault: "the chat hears that an aborted run goes on" |
| A stop could ask you for nothing, or for what it had asked at the stop before | Only a made-up question was tried | Added: empty words and repeated ones are refused | Failed: "a run may stop for Charlie without saying what it needs" |
| The picture had lost the ways from a fault and from a correction into self-improvement | They were not in the picture that you sent, and Claude took them out of the check too | Back: both stand in the picture and in the check again | Failed: "the picture of the loop misses an arrow" |
| Words or a box that belong to nobody could stand in the picture, and wrong arrows in the flowchart | The checks looked only for what has to be there | Added: whatever else stands there fails | Planted fault: "a loose word in the picture says that a step may be skipped" |
| The page did not mark it when a skill found something new | The older check knew nothing of skills | Added: a changed finding is marked, and each pass is shown | Planted fault: "the page does not mark what a skill found since the last time" |
| The skills for the next run were offered twice, and the one for the status without being asked | Each place was looked at alone | Added: once after a merge, and the status only when you ask | Failed: "the script does not say which skills fit here and what each gives: Next run" |

## Test cases that go or change

No old test case goes or changes.

| Test case | What it catches today | Why it goes or changes | What catches it afterwards | Charlie |
| --- | --- | --- | --- | --- |
| Moved: the check on the picture of the loop | Steps, words, colours and arrows that are missing or wrong | It reads the new picture that you said yes to. The five ways of self-improvement stand as lines in one box there | The same check, and it also catches words, boxes and arrows that belong to nobody | For your information |
| Moved: six planted faults on the picture, such as "in the picture a bug does not go back to the tests" | A picture with a wrong way, box or colour | They are aimed at the same things in the new picture | The same faults at their new places | For your information |
| Moved: the check that the pages and the flowchart have the same arrows, and the planted fault on the name of step 5 | An arrow that one of them misses | The flowchart also shows the next run and self-improvement, and the small picture on the page does not | The same check for the nine steps, and a new one for the other two | For your information |

## What was delivered

| Promise | New test case | It would catch | Result |
| --- | --- | --- | --- |
| 1 | The list of skills is compared with what you said yes to, each at its step | A skill at the wrong step, one too many, or one that is missing | pass |
| 1 | A run tries to leave each step with one skill left out, without a reason or in empty words | A skill that is missing without a word, or named although it did not run | pass |
| 1 | A run tries to go on without a skill of every run, and to jump over a step | A step without its skills | pass |
| 1 | A skill takes part at step 3 | A skill that decides for you | pass |
| 1 | A second pass with the words of the first | Old findings that look new | pass |
| 2 | A made-up run goes through all nine steps and one way back, and each message is read | A step without its message, a fourth line, or words that are not on the page | pass |
| 2 | A new run, an aborted one and one in another repo | A start without a word, a wrong next step, or a missing name of the repo | pass |
| 2 | A stop without a question, or with the question of the stop before | A message that does not say what it needs from you | pass |
| 3 | The offer for the next run, for the status and for a bug on main | A skill that runs there by itself, or an offer that leaves one out | pass |
| 3 | The end of a merge, in core and in another repo | An offer that is missing or comes twice | pass |
| 4 | The picture, the flowchart and the list are compared | A skill that only one of them shows, one beside the wrong step, or a wrong colour | pass |
| 4 | A box, a word and an arrow that belong to nobody | A picture that says more than the words | pass |

| # | Promise | What was built | Not covered |
| --- | --- | --- | --- |
| 1 | Each step uses its skills | One list in the rules, which the script reads. The report has a field for each step, and no run leaves a step before it is filled | Whether a skill really ran, and how well, no script can see. It sees only what the report says |
| 2 | A message at each step | The script prints three short lines at each step, in the words of the page | Whether Claude sends them in the chat, no script can see |
| 3 | Skills outside the steps are only offered | The script names them with what each gives, and says that one runs only after your word | That Claude does not offer them again after a no, no script can see |
| 4 | The picture shows the skills | The picture after the one you sent, and the flowchart under it with the same skills and arrows. Two arrows from before are back in it: a fault at step 5 and a correction go into self-improvement | Nothing |

- **Totals:** 73 of 73 promises pass; 955 of 956 planted faults caught; 171 open gaps, all listed
- **For accepting:** Each of the 92 new or changed planted faults is caught. Open runs and the ones in other repos keep their form
- **Against accepting:** Claude has more to write at each step. This session cannot call the plugin skills by name and follows their files instead; a new session can call them
- **Faults not fixed:** [45 planned](https://github.com/jcl2018/core/issues?q=is%3Aissue%20is%3Aopen%20author%3Ajcl2018%20label%3Afault%20-label%3Aaccepted), [11 accepted](https://github.com/jcl2018/core/issues?q=is%3Aissue%20is%3Aopen%20author%3Ajcl2018%20label%3Afault%20label%3Aaccepted)
- **Weak checks:** [90 open](https://github.com/jcl2018/core/issues?q=is%3Aissue%20is%3Aopen%20author%3Ajcl2018%20label%3A%22weak%20check%22)
- **Rests on Claude:** [25 things no script can see](https://github.com/jcl2018/core/issues?q=is%3Aissue%20is%3Aopen%20author%3Ajcl2018%20label%3A%22rests%20on%20Claude%22)
- **Warnings passed:** Work time in one run: 7 of 3 hours, 4 more; Promises: 73 of 60 promises, 13 more; Planted faults: 956 of 400 faults, 556 more; Time for all checks: 402 of 30 seconds, 372 more; Time for all planted faults: 96.2 of 30 minutes, 66.2 more
- **Short list:** The principles file, 4: merge with The principles file, 7, because both say who decides what. You said yes to that already, and it comes in a later run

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
- **In short:** all four promises kept; 955 of 956 planted faults caught
- **Skills:** code-review: found nothing open; /review: found nothing open in its last pass
- **What happened:** Somebody with a clean context read the change against the four promises and found ten things. After the fixes a second one read it again and found seven more, most of them in the fixes. All seventeen are fixed, each with a test case. Then all planted faults were tried on the whole code. Claude read the last fixes once more; no fresh reader has seen them.
- **Evidence:** All 73 checks pass. 955 of 956 planted faults are caught, and the one that is missed was missed before this run, too (#14, #16). The real output is `human-doc/loop.svg`, the page, and the messages in the chat since this step began.
- **What changed:** `run.py`, `page.py`, `test.py`, `tests/control.py`, `tests/adopt.py`, `breaks.py`, `human-doc/loop.svg`, `human-doc/2-the-loop.md` and this report.
- **Problems and fixes:** The seventeen findings stand in "What went wrong", the small ones together with the big one they belong to. The second reader showed that guessing at words does not work, so a skill now says "found" or "not run" and nothing else.
- **Still open:** What no script can see: whether a skill really ran, whether the lines are sent, and whether an offer comes again after a no (#198, #199, #200).

## Step 6. Real run

- **Who:** Charlie reads the status printout and the real output, and gives the verdict
- **In short:** "Yes"
- **What happened:** Claude sent the new picture of the loop as a file, and the three lines on this step in the chat. It asked whether the picture is right and whether the messages are what was wanted. On 2027-01-01 Charlie answered: "Yes".
- **Evidence:** `human-doc/loop.svg`, sent as a file, and Charlie's message in the chat of 2027-01-01.
- **What changed:** Nothing.
- **Problems and fixes:** None.
- **Still open:** Nothing.

## Step 7. Correction

- **Who:** Charlie says what is wrong; Claude goes back to step 4 or step 2
- **In short:** no correction
- **What happened:** Nothing came back.
- **Evidence:** None yet.
- **What changed:** Nothing.
- **Problems and fixes:** None.
- **Still open:** Nothing.

## Step 8. Clean-up

- **Who:** Charlie approves the cuts at step 6; Claude deletes what he approved, brings this report up to date and commits the run on its branch
- **In short:** nothing is cut; the run is committed on its branch
- **Skills:** tech-debt: found one check that is too long, and the same lines in four places (#201); documentation: found nothing to add, `CLAUDE.md`, the help of `run.py` and `CHANGELOG.md` already say how to use it
- **What happened:** No cut was proposed, so nothing of core is deleted. tech-debt compared the size of every function with `main`. The check of the words for the chat holds every case in 126 lines and stops at the first one that fails, and `run.py` loads other scripts with the same lines in four places. Both work and no cut was approved for them, so they wait as an issue.
- **Evidence:** `TESTED.md`, the issue #201, and `git log` on the branch `run/2026-12-31-loop-with-plugin-skills`.
- **What changed:** This report.
- **Problems and fixes:** None.
- **Still open:** #201.
- **Proposed deletions:** None
- **Breaks caught:** 870 of 871 before, 955 of 956 now

## Step 9. Ship

- **Who:** Claude, after Charlie's "right" at step 6
- **In short:** `/gstack-ship`: nothing private and no check made weaker; version 1.3.0 goes to main
- **Skills:** deploy-checklist: found nothing that stops it, and how to undo it stands in the pull request; stakeholder-update: not run, nobody else has to know; /gstack-ship: found five texts that are not exact (#202, #203)
- **What happened:** deploy-checklist went through what has to be true before the merge: the checks, the reading, the faults that are open, the way back and the note in `CHANGELOG.md`. `/gstack-ship` compared the branch with `main`, listed every check that changed, searched the branch for private things and ran the test command. A reader with a clean context compared every text with the scripts. `python test.py merge` runs every check once more and merges only when all pass; it sets the tag 1.3.0.
- **Evidence:** `python test.py merge` merges only when all 73 promises pass. `python loop/scripts/adopt.py check .` finds nothing private. The pull request below.
- **What changed:** Only this report.
- **Problems and fixes:** The reader found five texts that are not exact after the verdict, so they are planned for another run: #202 and #203.
- **Still open:** #201, #202 and #203.
- **Pull request:** https://github.com/jcl2018/core/pull/204
