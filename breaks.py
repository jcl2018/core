"""Break each promise on purpose and see whether its check notices.

    python breaks.py

Copies the repo, makes one break, runs `python test.py` on the copy and records
whether the check of the promise the break is aimed at failed. Then writes
TESTED.md: every promise with its check, the last result on the real files, the
breaks caught and missed, and the open gaps from GAPS.md.
"""
import ast
import importlib.util
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).parent
SKIP = shutil.ignore_patterns(".git", "pages", "__pycache__")
P, C, T, G, S, N, A = "PRINCIPLES.md", "CLAUDE.md", "runs/TEMPLATE.md", "page.py", "TESTS.md", "run.py", "loop/scripts/adopt.py"
MORE = "tests/adopt.py"  # the checks that are not in test.py
TESTS, TESTED_BY_THEM = ["test.py", "breaks.py", MORE], ["PRINCIPLES.md", "TESTS.md", "CLAUDE.md", "page.py", "run.py", "runs/TEMPLATE.md", A, "loop/tools.md"]
BACK = "runs/2026-12-24-flowchart-and-decision-table.md"  # a finished report of a run that went back to step 4
R = "runs/2026-12-24-status-printout.md"  # a finished report to break
NEW = "runs/2026-12-25-one-live-page-and-automatic-shipping.md"  # a finished report that says what was delivered
HEADER = ["Group", "#", "Promise", "Check", "Last result", "Breaks caught", "Shown to fail by", "Missed", "Open gaps"]


# ---- ways to break a copy --------------------------------------------------

def change(name, how):
    """An edit that rewrites one file of the copy, and complains when it changes nothing."""
    def edit(root):
        path = root / name
        if not path.exists():
            raise LookupError(f"the break no longer applies: no file {name}")
        before = path.read_text(encoding="utf-8")
        after = how(before)
        if after == before:
            raise LookupError(f"the break no longer applies to {name}")
        path.write_text(after, encoding="utf-8", newline="\n")
    return edit


def swap(name, old, new, every=False):
    return change(name, lambda text: text.replace(old, new) if every else text.replace(old, new, 1))


def sub(name, pattern, new, count=1):
    return change(name, lambda text: re.sub(pattern, new, text, count=count, flags=re.M | re.S))


def add(name, more):
    return change(name, lambda text: text + more)


def drop(pattern):
    def edit(root):
        found = list(root.glob(pattern))
        if not found:
            raise LookupError(f"the break no longer applies: no file {pattern}")
        for path in found:
            path.unlink()
    return edit


def in_step(n, how):
    """Apply a change to the section of one step of a report."""
    def whole(text):
        match = re.search(rf"^## Step {n}\. [^\n]*\n(.*?)(?=^## |\Z)", text, re.M | re.S)
        return text[:match.start(1)] + how(match.group(1)) + text[match.end(1):] if match else text
    return whole


def both(*edits):
    def edit(root):
        for one in edits:
            one(root)
    return edit


def shipped_unasked(body):
    """Make a step 10 section say the run was shipped, with a pull request."""
    body = re.sub(r"(\*\*What happened:\*\*)[^\n]*", r"\1 Ran /gstack-ship.", body)
    return re.sub(r"(\*\*Pull request:\*\*)[^\n]*", r"\1 https://github.com/someone/core/pull/1", body)


MARKS_HERE = r"(word for word as the test command prints them:\n\n)"  # where TESTS.md lists the marked promises
MARK = sub(S, MARKS_HERE, r"\1- The file says who owns the promises, the tests and the code, and who does the work.\n")


# ---- the breaks: the check each is aimed at, what is broken, and the edit ---

