"""Build the status page of the repo from the saved run reports.

    python page.py runs/2026-12-24-some-goal.md

writes pages/live.html, the one page of the repo, whichever run it is given.
The page holds a view of every run, with a switch between them, and opens on
the run that waits for Charlie. A view is the flowchart he reads: the status of
the run, the ten steps in two lanes, what happened at each step, the ways back
that were taken, what was delivered, and the decisions that wait for him. It
marks what is new in each run since the page was built last, which it remembers
in pages/live.json. It also prints the line that opens a message about the run.
"""
import functools
import html
import importlib.util
import json
import re
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path

# step, name, lane, column and row on the page
STEPS = [
    (1, "Goal", "Charlie", 1, 1),
    (2, "Promises", "Claude", 2, 1),
    (3, "Yes", "Charlie", 1, 2),
    (4, "Tests fail first", "Claude", 2, 2),
    (5, "Build", "Claude", 2, 3),
    (6, "Evidence", "Claude", 2, 4),
    (7, "Real run", "Charlie", 1, 4),
    (8, "Correction", "Charlie", 1, 5),
    (9, "Clean-up", "Claude", 2, 5),
    (10, "Ship", "Claude", 2, 6),
]
BACKS = [
    ("3-2", "no", "Charlie says no: Claude rewrites, back to 2"),
    ("8-4", "promise", "a promise was broken: back to 4"),
    ("8-2", "want", "the want is new: back to 2"),
]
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


def taken(summary):
    """Which ways back the run took, and how often, from the summary line."""
    marks = {}
    line = field(summary, "Ways back taken")
    if line.startswith("<"):
        return marks  # the line is not filled in yet: the template's example is not a way back
    for part in line.split("; "):
        times = re.search(r"\(([^)]*)\)", part)
        if "back to 4" in part:
            back = "8-4"
        elif "back to 2" in part:
            back = "3-2" if re.match(r"\s*(Charlie says )?no\b", part, re.I) else "8-2"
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


def entered(n, marks):
    """How many times the run has come to step n: once, and once more for each time a way back led past it."""
    count = 1
    for back, times in marks.items():
        source, target = (int(end) for end in back.split("-"))
        if target <= n <= source:
            count += int(found.group()) if (found := re.search(r"\d+", times)) else 2 if "twice" in times else 1
    return count


@functools.lru_cache(maxsize=None)  # one report is read many times while a page is built
def run_of(report):
    """What the page shows of a run: its name, the step it is at, the ways back it took, and per step the state and the facts."""
    name = re.match(r"# Run report: (.*)", report).group(1).strip()
    summary = section(report, "Summary")
    now_text = field(summary, "Now at")
    now_match = re.search(r"step (10|[1-9])\b", now_text, re.I)
    if now_text.lower().startswith("finished"):
        now = FINISHED
    elif now_match:
        now = int(now_match.group(1))
    else:
        raise ValueError('the report\'s summary needs a line "- **Now at:** Step N. Name" or "- **Now at:** Finished"')
    marks = taken(summary)
    steps = {}
    for n, _step, _lane, _col, _row in STEPS:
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


def snapshot(report):
    """What a page showed, kept to mark what is new at the next update: the run, each step's state and lines, and the decisions."""
    name, summary, _now_text, now, _marks, steps = run_of(report)
    return {"run": name,
            "steps": {str(n): {"state": kind, "lines": [f"{label}: {item}" if label else item for label, items in facts for item in items]}
                      for n, (kind, facts) in steps.items()},
            "promises": [" | ".join(row[1:3]) for row in promise_rows(section(report, "Step 2."))],
            "delivered": delivered_lines(report, now),
            "decisions": [" | ".join(row) for row in decisions(summary)[1:]]}


def delivered_lines(report, now):
    """What the page shows of what was delivered: nothing before step 7, then each row, the totals and the reasons."""
    if now < 7:
        return []
    part = section(report, "What was delivered")
    return [delivered_line(row) for row in delivered_rows(report)] + [field(part, name) for name in ("Totals", "For accepting", "Against accepting")]


def delivered_line(row):
    return " | ".join(row[:4] + [" / ".join(case) for case in row[4]])


def rich(text):
    """Escaped text, with words in backticks shown as code."""
    return re.sub(r"`([^`]+)`", r"<code>\1</code>", html.escape(text))


