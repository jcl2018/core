# Run report: Adopt the loop in other repos

## Summary

- **Goal:** "this repo, similar to the original purpose of the Gented template, should be a template and can be easily converted to other stuff."
- **Result:** Charlie approved the six promises, one session first with a package later, and one limit of open runs for all repos. The build runs next to the run "Findings become runs"; what both changed is put together before this run ships.
- **Files and lines:** Counted at step 7.
- **Needs Charlie:** Nothing until step 7. Unchecked: whether Claude follows the rules in another repo as well as here will rest on Claude.
- **Now at:** Step 5. Build
- **Made with:** core without a version number (this run brings the first one), gstack 1.114.1.0
- **Ways back taken:** no: back to 2 (2 times)
- **Page:** https://claude.ai/artifact/RzwMpd4Nxo6newE6hTMqpn
- **Checker:** Not read yet
- **Skill questions:** None

## The promises of this run

| # | When | What must happen | What must never happen | Mark | Old wording |
| --- | --- | --- | --- | --- | --- |
| 1 | Charlie wants the loop in another repo on his computer | He says so in this session, for example "adopt core in newsletter". Claude adds the few lines that repo needs, on a branch of its own | A line of an existing file that is lost, a half-done adoption, or an adoption on main without Charlie's yes | New | - |
| 2 | A run is open in any repo | This one session drives it with the one loop in core: the same steps, stops, refusals, guardrails, findings and planted faults. The guardrails count over all repos together | A copy of the loop in another repo, a weaker loop there, or a second session that Charlie has to follow | New | - |
| 3 | Claude works in another repo | The page stays the same artifact with the same link. It shows the runs of every repo, each with the name of its repo | A second page, a link that changes, or a run without the name of its repo | New | - |
| 4 | Something has to be stored | Each repo commits what is its own: promises, tests, run reports, the product. The loop, the guardrails and the list of tools live in core. Findings are issues of the repo they are about | A copy of the loop in another repo, or a key or Charlie's own e-mail address in a commit | New | - |
| 5 | Core itself is being changed while other repos use it | The other repos work with the last shipped version. They all move to a new one together, when nothing is being built in them, and nothing in those repos has to change for it | A half-built core that drives a run in another repo, rules that change in the middle of a build, or two repos that work with different versions | New | - |
| 6 | A run is about to open or a repo adopts core | Claude compares gstack, Claude Code, Python and the GitHub tool with one list of tested versions | A run that stops at step 10 because a tool is missing or too old, or a tool that Claude installs without asking | New | - |

## What was delivered

| Promise | New test case | It would catch | Result |
| --- | --- | --- | --- |

| # | Promise | What was built | Not covered |
| --- | --- | --- | --- |

- **Totals:** Not yet
- **For accepting:** Not yet
- **Against accepting:** Not yet

## Step 1. Goal

- **Who:** Charlie
- **In short:** other repos should get the same loop, as a template or package, with versions
- **What happened:** Charlie asked for the next run while another one was being built: "what if I want this logic, the same behavior to be passed to other repo?" He asked for the folder structure, for what belongs in a commit and what may live elsewhere, for the way to adopt the loop, and for the versions of core and of gstack: "all of this stuff must be fully prepared so that it can be maybe delivered as a package." Cleaning up the commit messages is not part of this run: "That's not priority."
- **Evidence:** Charlie's message in the chat of 2026-12-25.
- **What changed:** Nothing.
- **Problems and fixes:** None.
- **Still open:** Nothing.

## Step 2. Promises

- **Who:** Claude
- **In short:** Pass 1: a package with a version per repo; seven promises | Pass 2: one session, one loop and one page for all repos on this computer; six promises | Pass 3: all repos move to a new version together; promise 5 changed
- **What happened:** Pass 1: Claude compared three ways to deliver the loop: a package that is installed, a template whose files are copied, and a skill in the home folder of one computer. Only the package gives each repo an exact version without copies. Claude tried it with a test package in a settings folder of its own: two repos named two versions and each got its own. Pass 2: Charlie works with one session in several repos on one computer, and wants the page to stay the same. Then one copy of the loop is enough: the package, a version per repo and updates per repo are left out, and the page for all repos is new. The folder in which core is built can hold a half-built loop, so the other repos use the last shipped version from a folder of its own. Pass 3: Charlie asked how the repos stay the same. Promise 5 now says that all repos move together and that nothing in them has to change, and a test case for that was added.
- **Evidence:** The try-out: the list of installed packages showed version 1.0.0 for the first repo and 1.1.0 for the second. The documentation of Claude Code on plugins says how versions and tags are chosen. The columns Script and Checker of the table below are filled in at steps 5 and 6.
- **What changed:** Nothing.
- **Problems and fixes:** The try-out of pass 1 showed that a second folder of the same repo, which is where a run works, can get another version of a package than the repo names. That is a point for the package later.
- **Still open:** Nothing.