BREAKS = [
    ("p1", "the top heading no longer names the first principle", swap(P, "# The first principle: the loop", "# The loop")),
    ("p1", "a section on the guardrails is added to the file", add(P, "\n## The guardrails\n\nStop when a limit is reached.\n")),
    ("p2", "step 5 loses its label in the flowchart", swap(P, '"Step 5: Build until the tests pass"', '"Build until the tests pass"')),
    ("p2", "Claude's lane is renamed in the flowchart", swap(P, "subgraph CLAUDE", "subgraph HELPER")),
    ("p2", "the arrow from step 5 to step 6 is removed", swap(P, "    build --> evidence\n", "")),
    ("p3", "step 5 loses its row in the steps table", swap(P, "| 5. Build | | Builds until the one test command passes | One builder does the writing in each run; one command proves every promise |\n", "")),
    ("p3", "step 2 no longer says what must hold", swap(P, "| Each line can pass or fail |", "| |")),
    ("p4", "the checker loses its row in the table of roles", swap(P, "| Checker | Reads", "| Reviewer | Reads")),
    ("p4", "the tests are given to Charlie as owner", swap(P, "| Tests | Claude |", "| Tests | Charlie |")),
    ("p5", "a setting number is written into the principles file", swap(P, "The number of decisions at one stop is limited", "At most 4 decisions are asked at one stop")),
    ("p6", "CLAUDE.md no longer names the principles file", swap(C, "PRINCIPLES.md", "the principles", every=True)),
    ("p6", "CLAUDE.md is deleted", drop(C)),
    ("r2", "a saved report loses the line of what needs Charlie", sub(R, r"^- \*\*Needs Charlie:\*\*[^\n]*\n", "")),
    ("r2", "the template's summary is renamed", swap(T, "## Summary", "## Overview")),
    ("r3", "a saved report loses the section of step 5", sub(R, r"^## Step 5\. .*?(?=^## )", "")),
    ("r3", "the rule that nothing is deleted before Charlie approves is removed", swap(P, "Nothing is deleted before Charlie approves it", "Claude deletes what looks unused")),
    ("r3", "a step in a saved report waits without saying for what", change(R, in_step(9, lambda body: re.sub(r"(\*\*What happened:\*\*)[^\n]*", r"\1 Waiting.", body)))),
    ("r4", "a step in a saved report loses its evidence", sub(R, r"^- \*\*Evidence:\*\*[^\n]*\n", "")),
    ("r4", "a field in a saved report still holds the template's placeholder", sub(R, r"(\*\*Still open:\*\*)[^\n]*", r"\1 <what is unanswered>")),
    ("r5", "a promise in a saved report has no checker result", sub(R, r"^(\| 1 \|[^\n]*\|)[^|\n]*\|$", r"\1 |")),
    ("r5", "the promises in a saved report are numbered out of order", sub(R, r"^\| 2 \|", "| 7 |")),
    ("r6", "the goal in a saved report is no longer in Charlie's words", sub(R, r"^(- \*\*Goal:\*\*)[^\n]*", r"\1 A status printout at every stop.")),
    ("r6", "step 3 of a saved report no longer quotes Charlie's yes", change(R, in_step(3, lambda body: body.replace('"', "")))),
    ("r7", "every saved run report is deleted", drop("runs/2026-*.md")),
    ("r7", "the report template is deleted", drop(T)),
    ("s1", "the rule that every stop ends with a status printout is removed", swap(P, "the message ends with a status printout", "the message ends")),
    ("s1", "CLAUDE.md no longer asks for the status printout", swap(C, "status printout", "summary", every=True)),
    ("s2", "the text flowchart marks no current step", swap(P, "[3. Yes]", " 3. Yes ")),
    ("s2", "the text flowchart loses the way back from step 3", swap(P, "   \u251c\u2500 no: back to 2\n", "")),
    ("s2", "the page no longer keeps the flowchart at a readable width", swap(G, ".chart-inner { min-width: 600px; }", ".chart-inner { }")),
    ("s2", "the page no longer draws the arrow from step 4 to step 5", swap(G, "  wire([[s[4].cx, s[4].b], [s[4].cx, s[5].t]]);\n", "")),
    ("s3", "the rule on what a bare yes covers is removed", swap(P, 'A bare "yes" accepts', "A plain yes accepts")),
    ("s3", "a decision in the example table has no reason", swap(P, "| Keep | The first product that runs needs it |", "| Keep | |")),
    ("s4", "the picture of a changed promise no longer shows its old wording", swap(G, 'if old.strip("- "):', "if False:")),
    ("s4", "at step 3 the page no longer draws the promises above the decisions", swap(G, "if drawn and now <= 3 else", "if False else")),
    ("s4", "the page shows what must never happen before what must happen", swap(G, """                  f'<div class="box made"><b>What must happen</b><p>{rich(must)}</p></div>'\n                  f'<div class="box hole"><b>What must never happen</b><p>{rich(never)}</p></div></div>')""", """                  f'<div class="box hole"><b>What must never happen</b><p>{rich(never)}</p></div>'\n                  f'<div class="box made"><b>What must happen</b><p>{rich(must)}</p></div></div>')""")),
    ("s4", "the rule that each promise is drawn as a flowchart is removed", swap(P, "each promise is drawn as a small flowchart", "the promises are a list")),
    ("s4", "a promise of the run report has no picture", sub(NEW, r"^\| 8 \| [^\n]*\n(?=\n## What was delivered)", "")),
    ("s_facts", "the page no longer shows the facts of a step", swap(G, 'body += "<ul>" + "".join(f"<li>{esc(item)}</li>" for item in items) + "</ul>"', "pass")),
    ("s_facts", "the page no longer lists the promises at step 2", swap(G, '        if n == 2:\n            body += promises(section(report, "Step 2."), None if fresh else before.get("promises", []))\n', "")),
    ("s_facts", "the rule that each step shows what happened is removed", swap(P, "what happened at that step in this run", "its name")),
    ("s_back", "the page no longer marks the way back that was taken", swap(G, '{" taken" if back in marks else ""}', "")),
    ("s_back", "the page no longer labels the passes", swap(G, "            if label:\n                body += f'<h4>{esc(label)}</h4>'\n", "")),
    ("s_back", "the rule that the flowchart shows the way back taken is removed", swap(P, "it shows which way back was taken", "it shows that a way back exists")),
    ("s_back", "a step that is open again still shows what an earlier pass did there", swap(G, "            facts = []  # open again", "            pass  # open again")),
    ("s_back", "the rule that a step that is open again is shown empty is removed", swap(P, "open again is shown empty", "open again keeps its facts")),
    ("s_page", "the rule of one page for the whole repo is removed", swap(P, "one artifact page for the whole repo", "an artifact page for each run")),
    ("s_page", "the page script writes one page for each run again", swap(G, 'target = folder / "live.html"', 'target = folder / (source.stem + ".html")')),
    ("s_page", "CLAUDE.md no longer holds the link of the page", sub(C, r"https://claude\.ai/artifact/\w+", "the page")),
    ("s_page", "CLAUDE.md no longer asks for an update of the page at every step", swap(C, "every time a run moves to another step", "before a stop")),
    ("s_page", "the template has no place for the page's link", swap(T, "- **Page:**", "- **Link:**")),
    ("s_page", "the page loses its description for search", swap(G, '<meta name="claude:search"', '<meta name="search"')),
    ("s_new", "the page no longer highlights a line that is new", swap(G, """f'<li class="new">{esc(item)}</li>'""", """f'<li>{esc(item)}</li>'""")),
    ("s_new", "a step that only changed its state is no longer marked as changed", swap(G, 'changed = not fresh and (new or old["state"] != kind)', "changed = not fresh and bool(new)")),
    ("s_new", "the line at the top no longer says what changed", swap(G, '"Changed since the update before: " + "; ".join(moved) + "."', '"The page was updated."')),
    ("s_new", "a page built twice forgets what was new", swap(G, 'was.get("before") if was.get("now") == now else was.get("now")', 'was.get("now")')),
    ("s_new", "the line at the top no longer says that a line was removed", swap(G, "        if gone:\n", "        if False:\n")),
    ("s_new", "the rule that an update marks what is new is removed", swap(P, "what is new since the update before", "the run")),
    ("s_fresh", "the page of a new run is compared with the run before", swap(G, 'before is None or before.get("run") != name', "before is None")),
    ("s_fresh", "a step that has not happened shows the placeholder of the template", swap(G, 'short.startswith("<")', "False")),
    ("s_fresh", "a step that has not happened shows facts written ahead", swap(G, 'kind, facts = "todo", []', 'kind = "todo"')),
    ("s_fresh", "an unfilled line of ways back is read as a way back", swap(G, 'if line.startswith("<"):', "if False:")),
    ("s_fresh", "the rule that nothing is carried over from another run is removed", swap(P, "nothing is carried over from another run", "the rest stays")),
    ("s_delivered", "the page no longer shows what was delivered", swap(G, '    if now < 7:\n        return ""\n    if not rows:', '    if True:\n        return ""\n    if not rows:')),
    ("s_delivered", "the page shows what was delivered before step 7", swap(G, '    if now < 7:\n        return ""\n    if not rows:', "    if not rows:")),
    ("s_delivered", "what was delivered moves below the decisions on the page", swap(G, "@@DELIVERED@@\n@@PROMISES@@\n<section>\n  <h2>What needs Charlie</h2>\n  @@NEEDS@@\n</section>", "@@PROMISES@@\n<section>\n  <h2>What needs Charlie</h2>\n  @@NEEDS@@\n</section>\n@@DELIVERED@@")),
    ("s_delivered", "the template loses the part on what was delivered", swap(T, "## What was delivered", "## Notes")),
    ("s_delivered", "the rule on what was delivered is removed", swap(P, '"What was delivered"', '"The build"', every=True)),
    ("s_delivered", "the run report at step 7 leaves a promise out of what was delivered", sub(NEW, r"^\| 8 \| [^\n]*\n(?=\n- \*\*Totals)", "")),
    ("s_delivered", "a promise in the run report has no new test case", sub(NEW, r"(?:^\| 8 \| [^\n]*\n)+(?=\n\| # \| Promise \| What was built)", "")),
    ("s_delivered", "the new test cases move behind what was built on the page", swap(G, """                  f'<div class="box cases"><b>New test cases</b><ul>{tests or "<li>None</li>"}</ul></div>'  # the test cases come first\n                  f'<div class="box made"><b>What was built</b><p>{rich(made)}</p></div>'\n""", """                  f'<div class="box made"><b>What was built</b><p>{rich(made)}</p></div>'\n                  f'<div class="box cases"><b>New test cases</b><ul>{tests or "<li>None</li>"}</ul></div>'\n""")),
    ("s_delivered", "the page shows what was delivered as one wide table again", swap(G, '<div class="box said">', "<table><tr><td>")),
    ("s_delivered", "the rule that the new test cases come first is removed", swap(P, "the new test cases come first", "the test cases come last")),
    ("s_delivered", "the run report gives no reasons against accepting the build", sub(NEW, r"^- \*\*Against accepting:\*\*[^\n]*\n", "")),
    ("s6", "CLAUDE.md no longer holds the limit on decisions", swap(C, "at most 4 decisions", "a few decisions")),
    ("s6", "the limit on decisions is no longer a setting", swap(P, "the limit is a setting kept with the guardrails", "the limit is fixed")),
    ("s7", "Charlie is asked to read the run report", swap(P, "Charlie is never asked to read it", "Charlie reads it at step 7")),
    ("s7", "the steps table has Charlie read the run report at step 7", swap(P, "| Reads the status printout and the real output, says", "| Reads the run report and the real output, says")),
    ("s8", "a run is named by a number", swap(P, "a run is named by its goal", "a run is named by its number")),
    ("s8", "CLAUDE.md numbers a round with a digit", add(C, "- This is round 2 of the work.\n")),
    ("s8", "CLAUDE.md numbers a round in words", add(C, "- This is round two of the work.\n")),
    ("w1", "the table of what is tested is deleted", drop("TESTED.md")),
    ("w1", "a promise loses its row in the table of what is tested", sub("TESTED.md", r"\n\|[^\n]*\|\n(?=\n## Must)", "\n")),
    ("w2", "no break is aimed at the first promise any more", swap("breaks.py", '("p' + '1",', '("p' + '2",', every=True)),
    ("w2", "the rule of one break at a time is removed", swap(S, "one break at a time", "all breaks at once")),
    ("w2", "a promise's count of breaks caught is removed from the table", sub("TESTED.md", r"\| \d+ of \d+ \|", "| some |")),
    ("w3", "the list of gaps is deleted", drop("GAPS.md")),
    ("w3", "the gaps found in one run are removed from the list", sub("GAPS.md", r"^\|[^\n]*2026-12-24-status-printout[^\n]*\n", "", count=0)),
    ("w3", "a gap no longer says whether Charlie accepted it", swap("GAPS.md", "| Not asked |", "|  |")),
    ("w3", "a gap is taken out of the middle of the list", sub("GAPS.md", r"^\| 50 \|[^\n]*\n", "")),
    ("w3", "a gap loses its kind", swap("GAPS.md", "| Weak check |", "| Unsorted |")),
    ("w3", "a gap names a promise that the test command does not have", swap("GAPS.md", "| The run report, 3 |", "| The run reprt, 3 |")),
    ("w3", "the rules no longer name the three kinds of gaps", swap(S, "a check that is too weak", "a check", every=True)),
    ("w4", "the second reading by the checker is removed from the rules", swap(P, "once more after the last fix", "once", every=True)),
    ("w4", "the page no longer warns that no checker re-read the result", swap(G, "No checker has read this since " + "the last fix", "Checked")),
    ("w4", "the template has no place to say when the checker read", swap(T, "- **Checker:**", "- **Reviewer:**")),
    ("s_new", "an older report loses the line the page needs", sub("runs/2026-12-24-run-report.md", r"- \*\*Now at:\*\*[^\n]*\n", "")),
    ("s_new", "the page no longer says that the numbers on the tests may be old", swap(G, "if now < 6 " + "and entered", "if False and entered")),
    ("s_delivered", "a test case that failed gets the mark of one that passed", swap(G, '"" if result.lower()' + '.startswith("pass") else " bad"', '""')),
    ("w5", "the page no longer fills in the part on what is tested", swap(G, '"@@TESTED' + '@@", ', '"@@NOTHING@@", ')),
    ("w5", "CLAUDE.md no longer tells a session to run the breaks", swap(C, "breaks.py", "the checks", every=True)),
    ("w5", "the three numbers are removed from the rules", swap(S, "three numbers", "some numbers")),
    ("w6", "the proof that as many breaks are caught after a cut is removed", swap(S, "as many breaks are caught as before", "the tests still pass")),
    ("w6", "the template's clean-up has no place for the breaks caught", swap(T, "- **Breaks caught:**", "- **Tests:**")),
    ("w6", "the script no longer finds a check that catches no break", swap("breaks.py", "if not " + "hits)", "if False)")),
    ("t1", "a line that is no promise is marked as must never break", sub(S, MARKS_HERE, r"\1- The newsletter is never late.\n")),
    ("t1", "CLAUDE.md no longer tells a session to read the tests principle", swap(C, "TESTS.md", "the tests file", every=True)),
    ("t1", "the tests principle is deleted", drop(S)),
    ("t2", "a must-never-break promise has a break that its check missed", both(MARK, sub("TESTED.md", r"(who owns the promises, the tests and the code[^\n]*?\| pass \| )2 of 2", r"\g<1>1 of 2"))),
    ("t2", "a must-never-break promise has an open gap in the table", both(MARK, sub("TESTED.md", r"(who owns the promises, the tests and the code[^\n]*)\| None \|$", r"\1| Nobody checks the owner |"))),
    ("t2", "a gap is filed on a must-never-break promise and the table is not written again", both(MARK, add("GAPS.md", "| 99 | Nobody checks the owner | The principles file, 4 | Weak check | Claude in a made-up run | Not asked | Open |\n"))),
    ("t2", "the bar for a must-never-break promise is lowered in the rules", swap(S, "every break caught and no open gap", "most breaks caught")),
    ("t2", "a fault that is not fixed is on the list and Charlie was never asked", add("GAPS.md", "| 999 | A made-up fault | All | Fault | Claude in a made-up run | Not asked | Open |\n")),
    ("t2", "a fault says Charlie was asked in a run whose report does not name it", add("GAPS.md", "| 999 | A made-up fault | All | Fault | Claude in a made-up run | Asked in made-up-run | Open |\n")),
    ("t2", "a report asks Charlie to decide about a weak check", sub(R, r"(?s)(## Summary\n.*?)(\n## )", r'\1\n| # | Decision | Claude recommends | Why | Reply |\n| --- | --- | --- | --- | --- |\n| 1 | Accept gap 4? | Accept | It is small | "accept" |\n\2')),
    ("t2", "the rule that an unfixed fault is fixed or put to Charlie is removed", swap(S, 'the replies "fix" and "accept"', "a reply", every=True)),
    ("t3", "the script no longer notices that an older check changed", swap("breaks.py", "before[name] != " + "after[name]", "False")),
    ("t3", "the rule lets Claude change the older check instead of the new work", swap(S, "fixes the new work", "changes the older check", every=True)),
    ("t3", "the page no longer lists the older checks that changed", sub(G, r"\n    exceptions \+= bullets\(tested, \"Older checks changed[^\n]*", "")),
    ("t4", "the rule that a fault becomes a failing check first is removed", swap(S, "becomes a failing check before it is fixed", "is fixed", every=True)),
    ("t4", "a run that went back to step 4 no longer shows a check failing first", change(BACK, in_step(4, lambda body: re.sub(r"Pass 3:[^\n]*", lambda found: found.group(0).replace("fail", "pass"), body)))),
    ("t3", "the break script takes a changed note at the top of a function for a changed check", swap("breaks.py", "node.body = node" + ".body[1:]", "pass")),
    ("t3", "the break script no longer says that it runs on main", swap("breaks.py", 'if branch == ' + '"main":', "if False:")),
    ("t3", "a changed check without an older record is said to catch everything still", swap("breaks.py", "if before is " + "None:", "if before == 0:")),
    ("t5", "the page shows the full table open instead of folded", swap(G, '<details class="' + 'all">', '<details class="all" open>')),
    ("t5", "the page no longer says when the tests outgrew what they test", swap(G, "The tests grew more " + "than what they test", "Sizes")),
    ("t5", "the page no longer opens the part on tests with a verdict", swap(G, 'class="' + 'verdict', 'class="note')),
    ("t5", "the rule that the page shows only the exceptions is removed", swap(S, "only the exceptions", "everything", every=True)),
    ("t6", "the rule that a run closes the weak checks on the promises it changes is removed", swap(S, "closes the weak checks on the promises it changes", "looks at the weak checks")),
    ("t6", "the break script can no longer count the weak checks", swap("breaks.py", "def " + "weak(", "def weak_checks(")),
    ("t6", "the break script counts every open gap as a weak check", swap("breaks.py", 'if cells[3] == "Weak check" and cells[6]' + '.startswith("Open")]', 'if cells[6].startswith("Open")]')),
    ("t6", "the table no longer counts the weak checks at the start of the run", sub("TESTED.md", r"- \*\*Weak checks:\*\*[^\n]*\n", "")),
    ("t6", "the page no longer names a weak check that is still open on a changed promise", swap(G, "still open on a promise " + "this run changed", "open")),
    ("t6", "the page no longer says that more weak checks are open than at the start", swap(G, "if weak_now " + "> weak_start", "if False")),
    ("t6", "the break script counts no weak checks at the start when it has no list from then", swap("breaks.py", "start = None if old is " + "None else sum(", "start = sum(")),
    ("t7", "the page no longer shows a fault that Charlie wants fixed", swap(G, "in waiting + " + "answered)", "in waiting)")),
    ("t7", "the page calls the tests healthy while a fault Charlie wants fixed is still there", swap(G, "    if " + "answered:", "    if False:")),
    ("t7", "the page drops a fault it cannot read without a word", swap(G, "if len(faults) != " + "len(listed):", "if False:")),
    ("t7", "the rule that weak checks are never listed row by row is removed", swap(S, "never listed row by row", "seldom listed")),
    ("t7", "the standing line is no longer named in the status printout", swap(P, '"Rests on Claude"', '"Other"', every=True)),
    ("t7", "the rules give every cut of a check a row of its own again", swap(P, "The cuts and merges of checks share one row. ", "")),
    ("t7", "the table no longer lists the faults that are not fixed", swap("TESTED.md", "## Faults that are not fixed", "## Faults")),
    ("t7", "the page no longer shows a fault that waits for Charlie in full", swap(G, "in waiting + " + "answered)", "in answered)")),
    ("t7", "the page shows an accepted fault open instead of folded", swap(G, '<details class="' + 'accepted">', '<div class="accepted">')),
    ("t7", "the page no longer has the standing line for what rests on Claude", swap(G, "Rests on " + "Claude</b>", "Other</b>")),
    ("t7", "the page shows the three kinds even when the table does not sort the gaps", swap(G, 'if not field(tested, "Rests on ' + 'Claude"):', "if False:")),
    ("h1", "the ship step loses its row in the steps table", sub(P, r"^\| 10\. Ship \| \|[^\n]*\n", "")),
    ("h1", "the ship step may deploy the product", swap(P, "nothing is deployed anywhere else", "the product is deployed")),
    ("h1", "the template has no place for the link of the pull request", swap(T, "- **Pull request:**", "- **Link:**")),
    ("h1", "a saved report says the run was shipped and gives no pull request", change(R, in_step(10, lambda body: re.sub(r"(\*\*What happened:\*\*)[^\n]*", r"\1 Ran /gstack-ship.", body)))),
    ("h1", "the loop has no arrow from the clean-up to the ship step", swap(P, "    cleanup --> ship\n", "")),
    ("h1", "CLAUDE.md no longer gives each run a branch of its own", swap(C, "branch of its own", "branch")),
    ("h1", "the page can no longer read a run that is at step 10", swap(G, "step (10|" + "[1-9])", "step ([1-9])")),
    ("h2", "a bare yes no longer counts as right", swap(P, 'A "yes" with nothing else counts as "right"', 'A "yes" with nothing else does not ship')),
    ("h2", "Claude may merge when the test command fails", swap(P, "only when the test command passes on the commit it merges", "as soon as the pull request is open")),
    ("h2", "a saved report was shipped after Charlie said not right", both(change(R, in_step(10, shipped_unasked)), change(R, in_step(7, lambda body: body.replace('"Yes"', '"not right"'))))),
    ("h3", "a run may be shipped by another route than the skill", swap(P, "Step 10 has no other route", "Step 10 may use another route")),
    ("h2", "a saved report was shipped and its step 7 quotes no verdict", both(change(R, in_step(10, shipped_unasked)), change(R, in_step(7, lambda body: body.replace('"Yes"', "Yes"))))),
    ("h2", "Charlie must say at step 7 whether to ship", swap(P, 'says "right" or "not right", and approves or refuses each cut', 'says "right" or "not right", approves or refuses each cut, and says whether to ship')),
    ("h2", "Claude may ship as soon as the tests pass", swap(P, 'Nothing is pushed or merged before Charlie\'s "right" at step 7', "Claude ships when the tests pass")),
    ("h2", "step 10 no longer has Claude merge the pull request", swap(P, ", and merges the pull request into `main` with `python test.py merge`", "")),
    ("h2", "the merge passes a commit on which the test command fails", swap("test.py", "if done.returncode == 0:", "if True:")),
    ("h2", "the merge no longer runs the test command first", swap("test.py", "    reason = blocked(ROOT)\n    if reason:\n        sys.exit(f\"refused: {reason}\")\n", "")),
    ("h2", "the test command can no longer merge", swap("test.py", "def merge():", "def no_merge():")),
    ("h2", "CLAUDE.md lets a session push before Charlie's right", swap(C, 'before Charlie\'s "right"', "when the tests pass")),
    ("h3", "the review skill is no longer named at step 6", sub(P, r"^\| 6\. Evidence \| `/review`[^\n]*\n", "")),
    ("h3", "a skill may ask Charlie its own questions", swap(P, "answers a skill's question itself", "passes a skill's question to Charlie")),
    ("h3", "Claude may answer a skill's question with a choice that spends money", swap(P, "spends no money, connects no outside service, deletes nothing and sends nothing private", "is the fastest")),
    ("h3", "CLAUDE.md no longer says how to answer a skill's question", swap(C, "spends no money", "is quick")),
    ("h3", "the template has no place for the questions a skill asked", swap(T, "- **Skill questions:**", "- **Notes:**")),
    ("h3", "the run report leaves the questions a skill asked empty", sub(NEW, r"^(- \*\*Skill questions:\*\*)[^\n]*", r"\1")),
    ("s_page", "the page has no switch between the runs", swap(G, 'if len(views) > 1 else ""', 'if False else ""')),
    ("s_page", "the page opens on the run it is built for, not on the one that waits for Charlie", swap(G, "return (0 if waits(report) else 2", "return (1 if waits(report) else 2")),
    ("s_page", "the page opens on a finished run while another one is open", swap(G, "else 2 if over(report) else 1", "else 1")),
    ("s_page", "a run that was stopped is shown as an open one", swap(G, "== FINISHED or stopped(report)", "== FINISHED")),
    ("s_page", "a saved report leaves the line for the page's link empty", sub(NEW, r"^- \*\*Page:\*\*[^\n]*", "- **Page:**")),
    ("s_page", "the rule that Charlie switches between the runs is removed", swap(P, "switches between the runs by name", "asks for another run")),
    ("s_fresh", "the page shows one run under the name of every run", swap(G, "view(report, tested, before or", "view(runs[source.stem][1], tested, before or")),
    ("s_fresh", "the page forgets what it showed of each run", swap(G, 'before = was.get("before") if was.get("now") == now else was.get("now")', "before = None")),
    ("s_fresh", "a finished run that is shown for the first time is called a new run", swap(G, '"A new run: there" if now == 1 else', '"A new run: there" if now else')),
    ("n_named", "the rule that a message opens with the run and its step is removed", swap(P, "opens with the name of the run and its step", "says what happened")),
    ("n_named", "CLAUDE.md no longer asks for the opening line", swap(C, "opens with the name of the run and its step", "is short")),
    ("n_named", "a stop may ask about several runs at once", swap(P, "asks about one run only", "asks about every run that waits")),
    ("n_named", "the opening line no longer names the run", swap(G, 'f"Run: {title_of(report)}. {place}"', "place")),
    ("n_named", "the page uses other words than the opening line", swap(G, "esc(opening(report))", 'esc(now_text or "Finished")')),
    ("n_named", "a run that does not wait is named as one that waits", swap(G, "for report in reports if waits(report) and", "for report in reports if")),
    ("n_apart", "the rule that each run has its own branch and folder is removed", swap(P, "its own branch and its own folder", "its own report")),
    ("n_apart", "the rule that an open run takes in the new main is removed", swap(P, "takes in the new `main`", "goes on as it is")),
    ("n_apart", "CLAUDE.md no longer holds the limit on open runs", swap(C, "at most 2 runs open at the same time", "a few runs at the same time")),
    ("n_apart", "a run can be opened above the limit", swap(N, "if len(still) >= limit():", "if False:")),
    ("n_apart", "a new run takes the folder of a run that has work in it", swap(N, 'return not git(folder, "status", "--porcelain") and git(', "return git(")),
    ("n_apart", "a new run takes the folder of a run whose commits are not merged", swap(N, ' and git(folder, "merge-base", "--is-ancestor", "HEAD", "origin/main", check=False) == 0', "")),
    ("n_apart", "the folder of a merged run is never used again", swap(N, "[folder for folder in ours if free(folder)]", "[]")),
    ("n_apart", "the merge no longer sees that main has moved on", swap("test.py", "main has moved on. Merge main", "wait. Merge main")),
    ("n_status", "the rule that the estimate leaves out waiting for Charlie is removed", swap(P, "leaves out the time spent waiting for Charlie", "covers everything")),
    ("n_status", "the estimate counts the time spent waiting for Charlie", swap(N, ' and row["turn"] == turn', "")),
    ("n_status", "a quick first part makes the estimate far too short", swap(N, 'max(pace, usual[step] / last["of"])', "pace")),
    ("n_status", "an estimate that has passed looks fine", swap(G, 'f"passed {lasted(over)} ago" if over > 0 else ""', '""')),
    ("n_status", "the status no longer says what the estimate is based on", swap(G, 'note = f"Based on {runs}, and on', 'note = f"Based on', every=True)),
    ("n_status", "the bar no longer moves inside a step", swap(G, "inside if n == step else 0", "0")),
    ("n_status", "a run that waits for Charlie shows a time of day as its end", swap(G, 'elif last["turn"] == "Charlie":', "elif False:")),
    ("n_status", "the page no longer shows the status of a run", swap(G, '.replace("@@STATUS@@", status)', '.replace("@@STATUS@@", "")')),
    ("n_status", "the status no longer says how long the run has been running", sub(G, r"        facts\.append\(\(\"Running for\"[^\n]*\n", "")),
    ("n_log", "the rule that a script writes the times is removed", swap(P, "written by a script from the computer's clock", "kept by Claude")),
    ("n_log", "the times do not come from the clock", swap(N, "datetime.now().astimezone()", 'datetime.fromisoformat("2026-01-01T12:00:00+00:00")')),
    ("n_log", "the log no longer keeps the estimates", swap(N, "        row.update(left=round(estimate), runs=len(history))\n", "        pass\n")),
    ("n_log", "the log gives Claude's turn while the run waits for Charlie", swap(N, 'row["turn"] = "Charlie" if wait or step in CHARLIES else "Claude"', 'row["turn"] = "Claude"')),
    ("n_log", "the report stays at the old step when a run moves", swap(N, 'f"- **Now at:** {place(log + [row])}"', "lambda found: found.group(0)")),
    ("n_log", "a finished run no longer shows its first estimate", swap(G, 'note = f"First estimate: {lasted(before + known[\'left\'])} of work. It took {note}"', "pass")),
    ("n_log", "a run has no log of its times", drop("runs/2026-12-25-three-kinds-of-gaps.times.jsonl")),
    ("n_named", "a run on hold inside a step does not count as waiting", swap(G, ' or now_text.endswith("waits for Charlie")', "")),
    ("n_named", "page.py no longer prints which other runs wait", swap(G, '    print("Also waiting for Charlie: "', '    str("Also waiting for Charlie: "')),
    ("n_apart", "an open run in another folder is left off the page", swap(G, "for home, branch in [(source.parent.parent, \"\")] + list(homes.items()):", "for home, branch in [(source.parent.parent, \"\")]:")),
    ("n_apart", "a new run takes a folder that is not the folder of a run", swap(N, 'folder.exists() and (branch.startswith("run/") or (folder == first and branch == "main"))', "folder.exists()")),
    ("n_apart", "a new run overwrites the report of a merged run with the same name", swap(N, 'if git(ROOT, "cat-file", "-e", f"origin/main:runs/{title}.md", check=False) == 0:', "if False:")),
    ("n_apart", "the merge moves main under a folder that has it open", swap("test.py", 'git("branch", "-f", "main", merged, check=False)', 'git("update-ref", "refs/heads/main", merged)')),
    ("n_status", "at step 8 the estimate leaves out the way back", swap(N, 'behind = 3 if step == "8" else int(step)', "behind = int(step)")),
    ("n_status", "a past run that went back makes one pass look too long", swap(N, "/ max(1, passes)", "")),
    ("n_status", "a run that was stopped keeps running", swap(G, 'last["step"] in run.OVER, last["step"] == "stopped"', 'last["step"] == "finished", False')),
    ("n_log", "a part that cannot be is written into the log", swap(N, "if of is not None and not 0 < done <= of:", "if False:")),
    ("n_log", "a mistyped report name leaves a log behind", swap(N, "if not report.exists():", "if False:")),
    ("n_log", "a line of a saved log does not say whose turn it was", sub("runs/2026-12-25-three-kinds-of-gaps.times.jsonl", r', "turn": "Claude"', "")),
    ("n_apart", "a run that was stopped takes up a place", swap(N, "if folder not in empty and not halted(folder, known[folder])", "if folder not in empty")),
    ("n_apart", "an old copy of a run counts for more than the run in its own folder", swap(G, 'if path.stem not in found or branch == f"run/{path.stem}":', "if path.stem not in found:")),
    ("n_apart", "a folder deleted by hand stands in the way of every new run", swap(N, "if folder.exists() and (branch", "if (branch")),
    ("n_apart", "the merge no longer brings the local main along", sub("test.py", r'        git\("branch", "-f", "main"[^\n]*\n', "        pass\n")),
    ("n_apart", "the merge stops after the push when another folder has main open", swap("test.py", 'git("branch", "-f", "main", merged, check=False)', 'git("branch", "-f", "main", merged)')),
    ("n_log", "a run that is over can be stopped again", swap(N, 'if log and (log[-1]["step"] == "stopped" or (step in OVER and log[-1]["step"] in OVER)):', "if False:")),
    ("n_log", "the page does not see that a run was stopped", swap(G, 'now_text.endswith("stopped") or ', "")),
    ("n_log", "the rule on stopping a run is removed", swap(P, "with `python run.py stop`", "by hand")),
    ("n_log", "a run without a log can be moved on", swap(N, 'if not log and step != "1":', "if False:")),
    ("n_status", "the view of a run shows the times of another run", swap(G, "run.read_log(run.log_of(path))", "run.read_log(run.log_of(source))")),
    ("n_apart", "a new run starts from an old commit", swap(N, 'f"run/{title}", str(folder), "origin/main")', 'f"run/{title}", str(folder), "main")')),
    ("a_adopt", "adopting a repo loses what its CLAUDE.md held", swap(A, "new = old + (", "new = (")),
    ("a_adopt", "adopting a second time adds the lines again", swap(A, "done = [start for start in text if MARK.encode() in text[start]]", "done = []")),
    ("a_adopt", "the lines are written on main", swap(A, 'BRANCH = "<!-- core: the loop of this repo -->", "adopt-core"', 'BRANCH = "<!-- core: the loop of this repo -->", "main"')),
    ("a_adopt", "a branch of somebody else is used", swap(A, "if not done and branch:", "if False:")),
    ("a_adopt", "a CLAUDE.md that is in no commit yet is passed over", swap(A, 'if not row and (repo / "CLAUDE.md").exists():', "if False:")),
    ("a_adopt", "core can adopt itself", swap(A, 'sys.exit("refused: this is core itself")', "pass")),
    ("a_adopt", "CLAUDE.md no longer names the command that adopts a repo", swap(C, "python loop/scripts/adopt.py repo", "the script")),
    ("a_own", "the check no longer looks for keys", swap(A, "if any(re.search(key, text, re.M) for key in KEYS):", "if False:")),
    ("a_own", "a password in a settings file is no longer seen", swap(A, "^[A-Z0-9_]*(?:KEY", "^nothing(?:KEY")),
    ("a_own", "only what is staged is looked at", sub(A, r"^    looked \+= [^\n]*\n", "")),
    ("a_own", "the owner's own address may stand in a file", swap(A, "if any(address in text.lower() for address in mine):", "if False:")),
    ("a_own", "the owner's own address may be the author of a commit", swap(A, "if any(address in people.lower() for address in mine):", "if False:")),
    ("a_own", "a repo adopts core with a commit under the owner's own address", swap(A, 'if any(address in f"{author} {committer}".lower() for address in own_addresses(repo)):', "if False:")),
    ("a_own", "only an exact copy of the loop is seen", swap(A, "len(words & kept) * 2 > len(words)", "len(words & kept) == len(words)")),
    ("a_own", "a run report counts as a copy of its form", swap(A, "not is_core and not report and", "not is_core and")),
    ("a_version", "a changed loop ships without a new number", swap(A, "if not note or numbers(number) <= numbers(last):", "if False:")),
    ("a_version", "a new version ships without a note", swap(A, "if not note or numbers", "if numbers")),
    ("a_version", "the merge no longer asks for a version", swap("test.py", 'version = load_script("run.py").adoption().due(git)', 'version = ""')),
    ("a_version", "the tag stays on this computer", swap("test.py", 'f"{merged}:refs/tags/{version}"', 'f"{merged}:refs/heads/main"')),
    ("a_version", "a tag on a branch that is not merged counts as shipped", swap(A, '"tag", "--merged", "origin/main"', '"tag"')),
    ("a_version", "a new version does not wait for a build in another repo", swap(A, "new != now and not building()", "new != now")),
    ("a_version", "a run that waits for Charlie's yes holds a new version back", swap(A, 'if step in ("4",', 'if step in ("3", "4",')),
    ("a_version", "a command of the loop no longer brings the other repos along", swap(N, "    adoption().settle()", "    pass", every=True)),
    ("a_version", "the other repos use the folder core is built in", swap(A, 'return first.with_name(f"{first.name}-shipped")', "return first")),
    ("a_version", "the page does not show the version that waits", swap(G, "versions = adoption().notes() if", "versions = [] if")),
    ("a_version", "a run report no longer gets the versions it is done with", swap(N, "\\n- **Made with:** {adoption().made_with()}", "")),
    ("a_tools", "a tool that is too old goes on", swap(A, 'if not version or numbers(version) < numbers(tool["Oldest that works"])', "if not version")),
    ("a_tools", "a missing tool goes on", swap(A, "if not version or numbers(version) <", "if version and numbers(version) <")),
    ("a_tools", "a run opens without a look at the tools", swap(N, "    adoption().need_tools()\n", "")),
    ("a_tools", "a repo adopts core without a look at the tools", swap(A, "    need_tools()\n    path = ", "    path = ")),
    ("a_tools", "the command that fixes a tool is not named", swap(A, ". This fixes it: {tool['When too old' if version else 'When missing']}", "")),
    ("a_tools", "a newer tool stops the work", swap(A, 'if not version or numbers(version) < numbers(tool["Oldest that works"])', 'if numbers(version or "0") != numbers(tool["Tested with"])')),
    ("a_tools", "the page does not say that a tool is newer than the tested one", swap(A, 'if version and numbers(version) > numbers(tool["Tested with"])]', "if False]")),
    ("a_tools", "the list of tools loses a tool", sub("loop/tools.md", r"^\| Python [^\n]*\n", "")),
]