def delivered_part(report, now, known=None):
    """The part "What was delivered", from step 7 on: a small flowchart for each promise of the run, the totals, and the reasons for and against."""
    part = section(report, "What was delivered")
    rows = delivered_rows(report)
    if now < 7:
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
            "Each row reads: the promise, its new test cases, what was built, what is not covered.</p>")
    ends = "".join(f"<li><b>{label}</b>{rich(field(part, label) or '-')}</li>" for label in ("Totals", "For accepting", "Against accepting"))
    return f'<section>\n  <h2>What was delivered</h2>\n  {lead}{flows}\n  <ul class="ends">{ends}</ul>\n</section>'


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
    """The promises of the run, each drawn as a small flowchart: when it applies, what must happen, what must never happen."""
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


def kinds_part(tested):
    """What the checks do not cover, by kind: the faults in full, the weak checks as one count and one standing line for
    what rests on Claude. Also the exceptions the three kinds add to the verdict."""
    esc = html.escape
    if not field(tested, "Rests on Claude"):
        return "", []
    listed = [item for item in bullets(tested, "Faults that are not fixed") if item != "None"]
    faults = [found.groups() for found in (re.match(r"(Gap \d+, .*?), (waiting for Charlie|to be fixed|accepted): (.*)$", item) for item in listed) if found]
    waiting = [(where, text) for where, state, text in faults if state == "waiting for Charlie"]
    answered = [(where + ", to be fixed", text) for where, state, text in faults if state == "to be fixed"]
    accepted = [(where, text) for where, state, text in faults if state == "accepted"]
    counts = [int(number) for number in re.findall(r"\d+", field(tested, "Weak checks"))]
    weak_now = counts[0] if counts else 0
    weak_start = counts[1] if len(counts) > 1 else weak_now  # when nobody knows the start, the page does not claim a growth
    still = bullets(tested, "Weak checks open on promises this run changed")
    exceptions = []
    if waiting:
        exceptions.append(f"{len(waiting)} {'fault is' if len(waiting) == 1 else 'faults are'} not fixed and "
                          f"{'waits' if len(waiting) == 1 else 'wait'} for your answer. Each is shown in full below.")
    if answered:
        exceptions.append(f"{len(answered)} {'fault' if len(answered) == 1 else 'faults'} Charlie wants fixed {'is' if len(answered) == 1 else 'are'} still there.")
    if len(faults) != len(listed):
        exceptions.append("The page could not read every fault that is not fixed: see TESTED.md.")
    if still:
        exceptions.append("Weak checks still open on a promise this run changed: " + "; ".join(still))
    if weak_now > weak_start:
        exceptions.append(f"More weak checks are open than when the run started: {weak_now} against {weak_start}.")
    shown = "".join(f"<li><b>{esc(where)}</b> {esc(text)}</li>" for where, text in waiting + answered)
    folded = ('<details class="accepted">' + f"<summary>Faults Charlie accepted: {len(accepted)}</summary><ul>"
              + "".join(f"<li><b>{esc(where)}</b> {esc(text)}</li>" for where, text in accepted) + "</ul></details>") if accepted else ""
    part = ("<h3>What the checks do not cover</h3>"
            f'<ul class="facts"><li><b>Faults not fixed</b>{len(waiting)} waiting for your answer, {len(answered)} to be fixed, {len(accepted)} accepted</li>'
            f"<li><b>Weak checks</b>{weak_now} open</li>"
            f"<li><b>Rests on Claude</b>{esc(field(tested, 'Rests on Claude'))} things no script can see</li></ul>"
            + (f'<ul class="exceptions">{shown}</ul>' if shown else "") + folded)
    return part, exceptions


