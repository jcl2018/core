# Gaps

Everything the checks cannot see, in plain words. One row per gap. A gap is closed when a check catches it; a closed row stays and says what closed it. `python breaks.py` counts the open rows and shows them in `TESTED.md` next to their promise.

| # | Gap | Promise | Found by | Charlie accepted | State |
| --- | --- | --- | --- | --- | --- |
| 1 | The checks look for words and the shape of a table, so they cannot tell whether what a report field says is true | The run report, 3 | Checker in 2026-12-24-run-report | Accepted | Open |
| 2 | The script does not know how many promises a run has, so a report that leaves one out still passes | The run report, 4 | Checker in 2026-12-24-run-report | Accepted | Open |
| 3 | A quote of Charlie's words is not compared with what he really wrote | The run report, 5 | Checker in 2026-12-24-run-report | Accepted | Open |
| 4 | A skipped step is only recognised when the report uses the word "Skipped" | The run report, 2 | Checker in 2026-12-24-run-report | Accepted | Open |
| 5 | A report that is left waiting for good is not caught | The run report, 2 | Checker in 2026-12-24-run-report | Accepted | Open |
| 6 | The line counts in a report's summary are not compared with the real files | The run report, 1 | Checker in 2026-12-24-run-report | Accepted | Open |
| 7 | The check on who reads the run report looked for one phrase anywhere in a section | The status printout, 9 | Checker in 2026-12-24-run-report | Not asked | Closed: the check was rewritten in a later run |
| 8 | Most checks on the principles file look for single phrases, so the explanations around them could be deleted or describe an old design and still pass | All | Checker in 2026-12-24-status-printout | Accepted | Open |
| 9 | No check reads a real status printout in chat, so Claude could end a message without one | The status printout, 1 | Checker in 2026-12-24-status-printout | Accepted | Open |
| 10 | Wording from an older design, such as a numbered round, is only searched for in three files | The status printout, 10 | Checker in 2026-12-24-status-printout | Accepted | Open |
| 11 | The text flowchart is checked for words, not for lanes, order or arrows | The status printout, 2 | Checker in 2026-12-24-flowchart-and-decision-table | Accepted | Open |
| 12 | A numbered round is only caught when a digit follows the word | The status printout, 10 | Checker in 2026-12-24-flowchart-and-decision-table | Accepted | Open |
| 13 | Any number is accepted as the limit on decisions | The status printout, 8 | Checker in 2026-12-24-flowchart-and-decision-table | Accepted | Open |
| 14 | The page checks build a made-up run, so a real report with empty or stale boxes still passes | The status printout, 5 | Checker in 2026-12-24-flowchart-and-decision-table | Accepted | Open |
| 15 | The page is checked for how many arrows it draws, not for where they go, and the look of a finished run is not tested | The status printout, 6 | Checker in 2026-12-24-flowchart-and-decision-table | Accepted | Open |
| 16 | A report whose line for the page's link stays empty still passes | The status printout, 7 | Checker in 2026-12-24-flowchart-and-decision-table | Accepted | Open |
| 17 | Nobody can check from the repo what the page looks like on Charlie's own screen; a narrow pane once showed a list where a wide window showed the flowchart | The status printout, 2 | Charlie in 2026-12-24-flowchart-and-decision-table | Accepted | Open |
| 18 | The table of what is tested is checked for its shape only: an old or hand-edited table passes, and its promises are not compared with the ones Charlie approved | What is tested, 1 | Checker in 2026-12-24-self-verification | Accepted | Open |
| 19 | About half of the breaks only remove the exact words the check looks for, so catching them proves little, and most known gaps have no break written for them | What is tested, 2 | Checker in 2026-12-24-self-verification | Accepted | Open |
| 20 | The check on this list only looks for the word "hole" in step 6 of a report and is satisfied by one row from that run; it does not check that a gap names a real promise, that Charlie was really asked, or that a closed gap is now caught | What is tested, 3 | Checker in 2026-12-24-self-verification | Accepted | Open |
| 21 | Whether a checker really read a second time rests on one line that Claude types in the run report | What is tested, 4 | Checker in 2026-12-24-self-verification | Accepted | Open |
| 22 | No check looks at which promises the page lists as needing a look, or at whether a saved page matches the current table | What is tested, 5 | Checker in 2026-12-24-self-verification | Accepted | Open |
| 23 | Cutting or merging a check has never been done for real: nothing finds a check that proves no promise or dead lines inside a check, and no check reads the count before and after in a real report | What is tested, 6 | Checker in 2026-12-24-self-verification | Accepted | Open |
| 24 | The first run of the break script after a promise is added can wrongly list the check of the table as catching no break; a second run corrects it | What is tested, 6 | Checker in 2026-12-24-self-verification | Accepted | Open |
| 25 | The page calls a promise fully covered even when a gap that touches every promise applies to it | What is tested, 5 | Checker in 2026-12-24-self-verification | Accepted | Open |
| 26 | If the test command dies on a copy before it prints any result, the break is counted as missed even though the fault was noticed | What is tested, 2 | Checker in 2026-12-24-self-verification | Accepted | Open |
| 27 | A gap whose promise cell is mistyped is shown as touching every promise | What is tested, 3 | Checker in 2026-12-24-self-verification | Accepted | Open |
| 28 | A file in the repo that is not text would crash the last line of the test command | All | Checker in 2026-12-24-self-verification | Accepted | Open |
| 29 | The principles file still says in one place that every proposed cut gets its own row, without the exception for cuts of checks | All | Checker in 2026-12-24-self-verification | Accepted | Open |
| 30 | No break tries a loosely worded checker line, a promise without a check, or a check that is cut with no check to take over | What is tested, 2 | Checker in 2026-12-24-self-verification | Accepted | Open |
