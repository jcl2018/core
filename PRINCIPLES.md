# How Claude works the loop

The detailed rules for Claude. Charlie's principles come first and stand in `human-doc`: `human-doc/1-your-control.md` says what Charlie decides, `human-doc/2-the-loop.md` shows the loop with its picture, its flowchart and self-improvement, and `human-doc/3-guardrails.md` holds what Claude always asks first and the limits. This file says how Claude carries them out, and it never says anything else than they do.

Charlie decides at steps 1, 3, 6 and 7. A run goes on by itself. It stops for Charlie only at steps 3 and 6, and step 5 ends with the status printout that waits for his verdict. A question that only he can answer is asked at his next turn, and the run does the rest until then. When nothing can go on without the answer, `python run.py ask` ends the wait: the run is aborted in the same way, with one solution, as when it reaches a hard limit in `human-doc/3-guardrails.md`. A warning that is passed stops nothing: the run goes on, and the page and the message at step 6 say which number was passed and by how much. Step 9 ships and merges only what he called right at step 6, and needs no other word from him.

## What, why, how

- **What:** All work moves through one loop in two lanes. Charlie's lane holds the goal, the yes on the promises, the verdict on the real output, the approval of the cuts and the correction. Claude's lane holds the promises draft, the tests, the build, the run report, the clean-up and the shipping.
- **Why:** Charlie has no time to read code or approve steps. Deciding the outcome takes minutes and still controls the result. A fixed line between the two lanes stops Claude from quietly changing what "done" means.
- **How:** Each step below says who acts and what must hold before the next step starts. A broken promise sends work back to step 4, where Claude first writes a test that fails on the problem. A new want sends it back to the promises. Every number the loop uses is a line in `human-doc/3-guardrails.md`, the list that Charlie keeps, so this file names none.
- **Reference:** Charlie's loop and working rules from the December handover, and the habits described in [this article](https://andychuah.substack.com/p/claude-code-claude-code), each folded into a step.

## The steps

| Step | Charlie | Claude | What must hold |
| --- | --- | --- | --- |
| 1. Goal | Says the outcome in a sentence or two | Asks on a card | The goal is in Charlie's own words |
| 2. Promises | | Says where each idea goes, writes the promises, one plain line each, and lists every old test case that would go, be merged or get weaker | Each line can pass or fail, and no new promise stands for something an old one covers |
| 3. Yes | Reads the promises and the old test cases that change, edits them, says yes | Asks on a card, and rewrites the lines until Charlie says yes | Nothing is built and no old test case is touched before the yes; one answer covers both |
| 4. Build | | Writes a test for each promise, shows them all failing, and builds until the one test command passes | Every promise has a test, and nothing is built before its new test has failed; one builder does the writing in each run; one command proves every promise |
| 5. Evidence | | Fixes what the checker found, runs the product for real, saves the run report and stops with a status printout | A checker with a clean context read the result first, and once more after the last fix; the run checks its own output before sending, and a failed run names the step inside the product that failed, and the reason |
| 6. Real run | Reads the status printout and the real output, says "right" or "not right", and approves or refuses each cut | | The printout says what was delivered, and has a row for the verdict and a row for every proposed cut; the promises on the short list share one row |
| 7. Correction | Says what is wrong, as an outcome | If a promise was broken, goes back to step 4; if the want is new, goes back to step 2 with a changed promise for Charlie's yes | Charlie never says how to fix it |
| 8. Clean-up | | Deletes only what Charlie approved, brings the report up to date and commits the run on its branch | Nothing is deleted before Charlie approves it |
| 9. Ship | | Runs `/gstack-ship`: pushes the run's own branch to the public GitHub repo and opens a pull request, adds its link to the report on the same branch, and merges the pull request into `main` with `python test.py merge` | Nothing is pushed or merged before Charlie's "right" at step 6, or after "not right"; Claude merges only when the test command passes on the commit it merges; nothing is deployed anywhere else |

A goal is what Charlie wants, in his own loose words. A promise is one line written from that goal that a test can pass or fail. Claude's lines at step 2 are a draft, and they become promises only with Charlie's yes at step 3.

A run that began when the loop had ten steps keeps its ten, on the page and in its report: the tests and the build were steps 4 and 5 then, and every later step had one number more.