| # | Promise | Script | Checker |
| --- | --- | --- | --- |
| 1 | A repo on this computer adopts core with one sentence of Charlie's in this session, on a branch of its own, and its first run can open right after his yes. Adopting never removes a line that was there, and doing it twice changes nothing. | not built yet | not read yet |
| 2 | One session drives the runs of every repo with the one loop that lives in core: the ten steps, Charlie's two stops, the guardrails, the findings and the planted faults are the same everywhere. The guardrails are one list, and the limit on open runs counts all repos together. | not built yet | not read yet |
| 3 | There is one page for all repos. It keeps its link whichever repo Claude works in, it shows the open and the past runs of every repo that adopted core, and each run carries the name of its repo. | not built yet | not read yet |
| 4 | A repo that adopted core holds only what is its own: a few lines in `CLAUDE.md`, its promises and tests, its run reports and the product. The rules, the scripts, the report form and the guardrails live in core and are never copied. The page is built and not committed, findings are issues on the GitHub page of the repo they are about, and a key or Charlie's own e-mail address in a commit is refused. | not built yet | not read yet |
| 5 | Every other repo works with the last shipped version of core, never with one that is being built. All of them move to a new version together, as soon as nothing is being built in another repo, and nothing in those repos has to be changed for it. A run that only waits for Charlie's yes does not hold a new version back. The page shows the version that all repos use, and a newer one that waits with the run it waits for. Each shipped change to the loop gets a version number, a tag and a short note, and each run report names the version of core and of gstack it was done with. | not built yet | not read yet |
| 6 | Core has one list of the tools it needs, with the oldest version that works and the version it was tested with: gstack, Claude Code, Python and GitHub's command line tool. A missing or too old tool is named with the command that fixes it, before a run opens or a file is written. A newer tool than the tested one does not stop a run, and the page says so. | not built yet | not read yet |

## Step 3. Yes

- **Who:** Charlie
- **In short:** Pass 1: Charlie: one session for all repos, and a page that stays the same | Pass 2: Charlie: all repos on this computer must stay in step | Pass 3: Charlie: "ye s" to all three recommendations
- **What happened:** Pass 1: Charlie answered none of the four decisions and asked for something simpler first: "I would just use one Claude session to run in multiple repos in my machine. That's the first step." And: "I want the artifact to be like it doesn't change if I work on the repo." Pass 2: Charlie asked: "How to avoid discrepancy between each repo?" and "Since this is just my home machine, I want it to be synchronized." Pass 3: Charlie answered "ye s" to the three decisions, for which Claude recommended yes, yes and approve: one session first and a package later, one limit of open runs for all repos together, and the six promises with the fourteen test cases. Claude first let the build wait for the run "Findings become runs", because both change the same files. Charlie took that off in the evening: "let's just remove that restriction in the run queue", because a clash can be solved when a run ships.
- **Evidence:** Charlie's messages in the chat of 2026-12-25.
- **What changed:** Nothing.
- **Problems and fixes:** None.
- **Still open:** Nothing.

## Step 4. Tests fail first

- **Who:** Claude
- **In short:** six new checks, one for each promise, and all six failed first
- **What happened:** Claude wrote one check for each of the six promises in a new file, `tests/adopt.py`, which `test.py` runs with the older checks. Together they hold the fourteen test cases Charlie approved. Every check works in a made-up world in a temp folder: a copy of core, a stand-in for GitHub, two repos that adopt it, a made-up owner and made-up versions of the tools. No real repo is touched. All six failed before anything was built.
- **Evidence:** `python test.py` said "43 of 51 promises pass". The six new lines, in the order of the promises: "no script adopts a repo"; "no run can be opened in another repo"; "the page does not show the run of core with the name of its repo"; "nothing refuses a key, an e-mail address or a copy of the loop in a commit"; "core has no version: there is no CHANGELOG.md"; "core has no list of the tools it needs". The other two failures say that `TESTED.md` and the planted faults do not know the new promises yet.
- **What changed:** `tests/adopt.py` is new, and `test.py` lists the six promises.
- **Problems and fixes:** An older check failed before this step, because step 10 of this report did not say what it waits for. The report says it now. While they were being written, the new checks removed a branch and staged files in the made-up repos with git commands that delete. That was against the rules of this build, so the checks were rewritten without them. Nothing outside the temp folders was touched.
- **Still open:** Nothing.