def tested_part(tested):
    """The part "What is tested": one verdict line, the exceptions and the growth of the tests, then the full table folded shut."""
    esc = html.escape
    rows = [row for row in decisions(tested) if len(row) == 9][1:]
    if not rows:
        return '<p class="quiet">Not measured yet. `python breaks.py` writes the table this part is built from.</p>'
    must = [found.groups() for found in (re.match(r"(.*): (covered|not covered.*)$", item) for item in bullets(tested, "Must never break")) if found]
    sizes = [int(found.group(1)) if (found := re.search(r"(-?\d+) lines", field(tested, label))) else None
             for label in ("Tests grew", "What they test grew")]
    exceptions = [f"A check fails: {row[2]}" for row in rows if row[4] not in ("pass", "no check")]
    exceptions += [f"A promise has no check: {row[2]}" for row in rows if row[4] == "no check"]
    exceptions += [f"Must never break, and {state}: {promise}" for promise, state in must if state != "covered"]
    exceptions += bullets(tested, "Older checks changed in this run")
    if None not in sizes and sizes[0] > sizes[1]:
        exceptions.append(f"The tests grew more than what they test: {sizes[0]} lines against {sizes[1]}. "
                          "Claude proposes merges at step 7, or says why none is possible.")
    exceptions += [f"Proposed cut or merge: {item}" for item in bullets(tested, "Checks to cut or merge")]
    kinds, more = kinds_part(tested)
    exceptions += more
    if exceptions:
        verdict = f'<p class="verdict look">{len(exceptions)} {"thing" if len(exceptions) == 1 else "things"} to look at in the tests</p>'
    elif not must:
        verdict = '<p class="verdict">No exceptions, and no promise is marked as must never break yet.</p>'
    else:
        verdict = (f'<p class="verdict ok">Healthy: all {len(must)} must-never-break promises are fully covered, '
                   'no older check changed, and the tests did not outgrow what they test.</p>')
    listing = "<ul class=\"exceptions\">" + "".join(f"<li>{esc(item)}</li>" for item in exceptions) + "</ul>" if exceptions else ""
    gapped = sum(1 for row in rows if row[8] != "None")
    grown = "".join(f"<li><b>{label}</b>{'unknown' if size is None else f'{size:+d} lines'}</li>"
                    for label, size in zip(("Tests grew in this run", "What they test grew"), sizes))
    facts = (f'<ul class="facts"><li><b>Must never break</b>{f"{sum(1 for _p, state in must if state == 'covered')} of {len(must)} fully covered" if must else "None marked yet"}</li>'
             f'{grown}<li><b>Ordinary promises with known gaps</b>{gapped} of {len(rows) - len(must)}</li></ul>')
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
                         f'<td{"" if gaps == "None" else " class=bad"}>{esc(gaps)}</td></tr>')
    head = ('<thead><tr><th>Promise</th><th>Last result</th><th>Breaks caught</th><th>Shown to fail by</th>'
            '<th>Open gaps</th></tr></thead>')
    count = {weak: bodies[weak].count("<tr><td>") for weak in bodies}
    look = (f'<h3>Needs a look: {count[True]} of {len(rows)} promises</h3>'
            '<p class="quiet">The check fails, missed a break, or has an open gap. The cause is in colour.</p>'
            f'<div class="scroll"><table class="tested">{head}<tbody>{bodies[True]}</tbody></table></div>') if count[True] else ""
    rest = (f'<details><summary>Fully covered: {count[False]} of {len(rows)} promises</summary>'
            f'<div class="scroll"><table class="tested">{head}<tbody>{bodies[False]}</tbody></table></div></details>') if count[False] else ""
    cut = [line[2:] for line in section(tested, "Checks to cut or merge").splitlines() if line.startswith("- ")]
    general = [line[2:] for line in section(tested, "Gaps that belong to no single promise").splitlines() if line.startswith("- ")]
    general = bullets(tested, "Gaps that belong to no single promise")
    general_part = ("<h3>Gaps that touch every promise</h3><ul>" + "".join(f"<li>{esc(item)}</li>" for item in general) + "</ul>") if general else ""
    what = ('<p class="quiet">A break is a fault planted on purpose in a copy of the repo, one at a time. It is caught when the check '
            'of that promise fails on the copy. A gap is something the checks cannot see, found by reading.</p>')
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


def over(report):
    return run_of(report)[3] == FINISHED or stopped(report)


def opening(report):
    """The line that opens every message about a run. The page shows the same line."""
    now = run_of(report)[3]
    place = "It is finished." if now == FINISHED else f"{'Stopped' if stopped(report) else 'Now'} at step {now} of {len(STEPS)}, {STEPS[now - 1][1]}."
    return f"Run: {title_of(report)}. {place}"


def waits(report):
    """True when the run waits for Charlie: at step 3 or step 7, on hold inside another step, or with a decision on the table."""
    _name, summary, now_text, now, _marks, _steps = run_of(report)
    return not over(report) and (now in (3, 7) or now_text.endswith("waits for Charlie") or len(decisions(summary)) > 1)


def also_waiting(reports, name):
    """The names of the other runs that wait for Charlie."""
    return [run_of(report)[0] for report in reports if waits(report) and run_of(report)[0] != name]


def lasted(minutes):
    whole = max(0, round(minutes))
    return f"{whole // 60} h {whole % 60:02d} min" if whole >= 60 else f"{whole} min"