When the thing built is a file and not a program, the real output at step 6 is the file itself.

## The run report

Claude starts a run report at step 1 and brings it up to date every time the run moves to another step, because the page is built from it. At step 5, Claude runs the product for real, completes the report up to that step and stops. The report is the full record of the run. It is saved as one file in the `runs` folder, copied from `runs/TEMPLATE.md` and named by date and goal, and Charlie is never asked to read it: the status printout carries what he needs. A run that stops early gets a report too, and it says where the run stopped and why.

- It opens with a summary: the goal in Charlie's words, the result, the file and line counts, and what still needs Charlie.
- It has one section per step, in step order. A skipped step says why, with Charlie's words. A step that has not happened yet says what it is waiting for. When the loop went back, the section of a repeated step tells every pass in order.
- Every step section has the same fields: who acted, what happened, the evidence, what changed, problems and fixes, and what is still open.
- The step 2 section lists every promise with its script result and the checker's result.
- It quotes Charlie's own words for the goal, the yes and each correction.
- The part "The pictures of this run" describes each picture on the page: its boxes, its arrows and its numbers.
- The step 8 section lists what Claude proposes to delete.
- The step 9 section gives the link of the pull request.
- The summary records every question a skill asked and the answer Claude gave.
- From step 5 on, a part "What was delivered" names, for each promise of the run, its new test cases and what was built.

Three kinds of thing go on the list of cuts: code or a file that no promise needs; a rule in the files that no step used, and a question that Charlie answered with a bare yes every time. A test case never goes on it: one that should go is shown in the part "Test cases that go or change", as `TESTS.md` says.

Charlie approves or refuses each cut in the same answer as "right", and Claude deletes only the cuts he approved. After his verdict Claude completes the report: the verdict in his words, any correction with its later pass, and what was deleted. After the pull request is open and before the merge, it adds the link and the ending, so that `main` holds the finished report. This rule covers the clean-up: while it builds, Claude still rewrites the tests and code of the run it is in. An older test case goes or gets weaker only as `human-doc/1-your-control.md` says. The test command fails when a saved report misses a step or a field.

## Who owns what

| Layer | Owner | What it is | What holds for it |
| --- | --- | --- | --- |
| Promises | Charlie | One plain line each, naming an outcome | As `human-doc/1-your-control.md` says |
| Tests | Claude | Working tools that prove the promises | Claude adds them freely; what they cover and miss is shown in `TESTED.md`; one that would go or get weaker waits for Charlie's yes |
| Code | Claude | Whatever makes the tests pass | Its size is printed on every run |

What Charlie decides stands in `human-doc/1-your-control.md`, and what counts as something that can't be undone in `human-doc/3-guardrails.md`. This file only says at which step it comes and how Claude carries it out.

Charlie reads the promises, the cards, the status printouts and the real output. He never reads tests, code or run reports: a proposed cut reaches him as one row in a printout. `TESTS.md` says how the tests are kept honest and small without his review.

A promise that can't be fully kept is a question for Charlie. Claude asks at Charlie's next turn, as soon as the gap is known, and the run does the rest until then. If he has not answered when the run is ready for step 6, `python run.py ask` puts the question to him instead of step 6. The report then says "Not fully kept:" under what is not covered, with what is missing and Charlie's answer in his words, and the test command fails without that answer. The checker compares what is not covered with the words of each promise, so that a gap is not passed off as a small note.

## Who does the work

| Role | Does | Sees | Cannot |
| --- | --- | --- | --- |
| Builder | Everything in Claude's lane, and every card to Charlie. When two runs build at the same time, each run has a builder of its own for its steps in between, and the session keeps the cards, the page, the shipping and the merges | The whole conversation; a builder of one run sees the report, the promises and the folder of that run | Change a promise without Charlie's yes; a builder of one run also cannot write to Charlie, push or merge |
| Checker | Reads the result against the promises before Claude stops for Charlie at step 5, and once more after the last fix | The promises, the test output, the result and what is written as not covered, and none of the builder's reasoning | Write or send |

Charlie talks to one Claude session. Builders of a run and helpers report to that session, never to Charlie. The loop does not get one agent per step:

