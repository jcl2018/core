"""Build the status page of the repo from the saved run reports.

    python page.py runs/2026-12-24-some-goal.md
    python page.py message runs/2026-12-24-some-goal.md

The second one prints the lines about the open issues and the warnings for the
message at step 6, and writes them into the report and TESTED.md. The first one
writes pages/live.html, the one page of the repo, whichever run it is given.
The page holds a view of every run, with a switch between them, and opens on
the run that waits for Charlie. A view shows the status of the run, the loop as
one picture in which a tap on a step opens what happened there, the pictures of
the run itself, how close it is to each guardrail, what was delivered, and the
decisions that wait for him. A report that cannot be read is named on the page. It
marks what is new in each run since the page was built last, which it remembers
in pages/live.json. It also prints the line that opens a message about the run.
"""
import contextlib
import functools
import html
import importlib.util
import json
import re
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path
from urllib.parse import quote

# step, name, lane, and in the picture of the loop: the short name, the icon and the middle of the box
STEPS = [
    (1, "Goal", "Charlie", "Goal", "flag", 72, 92),
    (2, "Promises", "Claude", "Promises", "list", 72, 222),
    (3, "Yes", "Charlie", "Yes", "check", 195, 92),
    (4, "Build", "Claude", "Build", "blocks", 195, 222),
    (5, "Evidence", "Claude", "Evidence", "glass", 312, 336),
    (6, "Real run", "Charlie", "Real run", "eye", 312, 92),
    (7, "Correction", "Charlie", "Correction", "pen", 293, 222),
    (8, "Clean-up", "Claude", "Clean-up", "broom", 312, 450),
    (9, "Ship", "Claude", "Ship", "up", 195, 450),
]
WAYS = [  # from step to step, the line, the word next to it, and where that stands
    ("1-2", "M72 121V191", "", 0, 0, ""), ("2-3", "M116 214H129V86H149", "", 0, 0, ""), ("3-2", "M151 102H140V230H118", "no", 147, 156, "start"),
    ("3-4", "M195 121V191", "yes", 202, 156, "start"), ("4-5", "M195 251V336H266", "", 0, 0, ""), ("5-6", "M346 307V123", "", 0, 0, ""),
    ("6-7", "M290 121V191", "not right", 284, 156, "end"), ("7-4", "M258 222H241", "", 251, 215, "middle"), ("7-2", "M290 251V279H201a6 6 0 0 0 -12 0H72V253", "new want", 150, 274, "middle"),
    ("6-8", "M356 92H372V450H358", "right", 366, 156, "end"), ("8-9", "M268 450H241", "", 0, 0, ""),
]
# the loop from before the tests and the build were one step: a run that began with ten steps keeps them
TEN = [*STEPS[:3], (4, "Tests fail first", "Claude", "Tests", "flask", 195, 222), (5, "Build", "Claude", "Build", "blocks", 195, 336), *((n + 1, *rest) for n, *rest in STEPS[4:])]
TEN_WAYS = [*WAYS[:4], ("4-5", "M195 251V300", "", 0, 0, ""), ("5-6", "M244 336H266", "", 0, 0, ""),
            *((re.sub(r"[5-9]", lambda n: str(int(n[0]) + 1), way), *rest) for way, *rest in WAYS[5:])]
ICONS = {
    "flag": "M-7 9V-9M-7-9H7L3-4 7 1H-7", "list": "M-3-6H9M-3 0H9M-3 6H9M-9-6h1M-9 0h1M-9 6h1", "check": "M-8 0L-2 6 9-7", "flask": "M-4-9H4M-3-9V-2L-9 8H9L3-2V-9M-6 3H6",
    "blocks": "M-9 1H-1V9H-9ZM1 1H9V9H1ZM-4-9H4V-1H-4Z", "glass": "M4.5-2a6.5 6.5 0 1 1-13 0a6.5 6.5 0 1 1 13 0M3 3L9 9", "eye": "M-10 0Q0-10 10 0Q0 10-10 0ZM3 0a3 3 0 1 1-6 0a3 3 0 1 1 6 0",
    "pen": "M-8 8L-6 2 5-9 9-5-2 6Z", "broom": "M8-9L0 0M-5-3L4 5 0 9-9 3Z", "up": "M0 8V-8M-6-2L0-8 6-2M-8 10H8", "doc": "M-7-9H3L7-5V9H-7ZM-3-1H4M-3 4H4",
    "ask": "M-4-4a4 4 0 1 1 5 5c-1 .6-1 1.5-1 3M0 8v.5", "person": "M4-4a4 4 0 1 1-8 0a4 4 0 1 1 8 0M-8 9c1-7 15-7 16 0", "stop": "M-7-7L7 7M7-7L-7 7", "count": "M-8 9V2M-3 9V-3M3 9V-7M8 9V-1",
    "gate": "M-9 9V-7M9 9V-7M-9-4H9M-9 3H9M-3-4V3M3-4V3", "bulb": "M-4 4c-4-4-2-12 4-12s8 8 4 12ZM-3 8H3", "play": "M-5-8L8 0-5 8Z", "page": "M-9-8H9V8H-9ZM-9-3H9M-5 2H5",
}
BACKS = [
    ("3-2", "no", "Charlie says no: Claude rewrites, back to 2"),
    ("7-4", "promise", "a promise was broken: back to 4"),
    ("7-2", "want", "the want is new: back to 2"),
]
TEN_BACKS = [(back.replace("7", "8"), *rest) for back, *rest in BACKS]
OUTSIDE_QUOTES = r'(?=(?:[^"]*"[^"]*")*[^"]*$)'  # split only where no quote of Charlie's is open
FINISHED = 11
STATES = {"done": "Done", "current": "You are here", "again": "Open again", "skipped": "Skipped", "todo": "Not started"}
MOVES = {"done": "done", "current": "the run is here now", "again": "open again", "skipped": "skipped", "todo": "not started"}


def field(text, name):
    match = re.search(rf"^- \*\*{re.escape(name)}:\*\* (.*)$", text, re.M)
    return match.group(1).strip() if match else ""


def section(report, heading):
    match = re.search(rf"^## {re.escape(heading)}[^\n]*\n(.*?)(?=^## |\Z)", report, re.M | re.S)
    return match.group(1) if match else ""


def passes(short):
    """'Pass 1: a; b | Pass 2: c' becomes [('Pass 1', ['a', 'b']), ('Pass 2', ['c'])]."""
    if not short or short == "-" or short.startswith("<"):
        return []
    found = []
    for part in re.split(r" \| " + OUTSIDE_QUOTES, short):
        label = re.match(r"(Pass \d+): ", part)
        facts = part[label.end():] if label else part
        found.append((label.group(1) if label else "", [fact.strip() for fact in re.split("; " + OUTSIDE_QUOTES, facts) if fact.strip()]))
    return found


def steps_of(report):
    """The steps of the loop that a run goes through: today's nine, or the ten of a run that began with them."""
    return TEN if re.search(r"(?m)^## Step 10\. ", report) else STEPS


def step_no(report, name):
    """The number that a step has in the loop of a run."""
    return next(n for n, step, *_rest in steps_of(report) if step == name)


def backs_of(report):
    return TEN_BACKS if steps_of(report) is TEN else BACKS


def taken(summary, correction=7):
    """Which ways back the run took, and how often, from the summary line."""
    marks = {}
    line = field(summary, "Ways back taken")
    if line.startswith("<"):
        return marks  # the line is not filled in yet: the template's example is not a way back
    for part in line.split("; "):
        times = re.search(r"\(([^)]*)\)", part)
        if "back to 4" in part:
            back = f"{correction}-4"
        elif "back to 2" in part:
            back = "3-2" if re.match(r"\s*(Charlie says )?no\b", part, re.I) else f"{correction}-2"
        else:
            continue
        marks[back] = times.group(1) if times else "once"
    return marks


def state(n, now, facts):
    if facts and facts[-1][1] and facts[-1][1][0].lower().startswith("skipped"):
        return "skipped"
    if now == FINISHED:
        return "done" if facts else "skipped"
    if n == now:
        return "current"
    if n < now:
        return "done"
    return "again" if facts else "todo"


def times(words):
    """How often a way back was taken: 'once', 'twice' or '5 times'."""
    return int(found.group()) if (found := re.search(r"\d+", words)) else 2 if "twice" in words else 1


def entered(n, marks):
    """How many times the run has come to step n: once, and once more for each time a way back led past it."""
    return 1 + sum(times(words) for back, words in marks.items() if int(back.split("-")[1]) <= n <= int(back.split("-")[0]))


@functools.lru_cache(maxsize=None)  # one report is read many times while a page is built
def run_of(report):
    """What the page shows of a run: its name, the step it is at, the ways back it took, and per step the state and the facts."""
    title = re.match(r"# Run report:[ \t]*(.*)", report)
    if not title or not title.group(1).strip():
        raise ValueError("it has no name behind '# Run report:'" if title else "it has no line with its title, '# Run report: name'")
    name = title.group(1).strip()
    summary = section(report, "Summary")
    now_text = field(summary, "Now at")
    now_match = re.search(r"step (10|[1-9])\b", now_text, re.I)
    if now_text.lower().startswith("finished"):
        now = FINISHED
    elif now_match:
        now = int(now_match.group(1))
    else:
        raise ValueError('the report\'s summary needs a line "- **Now at:** Step N. Name" or "- **Now at:** Finished"')
    marks = taken(summary, step_no(report, "Correction"))
    steps = {}
    for n, *_rest in steps_of(report):
        part = section(report, f"Step {n}.")
        facts = passes(field(part, "In short"))
        if "- **In short:**" not in part:  # an older report, from before the steps had a short line
            happened = field(part, "What happened").lower()
            facts = passes("Skipped" if happened.startswith("skipped") else "-" if happened.startswith("waiting") else "See the run report")
        kind = state(n, now, facts)
        if kind == "again" and not marks:
            kind, facts = "todo", []  # no way back was taken: the step has not happened, so it is shown empty
        elif kind == "again" or (kind == "current" and len(facts) < entered(n, marks)):
            facts = []  # open again after a way back: what an earlier pass did here stays in the run report
        steps[n] = (kind, facts)
    return name, summary, now_text, now, marks, steps


def with_skills(report, n, facts):
    """The facts of a step as the page shows them, and under them what its skills found in each pass."""
    used = passes(field(section(report, f"Step {n}."), "Skills")) if facts else []
    return facts + [(f"{label}, skills" if label else "Skills", items) for label, items in used]


def snapshot(report):
    """What a page showed, kept to mark what is new at the next update: the run, each step's state and lines, and the decisions."""
    name, summary, _now_text, now, _marks, steps = run_of(report)
    return {"run": name,
            "steps": {str(n): {"state": kind, "lines": [f"{label}: {item}" if label else item for label, items in with_skills(report, n, facts) for item in items]}
                      for n, (kind, facts) in steps.items()},
            "promises": [" | ".join(row[1:3]) for row in promise_rows(section(report, "Step 2."))],
            "delivered": delivered_lines(report, now),
            "decisions": [" | ".join(row) for row in decisions(summary)[1:]]}