def clock_time(moment):
    return f"{moment:%b} {moment.day}, {moment:%H:%M}"


def status_part(log, now):
    """The status of a run: when it started, how long it has been running, the progress bar and the estimate. Finished: the first estimate next to the time it took."""
    if not log:
        return '<p class="quiet">This run is from before the runs kept a log of their times.</p>'
    run = script("run")
    start, last = run.when(log[0]), log[-1]
    ended, halted = last["step"] in run.OVER, last["step"] == "stopped"
    reached = log[:-1] if halted else log
    step = len(STEPS) + 1 if ended and not halted else int(reached[-1]["step"])
    parts = [row for row in run.this_visit(reached) if row.get("done")]
    inside = parts[-1]["done"] / parts[-1]["of"] if parts else 0
    filled = [1 if n < step else inside if n == step else 0 for n, *_rest in STEPS]
    bar = "".join(f'<i data-filled="{share:g}" style="--filled:{share:.0%}"></i>' for share in filled)
    said = "All ten steps are done" if ended and not halted else f"{step - 1} of {len(STEPS)} steps done" + (
        f"; in step {step}, {parts[-1]['done']} of {parts[-1]['of']} parts done, the last one: {html.escape(parts[-1]['what'])}" if parts else "")
    facts = [("Started", f'<time data-start="{start.isoformat()}"{" data-ended" if ended else ""}>{clock_time(start)}</time>')]
    known = next((row for row in log if row.get("left") is not None), None)
    if ended:
        work, waited = sum(run.minutes(log, "Claude").values()), sum(run.minutes(log, "Charlie").values())
        facts += [("Stopped" if halted else "Finished", clock_time(run.when(last))), ("Took", lasted((run.when(last) - start).total_seconds() / 60))]
        note = f"{lasted(work)} of Claude's work and {lasted(waited)} waiting for you."
        if known:
            before = sum(run.minutes(log[:log.index(known) + 1], "Claude").values())
            note = f"First estimate: {lasted(before + known['left'])} of work. It took {note}"
    else:
        facts.append(("Running for", f'<span class="running">{lasted((now - start).total_seconds() / 60)}</span>'))
        runs = f"{last.get('runs')} finished {'run' if last.get('runs') == 1 else 'runs'}"
        if last.get("left") is None:
            note = "No estimate yet: there is no finished run with a log of its times to base it on."
        elif last["turn"] == "Charlie":
            facts.append(("Expected", f"about {lasted(last['left'])} of work after your answer"))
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


def build(report, tested="", before=None):
    """The page with the view of one run."""
    return page([("run", report, view(report, tested, before))], "run")


def page(views, first):
    """The whole page: a switch with every run by name, the view of one run open and the others ready to be shown."""
    esc = html.escape
    def button(key, report):
        now = run_of(report)[3]
        state_now = "waits for you" if waits(report) else "finished" if now == FINISHED else f"{'stopped at ' if stopped(report) else ''}step {now} of {len(STEPS)}"
        return (f'<button type="button" data-to="{esc(key)}"{' aria-current="true"' if key == first else ""}{' class="waits"' if waits(report) else ""}>'
                f"{esc(title_of(report))}<small>{state_now}</small></button>")
    still = "".join(button(key, report) for key, report, _view in views if not over(report))
    past = [button(key, report) for key, report, _view in views if over(report)]
    switch = still + (f"<details{'' if still else ' open'}><summary>Past runs: {len(past)}</summary>{''.join(past)}</details>" if past else "")
    shown = "".join(f'<{"main" if key == first else "template"} data-run="{esc(key)}">\n{inner}\n</{"main" if key == first else "template"}>\n'
                    for key, _report, inner in sorted(views, key=lambda one: one[0] != first))
    return SHELL.replace("@@SWITCH@@", f'<nav aria-label="Runs">{switch}</nav>' if len(views) > 1 else "").replace("@@VIEWS@@", shown)