# ---- running and writing -----------------------------------------------------

def run(root):
    """Run the test command on one folder: (group, number) -> passed."""
    out = subprocess.run([sys.executable, str(ROOT / "test.py"), str(root)], capture_output=True, text=True,
                         encoding="utf-8", env={**os.environ, "PYTHONIOENCODING": "utf-8"}).stdout
    results, group = {}, ""
    for line in out.splitlines():
        found = re.match(r"  (pass|FAIL)  (\d+)\. ", line)
        if found:
            results[(group, int(found.group(2)))] = found.group(1) == "pass"
        elif line.strip() and not line.startswith(" ") and "promises pass" not in line:
            group = line.strip()
    return results


def cuts(caught):
    """From check -> the breaks it caught: the checks that catch no break, and those that catch only what another catches."""
    none = sorted(name for name, hits in caught.items() if not hits)
    covered = []
    for name, hits in sorted(caught.items()):
        for other, more in sorted(caught.items()):
            if hits and other != name and hits <= more and (hits != more or other < name):
                covered.append((name, other))
                break
    return none, covered


def tree(node):
    """The code of a function as a tree, without the note at its top."""
    if isinstance(node.body[0], ast.Expr) and isinstance(node.body[0].value, ast.Constant) and len(node.body) > 1:
        node.body = node.body[1:]
    return ast.dump(node)


