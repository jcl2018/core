"""Break each promise on purpose and see whether its check notices.

    python breaks.py
    python breaks.py PATH      the planted faults of another repo, from its tests/faults.json

Runs every check once on the repo as it is. Then it copies the repo, makes one
break, runs only the check of the promise the break is aimed at on the copy and
records whether that check failed. Then writes
TESTED.md: every promise with its check, the last result on the real files, the
breaks caught and missed, and the open gaps, which are the open issues of the
repo on GitHub. It also keeps the numbers of the tests of this run, next to its
report. When GitHub does not answer it stops and leaves TESTED.md as it is.
"""
import ast
import contextlib
import hashlib
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, wait
from datetime import datetime
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).parent
P, C, T, G, S, N, L, A, M, K = "PRINCIPLES.md", "CLAUDE.md", "runs/TEMPLATE.md", "page.py", "TESTS.md", "run.py", "human-doc/3-guardrails.md", "loop/scripts/adopt.py", "machine.py", "schedule/task.py"
H1, H2 = "human-doc/1-your-control.md", "human-doc/2-the-loop.md"
MORE = ["tests/adopt.py", "tests/machine.py", "tests/control.py"]  # the checks that are not in test.py
TESTS, TESTED_BY_THEM = ["test.py", "breaks.py", *MORE], ["PRINCIPLES.md", "TESTS.md", "CLAUDE.md", "page.py", "run.py", "runs/TEMPLATE.md", H1, H2, L, A, M, K]
MINE = "runs/2026-12-25-findings-become-runs.md"  # a report with the pictures of its run and the answer of the gate
BACK = "runs/2026-12-24-flowchart-and-decision-table.md"  # a finished report of a run that went back to step 4
R = "runs/2026-12-24-status-printout.md"  # a finished report to break
NEW = "runs/2026-12-25-one-live-page-and-automatic-shipping.md"  # a finished report that says what was delivered
THIS = "runs/2026-12-25-two-kinds-of-guardrails.md"  # a report with the lines of the message at step 7 and the short list
HEADER = ["Group", "#", "Promise", "Check", "Last result", "Breaks caught", "Shown to fail by", "Missed", "Open gaps"]


def SKIP(folder, names):
    """What a copy leaves out: git, and the pages that core makes. A folder called pages in another repo is part of it."""
    return {".git", "__pycache__", *(["pages"] if Path(folder).resolve() == ROOT.resolve() else [])} & set(names)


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


def put(name, text):
    """Write a file of the copy, whether it is there or not."""
    return lambda root: (root / name).write_text(text, encoding="utf-8", newline="\n")


def in_step(n, how):
    """Apply a change to the section of one step of a report."""
    def whole(text):
        match = re.search(rf"^## Step {n}\. [^\n]*\n(.*?)(?=^## |\Z)", text, re.M | re.S)
        return text[:match.start(1)] + how(match.group(1)) + text[match.end(1):] if match else text
    return whole


def and_written(edit):
    """The edit, and then the table of all promises written again, so that only what is wrong in it can give the fault away."""
    def after(root):
        edit(root)
        subprocess.run([sys.executable, str(root / "test.py"), "promises"], check=True, capture_output=True)
    return after


def both(*edits):
    def edit(root):
        for one in edits:
            one(root)
    return edit


def shipped_unasked(body):
    """Make a step 10 section say the run was shipped, with a pull request."""
    body = re.sub(r"(\*\*What happened:\*\*)[^\n]*", r"\1 Ran /gstack-ship.", body)
    return re.sub(r"(\*\*Pull request:\*\*)[^\n]*", r"\1 https://github.com/someone/core/pull/1", body)




# ---- the breaks: the check each is aimed at, what is broken, and the edit ---

AT_7 = both(sub(THIS, r"^- \*\*Now at:\*\* [^\n]*", "- **Now at:** Step 7. Real run (made up)"),  # the words at its end are there so that this always changes something
            sub(THIS.replace(".md", ".numbers.json"), '"at": "[^"]*"', '"at": "9999-12-31T00:00:00+00:00"'))  # and the folder belongs to that run