def delivered_lines(report, now):
    """What the page shows of what was delivered: nothing before the real run, then each row, the totals and the reasons."""
    if now < step_no(report, "Real run"):
        return []
    part = section(report, "What was delivered")
    return [delivered_line(row) for row in delivered_rows(report)] + [field(part, name) for name in ("Totals", "For accepting", "Against accepting")] + [short_list(part)] * bool(short_list(part))


def delivered_line(row):
    return " | ".join(row[:4] + [" / ".join(case) for case in row[4]])


def short_list(part):
    """The promises Claude proposes to merge, to drop or to fix; empty when there is no such list, or not yet."""
    words = field(part, "Short list")
    return "" if words.startswith(("<", "None", "Not yet")) else words


def rich(text):
    """Escaped text, with words in backticks shown as code."""
    return re.sub(r"`([^`]+)`", r"<code>\1</code>", html.escape(text))


def delivered_part(report, now, known=None):
    """The part "What was delivered", from step 6 on: a short list for each promise of the run, the totals, and the reasons for and against."""
    part = section(report, "What was delivered")
    rows = delivered_rows(report)
    if now < step_no(report, "Real run"):
        return ""
    if not rows:
        return '<section>\n  <h2>What was delivered</h2>\n  <p class="warn">The run report does not say what was delivered.</p>\n</section>'
    flows = ""
    for row in rows:
        number, promise, made, hole, cases = row
        tests = "".join(f'<li>{rich(case)}<span class="catch">It would catch: {rich(fault)}</span><span class="mark{"" if result.lower().startswith("pass") else " bad"}">{rich(result)}</span></li>'
                        for case, fault, result in cases)
        flows += (f'\n  <div class="flow{"" if known is None or delivered_line(row) in known else " new"}">'
                  f'<div class="box said"><b>Promise {rich(number)}</b><p>{rich(promise)}</p></div>'
                  f'<div class="box cases"><b>New test cases</b><ul>{tests or "<li>None</li>"}</ul></div>'  # the test cases come first
                  f'<div class="box made"><b>What was built</b><p>{rich(made)}</p></div>'
                  f'<div class="box hole"><b>Not covered</b><p>{rich(hole)}</p></div></div>')
    count = sum(len(row[4]) for row in rows)
    lead = (f'<p class="quiet">{count} new test {"case" if count == 1 else "cases"} for {len(rows)} {"promise" if len(rows) == 1 else "promises"}. '
            "Each list reads: the promise, its new test cases, what was built, what is not covered.</p>")
    ends = "".join(f"<li><b>{label}</b>{rich(field(part, label) or '-')}</li>" for label in ("Totals", "For accepting", "Against accepting"))
    ends += f"<li><b>Short list: promises to merge, to drop or to fix</b>{rich(short_list(part))}</li>" if short_list(part) else ""
    return f'<section>\n  <h2>What was delivered</h2>\n  {lead}{flows}\n  <ul class="ends">{ends}</ul>\n</section>'


HIS_FILES = "Changed in human-doc"
TOLD = (("Where each idea goes", ["Idea or bug", "Closest promise", "Where it goes", "Charlie"]),
        ("What went wrong", ["What went wrong", "Why no test case caught it", "What happens to the test cases", "Failed before the fix"]),
        ("Test cases that go or change", ["Test case", "What it catches today", "Why it goes or changes", "What catches it afterwards", "Charlie"]))


def told_part(report):
    """What went wrong in this run, and the test cases that go or change: each as a short list, at every step, and nothing when there is none."""
    files = field(section(report, "Summary"), HIS_FILES)
    out = "" if files.startswith(("<", "None")) or not files else f"<section>\n  <h2>Your files that change</h2>\n  <p>{rich(files)}</p>\n</section>\n"
    for title, head in TOLD:
        rows = [row for row in decisions(section(report, title)) if len(row) == len(head) and row != head and not row[0].startswith("<")]
        lists = "".join("<li>" + "".join(f"<p><b>{html.escape(name)}</b> {rich(cell)}</p>" for name, cell in zip(head, row)) + "</li>" for row in rows)
        out += f'<section>\n  <h2>{title}</h2>\n  <ul class="told">{lists}</ul>\n</section>\n' if rows else ""
    return out


def decisions(summary):
    rows = [[cell.strip() for cell in line.strip().strip("|").split("|")] for line in summary.splitlines() if line.strip().startswith("|")]
    return [row for row in rows if not all(re.fullmatch(r":?-+:?", cell) for cell in row)]


PICTURES = ["#", "When", "What must happen", "What must never happen", "Mark", "Old wording"]


def promise_rows(step_two):
    return [row for row in decisions(step_two) if len(row) >= 3 and row[0].isdigit() and not row[1].startswith("<")]


def picture_rows(report):
    rows = decisions(section(report, "The promises of this run"))
    return [row for row in rows if len(row) == len(PICTURES) and row[0].isdigit() and not row[1].startswith("<")] if PICTURES in rows else []


def promises_part(report):
    """The promises of the run, each as a short list: when it applies, what must happen, what must never happen."""
    rows = picture_rows(report)
    flows = ""
    for number, when, must, never, mark, old in rows:
        flows += (f'\n  <div class="flow">'
                  f'<div class="box said"><b>Promise {rich(number)} <span class="mark">{rich(mark)}</span></b><p>When</p><p class="plain">{rich(when)}</p></div>'
                  f'<div class="box made"><b>What must happen</b><p>{rich(must)}</p></div>'
                  f'<div class="box hole"><b>What must never happen</b><p>{rich(never)}</p></div></div>')
        if old.strip("- "):
            flows += f'\n  <p class="was">Old wording: {rich(old)}</p>'
    lead = '<p class="quiet">Each promise reads: when it applies, what must happen, what must never happen.</p>'
    return (len(rows), f"{lead}{flows}") if rows else (0, "")


CASES = ["Promise", "New test case", "It would catch", "Result"]
BUILT = ["#", "Promise", "What was built", "Not covered"]


def delivered_rows(report):
    """What was delivered, for each promise: its number, the promise, what was built, what is not covered, and its new test cases."""
    kind, cases, built = None, {}, []
    for row in decisions(section(report, "What was delivered")):
        if row in (CASES, BUILT):
            kind = row
        elif len(row) == 4 and row[0].isdigit() and not row[1].startswith("<"):
            if kind == CASES:
                cases.setdefault(row[0], []).append(row[1:])
            elif kind == BUILT:
                built.append(row)
    return [row + [cases.get(row[0], [])] for row in built]


def promises(step_two, known=None):
    """The promises as they stand, from the table in the report's step 2, each with its script result."""
    rows = promise_rows(step_two)
    if not rows:
        return ""
    items = "".join(f'<li{"" if known is None or " | ".join(row[1:3]) in known else ' class="new"'}>{html.escape(row[1])} '
                    f'<span class="mark">{html.escape(row[2])}</span></li>' for row in rows)
    return f'<h4>The promises now, with the script result</h4><ol class="promises">{items}</ol>'


def bullets(text, heading):
    return [line[2:] for line in section(text, heading).splitlines() if line.startswith("- ") and line != "- None"]


def linked(text, base):
    """Escaped text in which the number of an issue, such as #7, is a link to it."""
    return re.sub(r"(?<![\w&])#(\d+)\b", rf'<a href="{base}/\1">#\1</a>', html.escape(text)) if base else html.escape(text)


def open_kinds(tested):
    """The three kinds of open issues as the page and the message at step 6 give them: each count with a link to exactly those issues."""
    base = field(tested, "Issues")
    link = lambda label: f"{base}?q={quote(f'is:issue is:open author:{base.split('/')[3]} {label}')}" if base else ""
    planned, accepted = (re.findall(r"\d+", field(tested, "Faults not fixed")) + ["0", "0"])[:2]
    weak = (re.findall(r"\d+", field(tested, "Weak checks")) + ["0"])[0]
    return [("Faults not fixed", [(f"{planned} planned", link("label:fault -label:accepted")), (f"{accepted} accepted", link("label:fault label:accepted"))]),
            ("Weak checks", [(f"{weak} open", link('label:"weak check"'))]),
            ("Rests on Claude", [(f"{field(tested, 'Rests on Claude')} things no script can see", link('label:"rests on Claude"'))])]


def kind_lines(tested):
    """The same as lines for the message and the report."""
    return [(name, ", ".join(f"[{words}]({link})" if link else words for words, link in counts)) for name, counts in open_kinds(tested)]


def kinds_part(tested):
    """What the checks do not cover, by kind: the faults in full, the weak checks as one count and one standing line for what rests
    on Claude, each count with a link to exactly those issues. Also the exceptions the three kinds add to the verdict."""
    if not field(tested, "Rests on Claude"):
        return "", []
    base = field(tested, "Issues")
    counted = "".join(f"<li><b>{name}</b>" + ", ".join(f'<a href="{link}">{html.escape(words)}</a>' if link else html.escape(words) for words, link in counts) + "</li>" for name, counts in open_kinds(tested))
    listed = [item for item in bullets(tested, "Faults that are not fixed") if item != "None"]
    faults = [found.groups() for found in (re.match(r"(#\d+, .*?), (planned|accepted): (.*)$", item) for item in listed) if found]
    planned, accepted = ([(where, text) for where, state, text in faults if state == wanted] for wanted in ("planned", "accepted"))
    counts = [int(number) for number in re.findall(r"\d+", field(tested, "Weak checks"))]
    weak_now = counts[0] if counts else 0
    weak_start = counts[1] if len(counts) > 1 else weak_now  # when nobody knows the start, the page does not claim a growth
    still = bullets(tested, "Weak checks open on promises this run changed")
    exceptions = []
    if planned:
        exceptions.append(f"{len(planned)} {'fault is' if len(planned) == 1 else 'faults are'} planned for another run. Each is shown in full below.")
    if len(faults) != len(listed):
        exceptions.append("The page could not read every fault that is not fixed: see TESTED.md.")
    if still:
        exceptions.append("Weak checks still open on a promise this run changed: " + "; ".join(still))
    if weak_now > weak_start:
        exceptions.append(f"More weak checks are open than when the run started: {weak_now} against {weak_start}.")
    rows = lambda some: "".join(f"<li><b>{linked(where, base)}</b> {linked(text, base)}</li>" for where, text in some)
    folded = ('<details class="accepted">' + f"<summary>Faults Charlie accepted: {len(accepted)}</summary><ul>{rows(accepted)}</ul></details>") if accepted else ""
    part = ("<h3>What the checks do not cover</h3>"
            f'<ul class="facts">{counted}</ul>'
            + (f'<ul class="exceptions">{rows(planned)}</ul>' if planned else "") + folded)
    return part, exceptions


