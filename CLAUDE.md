# core

Read `PRINCIPLES.md` before doing anything in this repo, and work by it.

- Charlie owns the goals and the promises. Claude owns the tests, the code and how the work is done.
- Nothing is built before Charlie's yes on the promises.
- Run `python test.py` after every change and show the output.
- Before every stop, run `python breaks.py`: it breaks each promise on purpose and writes `TESTED.md`, which the run's page shows. Write every hole a checker finds in `GAPS.md`.
- End every message that waits for Charlie with the status printout from `PRINCIPLES.md`: the link to the run's page (bring the run report up to date, run `python page.py` on it, and update the run's own artifact with the result, whose link is in the report's Page line), then at step 3 the table of promises, then the table of decisions, with at most 4 decisions at one stop. This limit moves to the guardrails when they are built.
