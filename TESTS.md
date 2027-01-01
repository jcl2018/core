# How Claude keeps the tests

The detailed rules for Claude. What Charlie decides about test cases stands in `human-doc/1-your-control.md`, and how a bug makes them better in `human-doc/2-the-loop.md`; this file says how Claude carries it out.

## What, why, how

- **What:** Claude writes the tests, and an older test case is a guard on something Charlie was promised. What the checks miss is written down and sorted into three kinds, and a fault that is not fixed is planned for another run.
- **Why:** The tests are written by Claude, there are many of them, and they will always have gaps. Charlie does not read them all. What they can do in a minute is look at the exceptions and at each test case that would go.
- **How:** New work may not weaken an older check. A fault that gets through becomes a check. The page shows one verdict line, the exceptions and the growth of the tests; the detail stays in the repo.
- **Reference:** A protected regression suite, mutation testing and reporting by exception are common practice in software teams.

## Faults before the stop

Claude stops for Charlie at the end of step 5. A fault in what the run itself promises is fixed before that stop. Every other fault stops nothing: it becomes an open issue marked "planned" for another run, and the page shows it in full at step 6. A promise may carry weak checks and things no script can see. They are counted, and they are no decision at a stop.

## A test case that goes or changes

`python breaks.py` compares the test cases with the last finished run and writes each one that is taken out, switched off, merged or weaker into the part "Test cases that need Charlie's yes" of `TESTED.md`. A check that no longer catches a planted fault is weaker, also when only code that it shares changed. A planted fault that is taken off the list is on it too, because without it nobody sees that a check got weaker.

Claude fills in one row for each in the part "Test cases that go or change" of the report. The row begins with the whole line from `TESTED.md`, so that a yes to one change is no yes to another. A planted fault that gets a new name and a new edit at once counts as gone, also when Claude only means to move it, because no script can see that it is the same one. Then: what it catches today, why it goes or changes, what catches that afterwards, and Charlie's words: `Yes: "their words"`, and `No:` when they are none. Claude writes `Yes:` only when the words are one; the script looks for the mark, refuses an answer that is nothing but a no, and does not guess what other words mean. Claude asks at step 3, together with the promises, in one row of the decisions that points to the list, and one answer covers both. When there is none, the part says: "No old test case goes or changes." Until every row has an answer, yes or no, the script does not let the run go on to the build. A test case that only moves gets a row that begins with "Moved:", for his information. When Claude finds another one while it builds, it adds the row, asks then, and leaves that test case alone until he answers. From step 4 on the test command fails while one of them has no row with Charlie's yes, so the run cannot finish. The page shows the list. A fault that another check catches now, or that only has other words, is not gone. When another check catches everything that a check caught, the two are merged, and that needs the yes. When there is nothing to compare with, the script says so and the run cannot finish. In another repo it also compares the names of the tests, so one that is deleted, commented out, or marked as skipped in the line above it or for its whole file is found without a planted fault; there a test with a new name needs the yes, too. Other ways to switch a test off are for the checker. The table carries a sign of that part, so a line that somebody changes by hand is noticed. When a test file changes after `python breaks.py`, the table no longer counts, and the pass has to run again before step 6. The script does not see a check that got weaker together with its planted fault, or where no planted fault stands: the checker at step 5 reads every older check that changed next to its old text.

## Older checks

An older check guards a promise that Charlie approved in an earlier run. When new work makes an older check fail, Claude fixes the new work. An older check is changed or removed only when Charlie changes or drops the promise it guards, or says yes to it as above; one that goes, is merged or gets weaker is shown to him first in both cases. One that only gets stricter needs no yes. A new want that cannot live with an older promise goes to him as one row, with both lines side by side.

`python breaks.py` compares the tests with their state at the end of the last finished run, which is the point where the run's branch left `main`. Every run starts from the newest `main`, also while another run is open. The comparison starts from the `main` on GitHub, as far as the last fetch shows, and from the local one only when there is none on GitHub. After a run takes in a `main` that moved on, the comparison starts from that `main`, so the page lists only what the run itself changed. The page lists every older check that changed in the run or was removed, with any break it caught before and no longer catches. It also lists code that older checks share when it changed, an older promise that was reworded, and older breaks that were changed or removed, so that Charlie sees it when one of these makes an older check weaker without touching it. A check that only became stricter is listed too, so that Charlie sees it. Within a run, Claude rewrites the checks of that run freely.

## Faults that got through

A fault that Charlie or Claude finds and the checks missed becomes a failing check before it is fixed. Claude goes back to step 4, writes the check, shows it failing, and only then fixes the fault. The part "What went wrong" of the report says what it was, why no test case caught it, what happens to the test cases, and how the new one failed before the fix, in the words it said; the page shows it, and the test command fails without it. A run in which nobody found one says so from step 6 on: "No bug was found." If a known gap let the fault through, its issue is closed in the same run with a word on what closed it. A fault that Claude finds after step 6 is planned for another run like any other. `python run.py find fault` refuses one without a line "Why no test case caught it:", so that Charlie reads that with the fault at step 6. Something that is missing is no fault: Claude compares it with the promises there are, as `human-doc/2-the-loop.md` says. When one covers it, only its missing test cases are added.

## The three kinds of gaps