def tested_part(tested):
    """The part "What is tested": one verdict line, the exceptions and the growth of the tests, then the full table folded shut."""
    esc, base = html.escape, field(tested, "Issues")
    rows = [row for row in decisions(tested) if len(row) == 9][1:]
    if not rows:
        return '<p class="quiet">Not measured yet. `python breaks.py` writes the table this part is built from.</p>'
    sizes = [int(found.group(1)) if (found := re.search(r"(-?\d+) lines", field(tested, label))) else None
             for label in ("Tests grew", "What they test grew")]
    exceptions = [f"A check fails: {row[2]}" for row in rows if row[4] not in ("pass", "no check")]
    exceptions += [f"A promise has no check: {row[2]}" for row in rows if row[4] == "no check"]
    exceptions += bullets(tested, "Test cases that need Charlie's yes")
    exceptions += bullets(tested, "Older checks changed in this run")
    if None not in sizes and sizes[0] > sizes[1]:
        exceptions.append(f"The tests grew more than what they test: {sizes[0]} lines against {sizes[1]}. "
                          "Claude proposes merges at step 6, of promises and never of test cases, or says why none is possible.")
    exceptions += bullets(tested, "Checks that catch no break")
    kinds, more = kinds_part(tested)
    exceptions += more
    if exceptions:
        verdict = f'<p class="verdict look">{len(exceptions)} {"thing" if len(exceptions) == 1 else "things"} to look at in the tests</p>'
    else:
        verdict = '<p class="verdict ok">Healthy: no test case went or got weaker, no older check changed, and the tests did not outgrow what they test.</p>'
    listing = "<ul class=\"exceptions\">" + "".join(f"<li>{linked(item, base)}</li>" for item in exceptions) + "</ul>" if exceptions else ""
    gapped = sum(1 for row in rows if row[8] != "None")
    grown = "".join(f"<li><b>{label}</b>{'unknown' if size is None else f'{size:+d} lines'}</li>"
                    for label, size in zip(("Tests grew in this run", "What they test grew"), sizes))
    facts = f'<ul class="facts">{grown}<li><b>Promises with known gaps</b>{gapped} of {len(rows)}</li></ul>'
    numbers = "".join(f"<li><b>{label}</b><span>{esc(field(tested, label) or '-')}</span></li>"
                      for label in ("Promises with a check", "Breaks caught", "Open gaps"))
    bodies, groups = {True: "", False: ""}, {True: "", False: ""}  # weak rows first, fully covered rows folded away
    for title, _number, promise, _check, result, caught, shown, missed, gaps in rows:
        some, of_all = (caught.split(" of ") + ["0"])[:2]
        short = some != of_all or of_all == "0"
        weak = result != "pass" or short or gaps != "None"
        if title != groups[weak]:
            groups[weak] = title
            bodies[weak] += f'<tr class="group"><th colspan="5" scope="colgroup">{esc(title)}</th></tr>'
        missed_cell = "" if missed == "None" else f'<p class="miss"><b>Missed:</b> {esc(missed)}</p>'
        bodies[weak] += (f'<tr><td>{esc(promise)}</td><td{"" if result == "pass" else " class=bad"}>{esc(result)}</td>'
                         f'<td{" class=bad" if short else ""}>{esc(caught)}</td><td>{esc(shown)}{missed_cell}</td>'
                         f'<td{"" if gaps == "None" else " class=bad"}>{linked(gaps, base)}</td></tr>')
    head = ('<thead><tr><th>Promise</th><th>Last result</th><th>Breaks caught</th><th>Shown to fail by</th>'
            '<th>Open gaps</th></tr></thead>')
    count = {weak: bodies[weak].count("<tr><td>") for weak in bodies}
    look = (f'<h3>Needs a look: {count[True]} of {len(rows)} promises</h3>'
            '<p class="quiet">The check fails, missed a break, or has an open gap. The cause is in colour.</p>'
            f'<div class="scroll"><table class="tested">{head}<tbody>{bodies[True]}</tbody></table></div>') if count[True] else ""
    rest = (f'<details><summary>Fully covered: {count[False]} of {len(rows)} promises</summary>'
            f'<div class="scroll"><table class="tested">{head}<tbody>{bodies[False]}</tbody></table></div></details>') if count[False] else ""
    general = bullets(tested, "Gaps that belong to no single promise")
    general_part = ("<h3>Gaps that touch every promise</h3><ul>" + "".join(f"<li>{linked(item, base)}</li>" for item in general) + "</ul>") if general else ""
    what = ('<p class="quiet">A break is a fault planted on purpose in a copy of the repo, one at a time. It is caught when the check '
            'of that promise fails on the copy. A gap is something the checks cannot see, found by reading, and an open issue.</p>')
    return (f'{verdict}{listing}{facts}{kinds}'
            f'<details class="all"><summary>Everything, for Claude: {len(rows)} promises, {esc(field(tested, "Breaks caught") or "-")} breaks caught, '
            f'{esc(field(tested, "Open gaps") or "-")} open gaps</summary>'
            f'<ul class="facts stats">{numbers}</ul>{what}{general_part}{look}{rest}</details>')