def checks_in(source):
    """Every check named in GROUPS, with its code as a tree, so that comments and spacing do not count."""
    parsed = ast.parse(source)
    groups = next((node for node in parsed.body if isinstance(node, ast.Assign)
                   and any(getattr(target, "id", "") == "GROUPS" for target in node.targets)), None)
    names = [node.id for node in ast.walk(groups) if isinstance(node, ast.Name)] if groups else []
    code = {node.name: tree(node) for node in parsed.body if isinstance(node, ast.FunctionDef)}
    return {name: code.get(name, "") for name in names}


def changed(old, new):
    """From two versions of test.py: the older checks whose code changed, and the older checks that are gone."""
    before, after = checks_in(old), checks_in(new)
    return (sorted(name for name in before if name in after and before[name] != after[name]),
            sorted(name for name in before if name not in after))


def top(source):
    """Every top-level function and constant of a script except the lists themselves, as trees."""
    found = {}
    for node in ast.parse(source).body:
        if isinstance(node, ast.FunctionDef):
            found[node.name] = tree(node)
        elif isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id not in ("GROUPS", "BREAKS"):
                    found[target.id] = ast.dump(node.value)
    return found


def listed(source, name):
    """The tuples of a top-level list such as GROUPS or BREAKS."""
    node = next((node for node in ast.parse(source).body if isinstance(node, ast.Assign)
                 and any(getattr(target, "id", "") == name for target in node.targets)), None)
    return [item for item in ast.walk(node) if isinstance(item, ast.Tuple)] if node else []