## Step 5. Build

- **Who:** Claude
- **In short:** part A is built: adopting, tools, versions and the check for private words; part B is the move, one limit and one page
- **What happened:** The build has two parts, because the run "Findings become runs" changes the same files. Part A is built. `loop/scripts/adopt.py` lets a repo adopt core: it writes a few lines in its `CLAUDE.md` on the branch `adopt-core`, in one commit, and touches neither its main nor the files somebody works on. It refuses a key, Charlie's own e-mail address and a copy of the loop in a commit. Other repos use a folder of its own, `core-shipped`, at the last tag on main, and it moves to a newer tag when nothing is being built in another repo. `loop/tools.md` lists the tools, `CHANGELOG.md` holds the versions, and `python test.py merge` refuses a changed loop without a new number and sets the tag. `/build-check` has not run yet: it comes when part B is built. Part B waits until the other run is taken in.
- **Evidence:** `python test.py` says "46 of 51 promises pass". The checks of promises 4, 5 and 6 pass. The check of promise 1 passes up to its last part: "after his yes the first run of a repo does not open". Promises 2 and 3 fail as in step 4, and all three need part B. Of 34 planted faults for promises 1, 4, 5 and 6, all are caught; two were missed at first. `python loop/scripts/adopt.py tools` on this computer: "gstack 1.114.1.0, Claude Code 2.1.332, Python 3.13.17, GitHub's command line tool 2.103.3".
- **What changed:** New: `loop/scripts/adopt.py`, `loop/tools.md`, `CHANGELOG.md`. A few lines each in `run.py`, `page.py`, `test.py`, `breaks.py` and `CLAUDE.md`.
- **Problems and fixes:** The new checks took the test command from 12 to 50 seconds, because git is slow to start. They now run next to each other and next to the older checks, and the whole command takes about 25 seconds. Two planted faults were missed: in one the check was too loose and is stricter now, in the other the fault did not break anything and was replaced.
- **Still open:** Part B: the move into `loop/`, runs in other repos, one limit over all repos, and one page with the names of the repos.

## Step 6. Evidence

- **Who:** Claude, with a checker that has a clean context
- **In short:** -
- **What happened:** Waiting for part B of the build.
- **Evidence:** None yet.
- **What changed:** Nothing.
- **Problems and fixes:** None.
- **Still open:** Nothing.

## Step 7. Real run

- **Who:** Charlie reads the status printout and the real output, and gives the verdict
- **In short:** -
- **What happened:** Waiting for step 6.
- **Evidence:** None yet.
- **What changed:** Nothing.
- **Problems and fixes:** None.
- **Still open:** Nothing.

## Step 8. Correction

- **Who:** Charlie says what is wrong; Claude goes back to step 4 or step 2
- **In short:** -
- **What happened:** Waiting for Charlie's verdict at step 7. No correction so far.
- **Evidence:** None yet.
- **What changed:** Nothing.
- **Problems and fixes:** None.
- **Still open:** Nothing.

## Step 9. Clean-up

- **Who:** Charlie approves the cuts at step 7; Claude deletes what he approved, brings this report up to date and commits the run on its branch
- **In short:** -
- **What happened:** Waiting for Charlie's verdict at step 7.
- **Evidence:** None yet.
- **What changed:** Nothing.
- **Problems and fixes:** None.
- **Still open:** Nothing.
- **Proposed deletions:** None yet.
- **Breaks caught:** None yet.

## Step 10. Ship

- **Who:** Claude, after Charlie's "right" at step 7
- **In short:** -
- **What happened:** Waiting for Charlie's verdict at step 7.
- **Evidence:** None yet.
- **What changed:** Nothing.
- **Problems and fixes:** None.
- **Still open:** Nothing.
- **Pull request:** None yet.