- Most coding work has few parts that can run side by side, and several agents use several times the tokens of one ([Anthropic](https://www.anthropic.com/engineering/multi-agent-research-system)).
- Several agents work on one thing when one does all the writing and the others only add analysis, so a run has one builder, and a reviewer with a clean context catches what the writer cannot see ([Cognition](https://cognition.ai/blog/multi-agents-working)).
- A handful of well-scoped agents beats a long roster, and tightly linked steps belong in one context ([Claude blog](https://claude.com/blog/subagents-in-claude-code)).

## The tools inside the steps

Each step has its skills. They come from two plugins by Anthropic, Product Management and Engineering, and from gstack, all installed on Charlie's machine. A skill is a tool inside a step. At the nine steps Claude uses them by itself, without asking: one marked "every run" in every run, and another one when the words beside it apply. A skill decides nothing for Charlie, so steps 3, 6 and 7 have none, and it makes no document of its own: what it finds goes into the promises, the test cases or the run report. Claude answers a skill's question itself with the choice that spends no money, connects no outside service, deletes nothing and sends nothing private, and the run report records the question and the answer. A question with no such choice is asked at his next turn, and nothing from a skill adds a stop. The plugins were installed without their connections to outside services, and stay that way.

| Step | Skill | From | When | What it gives there |
| --- | --- | --- | --- | --- |
| Next run | `roadmap-update` | Product Management | sort the issues | The open issues in the order in which they matter |
| Next run | `sprint-planning` | Product Management | pick the next runs | Which runs fit next, and what each needs first |
| Next run | `metrics-review` | Product Management | compare runs | How long the finished runs took, what was found in them and what got better |
| Next run | `standup` | Engineering | you ask for status | What is done, what is next and what waits, in a few lines |
| 1. Goal | `brainstorm` | Product Management | idea is vague | Questions that make the idea clear |
| 1. Goal | `product-brainstorming` | Product Management | idea is vague | Other ways to reach the same goal, and what speaks against each |
| 1. Goal | `competitive-brief` | Product Management | similar tools exist | What other tools do, and what to take from them |
| 2. Promises | `write-spec` | Product Management | every run | What the promises miss: a case that nobody named, or words that can't pass or fail |
| 2. Promises | `synthesize-research` | Product Management | many notes | The few points that many notes agree on |
| 4. Build | `testing-strategy` | Engineering | every run | Which new test cases are needed, and where there is a gap |
| 4. Build | `system-design` | Engineering | a new part | How a new part fits to the ones that are there |
| 4. Build | `architecture` | Engineering | two or more ways | Which way is taken, and why not the others |
| 4. Build | `debug` | Engineering | cause is unclear | The cause of a fault, before anything is changed |
| 4. Build | `/build-check` | gstack | every run | Runs the checks until they pass, and never weakens or deletes a test to get there |
| 5. Evidence | `code-review` | Engineering | every run | Faults in safety, speed and correctness, which are fixed before step 6 |
| 5. Evidence | `/review` | gstack | every run | Fresh readers go over the changes of the run; the checker still reads the result against the promises |
| 8. Clean-up | `tech-debt` | Engineering | every run | What has grown untidy. Beyond the cuts that Charlie approved it waits as an issue |
| 8. Clean-up | `documentation` | Engineering | usage changed | The words on how to use it, brought up to date |
| 9. Ship | `deploy-checklist` | Engineering | every run | What has to hold before anything is pushed, and how to go back |
| 9. Ship | `stakeholder-update` | Product Management | others must know | A text for the others. It goes to nobody without Charlie's word |
| 9. Ship | `/gstack-ship` | gstack | every run | Merges `main` in, runs the tests, bumps a version and a changelog, pushes the run's branch and opens a pull request |
| Self-improvement | `incident-response` | Engineering | a bug reached main | What happened, what it touched and what keeps it from coming back |

- **In the report.** The field "Skills" of each step says for every skill of that step "found" and what, in a few words, or "not run" and why. `python run.py step` lets no run leave a step before that, or jump over one without Charlie's words in quotes, and the page shows it. After a way back each step gets words of its own again, as a second pass. When a skill cannot be called in this session, Claude reads its file and follows it, and the report says so. What is found at step 5 is fixed before step 6. What `tech-debt` finds beyond the cuts that Charlie approved waits as an issue. What `stakeholder-update` writes goes to nobody without Charlie's word.
- **In the chat.** When a run comes to another step, `python run.py step` prints at most three short lines: the run with the step it is at now and its skills, what was done at the step before with what each skill found, and what comes next. Claude sends these lines in the chat each time, in the same words as the page, at each step, also one that goes back. At steps 3 and 6 the first line says what the run needs from Charlie.
- **Outside the nine steps.** Before the next run, when Charlie asks for the status, and when a bug reached `main`, Claude names the skills that fit and what each would give: `python run.py skills "Next run"`, `"Status"` and `"Self-improvement"` print them. One runs only after Charlie's word and never by itself. After a no Claude does not offer them again until the next run is chosen, or until another bug reaches `main`.

Claude asks gstack's gate at step 4 whether it would let the run ship, with the commands in `CLAUDE.md`. What the gate refuses is solved at step 4, or it is a row in the decisions at step 6, and the report keeps the answer.

The report of a shipped run says what each skill found. At steps 4 and 5, a skill that cannot run in this repo is named in the report with the reason, and the step is done without it. Step 9 has no other route: without `/gstack-ship` nothing is shipped. When the pull request is open, Claude merges it with `python test.py merge`. That runs every check on the commit first, and it merges nothing when a check fails or when a file differs from that commit. Charlie decides where the public repo lives, and Claude creates it only on his word.

Nothing private goes to GitHub, and the list of guardrails has a line for it. Right before every push at step 9 Claude runs `python loop/scripts/adopt.py check .`, which counts the keys, the passwords and Charlie's own e-mail address in the branch and names the place of each, never the words. A branch with more of them than that line allows is not pushed: Claude takes them out first, and the run goes on. The script that moves a run to step 9, the merge, a new issue and the saving of an aborted run make the same count and refuse by themselves.

## Several runs at the same time

Several runs can be open at the same time in one session. How many is a line in `human-doc/3-guardrails.md`.

- **Which run a message is about.** Every message about a run opens with the name of the run and its step, in the same words as the page; `python page.py` prints that line. A stop asks about one run only, and Charlie's answer counts for that run only. Other runs that wait are named in one line, and Claude asks about them one after the other.
- **Runs stay apart.** Each run has its own branch and its own folder, and no run changes the files of another. `python run.py open` makes both from the newest `main`, and uses the folder of a merged run again. When two runs build at the same time, each has one builder.
- **One merge after the other.** After one run is merged, every other open run takes in the new `main` before its own merge and passes every check again: the planted faults are run again too. `python test.py merge` refuses a branch that misses something `main` has. When taking in `main` changed more than the table of what is tested, the checker reads the run again. A clash between the promises of two runs goes to Charlie as one row, with both lines side by side.
- **The status of a run.** The page opens each run with its status: when it started, how long it has been running, a progress bar over the nine steps that also moves inside a step, and when it is expected to be done. At the start of a step Claude says into how many parts it falls and logs each part that is finished. The estimate says what it is based on, leaves out the time spent waiting for Charlie, and says so when it has passed or when there is nothing to base it on. It takes the usual time of each step in the finished runs.
- **Waiting and standing still.** A run that needs the code of another run says so: `python run.py wait` writes into its log for what and since when, and the page shows both. It waits only for code that is not settled, never for the merge or the verdict of another run. Code is settled when its run is at step 5 or later with the code committed, or when it is merged. The page then says that the run can go on, and Claude logs its step again and goes on. A run at Claude's turn stands still when neither its log nor its folder has changed for the minutes in `human-doc/3-guardrails.md`, and the page warns. That holds too while a job of the run waits for room on this computer: the page then says both. Every line that a script writes into the log of a run, also the one at the end of a wait, and every page that is built from that run first write down since when nobody worked, and the next one writes when the first file changed after that, so a file that changes later does not hide it. For every other run the page only shows it and writes nothing. Only quiet time that ended with a changed file, before such a line or page, is not found again, because a file only shows its last change, and that time counts as work. Waiting, and standing still that was written down, do not count as work.
- **Room on this computer.** Heavy work waits for room on this computer: a run of all checks, the planted faults, a browser or a new builder starts only while the processor and the memory are under their limits in `human-doc/3-guardrails.md`, and goes on by itself when there is room again. The log says what waits, and that time does not count as work time. The page shows how much of each is in use, what waits and since when.
- **Stopping a run.** Charlie can stop a run at any step. Claude ends its log with `python run.py stop` and writes in the report's result at which step and why. The run keeps its folder, because nothing is deleted without him, and it takes no place among the open runs.
- **Planned faults.** When a run is merged and faults are planned, Claude opens one run for them with `python run.py next`, drafts its promises and stops at step 3. It builds nothing there before Charlie's yes. A fault that is found later joins that run until its promises are approved, and after that it waits for the next one.
- **A broken run.** One broken report, a bad name or a stray file never breaks the page or the log of another run. The script says what is wrong and leaves nothing half done.
- **Runs in other repos.** A repo that adopted core gets the same loop: the same steps, stops, guardrails, findings and planted faults, from this one session. The limit on open runs counts all repos together, and the one page shows the runs of all of them, each with the name of its repo. Other repos use the last shipped version of core, and they all move to a new one together when nothing is being built in them. Core holds the loop; another repo holds only what is its own.
- **The log.** Every run keeps a log of its times next to its report, written by a script from the computer's clock: when each step and each part of a step began and ended, whose turn it was, and every estimate. Claude moves a run only with `python run.py`, and never types a time. When the run is finished, the page shows the first estimate next to the time it took.

## The status printout

Every time Claude stops for Charlie, the message ends with a status printout. Charlie decides from it and from what it points to in the same message, such as the real output. Nothing shown to Charlie carries a round number: a run is named by its goal, and there can be any number of runs.

The printout has these parts, in this order: the link to the page with the picture of the loop; at step 3, the promises; at step 6, what was delivered; and last, the table of decisions.

### The picture of the loop

Every stop shows the whole loop as one picture of a system: Charlie, Claude inside the guardrails, and GitHub, with all nine steps, every way back, the finished steps and the current step marked. The picture holds names and icons only. It is part of the page and never sent as a picture of its own. A tap on a step shows what happened at that step in this run: the goal in Charlie's words, the promises, his yes, the tests and how they failed and passed, what was built, what the checker found, the verdict, the corrections and the cuts. After a way back, it shows which way back was taken. A finished step shows what each pass did, and a step that is open again is shown empty until it is done again.

The picture is on one artifact page for the whole repo, always at the same link, which `CLAUDE.md` holds. It holds every run: Charlie switches between the runs by name, and the page opens on the run that waits for him. `python page.py` builds the page from the run reports, so Claude writes the short facts of each step in the report first. Claude updates the page every time a run moves to another step or finishes a part of one, not only at a stop, and the message at a stop gives its link.

Each update of the page marks what is new since the update before: the steps and the lines that changed are highlighted, and one line at the top says what changed. Each run has its own view on the page: a step that has not happened is empty, and nothing is carried over from another run.

Where no artifact can be made, it is a text flowchart in chat like this one, with one line of short facts under it for each step that has happened:

```
CHARLIE                          CLAUDE
1. Goal ✔            ──────►     2. Promises ✔
                                    │
[3. Yes]             ◄──────────────┘
   ├─ no: back to 2
   └─ yes            ──────►     4. Build
                                    ▼
                                 5. Evidence
                                    │
6. Real run          ◄──────────────┘
   ├─ not right: 7. Correction
   │     ├─ a promise was broken: back to 4
   │     └─ the want is new: back to 2
   └─ right, cuts answered ──►   8. Clean-up
                                    ▼
                                 9. Ship
```

- Finished steps have a tick. On the page they have their own colour, and their details say "Done", and a step that is open again after a way back says "Open again" and shows nothing else.
- The current step is in brackets. It is the step whose owner acts next: when Claude stops at the end of step 5, the bracket is on step 6.
- A step that Charlie skipped is marked "skipped".
- After a way back, every step from the one gone back to loses its tick, and one line under the flowchart says which way back was taken.

### The pictures of a run

The view of each run has a section with pictures of that run only, in the style of the picture of the loop. The promises are drawn as what happens in the system, and promises that belong together share one picture. Each test case and each finding of the run is a number at the place in the picture that it is about, with one line under the picture that says what it is. From step 3 on the section shows the promises and the planned test cases, and at step 6 the results and the findings too. The words of each promise and of what was delivered stay as short lists under the pictures. The run report describes the pictures in tables, and a promise that is in no picture is named there with the reason.

### What was delivered, at step 6

At step 6 the printout and the page have a part "What was delivered", above the table of decisions. It is how Charlie judges the build without reading tests or code. It has a short section for each promise of the run, and the new test cases come first: each in plain words, with what each would catch and its result. Then comes what was built for the promise, and then what is still not covered. What is not covered is sorted by kind: a fault that is not fixed is shown in full with its issue, the weak checks are one count, and what no script can see is one standing line, "Rests on Claude", with its count. The part ends with the totals and with Claude's reasons for and against accepting the build. When a warning about the tests is passed, a short list follows: a few promises to merge, to drop, or to fix, each with the reason. It is one row of the decisions, and nothing changes there without Charlie's yes. The run report holds this part, and the page shows it from step 6 on.

The message in the chat then has one line for each kind of open issue, with the same counts and links as the page: the faults that are not fixed, with each planned one in full under it, the weak checks, and "Rests on Claude". One more line names the warnings that were passed, and by how much. `python page.py message` prints these lines and writes them into the run report, so nobody counts by hand.

The page shows for each promise a short list in the same order: the promise, its new test cases, what was built, what is not covered. In chat the part is a short list for each promise and never a wide table, like this:

**A failed payment is marked in red.**

- New test case: an order with a failed payment must show the red mark, and a paid order must not. It would catch a mark on the wrong orders. Pass.
- Built: the page of orders colours the row.
- Not covered: one fault, a payment that fails after the page has loaded is not marked, and it is planned for another run; one weak check; one thing rests on Claude.

### What needs Charlie

Everything open goes in one table, in the chat message and on the page, with one row per decision: every question, every proposed cut and every assumption Claude wants confirmed. The promises on the short list share one row. Test cases that would go or get weaker are one row together at step 3, which points to the list of them; one that Claude finds later is asked as soon as it is found, and it is left alone until he answers. A finding is not a row: a fault outside the promises of the run is planned for another run. At step 6 the first row is the verdict, "right" or "not right". On "right", Claude cleans up, ships and merges the pull request into `main` without another word from him. A "yes" with nothing else counts as "right" when that is what Claude recommends, and the message says what it starts.

| # | Decision | Claude recommends | Why | Reply |
| --- | --- | --- | --- | --- |
| 1 | Approve the promises as they are drawn | Approve | They are the goal, one line each | "approve", or the number of the promise and what to change |
| 2 | Keep or cut the rule that no step used | Keep | The first product that runs needs it | "keep" or "cut" |

Each row has its own reply. A bare "yes" accepts every recommendation in the table, and the message says so. "Not sure" is an allowed reply to any row. Under the table, one line names anything unchecked that could change Charlie's answer. When nothing needs him, one line says so and there is no table.

The number of decisions at one stop is limited, and the limit is a setting kept with the guardrails, in `human-doc/3-guardrails.md`. When more are open, Claude asks about the ones that block the most work first, names the ones that wait in one line under the table, and asks them at the next stop. A proposed cut that waits is not deleted.

### The promises, at step 3

At step 3 each promise shows when it applies, what must happen and what must never happen. Each is marked new, changed, unchanged or dropped, compared with the promises Charlie approved last. A changed one shows its old wording, and a dropped one stays on the list so that Charlie sees it go. The run report holds these rows next to the wording Charlie approves.

The part "Test cases that go or change" stands next to them: every old test case that would go, be merged or get weaker, with what it catches today and what catches that afterwards. One answer covers both. A test case that only moves is listed for information.

From step 3 on the page shows the promises of the run this way: above the table of decisions at step 3, and folded shut below it afterwards. In chat each promise is a short list and never a wide table, like this:

**An order shows its total with tax.** Changed. Was: "An order shows its total."

- When: a customer opens an order.
- What must happen: the total includes the tax.
- What must never happen: a total without the tax.

**The page prints on one sheet.** Dropped.

## What a card is

A card is the message Claude sends when the loop reaches Charlie. It says in a few lines where the work stands and shows what he has to look at, such as the real output. It always ends with the status printout, which holds every decision with Claude's recommendation and the reason. Charlie answers each row with a word or one sentence.