def promises_in(source):
    return [(item.elts[0].value, item.elts[1].id) for item in listed(source, "GROUPS")
            if len(item.elts) == 2 and isinstance(item.elts[0], ast.Constant) and isinstance(item.elts[1], ast.Name)]


def others(old, new):
    """What older checks rely on besides their own code: shared code that changed, and checks whose promise was reworded or removed."""
    before, after, checks = top(old), top(new), checks_in(old)
    kept = {text for text, _name in promises_in(new)}
    return (sorted(name for name in before if name not in checks and before[name] != after.get(name)),
            sorted(name for text, name in promises_in(old) if text not in kept))


def breaks_changed(old, new):
    """Older breaks whose edit changed, and older breaks that are gone, by what they say they break."""
    def edits(source):
        return {(item.elts[0].value, item.elts[1].value): ast.dump(item.elts[2]) for item in listed(source, "BREAKS")
                if len(item.elts) == 3 and isinstance(item.elts[1], ast.Constant)}
    before, after = edits(old), edits(new)
    return ([what for (name, what), edit in before.items() if (name, what) in after and after[(name, what)] != edit],
            [what for (name, what) in before if (name, what) not in after])


def marked_in(rules):
    found = re.search(r"^## The promises that must never break\n(.*?)(?=^## |\Z)", rules or "", re.M | re.S)
    return [line[2:].strip() for line in (found.group(1) if found else "").splitlines() if line.startswith("- ")]