def script(name):
    """A script that lies next to this one."""
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(f"{name}.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def title_of(report):
    name = run_of(report)[0]
    return name[0].upper() + name[1:]


def stopped(report):
    """True when the run was stopped before its end. A report from before the logs says so in its result."""
    _name, summary, now_text, now, _marks, _steps = run_of(report)
    return now != FINISHED and (now_text.endswith("stopped") or bool(re.search(r"\bstopped at step \d", field(summary, "Result"), re.I)))


def aborted(report):
    """True when a limit, or a question only Charlie can answer, ended the work on a run until he answers."""
    return run_of(report)[2].endswith("aborted")


def over(report):
    return run_of(report)[3] == FINISHED or stopped(report)


def opening(report, repo=""):
    """The line that opens every message about a run, with the name of the repo when that is not core. The page shows the same line."""
    now = run_of(report)[3]
    place = "It is finished." if now == FINISHED else f"{'Stopped' if stopped(report) else 'Aborted' if aborted(report) else 'Now'} at step {now} of {len(steps_of(report))}, {steps_of(report)[now - 1][1]}."
    return f"Run: {title_of(report)}{f' in {repo}' if repo else ''}. {place}"


def waits(report):
    """True when the run waits for Charlie: at step 3 or step 6, aborted at any step, or with a decision on the table."""
    _name, summary, now_text, now, _marks, _steps = run_of(report)
    return not over(report) and (now in (3, step_no(report, "Real run")) or aborted(report) or len(decisions(summary)) > 1)


def also_waiting(reports, name=None):
    """The names of the runs that wait for Charlie, without the one a message is about; a report that cannot be read is left out."""
    return [run_of(report)[0] for report in reports if not broken(report) and waits(report) and run_of(report)[0] != name]


def broken(report):
    """In plain words why a report cannot be shown, or an empty text."""
    try:
        run_of(report)
        return ""
    except ValueError as fault:
        return str(fault)


def lasted(minutes):
    whole = max(0, round(minutes))
    return f"{whole // 60} h {whole % 60:02d} min" if whole >= 60 else f"{whole} min"


def clock_time(moment):
    return f"{moment:%b} {moment.day}, {moment:%H:%M}"


def status_part(log, now, home=None):
    """The status of a run: when it started, how long it has been running, the progress bar and the estimate. Finished: the first estimate next to the time it took."""
    if not log:
        return '<p class="quiet">This run is from before the runs kept a log of their times.</p>'
    run = script("run")
    start, last = run.when(log[0]), log[-1]
    ended, halted, hit = last["step"] in run.OVER, last["step"] == "stopped", last["step"] == "aborted"
    reached = [row for row in log if row["step"] not in ("stopped", "aborted")] if halted or hit else log
    steps = TEN if run.steps_of(log) is run.TEN else STEPS
    step = len(steps) + 1 if ended and not halted else int(reached[-1]["step"])
    parts = [row for row in run.this_visit(reached) if row.get("done")]
    inside = parts[-1]["done"] / parts[-1]["of"] if parts else 0
    filled = [1 if n < step else inside if n == step else 0 for n, *_rest in steps]
    bar = "".join(f'<i data-filled="{share:g}" style="--filled:{share:.0%}"></i>' for share in filled)
    said = f"All {'ten' if steps is TEN else 'nine'} steps are done" if ended and not halted else f"{step - 1} of {len(steps)} steps done" + (
        f"; in step {step}, {parts[-1]['done']} of {parts[-1]['of']} parts done, the last one: {html.escape(parts[-1]['what'])}" if parts else "")
    facts = [("Started", f'<time data-start="{start.isoformat()}"{" data-ended" if ended else ""}>{clock_time(start)}</time>')]
    known = next((row for row in log if row.get("left") is not None), None)
    if ended:
        work, waited = sum(run.minutes(log, "Claude").values()), sum(run.minutes(log, "Charlie").values())
        facts += [("Stopped" if halted else "Finished", clock_time(run.when(last))), ("Took", lasted((run.when(last) - start).total_seconds() / 60))]
        room = sum(run.minutes(log, run.COMPUTER).values())
        rest = (run.when(last) - start).total_seconds() / 60 - work - waited - room  # the run waited for the code of another one, or it stood still
        more = [f"{lasted(room)} waiting for the computer"] * (room >= 1) + [f"{lasted(rest)} waiting for another run or standing still"] * (rest >= 1)
        note = f"{lasted(work)} of Claude's work and {lasted(waited)} waiting for you{''.join(f', and {one}' for one in more)}."
        if known:
            before = sum(run.minutes(log[:log.index(known) + 1], "Claude").values())
            note = f"First estimate: {lasted(before + known['left'])} of work. It took {note}"
    else:
        facts.append(("Running for", f'<span class="running">{lasted((now - start).total_seconds() / 60)}</span>'))
        runs = f"{last.get('runs')} finished {'run' if last.get('runs') == 1 else 'runs'}"
        if last.get("waits"):  # for the computer or for the code of another run, and the line says since when
            since, other = datetime.fromisoformat(last.get("since", last["at"])), last.get("other")
            facts.append((f"Waiting for {html.escape(last['turn'] if other else run.COMPUTER)}", f"{html.escape(last['waits'])}, since {clock_time(since)}, {lasted((now - since).total_seconds() / 60)}." + (f" At its limit: {html.escape(', '.join(last['full']))}" if last.get("full") else "")))
            note = f"{html.escape(run.goes_on(other, home)) if other else 'It goes on by itself when there is room.'} " + ("Claude works on something else meanwhile, and that time counts." if last["turn"] == "Claude" else "This time is not counted as work.")
            if last.get("left") is not None and last["turn"] != "Claude":
                facts.append(("Expected", f"about {lasted(last['left'])} of work after it goes on"))
        elif hit:
            facts.append(("Aborted", clock_time(run.when(last))))
            note = "Every other run goes on. This run goes on when you answer."
        elif last.get("left") is None:
            note = "No estimate yet: there is no finished run with a log of its times to base it on."
        elif last["turn"] != "Claude":  # it waits for Charlie, or it stands still
            facts.append(("Expected", f"about {lasted(last['left'])} of work after {'your answer' if last['turn'] == 'Charlie' else 'it goes on'}"))
            note = f"Based on {runs}, and on a build you call right the first time. Time waiting for you is not counted."
        else:
            due = run.when(last) + timedelta(minutes=last["left"])
            over = (now - due).total_seconds() / 60
            late = f"passed {lasted(over)} ago" if over > 0 else ""
            facts.append(("Expected done", f'<span class="eta{" late" if late else ""}" data-eta="{due.isoformat()}">{clock_time(due)}</span> <span class="over">{late}</span>'))
            note = f"Based on {runs}, and on a build you call right the first time. Time waiting for you is not counted."
    listed = "".join(f"<li><b>{label}</b>{value}</li>" for label, value in facts)
    return (f'<div class="status"><div class="bar" role="img" aria-label="{said}">{bar}</div><p class="quiet">{said}.</p>'
            f'<ul class="facts">{listed}</ul><p class="quiet">{note}</p></div>')


# ---- the pictures ------------------------------------------------------------

def shape(kind, x, y, w, h, icon, name, note="", number=""):
    """One box of a picture, drawn around its middle: an icon, a name, and a few quiet words or the number of a step."""
    if kind == "store":
        box = f'<path d="M{-w / 2:g} {-h / 3:.0f}V{h / 3:.0f}c0 {h / 6:.0f} {w} {h / 6:.0f} {w} 0V{-h / 3:.0f}"/><ellipse cy="{-h / 3:.0f}" rx="{w / 2:g}" ry="{h / 7:.0f}"/>'
    else:
        box = f'<rect x="{-w / 2:g}" y="{-h / 2:g}" width="{w}" height="{h}" rx="11"/><path class="icon" transform="translate(0 {-9 if number else -14}) scale({.95 if number else .8})" d="{ICONS.get(icon, ICONS["page"])}"/>'
    words = f'<text class="name" y="{20 if number else 4 if kind == "store" else 10}">{html.escape(name)}</text>' + (f'<text class="note" y="{17 if kind == "store" else 23}">{html.escape(note)}</text>' if note else "")
    return box + words + (f'<text class="number" x="{8 - w / 2:g}" y="{15 - h / 2:g}">{number}</text>' if number else "")


def line(d, kind, word="", x=0, y=0, anchor="middle", more=""):
    head = {"taken": "bad", "back": "next", "old": "bad", "blocked": "bad"}.get(kind, kind)
    return f'<path {more}class="way {kind}" d="{d}" marker-end="url(#to-{head})"/>' + (f'<text class="word {kind}" x="{x:g}" y="{y:g}" text-anchor="{anchor}">{html.escape(word)}</text>' if word else "")


def loop_part(steps, marks, now, hit, gaps):
    """The loop as one picture of a system. A tap on a step opens its card under the picture."""
    states = {n: kind for n, (kind, _facts) in steps.items()}
    old = len(steps) == len(TEN)
    ways, fix, build = "", 8 if old else 7, 5 if old else 4  # the numbers of the correction and of the build
    for way, d, word, x, y, anchor in TEN_WAYS if old else WAYS:
        start, end = (int(step) for step in way.split("-"))
        if end < start:
            kind, word = ("taken", f"{word} ×{times(marks[way])}".strip()) if way in marks else ("back", word)
        else:
            came = states[end] == "done" and (way != f"{fix - 1}-{fix}" or f"{fix}-4" in marks or f"{fix}-2" in marks)
            kind = "here" if states[end] == "current" else "good" if came else "next"
        ways += line(d, kind, word, x, y, anchor, f'data-way="{way}" data-kind="{kind}" ')
    ways += line("M151 450H112", "good" if now == FINISHED else "next") + line("M146 342H112" if old else "M195 336H112", "here" if now == build else "good" if now > build else "next")
    nodes = "".join(f'<g class="node {states[n]}" role="button" tabindex="0" aria-label="Step {n}, {step}: {STATES[states[n]]}" data-go="{n}" data-state="{states[n]}" transform="translate({x} {y})">'
                    f'{shape("step", x, y, 70 if n == fix else 88, 58, icon, short, number=n)}</g>' for n, step, _lane, short, icon, x, y in (TEN if old else STEPS))
    return ('<svg class="loop" viewBox="0 26 390 488" role="group" aria-label="The loop as a system: you, Claude inside the guardrails, and GitHub">'
            '<rect class="you" x="8" y="34" width="374" height="104" rx="16"/><text class="zone" x="20" y="54">YOU</text>'
            f'<rect class="fence{" bad" if hit else ""}" x="8" y="164" width="374" height="334" rx="16"/><text class="zone" x="20" y="184">CLAUDE</text>'
            f'<g class="sign{" bad" if hit else ""}" transform="translate(195 498)"><rect x="-56" y="-11" width="112" height="22" rx="11"/><text class="name" y="4">{"Aborted" if hit else "Guardrails"}</text></g>'
            '<rect class="hub" x="20" y="286" width="104" height="202" rx="12"/><text class="zone" x="72" y="304" text-anchor="middle">GITHUB</text>'
            f'{ways}{nodes}<g class="node" transform="translate(72 342)">{shape("store", 72, 342, 76, 48, "", "Findings", f"{gaps} open" if gaps else "open issues")}</g>'
            f'<g class="node" transform="translate(72 450)">{shape("store", 72, 450, 76, 48, "", "main", "the result")}</g></svg>')


def middle(place):
    return {"1": 66, "2": 195, "3": 324}[place[1]], 44 + 115 * "abcde".index(place[0])


def route(start, end, back):
    """How an arrow runs from box to box past the others: the line, where its word stands, and where a number on it stands."""
    (x1, y1), (x2, y2) = middle(start), middle(end)
    across, down = (x2 > x1) - (x2 < x1), (y2 > y1) - (y2 < y1)
    if y1 == y2 and abs(x2 - x1) < 130 and not back:
        return f"M{x1 + 48 * across} {y1}H{x2 - 50 * across}", ((x1 + x2) / 2, y1 - 7, "middle"), ((x1 + x2) / 2, y1)
    if x1 == x2 and abs(y2 - y1) < 116 and not back:
        return f"M{x1} {y1 + 30 * down}V{y2 - 32 * down}", (x1 + 13, y1 + 30 * down + (15 if down > 0 else -8), "start"), (x1, y1 + 57 * down)
    if x1 == x2:  # past the boxes between them, on the right side of the column
        side = x1 + 58
        return f"M{x1 + 48} {y1}H{side}V{y2}H{x2 + 50}", (side + 4, (y1 + y2) / 2, "start"), (side, (y1 + y2) / 2)
    turn = y1 + 52 if y1 == y2 else y1 + 57 * down
    out, into = x1 + 20 * across, x2 - 20 * across
    way = f"M{out} {y1 + 30 * (down or 1)}V{turn}"
    if abs(y2 - y1) > 116:  # down the gap between two columns
        way += f"H{x2 - 64 * across}V{y2 - 57 * down}"
    return way + f"H{into}V{y2 - 32 * down if down else y2 + 32}", ((out + into) / 2, turn - 5, "middle"), (out, turn)


CODES = {"Place": (0, 1, 4), "From": (0, 1, 3), "Mark": (0, 1)}  # the cells that are no words: they go into the page without a sign that could end a tag


def pictures_part(report, now, base):
    """The pictures of the run itself, from the tables in its report, each with one line under it for every number in it."""
    esc, shown, part = html.escape, "", section(report, "The pictures of this run")
    for title, body in re.findall(r"^### ([^<\n]+)\n(.*?)(?=^### |\Z)", part, re.M | re.S) if now >= 3 else []:
        rows = {"Place": [], "From": [], "Mark": []}
        for row in decisions(body):
            if row[0] in rows:
                kind = row[0]
            elif not any(cell.startswith("<") for cell in row):
                rows[kind].append([re.sub(r"[^\w#>-]", "", cell) if n in CODES[kind] else cell for n, cell in enumerate(row)])
        spots, there, drawn = {}, {}, ""
        for start, end, word, look in rows["From"]:
            d, (x, y, anchor), spots[f"{start}>{end}"] = route(start, end, [end, start] in [row[:2] for row in rows["From"][:rows["From"].index([start, end, word, look])]])
            drawn += line(d, look, word.strip("-"), x, y, anchor, f'data-arrow="{start}-{end}" ')
            if look == "blocked":
                x, y = spots[f"{start}>{end}"]
                drawn += f'<path class="cross" d="M{x - 5:g} {y - 6:g}l10 12m0-12l-10 12"/>'
                spots[f"{start}>{end}"] = (x, y - 20)
        for place, icon, name, note, look in rows["Place"]:
            x, y = middle(place)
            drawn += f'<g class="node {look}" data-place="{place}" transform="translate({x} {y})">{shape(look, x, y, 96, 60, icon, name, note)}</g>'
        for mark, where, _words, result in rows["Mark"]:
            n = there[where] = there.get(where, -1) + 1
            x, y = (spots[where][0] + 21 * n, spots[where][1]) if ">" in where else (middle(where)[0] + (24 if n % 2 else -24), middle(where)[1] + (30 if n > 1 else -30))
            wide = 12 + 7 * len(mark) if mark[0] == "#" else 18
            drawn += (f'<g class="spot {tone(mark, result)}" data-mark="{mark}" transform="translate({x:g} {y:g})"><rect x="{-wide / 2:g}" y="-9" width="{wide}" height="18" rx="9"/><text y="4">{mark}</text></g>')
        lines = "".join(f'<li><b class="spot {tone(mark, result)}">{linked(mark, base)}</b><span>{linked(words, base)} <span class="mark{" bad" if result == "fail" else ""}">{esc(result)}</span></span></li>\n' for mark, _where, words, result in rows["Mark"])
        which = re.search(r"(?m)^Promises: (.*)$", body)
        height = max((middle(row[0])[1] for row in rows["Place"]), default=0) + 48
        shown += (f'<div class="picture"><h3>{esc(title)}</h3><p class="quiet">Promise{"s" if which and "," in which.group(1) else ""} {esc(which.group(1)) if which else "-"}</p>'
                  f'<svg viewBox="0 0 390 {height}" role="img" aria-label="{esc(title)}">{drawn}</svg>\n<ul>{lines}</ul></div>')
    left = re.search(r"(?m)^Not drawn: .*$", part)
    legend = '<p class="quiet"><b class="spot test">1</b> test case <b class="spot fault">#</b> fault <b class="spot weak">#</b> weak check <b class="spot claude">#</b> rests on Claude</p>'
    return f'<section>\n  <h2>This run in pictures</h2>\n  {legend}{shown}{f"""<p class="quiet">{esc(left.group(0))}</p>""" if left else ""}\n</section>' if shown else ""


def tone(mark, result):
    return "test" if mark[0] != "#" else "weak" if result.startswith("weak") else "claude" if result.startswith("rests") else "fault"


# ---- the guardrails ----------------------------------------------------------

def rails_part(run, found, private=(), repo=""):
    """How close a run is to each line of the list: the hard limits, then the warnings. A line that nobody measured says so, and one that does not count in another repo too. It names the place of each private thing."""
    shown = ""
    for wanted, lead in ((run.HARD, "Hard limits. They stop the run, refuse the next one, or let heavy work wait."), (run.WARNS, "Warnings. The run goes on.")):
        bars = ""
        for name, (number, unit, kind) in run.rules().items():
            if kind == wanted and name in found:
                share = min(100, int(100 * found[name] / number)) if number else 100 * (found[name] > 0)
                look = "hit" if share == 100 and wanted == run.HARD and name not in (run.OPEN, run.ASKED, *run.RESOURCES) else "near" if share >= 80 else "ok"
                bars += f'<div class="gbar {look}" data-line="{name}" data-share="{share}"><b>{name}</b><span>{round(found[name], 1):g} <i>of {number:g} {unit}</i></span><div><u style="width:{share}%"></u></div></div>'
            elif kind == wanted:
                bars += f'<div class="gbar"><b>{name}</b><span><i>{"not counted in another repo" if repo and name == run.PROMISES else "not measured yet"}</i></span></div>'
        shown += f'<p class="quiet">{lead}</p><div class="gbox">{bars}</div>'
    shown += "".join(f"<p>{html.escape(line)}</p>" for line in private)
    if run.RESOURCES[0] in found:
        shown += f'<p class="quiet">The processor and the memory of the computer were measured at {clock_time(datetime.now().astimezone())}, for all programs together. At a limit heavy work waits.</p>'
    return f'<section>\n  <h2>The guardrails</h2>\n  {shown}\n</section>'


def warned_part(run, log, now, found):
    """Whether a run stands still, and the warnings it has passed. Also a few words for the switch between the runs, where a run that waits is named too."""
    last, lines = log[-1], []
    still = last.get("turn") == run.NOBODY
    words = "stands still" if still else "waits" if last.get("waits") and last["turn"] != "Claude" else ""
    if still:
        lines.append(f"<b>It stands still.</b> There was no sign of work since {clock_time(run.when(last))}, {lasted((now - run.when(last)).total_seconds() / 60)}. This time does not count as work.")
    lines += [f"<b>A warning is passed. The run goes on.</b>{html.escape(warning)}" for warning in run.passed(found)]
    return ('<section class="gbox warned">' + "".join(f"<p>{line}</p>" for line in lines) + "</section>" if lines else ""), words


def grown_part(run, folder, key):
    """The numbers of the tests from run to run, up to this one. A time that nobody measured stays empty."""
    kept = {path.name.removesuffix(".numbers.json"): run.numbers_of(path.with_name(path.name.replace(".numbers.json", ".md"))) for path in folder.glob("*.numbers.json")}
    rows, before = "", {}
    for name, found in sorted(((name, found) for name, found in kept.items() if found), key=lambda one: one[1]["at"]):
        cells = ""
        for line in run.OF_TESTS:
            grew = f"{found[line] - before[line]:+g}" if line in found and line in before else ""
            full = {True: "the computer was full meanwhile", None: "nobody knows whether the computer was full"}.get(found.get(run.FULL, {}).get(line, False), "")
            cells += f"<td>{found.get(line, '')}{f' <span class="quiet">({grew})</span>' if grew else ''}{f'<br><span class="quiet">{full}</span>' if full else ''}</td>"
        title = re.sub(r"^\d{4}-\d\d-\d\d-", "", name).replace("-", " ").capitalize()
        rows += f"<tr><td>{html.escape(title)}{', this run' if name == key else ''}</td>{cells}</tr>"
        before = found
    heads = "".join(f"<th>{line}<br>{unit if line.startswith('Time') else ''} (warning above {number:g})</th>" for line, (number, unit, _kind) in run.rules().items() if line in run.OF_TESTS)
    note = '<p class="quiet">A time is empty when nobody measured it. Every time counts for its warning, also one that was taken while the computer was full. The planted faults fill the computer themselves, so their time often says so.</p>'
    return f'<section>\n  <h2>The tests from run to run</h2>\n  <div class="scroll"><table class="tested"><thead><tr><th>Run</th>{heads}</tr></thead><tbody>{rows}</tbody></table></div>\n  {note}\n</section>' if rows else ""


def private_in(run, report):
    """The place of each private thing that would go to GitHub with a run."""
    home, helper = report.parent.parent, run.adoption()
    return helper.private(home, helper.going_out(home)) if helper.first_of(home) else []  # a folder without git has nothing to send


def aborted_part(run, summary, last):
    """What Charlie sees first of an aborted run: what was reached, why, one solution and the replies."""
    said = lambda name: html.escape(words) if (words := field(summary, name)) and not words.startswith("<") else "Claude has not written this yet."
    number, unit, _kind = run.rules().get(last.get("limit"), (0, "", ""))
    more = f', "{number:g} more {unit}"' if number else ", the answer"
    return (f'<section class="gbox stop"><h3>Aborted: {html.escape(str(last.get("count", "")))}</h3><p>Only this run is aborted. Its work is {"not saved: " + html.escape(field(summary, "Not saved")) if field(summary, "Not saved") else "saved on its branch"}, main is as it was, and every other run goes on.</p>'
            f'<p><b>Why</b>{said("Why it was aborted")}</p><p><b>Solution</b>{said("Solution")}</p><p><b>Your answer, when it suits you</b>"do it"{more} or "leave it"</p></section>')


def build(report, tested="", before=None):
    """The page with the view of one run."""
    return page([("run", report, view(report, tested, before))], "run")


def page(views, first, lost=(), core="", notes=None):
    """The whole page: a switch with every run by name, the view of one run open and the others ready to be shown, and the reports that cannot be shown."""
    esc = html.escape
    def button(key, report):
        now = run_of(report)[3]
        state_now = "aborted, waits for you" if aborted(report) else "waits for you" if waits(report) else "finished" if now == FINISHED else f"{'stopped at ' if stopped(report) else ''}step {now} of {len(steps_of(report))}" + (f", {notes[key]}" if notes and notes.get(key) else "")
        return (f'<button type="button" data-to="{esc(key)}"{' aria-current="true"' if key == first else ""}{' class="waits"' if waits(report) else ""}>'
                f"{esc(title_of(report))}<small>{esc(repo_of(key, core))}{state_now}</small></button>")
    still = "".join(button(key, report) for key, report, _view in views if not over(report))
    past = [button(key, report) for key, report, _view in views if over(report)]
    switch = still + (f"<details{'' if still else ' open'}><summary>Past runs: {len(past)}</summary>{''.join(past)}</details>" if past else "")
    shown = "".join(f'<{"main" if key == first else "template"} data-run="{esc(key)}">\n{inner}\n</{"main" if key == first else "template"}>\n'
                    for key, _report, inner in sorted(views, key=lambda one: one[0] != first))
    return SHELL.replace("@@SWITCH@@", f'<nav aria-label="Runs">{switch}</nav>' if len(views) > 1 else "").replace(
        "@@BROKEN@@", '<ul class="broken">' + "".join(f'<li data-broken="{esc(key)}"><b>{esc(key)}</b> cannot be shown: {esc(reason)}</li>\n' for key, reason in lost) + "</ul>" if lost else "").replace("@@VIEWS@@", shown)


def repo_of(key, core):
    """The words for the repo of a run. The runs of another repo have its name in front of theirs."""
    name = key.split("/")[0] if "/" in key else core
    return f"{name}: " if name else ""


def view(report, tested="", before=None, status="", alarm="", rails=""):
    """What the page shows of one run."""
    esc = html.escape
    name, summary, now_text, now, marks, steps = run_of(report)
    fresh = before is None or before.get("run") != name  # nothing to compare with, or a new run: nothing is carried over
    was = {} if fresh else before.get("steps", {})
    moved = []

    cards = []
    for n, step, lane, *_rest in steps_of(report):
        kind, facts = steps[n][0], with_skills(report, n, steps[n][1])
        body = ""
        for label, items in facts:
            if label:
                body += f'<h4>{esc(label)}</h4>'
            body += "<ul>" + "".join(f"<li>{esc(item)}</li>" for item in items) + "</ul>"
        old = was.get(str(n), {"state": "todo", "lines": []})
        new = [] if fresh else [f"{label}: {item}" if label else item for label, items in facts for item in items
                                if (f"{label}: {item}" if label else item) not in old["lines"]]
        for line in new:
            item = line.split(": ", 1)[1] if re.match(r"(Pass \d+|(Pass \d+, s|S)kills): ", line) else line
            body = body.replace(f"<li>{esc(item)}</li>", f'<li class="new">{esc(item)}</li>')
        lines = [f"{label}: {item}" if label else item for label, items in facts for item in items]
        gone = [] if fresh else [line for line in old["lines"] if line not in lines]
        changed = not fresh and (new or old["state"] != kind)
        what = ([MOVES[kind]] if old["state"] != kind else []) + ([f"{len(new)} new {'line' if len(new) == 1 else 'lines'}"] if new else [])
        if gone:
            changed, what = True, what + [f"{len(gone)} {'line' if len(gone) == 1 else 'lines'} removed"]
        if changed:
            moved.append(f"{n}. {step}: {', '.join(what)}")
        if n == 2:
            body += promises(section(report, "Step 2."), None if fresh else before.get("promises", []))
        backs = "".join(
            f'<li class="back{" taken" if back in marks else ""}" data-back="{back}">{esc(label)}'
            + (f" · taken {esc(marks[back])}" if back in marks else "") + "</li>"
            for back, _word, label in backs_of(report) if back.startswith(f"{n}-"))
        cards.append(
            f'<article class="step {kind}{" changed" if changed else ""}" data-step="{n}" data-state="{kind}"{' data-changed="yes"' if changed else ""}{"" if n == min(now, len(steps_of(report))) else " hidden"}>'
            f'<header><h3>{n}. {esc(step)}</h3>{'<span class="pill fresh">Updated</span>' if changed else ""}<span class="pill">{STATES[kind]}</span></header>'
            f'<p class="lane">{lane}</p>{body}'
            + (f'<ul class="backs">{backs}</ul>' if backs else "") + "</article>")

    table = decisions(summary)
    if len(table) > 1:
        head = "".join(f"<th>{esc(cell)}</th>" for cell in table[0])
        asked = set() if fresh else set(before.get("decisions", []))
        rows = "".join(f'<tr{"" if fresh or " | ".join(row) in asked else ' class="new"'}>' + "".join(f"<td>{esc(cell)}</td>" for cell in row) + "</tr>"
                       for row in table[1:])
    else:
        asked = set()
    if not fresh:
        if [" | ".join(row) for row in table[1:]] != before.get("decisions", []):
            moved.append("What needs Charlie: the decisions changed")
        if [" | ".join(row[1:3]) for row in promise_rows(section(report, "Step 2."))] != before.get("promises", []):
            moved.append("2. Promises: a promise or its result changed")
        if delivered_lines(report, now) != before.get("delivered", []):
            moved.append("What was delivered: changed")
    if len(table) > 1:
        needs = f'<div class="scroll"><table><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table></div>'
    else:
        needs = '<p class="quiet">Nothing needs Charlie right now.</p>'
    count, drawn = promises_part(report)
    read_by = field(summary, "Checker")
    if now < step_no(report, "Real run"):
        checker = ""
    elif read_by.startswith("Read again after the last fix"):
        checker = '<p class="quiet">A checker with a clean context read this again after the last fix.</p>'
    else:
        checker = '<p class="warn">No checker has read this since the last fix.</p>'
    went = "; ".join(f"{label} (taken {marks[back]})" for back, _word, label in backs_of(report) if back in marks) or "None so far"
    if before is None:
        changes = "First build of this page: there is nothing to compare it with."
    elif fresh:
        changes = ("A new run: there" if now == 1 else "The page shows this run for the first time: there") + " is nothing to compare it with yet, and nothing is carried over from another run."
    elif moved:
        changes = "Changed since the update before: " + "; ".join(moved) + "."
    else:
        changes = "Nothing in the steps or the decisions changed since the update before."
    return (VIEW
            .replace("@@TITLE@@", esc(title_of(report)))
            .replace("@@STATUS@@", status)
            .replace("@@ALARM@@", alarm)
            .replace("@@LOOP@@", loop_part(steps, marks, now, aborted(report), field(tested, "Open gaps")))
            .replace("@@PICTURES@@", pictures_part(report, now, field(tested, "Issues")))
            .replace("@@RAILS@@", rails)
            .replace("@@GOAL@@", esc(field(summary, "Goal").strip('"')))
            .replace("@@NOW@@", esc(opening(report)))
            .replace("@@WENT@@", esc(went))
            .replace("@@CHANGES@@", esc(changes))
            .replace("@@DELIVERED@@", told_part(report) + delivered_part(report, now, None if fresh else before.get("delivered", [])))
            .replace("@@PROMISES@@", f"<section>\n  <h2>The promises of this run</h2>\n  {drawn}\n</section>" if drawn and now <= 3 else "")
            .replace("@@PROMISED@@", f"<section>\n  <details><summary>The promises of this run ({count})</summary>\n  {drawn}\n  </details>\n</section>"
                     if drawn and now > 3 else "")
            .replace("@@NEEDS@@", needs)
            .replace("@@CHECKER@@", checker)
            .replace("@@TESTED@@", ('<p class="quiet">' + f"Step {step_no(report, 'Evidence')} has not happened yet, so these numbers may be from the run before.</p>" if now < step_no(report, "Evidence") and entered(step_no(report, "Evidence"), marks) == 1 and tested else "")
                     + tested_part(tested))
            .replace("@@CARDS@@", "\n".join(cards)))


SHELL = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>core: the runs</title>
<meta name="claude:search" content="Status page of the runs of a build loop, with a switch between the runs. Each run shows its start time, a progress bar, the expected end, a picture of the loop in which a tap on a step shows what happened there, pictures of the run itself, and how close it is to each guardrail. A table lists the decisions that wait for the owner. Also called a run board or run status.">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans:wght@400;500;600&display=swap">
<style>
:root {
  /* layout: a summary strip, the loop as one picture with the card of one step under it, the pictures of the run, then lists */
  --ground: #f3f5f6; --card: #ffffff; --ink: #17242b; --quiet: #586a73; --line: #a9b7be;
  --done: #0f6b6b; --done-wash: #e2f1f0; --here: #9a5b00; --here-wash: #fff1d6; --accent: #b3261e; --you: #fbf0dc; --claude: #eaf1f3; --bad: #fdeceb; --track: #e3e9ec;
  --display: "IBM Plex Mono", ui-monospace, Menlo, monospace; --body: "IBM Plex Sans", system-ui, sans-serif;
}
@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) {
  color-scheme: dark; --ground: #10181c; --card: #182329; --ink: #e6eef1; --quiet: #9fb1b9; --line: #51636c;
  --done: #6fd0c8; --done-wash: #15343a; --here: #ffc566; --here-wash: #3a2c10; --accent: #ff8a80; --you: #2d2617; --claude: #152127; --bad: #3a1d1b; --track: #2a383f; } }
:root[data-theme="dark"] {
  color-scheme: dark; --ground: #10181c; --card: #182329; --ink: #e6eef1; --quiet: #9fb1b9; --line: #51636c;
  --done: #6fd0c8; --done-wash: #15343a; --here: #ffc566; --here-wash: #3a2c10; --accent: #ff8a80; --you: #2d2617; --claude: #152127; --bad: #3a1d1b; --track: #2a383f; }
* { box-sizing: border-box; }
body { margin: 0; background: var(--ground); color: var(--ink); font: 15px/1.5 var(--body); }
main { max-width: 720px; margin: 0 auto; padding: 28px 20px 48px; display: flex; flex-direction: column; gap: 28px; }
h1 { font: 600 26px/1.2 var(--body); margin: 0; text-wrap: balance; }
h2 { font: 500 13px/1.2 var(--display); letter-spacing: .06em; text-transform: uppercase; color: var(--quiet); margin: 0 0 10px; }
.goal { margin: 8px 0 0; max-width: 65ch; color: var(--quiet); }
.facts { display: flex; flex-wrap: wrap; gap: 10px 28px; margin: 14px 0 0; padding: 0; list-style: none; }
.facts b { display: block; font: 500 12px var(--display); color: var(--quiet); }
.now { color: var(--here); font-weight: 600; }
.scroll { overflow-x: auto; background: var(--card); border: 1px solid var(--line); border-radius: 6px; }
table { border-collapse: collapse; width: 100%; min-width: 620px; }
th, td { text-align: left; vertical-align: top; padding: 9px 12px; border-bottom: 1px solid var(--line); }
tbody tr:last-child td { border-bottom: 0; }
th { font: 500 12px var(--display); color: var(--quiet); }
td:first-child { font-family: var(--display); font-variant-numeric: tabular-nums; }
.quiet { color: var(--quiet); margin: 0; }
.warn { margin: 14px 0 0; padding: 8px 12px; border-left: 4px solid var(--accent); background: var(--card); color: var(--accent); font-weight: 600; }
.stats { margin: 0 0 12px; } .stats span { font: 600 22px/1.2 var(--body); font-variant-numeric: tabular-nums; }
.tested td:first-child { font-family: var(--body); } .tested td { font-size: 14px; overflow-wrap: anywhere; }
.tested td:nth-child(2), .tested td:nth-child(3) { white-space: nowrap; font-variant-numeric: tabular-nums; }
.tested .group th { background: var(--ground); letter-spacing: .06em; text-transform: uppercase; }
.tested td.bad { color: var(--here); font-weight: 600; }
.verdict { margin: 0; font: 600 18px/1.35 var(--body); } .verdict.ok { color: var(--done); } .verdict.look { color: var(--here); }
.exceptions { margin: 8px 0 0; padding-left: 20px; } .exceptions li + li { margin-top: 4px; }
details.all > summary { font-weight: 500; color: var(--quiet); } details.all .stats { margin-top: 10px; }
details { margin-top: 16px; } summary { cursor: pointer; font: 600 15px/1.3 var(--body); padding: 6px 0; } details .scroll { margin-top: 8px; }
.miss { margin: 4px 0 0; color: var(--here); }
section h3 { font: 600 15px/1.3 var(--body); margin: 18px 0 6px; } section > ul:not(.facts):not(.legend) { margin: 0; padding-left: 20px; }
.loop, .picture svg { display: block; width: 100%; height: auto; overflow: visible; }
.loop text, .picture text { font: 12.500px var(--body); fill: var(--ink); } .node .name, .node .note, .spot text, .sign .name { text-anchor: middle; } text.name { font-weight: 600; }
.loop .zone { font: 500 11px var(--display); letter-spacing: .08em; fill: var(--quiet); } .loop .number { font: 10.500px var(--display); fill: currentColor; } text.note { font-size: 10.500px; fill: var(--quiet); }
.you { fill: var(--you); } .hub { fill: var(--ground); stroke: var(--line); } .fence { fill: var(--claude); stroke: var(--done); stroke-width: 1.6; stroke-dasharray: 7 5; } .fence.bad { stroke: var(--accent); stroke-width: 2.4; }
.sign rect { fill: var(--card); stroke: var(--done); stroke-width: 1.6; } .sign .name { fill: var(--done); } .sign.bad rect { stroke: var(--accent); } .sign.bad .name { fill: var(--accent); }
.node { color: var(--quiet); } .node > rect, .node > path, .node > ellipse { fill: var(--card); stroke: var(--line); stroke-width: 1.4; } .node > .icon { fill: none; stroke: currentColor; stroke-width: 1.8; stroke-linecap: round; stroke-linejoin: round; }
.node.done, .node.claude, .node.store { color: var(--done); } .node.done > rect, .node.claude > rect, .node.store > :not(text) { stroke: var(--done); } .node.done > rect { fill: var(--done-wash); }
.node.current, .node.you { color: var(--here); } .node.current > rect { fill: var(--here-wash); stroke: var(--here); stroke-width: 2.6; } .node.you > rect { fill: var(--you); stroke: var(--here); }
.node.again > rect, .node.skipped > rect { stroke-dasharray: 4 3; } .node.bad { color: var(--accent); } .node.bad > rect { fill: var(--bad); stroke: var(--accent); }
[data-go] { cursor: pointer; outline: none; } [data-go]:focus-visible > rect { stroke: var(--ink); stroke-width: 3; } [data-go][aria-pressed="true"] > .name { text-decoration: underline; text-underline-offset: 3px; }
.way { fill: none; stroke: var(--line); stroke-width: 1.6; stroke-linejoin: round; } .way.good { stroke: var(--done); stroke-width: 1.9; } .way.here { stroke: var(--here); stroke-width: 2.2; } .way.bad, .way.old, .way.blocked, .way.taken, .cross { stroke: var(--accent); stroke-width: 2; fill: none; }
.way.back, .way.old, .way.blocked, .way.taken { stroke-dasharray: 4 4; } text.word { font-size: 11px; fill: var(--quiet); } text.word.taken { fill: var(--accent); font-weight: 600; }
.picture + .picture { margin-top: 26px; } .picture h3 { font-size: 17px; margin-bottom: 0; } .picture ul { list-style: none; margin: 8px 0 0; padding: 0; } .picture li { display: flex; gap: 8px; margin-top: 7px; align-items: baseline; }
g.spot rect { fill: var(--card); stroke: var(--quiet); stroke-width: 1.5; } g.spot text { font-size: 10.500px; font-weight: 600; fill: var(--quiet); } g.test rect { fill: var(--done); stroke: var(--card); } g.test text { fill: var(--card); }
g.fault rect { stroke: var(--accent); } g.fault text { fill: var(--accent); } g.weak rect { stroke: var(--here); } g.weak text { fill: var(--here); }
b.spot { flex: none; display: inline-block; min-width: 20px; text-align: center; border: 1.5px solid var(--quiet); border-radius: 10px; font-size: 11.500px; line-height: 17px; padding: 0 5px; } b.spot a { color: inherit; text-decoration: none; }
b.test { background: var(--done); border-color: var(--done); color: var(--card); } b.fault { border-color: var(--accent); color: var(--accent); } b.weak { border-color: var(--here); color: var(--here); }
.gbox { background: var(--card); border: 1px solid var(--line); border-radius: 12px; padding: 14px; } .gbar + .gbar { margin-top: 11px; } .gbar { display: grid; grid-template-columns: auto auto; justify-content: space-between; gap: 3px 8px; color: var(--done); }
.gbar b { font-weight: 500; color: var(--ink); } .gbar span { font-weight: 600; font-variant-numeric: tabular-nums; } .gbar i { font-style: normal; font-weight: 400; color: var(--quiet); } .gbar div { grid-column: 1 / 3; min-width: 100%; height: 8px; border-radius: 4px; background: var(--track); overflow: hidden; } .gbar u { display: block; height: 8px; background: currentColor; }
.gbox + .quiet { margin-top: 14px; } .gbox.warned { border: 2px solid var(--here); } .gbox.warned p:first-child { margin-top: 0; } .gbox.warned b { color: var(--here); }
.gbar.near { color: var(--here); } .gbar.hit { color: var(--accent); } .gbox.stop { border: 2px solid var(--accent); } .gbox.stop h3 { margin: 0; color: var(--accent); } .gbox p { margin: 8px 0 0; } .gbox p b { display: block; }
.broken { max-width: 720px; margin: 16px auto 0; padding: 8px 20px 8px 36px; color: var(--accent); } a { color: var(--done); }
.step { margin-top: 14px; background: var(--card); border: 1px solid var(--line); border-radius: 6px; padding: 12px 14px 12px; min-width: 0; }
.step header { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
.step h3 { font: 600 15px/1.3 var(--body); margin: 0; flex: 1 1 auto; }
.pill { font: 500 11px var(--display); padding: 2px 8px; border-radius: 999px; border: 1px solid var(--line); color: var(--quiet); white-space: nowrap; }
.lane { margin: 2px 0 0; font: 500 11px var(--display); letter-spacing: .06em; text-transform: uppercase; color: var(--quiet); }
.step ul { margin: 8px 0 0; padding-left: 18px; overflow-wrap: anywhere; }
.step li + li { margin-top: 3px; }
.step h4 { font: 500 12px var(--display); color: var(--quiet); margin: 10px 0 0; }
.step ol { margin: 8px 0 0; padding-left: 22px; overflow-wrap: anywhere; font-size: 14px; }
.mark { font: 500 11px var(--display); color: var(--done); border: 1px solid var(--line); border-radius: 999px; padding: 0 6px; white-space: nowrap; }
.mark.bad { color: var(--accent); border-color: var(--accent); }
.step.done { border-left: 4px solid var(--done); } .step.done .pill { background: var(--done-wash); color: var(--done); border-color: transparent; }
.step.current { border: 2px solid var(--here); background: var(--here-wash); } .step.current .pill { background: var(--here); color: var(--card); border-color: transparent; }
.step.again, .step.todo, .step.skipped { border-style: dashed; } .step.again h3, .step.todo h3, .step.skipped h3 { color: var(--quiet); font-weight: 500; }
.changes { margin: 14px 0 0; padding: 8px 12px; border-left: 4px solid var(--here); background: var(--here-wash); max-width: 80ch; }
.step.changed { box-shadow: 0 0 0 3px var(--here-wash); } .pill.fresh { background: var(--here-wash); color: var(--here); border-color: var(--here); }
li.new, tr.new td { background: var(--here-wash); } li.new { border-radius: 3px; }
.flow { margin-top: 14px; background: var(--card); border: 1px solid var(--line); border-radius: 6px; }
.box { padding: 9px 12px; font-size: 14px; overflow-wrap: anywhere; border-left: 4px solid var(--line); } .box + .box { border-top: 1px solid var(--line); }
.box b { display: block; font: 500 12px var(--display); color: var(--quiet); margin-bottom: 4px; }
.box p { margin: 0; } .box ul { margin: 0; padding-left: 16px; } .box li + li { margin-top: 8px; } .box code { font: 13px var(--display); }
.box.said { border-left-color: var(--ink); } .box.said p { font-weight: 600; } .box.cases, .box.made { border-left-color: var(--done); } .box.hole { border-left-color: var(--here); }
.box.said p.plain { font-weight: 400; } .box b .mark { margin-left: 4px; }
.was { margin: 6px 0 0; color: var(--quiet); font-size: 13px; max-width: 80ch; }
.catch { display: block; color: var(--quiet); font-size: 13px; } .box .mark { display: inline-block; margin-top: 2px; }
.flow.new .box { box-shadow: 0 0 0 3px var(--here-wash); }
.ends { margin: 12px 0 0; padding: 0; list-style: none; max-width: 80ch; } .ends li + li { margin-top: 8px; }
.ends b { display: block; font: 500 12px var(--display); color: var(--quiet); }
.told { margin: 0; padding: 0; list-style: none; max-width: 80ch; } .told li + li { margin-top: 18px; } .told p { margin: 0 0 8px; overflow-wrap: anywhere; }
.told b { display: block; font: 500 12px var(--display); color: var(--quiet); }
.backs { color: var(--quiet); font-size: 13px; } .back.taken { color: var(--accent); font-weight: 600; }
@media (max-width: 760px) {
  table { min-width: 540px; font-size: 14px; }
}
.versions { max-width: 720px; margin: 0 auto; padding: 12px 20px 0; color: var(--quiet); }
nav { max-width: 720px; margin: 0 auto; padding: 16px 20px 0; display: flex; flex-wrap: wrap; gap: 8px; align-items: flex-start; }
nav button { font: 600 14px/1.3 var(--body); color: var(--ink); background: var(--card); border: 1px solid var(--line); border-radius: 6px; padding: 8px 12px; min-height: 44px; text-align: left; cursor: pointer; }
nav button small { display: block; font: 500 11px var(--display); color: var(--quiet); }
nav button.waits { border-color: var(--here); } nav button.waits small { color: var(--here); }
nav button[aria-current] { background: var(--done-wash); border: 2px solid var(--done); }
nav button:focus-visible { outline: 3px solid var(--here); outline-offset: 2px; }
nav details { margin: 0; flex-basis: 100%; } nav details button { margin: 4px 6px 4px 0; } nav summary { font-size: 14px; color: var(--quiet); }
.bar { display: flex; gap: 3px; margin: 14px 0 6px; } .bar i { flex: 1; height: 12px; border-radius: 3px; border: 1px solid var(--line); background: linear-gradient(90deg, var(--done) var(--filled), var(--card) var(--filled)); }
.status .facts { margin: 10px 0 6px; } .late, .over { color: var(--accent); font-weight: 600; }
</style>
</head>
<body>
@@SWITCH@@
@@BROKEN@@
@@HEADS@@
@@VIEWS@@<script>
@@SCRIPT@@
</script>
</body>
</html>
"""

VIEW = """<section>
  <h2>Run</h2>
  <h1>@@TITLE@@</h1>
  <p class="now">@@NOW@@</p>
  @@STATUS@@
  <p class="goal">Goal, in Charlie's words: "@@GOAL@@"</p>
  <ul class="facts">
    <li><b>Ways back taken</b>@@WENT@@</li>
  </ul>
  <p class="changes">@@CHANGES@@</p>
  @@CHECKER@@
</section>
@@ALARM@@
<section>
  <h2>The loop in this run</h2>
  @@LOOP@@
  <p class="quiet">Tap a step to see what happened there.</p>
@@CARDS@@
</section>
@@PICTURES@@
@@RAILS@@
@@DELIVERED@@
@@PROMISES@@
<section>
  <h2>What needs Charlie</h2>
  @@NEEDS@@
</section>
@@PROMISED@@
<section>
  <h2>What is tested</h2>
  @@TESTED@@
</section>"""

HEADS = '<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>' + "".join(  # the heads of the arrows, once for every picture
    f'<marker id="to-{name}" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" markerUnits="userSpaceOnUse" orient="auto"><path d="M0 0L8 4 0 8Z" fill="var(--{colour})"/></marker>'
    for name, colour in (("next", "line"), ("good", "done"), ("here", "here"), ("bad", "accent"))) + "</defs></svg>"

SCRIPT = """const main = document.querySelector('main'), views = {};
document.querySelectorAll('[data-run]').forEach(e => { views[e.dataset.run] = e.innerHTML; });
function open(run) {
  main.innerHTML = views[run];
  main.dataset.run = run;
  document.querySelectorAll('nav button').forEach(b => b.dataset.to === run ? b.setAttribute('aria-current', 'true') : b.removeAttribute('aria-current'));
  show(main.querySelector('.step:not([hidden])').dataset.step);
  tick();
}
function show(n) {  // the card of one step, under the picture of the loop
  main.querySelectorAll('.step').forEach(e => { e.hidden = e.dataset.step !== n; });
  main.querySelectorAll('[data-go]').forEach(e => e.setAttribute('aria-pressed', e.dataset.go === n));
}
function tapped(event) {
  const step = event.target.closest('[data-go]');
  if (!step || (event.type === 'keydown' && event.key !== 'Enter' && event.key !== ' ')) return;
  event.preventDefault();
  show(step.dataset.go);
  main.querySelector('.step:not([hidden])').scrollIntoView({ block: 'nearest' });
}
main.addEventListener('click', tapped);
main.addEventListener('keydown', tapped);
function lasted(ms) {
  const m = Math.max(0, Math.round(ms / 60000));
  return m >= 60 ? Math.floor(m / 60) + ' h ' + String(m % 60).padStart(2, '0') + ' min' : m + ' min';
}
function tick() {  // the time keeps running while the page is open
  const start = main.querySelector('[data-start]'), running = main.querySelector('.running'), due = main.querySelector('[data-eta]');
  if (start && running) running.textContent = lasted(Date.now() - new Date(start.dataset.start));
  if (due) {
    const over = Date.now() - new Date(due.dataset.eta);
    due.classList.toggle('late', over > 0);
    main.querySelector('.over').textContent = over > 0 ? 'passed ' + lasted(over) + ' ago' : '';
  }
}
document.querySelectorAll('nav button').forEach(b => b.addEventListener('click', () => { open(b.dataset.to); window.scrollTo(0, 0); }));
open(main.dataset.run);
setInterval(tick, 20000);"""
SHELL = SHELL.replace("@@SCRIPT@@", SCRIPT).replace("@@HEADS@@", HEADS)


def adoption():
    return script("run").adoption()


def folders(root):
    """The folders of the repo, each with the branch it is on, the first folder first. Outside a git repo it is the one folder."""
    if not (root / ".git").exists():
        return {root: ""}
    done = subprocess.run(["git", "-C", str(root), "worktree", "list", "--porcelain"], capture_output=True, text=True, encoding="utf-8")
    found = {}
    for part in done.stdout.split("\n\n"):
        lines = dict(line.split(" ", 1) for line in part.splitlines() if " " in line)
        if "worktree" in lines:
            found[Path(lines["worktree"])] = lines.get("branch", "").removeprefix("refs/heads/")
    return found or {root: ""}


def every_run(source, homes):
    """The report of every run, by its file name: from the folder it is given in, and the open ones from the other folders."""
    found = {}
    for home, branch in [(source.parent.parent, "")] + list(homes.items()):
        for path in sorted((home / "runs").glob("*.md")):
            if path.name == "TEMPLATE.md" or not path.is_file():
                continue
            text = path.read_text(encoding="utf-8", errors="replace")
            if path.stem not in found or branch == f"run/{path.stem}":  # a run counts as it is in its own folder
                found[path.stem] = (path, text)
    return found


def repos_of(home):
    """The folders of core and of every repo that adopted it, by the name before their runs: none for core. A repo that core does not know is shown alone."""
    own, helper = folders(home), adoption()
    if not (home / ".git").exists() or not (helper.CORE / ".git").exists():
        return {"": own}
    core = folders(helper.CORE)
    others = [] if next(iter(own)) not in [next(iter(core)), *helper.adopted()] else helper.adopted()
    names = [repo.name if [one.name for one in others].count(repo.name) == 1 else f"{repo.parent.name}-{repo.name}" for repo in others]
    return {"": core if others else own, **{f"{name}/": folders(repo) for name, repo in zip(names, others)}}


def other(key):
    """The name of the repo of a run that is not core's, from the name of the run on the page."""
    return key.split("/")[0] if "/" in key else ""


def runs_of(source, repos):
    """The report of every run in every repo, by the name of the repo and of its file."""
    return {f"{name}{key}": one for name, homes in repos.items()
            for key, one in every_run(source if source.parent.parent in homes else next(iter(homes)) / "runs" / "none.md", homes).items()}


def table_of(home, recount):
    """What a folder says is tested, with the open issues of now. A table that cannot be counted again is shown as it is."""
    text = (home / "TESTED.md").read_text(encoding="utf-8", errors="replace") if (home / "TESTED.md").is_file() else ""
    try:
        return recount(text, home) if text else ""
    except (Exception, SystemExit) as fault:
        print(f"The page shows an older count of the open issues for {home.name}: {type(fault).__name__}: {fault}")
        return text


def write(source, recount=lambda table, _home: table, used=None):
    """Build the one page of the repo from every run report, and remember what it showed of each run, to compare with at the next update."""
    source = Path(source).resolve()
    repos = repos_of(source.parent.parent)
    homes, core = {home: branch for some in repos.values() for home, branch in some.items()}, next(iter(repos[""]))
    folder = core / "pages"
    named = core.name if (core / ".git").exists() else ""
    folder.mkdir(exist_ok=True)
    memory = folder / "live.json"
    kept = {}
    with contextlib.suppress(OSError, ValueError, AttributeError):  # without its memory the page marks everything as new
        kept = {key: was for key, was in json.loads(memory.read_text(encoding="utf-8")).get("runs", {}).items() if isinstance(was, dict)}
    runs, run, views, remembered, lost, notes = runs_of(source, repos), script("run"), [], {}, [], {}
    open_now = len(run.taken(homes)) if (source.parent.parent / ".git").exists() else 1
    for key, (path, report) in runs.items():
        try:  # each run is read apart, so a broken one is named and leaves the others alone
            clock, rails = datetime.now().astimezone(), ""
            now, was, log = snapshot(report), kept.get(key, {}), run.look(path, clock) if path.resolve() == source else run.looked(path, run.read_log(run.log_of(path)), clock)  # a script writes only into the log of its own run
            alarm = aborted_part(run, run_of(report)[1], log[-1] if log else {}) if aborted(report) else ""
            if log and not over(report):
                private = private_in(run, path)
                found = run.counts(path, log, clock) | {run.OPEN: open_now, run.ASKED: max(0, len(decisions(run_of(report)[1])) - 1), run.SENT: len(private)} | dict(zip(run.RESOURCES, used or ()))
                rails, (warned, notes[key]) = rails_part(run, found, private, other(key)), warned_part(run, log, clock, found)
                alarm += warned
            # the same content built again keeps its marks; new content is compared with what the page showed last
            before = was.get("before") if was.get("now") == now else was.get("now")
            ended = over(report)
            tested = table_of(path.parent.parent, recount) if not ended or path == source else ""
            rails += grown_part(run, path.parent, path.stem) if not ended or path == source else ""
            inner = view(report, tested, before or {"run": None}, status_part(log, clock, path.parent.parent), alarm, rails)
        except (Exception, SystemExit) as fault:
            lost.append((key, broken(report) or (str(fault) if isinstance(fault, SystemExit) else f"something in it cannot be read, such as a wrong row in a table ({type(fault).__name__}: {fault})")))
            remembered.update({key: kept[key]} if key in kept else {})
            continue
        inner = inner.replace("<h2>Run</h2>", f"<h2>Run in {html.escape(repo_of(key, named)[:-2])}</h2>", 1) if named else inner
        inner = inner.replace(html.escape(opening(report)), html.escape(opening(report, other(key))), 1)
        remembered[key] = {"before": before, "now": now}
        if ended and not tested:
            inner = inner.replace(tested_part(""), '<p class="quiet">This run is over. The tests as they stand now are in the view of the newest run.</p>')
        views.append((key, report, inner))
    def place(one):  # the runs that wait for Charlie, then the open ones, then the finished ones, the newest first
        key, report, _inner = one
        return (0 if waits(report) else 2 if over(report) else 1, runs[key][0] != source)
    if not views:
        sys.exit("refused: no report can be shown: " + "; ".join(f"{key}: {reason}" for key, reason in lost))
    views = sorted(sorted(views, key=lambda one: one[0], reverse=True), key=place)
    target = folder / "live.html"
    versions = adoption().notes() if (source.parent.parent / ".git").exists() and (adoption().CORE / ".git").exists() else []
    top = "".join(f'<p class="versions">{html.escape(line)}</p>\n' for line in versions)
    target.write_text(page(views, views[0][0], lost, named, notes).replace("<body>\n", f"<body>\n{top}", 1), encoding="utf-8", newline="\n")
    memory.write_text(json.dumps({"runs": remembered}), encoding="utf-8")
    return target


def of_each_repo(core):
    """Count the open issues of a run in the repo of that run: `core` counts those of core, and every other repo is asked once."""
    helper, asked = adoption(), {}
    def recount(table, home):
        repo = helper.first_of(home)
        if repo in (None, helper.first_of(helper.CORE)):
            return core(table, home)
        if repo not in asked:
            asked[repo] = script("breaks").counter(repo)
        return asked[repo](table, home)
    return recount


def warnings_line(run, source, log):
    """The warnings a run has passed, as the message and the report name them."""
    return "; ".join(run.passed(run.counts(source, log, datetime.now().astimezone()))) or "None"


def message(source, recount):
    """Print what the message at step 6 says of the open issues and of the warnings, and write the same lines into the report. The issues are counted again, also in TESTED.md."""
    home, run, report = source.parent.parent, script("run"), source.read_text(encoding="utf-8")
    if not (home / "TESTED.md").exists():
        sys.exit(f"refused: {home.name} has no TESTED.md. Plant its faults first, with breaks.py")
    table = recount((home / "TESTED.md").read_text(encoding="utf-8"), home)
    log = run.read_log(run.log_of(source))
    lines = kind_lines(table) + [("Warnings passed", warnings_line(run, source, log))]
    missing = [name for name, _words in lines if not re.search(rf"(?m)^- \*\*{name}:\*\* ", report)]
    if run_of(report)[3] != step_no(report, "Real run") or missing:
        sys.exit(f"refused: {source.name} is not at step {step_no(report, 'Real run')}" if not missing else f"refused: {source.name} has no line for: {', '.join(missing)}")
    for name, words in lines:
        report = re.sub(rf"(?m)^- \*\*{name}:\*\* .*$", lambda _old, line=f"- **{name}:** {words}": line, report, count=1)
        print(f"- **{name}:** {words}")
        if name == "Faults not fixed":  # each planned one in full; the accepted ones are folded on the page
            print("".join(f"  - {item}\n" for item in bullets(table, "Faults that are not fixed") if not item.split(": ")[0].endswith(", accepted")), end="")
    (home / "TESTED.md").write_text(table, encoding="utf-8", newline="\n")
    source.write_text(report, encoding="utf-8", newline="\n")


def main(words):
    sys.stdout.reconfigure(errors="replace") if hasattr(sys.stdout, "reconfigure") else None  # a sign the computer cannot print stops nothing
    if words[0] == "message":
        source, helper = Path(words[1]).resolve(), adoption()
        repo = helper.first_of(source.parent.parent)
        return message(source, script("breaks").counter() if repo in (None, helper.first_of(helper.CORE)) else script("breaks").counter(repo))
    source = Path(words[0]).resolve()
    more = {}
    if (Path(__file__).resolve().parent / ".git").exists() and source.parent.parent in {home for homes in repos_of(Path(__file__).resolve().parent).values() for home in homes}:
        try:
            more["recount"] = script("breaks").counter()
        except (Exception, SystemExit) as fault:
            print(f"The page shows an older count of the open issues: {fault}")
        more["recount"] = of_each_repo(more.get("recount") or (lambda table, _home: table))
        try:
            more["used"] = script("machine").measure()
        except OSError as fault:
            print(f"The page does not show how much of the computer is in use: {fault}")
    print(write(source, **more))
    report = source.read_text(encoding="utf-8", errors="replace")
    if broken(report):
        sys.exit(f"{source.name} cannot be shown: {broken(report)}. The page shows the other runs.")
    runs = runs_of(source, repos_of(source.parent.parent))
    print(opening(report, next((other(key) for key, (path, _text) in runs.items() if path == source), "")))
    others = [name + (f" in {other(key)}" if other(key) else "") for key, (path, text) in runs.items() if path != source for name in also_waiting([text])]
    print("".join(f"This may not go to GitHub: {line}\n" for line in private_in(script("run"), source)), end="")
    print("Also waiting for Charlie: " + (", ".join(others) or "no other run"))
    print("\n".join(adoption().damaged()) if (adoption().CORE / ".git").exists() else "", end="\n")
    told = section(report, "What was delivered")
    if run_of(report)[3] == step_no(report, "Real run") and field(told, "Weak checks").startswith("["):
        run = script("run")
        lines = (kind_lines(table_of(source.parent.parent, more["recount"])) if "recount" in more else []) + [("Warnings passed", warnings_line(run, source, run.read_log(run.log_of(source))))]
        differ = [name for name, line in lines if field(told, name) != line]
        if differ:
            sys.exit(f"the message at step 6 has other counts than the page: {', '.join(differ)}. Run: python page.py message {words[0]}")


if __name__ == "__main__":
    main(sys.argv[1:])
