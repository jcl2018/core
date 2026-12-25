# core

Read `PRINCIPLES.md` and then `TESTS.md` before doing anything in this repo, and work by them.

- Charlie owns the goals and the promises. Claude owns the tests, the code and how the work is done.
- Nothing is built before Charlie's yes on the promises.
- Several runs can be open in this session, at most 2 runs open at the same time. This limit moves to the guardrails when they are built. Open a run with `python run.py open short-name "Name"`, and log every step, every finished part of a step and every other wait for Charlie with `python run.py`. When Charlie stops a run, `python run.py stop` ends its log. When two runs build at the same time, give each a builder of its own that works only in the folder of its run, and keep the page, the messages to Charlie, the shipping and the merges in this session.
- Every message about a run opens with the name of the run and its step: the line that `python page.py` prints. A stop asks about one run only.
- Run `python test.py` after every change and show the output. The scripts need Python 3.12 or newer. At step 5 run `/build-check`, and at step 6 run `/review`. Answer a skill's question yourself with the choice that spends no money, connects no outside service, deletes nothing and sends nothing private, and write the question and the answer in the run report. A question with no such choice goes to Charlie.
- Each run works on a branch of its own, named like its run report, in the public GitHub repo. Never push and never run `/gstack-ship` before Charlie's "right" at step 7; a bare "yes" counts as "right" when that is what Claude recommends. After it, clean up, run `/gstack-ship` and merge the pull request with `python test.py merge`, which merges nothing when a check fails. Everything in the repo is public once it is shipped, so nothing private goes into it.
- Before every stop, run `python breaks.py`: it breaks each promise on purpose and writes `TESTED.md`, which the page shows. Write every hole a checker finds in `GAPS.md`, with its kind: a fault is fixed before the stop or put to Charlie. Commit on the run's branch at the clean-up: `breaks.py` compares the tests with the point where the branch left `main`.
- The repo has one page, an artifact that is always at this link: https://claude.ai/artifact/RzwMpd4Nxo6newE6hTMqpn. Bring the run report up to date, run `python page.py` on it and update that artifact with `pages/live.html` every time a run moves to another step or finishes a part of one, not only at a stop. The page holds every run.
- End every message that waits for Charlie with the status printout from `PRINCIPLES.md`: the link to the page, then at step 3 the promises, at step 7 the part "What was delivered", then the table of decisions, with at most 4 decisions at one stop. This limit moves to the guardrails when they are built.

<!-- gstack:verify: python test.py -->