def still_catches(before, now):
    """What a changed check still catches, next to the breaks it caught at the end of the last finished run; None when no table from then names it."""
    if before is None:
        return "there is no older record of what it caught"
    lost = [what for what in before if what not in now and what != "Never shown to fail"]
    return f"it no longer catches: {'; '.join(lost)}" if lost else "it still catches every break it caught before"


def start_warning(branch, has_main, behind, merged=False):
    """Why the comparison does not start where the run's branch left main, as far as the last fetch shows; empty when it does."""
    if branch == "main":
        return "Unknown: this is main and not the branch of a run, so the checks are compared with the last commit"
    if not has_main:
        return "Unknown: there is no local branch named main, so the checks are compared with the last commit"
    if merged:
        return "Unknown: main already holds every commit of this branch and more, so the checks are compared with the last commit"
    if behind:
        return "Unknown: the local main is behind the one on GitHub, so changes of an earlier run may be listed as changes of this one"
    return ""


def git(*words):
    done = subprocess.run(["git", "-C", str(ROOT), *words], capture_output=True, text=True, encoding="utf-8")
    return done.returncode, done.stdout.strip()


def at_last_run(name):
    """A file as it was at the end of the last finished run: where this run's branch left main, or the last commit when git cannot tell; None when there is none."""
    base = subprocess.run(["git", "-C", str(ROOT), "merge-base", "main", "HEAD"], capture_output=True, text=True, encoding="utf-8")
    start = base.stdout.strip() if base.returncode == 0 and base.stdout.strip() else "HEAD"
    done = subprocess.run(["git", "-C", str(ROOT), "show", f"{start}:{name}"], capture_output=True, text=True, encoding="utf-8")
    return done.stdout if done.returncode == 0 else None