def view(report, tested="", before=None, status=""):
    """What the page shows of one run."""
    esc = html.escape
    name, summary, now_text, now, marks, steps = run_of(report)
    fresh = before is None or before.get("run") != name  # nothing to compare with, or a new run: nothing is carried over
    was = {} if fresh else before.get("steps", {})
    moved = []

    cards = []
    for n, step, lane, col, row in STEPS:
        kind, facts = steps[n]
        body = ""
        for label, items in facts:
            if label:
                body += f'<h4>{esc(label)}</h4>'
            body += "<ul>" + "".join(f"<li>{esc(item)}</li>" for item in items) + "</ul>"
        old = was.get(str(n), {"state": "todo", "lines": []})
        new = [] if fresh else [f"{label}: {item}" if label else item for label, items in facts for item in items
                                if (f"{label}: {item}" if label else item) not in old["lines"]]
        for line in new:
            item = line.split(": ", 1)[1] if re.match(r"Pass \d+: ", line) else line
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
            for back, _word, label in BACKS if back.startswith(f"{n}-"))
        cards.append(
            f'<article class="step {kind}{" changed" if changed else ""}" data-step="{n}" data-state="{kind}"{' data-changed="yes"' if changed else ""} style="grid-column:{col};grid-row:{row};order:{n}">'
            f'<header><span class="num">{n}</span><h3>{n}. {esc(step)}</h3>{'<span class="pill fresh">Updated</span>' if changed else ""}<span class="pill">{STATES[kind]}</span></header>'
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
    if now < 7:
        checker = ""
    elif read_by.startswith("Read again after the last fix"):
        checker = '<p class="quiet">A checker with a clean context read this again after the last fix.</p>'
    else:
        checker = '<p class="warn">No checker has read this since the last fix.</p>'
    went = "; ".join(f"{label} (taken {marks[back]})" for back, _word, label in BACKS if back in marks) or "None so far"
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
            .replace("@@GOAL@@", esc(field(summary, "Goal").strip('"')))
            .replace("@@NOW@@", esc(opening(report)))
            .replace("@@WENT@@", esc(went))
            .replace("@@CHANGES@@", esc(changes))
            .replace("@@DELIVERED@@", delivered_part(report, now, None if fresh else before.get("delivered", [])))
            .replace("@@PROMISES@@", f"<section>\n  <h2>The promises of this run</h2>\n  {drawn}\n</section>" if drawn and now <= 3 else "")
            .replace("@@PROMISED@@", f"<section>\n  <details><summary>The promises of this run ({count})</summary>\n  {drawn}\n  </details>\n</section>"
                     if drawn and now > 3 else "")
            .replace("@@NEEDS@@", needs)
            .replace("@@CHECKER@@", checker)
            .replace("@@TESTED@@", ('<p class="quiet">Step 6 has not happened yet, so these numbers may be from the run before.</p>' if now < 6 and entered(6, marks) == 1 and tested else "")
                     + tested_part(tested))
            .replace("@@CARDS@@", "\n".join(cards))
            .replace("@@TAKEN@@", esc(json.dumps(marks))))


