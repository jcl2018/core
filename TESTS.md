# The second principle: the tests

Claude writes the tests and Charlie does not read them. Charlie keeps control with three levers: which promises must never break, a rule that protects older checks, and a view of how much the tests grow. Everything else about the tests is Claude's work.

## What, why, how

- **What:** Tests are sorted by risk. Charlie marks the few promises that must never break, and those are held to a hard bar. The other promises are ordinary: they are tested, what the checks miss is written down and sorted into three kinds, and Charlie is asked only about a fault that is not fixed.
- **Why:** The tests are written by Claude, there are many of them, and they will always have gaps. Charlie cannot review them, and a list of every gap is too long to read. What he can do in a minute is say what must never fail and look at the exceptions.
- **How:** The test command fails while a must-never-break promise is not fully covered. An older check is a guard on an older promise, so new work may not weaken it. A fault that gets through becomes a check. The page shows one verdict line, the exceptions and the growth of the tests; the detail stays in the repo.
- **Reference:** Testing by risk, a protected regression suite, mutation testing and reporting by exception are common practice in software teams. The first principle, in `PRINCIPLES.md`, says who owns the promises, the tests and the code.

## The promises that must never break

Charlie marks which promises must never break. All other promises are ordinary. The marked ones are listed here, word for word as the test command prints them:

Charlie has marked none yet.

Before Claude stops at step 6, a must-never-break promise has every break caught and no open gap that names it, and the test command fails until it does. A gap that names it is closed in the same run. A fault that is not fixed is fixed before that stop, or it is a row in the decisions with the replies "fix" and "accept". An ordinary promise may carry weak checks and things no script can see, and Charlie is not asked about them: they stay on the list in `GAPS.md` for Claude.

Claude may propose a promise for this list in one row at step 7. Only Charlie adds one or takes one off, and the page shows every line that was added or taken off in the run. The bar reads `GAPS.md` and `TESTED.md`, so `python breaks.py` must have run since the last change.

## Older checks

An older check guards a promise that Charlie approved in an earlier run. When new work makes an older check fail, Claude fixes the new work. An older check is changed or removed only when Charlie changes or drops the promise it guards: a new want that cannot live with an older promise goes to him as one row, with both lines side by side.

`python breaks.py` compares the tests with their state at the end of the last finished run, which is the point where the run's branch left `main`. A new run starts from `main` after the last run is merged; when the last run was not shipped or is not merged yet, the new run starts from the branch of the last run, and Claude says so in the status printout, because the changes of both runs are then listed together. The page lists every older check that changed in the run or was removed, with any break it caught before and no longer catches. It also lists code that older checks share when it changed, an older promise that was reworded, and older breaks that were changed or removed, because each of those can weaken an older check without touching it. A check that only became stricter is listed too, so that Charlie sees it. Within a run, Claude rewrites the checks of that run freely.

## Faults that got through

A fault that Charlie finds and the checks missed becomes a failing check before it is fixed: Claude goes back to step 4, writes the check, shows it failing, and only then fixes the fault. If a known gap let the fault through, that gap is closed in the same run and its row says what closed it.

## The three kinds of gaps

Every gap on the list has one of three kinds, and each kind has its own rule.

- **A fault that is not fixed.** The repo does something wrong. Claude fixes it before the stop at step 6. A fault that Claude cannot fix in the run goes to Charlie as a row in the decisions, with the replies "fix" and "accept"; small ones may share a row that names each of them. At step 7 a fault that is not fixed is shown in full: the ones that wait for his answer first, and the ones he accepted folded under them.
- **A check that is too weak.** A script could catch more than it does. A run closes the weak checks on the promises it changes before it adds new ones. At step 7 the page names every weak check that is still open on a promise the run changed, by its number, and it says so, with both counts, when more weak checks are open than when the run started. Apart from that the weak checks are one count.
- **Something no script can see.** What Claude does in chat, and whether the words it types are true. At step 7 this is one standing line, "Rests on Claude", with its count.

Weak checks and what rests on Claude are never listed row by row for Charlie, and they never become decisions. `python breaks.py` counts the three kinds and writes them in `TESTED.md`. It counts the weak checks at the start of a run from the list as it was where the run's branch left `main`.

## What Charlie sees

The part of the page on tests opens with one verdict line and shows only the exceptions:

- a check that fails;
- a must-never-break promise that is not fully covered;
- an older check that changed or was removed;
- tests that grew more than what they test;
- a check that Claude proposes to cut or merge;
- a fault that is not fixed;
- a weak check that is still open on a promise the run changed, and weak checks that grew in number.

The full table and the list of gaps stay in the repo for Claude, in `TESTED.md` and `GAPS.md`. The page keeps the table folded shut under the exceptions, and Charlie is not expected to open it.

The page also shows how much the tests grew in the run, in lines, next to how much the things they test grew. When the tests grew more, Claude proposes merges at step 7 with the other cuts and makes the approved ones at clean-up, or says in one line why none is possible.

## What is tested

Charlie does not read the tests, so the repo shows what they cover and what they miss.

- **The table.** `TESTED.md` is one table that shows every promise with the checks that prove it, their last result, and how each check was shown able to fail. `python breaks.py` writes it, and nobody edits it by hand.
- **Breaks on purpose.** `breaks.py` holds a list of breaks for every promise. It copies the repo, makes one break at a time, runs the test command on the copy and records whether the check of that promise failed. A break the checks miss is fixed in the same run or goes on the list of gaps.
- **The gaps.** `GAPS.md` is the one list of gaps: everything the checks cannot see, in plain words, with its kind, who found it and whether Charlie accepted it. A gap has one of three kinds: a fault that is not fixed, a check that is too weak, or something no script can see. Nothing a checker finds is left only in a run report. Each row names the promise it belongs to, by its group and its number as the test command prints them, or says All. A weak check, and a gap that no script can see, says "Not asked" and stays so unless Charlie brings it up. A fault says in which run Charlie was asked ("Asked in" and the name of the run), and then his answer: "Accepted" after "accept", and "Refused" after "fix", until it is fixed.
- **The checker.** A checker with a clean context reads the result at step 6, and once more after the last fix. It reads, and it may run the test command; it does not write. When that second reading did not happen, the page says so.
- **The page.** The page of a run has a part "What is tested" under the flowchart: three numbers (promises with a check, breaks caught, open gaps) and the table, both folded shut under the verdict line and the exceptions. It fills in at every stop, and Charlie judges it at step 7 by the verdict line.
- **Cuts and merges.** At step 7 Claude proposes checks to cut or merge: a check that proves no promise, a check that catches no break, and a check that catches only what another check catches. Charlie answers them together in one row, which shows the breaks caught before and after. At step 9 Claude makes the approved cuts and shows that as many breaks are caught as before. The breaks of a cut check are aimed at the check that takes over, so the two counts can be compared.