def lines(text):
    return len(text.splitlines()) if text else 0


def gap_rows(text):
    """Every row of a list of gaps, as its cells. The list had six columns before each gap had a kind, and has seven now."""
    rows = []
    for line in (text or "").splitlines():
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) in (6, 7) and cells[0].isdigit():
            rows.append(cells)
    return rows


def sorted_gaps():
    """The rows of GAPS.md that have a kind: number, gap, promise, kind, found by, Charlie accepted, state."""
    path = ROOT / "GAPS.md"
    return [cells for cells in gap_rows(path.read_text(encoding="utf-8") if path.exists() else "") if len(cells) == 7]


def gaps():
    """The open gaps in GAPS.md, as (promise cell, gap text)."""
    return [(cells[2], cells[1]) for cells in sorted_gaps() if cells[6].startswith("Open")]


def weak(old, new, changed):
    """The weak checks open at the start of a run and now, and the ones still open on a promise the run changed.
    old and new are the list of gaps then and now; the kind of a gap is read from the list as it is now."""
    now = {cells[0]: cells for cells in gap_rows(new) if len(cells) == 7}
    start = None if old is None else sum(1 for cells in gap_rows(old) if cells[-1].startswith("Open") and now.get(cells[0], [""] * 4)[3] == "Weak check")
    still = [cells for cells in now.values() if cells[3] == "Weak check" and cells[6].startswith("Open")]
    return start, len(still), [f"gap {cells[0]} ({cells[2]})" for cells in still if cells[2] in changed]