SHELL = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>core: the runs</title>
<meta name="claude:search" content="Status page of the runs of a ten-step build loop, with a switch between the runs. Each run shows its start time, a progress bar, the expected end, and a two-lane flowchart with every step, what happened there, the ways back that were taken, and the step the run is at. A table lists the decisions that wait for the owner. Also called a run board or run status.">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans:wght@400;500;600&display=swap">
<style>
:root {
  /* layout: a summary strip, the decisions, then two lanes of step cards joined by drawn arrows */
  --ground: #f3f5f6; --card: #ffffff; --ink: #17242b; --quiet: #586a73; --line: #a9b7be;
  --done: #0f6b6b; --done-wash: #e2f1f0; --here: #9a5b00; --here-wash: #fff1d6; --accent: #b3261e;
  --display: "IBM Plex Mono", ui-monospace, Menlo, monospace; --body: "IBM Plex Sans", system-ui, sans-serif;
}
@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) {
  color-scheme: dark; --ground: #10181c; --card: #182329; --ink: #e6eef1; --quiet: #9fb1b9; --line: #51636c;
  --done: #6fd0c8; --done-wash: #15343a; --here: #ffc566; --here-wash: #3a2c10; --accent: #ff8a80; } }
:root[data-theme="dark"] {
  color-scheme: dark; --ground: #10181c; --card: #182329; --ink: #e6eef1; --quiet: #9fb1b9; --line: #51636c;
  --done: #6fd0c8; --done-wash: #15343a; --here: #ffc566; --here-wash: #3a2c10; --accent: #ff8a80; }
* { box-sizing: border-box; }
body { margin: 0; background: var(--ground); color: var(--ink); font: 15px/1.5 var(--body); }
main { max-width: 1040px; margin: 0 auto; padding: 28px 20px 48px; display: flex; flex-direction: column; gap: 28px; }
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
.lanes, #board { display: grid; grid-template-columns: 1fr 1fr; column-gap: 76px; padding-right: 70px; }
.lanes span { font: 500 13px var(--display); letter-spacing: .06em; text-transform: uppercase; color: var(--quiet); }
#board { position: relative; row-gap: 68px; padding-top: 12px; padding-bottom: 96px; }
#wires { position: absolute; inset: 0; pointer-events: none; overflow: visible; }
#wires path { fill: none; stroke: var(--line); stroke-width: 1.5; stroke-linejoin: round; }
#wires path.back { stroke-dasharray: 5 5; }
#wires path.taken { stroke: var(--accent); stroke-width: 2.2; }
#wires text { font: 12px var(--body); fill: var(--quiet); }
#wires text.taken { fill: var(--accent); font-weight: 600; }
#wires .head { fill: var(--line); } #wires .head.taken { fill: var(--accent); }
.step { align-self: start; background: var(--card); border: 1px solid var(--line); border-radius: 6px; padding: 12px 14px 12px; min-width: 0; }
.step header { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
.step h3 { font: 600 15px/1.3 var(--body); margin: 0; flex: 1 1 auto; }
.num { display: none; }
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
.flow { display: flex; align-items: flex-start; gap: 28px; margin-top: 14px; }
.box { position: relative; background: var(--card); border: 1px solid var(--line); border-top: 4px solid var(--line); border-radius: 6px; padding: 10px 12px; font-size: 14px; min-width: 0; overflow-wrap: anywhere; flex: 10 1 0; }
.box b { display: block; font: 500 12px var(--display); color: var(--quiet); margin-bottom: 4px; }
.box p { margin: 0; } .box ul { margin: 0; padding-left: 16px; } .box li + li { margin-top: 8px; } .box code { font: 13px var(--display); }
.box + .box::before { content: "→"; position: absolute; left: -22px; top: 8px; color: var(--quiet); font: 600 17px var(--body); }
.box.said { border-top-color: var(--ink); } .box.said p { font-weight: 600; }
.box.cases { border-top-color: var(--done); flex-grow: 18; } .box.made { flex-grow: 13; border-top-color: var(--done); background: var(--done-wash); }
.box.hole { border-top-color: var(--here); border-style: solid dashed dashed; }
.box.said p.plain { font-weight: 400; } .box b .mark { margin-left: 4px; }
.was { margin: 6px 0 0; color: var(--quiet); font-size: 13px; max-width: 80ch; }
.catch { display: block; color: var(--quiet); font-size: 13px; } .box .mark { display: inline-block; margin-top: 2px; }
.flow.new .box { box-shadow: 0 0 0 3px var(--here-wash); }
.ends { margin: 12px 0 0; padding: 0; list-style: none; max-width: 80ch; } .ends li + li { margin-top: 8px; }
.ends b { display: block; font: 500 12px var(--display); color: var(--quiet); }
.backs { position: absolute; width: 1px; height: 1px; margin: 0 !important; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }  /* the ways back as text, for a screen reader; the arrows show them to the eye */
.legend { display: flex; flex-wrap: wrap; gap: 8px 22px; margin: 0; padding: 0; list-style: none; font-size: 13px; color: var(--quiet); }
.legend i { display: inline-block; width: 26px; border-top: 2px solid var(--line); vertical-align: middle; margin-right: 6px; }
.legend i.back { border-top-style: dashed; } .legend i.taken { border-top-color: var(--accent); border-top-style: dashed; }
.chart { overflow-x: auto; }
.chart-inner { min-width: 600px; }
@media (max-width: 760px) {
  /* a narrow pane keeps both lanes and every arrow: tighter gaps, smaller type, a sideways scroll below the minimum */
  .lanes, #board { column-gap: 44px; padding-right: 60px; }
  .step { font-size: 13px; padding: 10px 10px; }
  .step h3 { font-size: 14px; }
  table { min-width: 540px; font-size: 14px; }
  .flow { flex-direction: column; align-items: stretch; gap: 26px; margin-top: 22px; }
  .box { flex: none; }
  .box + .box::before { content: "↓"; left: 50%; top: -27px; }
}
.versions { max-width: 1040px; margin: 0 auto; padding: 12px 20px 0; color: var(--quiet); }
nav { max-width: 1040px; margin: 0 auto; padding: 16px 20px 0; display: flex; flex-wrap: wrap; gap: 8px; align-items: flex-start; }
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
@@DELIVERED@@
@@PROMISES@@
<section>
  <h2>What needs Charlie</h2>
  @@NEEDS@@
</section>
@@PROMISED@@
<section>
  <h2>The loop in this run</h2>
  <div class="chart"><div class="chart-inner">
  <div class="lanes"><span>Charlie</span><span>Claude</span></div>
  <div id="board" data-taken="@@TAKEN@@">
@@CARDS@@
    <svg id="wires" role="img" aria-label="Arrows join the ten steps in order. Dashed arrows are the three ways back: from step 3 to step 2, from step 8 to step 4 and from step 8 to step 2. A way back that this run took is drawn heavier and in the accent colour."></svg>
  </div>
  </div></div>
  <ul class="legend">
    <li><i></i>next step</li>
    <li><i class="back"></i>a way back</li>
    <li><i class="taken"></i>a way back this run took</li>
  </ul>
</section>
<section>
  <h2>What is tested</h2>
  @@TESTED@@
</section>"""

SCRIPT = """let TAKEN, board, wires;
const NS = 'http://www.w3.org/2000/svg';
function box(n) {
  const e = board.querySelector('[data-step="' + n + '"]').getBoundingClientRect(), b = board.getBoundingClientRect();
  return { l: e.left - b.left, r: e.right - b.left, t: e.top - b.top, b: e.bottom - b.top, cx: (e.left + e.right) / 2 - b.left };
}
function add(tag, attrs, text) {
  const el = document.createElementNS(NS, tag);
  for (const k in attrs) el.setAttribute(k, attrs[k]);
  if (text) el.textContent = text;
  wires.appendChild(el);
}
function wire(points, opts) {
  opts = opts || {};
  const cls = (opts.back ? 'back' : '') + (opts.taken ? ' taken' : '');
  add('path', { d: 'M' + points.map(p => p[0].toFixed(1) + ' ' + p[1].toFixed(1)).join(' L'), class: cls });
  const a = points[points.length - 2], z = points[points.length - 1];
  const dx = Math.sign(z[0] - a[0]), dy = Math.sign(z[1] - a[1]), s = 6;
  const tip = [z[0], z[1]], base = [z[0] - dx * s * 1.6, z[1] - dy * s * 1.6];
  const p1 = [base[0] - dy * s, base[1] - dx * s], p2 = [base[0] + dy * s, base[1] + dx * s];
  add('polygon', { points: [tip, p1, p2].map(p => p.join(',')).join(' '), class: 'head' + (opts.taken ? ' taken' : '') });
  if (opts.label) add('text', { x: opts.at[0], y: opts.at[1], 'text-anchor': opts.anchor || 'middle', class: opts.taken ? 'taken' : '' }, opts.label);
}
function draw() {
  wires.replaceChildren();
  if (getComputedStyle(wires).display === 'none') return;
  const s = {}; for (let n = 1; n <= 10; n++) s[n] = box(n);
  const H = 24, low = Math.max(s[8].b, s[10].b), rail1 = s[2].r + 24, rail2 = s[2].r + 50;
  const said = (id, words) => words + (TAKEN[id] ? ' · taken ' + TAKEN[id] : '');
  wire([[s[1].r, s[1].t + H], [s[2].l, s[2].t + H]]);
  wire([[s[2].l + 84, s[2].b], [s[2].l + 84, s[3].t - 18], [s[3].r - 44, s[3].t - 18], [s[3].r - 44, s[3].t]]);
  wire([[s[3].l + 44, s[3].t], [s[3].l + 44, s[3].t - 40], [s[2].l + 40, s[3].t - 40], [s[2].l + 40, s[2].b]],
       { back: true, taken: TAKEN['3-2'], label: said('3-2', 'no: Claude rewrites'), at: [s[3].l + 56, s[3].t - 46], anchor: 'start' });
  wire([[s[3].r, s[3].t + H], [s[4].l, s[4].t + H]], { label: 'yes', at: [(s[3].r + s[4].l) / 2 - 3, s[3].t + H - 7] });
  wire([[s[4].cx, s[4].b], [s[4].cx, s[5].t]]);
  wire([[s[5].cx, s[5].b], [s[5].cx, s[6].t]]);
  wire([[s[6].l, s[6].t + H], [s[7].r, s[7].t + H]]);
  wire([[s[7].l + 60, s[7].b], [s[7].l + 60, s[8].t]], { label: 'not right', at: [s[7].l + 70, s[8].t - 26], anchor: 'start' });
  wire([[s[7].r - 44, s[7].b], [s[7].r - 44, s[9].t - 18], [s[9].cx, s[9].t - 18], [s[9].cx, s[9].t]],
       { label: 'right, with an answer on each cut', at: [s[7].r - 34, s[9].t - 24], anchor: 'start' });
  wire([[s[9].cx, s[9].b], [s[9].cx, s[10].t]]);
  wire([[s[8].r - 44, s[8].b], [s[8].r - 44, low + 30], [rail1, low + 30], [rail1, s[4].t + H], [s[4].r, s[4].t + H]],
       { back: true, taken: TAKEN['8-4'], label: said('8-4', 'a promise was broken: back to 4'), at: [(s[8].r + rail1) / 2, low + 24] });
  wire([[s[8].l + 60, s[8].b], [s[8].l + 60, low + 64], [rail2, low + 64], [rail2, s[2].t + H], [s[2].r, s[2].t + H]],
       { back: true, taken: TAKEN['8-2'], label: said('8-2', 'the want is new: back to 2'), at: [(s[8].l + rail2) / 2, low + 58] });
}
const resized = new ResizeObserver(draw), main = document.querySelector('main'), views = {};
document.querySelectorAll('[data-run]').forEach(e => { views[e.dataset.run] = e.innerHTML; });
function open(run) {
  main.innerHTML = views[run];
  main.dataset.run = run;
  document.querySelectorAll('nav button').forEach(b => b.dataset.to === run ? b.setAttribute('aria-current', 'true') : b.removeAttribute('aria-current'));
  board = document.getElementById('board');
  wires = document.getElementById('wires');
  TAKEN = JSON.parse(board.dataset.taken);
  resized.disconnect();
  resized.observe(board);
  draw();
  tick();
}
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
setInterval(tick, 20000);
if (document.fonts && document.fonts.ready) document.fonts.ready.then(draw);"""
SHELL = SHELL.replace("@@SCRIPT@@", SCRIPT)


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
            if path.name == "TEMPLATE.md":
                continue
            text = path.read_text(encoding="utf-8")
            if path.stem not in found or branch == f"run/{path.stem}":  # a run counts as it is in its own folder
                found[path.stem] = (path, text)
    return found


def write(source):
    """Build the one page of the repo from every run report, and remember what it showed of each run, to compare with at the next update."""
    source = Path(source).resolve()
    homes = folders(source.parent.parent)
    folder = next(iter(homes)) / "pages"
    folder.mkdir(exist_ok=True)
    memory = folder / "live.json"
    kept = json.loads(memory.read_text(encoding="utf-8")).get("runs", {}) if memory.exists() else {}
    runs, run, views, remembered = every_run(source, homes), script("run"), [], {}
    for key, (path, report) in runs.items():
        now, was = snapshot(report), kept.get(key, {})
        # the same content built again keeps its marks; new content is compared with what the page showed last
        before = was.get("before") if was.get("now") == now else was.get("now")
        remembered[key] = {"before": before, "now": now}
        ended, table = over(report), path.parent.parent / "TESTED.md"
        tested = table.read_text(encoding="utf-8") if table.exists() and (not ended or key == source.stem) else ""
        inner = view(report, tested, before or {"run": None}, status_part(run.read_log(run.log_of(path)), datetime.now().astimezone()))
        if ended and not tested:
            inner = inner.replace(tested_part(""), '<p class="quiet">This run is over. The tests as they stand now are in the view of the newest run.</p>')
        views.append((key, report, inner))
    def place(one):  # the runs that wait for Charlie, then the open ones, then the finished ones, the newest first
        key, report, _inner = one
        return (0 if waits(report) else 2 if over(report) else 1, key != source.stem)
    views = sorted(sorted(views, key=lambda one: one[0], reverse=True), key=place)
    target = folder / "live.html"
    versions = adoption().notes() if (source.parent.parent / ".git").exists() else []
    top = "".join(f'<p class="versions">{html.escape(line)}</p>\n' for line in versions)
    target.write_text(page(views, views[0][0]).replace("<body>\n", f"<body>\n{top}", 1), encoding="utf-8", newline="\n")
    memory.write_text(json.dumps({"runs": remembered}), encoding="utf-8")
    return target


def main():
    source = Path(sys.argv[1]).resolve()
    print(write(source))
    report = source.read_text(encoding="utf-8")
    print(opening(report))
    others = also_waiting([text for _path, text in every_run(source, folders(source.parent.parent)).values()], run_of(report)[0])
    print("Also waiting for Charlie: " + (", ".join(others) or "no other run"))


if __name__ == "__main__":
    main()