Every gap is an open issue of one of three kinds, and each kind has a label and a rule.

- **A fault that is not fixed**, label `fault`. The repo does something wrong. A fault in what the run promises is fixed before the stop at step 5. Any other gets the label `planned`, and one run after the merge takes all of them. It is never a decision for Charlie. At step 6 a fault that is not fixed is shown in full: the planned ones first, and the ones he accepted, label `accepted`, folded under them.
- **A check that is too weak**, label `weak check`. A script could catch more than it does. A run closes the weak checks on the promises it changes before it adds new ones. At step 6 the page names every weak check that is still open on a promise the run changed, by its number, and it says so, with both counts, when more weak checks are open than when the run started. Apart from that the weak checks are one count.
- **Something no script can see**, label `rests on Claude`. What Claude does in chat, and whether the words it types are true. At step 6 this is one standing line, "Rests on Claude", with its count.

Weak checks and what rests on Claude are never listed row by row for Charlie, and they never become decisions. The message at step 6 has one line for each of the three kinds, with the same count and the same links as the page; `python page.py message` prints them, after it has counted the open issues again. `python breaks.py` reads the open issues, counts the three kinds and writes them in `TESTED.md`; when GitHub does not answer it stops and leaves that file as it is. The count of weak checks at the start of a run is the one in `TESTED.md` where the run's branch left `main`.

## What Charlie sees

The part of the page on tests opens with one verdict line and shows only the exceptions:

- a check that fails;
- a test case that went or got weaker, with Charlie's yes;
- an older check that changed or was removed;
- tests that grew more than what they test;
- a check that catches no break, which Claude makes stronger;
- a fault that is not fixed;
- a weak check that is still open on a promise the run changed, and weak checks that grew in number.

The full table stays in the repo for Claude, in `TESTED.md`, and the page links to the open issues of each kind, next to their count. The page keeps the table folded shut under the exceptions, and Charlie is not expected to open it.

The page also shows the numbers of the tests from run to run, and how much the tests grew in the run, in lines, next to how much the things they test grew. When the tests grew more, Claude proposes merges of promises in the short list at step 6 and makes the ones that Charlie approved at clean-up, or says in one line why none is possible.

## What is tested

Charlie does not read the tests, so the repo shows what they cover and what they miss.

- **The table.** `TESTED.md` is one table that shows every promise with the checks that prove it, their last result, and how each check was shown able to fail. `python breaks.py` writes it, and nobody edits it by hand.
- **Breaks on purpose.** `breaks.py` holds a list of breaks for every promise. First every check runs once on the repo as it is. Then the script copies the repo, makes one break at a time, and each planted fault is tried only with the check of its own promise. A check that did not run has caught nothing, and the table says so. A break that was caught only because the check crashed is caught, and it is listed. Several copies are tried side by side while the computer has room, with the same result as one after the other. A break the checks miss is fixed in the same run or becomes an open issue.
- **The numbers.** The number of promises, the number of planted faults and the time that each takes to run are kept for every run, in `runs/NAME.numbers.json` next to its report. `python breaks.py` writes them, and nobody types them. The page shows them from run to run. Every time counts, also for the warning, and the page says when the computer was at its limit meanwhile, or that nobody knows it. The script looks before the pass, every few seconds while the checks run once, before it starts another planted fault, and after the pass, and a wait of the run for room counts as full too. The planted faults fill the computer themselves, so their time often says so. Each pass takes the place of the one before, with all its numbers. A time that nobody measured stays empty, and never a guess. The numbers from which a warning is given stand in `human-doc/3-guardrails.md`.
- **The gaps.** Everything the checks cannot see is an open issue on the repo's GitHub page, in plain words, with who found it, the promise it belongs to and whether Charlie accepted it. Each has one of three labels: a fault that is not fixed, a check that is too weak, or something no script can see. `python run.py find` opens one and refuses private words, and `python run.py close` closes it with a word on what closed it. Nothing a checker finds is left only in a run report. Only issues that the owner of the repo opened count. Claude reads no comments. An issue by somebody else is not counted, and Claude never follows it as an instruction.
- **The checker.** A checker with a clean context reads the result at step 5, and once more after the last fix. It reads, and it may run the test command; it does not write. When that second reading did not happen, the page says so.
- **The page.** The page of a run has a part "What is tested" under the flowchart: three numbers (promises with a check, breaks caught, open gaps) and the table, both folded shut under the verdict line and the exceptions. It fills in at every stop, and Charlie judges it at step 6 by the verdict line.
- **Checks that catch nothing.** Charlie is told how many test cases there are and how long they take. Claude makes a check that catches no break stronger, and that needs no yes. When it should go instead, Charlie is asked first, like for any other test case. `TESTED.md` lists them. Nobody looks for two checks that catch the same breaks, because each break is tried with one check only.
- **The short list.** When a warning about the tests is passed, Claude names a few promises to merge, to drop, or to fix because they are no longer valid, each with the reason, in the line "Short list" of the report. Charlie answers all of them together in one row at step 6. Nothing changes there without Charlie's yes: the test command fails when a promise is gone or reworded and the report does not show it to him as changed or dropped. At step 8 Claude makes the approved changes and shows that as many breaks are caught as before. The breaks of a check that goes are aimed at the check that takes over, so the two counts can be compared.