BREAKS = [
    ("c_folder", "the file on Charlie's control is missing", drop(H1)),
    ("c_folder", "a fourth file lies in Charlie's folder", put("human-doc/4-more.md", "# More\n")),
    ("c_folder", "a file of Charlie's grows too long to read", add(H2, "\nword" * 700)),
    ("c_folder", "a rule on Charlie's control stands in a second place", add(S, "\nOnly your yes changes a file in this folder.\n")),
    ("c_folder", "Claude's rules say again in other words what Charlie controls", add(P, "\nCharlie controls what is promised.\n")),
    ("c_folder", "the rule that a promise may stay broad gets lost", swap(H1, "A promise may stay broad.", "")),
    ("c_folder", "the rule on what went wrong is no longer in the loop", swap(H2, "For a bug it also says what went wrong, and why no test case caught it.", "Claude fixes it.")),
    ("c_folder", "the guardrails do not say that Claude asks first every time", swap(L, "Claude asks first, every time.", "Claude decides.")),
    ("c_folder", "the rule on asking first stands in the first principle again", add(H1, "\nClaude asks first, every time.\n")),
    ("c_folder", "the rules on self-improvement leave their part of the loop", swap(H2, "## Self-improvement", "## More")),
    ("c_folder", "the picture of the loop is gone", drop("human-doc/loop.svg")),
    ("c_folder", "the file on the loop does not show its picture", swap(H2, "](loop.svg)", "](more.svg)")),
    ("c_folder", "the picture gives Charlie's yes to Claude", swap("human-doc/loop.svg", '<g class="you"><rect x="36" y="363" width="146" height="46" rx="8"', '<g class="claude"><rect x="36" y="363" width="146" height="46" rx="8"')),
    ("c_folder", "the picture has no way from the verdict into self-improvement", swap("human-doc/loop.svg", "M109 698V720", "M109 698V702")),
    ("c_folder", "in the picture a bug does not go back to the tests", swap("human-doc/loop.svg", "tests are added, back to 4", "tests are added, back to 3")),
    ("c_folder", "in the picture the arrow of a bug leads to another step", swap("human-doc/loop.svg", "H24V491.5H34", "H24V386H34")),
    ("c_folder", "in the picture the arrow of a new want is gone", sub("human-doc/loop.svg", r'<path class="way back" d="M36 \d+H10V[^>]*/>', "")),
    ("c_folder", "a step has another name in the picture", swap("human-doc/loop.svg", "6 Real run", "6 Ship")),
    ("c_folder", "the picture gives the colours to the wrong hands", swap("human-doc/loop.svg", ">You</text>", ">Claude</text>")),
    ("c_folder", "the picture says that Claude may build before the yes", swap("human-doc/loop.svg", "or no: back to 2", "Claude may build first")),
    ("c_folder", "the picture does not say when a run goes into self-improvement", swap("human-doc/loop.svg", ">not right</text>", "></text>")),
    ("c_folder", "in the picture right and not right change places", both(swap("human-doc/loop.svg", ">not right<", ">left<"), swap("human-doc/loop.svg", ">right<", ">not right<"), swap("human-doc/loop.svg", ">left<", ">right<"))),
    ("c_folder", "the picture gives a part of self-improvement to the wrong hands", swap("human-doc/loop.svg", "Claude names the closest one and asks you", "you name the closest one and ask Claude")),
    ("c_folder", "in the picture the way back from a correction is gone", sub("human-doc/loop.svg", r'<path class="way back" d="M36 \d+H24"/>', "")),
    ("c_folder", "in the picture a new promise leaves self-improvement at the words on a missing part", swap("human-doc/loop.svg", "M36 1109H10V", "M36 1090H10V")),
    ("c_folder", "the picture leaves out why no test case caught a bug", swap("human-doc/loop.svg", "Claude also says why no test case caught it", "Claude fixes it")),
    ("c_folder", "the picture of the loop cannot be shown", swap("human-doc/loop.svg", "</svg>", "")),
    ("c_folder", "the way back of a broken promise gets lost", swap(H2, "shows them failing, and builds: back to step 4.", "and builds.")),
    ("c_folder", "the rule on new and stricter test cases gets lost", swap(H1, "New and stricter test cases need no yes.", "")),
    ("c_folder", "the tests principle points to the wrong file on self-improvement", swap(S, "`human-doc/2-the-loop.md`", "`human-doc/1-your-control.md`")),
    ("c_folder", "the picture does not say that no test case goes without a yes", swap("human-doc/loop.svg", "No test case goes or gets weaker without your yes.", "Some test cases go.")),
    ("c_folder", "a yes to the picture of the loop counts for its text", swap("tests/control.py", "|loop" + "\\.svg)`:", ")`:")),
    ("c_folder", "the old list of guardrails is back at the top", put("GUARDRAILS.md", "# The guardrails\n")),
    ("c_folder", "a file of Charlie's may change without being named", swap("tests/control.py", "    if left:\n" + "        return f\"a file of", "    if False:\n        return f\"a file of")),
    ("c_folder", "a file of Charlie's may ship without the yes to its text", swap("tests/control.py", "    for name in changed if " + "at_step(report) >= 7 else []:", "    for name in []:")),
    ("c_bug", "a bug can be written down without why no test case caught it", swap(N, 'if kind == "fault" and ' + "not re.search", 'if False and not re.search')),
    ("c_bug", "the report form has no place for what went wrong", swap(T, "## What went wrong", "## Notes")),
    ("c_bug", "the page does not tell what went wrong", swap(G, '("What went ' + 'wrong", ["What', '("Nowhere", ["What')),
    ("c_bug", "a bug may be fixed without a word on it", swap("tests/control.py", "    if not rows and " + "re.search(", "    if False and re.search(")),
    ("c_gone", "the script does not see a test case that was taken out", swap("breaks.py", "        if not " + "called[name]:", "        if False:")),
    ("c_gone", "the script does not see a test case that got weaker", swap("breaks.py", "if as_now.get(what) and " + "as_now[what] not in caught]:", "if False]:")),
    ("c_gone", "the script does not see a planted fault that was taken off", swap("breaks.py", "if called.get(name) and " + "not as_now[what]]", "if False]")),
    ("c_gone", "every changed test case asks for a yes, also a stricter one", swap("breaks.py", "        if not " + "called[name]:", "        if not called[name] or old_tests != new_tests:")),
    ("c_gone", "the table does not list what needs Charlie's yes", swap("TESTED.md", "## Test cases that need Charlie's yes", "## Other", every=True)),
    ("c_gone", "a run finishes with a test case gone that Charlie was not shown", swap("tests/control.py", "        if row is " + "None:\n            return", "        if row is None:\n            continue\n            return")),
    ("c_gone", "a run finishes with a test case gone without Charlie's yes", swap("tests/control.py", " or not YES." + "fullmatch(row[4]):", ":")),
    ("c_gone", "a run of another repo may hide a test case that is gone", swap("test.py", "control.stale_reason(root) or " + "control.going_reason(report, (Path(root)", "control.stale_reason(root) or (lambda *_: None)(report, (Path(root)")),
    ("c_gone", "a run of another repo may hide a bug that was fixed", swap("test.py", "link_reason, " + "control.bugs_reason,", "link_reason,")),
    ("c_gone", "any quoted word of Charlie's counts as a yes", sub("tests/control.py", r"(?m)^YES = [^\n]*$", "YES = re.compile('.*')")),
    ("c_gone", "a yes that is taken back still counts", swap("tests/control.py", "not YES." + "fullmatch(row[4]):", "not YES.match(row[4]):")),
    ("c_gone", "a run of core is merged before its clean-up", swap("test.py", "blocked(ROOT) or " + "(None if other_repo(ROOT) else control.open_reason(branch))", "blocked(ROOT)")),
    ("c_gone", "a run is merged from a branch that is no run", swap("tests/control.py", 'if not branch.startswith("run/") ' + "or not report.exists():", "if not report.exists() and branch.startswith('run/no'):")),
    ("c_gone", "a test case may change after the planted faults were tried", swap("tests/control.py", "return None if sign == " + "script.tests_now(home) else", "return None if True else")),
    ("c_gone", "a test file with a name of its own is not part of the sign", swap("breaks.py", 'or name == "breaks.py" or ' + "name in named)", 'or name == "breaks.py")')),
    ("c_gone", "a run of another repo is merged without a table of what is tested", swap("test.py", "control.stale_reason(root) " + "or control.going_reason", "control.going_reason")),
    ("c_gone", "a weaker test case of another repo is not listed", swap("breaks.py", "        elif what not in now and " + "f", "        elif False and f")),
    ("c_gone", "a new promise starts with no planted fault counted", swap("breaks.py", "0 of {sum(fault[0]" + " == name for fault in BREAKS)}", "0 of 0")),
    ("m_waits", "a try of the pass writes into the real table of what is tested", swap("breaks.py", "    table = ROOT" + ' / "TESTED.md"', '    table = Path(__file__).resolve().parent / "TESTED.md"')),
    ("c_gone", "a new promise needs two passes over the planted faults", swap("breaks.py", "table.write_text(with_rows" + "(table.read_text", "table.write_text((lambda text, _promises: text)(table.read_text")),
    ("c_gone", "the pass does not compare the test cases at all", swap("breaks.py", "going = lost_" + "cases(old_tests", "going = [] and lost_cases(old_tests")),
    ("c_gone", "an aborted run of core is merged", swap("tests/control.py", "<= 11 and not " + "over else", "<= 11 else")),
    ("c_promises", "a promise is missing from the table of all promises", sub("human-doc/promises.md", r"^\| Shipping \| 2 \|[^\n]*\n", "")),
    ("c_promises", "a promise stands in the table in other words", swap("human-doc/promises.md", "it holds all its promises", "it holds most of its promises")),
    ("c_promises", "a topic stands under another principle than it belongs to", and_written(both(swap("test.py", '"The tests", ' + '"Shipping", ', '"The tests", '), swap("test.py", '["The guardrails", ' + '"This computer"]', '["The guardrails", "Shipping", "This computer"]')))),
    ("c_promises", "Charlie's control stands under the loop", and_written(both(swap("test.py", '["Your control", "The principles ' + 'file, 7", ', '["The principles file, 7", '), swap("test.py", '["The principles file", "The run ' + 'report"', '["Your control", "The principles file", "The run report"')))),
    ("c_promises", "a promise without a principle is left out quietly", swap("test.py", "            if names.count(name) " + "!= 1:\n", "            if name not in under:\n                continue\n            if names.count(name) != 1:\n")),
    ("c_promises", "the guardrails on this computer stand under the loop", and_written(both(swap("test.py", '"Other ' + 'repos"]),', '"Other repos", "This computer"]),'), swap("test.py", '["The guardrails", ' + '"This computer"]', '["The guardrails"]')))),
    ("c_promises", "a promise may stand twice", swap("test.py", " or [promise for promise in words " + "if words.count(promise) > 1]", "")),
    ("c_promises", "a name without a promise may stand under a principle", swap("test.py", "if wrong := [name for name in names " + "if not under[name]] or ", "if wrong := ")),
    ("c_promises", "a topic may stand under two principles", swap("test.py", "if names.count(name) " + "!= 1:", "if names.count(name) < 1:")),
    ("c_promises", "the promises under a principle are not sorted by topic", and_written(swap("test.py", "for name in topics for row in " + "under[name])", "for row in sorted((row for name in topics for row in under[name]), key=lambda row: row.split(' | ')[1]))"))),
    ("c_promises", "the principles have other names than in Charlie's files", and_written(swap("test.py", '("The third principle: ' + 'the guardrails", [', '("The third principle: the limits", ['))),
    ("c_promises", "a promise gets other words because it moves", and_written(swap("test.py", "{promise.replace(" + "'|', '/')} |\\n", "{promise.replace('|', '/').rstrip('.')} |\\n"))),
    ("c_promises", "somebody writes into the table by hand", swap("human-doc/promises.md", "# All promises", "# Some promises")),
    ("c_promises", "a new session is not told how the table is kept", swap(C, "run `python test.py " + "promises`", "write it by hand")),
    ("c_promises", "the command does not write the table", swap("test.py", "path.write_text(promise_table()" + ', encoding="utf-8", newline="\\n")', "promise_table()")),
    ("c_promises", "a run of another repo is merged without a look at its table", swap("test.py", "control.sorted_reason,\n              " + "functools.partial(control.list_reason, root))", "control.sorted_reason)")),
    ("c_promises", "another repo may keep a second list", swap("tests/control.py", "    if " + "second:", "    if False:")),
    ("c_promises", "a second list with another name goes unseen", swap("tests/control.py", " and " + "table_rows(look(name)))]", " and False)]")),
    ("c_promises", "a promise stands twice in the table of another repo", swap("tests/control.py", "    if len(now) != " + "len(set(now)):", "    if False:")),
    ("c_promises", "a table that is hidden from git counts", swap("tests/control.py", "    if LIST not in " + "here:", "    if False:")),
    ("c_promises", "a new promise of another repo need not be in its table", swap("tests/control.py", 'if mark != "Dropped" and ' + "promise not in now), None):", "if False), None):")),
    ("c_promises", "a dropped promise of another repo stays in its table", swap("tests/control.py", "        if promise in now and " + "any(", "        if False and any(")),
    ("c_promises", "another repo gets a promise that Charlie was not shown", swap("tests/control.py", 'if (before or git("ls-tree", ' + "main", 'if False and (before or git("ls-tree", main')),
    ("c_promises", "a promise of another repo disappears quietly", swap("tests/control.py", "        if promise not in now and " + "not ends:", "        if False:")),
    ("c_promises", "a promise of another repo gets other words without its old ones", swap("tests/control.py", "    covers = lambda new, old, promise: " + "all(", "    covers = lambda new, old, promise: True or all(")),
    ("c_promises", "nothing is compared when a list has just moved", swap("tests/control.py", 'if name.lower() == ' + '"promises.md"), "")', 'if False), "")')),
    ("c_promises", "a row with a cell too few goes unseen", swap("tests/control.py", "    if odd := " + "next(", "    if False and next(")),
    ("c_promises", "a line of an old list with no table disappears quietly", swap("tests/control.py", "    if lost := next(" + "(piece for", "    if False and next((piece for")),
    ("c_promises", "a promise is marked as unchanged although it is new", swap("tests/control.py", "    if wrong := " + "next(", "    if False and next(")),
    ("c_promises", "nobody is told that the table of a repo is empty", swap(A, "    if not done and not lists:", "    if False:")),
    ("c_promises", "a promise of core gets other words and is not named", swap("tests/control.py", "        if promise not in [one for _topic, one " + "in then] and not", "        if False and not")),
    ("c_promises", "a repo that adopts core gets no table", swap(A, 'moves = b"" if lists == [LIST] else', 'moves = b"" if not lists or lists == [LIST] else')),
    ("c_promises", "adopting leaves the old list where it was", swap(A, 'f"D {lists[0]}\\n" if lists', '"" if lists')),
    ("c_promises", "adopting overwrites the list that a repo has", swap(A, "raw=True) if lists else EMPTY", "raw=True) if False else EMPTY")),
    ("c_promises", "a repo with two lists adopts core", swap(A, "        if len(lists) > 1:", "        if False:")),
    ("c_promises", "a list that is in no commit is left behind", swap(A, "        if not lists and any(", "        if False and any(")),
    ("c_promises", "the promises of another repo need not be sorted", swap("tests/control.py", "    if len(topics) != " + "len(set(topics)):", "    if False:")),
    ("c_promises", "the table of another repo changes without Charlie's yes", swap("tests/control.py", "    return human_reason(report, " + "changed_here(root))", "    return None")),
    ("c_promises", "nobody is told which files name the old place of the list", swap(A, "    if not done and named:", "    if False:")),
    ("a_drive", "the chat does not hear in which repo a run is", swap(N, 'print(message(text, words[1], before, HOME.name ' + 'if HOME else "", str(', 'print(message(text, words[1], before, "", str(')),
    ("a_drive", "a run in another repo leaves a step without a word on its skills", swap(N, '(report.resolve().parent.parent / ".git").exists() and ' + 'step not in ("stopped"', '(report.resolve().parent.parent / "run.py").exists() and step not in ("stopped"')),
    ("a_drive", "a file of core's lies next to the table in another repo", swap("loop/scripts/adopt.py", 'moves + b"done', 'moves + b"M 100644 inline human-doc/2-the-loop.md\\ndata 2\\nx\\n\\n" + b"done')),
    ("p1", "the guardrails stand in the detailed rules again", add(P, "\n## The guardrails\n")),
    ("c_gone", "a check with another name counts as gone", swap("breaks.py", "name if name in kept else " + "named.get(text)", "name if name in kept else None")),
    ("a_drive", "the pass over another repo forgets which test cases got weaker", swap("breaks.py", "going = lost_elsewhere(old, at_last_run" + '("TESTED.md", home) or "", faults,', 'going = lost_elsewhere(old, "", faults,')),
    ("c_bug", "a bug that Claude fixed can stay out of the report", swap("tests/control.py", 'told = at_step(report) < 6 or ' + 'NO_BUG in', 'told = True or NO_BUG in')),
    ("c_bug", "a way back to step 5 needs no word on the bug", swap("tests/control.py", 're.search(r"back to ' + '[45]"', 're.search(r"back to 4"')),
    ("c_bug", "an empty line on why no test case caught it is enough", swap(N, "{WHY_MISSED}[^" + "\\w\\n]*", "{WHY_MISSED}\\W*")),
    ("c_folder", "a changed file of Charlie's is not found", swap("tests/control.py", 'return sorted(set(told.split("\\n")) ' + '- {""})', "return []")),
    ("c_folder", "the report of the open run is not found", swap("tests/control.py", 'return path.read_text(encoding="utf-8") if path ' + 'and path.exists() else ""', 'return ""')),
    ("c_folder", "the page does not show which of Charlie's files change", swap(G, "<h2>Your files " + "that change</h2>\\n  <p>{rich(files)}</p>", "")),
    ("c_folder", "a rule on who may skip a step stands in the detailed rules again", swap(P, "A skipped step says why, with Charlie's words.", "A step is skipped only on Charlie's word.")),
    ("p5", "a limit stands in the file on the loop", swap(H2, "Several runs can be open at the same time.", "At most 9 runs can be open at the same time.")),
    ("c_bug", "a bug that Claude finds needs no failing check", swap(S, "A fault that Charlie or Claude finds and the checks missed", "A fault that Charlie finds and the checks missed")),
    ("c_gone", "the page does not show the test cases that go", swap(G, 'told_part(report) + ' + 'delivered_part(', "delivered_part(")),
    ("c_folder", "the rules on tests let Claude delete a test case alone", add(S, "\nClaude may delete a test case that catches no break.\n")),
    ("c_folder", "the detailed rules let Claude drop a promise alone", add(P, "\nClaude may drop a promise.\n")),
    ("c_folder", "a new session is not told to ask before a test case goes", swap(C, "show it to Charlie first and wait for the yes", "write it in the report")),
    ("c_gone", "an answer that is only a no counts as a yes", swap("tests/control.py", "(?:no|nope|not yet|" + "not now|never|don.t|his words", "(?:his words")),
    ("c_gone", "a yes to one change of a test case counts for another one", swap("tests/control.py", 'if name.replace("|", "/") ' + "in row[0]), None)", 'if name.split(": ", 1)[1].split(" (")[0] in row[0]), None)')),
    ("c_gone", "two test cases can be merged without a word", swap("breaks.py", "elif called[name] != name and (" + "called[name] in then or one[called[name]] > 1) or left", "elif left")),
    ("c_gone", "a test case can be emptied when another one catches its planted faults", swap("breaks.py", " > 1) or left and " + "left <= caught and not left & set(now.get(called[name], [])):", " > 1):")),
    ("c_gone", "a run finishes although there was nothing to compare the test cases with", swap("tests/control.py", 'if name.startswith("Unk' + 'nown"):', "if False:")),
    ("c_gone", "a local main with work of its own counts as the last finished run", swap("breaks.py", 'for name in ("origin/main", ' + '"main") if not', 'for name in ("main", "origin/main") if not')),
    ("c_gone", "without a local main nothing is compared", swap("breaks.py", 'for name in ("origin/main", ' + '"main") if not', 'for name in ("main",) if not')),
    ("c_gone", "nobody says that a run was compared with itself", swap("breaks.py", 'and more" if ' + 'held else ""', 'and more" if False else ""')),
    ("c_gone", "a line of the table can be taken out by hand", swap("tests/control.py", "if told and " + "script.signed(told) != told:", "if False:")),
    ("c_gone", "a deleted test of another repo goes unseen", swap("breaks.py", "for text in old.values()), Counter()) " + "- left)]", "for text in old.values()), Counter()) - left if False)]")),
    ("c_gone", "a skipped test of another repo goes unseen", swap("breaks.py", "(?!(?:skip|" + "todo)\\b)", "")),
    ("c_gone", "a test of another repo that a line above it skips goes unseen", swap("breaks.py", "@[\\w.]*\\b" + "skip", "@[\\w.]*\\bnever")),
    ("c_gone", "a test file of another repo that is skipped as a whole goes unseen", swap("breaks.py", '^pytestmark' + '\\s*=', '^never\\s*=')),
    ("c_gone", "a deleted test in a file that is only sometimes skipped goes unseen", swap("breaks.py", "pytest\\.mark" + "\\.skip\\b", "pytest\\.mark\\.skip")),
    ("c_gone", "a test that tries the word skip counts as switched off", swap("breaks.py", "@[\\w.]*\\b" + "skip", "@[^\\n]*\\bskip")),
    ("c_gone", "a test that is skipped over several lines goes unseen", swap("breaks.py", "(?:\\([^()]" + "*\\))?[^\\n]*\\n", "[^\\n]*\\n")),
    ("c_gone", "a test file with an accent in its name can change unseen", swap("breaks.py", '"core.quotepath=false", ' + '"ls-files"', '"core.quotepath=true", "ls-files"')),
    ("c_gone", "a yes that begins with a word such as no problem is refused", swap("tests/control.py", 'his words|their words)' + '\\W*["\\u201d])', 'his words|their words)\\b)')),
    ("c_folder", "a yes is lost when the line names another file of Charlie's", swap("tests/control.py", "svg)`" + ":", "svg)`")),
    ("c_gone", "a test of another repo that is commented out goes unseen", swap("breaks.py", "(?m)^[ \\t]*(?:#|//|" + "\\*).*$", "(?m)^never$")),
    ("c_gone", "a second test with the same name hides a deleted one", swap("breaks.py", "Counter()) - left)]\n    return out", "Counter()) - left if one not in left)]\n    return out") if False else swap("breaks.py", "for one in sorted(sum((named(text) for text in " + "old.values()), Counter()) - left)]", "for one in sorted(sum((named(text) for text in old.values()), Counter()) - left) if one not in left]")),
    ("c_gone", "a deleted test file with an accent in its name goes unseen", swap("breaks.py", '"-c", "core.quotepath=' + 'false", *words], capture_output=True, text=True, encoding="utf-8", errors', '*words], capture_output=True, text=True, encoding="utf-8", errors')),
    ("c_gone", "a file such as latest.json counts as a test file", swap("breaks.py", "(?i)(?:^|[/._-])(?:tests?" + "\\d*|", "(?i)test|(?:^|[/._-])(?:tests?\\d*|")),
    ("c_gone", "two test cases can be merged into one with a new name", swap("breaks.py", "(called[name] in then or " + "one[called[name]] > 1)", "called[name] in then")),
    ("c_gone", "a deleted test file without names goes unseen", swap("breaks.py", "for name, text in old.items() if " + "name not in here and", "for name, text in old.items() if False and")),
    ("c_gone", "a run of another repo is merged without a look at its deleted tests", swap("test.py", "    if reason := control." + "going_reason(report, ", "    if False and control.going_reason(report, ")),
    ("c_gone", "a changed spec file of another repo is no test file", swap("breaks.py", "conftest|" + "specs?)", "conftest)")),
    ("c_folder", "a yes to one of Charlie's files counts for another one", swap("tests/control.py", "    for name in changed if " + "at_step(report) >= 7 else []:", "    for name in changed[-1:] if at_step(report) >= 7 else []:")),
    ("c_folder", "a file that waits for Charlie ships with the yes to another one", swap("tests/control.py", 'return re.split(r"`' + '(?:\\d-[\\w-]+\\.md|promises\\.md|loop\\.svg)`:", ', 'return re.split(r"never", ')),
    ("c_folder", "a no to one of Charlie's files passes when another file is named first", swap("tests/control.py", "said.partition(f\"`{name}" + "`:\")", "said.partition(name)")),
    ("c_folder", "without a local main a changed file of Charlie's goes unseen", swap("tests/control.py", 'git("merge-base", compares()' + '.last_main(home) or "HEAD", "HEAD")', 'git("merge-base", "main", "HEAD")')),
    ("c_folder", "a rule in other words lets Claude delete a test case", add(S, "\nDelete a test case that catches no break; no yes is needed for it.\n")),
    ("c_bug", "any word says that a test case failed before the fix", swap("tests/control.py", "if empty or any(" + "not FAILED.match(row[3]) for row in rows):", "if empty:")),
    ("c_bug", "three ways back written as a number count as one", swap("tests/control.py", 'int((re.match(r"' + '\\d+", word) or ["1"])[0])', "1")),
    ("c_bug", "a run that went back three times tells about one bug", swap("tests/control.py", "if len(rows) < " + "back else None", "if False else None")),
    ("p8", "a new session only notes a promise that can't be fully kept", swap(C, "ask with the next message to him; if he", "just note it; if he")),
    ("p8", "the detailed rules only note a promise that can't be fully kept", swap(P, "is a question for Charlie. Claude asks at Charlie's next turn", "is noted in the report. Claude tells it at step 7")),
    ("p1", "the top heading no longer names the first principle", swap(H2, "# The second principle: the loop", "# The loop")),
    ("p1", "a section on the guardrails is added to the file", add(H2, "\n## The guardrails\n\nStop when a limit is reached.\n")),
    ("p2", "a skill stands beside the wrong step in the picture", both(swap("human-doc/loop.svg", ">write-spec<", ">x<"), swap("human-doc/loop.svg", ">testing-strategy<", ">write-spec<"), swap("human-doc/loop.svg", ">x<", ">testing-strategy<"))),
    ("p2", "a skill is missing in the picture", sub("human-doc/loop.svg", r'<g class="eng">[^\n]*>tech-debt<[^\n]*\n', "")),
    ("p2", "the picture shows a skill that Claude does not use", swap("human-doc/loop.svg", ">debug<", ">guess<")),
    ("p2", "the picture says of a skill that it runs only sometimes", sub("human-doc/loop.svg", r'(>code-review</text><text[^>]*>)every run', r"\1if you like")),
    ("p2", "a skill has the colour of another plugin", sub("human-doc/loop.svg", r'<g class="pm">(<circle[^\n]*>write-spec<)', r'<g class="eng">\1')),
    ("p2", "the picture gives the colours of the plugins other names", swap("human-doc/loop.svg", ">Product Management</text>", ">Management</text>")),
    ("p2", "the picture does not say that the yes is Charlie's alone", sub("human-doc/loop.svg", r"No skill here\. This is your decision\.", "write-spec decides.")),
    ("p2", "the picture does not say what follows a correction", swap("human-doc/loop.svg", "Then debug finds the cause at step 4.", "Then Claude goes on.")),
    ("p2", "a word stands outside the picture", swap("human-doc/loop.svg", 'x="300" y="43"', 'x="900" y="43"')),
    ("p2", "the flowchart sends the next run past the yes", swap(H2, "    next --> goal\n", "    next --> goal\n    next --> build\n")),
    ("p2", "an arrow of another kind leads past the yes", swap(H2, "    next --> goal\n", "    next --> goal\n    goal ==> build\n")),
    ("p2", "a loose word in the picture says that a step may be skipped", swap("human-doc/loop.svg", "</svg>", '<text x="300" y="60">Claude may skip step 3</text></svg>')),
    ("p2", "the flowchart shows a skill at another step", both(swap(H2, "<br/>code-review, /review", "<br/>/review"), swap(H2, "<br/>write-spec, ", "<br/>write-spec, code-review, "))),
    ("p2", "the flowchart leaves out self-improvement", sub(H2, r"(?m)^    +better[^\n]*\n", "", 4)),
    ("c_folder", "in the picture a fault at step 5 does not go into self-improvement", sub("human-doc/loop.svg", r'<path class="way" d="M150 [^\n]*\n', "")),
    ("c_folder", "in the picture a correction does not go into self-improvement", sub("human-doc/loop.svg", r'<path class="way" d="M129 [^\n]*\n', "")),
    ("p2", "the flowchart leaves out that a fault goes into self-improvement", sub(H2, r"(?m)^    evidence --[^\n]*better\n", "")),
    ("c_folder", "a box that belongs to nobody stands in the picture", swap("human-doc/loop.svg", "</svg>", '<g class="other"><rect x="300" y="400" width="90" height="20"/><text x="310" y="410">Claude may skip step 3</text></g></svg>')),
    ("c_folder", "a skill that belongs to nobody stands in the picture", swap("human-doc/loop.svg", "</svg>", '<g class="other"><circle cx="214" cy="386" r="4"/><text x="224" y="386">write-spec</text></g></svg>')),
    ("p2", "the flowchart leaves out the choice of the next run", swap(H2, "    ship --> next\n", "")),
    ("p2", "the file on the loop does not say that Claude only offers the skills outside the steps", swap(H2, "only offers them", "also runs them")),
    ("h3", "a skill of every run is no longer named", sub(P, r"(?m)^\| 2\. Promises \| `write-spec`[^\n]*\n", "")),
    ("h3", "a skill runs at another step", swap(P, "| 8. Clean-up | `tech-debt`", "| 9. Ship | `tech-debt`")),
    ("h3", "a skill of every run runs only sometimes", swap(P, "| `deploy-checklist` | Engineering | every run |", "| `deploy-checklist` | Engineering | when there is time |")),
    ("h3", "a skill may decide for Charlie", swap(P, "decides nothing for Charlie", "may decide for Charlie")),
    ("h3", "a text for others goes out without Charlie's word", swap(P, "goes to nobody without Charlie's word.\n- **In the chat.**", "goes out.\n- **In the chat.**")),
    ("h3", "the template has no place for the skills of a step", sub(T, r"(?m)^- \*\*Skills:\*\* <tech-debt[^\n]*\n", "")),
    ("h3", "a run leaves a step although one skill is left out", swap(N, "words = [words for one, words in told " + "if one == name]", "words = [words for one, words in told if one == name] or ['found-it']")),
    ("h3", "a report may leave out the place for the skills of one step", swap(N, "in rows if not his " + "else []:", "in rows if told and not his else []:")),
    ("h3", "a step that Charlie skipped still asks for its skills", swap(N, "in rows if not his " + "else []:", "in rows:")),
    ("h3", "a step is skipped without Charlie's words in the report", swap(N, "    if left_out and " + "not his:", "    if False:")),
    ("h3", "the page does not mark what a skill found since the last time", swap("page.py", "for label, items in with_skills(report, n, facts) " + "for item", "for label, items in facts for item")),
    ("h3", "the page shows the skills of the last pass only", swap("page.py", "for label, items in " + "used]", "for label, items in used[-1:]]")),
    ("h3", "a skill that was skipped counts as one that ran", swap(N, 'not re.match(r"(?i)(found|not run)' + '\\b(?! ', 'not re.match(r"(?i)()(?! ')),
    ("h3", "a skill that did not run needs no reason", swap(N, '(found|not run)' + '\\b(?! \\.\\.\\.).*\\w"', '(found|not run)\\b(?! \\.\\.\\.)"')),
    ("h3", "a run goes on without the skill of every run", swap(N, 'if when == "every run" and ' + "not back and", 'if False and')),
    ("h3", "the words of the form count as what a skill found", swap(N, '\\b(?! \\.\\.\\.).*' + '\\w", words[0]) or "<" in words[0]', '\\b.*\\w", words[0])')),
    ("h3", "a skill may be named twice", swap(N, "if len(words) != 1 " + "or", "if not words or")),
    ("h3", "a skill of another step may be named", swap(N, "    if strange := " + "next(", "    if False and next(")),
    ("h3", "the last pass through a step need not name its skills", swap(N, '(page_script().passes(page_script().field(part, name)) ' + 'or [("", [])])[-1]', '(page_script().passes(page_script().field(part, name)) or [("", [])])[0]')),
    ("h3", "a run from before the skills is held to them", swap(N, '    if "- **Skills:**" not in text or ' + "step not in STEPS:", "    if step not in STEPS:")),
    ("h3", "the page does not show what the skills found", swap("page.py", "with_skills(report, n, " + "steps[n][1])", "steps[n][1]")),
    ("h3", "the report of this run does not name the skills of a step", sub("runs/2026-12-31-loop-with-plugin-skills.md", r"(?m)^- \*\*Skills:\*\* [^\n]*\n", "")),
    ("k_chat", "the script prints nothing for the chat", swap(N, "            print(message(" + "text, words[1]", "            (message(text, words[1]")),
    ("k_chat", "the chat does not hear which skills a step will use", swap(N, "first, rest = page_script().opening(text, repo) " + "+ here,", "first, rest = page_script().opening(text, repo),")),
    ("k_chat", "the chat does not hear what a skill found", swap(N, 'f"{name}: {words}" for name, words in ' + "found_by", 'name for name, words in found_by')),
    ("k_chat", "the chat names a skill that did not run", swap(N, ' if not words.lower().startswith("not run")' + ")", ")")),
    ("k_chat", "the chat does not hear what was done", swap(N, "{'; '.join(told_at(text, step, " + "'In short')[1])}", "ready")),
    ("k_chat", "the chat does not hear what comes next", swap(N, "if before else []), following]" + ")", "if before else [])])")),
    ("k_chat", "at a stop the chat does not say what Charlie has to answer", swap(N, 'here = f" From you: ' + "{page_script()", 'here = "" and f"{page_script()')),
    ("k_chat", "a long text may go into the chat", swap(N, "if len(what_was_done(text, step)) " + "> LONGEST", "if False")),
    ("k_chat", "a run leaves a step without a word for the chat", swap(N, "(left_out := stays_at(" + "text, log, step)):", "(left_out := None):")),
    ("k_chat", "a step may end without what was done", swap(N, '    if not told_at(text, step, ' + '"In short")[1]:', "    if False:")),
    ("k_chat", "the words for the chat are other ones than on the page", swap(N, "first, rest = " + "page_script().opening(text, repo)", 'first, rest = f"Step {step}."')),
    ("k_chat", "a long question is cut in the chat without a word", swap(N, '" … the rest is ' + 'on the page."', '""')),
    ("k_chat", "a run jumps over a step", swap(N, 'if STEPS[str(between)] != ' + '"Correction" and', "if False and")),
    ("k_chat", "a step that Charlie skipped stops the run", swap(N, "not (skipped(text, between)[0] " + "and", "not (False and")),
    ("k_chat", "after a way back the old words count as new", swap(N, "if visit > 1 " + "and", "if False and")),
    ("k_chat", "a run is opened and the chat does not hear it", swap(N, '*([message(text, "1", None, ' + 'HOME.name if HOME else "")]', '*([""]')),
    ("k_chat", "the chat hears that an aborted run goes on", swap(N, "    if " + "reached:\n        here, following", "    if False:\n        here, following")),
    ("k_chat", "the chat does not hear why a run was aborted", swap(N, 'str(last.get("limit")) if ' + 'last["step"] == "aborted" else ""', '"something" if last["step"] == "aborted" else ""')),
    ("k_chat", "a run stops for Charlie without saying what it needs", swap(N, '        if re.match(r"(?i)(nothing|none|waiting|not yet)' + '\\b', '        if re.match(r"(?i)(nothing|none)$')),
    ("k_chat", "a run skips a step without Charlie's words", swap(N, '"[^"]*\\w[^"]*"' + "', short)", "', short)")),
    ("k_chat", "after not right a run goes on to the clean-up", swap(N, 'if STEPS[last] == ' + '"Correction" and', "if False and")),
    ("k_chat", "a step skipped once is skipped again after a way back", swap(N, '*([""] if not ' + "came(between) else [])", '"", "Pass 1"')),
    ("k_chat", "a step that was skipped in the first pass stops the run later", swap(N, "sum(a < n <= b or " + "b == n < a for", "sum(b == n for")),
    ("k_chat", "at step 6 a run asks what it asked at step 3", swap(N, 'stop["step"] != step ' + 'and stop["asks"] == asks', "False")),
    ("k_chat", "the log does not keep what a run asked", swap(N, '        row["asks"] = ' + "page_script()", '        row["asked"] = page_script()')),
    ("k_chat", "the chat cuts a quote that the page shows whole", swap(N, "page_script().passes(page_script().field(" + "part, name))", "page_script().passes(page_script().field(part, name).replace('\"', \"'\"))")),
    ("k_chat", "the offer stands twice, in the last line of a run too", swap(N, '"finished": "you choose ' + 'the next run"', '"finished": "the next run, and for it I can use roadmap-update"')),
    ("k_chat", "the chat does not hear in which other repo a run is", swap(N, "first, rest = page_script().opening(" + "text, repo)", "first, rest = page_script().opening(text)")),
    ("k_chat", "a new session is not told to send the words for the chat", swap(C, "Send the lines that it prints for the chat", "Keep the lines that it prints")),
    ("k_offer", "the status is offered when nobody asked for it", swap(N, 'if status(row) == (where ' + '== "Status")]', "]")),
    ("k_offer", "after a merge in another repo nobody offers the skills", swap("test.py", "        offered()\n        " + 'print(f"See whether', '        print(f"See whether')),
    ("k_offer", "a skill runs outside the steps by itself", swap(P, "One runs only after Charlie's word and never by itself.", "One runs when it fits.")),
    ("k_offer", "the same offer comes again after a no", swap(P, "does not offer them again until the next run is chosen", "offers them again")),
    ("k_offer", "the offer does not say what a skill gives", swap(N, ", {when}: " + "{gives}", ", {when}")),
    ("k_offer", "the offer does not say that it waits for Charlie's word", swap(N, "Each of them runs only after " + "Charlie's word.", "They run now.")),
    ("k_offer", "after a merge nobody offers the skills", swap("test.py", 'load_script("run.py").offer(' + '"Next run")', '""')),
    ("k_offer", "a new session is not told how to offer the skills", swap(C, 'python run.py skills "Self-improvement"', "nothing")),
    ("p2", "step 5 loses its label in the flowchart", swap(H2, '"Step 5: Save the run report and stop"', '"Save the run report and stop"')),
    ("p2", "Claude's lane is renamed in the flowchart", swap(H2, "subgraph CLAUDE", "subgraph HELPER")),
    ("p2", "the arrow from step 4 to step 5 is removed", swap(H2, "    build --> evidence\n", "")),
    ("p3", "step 5 loses its row in the steps table", sub(P, r"^\| 5\. Evidence \| \|[^\n]*\n", "")),
    ("p3", "step 2 no longer says what must hold", swap(P, "| Each line can pass or fail, and no new promise stands for something an old one covers |", "| |")),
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
    ("s2", "the picture of the loop is wider than a phone", swap(G, 'viewBox="0 26 390 488"', 'viewBox="0 26 600 488"')),
    ("s2", "the page no longer draws the arrow from step 4 to step 5", swap(G, '("4-5", "M195 251V336H266", "", 0, 0, ""), ', "")),
    ("s3", "the rule on what a bare yes covers is removed", swap(P, 'A bare "yes" accepts', "A plain yes accepts")),
    ("s3", "a decision in the example table has no reason", swap(P, "| Keep | The first product that runs needs it |", "| Keep | |")),
    ("s4", "the picture of a changed promise no longer shows its old wording", swap(G, 'if old.strip("- "):', "if False:")),
    ("s4", "at step 3 the page no longer draws the promises above the decisions", swap(G, "if drawn and now <= 3 else", "if False else")),
    ("s4", "the page shows what must never happen before what must happen", swap(G, """                  f'<div class="box made"><b>What must happen</b><p>{rich(must)}</p></div>'\n                  f'<div class="box hole"><b>What must never happen</b><p>{rich(never)}</p></div></div>')""", """                  f'<div class="box hole"><b>What must never happen</b><p>{rich(never)}</p></div>'\n                  f'<div class="box made"><b>What must happen</b><p>{rich(must)}</p></div></div>')""")),
    ("s4", "the rule on what each promise shows is removed", swap(P, "each promise shows when it applies", "the promises are a list")),
    ("s4", "a promise of the run report has no picture", sub(NEW, r"^\| 8 \| [^\n]*\n(?=\n## What was delivered)", "")),
    ("s2", "the page no longer shows the facts of a step", swap(G, 'body += "<ul>" + "".join(f"<li>{esc(item)}</li>" for item in items) + "</ul>"', "pass")),
    ("s2", "the page no longer lists the promises at step 2", swap(G, '        if n == 2:\n            body += promises(section(report, "Step 2."), None if fresh else before.get("promises", []))\n', "")),
    ("s2", "the rule that each step shows what happened is removed", swap(P, "what happened at that step in this run", "its name")),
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
    ("p7", "the rule on what Charlie controls is removed", swap(H1, "Claude decides the rest", "Claude does the rest")),
    ("p7", "a new session is not told what Charlie controls", swap(C, "human-doc/1-your-control.md", "human-doc", every=True)),
    ("p7", "a new session need not read what Charlie controls", swap(C, "Read Charlie's principles " + "first: ", "There is no need to read these: ")),
    ("p7", "a new session is told that Claude decides what is promised", add(C, "\nClaude chooses what is promised.\n")),
    ("p7", "a deletion is no longer named as something that can't be undone", swap(L, "a message to somebody else, and a deletion", "and a message to somebody else")),
    ("p8", "Claude only notes a promise that is not fully kept", swap(H1, "asks you before step 6 and doesn't just note it", "notes it for step 6")),
    ("p8", "a new session is not told to ask", swap(C, "has not answered when the run is ready for step 6", "does not answer")),
    ("p8", "the report form has no place for a promise that is not fully kept", swap(T, "Not fully kept:", "Partly:")),
    ("p8", "the checker does not compare what is not covered with the promises", swap(P, "compares what is not covered with the words of each promise", "reads what is not covered")),
    ("p8", "nobody is told how Claude asks before step 6", swap(C, "`python run.py ask` with that question comes instead of step 6", "he hears it at step 6")),
    ("p8", "other repos are not held to Charlie's answer", swap("test.py", "    return half_kept_reason(report)\n", "    return None\n")),
    ("p8", "what the checker found is left out", swap("test.py", "(row[0] in short or ", "(")),
    ("j_background", "the short keys of the older list show in the answer", swap(K, 'KEYS = [r"(?i)\\b(?:sk|', 'KEYS = [r"(?i)\\b(?:zz|')),
    ("j_background", "a password shows in the answer", swap(K, 'run.PRIVATE["a password or a long code"], ', "")),
    ("j_background", "a value without quotes shows in the answer", swap(K, ", *run.adoption().PLAIN]", "]")),
    ("p8", "a report has a promise that is not fully kept and no answer of Charlie", sub(NEW, r"(What was built \| Not covered \|\n[^\n]*\n\| 1 \| [^|\n]*\| [^|\n]*\| )[^|\n]*\|", r"\1Not fully kept: one part is missing |")),
    ("s_delivered", "the page no longer shows what was delivered", swap(G, '    if now < step_no(report, "Real run"):\n        return ""\n    if not rows:', '    if True:\n        return ""\n    if not rows:')),
    ("s_delivered", "the page shows what was delivered before the real run", swap(G, '    if now < step_no(report, "Real run"):\n        return ""\n    if not rows:', "    if not rows:")),
    ("s_delivered", "what was delivered moves below the decisions on the page", swap(G, "@@DELIVERED@@\n@@PROMISES@@\n<section>\n  <h2>What needs Charlie</h2>\n  @@NEEDS@@\n</section>", "@@PROMISES@@\n<section>\n  <h2>What needs Charlie</h2>\n  @@NEEDS@@\n</section>\n@@DELIVERED@@")),
    ("s_delivered", "the template loses the part on what was delivered", swap(T, "## What was delivered", "## Notes")),
    ("s_delivered", "the rule on what was delivered is removed", swap(P, '"What was delivered"', '"The build"', every=True)),
    ("s_delivered", "the run report at step 6 leaves a promise out of what was delivered", sub(NEW, r"^\| 8 \| [^\n]*\n(?=\n- \*\*Totals)", "")),
    ("s_delivered", "a promise in the run report has no new test case", sub(NEW, r"(?:^\| 8 \| [^\n]*\n)+(?=\n\| # \| Promise \| What was built)", "")),
    ("s_delivered", "the new test cases move behind what was built on the page", swap(G, """                  f'<div class="box cases"><b>New test cases</b><ul>{tests or "<li>None</li>"}</ul></div>'  # the test cases come first\n                  f'<div class="box made"><b>What was built</b><p>{rich(made)}</p></div>'\n""", """                  f'<div class="box made"><b>What was built</b><p>{rich(made)}</p></div>'\n                  f'<div class="box cases"><b>New test cases</b><ul>{tests or "<li>None</li>"}</ul></div>'\n""")),
    ("s_delivered", "the page shows what was delivered as one wide table again", swap(G, '<div class="box said">', "<table><tr><td>")),
    ("s_delivered", "the rule that the new test cases come first is removed", swap(P, "the new test cases come first", "the test cases come last")),
    ("s_delivered", "the run report gives no reasons against accepting the build", sub(NEW, r"^- \*\*Against accepting:\*\*[^\n]*\n", "")),
    ("s6", "the guardrails no longer hold the limit on decisions", swap(L, "| Decisions at one stop | 4 decisions |", "| Decisions at one stop | a few |")),
    ("s6", "the limit on decisions is no longer a setting", swap(P, "the limit is a setting kept with the guardrails", "the limit is fixed")),
    ("s7", "Charlie is asked to read the run report", swap(P, "Charlie is never asked to read it", "Charlie reads it at step 7")),
    ("s7", "the steps table has Charlie read the run report at step 6", swap(P, "| Reads the status printout and the real output, says", "| Reads the run report and the real output, says")),
    ("s8", "a run is named by a number", swap(P, "a run is named by its goal", "a run is named by its number")),
    ("s8", "CLAUDE.md numbers a round with a digit", add(C, "- This is round 2 of the work.\n")),
    ("s8", "CLAUDE.md numbers a round in words", add(C, "- This is round two of the work.\n")),
    ("w1", "the table of what is tested is deleted", drop("TESTED.md")),
    ("w1", "a promise loses its row in the table of what is tested", sub("TESTED.md", r"\n\|[^\n]*\|\n(?=\n## )", "\n")),
    ("w2", "no break is aimed at the first promise any more", swap("breaks.py", '("p' + '1",', '("p' + '2",', every=True)),
    ("w2", "the rule of one break at a time is removed", swap(S, "one break at a time", "all breaks at once")),
    ("w2", "a promise's count of breaks caught is removed from the table", sub("TESTED.md", r"\| \d+ of \d+ \|", "| some |")),
    ("w4", "the second reading by the checker is removed from the rules", swap(P, "once more after the last fix", "once", every=True)),
    ("w4", "the page no longer warns that no checker re-read the result", swap(G, "No checker has read this since " + "the last fix", "Checked")),
    ("w4", "the template has no place to say when the checker read", swap(T, "- **Checker:**", "- **Reviewer:**")),
    ("s_new", "an older report loses the line the page needs", sub("runs/2026-12-24-run-report.md", r"- \*\*Now at:\*\*[^\n]*\n", "")),
    ("s_new", "the page no longer says that the numbers on the tests may be old", swap(G, 'if now < step_no(report, "Evidence") ' + 'and entered', 'if False and entered')),
    ("s_delivered", "a test case that failed gets the mark of one that passed", swap(G, '"" if result.lower()' + '.startswith("pass") else " bad"', '""')),
    ("w5", "the page no longer fills in the part on what is tested", swap(G, '"@@TESTED' + '@@", ', '"@@NOTHING@@", ')),
    ("w5", "CLAUDE.md no longer tells a session to run the breaks", swap(C, "breaks.py", "the checks", every=True)),
    ("w5", "the three numbers are removed from the rules", swap(S, "three numbers", "some numbers")),
    ("w6", "the proof that as many breaks are caught after a cut is removed", swap(S, "as many breaks are caught as before", "the tests still pass")),
    ("w6", "the template's clean-up has no place for the breaks caught", swap(T, "- **Breaks caught:**", "- **Tests:**")),
    ("w6", "the script no longer finds a check that catches no break", swap("breaks.py", "if not hit" + ".get(name)]", "if False]")),
    ("c_folder", "CLAUDE.md no longer tells a session to read the tests principle", swap(C, "TESTS.md", "the tests file", every=True)),
    ("c_folder", "the tests principle is deleted", drop(S)),
    ("t2", "a report asks Charlie to decide about a finding", sub(MINE, r"(?s)(## Summary\n.*?)(\n## )", r'\1\n| # | Decision | Claude recommends | Why | Reply |\n| --- | --- | --- | --- | --- |\n| 1 | Accept #7? | Accept | It is small | "accept" |\n\2')),
    ("t2", "a fault outside the promises stops a run again", swap(S, "stops nothing: it becomes an open issue marked \"planned\"", "is put to Charlie", every=True)),
    ("t2", "the table says a fault waits for Charlie", swap("TESTED.md", " planned, ", " waiting for Charlie, ")),
    ("t3", "the script no longer notices that an older check changed", swap("breaks.py", "before[name] != " + "after[name]", "False")),
    ("t3", "the rule lets Claude change the older check instead of the new work", swap(S, "fixes the new work", "changes the older check", every=True)),
    ("t3", "the page no longer lists the older checks that changed", sub(G, r"\n    exceptions \+= bullets\(tested, \"Older checks changed[^\n]*", "")),
    ("c_bug", "the rule that a fault becomes a failing check first is removed", swap(S, "becomes a failing check before it is fixed", "is fixed", every=True)),
    ("c_bug", "a run that went back to step 4 no longer shows a check failing first", change(BACK, in_step(4, lambda body: re.sub(r"Pass 3:[^\n]*", lambda found: found.group(0).replace("fail", "pass"), body)))),
    ("t3", "the break script takes a changed note at the top of a function for a changed check", swap("breaks.py", "node.body = node" + ".body[1:]", "pass")),
    ("t3", "the break script no longer says that it runs on main", swap("breaks.py", 'if branch == ' + '"main":', "if False:")),
    ("t3", "a changed check without an older record is said to catch everything still", swap("breaks.py", "if before is " + "None:", "if before == 0:")),
    ("t5", "the page shows the full table open instead of folded", swap(G, '<details class="' + 'all">', '<details class="all" open>')),
    ("t5", "the page no longer says when the tests outgrew what they test", swap(G, "The tests grew more " + "than what they test", "Sizes")),
    ("t5", "the page no longer opens the part on tests with a verdict", swap(G, 'class="' + 'verdict', 'class="note')),
    ("t5", "the rule that the page shows only the exceptions is removed", swap(S, "only the exceptions", "everything", every=True)),
    ("t6", "the rule that a run closes the weak checks on the promises it changes is removed", swap(S, "closes the weak checks on the promises it changes", "looks at the weak checks")),
    ("t6", "the break script can no longer count the weak checks", swap("breaks.py", "def " + "weak(", "def weak_checks(")),
    ("t6", "the break script counts every open gap as a weak check", swap("breaks.py", "for one in found if one[" + '"kind"] == "weak check"]', "for one in found]")),
    ("t6", "the table no longer counts the weak checks at the start of the run", sub("TESTED.md", r"- \*\*Weak checks:\*\*[^\n]*\n", "")),
    ("t6", "the page no longer names a weak check that is still open on a changed promise", swap(G, "still open on a promise " + "this run changed", "open")),
    ("t6", "the page no longer says that more weak checks are open than at the start", swap(G, "if weak_now " + "> weak_start", "if False")),
    ("t6", "the break script counts no weak checks at the start when it has no table from then", swap("breaks.py", "if start " + "else None, len(still)", "if start else 0, len(still)")),
    ("t7", "the page calls the tests healthy while a planned fault is still there", swap(G, "    if " + "planned:", "    if False:")),
    ("t7", "the page drops a fault it cannot read without a word", swap(G, "if len(faults) != " + "len(listed):", "if False:")),
    ("t7", "the rule that weak checks are never listed row by row is removed", swap(S, "never listed row by row", "seldom listed")),
    ("t7", "the standing line is no longer named in the status printout", swap(P, '"Rests on Claude"', '"Other"', every=True)),
    ("t7", "the rules give every cut of a check a row of its own again", swap(P, "The promises on the short list share one row. ", "")),
    ("t7", "the table no longer lists the faults that are not fixed", swap("TESTED.md", "## Faults that are not fixed", "## Faults")),
    ("t7", "the page no longer shows a planned fault in full", swap(G, "if " + 'planned else "") + folded', 'if False else "") + folded')),
    ("t7", "the page shows an accepted fault open instead of folded", swap(G, '<details class="' + 'accepted">', '<div class="accepted">')),
    ("t7", "the page no longer has the standing line for what rests on Claude", swap(G, '("Rests on ' + 'Claude", [(', '("Other", [(')),
    ("t7", "the page shows the three kinds even when the table does not sort the gaps", swap(G, 'if not field(tested, "Rests on ' + 'Claude"):', "if False:")),
    ("h1", "the ship step loses its row in the steps table", sub(P, r"^\| 9\. Ship \| \|[^\n]*\n", "")),
    ("h1", "the ship step may deploy the product", swap(P, "nothing is deployed anywhere else", "the product is deployed")),
    ("h1", "the template has no place for the link of the pull request", swap(T, "- **Pull request:**", "- **Link:**")),
    ("h1", "a saved report says the run was shipped and gives no pull request", change(R, in_step(10, lambda body: re.sub(r"(\*\*What happened:\*\*)[^\n]*", r"\1 Ran /gstack-ship.", body)))),
    ("h1", "the loop has no arrow from the clean-up to the ship step", swap(H2, "    cleanup --> ship\n", "")),
    ("h1", "CLAUDE.md no longer gives each run a branch of its own", swap(C, "branch of its own", "branch")),
    ("c_one_question", "a run whose report has ten steps is started with nine", swap(N, 'TEN if re.search(r"(?m)^## Step 10\\. ", text) else STEPS', "STEPS")),
    ("c_one_question", "the real run of a run with ten steps is not the owner's turn", swap(N, "or steps[step] in CHARLIES", "or STEPS.get(step) in CHARLIES")),
    ("c_one_question", "the checks read ten steps with today's numbers", swap("test.py", 'TODAY.get(step, 0) if re.search(r"(?m)^## Step 10\\. ", report) else step', "step")),
    ("c_one_question", "the page draws the ways back of ten steps with today's numbers", swap(G, 'taken(summary, step_no(report, "Correction"))', "taken(summary)")),
    ("c_one_question", "the status file takes today's step for the real run of ten steps", swap(K, 'page.step_no(report, "Real run")', "6")),
    ("g3", "the code of a run with ten steps counts as settled while it is built", swap(N, "last_step(by_today(log)) in", "last_step(log) in")),
    ("a_private", "a run with ten steps ships with a key in it", swap(N, '("9", "10", "finished")', '("9", "finished")')),
    ("c_one_question", "the page can no longer read a run that is at step 10", swap(G, "step (10|" + "[1-9])", "step ([1-9])")),
    ("h2", "a bare yes no longer counts as right", swap(P, 'A "yes" with nothing else counts as "right"', 'A "yes" with nothing else does not ship')),
    ("h2", "Claude may merge when the test command fails", swap(P, "only when the test command passes on the commit it merges", "as soon as the pull request is open")),
    ("h2", "a saved report was shipped after Charlie said not right", both(change(R, in_step(10, shipped_unasked)), change(R, in_step(7, lambda body: body.replace('"Yes"', '"not right"'))))),
    ("h3", "a run may be shipped by another route than the skill", swap(P, "Step 9 has no other route", "Step 9 may use another route")),
    ("h2", "a saved report was shipped and its verdict step quotes no verdict", both(change(R, in_step(10, shipped_unasked)), change(R, in_step(7, lambda body: body.replace('"Yes"', "Yes"))))),
    ("h2", "Charlie must say at step 6 whether to ship", swap(P, 'says "right" or "not right", and approves or refuses each cut', 'says "right" or "not right", approves or refuses each cut, and says whether to ship')),
    ("h2", "Claude may ship as soon as the tests pass", swap(P, 'Nothing is pushed or merged before Charlie\'s "right" at step 6', "Claude ships when the tests pass")),
    ("h2", "step 9 no longer has Claude merge the pull request", swap(P, ", and merges the pull request into `main` with `python test.py merge`", "")),
    ("h2", "the merge passes a commit on which the test command fails", swap("test.py", "if done.returncode == 0:", "if True:")),
    ("h2", "the merge no longer runs the test command first", swap("test.py", "    reason = blocked(ROOT) or (None" + " if", "    reason = (None if")),
    ("h2", "the test command can no longer merge", swap("test.py", "def merge():", "def no_merge():")),
    ("h2", "CLAUDE.md lets a session push before Charlie's right", swap(C, 'before Charlie\'s "right"', "when the tests pass")),
    ("h3", "the review skill is no longer named at step 5", sub(P, r"^\| 5\. Evidence \| `/review`[^\n]*\n", "")),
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
    ("n_named", "the opening line no longer names the run", swap(G, """f"Run: {title_of(report)}{f' in {repo}' if repo else ''}. {place}\"""", "place")),
    ("n_named", "the page uses other words than the opening line", swap(G, "esc(opening(report))", 'esc(now_text or "Finished")')),
    ("n_named", "a run that does not wait is named as one that waits", swap(G, "if not broken(report) and waits(report) and", "if not broken(report) and")),
    ("n_apart", "the rule that each run has its own branch and folder is removed", swap(P, "its own branch and its own folder", "its own report")),
    ("n_apart", "the rule that an open run takes in the new main is removed", swap(P, "takes in the new `main`", "goes on as it is")),
    ("n_apart", "the guardrails no longer hold the limit on open runs", swap(L, "| Runs open at once | 4 runs |", "| Runs open at once | a few |")),
    ("n_apart", "a run can be opened above the limit", swap(N, "    if len(still) >= limits()[OPEN]:", "    if False:")),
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
    ("n_status", "a run that waits for Charlie shows a time of day as its end", swap(G, 'elif last["turn"] != "Claude":', "elif False:")),
    ("n_status", "the page no longer shows the status of a run", swap(G, '.replace("@@STATUS@@", status)', '.replace("@@STATUS@@", "")')),
    ("n_status", "the status no longer says how long the run has been running", sub(G, r"        facts\.append\(\(\"Running for\"[^\n]*\n", "")),
    ("n_log", "the rule that a script writes the times is removed", swap(P, "written by a script from the computer's clock", "kept by Claude")),
    ("n_log", "the times do not come from the clock", swap(N, "datetime.now().astimezone()", 'datetime.fromisoformat("2026-01-01T12:00:00+00:00")')),
    ("n_log", "the log no longer keeps the estimates", swap(N, "        row.update(left=round(estimate), runs=len(measured_by(log or [row], history)))\n", "        pass\n")),
    ("n_log", "the log gives Claude's turn while the run waits for Charlie", swap(N, '"Charlie" if step == "aborted" or steps[step] in CHARLIES else "Claude"', '"Claude"')),
    ("n_log", "the report stays at the old step when a run moves", swap(N, "{place(log + [row])}\\n- **Made with:**", "{place(log or [row])}\\n- **Made with:**")),
    ("n_log", "a finished run no longer shows its first estimate", swap(G, 'note = f"First estimate: {lasted(before + known[\'left\'])} of work. It took {note}"', "pass")),
    ("n_log", "a run has no log of its times", drop("runs/2026-12-25-three-kinds-of-gaps.times.jsonl")),
    ("n_named", "an aborted run does not count as waiting", swap(G, '(now in (3, step_no(report, "Real run")) or aborted(report)', '(now in (3, step_no(report, "Real run"))')),
    ("n_named", "page.py no longer prints which other runs wait", swap(G, '    print("Also waiting for Charlie: "', '    str("Also waiting for Charlie: "')),
    ("n_apart", "an open run in another folder is left off the page", swap(G, "for home, branch in [(source.parent.parent, \"\")] + list(homes.items()):", "for home, branch in [(source.parent.parent, \"\")]:")),
    ("n_apart", "a new run takes a folder that is not the folder of a run", swap(N, 'folder.exists() and (branch.startswith("run/") or (folder == first and branch == "main" and not HOME))', "folder.exists()")),
    ("n_apart", "a new run overwrites the report of a merged run with the same name", swap(N, 'if git(here, "cat-file", "-e", f"origin/main:runs/{title}.md", check=False) == 0:', "if False:")),
    ("n_apart", "the merge moves main under a folder that has it open", swap("test.py", 'git("branch", "-f", "main", merged, check=False)', 'git("update-ref", "refs/heads/main", merged)')),
    ("n_status", "at step 7 the estimate leaves out the way back", swap(N, 'behind = 3 if step == fix else int(step)', "behind = int(step)")),
    ("n_status", "a past run that went back makes one pass look too long", swap(N, "/ max(1, passes)", "")),
    ("n_status", "a run that was stopped keeps running", swap(G, 'last["step"] in run.OVER, last["step"] == "stopped"', 'last["step"] == "finished", False')),
    ("n_log", "a part that cannot be is written into the log", swap(N, "if of is not None and not 0 < done <= of:", "if False:")),
    ("n_log", "a mistyped report name leaves a log behind", swap(N, "if not report.exists():", "if False:")),
    ("n_log", "a line of a saved log does not say whose turn it was", sub("runs/2026-12-25-three-kinds-of-gaps.times.jsonl", r', "turn": "Claude"', "")),
    ("n_apart", "a run that was stopped takes up a place", swap(N, 'or log[-1]["step"] in ("stopped", "aborted"))', 'or log[-1]["step"] == "aborted")')),
    ("n_apart", "an old copy of a run counts for more than the run in its own folder", swap(G, 'if path.stem not in found or branch == f"run/{path.stem}":', "if path.stem not in found:")),
    ("n_apart", "a folder deleted by hand stands in the way of every new run", both(swap(N, "if folder.exists() and (branch", "if (branch"), swap(N, "    with contextlib.suppress(SystemExit):  # a folder that git cannot read is not free, and it stops no other run\n", "    if True:\n"))),
    ("n_apart", "the merge no longer brings the local main along", sub("test.py", r'        git\("branch", "-f", "main"[^\n]*\n', "        pass\n")),
    ("n_apart", "the merge stops after the push when another folder has main open", swap("test.py", 'git("branch", "-f", "main", merged, check=False)', 'git("branch", "-f", "main", merged)')),
    ("n_log", "a run that is over can be stopped again", swap(N, 'if log and (log[-1]["step"] == "stopped" or (step in (*OVER, "aborted") and log[-1]["step"] in OVER)):', "if False:")),
    ("n_log", "the page does not see that a run was stopped", swap(G, 'now_text.endswith("stopped") or ', "")),
    ("n_log", "the rule on stopping a run is removed", swap(P, "with `python run.py stop`", "by hand")),
    ("n_log", "a run without a log can be moved on", swap(N, 'if not log and step != "1":', "if False:")),
    ("n_status", "the view of a run shows the times of another run", swap(G, "run.looked(path, run.read_log(run.log_of(path)), clock)", "run.look(source, clock)")),
    ("n_apart", "a new run starts from an old commit", swap(N, 'f"run/{title}", str(folder), "origin/main")', 'f"run/{title}", str(folder), "main")')),
    ("s2", "the picture of the loop holds a sentence", swap(G, '"Goal", "flag"', '"Say what you want in your own words", "flag"')),
    ("s2", "a step in the picture cannot be opened by a tap", swap(G, 'data-go="{n}" ', "")),
    ("s2", "the picture marks the wrong step as the current one", swap(G, 'states = {n: kind for n,', "states = {n % 10 + 1: kind for n,")),
    ("s2", "the picture no longer marks the way back that was taken", swap(G, 'if way in marks else ("back", word)', 'if False else ("back", word)')),
    ("s2", "the details of every step are open at the same time", swap(G, 'else " hidden"}>', 'else ""}>')),
    ("s2", "the picture does not show that a run was aborted", swap(G, "aborted(report), field(tested", "False, field(tested")),
    ("s2", "the picture may be sent apart from the page", swap(P, "never sent as a picture of its own", "sent with each message")),
    ("s2", "the number of open findings is missing in the picture", swap(G, 'f"{gaps} open" if gaps else "open issues"', '"open issues"')),
    ("s_pictures", "the page no longer shows the pictures of the run", swap(G, "if now >= 3 else []", "if False else []")),
    ("s_pictures", "the pictures are shown before the promises are ready", swap(G, "if now >= 3 else []", "if now else []")),
    ("s_pictures", "a number stands at the wrong place in a picture", swap(G, 'spots[f"{start}>{end}"] = route(start, end,', 'spots[f"{start}>{end}"] = route(end, end,')),
    ("s_pictures", "an arrow between two boxes is not drawn", swap(G, """f'data-arrow="{start}-{end}" ')""", """"")""")),
    ("s_pictures", "a number has no line under the picture", swap(G, "<span>{linked(words, base)} <span", "<span><span")),
    ("s_pictures", "a promise of the run is in no picture", sub(MINE, r"^Promises: 7, 8$", "Promises: 7")),
    ("s_pictures", "a number in a picture stands at a place that does not exist", sub(MINE, r"^\| 2 \| b2>b3 \|", "| 2 | b2>e3 |")),
    ("s_pictures", "the template has no place for the pictures", swap(T, "## The pictures of this run", "## Drawings")),
    ("s_pictures", "the rule that a number stands at its place is removed", swap(P, "is a number at the place in the picture", "is a line")),
    ("w3", "the rule that every finding is an open issue is removed", swap(S, "is an open issue on the repo's GitHub page", "is noted somewhere")),
    ("w3", "an issue by somebody else is counted", swap(N, ' or issue["user"]["login"].lower() != owner.lower()', "")),
    ("w3", "a pull request is counted as a finding", swap(N, 'if "pull_request" in issue or issue', "if issue")),
    ("w3", "an issue without one of the three labels is counted", swap(N, " or len(labels & set(KINDS)) != 1:\n            continue", ":\n            continue\n        labels = labels if labels & set(KINDS) else {'fault'}")),
    ("w3", "a home folder can go into a public issue", sub(N, r'"a path in somebody[^\n]*,\n', "")),
    ("w3", "a key can go into a public issue", swap(N, "if len(found) > adoption().allowed():", "if False:")),
    ("w3", "an e-mail address in a title or a text is not looked at", swap(N, "    public(finder, title, words)\n", "")),
    ("w3", "a fault is not marked planned", swap(N, '(["planned"] if kind == "fault" else [])', "[]")),
    ("w3", "an issue is closed without saying what closed it", swap(N, ', "body": f"{body}\\n\\n**Closed:** {words}"', "")),
    ("w3", "an issue of somebody else can be closed", swap(N, """ or number not in [str(one["number"]) for one in findings(raw, repo().split("/")[0])]""", "")),
    ("w3", "the counts in the table do not add up", sub("TESTED.md", r"\*\*Weak checks:\*\* (\d+) open", r"**Weak checks:** 1\1 open")),
    ("w3", "the old list of gaps is back", lambda root: (root / "GAPS.md").write_text("# Gaps\n", encoding="utf-8")),
    ("w7", "the rule of one run for the planned faults is removed", swap(P, "opens one run for them", "waits for a word")),
    ("w7", "a second run is opened for the planned faults while one is open", swap(N, 'if log and log[-1]["step"] not in OVER and', "if False and")),
    ("w7", "faults join a run whose promises are approved", swap(N, "if int(step) <= 3 else", "if True else")),
    ("w7", "a finished run of planned faults takes the new ones", swap(N, 'if log and log[-1]["step"] not in OVER and', "if log and")),
    ("w7", "a second run of planned faults on one day gets the name of the first", swap(N, "max(today) + 1", "max(today)")),
    ("n_broken", "a run moves on in its log although its limits cannot be read", sub(N, r"(except \(LookupError, OSError\) as fault:\n +)sys\.exit\(", r"\1print(", count=0)),
    ("w7", "accepted faults are planned again", swap(N, 'if one["state"] == "planned"]', 'if one["kind"] == "fault"]')),
    ("w7", "a merge no longer names the planned faults", swap("test.py", "merge() or " + "after_merge() if", "merge() if")),
    ("t5", "a count on the page has no link to its issues", swap(G, "{html.escape(words)}</a>' if link else", "{html.escape(words)}</a>' if False else")),
    ("t5", "the link on the faults opens the accepted ones too", swap(G, '"label:fault -label:accepted"', '"label:fault"')),
    ("t5", "the rule on the links to the open issues is removed", swap(S, "links to the open issues of each kind", "names each kind")),
    ("t7", "the page asks Charlie about a planned fault", swap(G, "planned for another run. Each is", "not fixed and wait for your answer. Each is")),
    ("h4", "the rule that the gate is asked at step 4 is removed", swap(P, "asks gstack's gate at step 4", "may ask gstack's gate")),
    ("h4", "CLAUDE.md no longer names the command for the gate", swap(C, "gstack-ship-preflight", "the gate", every=True)),
    ("h4", "the template has no place for the answer of the gate", swap(T, "- **Gate:**", "- **Door:**")),
    ("h4", "a report past step 4 does not give the gate's answer", both(sub(MINE, r"^- \*\*Now at:\*\*[^\n]*", "- **Now at:** Step 8. Correction"), sub(MINE, r"^- \*\*Gate:\*\*[^\n]*\n", ""))),
    ("h4", "a refusal of the gate is left open in a report", both(sub(MINE, r"^- \*\*Now at:\*\*[^\n]*", "- **Now at:** Step 8. Correction"), sub(MINE, r"^- \*\*Gate:\*\*[^\n]*", "- **Gate:** Refused: a new file"))),
    ("n_broken", "one broken report stops the page of every run", swap(G, "        except (Exception, SystemExit) as fault:", "        except ZeroDivisionError as fault:")),
    ("n_broken", "the page does not name a report it cannot show", swap(G, "page(views, views[0][0], lost, named, notes)", "page(views, views[0][0], (), named, notes)")),
    ("n_broken", "of two waiting runs with one name the second is left out", swap(G, "in also_waiting([text])]", "in also_waiting([text], run_of(report)[0])]")),
    ("n_broken", "a run can be opened under a name that git or the page cannot use", sub(N, r'    if not re\.fullmatch\(r"\[a-z0-9\][^\n]*\n[^\n]*\n', "")),
    ("n_broken", "a run can be opened without a name", swap(N, "if not name.strip() or re.search", "if re.search")),
    ("n_broken", "a stray file in the main folder counts as an open run", swap(N, 'if known[first] == "main" and first in ours', "if False and first in ours")),
    ("n_broken", "a run moves on while its report stays behind", swap(N, r'if not re.search(r"(?m)^- \*\*Now at:\*\* .*$", text):', "if False:")),
    ("n_broken", "a sign that cannot be printed stops the script after the log is written", swap(N, '            stream.reconfigure(errors="replace")', "            pass")),
    ("n_broken", "the broken log of one run stops another run", swap(N, "with contextlib.suppress(SystemExit):  # the", "with contextlib.suppress(KeyError):  # the")),
    ("n_broken", "the rule on a broken run is removed", swap(P, "never breaks the page or the log of another run", "is repaired by hand")),
    ("g1", "the rule that a run stops only at two steps is removed", swap(P, "It stops for Charlie only at steps 3 and 6", "It stops when Claude has a question")),
    ("g1", "a saved log shows a run that waited at another step", sub("runs/2026-12-25-findings-become-runs.times.jsonl", r'"step": "2", "turn": "Claude"', '"step": "2", "turn": "Charlie"')),
    ("g1", "a question that nothing can go on without does not abort the run", swap(N, 'abort(words[2], "A question only Charlie can answer", words[1])', "print(move(words[2], step_of(words[2])))")),
    ("g1", "an aborted run goes on without an answer", swap(N, 'if log and log[-1]["step"] == "aborted" and step != "stopped" and not more.get("go"):', "if False:")),
    ("g1", "CLAUDE.md does not name the command for a question that blocks a run", swap(C, 'python run.py ask "the question"', 'python run.py wait "the question"')),
    ("g2", "a limit shows only after Charlie has answered", swap(N, '(row["turn"] == "Claude" or before in ("Claude", NOBODY, COMPUTER))', 'row["turn"] == "Claude"')),
    ("g2", "nobody says that the work of an aborted run is not saved", swap(N, 'note(f"\\n- **Not saved:** {fault}")', "pass")),
    ("g1", "a run goes on although its report brings no solution", swap(N, "if not re.search(told, report", "if False and re.search(told, report")),
    ("n_broken", "a stray file in the folder of a merged run counts as an open run", swap(N, "(merged or log[-1]", "(False or log[-1]")),
    ("n_broken", "a run with a broken log loses its place", swap(N, "suppress(SystemExit):  # nobody", "suppress(KeyError):  # nobody")),
    ("w7", "an aborted run of planned faults holds up the next ones", swap(N, '(log[-1]["step"] != "aborted" or int(last_step(log)) <= 3)', "True")),
    ("t5", "counting again takes a line out of an older table", swap("breaks.py", "rows[grew" + ":rows.index", "rows[first + len(head):rows.index")),
    ("t5", "the changed promises of one run count for every run", swap("breaks.py", "issue_lines(load(" + '"test", home), found, repo, home)', "issue_lines(load(" + '"test"), found, repo)')),
    ("t5", "a broken table takes its run off the page", swap(G, "        return text\n\n\ndef write(", "        raise\n\n\ndef write(")),
    ("s_pictures", "words in a picture can run as script on the page", swap(G, "if n in CODES[kind] else cell", "if False else cell")),
    ("t5", "the page is built with an old count of the open issues", swap(G, 'more["recount"] = script("breaks").counter()', 'more["recount"] = None')),
    ("t5", "the message at step 6 is written with an old count of the open issues", swap(G, 'message(source, script("breaks").counter() if', "message(source, None if")),
    ("g2", "the list of guardrails is deleted", drop(L)),
    ("g2", "a limit is raised without Charlie's words", swap(L, "| Work time in one run | 3 hours | Warning | C", "| Work time in one run | 9 hours | Warning | C")),
    ("g2", "a change of a limit has no words of Charlie", sub(L, r'^(\| 2026[^\n]*2 runs \|)[^\n]*', r"\1 - | he agreed |")),
    ("g2", "a line is added that no script counts", swap(L, "| Runs open at once | 4 runs |", "| Money spent | 0 dollars | Warning | x | x |\n| Runs open at once | 4 runs |")),
    ("g2", "a run goes on above its limits", swap(N, "if line == TIME else 0) >= number:", "if line == TIME else 0) >= 99 * number:")),
    ("g2", "a run is aborted one step after the limit", swap(N, "if line == TIME else 0) >= number:", "if line == TIME else 0) > number + 0.01:")),
    ("g2", "the work of an aborted run is not saved", swap(N, ' or git(home, "commit", "-q", "-m", f"Save the work of an aborted run: {count}", check=False)', "")),
    ("g2", "an aborted run takes up a place", swap(N, 'or log[-1]["step"] in ("stopped", "aborted"))', 'or log[-1]["step"] == "stopped")')),
    ("g2", "a limit is taken off without Charlie's words", both(sub(L, r"^\| Tries on [^\n]*Fixes[^\n]*\n", ""), swap(N, 'COUNTED = TRIES, OPEN, ASKED, TIME, IDLE, *_tests = ("Tries on one failing check", ', 'TRIES = "Tries on one failing check"\nCOUNTED = OPEN, ASKED, TIME, IDLE, *_tests = ('))),
    ("g2", "a pass does not start the count of tries again", swap(N, '0 if row["passed"] else failed', "failed")),
    ("g2", "after Charlie's answer the run gets no new allowance", swap(N, 'if row.get("go") and before.get("limit") == TRIES:', "if False:")),
    ("g2", "an aborted run goes on although the limit on open runs is reached", swap(N, "if len(taken(everywhere())) >= limits()[OPEN]:", "if False:")),
    ("g2", "the page does not show the solution of an aborted run", swap(G, '{said("Solution")}', "")),
    ("g2", "the page does not show how close a run is to its limits", swap(G, "rails, (warned, notes[key]) = rails_part(run, found, private, other(key)),", 'rails, (warned, notes[key]) = "",')),
    ("g2", "a report of an aborted run brings no solution", sub(MINE, r"^- \*\*Now at:\*\* ([^\n]*)", r"- **Now at:** \1, aborted\n- **Why it was aborted:** It ran out of time.")),
    ("g2", "CLAUDE.md holds a limit of its own", add(C, "- Ask at most 6 decisions at one stop.\n")),
    ("a_adopt", "adopting a repo loses what its CLAUDE.md held", swap(A, "new = old + (", "new = (")),
    ("a_adopt", "adopting a second time adds the lines again", swap(A, "done = [start for start, (_row, text) in held.items() if MARK.encode() in text]", "done = []")),
    ("a_adopt", "the lines are written on main", swap(A, 'BRANCH = "<!-- core: the loop of this repo -->", "adopt-core"', 'BRANCH = "<!-- core: the loop of this repo -->", "main"')),
    ("a_adopt", "a branch of somebody else is used", swap(A, "if not done and branch:", "if False:")),
    ("a_adopt", "a CLAUDE.md that is in no commit yet is passed over", swap(A, 'if not row and (repo / "CLAUDE.md").exists():', "if False:")),
    ("a_adopt", "core can adopt itself", swap(A, 'sys.exit("refused: this is core itself")', "pass")),
    ("a_adopt", "CLAUDE.md no longer names the command that adopts a repo", swap(C, "python loop/scripts/adopt.py repo", "the script")),
    ("a_private", "the check no longer looks for keys", swap(A, "if any(re.search(key, text, re.M) for key in keys)", "if False")),
    ("a_private", "a password in a settings file is no longer seen", swap(A, "[A-Z0-9_]*(?:KEY|", "nothing(?:KEY|", every=True)),
    ("a_private", "only what is staged is looked at", sub(A, r"return looked \+ [^\n]*", "return looked")),
    ("a_private", "the owner's own address may stand in a file", swap(A, "if any(address in text.lower() for address in mine)", "if False")),
    ("a_private", "the owner's own address may be the author of a commit", swap(A, "if any(address in people.lower() for address in mine):", "if False:")),
    ("a_private", "a repo adopts core with a commit under the owner's own address", swap(A, 'if any(address in f"{author} {committer}".lower() for address in own_addresses(repo)):', "if False:")),
    ("a_own", "only an exact copy of the loop is seen", swap(A, "len(words & kept) * 2 > len(words)", "len(words & kept) == len(words)")),
    ("a_own", "a run report counts as a copy of its form", swap(A, "not is_core and not report and", "not is_core and")),
    ("a_version", "a changed loop ships without a new number", swap(A, "if not note or numbers(number) <= numbers(last):", "if False:")),
    ("a_version", "a new version ships without a note", swap(A, "if not note or numbers", "if numbers")),
    ("a_version", "the merge no longer asks for a version", swap("test.py", 'version = "" if other_repo(ROOT) else rules().due(git)', 'version = ""')),
    ("a_version", "the tag stays on this computer", swap("test.py", 'f"{merged}:refs/tags/{version}"', 'f"{merged}:refs/heads/main"')),
    ("a_version", "a tag on a branch that is not merged counts as shipped", swap(A, '"tag", "--merged", "origin/main"', '"tag"')),
    ("a_version", "a new version does not wait for a build in another repo", swap(A, "new != now and not building()", "new != now")),
    ("a_version", "a run that waits for Charlie's yes holds a new version back", swap(A, 'if step in ("4",', 'if step in ("3", "4",')),
    ("a_version", "a command of the loop no longer brings the other repos along", swap(N, "    adoption().settle()", "    pass", every=True)),
    ("a_version", "the other repos use the folder core is built in", swap(A, 'return first.with_name(f"{first.name}-shipped")', "return first")),
    ("a_version", "the page does not show the version that waits", swap(G, "versions = adoption().notes() if", "versions = [] if")),
    ("a_version", "a run report no longer gets the versions it is done with", swap(N, "\\n- **Made with:** {made_now}", "")),
    ("a_adopt", "the first run of a repo is stopped by what lies in the owner's own folder", swap(N, ' and not HOME))]', "))]")),
    ("a_drive", "the limit counts only the runs of one repo", swap(N, "still = taken(everywhere())", "still = taken(known)")),
    ("a_drive", "a run is built before the yes", swap(N, """if last_step(log) == "2" or not re.search(r'"[^"\\n]{2,}"', yes):""", "if False:")),
    ("a_drive", "new promises are built on an old yes", swap(N, 'if last_step(log) == "2" or not', "if not")),
    ("a_drive", "a run opens before the lines are on main", swap(N, "if HOME and (fetched or adoption().MARK", "if False and (fetched or adoption().MARK")),
    ("a_drive", "a run in another repo uses the core that is being built", swap(A, "if CORE != shared() or by_hand():", "if False:")),
    ("a_drive", "a finding about another repo goes to core", swap(N, 'git(HOME or ROOT, "remote", "get-url", "origin")', 'git(ROOT, "remote", "get-url", "origin")')),
    ("a_drive", "a run in another repo is merged without its tests", swap("test.py", "if done.returncode == 0:", "if other or done.returncode == 0:")),
    ("a_private", "a run is merged with a key in it", swap("test.py", 'return "\\n".join(found) or None', "return None")),
    ("a_private", "an abort commits a key", swap(N, '"; ".join(adoption().problems(home))', '""')),
    ("a_drive", "a missed fault of another repo is not named", swap("breaks.py", '        sys.exit("missed: ' + '" +', '        print("missed: " +')),
    ("a_page", "the page leaves out the other repos", swap(G, "    core = folders(helper.CORE)\n    others = [] if", "    core = folders(helper.CORE)\n    others = [] if True or")),
    ("a_page", "a run on the page has no name of its repo", swap(G, "{esc(repo_of(key, core))}", "")),
    ("a_page", "the view of a run does not name its repo", swap(G, "<h2>Run in {", "<h2>Run {")),
    ("a_page", "another repo gets a page of its own", swap(G, "next(iter(repos[\"\"]))\n", "next(iter(folders(source.parent.parent)))\n")),
    ("a_version", "a shipped version that was changed by hand is not named", swap(A, "        if by_hand():", "        if False:")),
    ("a_drive", "a run of another repo is merged before it is finished", swap("test.py", "if other and (reason := unfinished(root)):", "if False:")),
    ("a_drive", "a run of another repo is merged without Charlie's verdict", swap("test.py", "return None if said_right(step_bodies(report)[0][6]) else", "return None if True else")),
    ("a_private", "a key of a common service is no longer seen", swap(A, r"SG\.[\w-]{16,}", r"SX\.[\w-]{16,}")),
    ("a_private", "a password in the address of a mail server is no longer seen", swap(A, r'r"://[^\s', r'r"nothing://[^\s')),
    ("a_private", "an indented key, or one in small letters, is no longer seen", swap(A, "KEYS + ([] if name.endswith(SOURCE) else PLAIN)", "KEYS")),
    ("a_private", "code that only reads a key by its name is refused", swap(A, r"|[A-Za-z_][\w.]*[(\[])", ")")),
    ("a_drive", "one damaged repo stops the work on every other one", swap(A, "return [repo for repo in listed(core) if sound(repo)]", "return listed(core)")),
    ("a_drive", "nobody is told that a repo is damaged", swap(A, "for repo in listed() if not sound(repo)]", "for repo in []]")),
    ("a_version", "an aborted build no longer holds a new version back", swap(A, '[step for step in steps if step != "aborted"][-1]', "steps[-1]")),
    ("a_version", "the version a run was built with is written over", swap(N, 'if made and any(old["step"]', 'if False and any(old["step"]')),
    ("a_adopt", "a folder called pages is left out when a repo plants its faults", swap("breaks.py", '*(["pages"] if Path(folder).resolve() == ROOT.resolve() else [])', '"pages"')),
    ("a_adopt", "a repo without a list of faults gets a traceback", sub("breaks.py", r"^    except \(OSError, ValueError, LookupError, TypeError, AssertionError\):$", "    except ZeroDivisionError:")),
    ("a_adopt", "the open faults of another repo are not written in its table", swap("breaks.py", "for line in idle or [" + "\"None\"]] + tail\n", "for line in idle or [\"None\"]]\n")),
    ("a_adopt", "the page shows an old count of the open faults of another repo", swap(G, "of_each_repo(more.get(\"recount\") or (lambda table, _home: table))", "more.get(\"recount\") or (lambda table, _home: table)")),
    ("a_adopt", "the lines of core get to main without Charlie's yes", swap(A, r'if not re.match(r"\W*(yes|right)\b", words, re.I):', "if False:")),
    ("a_adopt", "a repo without a remote gets git's own words", swap(A, 'if "origin" not in git(repo, "remote").split():', "if False:")),
    ("a_page", "the lines for the chat do not name the repo of a run", swap(G, "{f' in {repo}' if repo else ''}. {place}", ". {place}")),
    ("a_adopt", "the first folder of a repo stays behind after a merge", swap(A, '            at("-C", first[1], "merge", "-q", "--ff-only", "origin/main")', "            pass")),
    ("a_adopt", "nobody is told that the first folder of a repo is behind", swap(A, '    print(f"The folder {first[1]} is behind main', '    str(f"The folder {first[1]} is behind main')),
    ("a_drive", "a finding from core-shipped goes to the public issues of core", swap(N, 'elif words and words[0] in ("find", "close") and', "elif False and")),
    ("a_drive", "a finding that names a run of one repo goes to another", swap(N, "    at_home(finder, title, words)\n", "")),
    ("a_version", "the version changes while git cannot read a repo that may be building", swap(A, 'held = [f"{repo.name}, which git cannot read" for repo in listed() if not sound(repo)]', "held = []")),
    ("a_drive", "capital letters in the name of a folder make a repo count as damaged", swap(A, "Path(first[1]) == repo", "first[1] == repo.as_posix()")),
    ("a_private", "a key in the header of a request is no longer seen", swap(A, 'r"(?i)authorization[', 'r"(?i)nothing[')),
    ("a_private", "a key that code writes into the settings is no longer seen", swap(A, r"""auth)[_-]?key)[\"']?\]?""", r"""auth)[_-]?key)[\"']?""")),
    ("a_private", "a key in the recipe of a container is no longer seen", swap(A, r"|ENV[ \t]+{NAME}[ \t]+)", ")")),
    ("a_private", "ordinary words count as a key", swap(A, "{CODE}{WORDS}", "{CODE}", every=True)),
    ("a_private", "the place of a file with a key counts as a key", swap(A, "(?<!_FILE)", "")),
    ("a_private", "what is no key has no way out", swap(A, "if name in fine and", "if False and")),
    ("a_private", "what looks like a key gets out without Charlie's words", swap(A, r"""`\. Charlie: "[^"\n]{2,}"', text""", "`', text")),
    ("a_adopt", "whatever lies on the branch of the lines gets to main", swap(A, 'git(repo, "config", "--get", "loop.lines", check=False)', 'git(repo, "rev-parse", f"refs/heads/{BRANCH}", check=False)')),
    ("a_drive", "any word between < and > in a report counts as a placeholder", swap("test.py", 'form.read_text(encoding="utf-8")) if one in report)', "report))")),
    ("a_drive", "a finding that names a run nobody knows is sent", swap(N, "    if not names(mine):", "    if False:")),
    ("a_adopt", "the numbers of the tests of another repo are not kept", swap("breaks.py", "    if report.exists():  # its " + "promises", "    if False:  # its promises")),
    ("a_adopt", "the times of another repo have no mark for a full computer", swap("breaks.py", "answers = [later.append(findings" + ".is_full()) or", "answers = [later.append(False) or")),
    ("a_adopt", "nobody looks at the computer after the planted faults of another repo", swap("breaks.py", "ended = (time.monotonic() - start) / 60, datetime.now().astimezone()\n    later.append(findings.is_full())\n    hit, missed, _crashed", "ended = (time.monotonic() - start) / 60, datetime.now().astimezone()\n    hit, missed, _crashed")),
    ("a_adopt", "a run in another repo looks as if it stands still while its faults are planted", swap("breaks.py", "report.touch() if " + "report.exists() else None", "None")),
    ("a_drive", "a planted fault of another repo is tried with all its tests", swap("breaks.py", "fails(own" + "[where], edit)", "fails(command, edit)")),
    ("a_drive", "a check of another repo that does not run counts as one that caught a fault", swap("breaks.py", "in own.items() if sound" + "[check]]", "in own.items()]")),
    ("a_drive", "the table of another repo does not name the checks that catch no break", swap("breaks.py", "for where in fine if where " + "not in hit]", "for where in fine if False]")),
    ("w6", "what adopt.py writes into another repo lets Claude take out test cases alone", swap("loop/scripts/adopt.py", "Its planted faults are a list in", "Claude takes out test cases without asking. Its planted faults are a list in")),
    ("a_adopt", "the page does not say what is not counted in another repo", swap(G, "if repo and name == run.PROMISES else", "if False else")),
    ("a_adopt", "the lines for step 6 of another repo hold the issues of core", swap(G, 'else script("breaks").counter(repo))', 'else script("breaks").counter())')),
    ("a_adopt", "without a table of what is tested the lines for step 6 end in a traceback", swap(G, 'if not (home / "TESTED.md").exists():', "if False:")),
    ("a_drive", "work in a folder called pages of another repo counts as standing still", swap(N, "and Path(folder, name) != page]", 'and name != "pages"]')),
    ("a_drive", "a run in another repo looks for the code it waits for in core", swap(N, "read_log(log_of(report)), HOME or ROOT", "read_log(log_of(report)), ROOT")),
    ("a_drive", "the page looks in core for the code a run of another repo waits for", swap(G, "status_part(log, clock, path.parent.parent)", "status_part(log, clock)")),
    ("a_own", "a copy of the script that measures the computer is not seen", swap(A, '"machine.py", ', "")),
    ("a_drive", "the planted faults of another repo do not ask for room", swap("breaks.py", '    findings.room("the planted faults", ' + 'report', '    str(report')),
    ("a_own", "a copy of the loop goes into another repo", swap(A, "if not is_core and not report and", "if False and")),
    ("a_own", "a copy of the loop that is committed already is not seen", sub(A, r"return looked \+ [^\n]*", "return looked")),
    ("a_private", "the line for private things is taken off the list of guardrails", both(sub(L, r"^\| Private things[^\n]*\n", "", 2), swap(N, 'COUNTED += (SENT := "Private things going to GitHub", ', "SENT = OPEN\nCOUNTED += (OPEN, "))),
    ("a_private", "more private things may go out without Charlie's words", swap(L, "| 0 things |", "| 2 things |")),
    ("a_private", "the number of private things is not read from the list", sub(A, r"return int\(found\[1\]\) if found else[^\n]*", "return 0")),
    ("a_private", "CLAUDE.md does not say that the search comes before every push", swap(C, "right before every push", "now and then")),
    ("a_private", "the principles do not say that the search comes before every push", swap(P, "Right before every push", "Now and then")),
    ("a_private", "a run goes to step 9 with a key in it", swap(N, 'if words[1] in ("9", "10", "finished") and', 'if words[1] == "finished" and')),
    ("a_private", "a run is finished with a key in it", swap(N, 'if words[1] in ("9", "10", "finished") and', 'if words[1] in ("9", "10") and')),
    ("a_private", "a key in a merge of two branches is not seen", swap(A, '"-p", "--remerge-diff"', '"-p"')),
    ("a_private", "a key in the title of an issue is not looked at", swap(N, 'zip(names, reversed(texts))', 'zip(names[:1], reversed(texts))')),
    ("a_private", "the place of a private thing in an issue is not named", swap(N, 'sys.exit("refused: " + "\\n".join(found))\n    for what', 'sys.exit("refused: something private")\n    for what')),
    ("a_private", "the page does not name the place of a private thing", swap(G, '"".join(f"<p>{html.escape(line)}</p>" for line in private)', '""')),
    ("a_private", "the lines for the chat do not name the place of a private thing", swap(G, 'for line in private_in(script("run"), source)', "for line in []")),
    ("a_private", "the private words are printed", swap(A, 'found.append(f"{what} in {shown(name, mine)}, {where}")', 'found.append(f"{what} in {shown(name, mine)}, {where}: {lines}")')),
    ("a_private", "the mark at the start of a file hides a key", swap(A, r"\x7f\ufeff\ufffd", r"\x7f")),
    ("a_private", "a key in a file with two bytes for a letter is not seen", swap(A, r'{line[1:], line[1:].replace("\0", "")}', "{line[1:]}")),
    ("a_private", "a file that git calls no text is not searched", swap(A, '["--text", ', "[")),
    ("a_private", "a zero byte in a file ends the search of a commit", swap(A, r'r"(?m)^\0"', r'r"\0"')),
    ("a_private", "the names of files are not searched", swap(A, 'files.setdefault("a file name", []).append(head)', "pass")),
    ("a_private", "the name of a file is printed with a key in it", swap(A, "if seen_in(name, mine) else name", "if False else name")),
    ("a_private", "an abort prints the name of a file with a key in it", swap(N, '        if not fault:\n            fault = "git did', '        print(new)\n        if not fault:\n            fault = "git did')),
    ("a_private", "the keys of three more services are not seen", swap(A, r"glpat-[\w-]{20,}|npm_[A-Za-z0-9]{30,}|hf_[A-Za-z0-9]{30,}|", "")),
    ("a_private", "a short password with a number in it is not seen", swap(A, r"{{8,}},?[ \t]*", r"{{99,}},?[ \t]*")),
    ("a_private", "a password in quotes without a number is not seen", swap(A, r"|[^\"'\s]{{12,}})", ")")),
    ("a_private", "a key behind the sign of a comment is not seen", swap(A, r"|[#;/]+[ \t]*)?", ")?", every=True)),
    ("a_private", "words with a number between them count as a key", swap(A, r"|\d{1,2})", ")")),
    ("a_private", "a key in groups of four counts as words", swap(A, r"|\d{1,2})", r"|\d{1,4})")),
    ("a_private", "words with a date at the end count as a key", swap(A, r"(?:[-_.]20\d\d(?:[-_.]\d\d){0,2})?", "")),
    ("a_private", "a password before a comma is not seen", swap(A, r"{{8,}},?[ \t]*", r"{{8,}}[ \t]*")),
    ("a_private", "a password behind two slashes is not seen", swap(A, "[#;/]+", "[#;]+", every=True)),
    ("a_private", "a password with the short name pwd is not seen", swap(A, "|pwd)", ")")),
    ("a_private", "a key in a file with the line ends of an old Mac is not seen", swap(A, r"\x08\r-\x1f", r"\x08\x0e-\x1f")),
    ("a_private", "a long name of a style counts as a key", swap(A, r"sk-(?=[\w-]*\d)", "sk-")),
    ("a_private", "adopting merges under the owner's own address", swap(A, "        if base:\n            author_of(repo)\n", "")),
    ("a_private", "a line that begins with two plus signs is skipped", swap(A, 'elif line.startswith("+++ ") and not name:', 'elif line.startswith("+++ "):')),
    # two kinds of guardrails
    ("g2", "a warning becomes a hard limit without Charlie's words", swap(L, "| Work time in one run | 3 hours | Warning | C", "| Work time in one run | 3 hours | Hard limit | C")),
    ("g2", "the script takes every line for a warning", swap(N, "one.group(3)) for line", "WARNS) for line")),
    ("g2", "an abort in the middle of a merge saves the clash as solved", swap(N, 'if clash or git(home, "rev-parse", "-q", "--verify", "MERGE_HEAD", check=False) == 0:', "if False:")),
    ("g2", "a clash that somebody marked as solved is saved at an abort", swap(N, 'if clash or git(home, "rev-parse", "-q", "--verify", "MERGE_HEAD", check=False) == 0:', "if clash:")),
    ("g2", "a run can be marked as aborted by hand", swap(N, 'if step == "aborted" and "limit" not in more:', "if False:")),
    ("g2", "the status says the work of every aborted run is saved", swap(G, 'note = "Every other run goes on.', 'note = "Its work is saved on its branch. Every other run goes on.')),
    ("g2", "a run that Charlie lets go on is aborted again for its old time", swap(N, "(forgiven(log + [row]) if line == TIME else 0)", "0")),
    ("g2", "an abort names the limit and not what was used", swap(N, '{round(count, 1):g} {unit}")', '{number:g} {unit}")')),
    ("g2", "the page guesses a number that nobody measured", swap(G, 'else "not measured yet"}</i>', 'else "0"}</i>')),
    ("g1", "a run is aborted for its time", swap(N, "if kind == HARD and count", "if count")),
    ("g1", "the page does not name a warning that was passed", swap(G, "for warning in run.passed(found)]", "for warning in []]")),
    ("g1", "the message at step 6 does not name a warning that was passed", swap(G, "run.passed(run.counts(source, log, datetime.now().astimezone()))", '""')),
    ("g1", "a warning does not say by how much it was passed", swap(N, ", {count - number:g} more", "")),
    ("g1", "a warning is given before it is passed", swap(N, "for line, count, number, unit in counted if count > number]", "for line, count, number, unit in counted]")),
    ("g1", "the rule that a warning stops nothing is removed", swap(P, "A warning that is passed stops nothing", "A warning ends the run")),
    ("w8", "the page does not say that nobody knows whether the computer was full", swap(G, ', None: "nobody knows whether the computer was full"}', "}")),
    ("w8", "a time on a full computer is thrown away", swap(N, "kept = {" + '"at": datetime', 'kept = {"at": datetime.now().astimezone().isoformat(timespec="seconds"), PROMISES: promises, FAULTS: faults} if checks[1] or planted[1] else {"at": datetime')),
    ("w8", "a time on a full computer has no mark", swap(N, ", FULL: {CHECKS: checks[1], PLANTED: planted[1]}}", "}")),
    ("w8", "the two times share one mark", swap(N, "PLANTED: planted[1]}}", "PLANTED: checks[1]}}")),
    ("w8", "the page does not say that the computer was full", swap(G, 'True: "the computer was full meanwhile", ', "")),
    ("w8", "a time on a full computer gives no warning", swap(N, "for line in OF_TESTS if line in kept}}", "for line in OF_TESTS if line in kept and not kept.get(FULL, {}).get(line)}}")),
    ("w8", "a time of an older pass stays", swap(N, "    Path(report).with_suffix(\".numbers.json\").write_text(json.dumps(kept)", "    kept.update({line: max(kept[line], numbers_of(report).get(line, 0)) for line in (CHECKS, PLANTED)})\n    Path(report).with_suffix(\".numbers.json\").write_text(json.dumps(kept)")),
    ("w8", "the guardrails say again that a time on a full computer does not count", swap(L, "One pass of `python breaks.py`, also on a full computer; the page says so", "One pass of `python breaks.py`, on a computer that is not full")),
    ("w8", "nobody looks at the computer while the faults are tried", swap("breaks.py", "        return not findings" + ".waits() and not later[-1]\n", "        return not findings" + ".waits() and not later.pop()\n")),
    ("w8", "nobody looks at the computer before the pass", swap("breaks.py", "looks = [look" + "()]", "looks = []")),
    ("w8", "nobody looks at the computer while the checks run", swap("breaks.py", "            looks.append(look" + "())", "            pass")),
    ("w8", "nobody looks at the computer after the pass", swap("breaks.py", "    later.append(findings.is" + "_full())\n    fine = [name for", "    fine = [name for")),
    ("w8", "every time of the planted faults says that the computer was full", swap("breaks.py", "    later.append(findings.is" + "_full())\n    fine = [name for", "    later.append(True)\n    fine = [name for")),
    ("w8", "a time counts although work of the run waited for room", swap(N, 'any("full" in row and end > since', 'any(False and end > since')),
    ("w8", "a wait that was over before the pass marks its time", swap(N, "and end > since and", "and")),
    ("w8", "a look that could not tell counts as room", swap("breaks.py", "        later.append(" + "None)", "        later.append(False)")),
    ("w8", "a wait that began after the checks marks their time", swap(N, " and when(row) < until for", " for")),
    ("w8", "a computer that cannot be measured counts as free", swap(N, "    return None if None in looks else False", "    return False")),
    ("w8", "the script that plants the faults keeps no numbers", swap("breaks.py", 'if branch.starts' + 'with("run/"):', "if False:")),
    ("w8", "a run looks as if it stands still while its faults are planted", swap("breaks.py", '(ROOT / "TESTED.md").' + "touch()", "pass")),
    ("w8", "the page does not show the numbers from run to run", swap(G, "rails += grown_part(run, path.parent, path.stem)", 'rails += ""')),
    ("w8", "the page fills in a time that nobody measured", swap(G, "{found.get(line, '')}", "{found.get(line, 30)}")),
    ("w8", "the page does not say how much the numbers grew", swap(G, "if line in found and line in before else", "if False else")),
    ("w8", "a broken file with numbers takes a run off the page", swap(N, "with contextlib.suppress(OSError, ValueError):\n        kept", "with contextlib.suppress(OSError):\n        kept")),
    ("w8", "the numbers of an earlier run are gone", drop("runs/2026-12-24-self-verification.numbers.json")),
    ("w8", "a report at step 6 has other numbers than the scripts count", both(AT_7, put(THIS.replace(".md", ".numbers.json"), '{"at": "9999-12-31T00:00:00+00:00", "Promises": 1, "Planted faults": 1}'))),
    ("w8", "the rule that every time counts is removed", swap(S, "Every time counts, also for the warning", "A time counts when the computer was not full")),
    ("w6", "with too many promises a report at step 6 brings no short list", both(AT_7, sub(THIS, r"^- \*\*Short list:\*\* [^\n]*", "- **Short list:** None at all"), put(THIS.replace(".md", ".numbers.json"), '{"at": "9999-12-31T00:00:00+00:00", "Promises": 61, "Planted faults": 1}'))),
    ("w6", "a promise is gone and the report does not show it to Charlie", both(AT_7, swap("TESTED.md", "## Older checks changed in this run\n\n", '## Older checks changed in this run\n\n- An older promise was reworded or removed in test.py: "a promise of before"\n'))),
    ("w6", "the page does not show the short list", swap(G, '{rich(short_list(part))}</li>" if short_list(part) else ""', '{rich(short_list(part))}</li>" if False else ""')),
    ("w6", "the rule that nothing changes without Charlie's yes is removed", swap(S, "Nothing changes there without Charlie's yes", "Claude makes the changes")),
    ("w6", "every check is tried on every copy again", swap("breaks.py", "        return run_one(copy, " + "fault[0])", "        run(copy)\n        return run_one(copy, " + "fault[0])")),
    ("w6", "a check that did not run counts as caught", swap("breaks.py", 'f" ({answer})" if ' + "isinstance(answer, LookupError) else", '"" if isinstance(answer, LookupError) else')),
    ("w6", "a check that gave no answer counts as one that passed, and nobody says so", swap("breaks.py", "        ran = " + "None\n", "        ran, reason = name, None\n")),
    ("w6", "a check that crashed counts as caught without a word", swap("breaks.py", 'if not why and str(answer).starts' + 'with("the check crashed: "):', "if False:")),
    ("w6", "a fault that no check noticed counts as caught", swap("breaks.py", "(hit if answer and " + "not why else missed)", "(hit if not why else missed)")),
    ("w6", "a word in the environment cuts a normal test run down to one check", swap("test.py", "    for title, checks in " + "GROUPS:\n        print(", '    only = os.environ.get("ONLY")\n    for title, checks in [(title, [one for one in rows if only in (None, one[1].__name__)]) for title, rows in GROUPS]:\n        print(')),
    ("w6", "a second word after the test command cuts it down to one check", swap("test.py", "    for title, checks in " + "GROUPS:\n        print(", "    only = sys.argv[2:]\n    for title, checks in [(title, [one for one in rows if not only or one[1].__name__ in only]) for title, rows in GROUPS]:\n        print(")),
    ("w6", "the rules let Claude take out a test case alone again", swap(S, "When it should go instead, Charlie is asked first", "When it should go instead, Claude takes it out by itself")),
    ("w6", "the template says that Charlie is not asked about a test case", swap(T, "or None: code or a file that no promise needs;", "or None; test cases go without asking; code or a file that no promise needs;")),
    ("w6", "the script says again that Claude takes a check out", swap("breaks.py", ": Claude makes it " + "stronger' for name in fine", ": Claude fixes it or takes it out' for name in fine")),
    ("w6", "the page does not show a check that catches no break", swap(G, '    exceptions += bullets(tested, "Checks that ' + 'catch no break")\n', "")),
    ("w6", "Charlie's own file lets Claude take a test case out alone", add(H1, "\nClaude takes one out by itself when it catches nothing.\n")),
    ("w6", "the rule that a planted fault is tried only with its own check is removed", swap(S, "each planted fault is tried only with the check of its own promise", "each planted fault is tried with every check")),
    ("t7", "the message at step 6 has the counts of an older moment", swap(G, "table = recount((home", "table = (lambda table, _home: table)((home")),
    ("t7", "the lines of the message have no links", swap(G, 'f"[{words}]({link})" if link else words', "words")),
    ("t7", "the message does not show a planned fault in full", swap(G, 'if name == "Faults not fixed":', "if False:")),
    ("t7", "the message lists the faults that Charlie accepted again", swap(G, ' if not item.split(": ")[0].endswith(", accepted"))', ")")),
    ("t7", "a planned fault that has the word accepted in its text is missing from the message", swap(G, 'if not item.split(": ")[0].endswith(", accepted"))', 'if ", accepted: " not in item)')),
    ("t7", "nobody says that a warning was passed after the message was written", swap(G, ' + [("Warnings passed", warnings_line(run, source, run.read_log(run.log_of(source))))]', "")),
    ("t7", "the message is not written into the report", swap(G, 'source.write_text(report, encoding="utf-8", newline="\\n")', "pass")),
    ("t7", "nobody says that the message has other counts than the page", swap(G, "        if differ:\n", "        if False:\n")),
    ("t7", "a report at step 6 has no line on the weak checks", both(AT_7, sub(THIS, r"^- \*\*Weak checks:\*\*[^\n]*\n", ""))),
    ("t7", "CLAUDE.md does not name the command for the message", swap(C, "python page.py message", "python page.py")),
    ("g3", "the time a run waits for other code counts as work", swap(N, 'turn="another run"', 'turn="Claude"')),
    ("g3", "the page does not say what a run waits for", swap(G, "if last.get(\"waits\"):  # for the computer or", "if last.get(\"full\"):  # for the computer or")),
    ("g3", "the page does not say that a run can go on", swap(N, "if code_settled(other, home) else may", "if False else may")),
    ("g3", "code that is not committed counts as settled", swap(N, ' and not git(folder, "status", "--porcelain", "--", ".", ":(exclude)runs", ":(exclude)TESTED.md")', "")),
    ("g3", "a file that the scripts write makes settled code unsettled", swap(N, ', ":(exclude)TESTED.md"', "")),
    ("g3", "the same wait logged again forgets since when", swap(N, 'if log[-1].get("waits") == words:', "if False:")),
    ("g3", "the page does not say that the code of a stopped run may never come", swap(N, "else may_never_come(other, home) or", "else")),
    ("g3", "a run starts to wait for a stopped run without a word", swap(N, "        print(lost)", "        pass")),
    ("g3", "code that is being corrected counts as settled", swap(N, 'in ("5", "6", "8", "9", "finished")', 'in ("5", "6", "7", "8", "9", "finished")')),
    ("g3", "the code of a merged run does not count as settled", swap(N, 'if git(home, "cat-file", "-e", f"origin/main:runs/{name}.md", check=False) == 0:', "if False:")),
    ("g3", "a run waits for a merge or a verdict", swap(N, "if other != Path(report).stem and code_settled(other, home):", "if False:")),
    ("g3", "a run that waits for Charlie is logged as waiting for other code", swap(N, 'log[-1].get("turn") in (None, "Charlie")', "False")),
    ("g3", "a run waits for a run that does not exist", swap(N, """if other == Path(report).stem or f"run/{other}" not in folders().values():""", "if False:")),
    ("g3", "the page does not say that a run stands still", swap(G, 'still = last.get("turn") == run.NOBODY', "still = None")),
    ("g3", "the switch between the runs does not name a run that stands still", swap(G, "if notes and notes.get(key)", "if False")),
    ("g3", "the log forgets that a run stood still", swap(N, "log = looked(report, log, now)  # the time", "pass  # the time")),
    ("g3", "the time a run stands still counts as work", swap(N, 'timespec="seconds"), **row, "turn": NOBODY}', 'timespec="seconds"), **row, "turn": "Claude"}')),
    ("g3", "a changed file is no sign of work", swap(N, "for name in files:\n            with contextlib", "for name in []:\n            with contextlib")),
    ("g3", "a run that waits for Charlie stands still", swap(N, 'if turn not in ("Claude", NOBODY):', "if not turn:")),
    ("g3", "a run does not stand still while one of its jobs waits for the computer", swap(N, 'if turn not in ("Claude", NOBODY):', 'if turn not in ("Claude", NOBODY) or turn == "Claude" and "waits" in log[-1]:')),
    ("g3", "a run that stands still hides the job that waits for the computer", swap(N, '("left", "runs", "waits", "full", "since")', '("left", "runs")')),
    ("g3", "a run that stood still waits for the computer for good", swap(N, 'not in ("Claude", COMPUTER, NOBODY) or "waits"', 'not in ("Claude", COMPUTER) or "waits"')),
    ("g3", "building the page writes into the logs of the other runs", swap(G, "if path.resolve() == source else", "if True else")),
    ("m_side", "all checks are tried on the copies instead of the one", swap("breaks.py", "        return run_one(copy, " + "fault[0])", "        return run(copy)")),
    ("g3", "one changed file turns the time a run stood still into work", swap(N, "append(report, more[len(log):])", "pass")),
    ("g3", "the log does not say when work began again", swap(N, "if len(seen) > 1 else log", "if False else log")),
    ("g3", "the rule on what a run may wait for is removed", swap(P, "never for the merge or the verdict of another run", "or for its merge")),
    ("g3", "a wait for other code looks unlike a wait for the computer", swap(G, 'f"Waiting for {html.escape(last[', 'f"Standing by for {html.escape(last[')),
    ("m_told", "a full computer is shown as the end of the run", swap(G, "run.ASKED, *run.RESOURCES) else", "run.ASKED) else")),
    ("m_limits", "Charlie's kind for the processor is changed", swap(L, "| Processor in use | 90 % | Hard limit | The", "| Processor in use | 90 % | Warning | The")),
    ("g3", "CLAUDE.md does not name the command for a run that waits", swap(C, "python run.py wait", "python run.py pause")),
    ("m_limits", "the idle time of the processor is counted twice", swap(M, "(system + programs)", "(idle + system + programs)")),
    ("m_limits", "the computer is measured for a tenth of a second", swap(M, "    sleep(1)\n", "    sleep(0.1)\n")),
    ("m_limits", "the memory is a share and no percentage", swap(M, "100 * (1 - memory[2] / memory[1])", "1 - memory[2] / memory[1]")),
    ("m_limits", "another system is measured by a guess", swap(M, '        raise OSError("machine.py cannot measure this computer: it only knows Windows")', "        return 1")),
    ("m_limits", "the line for the memory is taken off", sub(L, r"^\| Memory in use \| 90 % \| Hard limit \| The[^\n]*\n", "")),
    ("m_limits", "Claude raises the limit on the processor", swap(L, "| Processor in use | 90 % | Hard limit | The", "| Processor in use | 95 % | Hard limit | The")),
    ("m_limits", "a full computer aborts the run", swap(L, "Heavy work waits, no run is aborted", "The run is aborted", every=True)),
    ("m_waits", "work starts at the limit", swap(M, "now >= limit", "now > limit")),
    ("m_waits", "only the processor counts", swap(M, "zip(NAMES, used, limits) if now", "zip(NAMES[:1], used, limits) if now")),
    ("m_waits", "the limits are typed in the code", swap(M, "zip(NAMES, used, limits)", "zip(NAMES, used, (90, 90))")),
    ("m_waits", "work waits although there is room", swap(M, "if not reached and not told", "if False")),
    ("m_waits", "work starts at the first free second", swap(M, "CALM = 10", "CALM = 0")),
    ("m_waits", "a full second does not start the ten seconds again", swap(M, "calm = None if reached else look if calm is None else calm", "calm = calm or (None if reached else look)")),
    ("m_waits", "work gives up after half an hour", swap(M, "        look = clock()\n", "        look = clock()\n        if look - began > 1800:\n            raise TimeoutError\n")),
    ("m_waits", "a run of all checks does not ask for room", swap("test.py", '        ask_for' + '_room("all checks")\n', "        pass\n")),
    ("m_waits", "the checks on a copy wait too", swap("test.py", "    if len(sys.argv) == 1:" + "  # not", "    if True:  # not")),
    ("m_waits", "the planted faults do not ask for room", swap("breaks.py", '    findings.room("the ' + 'planted faults")\n', "")),
    ("m_waits", "there is no command for the browser and a new builder", swap(N, "        room(words[1], words[2])\n", "        pass\n")),
    ("m_waits", "CLAUDE.md does not name the command for the browser", swap(C, 'python run.py room "the browser"', "python run.py")),
    ("m_told", "the rule on room on this computer is removed", sub(P, r"^- \*\*Room on this computer\.\*\*[^\n]*\n", "")),
    ("m_waits", "the merge waits where nobody sees it", swap("test.py", 'str(Path(root) / "test.py"), ' + 'str(root)]', 'str(Path(root) / "test.py")]')),
    ("m_waits", "the merge does not say that it waits", swap("test.py", '    elif sys.argv[1:2] == ["merge"]:' + "  # it", "    elif False:  # it")),
    ("m_told", "waiting for the computer counts as work", swap(N, "turn=COMPUTER, **now", 'turn="Claude", **now')),
    ("m_told", "when one of two jobs has its room, the log says that nothing waits", swap(N, "or waits(report):\n        return log", "or False:\n        return log")),
    ("m_told", "a part that is logged during a wait ends the wait in the log", swap(N, 'if row.get("turn") == "Claude":', 'if row.get("turn") == "Claude" and not of:')),
    ("m_told", "while a job waits, the tries and parts of Claude reach no limit", swap(N, 'if step in steps and row["turn"] != COMPUTER and (', 'if step in steps and "waits" not in row and (')),
    ("m_told", "the work of Claude beside a job that waits does not count", swap(N, 'sum(minutes(log, "Claude", until).values())', 'sum(minutes([row if "waits" not in row else {**row, "turn": COMPUTER} for row in log], "Claude", until).values())')),
    ("m_told", "the page says that work beside a job that waits does not count", swap(G, '"Claude works on something else meanwhile, and that time counts." if last["turn"] == "Claude"', '"" if False')),
    ("m_told", "a wait that was killed goes on for good on the page", swap(N, "    if len(over) > len(log):", "    if False:")),
    ("m_told", "the work after a wait that was killed does not count", swap(N, "at\": max([when(log[-1]), *seen])", "at\": datetime.now().astimezone()")),
    ("m_told", "a note whose program is gone still counts as a wait", swap(M, "msvcrt.LK_UNLCK, 1)\n        return False", "msvcrt.LK_UNLCK, 1)\n        return True")),
    ("m_told", "a line about waiting aborts a run that is over its limit", swap(N, 'if step in steps and row["turn"] != COMPUTER and (', "if step in steps and (")),
    ("m_told", "a report that does not exist is accepted in silence", swap(N, "    if report and not Path(report).exists():", "    if False:")),
    ("m_told", "the log does not say why work waits", sub(N, r", full=\[name for name in RESOURCES[^\n]*others\)\], since", ", since")),
    ("m_told", "when a job gets its room, the quiet time before it becomes work", swap(N, "append(report, looked(report, log, datetime.now().astimezone())[len(log):])", "append(report, settled(report, log)[len(log):])")),
    ("m_told", "the end of a wait hides the quiet time before it", swap(N, "quiet(report, log, when(over[-1])) + over[-1:]", "over")),
    ("m_told", "after the waiting the work is not counted", swap(N, "                note.close()\n                line()\n", "                note.close()\n")),
    ("m_told", "waiting is logged while it is Charlie's turn", swap(N, 'if log and log[-1].get("turn") in ("Claude", COMPUTER, NOBODY):', "if log:")),
    ("m_told", "a computer that cannot be measured stops the work", swap(N, '        print(f"{what}: starts without a look at the computer: {fault}")', "        raise")),
    ("m_told", "a broken log stops the work", swap(N, "except (SystemExit, OSError, ValueError) as fault:\n        print(f\"{what}: that", "except (OSError, ValueError) as fault:\n        print(f\"{what}: that")),
    ("m_told", "a log that takes no lines lets the work start at the limit", swap(N, "except (SystemExit, OSError, ValueError) as fault:\n        print(f\"{what}: that", "except (SystemExit, ValueError) as fault:\n        print(f\"{what}: that")),
    ("m_told", "the page does not show what waits", swap(G, 'if last.get("waits"):', "if False:")),
    ("m_told", "a finished run hides how long it waited for the computer", swap(G, "* (room >= 1)", "* 0")),
    ("m_told", "the page has no bars for the computer", swap(G, "dict(zip(run.RESOURCES, used or ()))", "{}")),
    ("m_told", "the page is built without a look at the computer", swap(G, 'more["used"] = ', "_unused = ")),
    ("m_side", "the faults are tried one after the other", swap(M, "len(going) >= workers or not another()", "True")),
    ("m_side", "another fault starts without a look at the computer", swap(M, "or not another()", "")),
    ("m_side", "faults queue up without a new look", swap(M, "len(going) >= workers or ", "")),
    ("m_side", "nothing is tried while there is no room", swap(M, "while going and (", "while (")),
    ("m_side", "a computer that cannot be measured does not hold back a side job", swap(M, "            return False", "            return True")),
    ("m_side", "the answers stand in another order", swap(M, "    return [one.result() for one in started]", "    return [one.result() for one in started[::-1]]")),
    ("m_side", "a failed try goes on", swap(M, "                for one in done:\n                    one.result()\n", "")),
    ("m_side", "the faults have the same priority as Charlie's programs", swap(M, "THIS, LOWER)", "THIS, 0x20)")),
    ("m_side", "the lower priority stays afterwards", swap(M, "THIS, before)", "THIS, LOWER)")),
    ("m_side", "a fault that no longer fits stops the others", swap("breaks.py", "            return " + "stale\n", "            raise\n")),
    ("m_side", "a fault for a check that is gone is found out too late", swap("breaks.py", "        if name not " + "in names:", "        if False:")),
    ("m_side", "planted faults go on starting while other heavy work waits", swap("breaks.py", "not findings" + ".waits() and ", "")),
    ("m_side", "the look at the computer is not passed on", swap("breaks.py", "side_by_side(faults, attempt, " + "room)", "side_by_side(faults, attempt, lambda: True)")),
    ("m_side", "the planted faults look at the processor only", swap("breaks.py", "machine.full(machine" + ".measure(), allowed)", "machine.full(machine.measure()[:1], allowed)")),
    ("j_answer", "the task joins under another cadence", swap("schedule/task.toml", "30min", "5min")),
    ("j_answer", "a run at step 7 asks nothing", swap(K, "page.waits(report) and", "page.waits(report) and self.now != 6 and")),
    ("j_answer", "an aborted run asks nothing", swap(K, "page.waits(report) and", "page.waits(report) and not self.aborted and")),
    ("j_answer", "a run asks something at every step", swap(K, "page.waits(report) and", "self.now > 1 and")),
    ("j_answer", "a decision that the page shows between two stops is left out", swap(K, ' or not words.startswith("Nothing"))', ")")),
    ("j_answer", "a decision that Charlie has answered is asked again", swap(K, ' or not words.startswith("Nothing"))', " or True)")),
    ("j_answer", "words that are left in the summary silence a stop", swap(K, '(self.aborted or self.now in (3, self.real) or not', '(not')),
    ("j_answer", "a decision without a plain number is left out", swap(K, "page.decisions(self.summary)[1:]]", "page.decisions(self.summary)[1:] if row[0].isdigit()]")),
    ("j_answer", "a cell that begins with a sign of its own counts as not written", swap(K, 're.fullmatch(r"<[^<>]*>", cell)', 'cell.startswith("<")')),
    ("j_answer", "signs that nobody sees break the form", swap(K, "for sign in \" \".join(clean(text).split()) if sign.isprintable()", "for sign in \" \".join(clean(text).split())")),
    ("j_answer", "a run that waits for the computer is not blocked", swap(K, 'if self.last.get("waits") else', 'if self.last.get("other") else')),
    ("j_answer", "a background that cannot be made is not told", swap(K, 'lost.append([line(one.title), f"the rest', 'len([line(one.title), f"the rest')),
    ("j_answer", "the words to answer an abort at a limit are left out", swap(K, "if number else", "if False else")),
    ("j_background", "a path takes the words behind it along", swap(K, "(?-i: [A-Z]", "(?: [a-z]")),
    ("j_answer", "one row that is not right hides the others", swap(K, "        return rows or [[", "        return rows if rows and not any(MISSING in row for row in rows) else [[")),
    ("j_answer", "a row that a sign cuts in parts is left out", swap(K, "for row in page.decisions(self.summary)[1:]]", "for row in page.decisions(self.summary)[1:] if len(row) == 5]")),
    ("j_answer", "words behind the link to the page break the form", swap(K, 'https://[\\w./#?=&%+~:-]+', "https://.+")),
    ("j_answer", "an aborted run leaves out the decisions on its table", swap(K, "        rows += [row if", "        rows = rows or [row if")),
    ("j_answer", "an empty line does not fit the form", swap(K, "if sign.isprintable()) or MISSING", "if sign.isprintable())")),
    ("j_answer", "the background cuts a long decision", swap(K, "== MISSING else cell for cell in row]", "== MISSING else line(cell) for cell in row]")),
    ("j_answer", "a stopped run stands as finished", swap(K, '"stopped" if page.stopped(report) else "finished"', '"finished"')),
    ("j_answer", "the background leaves out why a run was aborted", swap(K, '"Why it was aborted", "Solution", "Not saved", "Aborted before", ', "")),
    ("j_answer", "a run whose questions are not written yet is silent", swap(K, " for one in runs if one.waits],", " for one in runs if one.waits and (one.aborted or len(page.decisions(one.summary)) > 1)],")),
    ("j_answer", "a run that Charlie paused asks something", swap(K, " and not self.paused and (", " and (")),
    ("j_answer", "a paused run has no line", swap(K, "one.next()] for one in runs]", "one.next()] for one in runs if not one.paused]")),
    ("j_answer", "a paused run looks as if it goes on", swap(K, "for one in open_ones if not one.paused]", "for one in open_ones]")),
    ("j_answer", "a long decision does not fit the form", swap(K, "if len(text) <= LONGEST else", "if True else")),
    ("j_answer", "the advice is left out", swap(K, '"advice": line(advice)', '"advice": "see the page"')),
    ("j_answer", "the words to answer with are left out", swap(K, '"answer": line(reply)', '"answer": "yes"')),
    ("j_answer", "the run that waits for Charlie does not stand first", swap(K, "key=lambda one: not one.waits) + over", "key=lambda one: one.waits) + over")),
    ("j_answer", "the finished runs stand in the order of their names", swap(K, "run.when(one.last).timestamp() if one.log else 0", "0")),
    ("j_answer", "the last events stand with the oldest first", swap(K, "key=lambda one: one[:3], reverse=True)", "key=lambda one: one[:3])")),
    ("j_answer", "the words change with the time", swap(K, "ended(path, run.read_log(run.log_of(path)))", "run.looked(path, run.read_log(run.log_of(path)), run.datetime.now().astimezone())")),
    ("j_answer", "a run that waits for another one is not blocked", swap(K, 'if one.state == "waits"]', 'if one.state == "blocked"]')),
    ("j_answer", "the link to the page is left out", swap(K, "for link in links[:1]", "for link in links[:0]")),
    ("j_background", "the background leaves out the old words of a promise", swap(K, 'if old.strip("- ") else', "if False else")),
    ("j_background", "the background leaves out what is not covered", swap(K, " Not covered: {hole}", "")),
    ("j_background", "the background leaves out the reasons of a decision", swap(K, "Why: {dot(why)} The words", "The words")),
    ("j_background", "the background leaves out what Charlie answered", swap(K, "for n in (3, one.real, one.real + 1) if", "for n in () if")),
    ("j_background", "the background leaves out the pictures", swap(K, "ways = [row for row in table if", "ways = [row for row in table if False and")),
    ("j_background", "the background of a paused run is left out", swap(K, "    for one in open_ones:\n", "    for one in [one for one in open_ones if not one.paused]:\n")),
    ("j_background", "the background leaves out the open issues", swap(K, '"issues": issues(home)', '"issues": ""')),
    ("j_background", "a crossed arrow is told as one that leads there", swap(K, '"is blocked at"', '"leads to"')),
    ("j_background", "the background shows test cases", swap(K, "Not covered: {hole}", "Not covered: {hole} {_cases}")),
    ("j_background", "the answer shows a path of this computer", swap(K, 'r"(?i)(?:', 'r"(?i)never(?:')),
    ("j_background", "the answer shows an e-mail address", swap(K, '"(an e-mail address)": r"', '"(an e-mail address)": r"never')),
    ("j_background", "the answer shows a key", swap(K, '"(a key)", key) for key in KEYS', '"(a key)", key) for key in KEYS[:0]')),
    ("j_background", "an agent may answer for Charlie", swap(K, "You never answer for Charlie", "You may answer for Charlie")),
    ("j_background", "of two runs with the same name one is lost", swap(K, "if titles.count(one.title) > 1 else", "if False else")),
    ("j_background", "the background tells what an earlier pass built", swap(K, "if one.now >= one.real else []", "if True else []")),
    ("j_background", "the background has the first decision only", swap(K, "for number, what, advice, why, reply in rows)", "for number, what, advice, why, reply in rows[:1])")),
    ("j_background", "the background of a paused run leaves out its decisions", swap(K, "if one.waits or page.waits(report):", "if one.waits:")),
    ("j_background", "the open issues are the ones of an old main", swap(K, "newest.stdout if not newest.returncode else", "")),
    ("j_background", "the planned faults are left out", swap(K, "*planned] if planned else [])", "] if planned else [])")),
    ("j_background", "the second name of a person stays when a path is hidden", swap(K, "(?:users[\\\\/][^", "(?:nobody[\\\\/][^")),
    ("j_looks", "the task leaves files behind", swap(K, "sys.dont_write_bytecode = True", "sys.dont_write_bytecode = False")),
    ("j_looks", "the task writes into the log of a run", swap(K, "log = ended(path, run.read_log(run.log_of(path)))", "log = run.look(path, run.datetime.now().astimezone())")),
    ("j_looks", "a step calls the task", swap(N, "import contextlib\n", "import contextlib  # schedule/task.py is called at each step\n")),
    ("j_looks", "a report that cannot be read stops the task", swap(K, "except ValueError as fault", "except KeyError as fault")),
    ("j_looks", "a log that cannot be read stops the task", swap(K, "        except SystemExit:\n", "        except KeyError:\n")),
    ("j_looks", "a log that cannot be read is not told", swap(K, 'lost.append([line(title), "the log of its times cannot be read"])', "pass")),
    ("c_one_question", "a run goes on to the build while Charlie has not answered on an old test case", swap(N, "if steps is STEPS and (left_open", "if False and (left_open")),
    ("c_one_question", "a run goes on to the build and says nothing about the old test cases", swap(N, "    if not rows and STAYS not in part:", "    if False:")),
    ("c_one_question", "a test case that only moves holds up the build", swap(N, 'not row[0].startswith("Moved: ") and ', "")),
    ("c_one_question", "any word counts as a yes to an old test case", swap(N, "not YES.fullmatch(row[-1])", 'not row[-1]')),
    ("c_one_question", "a new run does not write down that it has nine steps", swap(N, '        row["steps"] = len(STEPS)\n', "        pass\n")),
    ("c_one_question", "the log of a run with ten steps is read with today's numbers", swap(N, 'return STEPS if log and log[0].get("steps") == len(STEPS) else TEN', "return STEPS")),
    ("c_one_question", "the times of the runs with ten steps count for the wrong steps", swap(N, "(STEPS, [by_today(past) for past in history])", "(STEPS, history)")),
    ("c_one_question", "a finished run loses its ten steps on the page", sub(G, r'return TEN if re\.search\([^\n]* else STEPS', "return STEPS")),
    ("c_one_question", "a new run has ten steps on the page", sub(G, r'return TEN if re\.search\([^\n]* else STEPS', "return TEN")),
    ("c_one_question", "something is built before its new test case has failed, and nobody notices", swap("tests/control.py", "    if not nine(report) or not 5 <= " + "at_step(report) <= 11:", "    if True:")),
    ("c_one_question", "a run of another repo may leave out what failed first", swap("test.py", "control.failed_first_reason, " + "control.sorted_reason", "control.sorted_reason")),
    ("c_one_question", "an old planted fault is taken out while the run builds, and nobody notices", swap("tests/control.py", "    if not nine(here) or not 4 <= " + "at_step(here) <= 11:", "    if not nine(here) or not 5 <= at_step(here) <= 11:")),
    ("c_one_question", "the loop no longer says that one answer covers both", swap(H2, "One answer covers both, and nothing", "Nothing")),
    ("c_one_question", "the loop no longer says that Claude leaves a late old test case alone", swap(H2, "it asks you then and leaves it alone until you answer", "it changes it")),
    ("c_one_question", "the report form has no place for what failed first", sub(T, r"^- \*\*Failed first:\*\*[^\n]*\n", "")),
    ("c_sorting", "the report form has no place for where an idea goes", sub(T, r"^## Where each idea goes\n.*?(?=^## )", "")),
    ("c_sorting", "a new session is not told to look at the promises there are", swap(C, "Compare each idea and each bug with `human-doc/promises.md` first", "Write a promise for each idea")),
    ("c_sorting", "a run needs no word on where its ideas go", swap("tests/control.py", '        return "the report does not say where ' + 'each idea goes"\n', "        return None\n")),
    ("c_sorting", "a new promise stands there and no idea asks for it", swap("tests/control.py", 'if mark in ("New", "Changed") and mark not in ' + "named.get(number, set()):", "if False:")),
    ("c_sorting", "an idea that Claude is not sure about is built", swap("tests/control.py", 'if goes[1] == "Not sure" ' + "and last:", "if False:")),
    ("c_sorting", "a promise is new, reworded or merged without a yes", swap("tests/control.py", 'if last and goes[1] != "A part is ' + 'missing" and not YES.fullmatch(charlie):', "if False:")),
    ("c_sorting", "the closest promise does not have to be there", swap("tests/control.py", 'known and closest[:4] != ' + '"None" and any(', "False and any(")),
    ("c_sorting", "an idea may go anywhere", swap("tests/control.py", '            return f"the report does not say in one of the ' + 'known ways where this goes: {what[:60]}"\n', "            continue\n")),
    ("c_sorting", "a bug has no line that says where it goes", swap("tests/control.py", "if row[0] not in [one[0] " + "for one in rows]", "if False")),
    ("c_sorting", "the page does not show where an idea goes", swap(G, '("Where each ' + 'idea goes", ["Idea', '("Nowhere", ["Idea')),
    ("c_sorting", "a run of another repo may leave out where its ideas go", swap("test.py", "control.failed_first_reason, " + "control.sorted_reason,", "control.failed_first_reason,")),
    ("c_folder", "the picture leaves out that two promises can say the same", swap("human-doc/loop.svg", "Two say nearly the same", "Two of them")),
    ("c_folder", "the loop does not say what happens when Claude is not sure where an idea goes", swap(H2, "it names the closest promise and asks you", "it decides")),
    ("c_one_question", "a missing part of an old promise is built before its new test case has failed", swap("tests/control.py", "+ [number for _what, numbers in " + "parts_missing for number in numbers]", "")),
    ("c_one_question", "a missing part does not say which promise it belongs to", swap("tests/control.py", "    if unnamed := next((what for what, numbers in " + "parts_missing if not numbers), None):", "    if unnamed := None:")),
    ("c_one_question", "a bug that already says how its test case failed has to say it twice", swap("tests/control.py", ' and row[0] not in bugs]  # a bug ' + 'says it', ']  # a bug says it')),
    ("c_one_question", "a run goes on to the build and does not say where its ideas go", swap(N, "    if not ideas:\n", "    if False:\n")),
    ("c_one_question", "a run goes on to the build with an idea that Claude is not sure about", swap(N, 'idea[2].startswith("Not sure") or ', "")),
    ("c_one_question", "a run goes on to the build with a new promise that has no yes", swap(N, 'or not idea[2].startswith("A part is missing") and not YES.fullmatch(idea[3])', "")),
    ("c_one_question", "Charlie's no to one old test case stops the whole build", swap(N, " and not NO.fullmatch(row[-1])", "")),
    ("c_one_question", "a no without Charlie's words counts as an answer", swap(N, r"(?!\W*his words|\W*their words)", "")),
    ("c_one_question", "the time of the tests counts as time of the build in an older run", swap(N, "(TEN, history) if steps_of(log) is TEN and steps_of(history[0]) is TEN else ", "")),
    ("c_sorting", "the report of another run has to name the promises of today", swap("tests/control.py", "return now | before if report " + "== here else None", "return now | before")),
    ("c_one_question", "a missing part that became no failing test case passes as a bug", swap("tests/control.py", ' if not row[3].startswith("New ' + 'promise")]', "]")),
    ("c_one_question", "an older run is measured by runs of the other loop too", swap(N, "return [past for past in history if steps_of(past) is TEN] or history if steps_of(log) is TEN else history", "return history")),
    ("c_sorting", "a run may not name the promise that it merges away", swap("tests/control.py", "return now | before if report " + "== here else None", "return now if report == here else None")),
    ("r4", "the tests of an older run lose a field and nobody notices", sub(R, r"(^## Step 4\. .*?)^- \*\*Evidence:\*\*[^\n]*\n", r"\1")),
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


ONE = """import importlib.util, json, sys
spec = importlib.util.spec_from_file_location("test", sys.argv[2])
test = importlib.util.module_from_spec(spec)
spec.loader.exec_module(test)
check = next(check for _title, rows in test.GROUPS for _promise, check in rows if check and check.__name__ == sys.argv[3])
reason = test.reason_of(check, test.read("PRINCIPLES.md"))
print("\\n" + json.dumps([check.__name__, reason and str(reason)]))"""


def run_one(root, name):
    """Run one check of the test command on one folder: why it fails, or nothing when it passes. A LookupError when the check gave no answer.

    A program of its own does that. The test command itself has no way to run less than every check."""
    done = subprocess.run([sys.executable, "-B", "-c", ONE, str(root), str(ROOT / "test.py"), name], capture_output=True, text=True,
                          encoding="utf-8", env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    try:
        ran, reason = json.loads((done.stdout.splitlines() or [""])[-1])
    except (ValueError, TypeError):
        ran = None
    if ran != name:
        return LookupError(f"its check did not run: {((done.stderr or '').strip().splitlines() or ['it ended without a word'])[-1].split(':')[0]}")
    return reason


def judged(faults, sound, answers):
    """From check -> the faults it caught, and those it missed; then the faults that were caught only because the check crashed.

    Only a check that ran and that passes on the unbroken repo can catch a fault."""
    hit, missed, crashed = {}, {}, []
    for (name, what, _edit), answer in zip(faults, answers):
        why = f" ({answer})" if isinstance(answer, LookupError) else " (its check fails before anything is broken)" if name not in sound else ""
        (hit if answer and not why else missed).setdefault(name, []).append(what + why)
        if not why and str(answer).startswith("the check crashed: "):
            crashed.append(f"{what}: {answer.split(': ')[1]}")
    return hit, missed, crashed


EVERY = 5  # seconds between two looks at the computer while the checks run once


def watched(work, look):
    """What the work gives, the seconds it took, and whether the computer was full at each look: before it and while it ran."""
    def timed():
        began = time.monotonic()
        return work(), time.monotonic() - began
    looks = [look()]
    with ThreadPoolExecutor(1) as pool:
        job = pool.submit(timed)
        while not wait([job], timeout=EVERY).done:
            looks.append(look())
    return *job.result(), looks


def attempt(fault):
    """Plant one fault in a fresh copy and run the check of its own promise on it. A fault that no longer fits is an answer too."""
    (ROOT / "TESTED.md").touch()  # a sign of work: without one the run would count as standing still
    with tempfile.TemporaryDirectory() as folder:
        copy = Path(folder) / "copy"
        shutil.copytree(ROOT, copy, ignore=SKIP)
        try:
            fault[2](copy)
        except LookupError as stale:
            return stale
        return run_one(copy, fault[0])


def try_all(faults, names, machine, room):
    """The answers for all faults in their order, tried side by side while there is room."""
    for name, _what, _edit in faults:
        if name not in names:
            sys.exit(f"a break is aimed at a check that no longer exists: {name}. Aim it at the check that took over.")
    return machine.side_by_side(faults, attempt, room)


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


def tests_now(home):
    """A short sign of the test files of a repo: each file with test in its path, breaks.py, and each file that a test command names. It changes with every one of them, and not with a report, a page or a log that git leaves out."""
    home = Path(home)
    done = subprocess.run(["git", "-C", str(home), "-c", "core.quotepath=false", "ls-files", "-co", "--exclude-standard"], capture_output=True, text=True, encoding="utf-8") if (home / ".git").exists() else None
    names = set(done.stdout.splitlines()) if done else {path.relative_to(home).as_posix() for path in home.rglob("*") if "__pycache__" not in path.parts}
    commands = re.findall(r"gstack:verify: (.+?) -->", (home / "CLAUDE.md").read_text(encoding="utf-8", errors="replace")) if (home / "CLAUDE.md").exists() else []
    with contextlib.suppress(OSError, ValueError, AttributeError):
        commands += [str(fault.get("check", "")) for fault in json.loads((home / "tests" / "faults.json").read_text(encoding="utf-8"))]
    named = set(re.findall(r"[\w./-]+", re.sub(r"\"[^\"]*\"", " ", " ".join(commands)))) if done else set()  # code in quotes names what it tests, not a test file
    mine = sorted(name for name in names if (home / name).is_file() and not name.endswith((".md", ".log")) and not name.startswith(("runs/", "pages/")) and (TEST_FILE.search(name) or name == "breaks.py" or name in named))
    return hashlib.sha256(b"".join(name.encode() + b"\0" + (home / name).read_bytes().replace(b"\r\n", b"\n") for name in mine)).hexdigest()[:12]


TEST_FILE = re.compile(r"(?i)(?:^|[/._-])(?:tests?\d*|conftest|specs?)(?:[/._-]|$)|(?-i:Tests?\.\w+$|(?:^|/)Test[A-Z])")
TEST_NAME = re.compile(r"""\bdef (test\w*|\w+_test)\b|\bfunc (Test\w+)|\b(?:it|test|describe|specify)(?:\.(?!(?:skip|todo)\b)\w+)?[ (]\s*(["'`])(.+?)\3""")


def last_main(home):
    """The branch where the last finished run ended: the main on GitHub, or the local one when there is none on GitHub."""
    return next((name for name in ("origin/main", "main") if not subprocess.run(["git", "-C", str(home), "rev-parse", "--verify", "-q", name], capture_output=True).returncode), None)


def lost_tests(home):
    """The tests of another repo that are gone, skipped or commented out since the last finished run, by their names, and each test file without such names that is gone. A test that only moved is not gone; one with another name is."""
    def named(text):
        text = re.sub(r"(?m)^[ \t]*(?:#|//|\*).*$", "", text)
        if re.search(r"(?m)^pytestmark\s*=\s*\[?\s*pytest\.mark\.skip\b", text):
            return Counter()
        text = re.sub(r"(?im)^[ \t]*@[\w.]*\bskip\w*(?:\([^()]*\))?[^\n]*\n(?:[ \t]*@[^\n]*\n)*[^\n]*", "", text)
        return Counter(found[1] or found[2] or found[4] for found in TEST_NAME.finditer(text))
    def git(*words):
        return subprocess.run(["git", "-C", str(home), "-c", "core.quotepath=false", *words], capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
    def tests(names):
        return [name for name in names if TEST_FILE.search(name) and not name.endswith((".md", ".log")) and not name.startswith(("runs/", "pages/"))]
    start = git("merge-base", last_main(home) or "HEAD", "HEAD").strip() or "HEAD"
    old = {name: git("show", f"{start}:{name}") for name in tests(git("ls-tree", "-r", "--name-only", start).splitlines())}
    here = [name for name in tests(git("ls-files", "-co", "--exclude-standard").splitlines()) if (Path(home) / name).is_file()]
    new = [(Path(home) / name).read_text(encoding="utf-8", errors="replace") for name in here]
    left = sum((named(text) for text in new), Counter())
    out = [f'Taken out: the test "{one}"' for one in sorted(sum((named(text) for text in old.values()), Counter()) - left)]
    return out + [f"Taken out: the test file {name}" for name, text in old.items() if name not in here and not named(text) and text not in new]


def uncompared(home):
    """Why the test cases cannot be compared with the last finished run, or nothing. A run that a main of this computer already holds would be compared with itself."""
    def git(*words):
        return subprocess.run(["git", "-C", str(home), *words], capture_output=True, text=True, encoding="utf-8")
    if (last := last_main(home)) != "main":
        return "" if last else "Unknown: there is no branch named main"
    held = git("merge-base", "--is-ancestor", "HEAD", "main").returncode == 0 and git("rev-parse", "HEAD").stdout != git("rev-parse", "main").stdout
    return "Unknown: the local main already holds every commit of this run and more" if held else ""


def signed(table):
    """The table with a sign of the test files it tried and of the list that needs Charlie's yes, so that a change by hand is noticed. The page may still renew the lines on open issues."""
    bare = re.sub(r"(?m)^- \*\*Table signed:\*\* .*\n", "", table)
    held = re.findall(r"(?ms)^- \*\*Test files tried:\*\* [^\n]*|^## Test cases that need Charlie's yes\n.*?(?=^## |\Z)", bare)
    sign = hashlib.sha256("\n".join(part.strip() for part in held).encode()).hexdigest()[:12]
    return re.sub(r"(?m)^(- \*\*Test files tried:\*\* .*\n)", lambda found: f"{found[1]}- **Table signed:** {sign}\n", bare, count=1)


def lost_elsewhere(old_faults, old_table, faults, now):
    """The same for another repo: the planted faults that are off its list, and those that its tests caught at the end of the last finished run and miss now."""
    def edit(fault):
        return tuple(fault.get(name, fault["what"]) for name in ("file", "old", "new"))
    names, before = [fault["what"] for fault in faults], [fault["what"] for fault in old_faults]
    reworded = {edit(fault): fault["what"] for fault in faults if fault["what"] not in before}
    then = "; ".join(cells[6] for row in old_table.splitlines() if len(cells := [cell.strip() for cell in row.strip().strip("|").split("|")]) == len(HEADER))
    out = []
    for fault in old_faults:
        what = fault["what"] if fault["what"] in names else reworded.get(edit(fault))  # the same fault in other words is not gone
        if not what:
            out.append(f'Taken out: the planted fault "{fault["what"]}"')
        elif what not in now and f"; {fault['what'].replace('|', '/')}; " in f"; {then}; ":
            out.append(f'Weaker: the tests for "{fault.get("where", "All")}" (it no longer catches: {what})')
    return out


def with_rows(table, promises):
    """The table with one row for each promise as it reads now, so that a new or reworded one does not make its own check fail before a fault is planted."""
    lines, rows = table.splitlines(), {}
    at = next((n for n, line in enumerate(lines) if line == "| " + " | ".join(HEADER) + " |"), None)
    if at is None:
        return table
    end = next((n for n in range(at, len(lines)) if not lines[n].startswith("|")), len(lines))
    for line in lines[at + 2:end]:
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        rows[cells[3]] = cells
    fresh = [[title, str(number), promise.replace("|", "/"), name or "none", *(rows.get(name) or ["", "", "", "", "fail" if name else "no check", f"0 of {sum(fault[0] == name for fault in BREAKS)}", "Never shown to fail", "None", "None"])[4:]] for title, number, promise, name in promises]
    return "\n".join(lines[:at + 2] + ["| " + " | ".join(cells) + " |" for cells in fresh] + lines[end:]) + "\n"


def sound_in_a_copy(names):
    """Of these checks, the ones that pass in a copy without a fault. The faults are planted in such copies, so it does not count that the report or the table of the open run is not up to date yet."""
    with tempfile.TemporaryDirectory() as folder:
        copy = Path(folder) / "copy"
        shutil.copytree(ROOT, copy, ignore=SKIP)
        return [name for name in names if run_one(copy, name) is None]


def lost_cases(old_tests, new_tests, old_breaks, new_breaks, before, now):
    """The older test cases that are taken out, switched off or weaker, one line each. Before and now say which planted faults each check caught."""
    def faults(source):
        return [(item.elts[0].value, item.elts[1].value, ast.dump(item.elts[2])) for item in listed(source, "BREAKS") if len(item.elts) == 3 and isinstance(item.elts[1], ast.Constant)]
    named = {text: name for text, name in promises_in(new_tests)}
    kept, planted, caught = set(named.values()), {what for _name, what, _edit in faults(new_breaks)}, {what for some in now.values() for what in some}
    called = {name: name if name in kept else named.get(text) for text, name in promises_in(old_tests)}  # a check with a new name and the same promise is the same check
    older = {what for _name, what, _edit in faults(old_breaks)}
    reworded = {(name, edit): what for name, what, edit in faults(new_breaks) if what not in older}
    as_now = {what: what if what in planted else reworded.get((called.get(name), edit)) for name, what, edit in faults(old_breaks)}  # and so is the same fault in other words
    out, then, one = [], {name for _text, name in promises_in(old_tests)}, Counter(called.values())  # how many older checks each check of today stands for
    for text, name in promises_in(old_tests):
        left = {as_now[what] for what in before.get(name, []) if as_now.get(what)}
        if not called[name]:
            out.append(f'Taken out: "{text}"')
        elif called[name] != name and (called[name] in then or one[called[name]] > 1) or left and left <= caught and not left & set(now.get(called[name], [])):
            out.append(f'Merged: "{text}" (another test case catches what it caught)')
        elif lost := [as_now[what] for what in before.get(name, []) if as_now.get(what) and as_now[what] not in caught]:
            out.append(f'Weaker: "{text}" (it no longer catches: {"; ".join(lost)})')
    return out + [f'Taken out: the planted fault "{what}"' for name, what, _edit in faults(old_breaks) if called.get(name) and not as_now[what]]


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
        return "Unknown: there is no branch named main, so the checks are compared with the last commit"
    if merged:
        return "Unknown: main already holds every commit of this branch and more, so the checks are compared with the last commit"
    if behind:
        return "Unknown: the local main is behind the one on GitHub, so changes of an earlier run may be listed as changes of this one"
    return ""


def git(*words):
    done = subprocess.run(["git", "-C", str(ROOT), *words], capture_output=True, text=True, encoding="utf-8")
    return done.returncode, done.stdout.strip()


def at_last_run(name, home=ROOT):
    """A file as it was at the end of the last finished run: where this run's branch left main, or the last commit when git cannot tell; None when there is none."""
    base = subprocess.run(["git", "-C", str(home), "merge-base", last_main(home) or "HEAD", "HEAD"], capture_output=True, text=True, encoding="utf-8")
    start = base.stdout.strip() if base.returncode == 0 and base.stdout.strip() else "HEAD"
    done = subprocess.run(["git", "-C", str(home), "show", f"{start}:{name}"], capture_output=True, text=True, encoding="utf-8")
    return done.stdout if done.returncode == 0 else None


def lines(text):
    return len(text.splitlines()) if text else 0


def weak(old_table, found, changed):
    """The weak checks open at the start of a run, from the table of that time, and now, and the ones still open on a promise the run changed."""
    start = re.search(r"\*\*Weak checks:\*\* (\d+) open", old_table or "")
    still = [one for one in found if one["kind"] == "weak check"]
    return int(start.group(1)) if start else None, len(still), [f"#{one['number']} ({one['where']})" for one in still if one["where"] in changed]


def finding_lines(found, repo, old_table, changed):
    """What TESTED.md says of the open issues: the counts for its top, and the lists for its end."""
    faults = {state: [one for one in found if one["state"] == state] for state in ("planned", "accepted")}
    start, now, still = weak(old_table, found, changed)
    head = [f"- **Open gaps:** {len(found)}",
            "- **Faults not fixed:** " + ", ".join(f"{len(some)} {state}" for state, some in faults.items()),
            f"- **Weak checks:** {now} open, " + ("start not known" if start is None else f"{start} when the run started"),
            f"- **Rests on Claude:** {sum(one['kind'] == 'rests on Claude' for one in found)}",
            f"- **Issues:** https://github.com/{repo}/issues"]
    lists = {"Gaps that belong to no single promise": [f"#{one['number']}: {one['title']}" for one in found if one["where"] == "All"],
             "Faults that are not fixed": [f"#{one['number']}, {one['where']}, {state}: {one['text']}" for state, some in faults.items() for one in some],
             "Weak checks open on promises this run changed": still}
    return head, [line for title, items in lists.items() for line in ("", f"## {title}", "", *(f"- {item}" for item in items or ["None"]))]


def issue_lines(checks, found, repo, home=ROOT):
    """The lines about the open issues, with the ones on a promise that this run changed or added."""
    old = at_last_run("test.py", home)
    known = {text for text, _name in promises_in(old)} if old else None
    reworded = {f"{title}, {number}" for title, rows in checks.GROUPS for number, (promise, _check) in enumerate(rows, start=1) if known is not None and promise not in known}
    return finding_lines(found, repo, at_last_run("TESTED.md", home), reworded)


def recounted(table, head, tail, found):
    """TESTED.md with the open issues of now. What the breaks showed stays as it was."""
    rows = table.splitlines()
    first = next(n for n, row in enumerate(rows) if row.startswith("- **Open gaps:**"))
    grew = next(n for n, row in enumerate(rows) if row.startswith("- **Tests grew:**"))  # an older table has fewer lines before it
    rows = rows[:first] + head + rows[grew:rows.index(tail[1]) - 1]
    for n, row in enumerate(rows):
        cells = row.split(" | ")
        if len(cells) == len(HEADER) and cells[1].isdigit():
            rows[n] = " | ".join([*cells[:-1], ", ".join(f"#{one['number']}" for one in found if one["where"] == f"{cells[0][2:]}, {cells[1]}") or "None"]) + " |"
    return "\n".join(rows + tail) + "\n"


def counter(other=None):
    """Ask for the open issues once, of core or of another repo. The answer puts their counts and lists of now in the text of a folder's TESTED.md, and changes no file."""
    findings = load("run")
    findings.HOME = other
    found, repo = findings.open_findings(), findings.repo()
    if other:  # its promises are in its own tests, so nobody knows which ones a run changed
        return lambda table, home: recounted(table, *finding_lines(found, repo, at_last_run("TESTED.md", home), set()), found)
    return lambda table, home: recounted(table, *issue_lines(load("test", home), found, repo, home), found)


def load(name, home=ROOT):
    spec = importlib.util.spec_from_file_location(name, Path(home) / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def of_another_repo(home):
    """Plant the faults that another repo lists, one at a time in a copy of it, and run the check of the promise each one breaks: the command it names, or all tests of that repo. A fault that is missed is named, and TESTED.md in that repo gets the result."""
    findings, home = load("run"), Path(home).resolve()
    helper = findings.adoption()
    findings.HOME = helper.repo_for_run(home) or sys.exit(f"refused: {home} is no other repo. For core give no path.")
    command, sign = helper.test_command(home), tests_now(home)
    try:
        faults = json.loads((home / "tests" / "faults.json").read_text(encoding="utf-8"))
        assert faults and all(isinstance(fault[name], str) for fault in faults for name in ("what", "file", "old", "new", *{"where", "check"} & set(fault)))
    except (OSError, ValueError, LookupError, TypeError, AssertionError):
        sys.exit(f"refused: {home.name} has no list of planted faults that can be read. Write tests/faults.json: a list with what, file, old and new for each fault, where, such as \"The page, 1\", for the promise it breaks, and check, the command that runs only the check of that promise.")
    found, repo = findings.open_findings(), findings.repo()  # first of all, as for core
    report = home / "runs" / f"{findings.git(home, 'branch', '--show-current').removeprefix('run/')}.md"
    findings.room("the planted faults", report if report.exists() else "")
    planted = [(fault.get("where", "All"), fault["what"], swap(fault["file"], fault["old"], fault["new"])) for fault in faults]
    own = {**{where: command for where, _what, _edit in planted}, **{fault.get("where", "All"): fault["check"] for fault in faults if "check" in fault}}

    def fails(check, edit=lambda _copy: None):
        """Whether a command fails on a copy of the repo, with a fault in it or without one. A fault that no longer fits is an answer too."""
        report.touch() if report.exists() else None  # a sign of work, as for core
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
            copy = Path(folder) / "copy"
            shutil.copytree(home, copy, ignore=SKIP)
            try:
                edit(copy)
            except LookupError as stale:
                return stale
            return subprocess.run(check, cwd=copy, shell=True, capture_output=True).returncode != 0
    began, later = datetime.now().astimezone(), []
    broken, seconds, looks = watched(lambda: fails(command), findings.is_full)
    if broken:
        sys.exit(f"refused: the tests of {home.name} fail before a fault is planted")
    between, start = datetime.now().astimezone(), time.monotonic()
    sound = {check: check == command or not fails(check) for check in own.values()}
    fine = [where for where, check in own.items() if sound[check]]
    answers = [later.append(findings.is_full()) or fails(own[where], edit) for where, _what, edit in planted]
    minutes, ended = (time.monotonic() - start) / 60, datetime.now().astimezone()
    later.append(findings.is_full())
    hit, missed, _crashed = judged(planted, fine, answers)
    if report.exists():  # its promises are in its own tests, so nobody counts them
        findings.keep_numbers(report, None, len(faults), (seconds, findings.was_full(report, began, between, looks)), (minutes, findings.was_full(report, between, ended, later)))
    rows = []
    for where, check in own.items():
        group, _, number = where.rpartition(", ")
        caught, lost = hit.get(where, []), missed.get(where, [])
        rows.append([group or where, number if group else "1", f"Promise {where} of {findings.HOME.name}", "all its tests" if check == command else check, "pass" if where in fine else "fail", f"{len(caught)} of {len(caught) + len(lost)}", "; ".join(caught) or "Never shown to fail", "; ".join(lost) or "None",
                     ", ".join(f"#{one['number']}" for one in found if one["where"] == where) or "None"])
    idle = [f"The check for {where} catches no break: Claude makes it stronger" for where in fine if where not in hit]
    head, tail = finding_lines(found, repo, at_last_run("TESTED.md", home), set())
    caught, lost = sum(map(len, hit.values())), [what for some in missed.values() for what in some]
    out = ["# What is tested", "", "Written by `python breaks.py PATH` of core. Do not edit it by hand.", "", f"- **Promises with a check:** {len(rows)} with a planted fault", f"- **Breaks caught:** {caught} of {len(faults)}", f"- **Test files tried:** {sign}",
           *head, "- **Tests grew:** not counted", "- **What they test grew:** not counted", "", "| " + " | ".join(HEADER) + " |", "| " + " | ".join("---" for _ in HEADER) + " |"]
    out += ["| " + " | ".join(cell.replace("|", "/") for cell in row) + " |" for row in rows]
    with contextlib.suppress(ValueError):  # a list that could not be read then has no older faults to miss
        old = [fault for fault in json.loads(at_last_run("tests/faults.json", home) or "[]") if isinstance(fault, dict) and "what" in fault]
        going = lost_elsewhere(old, at_last_run("TESTED.md", home) or "", faults, [what for some in hit.values() for what in some])
        going = [uncompared(home)] if uncompared(home) else [*going, *lost_tests(home)]
        out += ["", "## Test cases that need Charlie's yes", ""] + [f"- {line}" for line in going or ["None"]]
    out += ["", "## Checks that catch no break", ""] + [f"- {line}" for line in idle or ["None"]] + tail
    (home / "TESTED.md").write_text(signed("\n".join(out) + "\n"), encoding="utf-8", newline="\n")
    print(f"Breaks caught in {home.name}: {caught} of {len(faults)}.")
    if lost:
        sys.exit("missed: " + "; ".join(lost))


def main(other=None):
    if other:
        return of_another_repo(other)
    sys.stdout.reconfigure(errors="replace") if hasattr(sys.stdout, "reconfigure") else None  # a sign the computer cannot print stops nothing
    checks, findings, sign = load("test"), load("run"), tests_now(ROOT)  # as they are before the first fault: a change meanwhile needs another pass
    found, repo = findings.open_findings(), findings.repo()  # first of all: without GitHub nothing is counted and nothing is written
    promises = [(title, number, promise, check.__name__ if check else "")
                for title, group in checks.GROUPS for number, (promise, check) in enumerate(group, start=1)]
    key = {name: (title, number) for title, number, _promise, name in promises if name}

    findings.room("the planted faults")
    machine, allowed = findings.computer(), findings.allowed()
    began, later = datetime.now().astimezone(), []
    table = ROOT / "TESTED.md"
    if table.exists():
        table.write_text(with_rows(table.read_text(encoding="utf-8"), promises), encoding="utf-8", newline="\n")

    def room():
        """Whether another fault may start. Each look at the computer is kept, also one that could not tell."""
        later.append(None)
        later[-1] = bool(machine.full(machine.measure(), allowed))
        return not findings.waits() and not later[-1]
    sound, seconds, looks = watched(lambda: run(ROOT), findings.is_full)  # a check that fails before any break is made cannot be credited with catching one
    again = sound_in_a_copy([name for name, where in key.items() if not sound.get(where)])
    between, start = datetime.now().astimezone(), time.monotonic()
    answers = try_all(BREAKS, key, machine, room)
    minutes, ended = (time.monotonic() - start) / 60, datetime.now().astimezone()
    later.append(findings.is_full())
    fine = [name for name, where in key.items() if sound.get(where) or name in again]
    hit, missed, crashed = judged(BREAKS, fine, answers)

    branch = git("rev-parse", "--abbrev-ref", "HEAD")[1]
    if branch.startswith("run/"):
        report = ROOT / "runs" / f"{branch.removeprefix('run/')}.md"
        findings.keep_numbers(report, len(promises), len(BREAKS), (seconds, findings.was_full(report, began, between, looks)), (minutes, findings.was_full(report, between, ended, later)))
    told = {name: promise for _title, _number, promise, name in promises}
    idle = [f'The check for "{told[name]}" catches no break: Claude makes it stronger' for name in fine if not hit.get(name)]

    # what changed since the last finished run: the older checks, what they rely on, and the older breaks
    old_tests, old_table, old_breaks = (at_last_run(name) for name in ("test.py", "TESTED.md", "breaks.py"))
    older, going = [], []
    head, tail = issue_lines(checks, found, repo)
    last = last_main(ROOT)
    warning = start_warning(git("rev-parse", "--abbrev-ref", "HEAD")[1], bool(last), False, bool(last) and git("merge-base", "--is-ancestor", "HEAD", last)[0] == 0 and git("rev-parse", "HEAD") != git("rev-parse", last))
    if warning and old_tests is not None:
        older.append(warning)
    if old_tests is None:
        older.append("Unknown: git holds no last finished run to compare the checks with")
    else:
        new_tests = (ROOT / "test.py").read_text(encoding="utf-8")
        more = [(name, at_last_run(name) or "", (ROOT / name).read_text(encoding="utf-8")) for name in MORE]
        altered, _removed = changed("\n".join([old_tests, *(old for _name, old, _new in more)]), "\n".join([new_tests, *(new for _name, _old, new in more)]))
        shared, gone = others(old_tests, new_tests)
        shared += [f"{part} in {name}" for name, old, new in more for part, code in top(old).items() if part not in key and code != top(new).get(part)]
        was = {name: text for text, name in promises_in(old_tests)}
        caught_before = {}
        for row in (old_table or "").splitlines():
            cells = [cell.strip() for cell in row.strip().strip("|").split("|")]
            if len(cells) == len(HEADER) and cells[3] in key:
                caught_before[cells[3]] = cells[6].split("; ")
        for name in altered:
            older.append(f'An older check changed, the one for "{told[name]}", and {still_catches(caught_before.get(name), hit.get(name, []))}')
        older += [f'An older promise was reworded or removed in test.py: "{was[name]}"' for name in gone]
        if shared:
            older.append(f"Code that older checks share changed: {', '.join(shared)}")
        edited, dropped = breaks_changed(old_breaks, Path(__file__).read_text(encoding="utf-8")) if old_breaks else ([], [])
        if edited:
            older.append(f"{len(edited)} older breaks changed: {'; '.join(edited)}")
        if dropped:
            older.append(f"{len(dropped)} older breaks were removed: {'; '.join(dropped)}")
        shown = {}  # the older table names a fault without its upright strokes, and a fault may hold a "; "
        for row in (old_table or "").splitlines():
            cells = [cell.strip() for cell in row.strip().strip("|").split("|")]
            if len(cells) == len(HEADER):
                shown[cells[3]] = f"; {cells[6]}; "
        aimed = [(item.elts[0].value, item.elts[1].value) for item in listed(old_breaks or "", "BREAKS") if len(item.elts) == 3 and isinstance(item.elts[1], ast.Constant)]
        before = {name: [what for one, what in aimed if one == name and f"; {what.replace('|', '/')}; " in words] for name, words in shown.items()}
        going = lost_cases(old_tests, new_tests, old_breaks or "", Path(__file__).read_text(encoding="utf-8"), before, hit)
    going = [uncompared(ROOT)] if uncompared(ROOT) else going
    grew = {}
    for label, names in (("Tests grew", TESTS), ("What they test grew", TESTED_BY_THEM)):
        now = sum(lines((ROOT / name).read_text(encoding="utf-8")) for name in names if (ROOT / name).exists())
        grew[label] = (now - sum(lines(at_last_run(name)) for name in names), now)

    for _attempt in range(2):  # the table is itself checked, so write it, run the checks again and write the final result
        last = run(ROOT)
        rows = []
        for title, number, promise, name in promises:
            mine = [f"#{one['number']}" for one in found if one["where"] == f"{title}, {number}"]
            total = len(hit.get(name, [])) + len(missed.get(name, []))
            rows.append([title, str(number), promise, name or "none",
                         "no check" if not name else "pass" if last.get((title, number)) else "fail",
                         f"{len(hit.get(name, []))} of {total}",
                         "; ".join(hit.get(name, [])) or "Never shown to fail",
                         "; ".join(missed.get(name, [])) or "None",
                         ", ".join(mine) or "None"])
        caught, tried = sum(len(v) for v in hit.values()), len(BREAKS)
        out = ["# What is tested", "",
                 "Written by `python breaks.py`. Do not edit it by hand.", "",
                 f"- **Promises with a check:** {sum(1 for row in rows if row[4] != 'no check')} of {len(rows)}",
                 f"- **Breaks caught:** {caught} of {tried}",
                 f"- **Test files tried:** {sign}",
                 *head,
                 f"- **Tests grew:** {grew['Tests grew'][0]} lines, to {grew['Tests grew'][1]}",
                 f"- **What they test grew:** {grew['What they test grew'][0]} lines, to {grew['What they test grew'][1]}", "",
                 "| " + " | ".join(HEADER) + " |", "| " + " | ".join("---" for _ in HEADER) + " |"]
        out += ["| " + " | ".join(cell.replace("|", "/") for cell in row) + " |" for row in rows]
        out += ["", "## Test cases that need Charlie's yes", ""] + [f"- {line}" for line in going or ["None"]]
        out += ["", "## Older checks changed in this run", ""] + [f"- {line}" for line in older or ["None"]]
        out += ["", "## Checks that catch no break", ""] + [f"- {line}" for line in idle or ["None"]]
        out += ["", "## Caught because the check crashed", ""] + [f"- {line}" for line in crashed or ["None"]]
        out += tail
        (ROOT / "TESTED.md").write_text(signed("\n".join(out) + "\n"), encoding="utf-8", newline="\n")
    print(f"Promises with a check: {sum(1 for row in rows if row[4] != 'no check')} of {len(rows)}. "
          f"Breaks caught: {caught} of {tried}, {len(crashed)} of them because the check crashed. Open gaps: {len(found)}.")
    for name in key:
        for what in missed.get(name, []):
            print(f"  missed by {name}: {what}")


if __name__ == "__main__":
    main(*sys.argv[1:])