def main():
    spec = importlib.util.spec_from_file_location("checks", ROOT / "test.py")
    checks = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(checks)
    promises = [(title, number, promise, check.__name__ if check else "")
                for title, group in checks.GROUPS for number, (promise, check) in enumerate(group, start=1)]
    key = {name: (title, number) for title, number, _promise, name in promises if name}

    failed_by = {name: set() for name in key}   # check -> the breaks that made it fail
    hit, missed = {name: [] for name in key}, {name: [] for name in key}
    sound = run(ROOT)  # a check that fails before any break is made cannot be credited with catching one
    for index, (name, what, edit) in enumerate(BREAKS):
        if name not in key:
            sys.exit(f"a break is aimed at a check that no longer exists: {name}. Aim it at the check that took over.")
        with tempfile.TemporaryDirectory() as folder:
            copy = Path(folder) / "copy"
            shutil.copytree(ROOT, copy, ignore=SKIP)
            try:
                edit(copy)
            except LookupError as stale:
                missed[name].append(f"{what} ({stale})")
                continue
            results = run(copy)
        for other, where in key.items():
            if sound.get(where) and results.get(where) is False:
                failed_by[other].add(index)
        (hit if index in failed_by[name] else missed)[name].append(what)

    open_gaps = gaps()
    none, covered = cuts(failed_by)
    told = {name: promise for _title, _number, promise, name in promises}
    proposals = [f'Catches no break: the check for "{told[name]}"' for name in none]
    proposals += [f'Catches only what another check catches: the check for "{told[name]}" fails only when the check for "{told[other]}" fails too'
                  for name, other in covered]
    general = [text for cell, text in open_gaps if not any(cell == f"{title}, {number}" for title, number, _p, _n in promises)]

    # what changed since the last finished run: the older checks, what they rely on, the older breaks and the marked list
    old_tests, old_table, old_breaks, old_rules = (at_last_run(name) for name in ("test.py", "TESTED.md", "breaks.py", S))
    older = []
    reworded = set()  # the promises this run changed or added, named as the list of gaps names them
    if old_tests is not None:
        known = {text for text, _name in promises_in(old_tests)}
        reworded = {f"{title}, {number}" for title, number, promise, _name in promises if promise not in known}
    kinds = [cells for cells in sorted_gaps() if cells[6].startswith("Open")]
    faults = [cells for cells in kinds if cells[3] == "Fault"]
    answers = {"Accepted": "accepted", "Refused": "to be fixed"}  # what Charlie said; anything else still waits for him
    faults = [(answers.get(cells[5], "waiting for Charlie"), cells) for cells in faults]
    count = {state: sum(1 for told_so, _cells in faults if told_so == state) for state in ("waiting for Charlie", "to be fixed", "accepted")}
    list_now = (ROOT / "GAPS.md").read_text(encoding="utf-8") if (ROOT / "GAPS.md").exists() else ""
    weak_start, weak_now, weak_open = weak(at_last_run("GAPS.md"), list_now, reworded)
    warning = start_warning(git("rev-parse", "--abbrev-ref", "HEAD")[1], git("rev-parse", "--verify", "main")[0] == 0,
                            git("rev-parse", "--verify", "origin/main")[0] == 0 and git("merge-base", "--is-ancestor", "origin/main", "main")[0] != 0,
                            git("merge-base", "--is-ancestor", "HEAD", "main")[0] == 0 and git("rev-parse", "HEAD") != git("rev-parse", "main"))
    if warning and old_tests is not None:
        older.append(warning)
    if old_tests is None:
        older.append("Unknown: git holds no last finished run to compare the checks with")
    else:
        new_tests = (ROOT / "test.py").read_text(encoding="utf-8")
        altered, _removed = changed(old_tests + (at_last_run(MORE) or ""), new_tests + (ROOT / MORE).read_text(encoding="utf-8"))
        shared, gone = others(old_tests, new_tests)
        was = {name: text for text, name in promises_in(old_tests)}
        caught_before = {}
        for row in (old_table or "").splitlines():
            cells = [cell.strip() for cell in row.strip().strip("|").split("|")]
            if len(cells) == len(HEADER) and cells[3] in key:
                caught_before[cells[3]] = cells[6].split("; ")
        for name in altered:
            older.append(f'An older check changed, the one for "{told[name]}", and {still_catches(caught_before.get(name), hit[name])}')
        older += [f'An older promise was reworded or removed in test.py: "{was[name]}"' for name in gone]
        if shared:
            older.append(f"Code that older checks share changed: {', '.join(shared)}")
        edited, dropped = breaks_changed(old_breaks, Path(__file__).read_text(encoding="utf-8")) if old_breaks else ([], [])
        if edited:
            older.append(f"{len(edited)} older breaks changed: {'; '.join(edited)}")
        if dropped:
            older.append(f"{len(dropped)} older breaks were removed: {'; '.join(dropped)}")
    rules = (ROOT / S).read_text(encoding="utf-8") if (ROOT / S).exists() else ""
    marked = marked_in(rules)
    if old_rules is not None:
        older += [f'Added to the must-never-break list: "{line}"' for line in marked if line not in marked_in(old_rules)]
        older += [f'Taken off the must-never-break list: "{line}"' for line in marked_in(old_rules) if line not in marked]
    grew = {}
    for label, names in (("Tests grew", TESTS), ("What they test grew", TESTED_BY_THEM)):
        now = sum(lines((ROOT / name).read_text(encoding="utf-8")) for name in names if (ROOT / name).exists())
        grew[label] = (now - sum(lines(at_last_run(name)) for name in names), now)

    for _attempt in range(2):  # the table is itself checked, so write it, run the checks again and write the final result
        last = run(ROOT)
        rows = []
        for title, number, promise, name in promises:
            mine = [text for cell, text in open_gaps if cell == f"{title}, {number}"]
            total = len(hit.get(name, [])) + len(missed.get(name, []))
            rows.append([title, str(number), promise, name or "none",
                         "no check" if not name else "pass" if last.get((title, number)) else "fail",
                         f"{len(hit.get(name, []))} of {total}",
                         "; ".join(hit.get(name, [])) or "Never shown to fail",
                         "; ".join(missed.get(name, [])) or "None",
                         "; ".join(mine) or "None"])
        caught, tried = sum(len(v) for v in hit.values()), len(BREAKS)
        out = ["# What is tested", "",
                 "Written by `python breaks.py`. Do not edit it by hand.", "",
                 f"- **Promises with a check:** {sum(1 for row in rows if row[4] != 'no check')} of {len(rows)}",
                 f"- **Breaks caught:** {caught} of {tried}",
                 f"- **Open gaps:** {len(open_gaps)}",
                 "- **Faults not fixed:** " + ", ".join(f"{number} {state}" for state, number in count.items()),
                 f"- **Weak checks:** {weak_now} open, " + ("start not known" if weak_start is None else f"{weak_start} when the run started"),
                 f"- **Rests on Claude:** {sum(1 for cells in kinds if cells[3] == 'Rests on Claude')}",
                 f"- **Tests grew:** {grew['Tests grew'][0]} lines, to {grew['Tests grew'][1]}",
                 f"- **What they test grew:** {grew['What they test grew'][0]} lines, to {grew['What they test grew'][1]}", "",
                 "| " + " | ".join(HEADER) + " |", "| " + " | ".join("---" for _ in HEADER) + " |"]
        out += ["| " + " | ".join(cell.replace("|", "/") for cell in row) + " |" for row in rows]
        must = []
        for promise in marked:
            row = next((row for row in rows if row[2] == promise), None)
            short = [] if row else ["it is not a promise in test.py"]
            if row and row[4] != "pass":
                short.append("its check fails")
            if row and (row[7] != "None" or row[5].startswith("0 of")):
                short.append(f"{row[5]} breaks caught")
            if row and row[8] != "None":
                short.append("it has an open gap")
            must.append(f"{promise}: " + (f"not covered ({', '.join(short)})" if short else "covered"))
        out += ["", "## Must never break", ""] + [f"- {line}" for line in must or ["None"]]
        out += ["", "## Older checks changed in this run", ""] + [f"- {line}" for line in older or ["None"]]
        out += ["", "## Checks to cut or merge", ""] + [f"- {line}" for line in proposals or ["None"]]
        out += ["", "## Gaps that belong to no single promise", ""] + [f"- {text}" for text in general or ["None"]]
        out += ["", "## Faults that are not fixed", ""]
        out += [f"- Gap {cells[0]}, {cells[2]}, {state}: {cells[1]}" for wanted in count for state, cells in faults if state == wanted] or ["- None"]
        out += ["", "## Weak checks open on promises this run changed", ""] + [f"- {line}" for line in weak_open or ["None"]]
        (ROOT / "TESTED.md").write_text("\n".join(out) + "\n", encoding="utf-8", newline="\n")
    print(f"Promises with a check: {sum(1 for row in rows if row[4] != 'no check')} of {len(rows)}. "
          f"Breaks caught: {caught} of {tried}. Open gaps: {len(open_gaps)}.")
    for name in key:
        for what in missed[name]:
            print(f"  missed by {name}: {what}")


if __name__ == "__main__":
    main()
