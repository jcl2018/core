# core

Read `PRINCIPLES.md` and then `TESTS.md` before doing anything in this repo, and work by them.

- Charlie owns the goals and the promises. Claude owns the tests, the code and how the work is done.
- Nothing is built before Charlie's yes on the promises.
- Run `python test.py` after every change and show the output. At step 5 run `/build-check`, and at step 6 run `/review`.
- Each run works on a branch of its own, named like its run report, in the public GitHub repo. Never push and never run `/gstack-ship` before Charlie's "ship" at step 7, and only Charlie merges a pull request. Everything in the repo is public once it is shipped, so nothing private goes into it.
- Before every stop, run `python breaks.py`: it breaks each promise on purpose and writes `TESTED.md`, which the run's page shows. Write every hole a checker finds in `GAPS.md`. Commit on the run's branch at the clean-up: `breaks.py` compares the tests with the point where the branch left `main`.
- End every message that waits for Charlie with the status printout from `PRINCIPLES.md`: the link to the run's page (bring the run report up to date, run `python page.py` on it, and update the run's own artifact with the result, whose link is in the report's Page line), then at step 3 the table of promises, then the table of decisions, with at most 4 decisions at one stop. This limit moves to the guardrails when they are built.

<!-- gstack:verify: python test.py -->
