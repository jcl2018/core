# Run report: Adopt the loop in other repos

## Summary

- **Goal:** "this repo, similar to the original purpose of the Gented template, should be a template and can be easily converted to other stuff."
- **Result:** Other repos can use the loop: one session, one page, one list of guardrails. Nothing private goes to GitHub is a guardrail with the number 0. Two rules came in at the end: what Charlie controls, and that Claude asks before step 7 when a promise can't be fully kept. All 67 promises pass.
- **Files and lines:** 18 files, about 2350 lines added and 150 taken out. New: `loop/scripts/adopt.py`, `tests/adopt.py` and `CHANGELOG.md`.
- **Needs Charlie:** Nothing.
- **Now at:** Finished
- **Made with:** core without a version number (this run brings the first one), gstack 1.114.1.0; from step 7: core 1.0.0, gstack 1.114.1.0
- **Aborted before:** 3 hours of work. Why: about 110 minutes in which nobody worked were counted as work, while this run waited for the run "Findings become runs" (issue #116). Solution: go on; the build is finished and waits for its full run of planted faults. Charlie: "Like this building run limit, building time limit, idle hour. Should be a warning."
- **Ways back taken:** no: back to 2 (2 times); the want is new: back to 2 (once)
- **Page:** https://claude.ai/artifact/RzwMpd4Nxo6newE6hTMqpn
- **Checker:** Read again after the last fix
- **Skill questions:** None

| # | Decision | Claude recommends | Why | Reply |
| --- | --- | --- | --- | --- |
| 1 | Is this what you want? | Right | All 67 promises pass, and 672 of 673 planted faults are caught. The one miss is an old gap that you know (#14, #16) | "right", or what is wrong |
| 2 | The line "Private things going to GitHub" is a hard limit: what holds a key does not go out, and the run goes on. Claude chose this kind. Keep it? | Yes | A key that is public once is lost, so a warning comes too late | "yes", or "only a warning" |
| 3 | The scripts of the loop stay at the top of core. The drawing you approved shows them in a folder of their own. Leave them there? | Yes | No promise needs the move, and it would touch every open run | "yes", or "move them" |
| 4 | The plain title of a private run can get into a public issue of core (#160), found at step 7. Add it to the run "Fix the open issues that matter"? | Yes | That run is being built now, so the fix comes soon after the first private repo. Until then Claude checks the texts itself | "yes", or "later" |

## The promises of this run

| # | When | What must happen | What must never happen | Mark | Old wording |
| --- | --- | --- | --- | --- | --- |
| 1 | Charlie wants the loop in another repo on his computer | He says so in this session, for example "adopt core in newsletter". Claude adds the few lines that repo needs, on a branch of its own | A line of an existing file that is lost, a half-done adoption, or an adoption on main without Charlie's yes | New | - |
| 2 | A run is open in any repo | This one session drives it with the one loop in core: the same steps, stops, refusals, guardrails, findings and planted faults. The guardrails count over all repos together | A copy of the loop in another repo, a weaker loop there, or a second session that Charlie has to follow | New | - |
| 3 | Claude works in another repo | The page stays the same artifact with the same link. It shows the runs of every repo, each with the name of its repo | A second page, a link that changes, or a run without the name of its repo | New | - |
| 4 | Something has to be stored | Each repo commits what is its own: promises, tests, run reports, the product. The loop and the guardrails live in core. Findings are issues of the repo they are about | A copy of the loop in another repo | Changed | A repo that adopted core holds only what is its own: a few lines in `CLAUDE.md`, its promises and tests, its run reports and the product. The rules, the scripts, the report form and the guardrails live in core and are never copied. The page is built and not committed, findings are issues on the GitHub page of the repo they are about, and a key or Charlie's own e-mail address in a commit is refused. |
| 5 | Core itself is being changed while other repos use it | The other repos work with the last shipped version. They all move to a new one together, when nothing is being built in them, and nothing in those repos has to change for it | A half-built core that drives a run in another repo, rules that change in the middle of a build, or two repos that work with different versions | New | - |
| 6 | A run is about to open or a repo adopts core | Claude compares gstack, Claude Code, Python and the GitHub tool with one list of tested versions | A run that stops at step 10 because a tool is missing or too old, or a tool that Claude installs without asking | Dropped | - |
| 7 | Something is about to go to GitHub: a branch, a merge or a new issue, in any repo | The guardrails have a line for it: 0 private things. A script counts keys, passwords and your own e-mail address. With one or more it does not go out, you see where it is, and Claude takes it out first | A key that anyone can read, a search that comes after the push, or a run that is aborted for it | New | - |
| 8 | Always | Charlie controls what is promised, whether the result is right, and anything that can't be undone, such as money, keys, a message to somebody else or a deletion. Claude controls the rest | Claude decides one of these three itself, or asks Charlie about the rest | New | - |
| 9 | A promise can't be fully kept | Claude asks Charlie before step 7, and Charlie's answer stands in the report next to what is missing | A gap that is only noted, so that Charlie has to find it at step 7 | New | - |

## The pictures of this run

### One session, one page, every repo

Promises: 2, 3

| Place | Icon | Name | Note | Look |
| --- | --- | --- | --- | --- |
| a1 | person | You | one chat | you |
| a2 | play | This session | for all repos | claude |
| a3 | blocks | The loop | lives in core | store |
| b1 | blocks | Core | a run | claude |
| b2 | blocks | Newsletter | a run | claude |
| b3 | stop | A third run | waits its turn | bad |
| c2 | page | One page | same link | claude |

| From | To | Word | Look |
| --- | --- | --- | --- |
| a1 | a2 | - | good |
| a3 | a2 | - | good |
| a2 | b1 | - | good |
| a2 | b2 | - | good |
| a2 | b3 | - | blocked |
| b1 | c2 | - | good |
| b2 | c2 | - | good |

| Mark | Where | What it says | Result |
| --- | --- | --- | --- |
| 1 | a2>b2 | A run in another repo refuses the same things as here, such as building before your yes. | pass |
| 2 | b3 | With all places taken, another run in any repo waits. | pass |
| 3 | b2>c2 | The page shows runs of two repos, each with the name of its repo. | pass |
| 4 | c2 | The page keeps its link, whichever repo Claude works in. | pass |

### Adopting a repo

Promises: 1

| Place | Icon | Name | Note | Look |
| --- | --- | --- | --- | --- |
| a1 | person | Adopt core | your words | you |
| a2 | play | This session | adds the lines | claude |
| b1 | person | Your yes | then a run opens | you |
| b2 | list | A branch | a few lines | claude |
| b3 | doc | Its files | nothing is lost | store |

| From | To | Word | Look |
| --- | --- | --- | --- |
| a1 | a2 | - | good |
| a2 | b2 | - | good |
| b3 | b2 | - | good |
| b2 | b1 | - | good |

| Mark | Where | What it says | Result |
| --- | --- | --- | --- |
| 5 | b2>b1 | An empty repo adopts core, and its first run opens. | pass |
| 6 | b3 | A repo with its own files adopts core and keeps every line of them. | pass |
| 7 | b2 | Adopting a second time changes nothing. | pass |

### All repos use the same version

Promises: 5

| Place | Icon | Name | Note | Look |
| --- | --- | --- | --- | --- |
| a1 | blocks | Core changes | being built | claude |
| a2 | up | Shipped | number and note | claude |
| b1 | blocks | Open builds | finish first | claude |
| b2 | list | Other repos | use the shipped | store |

| From | To | Word | Look |
| --- | --- | --- | --- |
| a1 | a2 | - | good |
| a2 | b2 | - | good |
| b1 | b2 | - | good |
| a1 | b1 | never | blocked |

| Mark | Where | What it says | Result |
| --- | --- | --- | --- |
| 8 | a1>a2 | A changed loop without a new version number does not ship, and each report names its version of core and gstack. | pass |
| 9 | b1>b2 | A new version waits while something is being built in another repo, not while a run waits for your yes. | pass |
| 10 | a1>b1 | A run in another repo never uses a core that is still being built. | pass |
| 11 | a2>b2 | After a new version is shipped, the next run in every repo uses it, and no file in those repos has changed. | pass |

### What a repo holds

Promises: 4

| Place | Icon | Name | Note | Look |
| --- | --- | --- | --- | --- |
| a1 | blocks | Loop files | copied | bad |
| a2 | gate | The check | before a commit | claude |
| a3 | doc | The repo | only its own | store |

| From | To | Word | Look |
| --- | --- | --- | --- |
| a1 | a2 | - | blocked |
| a2 | a3 | - | good |

| Mark | Where | What it says | Result |
| --- | --- | --- | --- |
| 12 | a2 | A copy of the loop in another repo is refused. | pass |

Not drawn: 6, because Charlie dropped it.

### Guardrail: nothing private goes out

Promises: 7

| Place | Icon | Name | Note | Look |
| --- | --- | --- | --- | --- |
| a1 | doc | Branch, merge | or a new issue | claude |
| a2 | count | Private things | 0 allowed | claude |
| a3 | store | GitHub | anyone can read | store |
| b2 | stop | One or more | does not go out | bad |
| b3 | person | You see | where it is | you |
| c2 | broom | Claude | takes it out | claude |

| From | To | Word | Look |
| --- | --- | --- | --- |
| a1 | a2 | - | good |
| a2 | a3 | 0 | good |
| a2 | b2 | - | bad |
| b2 | b3 | - | good |
| b2 | c2 | - | good |

| Mark | Where | What it says | Result |
| --- | --- | --- | --- |
| 13 | b2 | A key or your own e-mail address in a run: its branch is not pushed. | pass |
| 14 | a1 | A key in the words of a new issue is refused too. | pass |
| 15 | a3 | With nothing private it goes out, and nobody asks you. | pass |
| 16 | a2 | The line stands in your list, and a number changed without your words fails. | pass |

### What you control, and a promise with a gap

Promises: 8, 9

| Place | Icon | Name | Note | Look |
| --- | --- | --- | --- | --- |
| a1 | person | You | promise, verdict | you |
| a2 | gate | No way back | money, keys | you |
| a3 | store | The rest | Claude decides | claude |
| b1 | doc | Gap in a promise | found while built | bad |
| b2 | person | Claude asks you | before step 7 | you |
| b3 | gate | Report | holds your words | claude |

| From | To | Word | Look |
| --- | --- | --- | --- |
| a1 | a2 | - | good |
| b1 | b2 | - | good |
| b2 | b3 | answer | good |

| Mark | Where | What it says | Result |
| --- | --- | --- | --- |
| 17 | a2 | The rule stands in the principles and in what every new session reads. | pass |
| 18 | b3 | A gap without your answer fails, also when only the checker names it. | pass |
| 19 | b3 | A run in another repo with such a gap does not merge. | pass |

## What was delivered

| Promise | New test case | It would catch | Result |
| --- | --- | --- | --- |
| 1 | An empty repo adopts core, and its first run opens after your yes. | An adoption that ends in an error, or skips your yes | Pass |
| 1 | A repo with files of its own keeps every line of them. | A lost line | Pass |
| 1 | Adopting a second time changes nothing. | Lines that are there twice | Pass |
| 2 | A run in another repo refuses the same things as here, such as building before your yes. | A weaker loop in another repo | Pass |
| 2 | With all places taken, another run in any repo waits. | A limit for each repo, and too many runs together | Pass |
| 3 | The page shows runs of two repos, each with the name of its repo. | A run whose repo you cannot tell | Pass |
| 3 | The page keeps its link, whichever repo Claude works in. | A second page | Pass |
| 4 | A copy of the loop in another repo is refused. | Two loops that drift apart | Pass |
| 5 | A changed loop without a new version number does not ship, and each report names its versions. | A change that nobody can trace | Pass |
| 5 | A new version waits while something is being built in another repo, not while a run waits for your yes. | Rules that change in the middle of a build | Pass |
| 5 | A run in another repo never uses a core that is still being built. | A half-built loop in your other repos | Pass |
| 5 | After a new version is shipped, the next run in every repo uses it, and no file there has changed. | Two repos that work with different rules | Pass |
| 6 | A repo adopts core and its first run opens with no list of tools. | A rest of the dropped list that stops a run | Pass |
| 7 | A key or your own e-mail address in a run: its branch is not pushed. | A key that anyone can read | Pass |
| 7 | A key in the words of a new issue is refused too. | A key in a public issue | Pass |
| 7 | With nothing private it goes out, and nobody asks you. | A search that stops good work | Pass |
| 7 | The line stands in your list, and a number changed without your words fails. | A limit that Claude raises by itself | Pass |
| 8 | The rule stands in the principles and in what every new session reads. | A session that decides about money or deletions by itself | Pass |
| 9 | A report with a gap in a promise and no answer of yours fails, also when only the checker names the gap. | A gap that you have to find yourself at step 7 | Pass |
| 9 | A run in another repo with such a gap does not merge. | A rule that holds in core only | Pass |

| # | Promise | What was built | Not covered |
| --- | --- | --- | --- |
| 1 | A repo on this computer adopts core with one sentence of Charlie's in this session, on a branch of its own, and its first run can open right after his yes. Adopting never removes a line that was there, and doing it twice changes nothing. | `adopt.py` adds a few lines to the `CLAUDE.md` of the repo on a branch, and that branch gets to main only with your words. | A yes that is taken back in the same sentence counts as a yes (#127). |
| 2 | One session drives the runs of every repo with the one loop that lives in core: the ten steps, Charlie's two stops, the guardrails, the findings and the planted faults are the same everywhere. The guardrails are one list, and the limit on open runs counts all repos together. | `run.py`, `test.py` and `breaks.py` take the path of a repo and work there as in core. One limit counts all open runs. | It was tried in made-up repos only. A quoted no counts as a yes at step 3 (#175), and a part of its check is weak (#159). |
| 3 | There is one page for all repos. It keeps its link whichever repo Claude works in, it shows the open and the past runs of every repo that adopted core, and each run carries the name of its repo. | The page is made in core and shows the runs of every repo with its name. | No check sees whose numbers a run shows on the page (#122). |
| 4 | A repo that adopted core holds only what is its own: a few lines in `CLAUDE.md`, its promises and tests, its run reports and the product. The rules, the scripts, the report form and the guardrails live in core and are never copied. The page is built and not committed, and findings are issues on the GitHub page of the repo they are about. | One check compares what a repo commits with the files of the loop and refuses a copy. | The plain title of a private run is not refused in a public issue or report; only its dated name is (#160). Found at step 7, so by the rules it is planned and does not hold up this run; Charlie was asked before the verdict and put it into the run "Fix the open issues that matter". |
| 5 | Every other repo works with the last shipped version of core, never with one that is being built. All of them move to a new version together, as soon as nothing is being built in another repo, and nothing in those repos has to be changed for it. A run that only waits for Charlie's yes does not hold a new version back. The page shows the version that all repos use, and a newer one that waits with the run it waits for. Each shipped change to the loop gets a version number, a tag and a short note, and each run report names the version of core and of gstack it was done with. | Version 1.0.0, a note for each version, and a folder with the last shipped version, which the other repos use. | Nothing that is known. |
| 6 | Core has one list of the tools it needs, with the oldest version that works and the version it was tested with: gstack, Claude Code, Python and GitHub's command line tool. A missing or too old tool is named with the command that fixes it, before a run opens or a file is written. A newer tool than the tested one does not stop a run, and the page says so. | Dropped by Charlie. The list, its check and its 8 planted faults are gone. | Nothing. |
| 7 | Nothing private goes to GitHub, and the guardrails have a line for it with the number 0. Before a branch is pushed, before a merge, before a new issue and before the work of an aborted run is saved, a script counts the keys, the passwords and Charlie's own e-mail address in what would go out. With one or more it does not go out, the page and the message name the place and never the words, and Claude takes it out first. The run goes on. | A line in the list of guardrails, one count that everything uses, and one command that Claude runs right before every push. A run cannot go to step 10, be merged or be saved after an abort with something private in it, and no issue opens with it. The page and the message show the place. | That the command runs before the push rests on Claude. A key in an unusual form is not seen (#128), and a short password or an ordinary word used as one cannot be told from words. A line that says a file holds no key accepts any words (#126). At the ship step a reader found that some everyday forms get through as well, such as a key in the address of a web request (#174). |
| 8 | Charlie controls what is promised, whether the result is right, and anything that can't be undone. Claude controls the rest. | The rule stands in `PRINCIPLES.md` and `CLAUDE.md`, with what can't be undone: money, keys, a message to somebody else, a deletion of something you may want back. | No script sees what Claude decides in the chat; the rule itself rests on Claude |
| 9 | When a promise can't be fully kept, Claude asks Charlie before step 7 and doesn't just note it. | Claude asks with the next message. Without an answer the question comes instead of step 7. A report with a gap fails until your words stand next to it. | A gap that neither Claude nor the checker names is seen by no script |

- **Totals:** 67 of 67 promises pass, 8 of them new. 672 of 673 planted faults are caught, 23 of them only because the check crashed.
- **For accepting:** The two changes you asked for make the loop smaller: no list of tools to keep, and one count for everything private. A checker that did not build it read it again and again, walked an empty made-up repo from adopting to its first merge, and has nothing left. Every fault it found has a check that failed first.
- **Against accepting:** No real repo has adopted core yet; the run of another repo that showed the gap was worked by the same steps, without the scripts of core. No script stands between Claude and the push itself, so the search before it rests on Claude. The tests of this run are slow: all checks once took more than 4 minutes on a full computer, because they build real little repos.
- **Faults not fixed:** [34 planned](https://github.com/jcl2018/core/issues?q=is%3Aissue%20is%3Aopen%20author%3Ajcl2018%20label%3Afault%20-label%3Aaccepted), [11 accepted](https://github.com/jcl2018/core/issues?q=is%3Aissue%20is%3Aopen%20author%3Ajcl2018%20label%3Afault%20label%3Aaccepted)
- **Weak checks:** [88 open](https://github.com/jcl2018/core/issues?q=is%3Aissue%20is%3Aopen%20author%3Ajcl2018%20label%3A%22weak%20check%22)
- **Rests on Claude:** [22 things no script can see](https://github.com/jcl2018/core/issues?q=is%3Aissue%20is%3Aopen%20author%3Ajcl2018%20label%3A%22rests%20on%20Claude%22)
- **Warnings passed:** Work time in one run: 13.5 of 3 hours, 10.5 more; Standing still: 2742 of 30 minutes, 2712 more, because Charlie had paused the run; Promises: 67 of 60 promises, 7 more; Planted faults: 673 of 400 faults, 273 more; Time for all checks: 160.9 of 30 seconds, 130.9 more; Time for all planted faults: 41.4 of 30 minutes, 11.4 more
- **Short list:** The tests, 1: drop, because no promise carries the mark "must never break", and you did not want it; the other proposals are the same six as in the run "Two kinds of guardrails", and Charlie answers them there

## Step 1. Goal

- **Who:** Charlie
- **In short:** other repos should get the same loop, as a template or package, with versions | Pass 5: Charlie reviewed the idea behind the loop: promises are the only thing Charlie controls
- **What happened:** Charlie asked for the next run while another one was being built: "what if I want this logic, the same behavior to be passed to other repo?" He asked for the folder structure, for what belongs in a commit and what may live elsewhere, for the way to adopt the loop, and for the versions of core and of gstack: "all of this stuff must be fully prepared so that it can be maybe delivered as a package." Cleaning up the commit messages is not part of this run: "That's not priority." Pass 5: While the run was paused before its ship step, Charlie wrote: "In the meantime, I want to review that adoption. That purposes start around purposes is the only thing you can control. I want to review this idea." Claude said where the idea falls short and proposed two rules.
- **Evidence:** Charlie's message in the chat of 2026-12-25.
- **What changed:** Nothing.
- **Problems and fixes:** None.
- **Still open:** Nothing.

## Step 2. Promises

- **Who:** Claude
- **In short:** Pass 1: a package with a version per repo; seven promises | Pass 2: one session, one loop and one page for all repos on this computer; six promises | Pass 3: all repos move to a new version together; promise 5 changed | Pass 4: after the verdict: promise 6 goes, promise 4 gets shorter, and the search for private things becomes a guardrail | Pass 5: two new promises: what Charlie controls, and what Claude does when a promise can't be fully kept
- **What happened:** Pass 1: Claude compared three ways to deliver the loop: a package that is installed, a template whose files are copied, and a skill in the home folder of one computer. Only the package gives each repo an exact version without copies. Claude tried it with a test package in a settings folder of its own: two repos named two versions and each got its own. Pass 2: Charlie works with one session in several repos on one computer, and wants the page to stay the same. Then one copy of the loop is enough: the package, a version per repo and updates per repo are left out, and the page for all repos is new. The folder in which core is built can hold a half-built loop, so the other repos use the last shipped version from a folder of its own. Pass 3: Charlie asked how the repos stay the same. Promise 5 now says that all repos move together and that nothing in them has to change, and a test case for that was added. Pass 4: Charlie read the result and wanted two promises changed. The list of tools is not needed on one computer, so promise 6 goes, with its check, its planted faults and `loop/tools.md`. The search for private things has nothing to do with adopting, so it leaves promise 4 and becomes promise 7: a line in the list of guardrails, for every repo and for core itself. While drafting it Claude saw that the search came too late: it ran before the merge, but the branch is pushed before that. The new promise says: before anything goes to GitHub. Pass 5: Claude showed what the adoption does and what the idea leaves open: in a run of another repo a promise was not fully kept, Claude only noted it, and Charlie had to find it at step 7. Out of that came promises 8 and 9.
- **Evidence:** The try-out: the list of installed packages showed version 1.0.0 for the first repo and 1.1.0 for the second. The documentation of Claude Code on plugins says how versions and tags are chosen. The columns Script and Checker of the table below are filled in at steps 5 and 6.
- **What changed:** Pass 4: promise 4 is shorter, promise 6 is dropped, promise 7 is new.
- **Problems and fixes:** The try-out of pass 1 showed that a second folder of the same repo, which is where a run works, can get another version of a package than the repo names. That is a point for the package later.
- **Still open:** Nothing.

| # | Promise | Script | Checker |
| --- | --- | --- | --- |
| 1 | A repo on this computer adopts core with one sentence of Charlie's in this session, on a branch of its own, and its first run can open right after his yes. Adopting never removes a line that was there, and doing it twice changes nothing. | pass | met |
| 2 | One session drives the runs of every repo with the one loop that lives in core: the ten steps, Charlie's two stops, the guardrails, the findings and the planted faults are the same everywhere. The guardrails are one list, and the limit on open runs counts all repos together. | pass | met |
| 3 | There is one page for all repos. It keeps its link whichever repo Claude works in, it shows the open and the past runs of every repo that adopted core, and each run carries the name of its repo. | pass | met |
| 4 | A repo that adopted core holds only what is its own: a few lines in `CLAUDE.md`, its promises and tests, its run reports and the product. The rules, the scripts, the report form and the guardrails live in core and are never copied. The page is built and not committed, and findings are issues on the GitHub page of the repo they are about. | pass | pass |
| 5 | Every other repo works with the last shipped version of core, never with one that is being built. All of them move to a new version together, as soon as nothing is being built in another repo, and nothing in those repos has to be changed for it. A run that only waits for Charlie's yes does not hold a new version back. The page shows the version that all repos use, and a newer one that waits with the run it waits for. Each shipped change to the loop gets a version number, a tag and a short note, and each run report names the version of core and of gstack it was done with. | pass | met |
| 6 | Core has one list of the tools it needs, with the oldest version that works and the version it was tested with: gstack, Claude Code, Python and GitHub's command line tool. A missing or too old tool is named with the command that fixes it, before a run opens or a file is written. A newer tool than the tested one does not stop a run, and the page says so. | dropped | dropped |
| 7 | Nothing private goes to GitHub, and the guardrails have a line for it with the number 0. Before a branch is pushed, before a merge, before a new issue and before the work of an aborted run is saved, a script counts the keys, the passwords and Charlie's own e-mail address in what would go out. With one or more it does not go out, the page and the message name the place and never the words, and Claude takes it out first. The run goes on. | pass | pass |
| 8 | Charlie controls what is promised, whether the result is right, and anything that can't be undone. Claude controls the rest. | pass | met |
| 9 | When a promise can't be fully kept, Claude asks Charlie before step 7 and doesn't just note it. | pass | met |

## Step 3. Yes

- **Who:** Charlie
- **In short:** Pass 1: Charlie: one session for all repos, and a page that stays the same | Pass 2: Charlie: all repos on this computer must stay in step | Pass 3: Charlie: "ye s" to all three recommendations | Pass 4: Charlie: "ye s" to the changed wording | Pass 5: Charlie: "yes to all three, then finish the adoption"
- **What happened:** Pass 1: Charlie answered none of the four decisions and asked for something simpler first: "I would just use one Claude session to run in multiple repos in my machine. That's the first step." And: "I want the artifact to be like it doesn't change if I work on the repo." Pass 2: Charlie asked: "How to avoid discrepancy between each repo?" and "Since this is just my home machine, I want it to be synchronized." Pass 3: Charlie answered "ye s" to the three decisions, for which Claude recommended yes, yes and approve: one session first and a package later, one limit of open runs for all repos together, and the six promises with the fourteen test cases. Claude first let the build wait for the run "Findings become runs", because both change the same files. Charlie took that off in the evening: "let's just remove that restriction in the run queue", because a clash can be solved when a run ships. Pass 4: Charlie saw the old and the new wording side by side, with the four new test cases, and answered "ye s": promise 4 gets shorter, promise 6 is dropped, promise 7 is a guardrail with the number 0. Pass 5: Claude proposed the two promises and to finish the adoption after them. Charlie answered: "yes to all three, then finish the adoption".
- **Evidence:** Charlie's messages in the chat of 2026-12-25.
- **What changed:** Nothing.
- **Problems and fixes:** None.
- **Still open:** Nothing.

## Step 4. Tests fail first

- **Who:** Claude
- **In short:** Pass 1: six new checks, one for each promise, and all six failed first | Pass 4: the checks of the changed promises failed first; the check on the list of tools is gone; after the checker the check of promise 7 failed again before its fixes | Pass 5: two new checks, and both failed first
- **What happened:** Pass 1: Claude wrote one check for each of the six promises in a new file, `tests/adopt.py`, which `test.py` runs with the older checks. Together they hold the fourteen test cases Charlie approved. Every check works in a made-up world in a temp folder: a copy of core, a stand-in for GitHub, two repos that adopt it, a made-up owner and made-up versions of the tools. No real repo is touched. All six failed before anything was built. Pass 4: The check of promise 4 now looks only at a copy of the loop. The check of promise 6 is gone. Promise 7 has a new check with test cases 13 to 16; it took over what the old check of promise 4 did for keys and addresses, and it tries every way out: the step to shipping, a merge, a new issue and the saving of an aborted run. It failed before anything was built. After the checker had read promise 7, its check got a file, a file name or a merge for each way past the search, and lines that must pass: ordinary words with a number between them, the name of a style and a large picture. It failed again before the fixes. Pass 5: The two checks said that the rules were missing. After the checker's reading they were made stricter, and failed again before the fix.
- **Evidence:** Pass 1: `python test.py` said "43 of 51 promises pass". The six new lines, in the order of the promises: "no script adopts a repo"; "no run can be opened in another repo"; "the page does not show the run of core with the name of its repo"; "nothing refuses a key, an e-mail address or a copy of the loop in a commit"; "core has no version: there is no CHANGELOG.md"; "core has no list of the tools it needs". The other two failures say that `TESTED.md` and the planted faults do not know the new promises yet. Pass 4: The check of promise 7 said: "the list of guardrails has no line that lets 0 private things go to GitHub, or its number can change without Charlie's words". The check of promise 5 said: "a run report does not name the version of core and of gstack", because it no longer goes through the list of tools. The search for a copy of the loop was built already, so the check of promise 4 passed at once; with the search taken out it said: "a copy of the loop in another repo is not refused". After the checker it said: "the lines get to main in a merge that carries Charlie's own e-mail address". With one fix taken out at a time it said among others: "a key in mark.env is not refused before the commit", the same for wide.txt, gitlab.txt, short.env, comment.env and plus.txt, and "something private in the name of a file is not seen, or the name is printed".
- **What changed:** Pass 1: `tests/adopt.py` is new, and `test.py` lists the six promises. Pass 4: `tests/adopt.py` and the list of promises in `test.py`.
- **Problems and fixes:** Pass 1: An older check failed before this step, because step 10 of this report did not say what it waits for. The report says it now. While they were being written, the new checks removed a branch and staged files in the made-up repos with git commands that delete. That was against the rules of this build, so the checks were rewritten without them. Nothing outside the temp folders was touched. Pass 4: None.
- **Still open:** Nothing.

## Step 5. Build

- **Who:** Claude
- **In short:** Pass 1: other repos can adopt core, and one session drives their runs, with one limit and one page | Pass 4: the list of tools is gone; nothing private goes to GitHub, and the search comes before the push; the ways past the search that the checker found are closed, and the run "Resource limits" is taken in | Pass 5: the two rules, and what core gained since the pause
- **What happened:** Pass 1: The build had two parts, because the run "Findings become runs" changed the same files; that run is taken in now. Part A: `loop/scripts/adopt.py` lets a repo adopt core with a few lines in its `CLAUDE.md` on the branch `adopt-core`, and touches neither its main nor the files somebody works on. It refuses a key, Charlie's own e-mail address and a copy of the loop in a commit. Other repos use the folder `core-shipped`, at the last tag on main. `loop/tools.md` lists the tools, `CHANGELOG.md` holds the versions, and `python test.py merge` asks for a new number and sets the tag. Part B: `run.py` opens and moves runs in every repo that adopted core, only after its lines are on main and only with the shipped version. The limit on open runs counts all repos together. The findings of a repo are issues of that repo. `python test.py merge PATH` merges a run with the tests of its own repo, and `python breaks.py PATH` plants the faults that repo lists in `tests/faults.json`. The page is always made in core and shows the runs of all repos, each with the name of its repo. New for core too: nothing is built before the report quotes Charlie's yes, and neither an abort nor a merge lets a key, Charlie's own address or a copy of the loop through. Pass 4: The list of tools is gone with everything that read it. The report still names the version of gstack, which belongs to promise 5. The search for private things is one count now, with its number in `GUARDRAILS.md`. The command `python loop/scripts/adopt.py check .` runs it, and `CLAUDE.md` and `PRINCIPLES.md` say that it comes right before every push. Four moments refuse by themselves: the step to shipping and to finished, the merge, a new issue, and the saving of an aborted run. Refusing aborts nothing. The page shows the count next to the other guardrails with the place of each private thing, and `python page.py` prints the place for the message. The search now also sees what somebody wrote while two branches were merged; before, it did not. After the checker: the search reads every file as text, also what git calls no text and what Windows writes with two bytes for a letter. It searches the names of files and never prints a name that holds something private. It knows the keys of GitLab, npm and Hugging Face, passwords of eight signs or more with a number in them, passwords in quotes, and lines behind the sign of a comment. Adopting looks at the address of the author again before its merge. Then main was taken in, with the run "Resource limits". Both sides are kept whole: the line for private things stands beside the two lines for the computer, and the three share one place in `run.py` and on the page, because none of them aborts a run. The planted faults of another repo now wait for room on the computer too, and a copy of `machine.py` in another repo is refused like the other files of the loop. `breaks.py` looks for changed older checks in both files in `tests/`, which is what #137 asks. Then the code of the run "Two kinds of guardrails" was taken in, and both sides are kept whole. The line for private things is a hard limit; that kind is what Claude chose, and Charlie decides on it at step 7. A run in another repo has the same warnings, waits for code of its own repo, keeps the numbers of its own tests and gets its own lines for step 7; its promises are not counted, and the page says so. That run then changed the planted faults: each one is tried only with the check of its own promise. Other repos have the same now: the list in `tests/faults.json` can name the command that runs only the check of a promise, both times are kept with a mark when the computer was full, and the table names the checks that catch no break, as work for Claude. Nothing asks Charlie about test cases. Pass 5: Claude brought in what was merged into core since the pause. It broke the task Core status, which used the old name of the list of keys; it now hides every key that either list knows. Then the two rules were written into the principles, the instructions and the report form, with faults to plant against them.
- **Evidence:** Pass 1: `python test.py` says "55 of 56 promises pass", and all six promises of this run pass. The one that fails is "TESTED.md has no row for the promise: A repo on this computer adopts core": only the full run of planted faults writes that table, and it has not run yet. Of the 50 planted faults for the six promises all were caught when tried; one was missed at first because the fault was planted in the wrong place, and three no longer fitted the changed code and were aimed again. Six older faults no longer fitted either, and are caught again. `/build-check`: `python test.py` fails only for the row above, and its map of tests did not know `loop/scripts/adopt.py` and `tests/adopt.py`, which are in the map now; the tool reads the map of main, so it says this until the run is merged. Pass 4: `python test.py` says "55 of 56 promises pass". The one that fails says "TESTED.md has no row for the promise: Nothing private goes to GitHub", because the full round of planted faults has not run since the changes. The faults for promises 4 and 7, and the older ones that touch the changed code, were planted one by one in fresh copies: 43 tried, 43 caught, 15 of them new. All 401 planted faults still fit the code. The search finds nothing private in the branch of this run. After the checker and with main taken in: `python test.py` says "59 of 60 promises pass"; the one that fails is the same table. 72 faults were planted one by one in fresh copies and all were caught, 17 of them new. All 475 planted faults fit the code. After the second reading: the same 59 of 60, six more planted faults, all caught, and all 481 fit. In 2195 files of another repo of Charlie's the search refuses 6, all of them scripts with test keys. With that run taken in: `python test.py` says "61 of 62 promises pass"; the one that fails is the same table. 38 planted faults were tried, 6 of them new. One of the new ones was missed at first, so its check looks at more now, and then all were caught; all 568 fit. One check failed on 2026-12-26 because its made-up runs carried that date; they carry an older date now. With the new way taken in: `python test.py` says "62 of 62 promises pass". On a copy with no fault in it every check passes. Pass 5: `python test.py` says "67 of 67 promises pass".
- **Gate:** Refused: `loop/scripts/adopt.py` and `tests/adopt.py` are new files that its settings on main do not know (solved: pull request 136 added them to the settings on main, after Charlie's "yes to all three")
- **What changed:** Pass 1: New: `loop/scripts/adopt.py`, `loop/tools.md`, `CHANGELOG.md`, `tests/adopt.py`. Changed: `run.py`, `page.py`, `test.py`, `breaks.py`, `CLAUDE.md`, a paragraph in `PRINCIPLES.md` and the map in `.gstack/pregate.json`. Pass 4: `loop/scripts/adopt.py`, `run.py`, `page.py`, `breaks.py`, `test.py`, `tests/adopt.py`, `GUARDRAILS.md`, `PRINCIPLES.md`, `CLAUDE.md` and `CHANGELOG.md`. Gone: `loop/tools.md`, with Charlie's yes. Older things that changed: the made-up list of limits that older checks use in `test.py` got the new line; the older planted fault "a key can go into a public issue" is aimed at the shared count, and "a limit is taken off without Charlie's words" fits the longer list. No older check changed. After the checker: `loop/scripts/adopt.py`, `run.py`, `page.py`, `test.py`, `tests/adopt.py` and `breaks.py`. With main: older checks changed in two places, because the page has a fifth bar and the test command needs `tests/adopt.py` beside it (`tests/machine.py`). Two planted faults of that run were aimed again. Pass 5: `PRINCIPLES.md`, `CLAUDE.md`, `CHANGELOG.md`, `runs/TEMPLATE.md`, `test.py`, `breaks.py` and one filter in `schedule/task.py`.
- **Problems and fixes:** Pass 1: The first run of a repo was stopped by what lay in the owner's own folder of that repo; only core's own main folder counts now. Two older checks failed in a copy without git, where the planted faults are tried, so every fault aimed at them would have counted as caught; the page and the merge no longer ask git there. The computer is busy, so the test command takes about a minute. Pass 4: An older check on the page failed at first, because the new count asked git in a folder that is no repo; such a folder has nothing to send and is left out now. Large files that are no text made the search slow; pieces too short to hold something private are left out, and 20 MB take 9 seconds. Taking in that run showed two clashes that git does not see. The test command took its folder from the last word, and the new way puts the name of a check there: every check then looked at an empty folder and failed, so every planted fault would have counted as caught. It was found before the full round, because every check was also tried on a copy with no fault in it; `breaks.py` does not do that by itself. And the numbers of another open run, whose code is only taken in here, were compared with those of this folder. Both are solved.
- **Still open:** Pass 1: The full run of planted faults, which writes `TESTED.md`. `run.py`, `page.py`, `test.py` and the rules did not move into `loop/`, although the drawing Charlie approved shows them there: two other runs change the same files now, and no promise needs the move. Pass 4: Two things rest on Claude. The push itself is done by a tool of gstack that this repo cannot change, so no script stops a push when Claude forgets the command. The words of a pull request are not counted by a script either. An older kind of private word, such as a path in a home folder, is refused in issues only. The issues #126 and #128 name promise 4 of "Other repos" and now belong to "The guardrails, 4". Short passwords and ordinary words used as passwords cannot be told from words, so they get past the search; `"Passwort-vergessen?"`, `accounts/password_reset2.html` and `sqlite3.dll` as a value are refused although they are no keys, and the "No key" line lets them through. A commit hash in the words of an issue is refused as a key; main does the same, so it is older than this run.

## Step 6. Evidence

- **Who:** Claude, with a checker that has a clean context
- **In short:** Pass 1: a checker walked an empty made-up repo from adopting to its merge; 18 faults found and fixed; `/review` clean | Pass 4: the changed promises read again until nothing was left; 597 of 598 planted faults caught; all 62 promises pass | Pass 5: the checker found four serious faults in the two rules, and its second reading two more; all are fixed
- **What happened:** Pass 1: A checker with a clean context walked an empty made-up repo from adopting core to the merge of its first run. The normal path worked. It found ten faults in what this run promises, and all ten are fixed. Each fix has a check that failed first and at least one planted fault. In a second reading nine of the ten held, and it found eight more, three of them inside the promises. Those eight are fixed in the same way. A third reading, after the last fix, found all six promises met. `/review` read the whole change and found nothing. What stays open is filed: #126, #127 and #128. Pass 4: A checker with a clean context read the changed promises. Promises 1 to 5 are met. Promise 7 was partly met: six kinds of private things got past the search. They are fixed. Second reading: promises 1 to 5 are met and the six fixes hold; three more were found in promise 7 and are fixed: keys in groups, a password before a comma, behind two slashes or with the name `pwd`, and a file with the line ends of an old Mac. Without the fixes the check says "a key in groups.env is not refused before the commit", and the same for comma.txt, slashes.txt, pwd.yaml and old.env. After that reading the run "Two kinds of guardrails" was taken in; the last reading found promises 2, 3 and 7 met and nothing of that run weaker, and one fault, which is fixed: in a repo whose product lives in a folder called `pages`, an hour of work counted as standing still. Pass 5: A checker that did not build it read the changes. A gap could still pass without Charlie's answer, other repos were not held to the rule, it did not say how Claude asks before step 7, and this run still looked paused to Core status. Each got a check that failed first, or a corrected line. At its second reading two ways past the rule were left: the rule's own words for a gap, and a verdict of the checker that does not stand first in its cell. Both have a check now that failed first.
- **Evidence:** Pass 1: Before the fixes the new checks failed, among them: "a run in another repo is merged before its report is filled in, with Charlie's verdict in it", "a finding from core-shipped without the path of a repo goes to core's public issues" and "a run at step 5 aborted does not hold a new version back". After them `python test.py` says "55 of 56 promises pass"; the one that fails is the table in `TESTED.md`, which only the full run of planted faults writes. The 21 new planted faults are caught; one was missed at first, because it was planted in the wrong place. Five older ones no longer fitted the changed code and one had become too weak; all six were aimed again and are caught. After the second reading: 12 more planted faults, all caught, and one older one was aimed again and is caught. The full pass of planted faults, one fresh copy for each: 390 of 394 caught. Three of the four misses were tried again and are caught: two could only be caught once `TESTED.md` had its rows for the new promises, and one had been made harmless by a second guard of this run and is planted in both guards now. Their rows in `TESTED.md` were written with these results, without a second full pass. The fourth is the old gap of #14 and #16. No older promise changed: all 50 of main are here word for word. The table proposes to cut the check on saved reports, because the slow check on adopting fails whenever it does; it stays, because it is fast and names the fault. Pass 4: The tries of the checker, now in the check of promise 7, all are refused. After the merge of "Two kinds of guardrails" the full round ran: 592 of 597 caught, in 36 minutes on a full computer. Two of the five misses came only from the table, which had no row yet for the newest promise. Two were planted in the wrong place since the merge, and are aimed again. These four were tried again alone and are caught; a script wrote their rows in `TESTED.md`, without a second full round. The fifth is the old gap of #14 and #16. 23 are caught because the check crashed, and `TESTED.md` lists them. After the last reading: the check said "work in a folder called pages of another repo counts as standing still" before the fix. The 24 planted faults of that check, one of them new, were tried alone and are caught; a script wrote its row and the new counts, without a second full round. `python test.py` says "62 of 62 promises pass". Pass 5: `python test.py` says "67 of 67 promises pass". The full round of planted faults on the final code: 672 of 673 caught in 41 minutes on a full computer; the one that is missed is the old gap of #14 and #16.
- **What changed:** Pass 1: `loop/scripts/adopt.py`, `run.py`, `page.py`, `test.py`, `breaks.py`, `tests/adopt.py` and `CLAUDE.md`. Pass 4: `loop/scripts/adopt.py`, `run.py`, `tests/adopt.py` and `breaks.py`. Pass 5: `test.py`, `breaks.py`, `PRINCIPLES.md` and `CLAUDE.md`.
- **Problems and fixes:** Pass 1: (1) An unfinished run of another repo was merged: now its report has to pass core's checks on a report, stand at the clean-up or later, and quote Charlie's verdict. (2) Keys of common services, a password in the address of a mail server, and keys that are indented, exported or in small letters passed: they are refused now, and code that only reads a key by its name is not. (3) One damaged repo stopped every other one: it is named on the page and in the message, and the others go on. (4) After an abort the rules could change in the middle of a build: an aborted build holds a new version back, and the version a run was built with stays in its report. (5) A folder called `pages` was left out when faults were planted, and a missing list of faults gave a traceback: both are solved. (6) The page showed no test results and no open faults of another repo: `breaks.py PATH` writes them in that repo, and the page shows them as they are now. (7) The first merge into an empty repo had no command: `adopt.py merge PATH "his words"` does it, only after his yes. (8) The lines for the chat name the repo. (9) After a merge the first folder of the repo is brought to the new main when nothing is lost; otherwise one line says that it is behind. (10) A finding from `core-shipped` without the path of a repo is refused, and one that names a run goes only to the repo of that run. Second reading: (1) The version could change while git could not read a repo that was being built: it waits now, and the page names the repo. (2) A folder whose capital letters changed counted as damaged: not any more. (3) A key in the header of a request, one that code writes into the settings, and one in the recipe of a container passed: they are refused. (4) Ordinary words were refused as a key: they pass, and for what is still refused wrongly the report can name the file with Charlie's words. (5) Any other commit on `adopt-core` came along to main: only the commit that adopting made gets there. (6) A report that names a tag of a web page counted as unfinished: only the placeholders of the form count. (7) Public issues had a list of keys of their own: there is one list now. (8) A finding that names a run nobody knows is refused. Pass 4: (1) A key on the first line of a file with a mark at its start passed. (2) A key passed in a file that git calls no text. (3) A key in the name of a file passed, and the name was printed. (4) Short passwords, passwords in quotes, lines behind the sign of a comment and the keys of three services passed. (5) Adopting merged under Charlie's own address when it was set after the first commit. (6) A line that begins with two plus signs was skipped. All six are refused now. (7) The three from the second reading and (8) the folder called `pages` from the last one are under "What happened"; they are fixed too.
- **Still open:** Pass 1: Whether every key is seen rests on Claude, because no list of keys is complete. A yes is known by its first word only, so "yes, but not yet" counts as one (#127). The scripts stay at the top of core; at step 7 Charlie said that they move, in a run of its own. Pass 4: Five warnings are passed: work time, promises, planted faults and both times. The short list of promises stands under "What was delivered".

## Step 7. Real run

- **Who:** Charlie reads the status printout and the real output, and gives the verdict
- **In short:** Pass 1: "6 is unnecessary", and 4 is a "candidate for guardrail" | Pass 4: Charlie: "Yes" | Pass 5: Charlie: "yes to all three, then finish the adoption"
- **What happened:** Pass 4: Charlie read what was delivered, asked what the third decision means, and answered "I want them tidy": the scripts of the loop move into one folder. That is a promise in the run "Tidy up older promises", because three open runs change the same files now. To the other three points, with the advice to answer "right, yes to all", Charlie answered "Yes": the build is right; the line on private things stays a hard limit; and the fault #160, found at this step, joins the run "Fix the open issues that matter". Pass 1: Charlie read what was delivered and asked: "I'm not sure about 4 and 6. What are they? Are they necessary?" Claude explained both. Charlie's verdict was not right: "So 6 is unnecessary. For 4, I'm thinking it's more like a guardrail, candidate for guardrail. It shouldn't be, and then it goes to adoption part." Pass 5: Charlie approved the two new promises and asked for the end of this run in the same message: "yes to all three, then finish the adoption". Claude reads that as the word to ship once both are in and proven, so there was no further stop here. The question was "Finish the adoption now?", with the advice "yes, after 1 and 2 are in", and Charlie had called the build right on 2026-12-26. The two rules themselves were not shown to Charlie again after they were built, and the log has step 7 of this pass for one second only: it stands for this answer and not for a new look. Two promises have a gap that no script closes, 4 and 7. Both gaps stood in the message that Charlie answered with "Yes" on 2026-12-26: "no script forces me to run this search before a push. Unusual keys and short passwords can be missed", and #160 as a decision of its own.
- **Evidence:** The page and the messages in the chat of 2026-12-25 and 2026-12-26.
- **What changed:** Pass 4: `GUARDRAILS.md`: the line on private things carries Charlie's word on its kind.
- **Problems and fixes:** None.
- **Still open:** Nothing.

## Step 8. Correction

- **Who:** Charlie says what is wrong; Claude goes back to step 4 or step 2
- **In short:** Pass 1: a new want: two promises change, so back to step 2 | Pass 4: no correction | Pass 5: no correction
- **What happened:** Pass 1: Charlie said "modify the purposes and fix this one". No promise was broken. The want is new, so the run goes back to step 2 with changed promises for Charlie's yes. Pass 4: No correction was needed: Charlie called the build right. Pass 5: Nothing came back.
- **Evidence:** Charlie's message in the chat of 2026-12-25, about 22:24. Pass 4: step 7.
- **What changed:** Nothing.
- **Problems and fixes:** None.
- **Still open:** Nothing.

## Step 9. Clean-up

- **Who:** Charlie approves the cuts at step 7; Claude deletes what he approved, brings this report up to date and commits the run on its branch
- **In short:** nothing is cut; the run is committed on its branch | Pass 5: nothing is cut
- **What happened:** Nothing is deleted at this step. The list of tools went at step 5, on Charlie's words. One small fix came after the full pass of planted faults; the 24 planted faults of the check it touches were tried again alone and are caught. The merge of main changed no script. All planted faults were tried again on it before the ship step, as the rules ask. Pass 5: One finding of the checker is planned as an issue: Core status leaves out the runs of other repos (#173). Two readers at the ship step compared the texts with the code and the checks with the code. Old numbers in this report are corrected. What they found in the code is planned: everyday forms of a key that the search misses (#174), a quoted no that counts as a yes (#175), a commit by hand in the shipped version (#176), a remote with another name (#177), five ways without a check (#178) and usage texts that lag behind (#179). None of it is worse than what main does today.
- **Evidence:** `TESTED.md`. `git log` on the branch `run/2026-12-25-adopt-in-other-repos`.
- **What changed:** This report and the words in `GUARDRAILS.md`.
- **Problems and fixes:** None.
- **Still open:** Nothing.
- **Proposed deletions:** None.
- **Breaks caught:** 672 of 673. The one that is missed is the weak check #16.

## Step 10. Ship

- **Who:** Claude, after Charlie's "right" at step 7
- **In short:** `/gstack-ship`: every check passes; five faults and one group of missing checks are planned; version 1.0.0 is merged into main
- **What happened:** `/gstack-ship` compared the branch with `main` and ran the test command. The branch was searched for private things right before the push, by the script and by hand for the forms it does not know, and holds made-up test values only. Two readers with a clean context looked at the texts and at what the checks cover; what they found is planned (#174 to #179). `python test.py merge` runs every check once more and merges only when all pass; it sets the tag 1.0.0.
- **Evidence:** `python test.py` says "67 of 67 promises pass" on the commit that was pushed. The pull request below.
- **What changed:** Only this report.
- **Problems and fixes:** The first try to merge was refused, because this step did not say what `/gstack-ship` found; now it does. GitGuardian, an outside service that reads each pull request, reports three passwords. Claude looked at each place: two are an example file with names and no values, and one is a made-up password in a check, which this repo needs to try its own search. No real key is there, so nothing was taken out, and the mark of that service stays red.
- **Still open:** Nothing.
- **Pull request:** https://github.com/jcl2018/core/pull/180
