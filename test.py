"""One simple check per approved promise. Run: python test.py

`python test.py merge` merges the run's branch into main, and only when every check passes on the commit that is merged.
"""
import contextlib
import importlib.util
import inspect
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True  # loading the repo's scripts must leave no cache files behind
ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1] != "merge" else Path(__file__).parent

FIELDS = ["Who", "What happened", "Evidence", "What changed", "Problems and fixes", "Still open"]
SUMMARY = ["Goal", "Result", "Files and lines", "Needs Charlie"]
QUOTE = re.compile(r'"[^"\n]{3,}"')


def read(name):
    path = ROOT / name
    return path.read_text(encoding="utf-8") if path.exists() else ""


def section(text, heading):
    """The text under one '## heading', up to the next '## '."""
    match = re.search(rf"^## {re.escape(heading)}\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    return match.group(1) if match else ""


def flowchart(text):
    match = re.search(r"```mermaid\n(.*?)```", text, re.S)
    return match.group(1) if match else ""


# ---- The principles file -------------------------------------------------

def p1(text):
    headings = [line for line in text.splitlines() if line.startswith("#")]
    top = [line for line in headings if line.startswith("# ")]
    if len(top) != 1:
        return f"expected one top heading, found {len(top)}"
    if "first principle" not in top[0].lower():
        return "the top heading does not name the first principle"
    extra = [line for line in headings if "guardrail" in line.lower() or "second principle" in line.lower()]
    return f"a heading belongs to another principle: {extra[0]}" if extra else None


def p2(text):
    chart = flowchart(text)
    if not chart:
        return "no flowchart block"
    for lane in ("subgraph CHARLIE", "subgraph CLAUDE"):
        if lane not in chart:
            return f"missing lane: {lane}"
    for n in range(1, 11):
        if f'"Step {n}: ' not in chart:
            return f"missing step {n} in the flowchart"
    for back in ("back to 4", "back to 2"):
        if back not in chart:
            return f"missing loop-back: {back}"
    for start, end in (("goal", "promises"), ("promises", "yes"), ("yes", "tests"), ("tests", "build"),
                       ("build", "evidence"), ("evidence", "real"), ("real", "cleanup"), ("real", "wrong"), ("cleanup", "ship")):
        if not re.search(rf"(?m)^\s*{start} --[^\n]*> {end}$", chart):
            return f"the flowchart has no arrow from {start} to {end}"
    return None


def p3(text):
    rows = {}
    for line in section(text, "The steps").splitlines():
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) == 4 and re.match(r"\d+\. ", cells[0]):
            rows[int(cells[0].split(".")[0])] = cells
    for n in range(1, 11):
        if n not in rows:
            return f"step {n} has no row"
        _, charlie, claude, holds = rows[n]
        if not (charlie or claude):
            return f"step {n} does not say who acts"
        if not holds:
            return f"step {n} does not say what must hold"
    return None


def p4(text):
    owns, work = section(text, "Who owns what"), section(text, "Who does the work")
    for word in ("| Promises | Charlie |", "| Tests | Claude |", "| Code | Claude |"):
        if word not in owns:
            return f"'Who owns what' has no row with the right owner for {word.strip('| ').split(' | ')[0]}"
    for word in ("| Builder |", "| Checker |"):
        if word not in work:
            return f"'Who does the work' has no row for {word.strip('| ')}"
    return None


def p5(text):
    body = re.sub(r"https?://\S+", "", text)
    body = re.sub(r"\b(?:10\. (?=Ship)|[1-9]\. )", "", body)  # a step label: "3. Yes"
    body = re.sub(r"\bsteps? (?:10|[1-9])(?:(?:, | and | to )(?:10|[1-9]))*", "", body, flags=re.I)  # "steps 4 to 6"
    body = re.sub(r"\bback to [1-9]\b", "", body)  # a loop-back to a step
    body = re.sub(r"(?m)^\| [1-9] \|", "|", body)  # the number of a row in an example table
    for line in body.splitlines():
        if re.search(r"\d", line):
            return f"a number that is not a step label: {line.strip()[:70]}"
    return None


def p6(_text):
    pointer = read("CLAUDE.md")
    if not pointer:
        return "CLAUDE.md is missing"
    return None if "PRINCIPLES.md" in pointer else "CLAUDE.md does not name PRINCIPLES.md"


# ---- The run report ------------------------------------------------------

def field(body, name):
    """The text after '**name:**' on its line, or '' when the field is missing or empty."""
    match = re.search(rf"\*\*{re.escape(name)}:\*\*[ \t]*(.*)", body)
    return match.group(1).strip() if match else ""


def parts(report):
    """The report's '## ' sections, in order, as (heading, body) pairs."""
    found = re.findall(r"^## ([^\n]+)\n(.*?)(?=^## |\Z)", report, re.M | re.S)
    return [(heading.strip(), body) for heading, body in found]


def step_bodies(report):
    """Step number -> section body, or a reason when the steps are not 1 to 10 in order."""
    steps = [(h, b) for h, b in parts(report) if h.startswith("Step ")]
    numbers = [int(m.group(1)) if (m := re.match(r"Step (\d+)\. ", h)) else 0 for h, _ in steps]
    for n in range(1, 11):
        if n not in numbers:
            return None, f"step {n} has no section"
    if numbers != list(range(1, 11)):
        return None, f"the step sections are out of order: {numbers}"
    return {n: body for n, (_, body) in zip(numbers, steps)}, None


def summary_reason(report):
    sections = parts(report)
    if not sections or sections[0][0] != "Summary":
        return "the report does not open with a Summary section"
    head = re.sub(r"<!--.*?-->", "", report.split("\n## ", 1)[0], flags=re.S)
    if [line for line in head.splitlines() if line.strip() and not line.startswith("# ")]:
        return "something other than the title comes before the Summary"
    for name in SUMMARY:
        if not field(sections[0][1], name):
            return f"the summary has no '{name}'"
    return None


def steps_reason(report):
    bodies, reason = step_bodies(report)
    if reason:
        return reason
    for n, body in bodies.items():
        happened = field(body, "What happened")
        if happened.lower().startswith("skipped") and "because" not in happened.lower():
            return f"step {n} was skipped and does not say why"
        if re.search(r"waiting(?! for \S)", happened, re.I):
            return f"step {n} has not happened and does not say what it is waiting for"
    if not field(bodies[9], "Proposed deletions"):
        return "step 9 does not list the proposed deletions"
    return None


def fields_reason(report):
    bodies, reason = step_bodies(report)
    if reason:
        return reason
    for n, body in bodies.items():
        for name in FIELDS:
            if not field(body, name):
                return f"step {n} has no '{name}'"
    return None


def promises_reason(report):
    bodies, reason = step_bodies(report)
    if reason:
        return reason
    rows = [[c.strip() for c in line.strip().strip("|").split("|")]
            for line in bodies[2].splitlines() if line.strip().startswith("|")]
    if not rows or rows[0][:4] != ["#", "Promise", "Script", "Checker"]:
        return "step 2 has no table with the columns #, Promise, Script, Checker"
    listed = rows[2:]
    if not listed:
        return "step 2 lists no promise"
    if any(len(row) < 4 for row in listed):
        return "step 2 has a promise row with a missing cell"
    for expected, row in enumerate(listed, start=1):
        if row[0] != str(expected):
            return f"step 2 promise rows are not numbered in order at row {expected}"
        if not (row[1] and row[2] and row[3]):
            return f"step 2 promise {expected} has no script result or no checker result"
    return None


def quotes_reason(report):
    sections = parts(report)
    goal = field(sections[0][1], "Goal") if sections else ""
    if not QUOTE.search(goal):
        return "the goal is not quoted in Charlie's words"
    bodies, reason = step_bodies(report)
    if reason:
        return reason
    if not QUOTE.search(bodies[3]):
        return "step 3 does not quote Charlie's yes"
    if not QUOTE.search(bodies[8]) and "no correction" not in bodies[8].lower():
        return "step 8 quotes no correction and does not say there was none"
    return None


def reports():
    folder = ROOT / "runs"
    return sorted(folder.glob("*.md")) if folder.exists() else []


def every_report(reason_for):
    """Run one report check over the template and every saved report."""
    found = reports()
    if not found:
        return "the runs folder has no template and no report"
    for path in found:
        reason = reason_for(path.read_text(encoding="utf-8"))
        if reason:
            return f"{path.name}: {reason}"
    return None


def r2(_text):
    return every_report(summary_reason)


def r3(text):
    if "Nothing is deleted before Charlie approves it" not in text:
        return "PRINCIPLES.md does not say that nothing is deleted before Charlie approves it"
    return every_report(steps_reason)


def r4(_text):
    for path in reports():
        if path.name != "TEMPLATE.md":
            left = re.search(r"<[^<>\n]+>", path.read_text(encoding="utf-8"))
            if left:
                return f"{path.name}: a field still holds a template placeholder: {left.group(0)[:40]}"
    return every_report(fields_reason)


def r5(_text):
    return every_report(promises_reason)


def r6(_text):
    return every_report(quotes_reason)


def r7(_text):
    saved = [p for p in reports() if p.name != "TEMPLATE.md"]
    if not saved:
        return "no run report is saved in the runs folder"
    template = read("runs/TEMPLATE.md")
    if not template:
        return "runs/TEMPLATE.md is missing"
    no_step = re.sub(r"^## Step 5\. .*?(?=^## )", "", template, flags=re.M | re.S)
    if not steps_reason(no_step):
        return "a report without step 5 was not caught"
    no_field = template.replace("**Evidence:**", "**Proof:**", 1)
    if not fields_reason(no_field):
        return "a report without an Evidence field was not caught"
    return None


# ---- The status printout -------------------------------------------------

def step_rows(text):
    rows = {}
    for line in section(text, "The steps").splitlines():
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) == 4 and re.match(r"\d+\. ", cells[0]):
            rows[int(cells[0].split(".")[0])] = cells
    return rows


def status(text):
    return section(text, "The status printout")


def text_chart(text):
    """The text flowchart in the section on the status printout."""
    for block in re.findall(r"```\n(.*?)```", status(text), re.S):
        if "CHARLIE" in block:
            return block
    return ""


def tables(about):
    """Every markdown table in a piece of text, as a list of rows of cells."""
    found, rows = [], []
    for line in about.splitlines() + [""]:
        if line.strip().startswith("|"):
            cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
            if not all(re.fullmatch(r":?-+:?", cell) for cell in cells):
                rows.append(cells)
        elif rows:
            found.append(rows)
            rows = []
    return found


def table_with(text, header):
    return next((rows for rows in tables(status(text)) if rows[0] == header), None)


DECISIONS = ["#", "Decision", "Claude recommends", "Why", "Reply"]
PICTURES = ["#", "When", "What must happen", "What must never happen", "Mark", "Old wording"]


def s1(text):
    if not status(text):
        return "PRINCIPLES.md has no section 'The status printout'"
    if "the message ends with a status printout" not in status(text):
        return "the section does not say that every stop ends with a status printout"
    if "status printout" not in read("CLAUDE.md"):
        return "CLAUDE.md does not tell a new session to end a stop with the status printout"
    return None


def s2(text):
    chart = text_chart(text)
    if not chart:
        return "the section has no text flowchart with a CHARLIE lane"
    if "CLAUDE" not in chart.splitlines()[0]:
        return "the text flowchart does not head both lanes, CHARLIE and CLAUDE"
    for n, cells in sorted(step_rows(text).items()):
        if cells[0] not in chart:
            return f"the text flowchart has no step '{cells[0]}' as the steps table names it"
    if len(step_rows(text)) != 10:
        return "the steps table does not have ten steps"
    if len(re.findall(r"\[\d+\. [^\]]+\]", chart)) != 1:
        return "the text flowchart does not mark exactly one current step in brackets"
    if "\u2714" not in chart:
        return "the text flowchart marks no finished step with a tick"
    if "back to 4" not in chart or chart.count("back to 2") < 2:
        return "the text flowchart does not show every way back: no at step 3, a broken promise, a new want"
    if not re.search(r"yes -\.[^\n]*\.-> promises", flowchart(text)):
        return "the flowchart of the loop has no way back from step 3 to step 2"
    html, reason = sample_page()
    if reason:
        return reason
    hidden = re.search(r"(\.lanes|#wires|#board)[^{}]*\{[^{}]*display:\s*none", html)
    if hidden or re.search(r"grid-template-columns:\s*1fr\s*[;}]", html):
        return "on a narrow screen the page drops the lanes and the arrows, so it is a list and not a flowchart"
    if "overflow-x: auto" not in html or not re.search(r"\.chart-inner\s*\{[^}]*min-width", html):
        return "the page does not keep the flowchart at a readable width with a sideways scroll"
    if len(re.findall(r"(?m)^\s*wire\(\[\[", html)) != len(re.findall(r"(?m)^\s*\w+ -[-.][^\n]*> \w+$", flowchart(text))):
        return "the page does not draw as many arrows as the flowchart of the loop has"
    return None


def s3(text):
    rows = table_with(text, DECISIONS)
    if not rows:
        return "the section has no table with the columns: " + ", ".join(DECISIONS)
    if len(rows) < 2:
        return "the table of decisions has no example row"
    for row in rows[1:]:
        if len(row) != len(DECISIONS) or not all(row):
            return "a row in the table of decisions has an empty or missing cell"
    if 'bare "yes"' not in status(text):
        return 'the section does not say what a bare "yes" covers'
    return None


def pictures_reason(report):
    """For a report that draws its promises: a filled picture for each promise, a known mark, and the old wording of a changed one."""
    part = dict(parts(report)).get("The promises of this run")
    if part is None:
        return None
    bodies, reason = step_bodies(report)
    if reason:
        return reason
    drawn = next((rows for rows in tables(part) if rows[0] == PICTURES), None)
    if drawn is None:
        return "the part 'The promises of this run' has no table of pictures"
    if any(cell.startswith("<") for row in drawn[1:] for cell in row):
        return None  # the template: a saved report may hold no placeholder
    if [row[0] for row in drawn[1:]] != [row[0] for row in (tables(bodies[2]) or [[]])[0][1:]]:
        return "the pictures of the promises do not match the promises of the run, one for each"
    for row in drawn[1:]:
        if len(row) != len(PICTURES) or not all(row):
            return "the picture of a promise has an empty or missing cell"
        if not re.fullmatch(r"New|Changed|Unchanged|Dropped", row[4]):
            return "the picture of a promise is not marked New, Changed, Unchanged or Dropped"
        if row[4] == "Changed" and not row[5].strip("- "):
            return "a changed promise does not show its old wording"
    return None


def s4(text):
    about = status(text).lower()
    for words in ("at step 3 each promise is drawn as a small flowchart", "when it applies, what must happen and what must never happen",
                  "new, changed, unchanged or dropped", "shows its old wording", "from step 3 on the page shows the promises of the run this way",
                  "each promise is a short list"):
        if words not in about:
            return f"the section does not say: {words}"
    if PICTURES not in [rows[0] for rows in tables(section(read("runs/TEMPLATE.md"), "The promises of this run"))]:
        return "the template has no part 'The promises of this run' with the table for the pictures"
    html, reason = sample_page()
    if reason:
        return reason
    top, needs = html.find("<h2>The promises of this run</h2>"), html.find("<h2>What needs Charlie</h2>")
    if top < 0 or top > needs:
        return "at step 3 the page does not draw the promises above the decisions"
    drawn = html[top:needs]
    order = [drawn.find(word) for word in ("when-one", "must-one", "never-one")]
    if -1 in order or order != sorted(order) or drawn.count('class="box') < 3 or "<table" in drawn:
        return "the page does not draw a promise as a flow: when it applies, what must happen, what must never happen"
    if "Changed" not in drawn or "old-one" not in drawn:
        return "the picture of a changed promise does not show its mark and its old wording"
    later = sample_page(now="Step 5. Build")[0]
    if "<summary>The promises of this run" not in later or later.index("<summary>The promises of this run") < later.index("<h2>What needs Charlie</h2>"):
        return "after step 3 the page does not keep the promises folded shut below the decisions"
    full = sample_report()[0]
    if pictures_reason(full) or not pictures_reason(full.replace("| Changed | old-one |", "| Changed | - |")):
        return "a report whose changed promise shows no old wording is not caught"
    return every_report(pictures_reason)


def load_script(name):
    """One of the repo's scripts, loaded from the folder under test."""
    path = ROOT / name
    if not path.exists():
        return None
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def load_page():
    return load_script("page.py")


BACK_ONCE = "the want is new: back to 2 (once)"


def sample_report(now="Step 3. Yes", checker="", went=BACK_ONCE):
    """The report of a made-up run: the template with facts at every step, and the number of steps that took them."""
    report = read("runs/TEMPLATE.md")
    report = re.sub(r"(?m)^- \*\*Now at:\*\* .*$", f"- **Now at:** {now}", report)
    report = re.sub(r"(?m)^- \*\*Checker:\*\* .*$", f"- **Checker:** {checker}", report)
    report = re.sub(r"(?m)^- \*\*Ways back taken:\*\* .*$", f"- **Ways back taken:** {went}", report)
    count = 0

    def fill(_match):
        nonlocal count
        count += 1
        if count == 2:
            return "- **In short:** Pass 1: fact-2-old | Pass 2: fact-2-new"
        if count == 8:
            return '- **In short:** Pass 1: "fact-8-a; said in one breath"; fact-8-b'
        return f"- **In short:** fact-{count}-a; fact-{count}-b"

    report = re.sub(r"(?m)^- \*\*In short:\*\* .*$", fill, report)
    report = re.sub(r"(?m)^\| 1 \| <the promise[^\n]*$", "| 1 | promise-one-as-approved | pass | met |", report)
    report = re.sub(r"(?m)^\| 1 \| <when the promise applies>[^\n]*$", "| 1 | when-one | must-one | never-one | Changed | old-one |", report)
    report = re.sub(r"(?m)^\| 1 \| <a new test case[^\n]*$", "| 1 | case-one | fault-one | pass |", report)
    report = re.sub(r"(?m)^\| 1 \| <promise of the run>[^\n]*$", "| 1 | promise-one-as-approved | built-one | hole-one |", report)
    for name, value in (("Totals", "totals-one"), ("For accepting", "for-one"), ("Against accepting", "against-one")):
        report = re.sub(rf"(?m)^- \*\*{name}:\*\* .*$", f"- **{name}:** {value}", report)
    return report, count


def sample_page(now="Step 3. Yes", checker="", tested="", went=BACK_ONCE):
    """The page of a made-up run: gone back to step 2 once and now waiting at step 3, unless told otherwise."""
    page = load_page()
    if page is None:
        return None, "page.py is missing"
    report, count = sample_report(now, checker, went)
    if count != 10:
        return None, f"the template has an 'In short' field in {count} of the ten steps"
    try:
        return (page.build(report, tested) if tested else page.build(report)), None
    except TypeError:
        return None, "page.py cannot show what is tested"


def card(html, n):
    match = re.search(rf'<article[^>]*data-step="{n}"[^>]*>.*?</article>', html, re.S)
    return match.group(0) if match else ""


def s_facts(text):
    if "what happened at that step in this run" not in status(text):
        return "the section does not say that each step shows what happened at that step in this run"
    html, reason = sample_page(now="Finished")  # every step is done, so every step shows what happened there
    if reason:
        return reason
    for n, cells in sorted(step_rows(text).items()):
        if cells[0] not in card(html, n):
            return f"the page has no step '{cells[0]}' as the steps table names it"
        wanted = ["fact-2-new"] if n == 2 else [f"fact-{n}-a", f"fact-{n}-b"]
        for fact in wanted:
            if fact not in card(html, n):
                return f"step {n} on the page does not show what the report says happened there"
    if "promise-one-as-approved" not in card(html, 2):
        return "step 2 on the page does not show the promises themselves"
    if 'data-state="current"' not in card(sample_page()[0], 3)[:300]:
        return "the page does not mark the step the report says the run is at"
    return None


def s_back(text):
    for words in ("it shows which way back was taken", "what each pass did", "open again is shown empty"):
        if words not in status(text):
            return f"the section does not say: {words}"
    html, reason = sample_page()  # this run went back to step 2 once and waits at step 3 again
    if reason:
        return reason
    for part in ("Pass 1", "fact-2-old", "Pass 2", "fact-2-new"):
        if part not in card(html, 2):
            return "a step that was done twice does not show what each pass did"
    for n in range(3, 11):
        if "fact-" in card(html, n):
            return f"step {n} is open again after the way back and still shows what an earlier pass did there"
    if "Open again" not in card(html, 4):
        return "a step that is open again does not say so"
    later, _reason = sample_page(now="Step 9. Clean-up")
    if "Pass 1" not in card(later, 8) or "said in one breath&quot;</li>" not in card(later, 8):
        return "a finished step loses its pass label, or a quote is cut at its semicolon"
    if "fact-" in card(later, 10):
        return "a step after the one the run is at still shows what an earlier pass did there"
    page = load_page()
    report = read("runs/TEMPLATE.md")
    for broken in (re.sub(r"(?m)^- \*\*Now at:\*\* .*$", "", report), report):
        try:
            page.build(broken)
            return "a report that does not say which step the run is at still builds a page"
        except ValueError:
            pass
    marks = {back: classes for classes, back in re.findall(r'<li class="([^"]*)" data-back="([^"]*)"', html)}
    if set(marks) != {"3-2", "8-4", "8-2"}:
        return "the page does not show all three ways back"
    if "taken" not in marks["8-2"] or "taken" in marks["8-4"] or "taken" in marks["3-2"]:
        return "the page does not mark the way back that was taken, and only that one"
    return None


def s_page(text):
    about = status(text)
    for words in ("one artifact page for the whole repo", "same link", "every time a run moves to another step or finishes a part of one", "text flowchart",
                  "switches between the runs by name", "opens on the run that waits for him"):
        if words not in about:
            return f"the section does not say: {words}"
    pointer = read("CLAUDE.md")
    if len(set(re.findall(r"https://claude\.ai/artifact/\w+", pointer))) != 1:
        return "CLAUDE.md does not hold the one link of the page"
    if "every time a run moves to another step or finishes a part of one" not in pointer:
        return "CLAUDE.md does not tell a session to update the page every time a run moves to another step or finishes a part of one"
    html, reason = sample_page()
    if reason:
        return reason
    if not html.startswith("<!DOCTYPE html>") or "<title>" not in html or 'name="claude:search"' not in html:
        return "page.py does not build a complete page"
    if "**Page:**" not in read("runs/TEMPLATE.md"):
        return "the template has no place for the link of the page"
    page = load_page()
    if not hasattr(page, "write"):
        return "page.py writes one page per run, not one page for the whole repo"
    with tempfile.TemporaryDirectory() as folder:
        (Path(folder) / "runs").mkdir()
        targets = set()
        for name in ("one-run.md", "another-run.md"):
            (Path(folder) / "runs" / name).write_text(sample_report()[0], encoding="utf-8")
            targets.add(page.write(Path(folder) / "runs" / name))
        if len(targets) != 1 or not targets.pop().exists():
            return "page.py writes one page per run, not one page for the whole repo"
    html = page_of({"waits": ("Step 3. Yes", "None"), "builds": ("Step 5. Build", "None"), "is-done": ("Finished", "None")}, source="builds")
    if [name for name in ("waits", "builds", "is-done") if not re.search(rf'<button[^>]*data-to="{name}"', html)]:
        return "the page has no switch that names every run"
    if [name for name in ("waits", "builds", "is-done") if not view(html, name)]:
        return "a run is named in the switch and has no view on the page"
    if not re.search(r'<main[^>]*data-run="waits"', html) or len(re.findall(r"<main\b", html)) != 1:
        return "the page does not open on the run that waits for Charlie"
    if not re.search(r'<main[^>]*data-run="builds"', page_of({"is-done": ("Finished", "None"), "builds": ("Step 5. Build", "None")}, source="is-done")):
        return "when no run waits for Charlie, the page opens on a finished run and not on the open one"
    stopped = re.sub(r"(?m)^- \*\*Result:\*\* .*$", "- **Result:** Stopped at step 7 on Charlie's word.", named_report("halted", "Step 7. Real run"))
    if page.waits(stopped) or "Stopped at step 7 of 10" not in page.opening(stopped):
        return "a run that was stopped is shown as a run that waits for Charlie"
    beside = page.page([("open", named_report("open", "Step 5. Build"), ""), ("halted", stopped, "")], "open")
    if "Past runs: 1" not in beside or beside.index('data-to="halted"') < beside.index("Past runs: 1"):
        return "a run that was stopped is listed with the open runs"
    return every_report(link_reason)


def link_reason(report):
    """A report that has a line for the page gives its link there."""
    line = re.search(r"(?m)^- \*\*Page:\*\*(.*)$", report)
    return "the line for the page holds no link" if line and "claude.ai/" not in line.group(1) and "<the link" not in line.group(1) else None


def named_report(name, now, went="None"):
    """The report of a made-up run in which every fact carries the name of the run."""
    report = sample_report(now=now, went=went)[0].replace("<name of the run>", name)
    for word in ("fact-", "promise-one", "case-one", "built-one", "when-one", "must-one"):
        report = report.replace(word, f"{name}-{word}")
    return report


def page_of(runs, source):
    """The page that page.py writes for a folder that holds these made-up runs: name -> (the step it is at, its ways back)."""
    with tempfile.TemporaryDirectory() as folder:
        (Path(folder) / "runs").mkdir()
        for name, (now, went) in runs.items():
            (Path(folder) / "runs" / f"{name}.md").write_text(named_report(name, now, went), encoding="utf-8")
        return load_page().write(Path(folder) / "runs" / f"{source}.md").read_text(encoding="utf-8")


def view(html, name):
    """What the page shows of one run."""
    found = re.search(rf'<(main|template)\b[^>]*data-run="{name}"[^>]*>(.*?)</\1>', html, re.S)
    return found.group(2) if found else ""


def s_new(text):
    if "what is new since the update before" not in status(text):
        return "the section does not say that each update of the page marks what is new since the update before"
    page = load_page()
    if page is None or not hasattr(page, "snapshot"):
        return "page.py cannot tell what changed since the update before"
    old = sample_report(now="Step 5. Build", went="None")[0]
    new = old.replace("fact-4-b", "fact-4-new").replace("- **Now at:** Step 5. Build", "- **Now at:** Step 6. Evidence")
    html = page.build(new, "", page.snapshot(old))
    if '<li class="new">fact-4-new</li>' not in card(html, 4) or '<li class="new">fact-4-a' in card(html, 4):
        return "the page does not highlight the line that is new, and only that line"
    for n, moved in ((1, False), (4, True), (5, True), (6, True)):
        if ('data-changed="yes"' in card(html, n)[:300]) != moved:
            return f"the page highlights the wrong steps as changed: step {n}"
    line = re.search(r'<p class="changes">(.*?)</p>', html, re.S)
    if not line or "4. Tests fail first" not in line.group(1) or "1. Goal" in line.group(1):
        return "the line at the top of the page does not say what changed"
    same = page.build(new, "", page.snapshot(new))
    if 'class="new"' in same or 'data-changed="yes"' in same:
        return "a page on which nothing changed still highlights something"
    for path in reports():
        if path.name != "TEMPLATE.md":
            try:
                page.build(path.read_text(encoding="utf-8"))
            except ValueError as stop:
                return f"the page of {path.name} cannot be built: {stop}"
    plain = re.sub(r"(?m)^- \*\*In short:\*\* .*\n", "", sample_report(now="Finished", went="None")[0])
    plain = re.sub(r"(?s)(## Step 4\..*?- \*\*What happened:\*\*)[^\n]*", r"\1 Skipped, on Charlie's word.", plain, count=1)
    plain = re.sub(r"(?s)(## Step 10\..*?)(- \*\*What happened:\*\*)", r"\1- **In short:** Skipped: there was no ship step\n\2", plain, count=1)
    if 'data-state="done"' not in card(page.build(plain), 1)[:300] or 'data-state="skipped"' not in card(page.build(plain), 4)[:300]:
        return "the page of an older report, which has no short lines, shows a step that happened as skipped"
    waits = re.sub(r"(?s)(## Step 9\..*?- \*\*What happened:\*\*)[^\n]*", r"\1 Waiting for the verdict.", plain, count=1).replace("- **Now at:** Finished", "- **Now at:** Step 6. Evidence")
    waits = waits.replace("- **Ways back taken:** None", f"- **Ways back taken:** {BACK_ONCE}")
    if 'data-state="todo"' not in card(page.build(waits), 9)[:300]:
        return "the page of an older report shows a step that never happened as open again"
    early = "numbers may be from the run before"
    again = sample_report(now="Step 4. Tests fail first", went="a promise was broken: back to 4 (once)")[0]
    if early not in page.build(old, health()) or early in page.build(new, health()) or early in page.build(again, health()):
        return "before step 6 the page does not say that the numbers on the tests may be from the run before"
    less = re.search(r'<p class="changes">(.*?)</p>', page.build(new.replace("; fact-4-new", ""), "", page.snapshot(new)), re.S)
    if not less or "4. Tests fail first" not in less.group(1) or "removed" not in less.group(1):
        return "the line at the top does not say that a line was removed"
    with tempfile.TemporaryDirectory() as folder:
        source = Path(folder) / "runs" / "a-run.md"
        source.parent.mkdir()
        source.write_text(old, encoding="utf-8")
        page.write(source)
        source.write_text(new, encoding="utf-8")
        page.write(source)
        if '<li class="new">fact-4-new</li>' not in page.write(source).read_text(encoding="utf-8"):
            return "building the page twice before it is sent loses the highlight"
    return None


def s_fresh(text):
    for words in ("Each run has its own view", "nothing is carried over from another run"):
        if words not in status(text):
            return f"the section does not say: {words}"
    page = load_page()
    if page is None or not hasattr(page, "snapshot"):
        return "page.py cannot tell a new run from the run before"
    old = sample_report(now="Finished")[0].replace("<name of the run>", "an-older-run").replace("fact-", "older-fact-").replace("promise-one", "older-promise")
    new = re.sub(r"(?m)^- \*\*Now at:\*\* .*$", "- **Now at:** Step 1. Goal", read("runs/TEMPLATE.md")).replace("<name of the run>", "a-new-run")
    html = page.build(new, "", page.snapshot(old))
    if "older-" in html or "an-older-run" in html:
        return "the page of a new run still shows something from the run before"
    if "taken once" in html:
        return "a new run whose line of ways back is not filled in shows a way back as taken"
    if "<ul><li" in card(html, 1):
        return "the step a new run is at shows the placeholder of the template"
    for n in range(2, 11):
        if 'data-state="todo"' not in card(html, n)[:300] or "<ul><li" in card(html, n) or "<ol" in card(html, n):
            return f"step {n} has not happened in the new run and is not shown empty"
    line = re.search(r'<p class="changes">(.*?)</p>', html, re.S)
    if not line or "new run" not in line.group(1):
        return "the page does not say that a new run started"
    if "A new run" in page.build(sample_report(now="Finished")[0], "", {"run": None}):
        return "a finished run that the page shows for the first time is called a new run"
    ahead = page.build(sample_report(now="Step 5. Build", went="None so far")[0], "")
    if "fact-9" in ahead or 'data-state="todo"' not in card(ahead, 9)[:300]:
        return "a step that has not happened shows facts, in a run that took no way back"
    both = page_of({"red": ("Step 7. Real run", "None"), "blue": ("Step 5. Build", "None")}, source="blue")
    if "blue-fact-" in view(both, "red") or "red-" in view(both, "blue") or "red-built-one" not in view(both, "red") or "blue-fact-4" not in view(both, "blue"):
        return "the view of one run shows something of another run, or misses something of its own"
    with tempfile.TemporaryDirectory() as folder:  # a new run beside an older one, through the script that writes the page
        first, second = Path(folder) / "runs" / "older.md", Path(folder) / "runs" / "newer.md"
        first.parent.mkdir()
        first.write_text(named_report("older", "Step 5. Build"), encoding="utf-8")
        page.write(first)
        second.write_text(new.replace("a-new-run", "newer"), encoding="utf-8")
        shown = page.write(second).read_text(encoding="utf-8")
        moved = named_report("older", "Step 5. Build").replace("older-fact-4-b", "older-fact-4-new")
        first.write_text(moved, encoding="utf-8")
        later = page.write(first).read_text(encoding="utf-8")
    if "older-" in view(shown, "newer") or 'data-state="todo"' not in card(view(shown, "newer"), 4)[:300]:
        return "the script that writes the page carries something of an older run into the view of a new one"
    if 'class="new">older-fact-4-new' not in view(later, "older") or 'class="new"' in view(later, "newer"):
        return "a change in one run is not marked in its own view, or is marked in the view of another"
    return None


CASES = ["Promise", "New test case", "It would catch", "Result"]
BUILT = ["#", "Promise", "What was built", "Not covered"]


def delivered_reason(report):
    """For a report that has the part and has reached step 7: the new test cases and what was built for each promise of the run, the totals and the reasons."""
    sections = parts(report)
    part = dict(sections).get("What was delivered")
    now = field(sections[0][1], "Now at") if sections else ""
    if part is None or not (re.search(r"step (10|[7-9])\b", now, re.I) or now.lower().startswith("finished")):
        return None
    rows = next((rows for rows in tables(part) if rows[0] == BUILT), None)
    cases = next((rows for rows in tables(part) if rows[0] == CASES), None)
    bodies, reason = step_bodies(report)
    if reason:
        return reason
    promised = [row for row in (tables(bodies[2]) or [[]])[0][1:]]
    if not rows or len(rows) - 1 != len(promised):
        return "the part 'What was delivered' does not have one row for each promise of the run"
    for number, row in enumerate(rows[1:], start=1):
        if len(row) != len(BUILT) or not all(row):
            return "a row of 'What was delivered' has an empty or missing cell"
        if row[0] != str(number):
            return "the rows of 'What was delivered' are not numbered like the promises of the run"
    if not cases or any(len(row) != len(CASES) or not all(row) for row in cases[1:]):
        return "a new test case in 'What was delivered' has an empty or missing cell"
    if any(not row[3].lower().startswith("pass") for row in cases[1:]):
        return "a new test case in 'What was delivered' did not pass"
    if {row[0] for row in cases[1:]} != {row[0] for row in rows[1:]}:
        return "the part 'What was delivered' does not name the new test cases of each promise of the run"
    for name in ("Totals", "For accepting", "Against accepting"):
        if not field(part, name):
            return f"the part 'What was delivered' does not give: {name}"
    return None


def s_delivered(text):
    for words in ('"What was delivered"', "above the table of decisions", "the new test cases come first", "small flowchart", "never a wide table",
                  "what each would catch", "for and against accepting"):
        if words not in status(text):
            return f"the section does not say: {words}"
    if "What was delivered" not in read("CLAUDE.md"):
        return "CLAUDE.md does not tell a session to say what was delivered at step 7"
    part = section(read("runs/TEMPLATE.md"), "What was delivered")
    heads = [rows[0] for rows in tables(part)]
    if heads != [CASES, BUILT] or not all(f"**{name}:**" in part for name in ("Totals", "For accepting", "Against accepting")):
        return "the template has no part 'What was delivered' with the new test cases first, then what was built, the totals and the reasons"
    html, reason = sample_page(now="Step 7. Real run")
    if reason:
        return reason
    for shown in ("case-one", "fault-one", "built-one", "hole-one", "totals-one", "for-one", "against-one"):
        if shown not in html:
            return f"at step 7 the page does not show this from what was delivered: {shown}"
    page, failed = load_page(), sample_report(now="Step 7. Real run")[0].replace("| fault-one | pass |", "| fault-one | fail |")
    if '<span class="mark bad">fail</span>' not in page.build(failed) or '<span class="mark">pass</span>' not in html:
        return "the page shows a test case that failed with the same mark as one that passed"
    if "<h2>What was delivered</h2>" not in html or html.index("<h2>What was delivered</h2>") > html.index("<h2>What needs Charlie</h2>"):
        return "the page does not put what was delivered above the decisions"
    drawn = html[html.index("<h2>What was delivered</h2>"):html.index("<h2>What needs Charlie</h2>")]
    order = [drawn.find(word) for word in ("promise-one-as-approved", "case-one", "built-one", "hole-one")]
    if -1 in order or order != sorted(order):
        return "the page does not draw a promise as a flow: the promise, its new test cases first, what was built, what is not covered"
    if drawn.count('class="box') < 4 or "<table" in drawn:
        return "the page shows what was delivered as a wide table, not as a small flowchart for each promise"
    if "built-one" in sample_page()[0]:
        return "the page shows what was delivered before the run has reached step 7"
    full = sample_report(now="Step 7. Real run")[0]
    if delivered_reason(full) or not delivered_reason(re.sub(r"(?m)^\| 1 \| promise-one-as-approved \| built-one[^\n]*\n", "", full)):
        return "a report at step 7 that leaves a promise out of what was delivered is not caught"
    if not delivered_reason(re.sub(r"(?m)^\| 1 \| case-one[^\n]*\n", "", full)):
        return "a report at step 7 that names no new test case for a promise is not caught"
    return every_report(delivered_reason)


def s6(text):
    about = status(text)
    if "setting" not in about or "guardrails" not in about:
        return "the section does not say the limit on decisions is a setting kept with the guardrails"
    limit = re.search(r"at most (\d+) decisions", read("CLAUDE.md"))
    if not limit:
        return "CLAUDE.md does not hold the limit on decisions at one stop"
    rows = table_with(text, DECISIONS) or [[]]
    if len(rows) - 1 > int(limit.group(1)):
        return f"the example table has {len(rows) - 1} decisions, over the limit of {limit.group(1)}"
    return None


def s7(text):
    about = section(text, "The run report")
    if "saved" not in about or "Charlie is never asked to read it" not in about:
        return "PRINCIPLES.md does not say the run report is saved and that Charlie is never asked to read it"
    if 'real["Step 7: Read the run report' in flowchart(text):
        return "the flowchart still has Charlie reading the run report at step 7"
    if "run report" in step_rows(text).get(7, ["", "", "", ""])[1]:
        return "the steps table still has Charlie reading the run report at step 7"
    return None


def s8(text):
    about = status(text)
    if "round number" not in about or "named by its goal" not in about:
        return "the section does not say: no round number, a run is named by its goal"
    for block in re.findall(r"```\n(.*?)```", about, re.S):
        if re.search(r"(?mi)^round\b", block):
            return "an example printout still has a ROUND line"
    for name in ("PRINCIPLES.md", "CLAUDE.md", "runs/TEMPLATE.md"):
        if re.search(r"(?i)\bround \d", read(name)):
            return f"{name} still numbers a round"
    return None


# ---- What is tested ------------------------------------------------------

TESTED = ["Group", "#", "Promise", "Check", "Last result", "Breaks caught", "Shown to fail by", "Missed", "Open gaps"]
GAPS = ["#", "Gap", "Promise", "Kind", "Found by", "Charlie accepted", "State"]
KINDS = ("Fault", "Weak check", "Rests on Claude")
MADE_UP = """- **Promises with a check:** 7 of 9
- **Breaks caught:** 11 of 15
- **Open gaps:** 4

| Group | # | Promise | Check | Last result | Breaks caught | Shown to fail by | Missed | Open gaps |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| made-up-group | 1 | made-up-promise | m1 | pass | 1 of 2 | made-up-break | made-up-miss | made-up-gap |

## Checks to cut or merge

- made-up-cut
"""


def about_tests(_text):
    return section(read("TESTS.md"), "What is tested")  # the section moved out of PRINCIPLES.md with the second principle


def table_in(name, header):
    return next((rows for rows in tables(read(name)) if rows[0] == header), None)


def w1(text):
    if "every promise with the checks that prove it" not in about_tests(text):
        return "PRINCIPLES.md does not say that one table shows every promise with the checks that prove it"
    rows = table_in("TESTED.md", TESTED)
    if not rows:
        return "TESTED.md has no table with the columns: " + ", ".join(TESTED)
    listed = {(row[0], row[2]): row for row in rows[1:] if len(row) == len(TESTED)}
    for title, checks in GROUPS:
        for promise, _check in checks:
            row = listed.get((title, promise))
            if not row:
                return f"TESTED.md has no row for the promise: {promise[:60]}"
            if row[4] not in ("pass", "fail", "no check"):
                return f"TESTED.md does not give the last result of: {promise[:60]}"
            if not row[6]:
                return f"TESTED.md does not say how the check was shown able to fail for: {promise[:60]}"
    return None


def w2(text):
    if "one break at a time" not in about_tests(text):
        return "PRINCIPLES.md does not say that a script breaks each promise, one break at a time"
    script = load_script("breaks.py")
    if script is None:
        return "breaks.py is missing"
    aimed = {name for name, _what, _edit in script.BREAKS}
    for _title, checks in GROUPS:
        for promise, check in checks:
            if check and check.__name__ not in aimed:
                return f"no break is aimed at the promise: {promise[:60]}"
    rows = table_in("TESTED.md", TESTED) or []
    if len(rows) < 2 or not re.search(r"\*\*Breaks caught:\*\* \d+ of \d+", read("TESTED.md")):
        return "TESTED.md does not say how many of the breaks the checks caught"
    for row in rows[1:]:
        if not re.fullmatch(r"\d+ of [1-9]\d*", row[5]):
            return f"TESTED.md does not count the breaks caught for: {row[2][:60]}"
    return None


def w3(text):
    about = about_tests(text)
    if "one list of gaps" not in about or "left only in a run report" not in about:
        return "PRINCIPLES.md does not say that every gap goes on one list and none is left only in a run report"
    for words in ("a fault that is not fixed", "a check that is too weak", "something no script can see"):
        if words not in about:
            return f"TESTS.md does not name this kind of gap: {words}"
    rows = table_in("GAPS.md", GAPS)
    if not rows or len(rows) < 2:
        return "GAPS.md has no table with the columns: " + ", ".join(GAPS)
    if [row[0] for row in rows[1:]] != [str(number) for number in range(1, len(rows))]:
        return "the gaps are not numbered 1, 2, 3 and so on: a row is missing or stands twice"
    real = {f"{title}, {number}" for title, checks in GROUPS for number, _line in enumerate(checks, start=1)} | {"All"}
    for row in rows[1:]:
        if len(row) != len(GAPS) or not all(row):
            return "a gap has an empty or missing cell"
        if row[3] not in KINDS:
            return f"gap {row[0]} has no kind: {', '.join(KINDS)}"
        if row[2] not in real:
            return f"gap {row[0]} names no promise of the test command and does not say All"
        if not re.match(r"(Claude|Checker|Charlie|Break script)\b", row[4]):
            return f"gap {row[0]} does not say who found it"
        if not re.fullmatch(r"Not asked|Accepted|Refused|Asked in \S+", row[5]):
            return f"gap {row[0]} does not say whether Charlie accepted it"
        if not re.match(r"(Open|Closed)\b", row[6]):
            return f"gap {row[0]} is neither open nor closed"
    for path in reports():
        if path.name == "TEMPLATE.md":
            continue
        bodies, _reason = step_bodies(path.read_text(encoding="utf-8"))
        if bodies and "hole" in bodies[6].lower() and not any(path.stem in row[4] for row in rows[1:]):
            return f"{path.name}: its step 6 names holes in the checks, and GAPS.md has no gap from that run"
    return None


def w4(text):
    if "once more after the last fix" not in about_tests(text) or "once more after the last fix" not in step_rows(text).get(6, [""] * 4)[3]:
        return "PRINCIPLES.md does not have the checker read once more after the last fix, in the steps table and in the section"
    if "**Checker:**" not in read("runs/TEMPLATE.md"):
        return "the template has no place to say when the checker read the result"
    warning = "No checker has read this since the last fix"
    late, reason = sample_page(now="Step 7. Real run", checker="Read once, not since the last fix")
    if reason:
        return reason
    if warning not in late:
        return "the page does not say that the second reading by the checker did not happen"
    read_twice, _reason = sample_page(now="Step 7. Real run", checker="Read again after the last fix")
    if warning in read_twice:
        return "the page says no checker re-read the result when one did"
    return None


def w5(text):
    about = about_tests(text)
    for words in ('"What is tested"', "three numbers", "fills in at every stop", "judges it at step 7"):
        if words not in about:
            return f"PRINCIPLES.md does not say: {words}"
    html, reason = sample_page(tested=MADE_UP)
    if reason:
        return reason
    for part in ("What is tested", "7 of 9", "11 of 15", "made-up-promise", "made-up-break", "made-up-miss", "made-up-gap"):
        if part not in html:
            return f"the page does not show this from the table of what is tested: {part}"
    empty, _reason = sample_page()
    if "Not measured yet" not in empty:
        return "a page built without the table does not say that nothing is measured yet"
    if "breaks.py" not in read("CLAUDE.md"):
        return "CLAUDE.md does not tell a new session to run breaks.py before a stop"
    return None


def w6(text):
    about = about_tests(text)
    for words in ("catches no break", "catches only what another check catches", "merge", "as many breaks are caught as before"):
        if words not in about:
            return f"PRINCIPLES.md does not say: {words}"
    if "## Checks to cut or merge" not in read("TESTED.md"):
        return "TESTED.md does not list the checks to cut or merge"
    if "**Breaks caught:**" not in section(read("runs/TEMPLATE.md"), "Step 9. Clean-up"):
        return "the template's clean-up step has no place for the breaks caught before and after"
    script = load_script("breaks.py")
    if script is None:
        return "breaks.py is missing"
    if script.cuts({"a": {1, 2}, "b": {1}, "c": set()}) != (["c"], [("b", "a")]):
        return "breaks.py does not find a check that catches no break, or one that catches only what another catches"
    made_up, _reason = sample_page(tested=MADE_UP)
    if "made-up-cut" not in (made_up or ""):
        return "the page does not show the checks to cut or merge"
    return None


# ---- The tests -----------------------------------------------------------

MUST = "The promises that must never break"
HEALTH = """- **Promises with a check:** 7 of 9
- **Breaks caught:** 11 of 15
- **Open gaps:** 4
- **Tests grew:** @@GREW@@ lines, to 900
- **What they test grew:** 40 lines, to 700

| Group | # | Promise | Check | Last result | Breaks caught | Shown to fail by | Missed | Open gaps |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| made-up-group | 1 | made-up-promise | m1 | pass | 2 of 2 | made-up-break | None | None |

## Must never break

- made-up-safe: covered
@@MUST@@

## Older checks changed in this run

- @@OLDER@@

## Checks to cut or merge

- None
"""


def tests_file():
    return read("TESTS.md")


def marked():
    """The promises Charlie marked as must never break, as TESTS.md lists them."""
    return [line[2:].strip() for line in section(tests_file(), MUST).splitlines() if line.startswith("- ")]


def all_promises():
    return [promise for _title, checks in GROUPS for promise, _check in checks]


def t1(_text):
    rules = tests_file()
    top = [line for line in rules.splitlines() if line.startswith("# ")]
    if len(top) != 1 or "second principle" not in top[0].lower():
        return "TESTS.md is missing, or its one top heading does not name the second principle"
    if "Charlie marks which promises must never break" not in section(rules, MUST) or "ordinary" not in section(rules, MUST):
        return "TESTS.md does not say that Charlie marks which promises must never break and that the others are ordinary"
    for line in marked():
        if line not in all_promises():
            return f"TESTS.md marks a line that is not a promise, word for word: {line[:60]}"
    if "TESTS.md" not in read("CLAUDE.md"):
        return "CLAUDE.md does not tell a new session to read TESTS.md"
    return None


def asked_sample(kind="Fault", asked="Asked in r", decision="Accept gap 7?", why="It is small", reply='"accept" or "fix"'):
    """What asked_reason says about one made-up gap and the one decision of a made-up run that waits at step 7."""
    report = (f"# Run report: r\n\n## Summary\n\n- **Now at:** Step 7. Real run\n- **Needs Charlie:** gap 7\n\n| # | Decision | Claude recommends | Why | Reply |\n"
              f"| --- | --- | --- | --- | --- |\n| 1 | {decision} | Accept | {why} | {reply} |\n\n## Step 1. Goal\n")
    return asked_reason([["7", "x", "All", kind, "Claude", asked, "Open"]], {"r": report})


def t2(_text):
    for words, numbers in (("accept gap 35 and 4 smaller ones", ["35"]), ("Gaps 35, 39 or 55", ["35", "39", "55"]), ("gaps 7, 8 and 9 stay", ["7", "8", "9"]),
                           ("gaps 35-37", ["35", "36", "37"]),
                           ("gaps 5 to 7", ["5", "6", "7"]), ("gaps 5\u20137", ["5", "6", "7"]), ("gaps 35 and 4 smaller ones", ["35"]), ("gaps 101 and 2 faults on the page", ["101"])):
        if gaps_named(words) != numbers:
            return f"the check on who is asked misreads the gaps in: {words}"
    if asked_sample() or asked_sample(kind="Weak check", asked="Not asked", decision="Is the build right?", why="gap 7 stays open"):
        return "the check on who is asked refuses a fault that was put to Charlie, or a reason that names a weak check"
    if not all((asked_sample(asked="Not asked"), asked_sample(reply='"yes"'), asked_sample(decision="Is the build right?"),
                asked_sample(kind="Weak check", asked="Not asked", decision="Gap 7: accept?"), asked_sample(kind="Rests on Claude"))):
        return "the check on who is asked lets through a fault with no decision on it, or a decision about a gap that is no fault"
    about = section(tests_file(), MUST)
    if "every break caught and no open gap" not in about or "is not asked about them" not in about:
        return "TESTS.md does not say what holds for a must-never-break promise and that Charlie is not asked about the gaps of the others"
    if 'the replies "fix" and "accept"' not in about:
        return "TESTS.md does not say that a fault that is not fixed is fixed before the stop or is a row with the replies fix and accept"
    rows = {row[2]: row for row in (table_in("TESTED.md", TESTED) or [])[1:] if len(row) == len(TESTED)}
    names = {promise: check.__name__ for _title, checks in GROUPS for promise, check in checks if check}
    aimed = [name for name, _what, _edit in load_script("breaks.py").BREAKS] if marked() else []
    for promise in marked():
        row = rows.get(promise)
        if not row:
            return f"TESTED.md has no row for the must-never-break promise: {promise[:60]}"
        some, _of, every = row[5].partition(" of ")
        if row[4] != "pass" or some != every or every == "0" or row[7] != "None":
            return f"a must-never-break promise does not have every break caught: {promise[:60]}"
        if every != str(aimed.count(names[promise])) or int(every) < 2:
            return f"a must-never-break promise has fewer than two breaks, or the table is older than its breaks: {promise[:60]}"
        if row[8] != "None":
            return f"a must-never-break promise has an open gap: {promise[:60]}"
        named = next(f"{title}, {number}" for title, checks in GROUPS for number, (line, _c) in enumerate(checks, start=1) if line == promise)
        if any(len(gap) == len(GAPS) and gap[2] == named and gap[6].startswith("Open") for gap in (table_in("GAPS.md", GAPS) or [])[1:]):
            return f"a must-never-break promise has an open gap on the list of gaps: {promise[:60]}"
    saved = {path.stem: path.read_text(encoding="utf-8") for path in reports() if path.name != "TEMPLATE.md"}
    return asked_reason((table_in("GAPS.md", GAPS) or [])[1:], saved)


def gaps_named(words):
    """The numbers of the gaps a piece of text names, as in: gap 7, gaps 7, 8 and 9, or gaps 7-9."""
    found = re.findall(r"\bgap #?(\d+)", words, re.I)
    counted = r"\d+\b(?! (?:more|others?|older|small|smaller|faults?|gaps?|checks?|rows?)\b)"  # "and 4 smaller ones" is a count and not the name of gap 4
    for run in re.findall(rf"\bgaps #?({counted}(?:(?:, and |, or |, | and | or | to |-|\u2013){counted})*)", words, re.I):
        for first, last in re.findall(r"(\d+)(?:(?:-|\u2013| to )(\d+))?", run):
            found += [str(number) for number in range(int(first), int(last or first) + 1)]
    return found


def asked_reason(rows, saved):
    """Why the list of gaps breaks the rule on who is asked: an open fault nobody put to Charlie, or a decision about another kind."""
    rows = [row for row in rows if len(row) == len(GAPS)]
    summaries = {name: (parts(report) or [("", "")])[0][1] for name, report in saved.items()}
    for row in rows:
        if not row[6].startswith("Open"):
            continue
        if row[3] != "Fault":
            if row[5].startswith("Asked in "):
                return f"gap {row[0]} is no fault that is not fixed, and it says Charlie was asked about it"
            continue
        if row[5] == "Not asked":
            return f"gap {row[0]} is a fault that is not fixed, and it was neither fixed nor put to Charlie"
        if row[5].startswith("Asked in "):
            summary = summaries.get(row[5][len("Asked in "):], "")
            if row[0] not in gaps_named(summary):
                return f"gap {row[0]} says Charlie was asked in a run whose report does not name it in its summary"
            asked = [cells for table in tables(summary) for cells in table[1:] if row[0] in gaps_named(" ".join(cells))]
            if re.search(r"step (10|[7-9])\b|finished", field(summary, "Now at"), re.I) and not any('"fix' in cells[-1] and '"accept' in cells[-1] for cells in asked):
                return f"gap {row[0]} says Charlie was asked in a run that has no decision on it with the replies fix and accept"
    kind = {row[0]: row[3] for row in rows}
    for name, summary in summaries.items():
        for cells in [cells for table in tables(summary) for cells in table[1:]]:
            for number in gaps_named(cells[1] if len(cells) > 1 else ""):  # the decision itself; its reasons may name any gap
                if kind.get(number) in ("Weak check", "Rests on Claude"):
                    return f"{name}: a decision for Charlie names gap {number}, which is no fault"
    return None


def t3(_text):
    about = section(tests_file(), "Older checks")
    for words in ("fixes the new work", "changes or drops the promise it guards", "every older check that changed in the run"):
        if words not in about:
            return f"TESTS.md does not say: {words}"
    if "## Older checks changed in this run" not in read("TESTED.md"):
        return "TESTED.md does not list the older checks that changed in the run"
    script = load_script("breaks.py")
    if script is None or not hasattr(script, "changed"):
        return "breaks.py cannot tell which older checks changed"
    before = ("LIMIT = 1\n\ndef helper(t):\n    return 0\n\ndef a(t):\n    return 1\n\ndef b(t):\n    return 2\n\ndef c(t):\n    return 3\n\n"
              "GROUPS = [('g', [('pa', a), ('pb', b), ('pc', c)])]\nBREAKS = [('a', 'break-one', 1), ('a', 'break-two', 2), ('c', 'break-three', 3)]\n")
    after = ("LIMIT = 2\n\ndef helper(t):\n    return 9\n\ndef a(t):\n    return None\n\ndef c(t):\n    # a comment changes nothing\n    return 3\n\ndef d(t):\n    return 4\n\n"
             "GROUPS = [('g', [('pa', a), ('pc reworded', c), ('pd', d)])]\nBREAKS = [('a', 'break-one', 1), ('a', 'break-two', 7), ('d', 'break-four', 4)]\n")
    if script.changed(before, after) != (["a"], ["b"]):
        return "breaks.py does not find an older check that was changed, or one that was removed"
    if not hasattr(script, "others") or script.others(before, after) != (["LIMIT", "helper"], ["b", "c"]):
        return "breaks.py does not find shared code that changed under older checks, or an older promise that was reworded"
    if script.breaks_changed(before, after) != (["break-two"], ["break-three"]):
        return "breaks.py does not find an older break that was changed, or one that was removed"
    note = "def helper(t):\n    return 0\n\ndef a(t):\n    return 1\n\nGROUPS = [('g', [('pa', a)])]\n"
    noted = note.replace("def helper(t):\n", 'def helper(t):\n    "a note"\n').replace("def a(t):\n", 'def a(t):\n    "a note"\n')
    if script.changed(note, noted) != ([], []) or script.others(note, noted) != ([], []):
        return "breaks.py takes a note at the top of a function for a change of the check"
    if not hasattr(script, "start_warning") or script.start_warning("run/x", True, False) or not all(
            (script.start_warning("run/x", True, False, True), script.start_warning("main", True, False), script.start_warning("run/x", False, False), script.start_warning("run/x", True, True))):
        return "breaks.py does not say so when it cannot compare with the point where the run's branch left main"
    if not hasattr(script, "still_catches") or [script.still_catches(old, ["one"]) for old in (None, ["one"], ["one", "two"])] != [
            "there is no older record of what it caught", "it still catches every break it caught before", "it no longer catches: two"]:
        return "breaks.py does not say what a changed check still catches, or says it when there is no older record"
    html, reason = sample_page(tested=health(older="made-up-old-check: changed"))
    if reason:
        return reason
    if "made-up-old-check" not in html.split('<details class="all"')[0]:
        return "the page does not list an older check that changed in the run"
    return None


def t4(_text):
    about = section(tests_file(), "Faults that got through")
    if "becomes a failing check before it is fixed" not in about:
        return "TESTS.md does not say that a fault Charlie finds becomes a failing check before it is fixed"
    for path in reports():
        report = path.read_text(encoding="utf-8")
        bodies, _reason = step_bodies(report)
        if path.name == "TEMPLATE.md" or not bodies or "back to 4" not in field(parts(report)[0][1], "Ways back taken"):
            continue
        passes = re.split(r"Pass \d+:", field(bodies[4], "What happened"))
        if len(passes) < 3 or "fail" not in passes[-1].lower():
            return f"{path.name}: the run went back to step 4, and its last pass of step 4 does not show a check failing first"
    return None


def health(grew="120", must="- made-up-must: not covered (1 of 2 breaks caught)", older="None"):
    return HEALTH.replace("@@GREW@@", grew).replace("@@MUST@@", must).replace("@@OLDER@@", older)


def t5(_text):
    about = section(tests_file(), "What Charlie sees")
    for words in ("one verdict line", "only the exceptions", "stay in the repo", "how much the tests grew", "proposes merges"):
        if words not in about:
            return f"TESTS.md does not say: {words}"
    html, reason = sample_page(tested=health())
    if reason:
        return reason
    top, folded, rest = html.partition('<details class="all">')
    if not folded:
        return "the page does not fold the full table away, closed"
    if 'class="verdict' not in top or top.index('class="verdict') > top.index("made-up-must"):
        return "the part of the page on tests does not open with one verdict line"
    for part in ("made-up-must", "120", "40", "The tests grew more than what they test", "proposes merges at step 7"):
        if part not in top:
            return f"the page does not show this exception or size above the fold: {part}"
    if "made-up-promise" in top or "made-up-promise" not in rest:
        return "the full table is not kept below the fold"
    calm, _reason = sample_page(tested=health(grew="10", must=""))
    if "Healthy" not in calm.split('<details class="all">')[0] or "The tests grew more than what they test" in calm:
        return "a run without exceptions does not get a healthy verdict"
    if not re.search(r"\*\*Tests grew:\*\* -?\d+ lines", read("TESTED.md")):
        return "TESTED.md does not say how much the tests grew in the run"
    return None


THREE = "The three kinds of gaps"
WEAK_OPEN = "Weak checks open on promises this run changed"
FAULTS = "Faults that are not fixed"
SORTED = """- **Faults not fixed:** 1 waiting for Charlie, 1 to be fixed, 1 accepted
- **Weak checks:** @@WEAK@@
- **Rests on Claude:** 3

## Faults that are not fixed

- Gap 7, made-up-group, 1, waiting for Charlie: made-up-fault
- Gap 10, made-up-group, 2, to be fixed: made-up-answered
- Gap 8, made-up-group, 1, accepted: made-up-accepted

## Weak checks open on promises this run changed

- @@OPEN@@
"""


def with_kinds(table, kinds):
    """A made-up table of what is tested with the counts of the three kinds at its top and their lists at its end."""
    counts, _mark, lists = kinds.partition("\n## ")
    return counts + "\n" + table + "\n## " + lists


def sorted_page(weak="5 open, 4 when the run started", still="gap 9 (made-up-group, 1)\n- gap 11 (made-up-group, 2)"):
    """The page of a made-up run whose table of what is tested sorts the gaps into the three kinds; the part above the fold."""
    table = health(grew="10", must="").replace("| None | None |", "| None | made-up-weak |")
    html, reason = sample_page(now="Step 7. Real run", tested=with_kinds(table, SORTED.replace("@@WEAK@@", weak).replace("@@OPEN@@", still)))
    return (html or "").split('<details class="all">')[0], reason


def t6(_text):
    about = section(tests_file(), THREE)
    for words in ("closes the weak checks on the promises it changes", "before it adds new ones", "both counts"):
        if words not in about:
            return f"TESTS.md does not say: {words}"
    script = load_script("breaks.py")
    if script is None or not hasattr(script, "weak"):
        return "breaks.py cannot count the weak checks of a run"
    before = ("| 1 | one | G, 1 | Claude | Not asked | Open |\n| 2 | two | G, 2 | Claude | Not asked | Open |\n"
              "| 3 | three | G, 1 | Claude | Not asked | Closed in x |\n")
    after = ("| 1 | one | G, 1 | Weak check | Claude | Not asked | Open |\n| 2 | two | G, 2 | Fault | Claude | Accepted | Open |\n"
             "| 3 | three | G, 1 | Weak check | Claude | Not asked | Closed in x |\n| 4 | four | G, 2 | Weak check | Claude | Not asked | Open |\n"
             "| 5 | five | All | Rests on Claude | Claude | Not asked | Open |\n")
    if script.weak(before, after, {"G, 1"}) != (1, 2, ["gap 1 (G, 1)"]):
        return "breaks.py does not count the weak checks at the start and the end of a run, or does not find the ones still open on a changed promise"
    if script.weak(None, after, {"G, 1"}) != (None, 2, ["gap 1 (G, 1)"]):
        return "breaks.py gives a count of weak checks at the start of a run when it has no list from that time"
    table = read("TESTED.md")
    if not re.search(r"\*\*Weak checks:\*\* \d+ open, (?:\d+ when the run started|start not known)", table) or f"## {WEAK_OPEN}" not in table:
        return "TESTED.md does not count the weak checks now and at the start of the run, or does not list the ones open on changed promises"
    top, reason = sorted_page()
    if reason:
        return reason
    if "still open on a promise this run changed: gap 9 (made-up-group, 1); gap 11 (made-up-group, 2)" not in top:
        return "the page does not name a weak check that is still open on a promise the run changed"
    if not re.search(r"More weak checks are open than when the run started: 5\D+4\b", top):
        return "the page does not say, with both counts, that more weak checks are open than when the run started"
    if "More weak checks" in sorted_page(weak="5 open, start not known")[0]:
        return "the page says the weak checks grew when nobody knows how many there were at the start"
    calm, _reason = sorted_page(weak="4 open, 4 when the run started", still="None")
    if "More weak checks" in calm or "still open on a promise" in calm:
        return "the page reports weak checks as an exception when none grew and none is open on a changed promise"
    return None


def t7(text):
    about = section(tests_file(), THREE)
    for words in ("shown in full", "one count", '"Rests on Claude"', "never listed row by row"):
        if words not in about:
            return f"TESTS.md does not say: {words}"
    if '"Rests on Claude"' not in status(text) or "share one row" not in section(text, "The status printout").split("### What needs Charlie")[-1].split("###")[0]:
        return "PRINCIPLES.md does not name the standing line in the status printout, or still gives every proposed cut a row of its own"
    table = read("TESTED.md")
    for line in (r"\*\*Faults not fixed:\*\* \d+ waiting for Charlie, \d+ to be fixed, \d+ accepted", r"\*\*Rests on Claude:\*\* \d+", rf"## {FAULTS}\n"):
        if not re.search(line, table):
            return "TESTED.md does not count the faults that are not fixed and what rests on Claude, or does not list the faults"
    top, reason = sorted_page()
    if reason:
        return reason
    if "made-up-fault" not in top or "Gap 7" not in top:
        return "the page does not show in full a fault that is not fixed and waits for Charlie"
    if "made-up-answered" not in top or "1 fault is not fixed and waits for your answer" not in top or not re.search(r"Faults not fixed</b>\s*1 waiting for your answer, 1 to be fixed, 1 accepted<", top):
        return "the page does not show a fault Charlie wants fixed apart from the ones that wait for his answer"
    alone = SORTED.replace("- Gap 7, made-up-group, 1, waiting for Charlie: made-up-fault\n", "").replace("@@WEAK@@", "4 open, 4 when the run started").replace("@@OPEN@@", "None")
    if "Healthy" in sample_page(now="Step 7. Real run", tested=with_kinds(health(grew="10", must=""), alone))[0].split('<details class="all">')[0]:
        return "the page calls the tests healthy while a fault Charlie wants fixed is still there"
    table, _reason = sample_page(now="Step 7. Real run", tested=with_kinds(health(), SORTED.replace("Gap 7, made-up-group, 1, waiting", "Gap 7 waits")))
    if "The page could not read every fault" not in table.split('<details class="all">')[0]:
        return "the page drops a fault it cannot read without a word"
    if '<details class="accepted"><summary>Faults Charlie accepted: 1<' not in top:
        return "the page does not fold the accepted faults away, closed and with their number"
    if "made-up-accepted" not in top or top.index("made-up-accepted") < top.index("<details", top.index("made-up-fault")):
        return "the page does not keep a fault Charlie accepted in full, folded under the ones that wait"
    if not re.search(r"Weak checks</b>\s*5 open", top) or not re.search(r"Rests on Claude</b>\s*3\b", top):
        return "the page does not give the weak checks as one count and what rests on Claude as one standing line with its count"
    if "made-up-weak" in top:
        return "the page lists a weak check row by row above the fold"
    plain, _reason = sample_page(now="Step 7. Real run", tested=health(grew="10", must=""))
    if "Rests on Claude" in plain.split('<details class="all">')[0]:
        return "the page shows the three kinds for a table that does not sort the gaps"
    return None


# ---- Shipping ------------------------------------------------------------

PULL = re.compile(r"https://github\.com/\S+/pull/\d+")


def shipped():
    """The saved reports whose step 10 gives the link of a pull request, as (file name, step bodies)."""
    found = []
    for path in reports():
        bodies, _reason = step_bodies(path.read_text(encoding="utf-8"))
        if path.name != "TEMPLATE.md" and bodies and PULL.search(field(bodies[10], "Pull request")):
            found.append((path.name, bodies))
    return found


def h1(text):
    row = step_rows(text).get(10, [""] * 4)
    if "/gstack-ship" not in row[2] or "pull request" not in row[2]:
        return "the steps table has no step 10 where Claude runs /gstack-ship and opens a pull request"
    if "nothing is deployed" not in row[3].lower():
        return "step 10 does not say that nothing is deployed anywhere else"
    if not re.search(r"(?m)^\s*cleanup --> ship$", flowchart(text)):
        return "the flowchart of the loop has no arrow from the clean-up to the ship step"
    if "**Pull request:**" not in section(read("runs/TEMPLATE.md"), "Step 10. Ship"):
        return "the template's step 10 has no place for the link of the pull request"
    pointer = read("CLAUDE.md")
    if "branch of its own" not in pointer or "public GitHub repo" not in pointer:
        return "CLAUDE.md does not say that each run works on a branch of its own in the public GitHub repo"
    try:
        html, reason = sample_page(now="Step 10. Ship")
    except ValueError:
        return "the page cannot read a run that is at step 10"
    if reason:
        return reason
    if 'data-state="current"' not in card(html, 10)[:300]:
        return "the page does not mark step 10 as the current step when the run is there"
    for path in reports():
        bodies, _reason = step_bodies(path.read_text(encoding="utf-8"))
        if path.name == "TEMPLATE.md" or not bodies:
            continue
        happened = field(bodies[10], "What happened").lower()
        waits = happened.startswith("skipped") or happened.startswith("waiting for")
        if not waits and not PULL.search(field(bodies[10], "Pull request")):
            return f"{path.name}: step 10 says the run was shipped and gives no link of a pull request"
    return None


def said_right(body):
    """True when the text quotes Charlie's verdict as right, or as a bare yes."""
    return any(re.match(r"\W*(right|yes)\b", quote, re.I) for quote in re.findall(r'Charlie[^".\n]*"([^"\n]*)"', body))


def h2(text):
    rows = step_rows(text)
    if '"right" or "not right"' not in rows.get(7, [""] * 4)[1] or "ship" in rows.get(7, [""] * 4)[1]:
        return "the steps table does not make Charlie's verdict at step 7 the only word that shipping needs"
    ten = rows.get(10, [""] * 4)
    if "merges" not in ten[2]:
        return "step 10 does not have Claude merge the pull request"
    for words in ('Nothing is pushed or merged before Charlie\'s "right" at step 7', 'after "not right"',
                  "only when the test command passes on the commit it merges"):
        if words not in ten[3]:
            return f"step 10 does not say: {words}"
    if 'A "yes" with nothing else counts as "right"' not in status(text) or "without another word from him" not in status(text):
        return "the section on the status printout does not say that right, or a bare yes, starts the shipping and the merge"
    pointer = read("CLAUDE.md")
    if 'before Charlie\'s "right"' not in pointer or "python test.py merge" not in pointer:
        return "CLAUDE.md does not forbid a push before Charlie's right, or does not name the command that merges"
    script = load_script("test.py")
    if script is None or not hasattr(script, "blocked") or not hasattr(script, "merge"):
        return "the test command cannot merge: nothing ties a merge to a passing test command"
    steps = inspect.getsource(script.merge)
    if "blocked(ROOT)" not in steps or steps.index("blocked(ROOT)") > steps.index("commit-tree"):
        return "the merge does not run the test command before it makes the merge commit"
    with tempfile.TemporaryDirectory() as folder:
        probe = Path(folder) / "test.py"
        probe.write_text("import sys\nsys.exit(1)\n", encoding="utf-8")
        if not script.blocked(Path(folder)):
            return "the merge would pass a commit on which the test command fails"
        probe.write_text("import sys\nsys.exit(0)\n", encoding="utf-8")
        if script.blocked(Path(folder)):
            return "the merge refuses a commit on which the test command passes"
    for name, bodies in shipped():
        if not said_right(bodies[7]):
            return f"{name}: the run was shipped, and step 7 does not quote Charlie's verdict as right"
    return None


def h3(text):
    about = section(text, "The tools inside the steps")
    lines = [line for line in about.splitlines() if line.startswith("|")]
    for step, skill in (("5. Build", "/build-check"), ("6. Evidence", "/review"), ("10. Ship", "/gstack-ship")):
        if not any(step in line and skill in line for line in lines):
            return f"PRINCIPLES.md does not name the skill {skill} at step {step}"
    for words in ("answers a skill's question itself", "spends no money, connects no outside service, deletes nothing and sends nothing private",
                  "stops the run and goes to Charlie", "Step 10 has no other route"):
        if words not in about:
            return f"PRINCIPLES.md does not say: {words}"
    if "spends no money" not in read("CLAUDE.md"):
        return "CLAUDE.md does not tell a session how to answer a skill's question"
    if "**Skill questions:**" not in section(read("runs/TEMPLATE.md"), "Summary"):
        return "the template has no place for the questions a skill asked and the answers Claude gave"
    for path in reports():
        summary = (parts(path.read_text(encoding="utf-8")) or [("", "")])[0][1]
        if path.name != "TEMPLATE.md" and "**Skill questions:**" in summary and not field(summary, "Skill questions"):
            return f"{path.name}: the report does not record the questions a skill asked"
    for name, bodies in shipped():
        if "/build-check" not in bodies[5] or "/review" not in bodies[6] or "/gstack-ship" not in bodies[10]:
            return f"{name}: the run was shipped, and its report does not say what each of the three skills found"
    return None


# ---- Runs side by side -----------------------------------------------------

def side(text):
    return section(text, "Several runs at the same time")


def n_named(text):
    for words in ("opens with the name of the run and its step", "in the same words as the page", "asks about one run only", "counts for that run only", "named in one line"):
        if words not in side(text):
            return f"PRINCIPLES.md does not say: {words}"
    if "opens with the name of the run and its step" not in read("CLAUDE.md"):
        return "CLAUDE.md does not tell a session to open every message about a run with its name and its step"
    page = load_page()
    if page is None or not hasattr(page, "opening"):
        return "page.py does not give the line that opens a message about a run"
    for now, words in (("Step 3. Yes", "step 3 of 10, Yes"), ("Step 10. Ship", "step 10 of 10, Ship"), ("Finished", "finished")):
        line = page.opening(named_report("red", now))
        if "Red" not in line or words not in line:
            return f"the line that opens a message does not name the run and its step: {line}"
        if line not in re.sub(r"<[^>]+>", "", view(page_of({"red": (now, "None")}, "red"), "red")):
            return "the page does not show the line that opens a message, word for word"
    if page.also_waiting([named_report("red", "Step 3. Yes"), named_report("blue", "Step 7. Real run"), named_report("green", "Step 5. Build")], "red") != ["blue"]:
        return "page.py does not name the other runs that wait for Charlie, and only those"
    with tempfile.TemporaryDirectory() as folder:
        (Path(folder) / "runs").mkdir()
        for name, now in (("red", "Step 5. Build"), ("blue", "Step 5. Build")):
            (Path(folder) / "runs" / f"{name}.md").write_text(named_report(name, now), encoding="utf-8")
        said(load_script("run.py"), "step", "1", str(Path(folder) / "runs" / "blue.md"))
        said(load_script("run.py"), "step", "5", str(Path(folder) / "runs" / "blue.md"))
        said(load_script("run.py"), "wait", str(Path(folder) / "runs" / "blue.md"))
        printed = said(page, str(Path(folder) / "runs" / "red.md"))
        html = (Path(folder) / "pages" / "live.html").read_text(encoding="utf-8")
    if "Run: Red. Now at step 5 of 10, Build." not in printed or "Also waiting for Charlie: blue" not in printed:
        return "page.py does not print the opening line and the other run that waits, when that run waits inside a step"
    if not re.search(r'<main[^>]*data-run="blue"', html):
        return "the page does not open on a run that waits for Charlie inside a step"
    return None


def said(script, *words):
    """What a script prints when it is called with these words."""
    kept, sys.argv = sys.argv, [script.__name__, *words]
    try:
        with contextlib.redirect_stdout(io.StringIO()) as out:
            script.main(list(words)) if inspect.signature(script.main).parameters else script.main()
        return out.getvalue()
    finally:
        sys.argv = kept


def n_apart(text):
    for words in ("its own branch and its own folder", "takes in the new `main`", "passes every check again", "goes to Charlie", "one builder"):
        if words not in side(text):
            return f"PRINCIPLES.md does not say: {words}"
    limit = re.search(r"at most (\d+) runs open at the same time", read("CLAUDE.md"))
    if not limit:
        return "CLAUDE.md does not hold the limit on open runs"
    script = load_script("run.py")
    if script is None or not hasattr(script, "open_run"):
        return "no script opens a run on its own branch in its own folder"
    if script.limit() != int(limit.group(1)):
        return "the script that opens a run does not use the limit from CLAUDE.md"
    names = {"GIT_AUTHOR_NAME": "a", "GIT_AUTHOR_EMAIL": "a@example.invalid", "GIT_COMMITTER_NAME": "a", "GIT_COMMITTER_EMAIL": "a@example.invalid"}
    kept, out = {name: os.environ.get(name) for name in names}, sys.stdout
    os.environ.update(names)
    try:
        sys.stdout = open(os.devnull, "w", encoding="utf-8")
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
            return two_runs(Path(folder), script)
    except SystemExit as stop:
        return f"the script stops where it should go on: {stop}"
    finally:
        sys.stdout.close()
        sys.stdout = out
        for name, value in kept.items():
            os.environ.pop(name) if value is None else os.environ.update({name: value})


def two_runs(home, script):
    """Two runs in a made-up repo, with a stand-in for what GitHub answers: why they do not stay apart, or None."""
    def at(where, *words):
        done = subprocess.run(["git", "-C", str(where), "-c", "core.autocrlf=false", *words], capture_output=True, text=True, encoding="utf-8")
        if done.returncode:
            raise RuntimeError(f"git {words[0]}: {done.stderr.strip()[:200]}")
        return done.stdout.strip()

    home = home / "home"
    (home / "runs").mkdir(parents=True)
    (home / "CLAUDE.md").write_text("at most 2 runs open at the same time\n", encoding="utf-8")
    (home / "runs" / "TEMPLATE.md").write_text(read("runs/TEMPLATE.md"), encoding="utf-8")
    at(home, "init", "-q", "-b", "main")
    at(home, "add", "-A")
    at(home, "commit", "-q", "-m", "start")
    newest = at(home, "commit-tree", "HEAD^{tree}", "-p", "HEAD", "-m", "newer than the last commit of this folder")
    at(home, "update-ref", "refs/remotes/origin/main", newest)
    real = script.git
    script.ROOT, script.git = home, lambda where, *words, **more: "" if words[0] == "fetch" else real(where, *words, **more)
    one, two = script.open_run("one", "One"), script.open_run("two", "Two")
    if one == two or at(one, "branch", "--show-current") == at(two, "branch", "--show-current"):
        return "two open runs share a folder or a branch"
    if {at(one, "rev-parse", "HEAD"), at(two, "rev-parse", "HEAD")} != {newest}:
        return "a new run does not start from the newest main"
    if [where for where, name in ((one, "one"), (two, "two")) if len(list((where / "runs").glob(f"*{name}.md"))) != 1 or len(list((where / "runs").glob("*.md"))) != 2]:
        return "a run does not start with its own report and nothing of the other run"
    shown = load_page().every_run(next((one / "runs").glob("*one.md")), load_page().folders(home))
    if not any(name.endswith("two") for name in shown):
        return "an open run in another folder is not on the page"
    own = next((two / "runs").glob("*two.md"))
    (one / "runs" / own.name).write_text("# Run report: an old copy\n", encoding="utf-8")
    shown = load_page().every_run(next((one / "runs").glob("*one.md")), load_page().folders(home))
    (one / "runs" / own.name).unlink()
    if shown[own.stem][0] != own:
        return "an old copy of a run counts for more than the run in its own folder"
    at(two, "add", "-A")
    at(two, "commit", "-q", "-m", "work")
    try:  # one run has a changed file and the other a commit that is not merged, so both are still open
        script.open_run("three", "Three")
        return "a run is opened above the limit, or in the folder of a run that is not merged"
    except SystemExit:
        pass
    at(home, "update-ref", "refs/remotes/origin/main", at(two, "rev-parse", "HEAD"))  # as if the second run is merged
    at(two, "branch", "-m", "run/merged-and-renamed")
    try:
        script.open_run("two", "Two")
        return "a new run overwrites the report of a merged run with the same name"
    except SystemExit:
        pass
    at(home, "branch", "-m", at(one, "branch", "--show-current"), "somebody-elses-work")  # not a run: never used, never counted
    if script.open_run("four", "Four") != two:
        return "a new run does not use the folder of a run that is merged, or takes the folder of an open one"
    at(one, "stash", "-u", "-q")
    five = script.open_run("five", "Five")
    if five in (one, two):
        return "a new run takes a folder that is not the folder of a run"
    script.move(next((five / "runs").glob("*five.md")), "stopped")
    if script.open_run("six", "Six") in (one, two, five):  # above the limit if the stopped run still counted
        return "a new run takes the folder of a run that was stopped"
    shutil.rmtree(five)  # a folder of the made-up repo, gone without a word to git
    try:
        script.open_run("seven", "Seven")
    except SystemExit as stop:
        if "that is the limit" not in str(stop):
            return f"a folder that was deleted by hand stands in the way of every new run: {stop}"
    return merge_order()


def merge_order():
    """Whether the merge refuses a run that misses what another run brought into main. Git is a stand-in, so nothing is pushed anywhere."""
    pushed, local = [], []
    def answers(moved):
        def git(*words, check=True):
            if words[0] == "merge-base":  # is the first commit in the second one?
                return 0 if words[2:] in (("main-now", "run-now"), ("main", "merged-now")) and not moved else 1
            if words[0] == "branch":
                local.append(words)
                return sys.exit("git refuses: another folder has main open") if check else 128
            if words[0] == "push":
                pushed.append(words)
            if words[0] == "update-ref":
                pushed.append("main moved in a way that git does not refuse when another folder has main open")
            return {"rev-parse": {"--abbrev-ref": "run/two", "origin/main": "main-now"}.get(words[1] if len(words) > 1 else "", "run-now"), "commit-tree": "merged-now"}.get(words[0], "")
        return git
    for moved in (True, False):
        merger = load_script("test.py")
        merger.git, merger.blocked = answers(moved), lambda _root: None
        try:
            merger.merge()
            stopped = ""
        except SystemExit as stop:
            stopped = str(stop)
        if moved and (pushed or "main has moved on" not in stopped):
            return "a run is merged without the changes that another run brought into main"
        if not moved and (stopped or len(pushed) != 1):
            return f"a run that took in the new main cannot be merged: {stopped}"
    if not local:
        return "the merge does not bring the local main along"
    return None


MINUTES = [("1", 0, 1), ("2", 1, 4), ("3", 5, 10), ("4", 15, 5), ("5", 20, 20), ("6", 40, 30), ("7", 70, 10), ("9", 80, 5), ("10", 85, 15), ("finished", 100, 0)]


def made_up_log(until=100, parts=()):
    """The log of a made-up run that began at noon, up to a minute: 80 minutes of work and 20 of waiting when it is finished."""
    def line(minute, **more):
        return {"at": f"2026-01-01T{12 + minute // 60:02d}:{minute % 60:02d}:00+00:00", **more}
    rows = [(start, line(start, step=step, turn="Charlie" if step in ("3", "7") else "Claude")) for step, start, _length in MINUTES if start <= until]
    rows += [(minute, line(minute, step=step, turn="Claude", done=done, of=of, what="a part")) for minute, step, done, of in parts if minute <= until]
    return [row for _minute, row in sorted(rows, key=lambda pair: pair[0])]


def n_status(text):
    for words in ("when it started", "how long it has been running", "a progress bar over the ten steps that also moves inside a step", "what it is based on",
                  "leaves out the time spent waiting for Charlie", "says so when it has passed"):
        if words not in side(text):
            return f"PRINCIPLES.md does not say: {words}"
    page, script = load_page(), load_script("run.py")
    if script is None or not hasattr(script, "left") or not hasattr(page, "status_part"):
        return "the page has no status with a start time, a progress bar and an estimate"
    from datetime import datetime
    clock = lambda minute: datetime.fromisoformat(f"2026-01-01T{12 + minute // 60:02d}:{minute % 60:02d}:00+00:00")
    past = [made_up_log()]
    for until, minute, parts, wanted in ((15, 15, (), 75), (20, 30, (), 60), (20, 60, (), 50), (20, 30, ((30, "5", 1, 4),), 80), (20, 21, ((21, "5", 1, 4),), 65), (70, 75, (), 20)):
        got = script.left(made_up_log(until, parts=[p for p in parts]) if not parts else made_up_log(20) + made_up_log(minute, parts)[-1:], past, clock(minute))
        if got is None or round(got) != wanted:
            return f"the estimate at minute {minute} is {got} minutes of work and should be {wanted}"
    if script.left(made_up_log(20), [], clock(30)) is not None:
        return "an estimate is made when there is no finished run to base it on"
    def shown(until, minute, history=past, parts=()):
        log = made_up_log(until, parts)
        minutes = script.left(log, history, clock(minute))
        log[-1]["left"], log[-1]["runs"] = minutes, len(history)
        return page.status_part(log, clock(minute))
    back = script.left(made_up_log(70) + [dict(made_up_log(80)[-1], step="8")], past, clock(80))
    if round(back) != 75:
        return f"at step 8 the run goes back to step 4, and the estimate is {back} minutes and should be 75"
    twice = [row for row in made_up_log(70)] + [dict(row, at=f"2026-01-01T{14 + i}:00:00+00:00", step=step, turn="Claude") for i, (row, step) in enumerate(zip(made_up_log(), ("4", "5", "6", "finished")))]
    if round(script.left(made_up_log(15), [twice], clock(15))) != round((5 + 60) / 2 + (20 + 60) / 2 + (30 + 60) / 2):
        return "a past run that went back makes the usual time of one pass too long"
    ended = page.status_part(made_up_log(40) + [{"at": "2026-01-01T13:00:00+00:00", "step": "stopped"}], clock(600))
    if "Stopped" not in ended or "Running for" in ended or "data-eta" in ended or "1 h 00 min" not in ended:
        return "a run that was stopped still runs, or still has an estimate"
    works, plain = shown(20, 20), lambda html: re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html))
    if 'data-start="2026-01-01T12:00:00+00:00"' not in works or "20 min" not in plain(works) or "Started" not in works:
        return "the status does not show when the run started and how long it has been running"
    if 'data-eta="2026-01-01T13:30:00+00:00"' not in works or "1 finished run" not in plain(works) or "not counted" not in plain(works):
        return "the status does not show when the run is expected to be done, what that is based on, and that waiting is not counted"
    late = page.status_part([dict(row, left=5, runs=1) if row is not None else row for row in made_up_log(20)], clock(40))
    if "passed" not in plain(late):
        return "an estimate that has passed does not say so"
    if "no estimate" not in plain(shown(20, 20, history=[])).lower() or "data-eta" in shown(20, 20, history=[]):
        return "the status shows an estimate when there is nothing to base it on"
    waits = shown(70, 70)
    if "data-eta" in waits or "20 min" not in plain(waits) or "after your answer" not in plain(waits):
        return "while a run waits for Charlie the status shows a time of day, and not the work that is left after his answer"
    def filled(html):
        return [float(share) for share in re.findall(r'data-filled="([\d.]+)"', html)]
    if filled(works) != [1, 1, 1, 1, 0, 0, 0, 0, 0, 0] or filled(shown(30, 30, parts=((30, "5", 1, 4),))) != [1, 1, 1, 1, 0.25, 0, 0, 0, 0, 0]:
        return "the progress bar does not show the finished steps and how far the current step is"
    with tempfile.TemporaryDirectory() as folder:
        source = Path(folder) / "runs" / "red.md"
        source.parent.mkdir()
        source.write_text(named_report("red", "Step 5. Build"), encoding="utf-8")
        source.with_suffix(".times.jsonl").write_text("\n".join(json.dumps(row) for row in made_up_log(20)) + "\n", encoding="utf-8")
        other = source.with_name("blue.md")
        other.write_text(named_report("blue", "Step 5. Build"), encoding="utf-8")
        other.with_suffix(".times.jsonl").write_text(json.dumps({"at": "2026-01-02T09:00:00+00:00", "step": "5", "turn": "Claude"}) + "\n", encoding="utf-8")
        html = page.write(source).read_text(encoding="utf-8")
    if 'data-start="2026-01-02T09:00:00+00:00"' not in view(html, "blue") or 'data-start="2026-01-02' in view(html, "red"):
        return "the view of one run shows the times of another run"
    if 'data-start="2026-01-01T12:00:00+00:00"' not in view(html, "red") or view(html, "red").index("data-start") > view(html, "red").index("What needs Charlie"):
        return "the page does not open a run with its status"
    return None


def n_log(text):
    for words in ("keeps a log of its times", "written by a script from the computer's clock", "whose turn it was", "every estimate", "the first estimate next to the time it took", "`python run.py stop`"):
        if words not in side(text):
            return f"PRINCIPLES.md does not say: {words}"
    if "python run.py" not in read("CLAUDE.md") or "python run.py stop" not in read("CLAUDE.md"):
        return "CLAUDE.md does not tell a session to log every step with the script"
    page, script = load_page(), load_script("run.py")
    if script is None or not hasattr(script, "move"):
        return "no script writes the times of a run"
    from datetime import datetime, timedelta, timezone
    with tempfile.TemporaryDirectory() as folder:
        source = Path(folder) / "runs" / "red.md"
        source.parent.mkdir()
        source.write_text(named_report("red", "Step 1. Goal"), encoding="utf-8")
        source.with_name("old.times.jsonl").write_text("\n".join(json.dumps(row) for row in made_up_log()) + "\n", encoding="utf-8")
        for step, more in (("1", {}), ("5", {}), ("5", {"done": 2, "of": 3, "what": "the page"}), ("7", {}), ("10", {}), ("wait", {}), ("finished", {})):
            if "done" in more:
                said(script, "part", str(more["done"]), str(more["of"]), more["what"], str(source))
            elif step == "wait":
                said(script, "wait", str(source))
            else:
                said(script, "step", step, str(source))
        busy = source.with_name("busy.md")
        busy.write_text(named_report("busy", "Step 1. Goal"), encoding="utf-8")
        said(script, "step", "1", str(busy))
        for bad in (("part", "5", "4", "x", str(busy)), ("part", "-1", "4", "x", str(busy)), ("part", "1", "0", "x", str(busy)), ("step", "1", str(source.with_name("no-such-run.md")))):
            before = sorted(path.read_text(encoding="utf-8") for path in source.parent.glob("*.jsonl"))
            try:
                said(script, *bad)
                return f"the script accepts an impossible part or a report that does not exist: {bad[:3]}"
            except SystemExit:
                if sorted(path.read_text(encoding="utf-8") for path in source.parent.glob("*.jsonl")) != before:
                    return "the script writes a log for a step that it refuses"
        rows = [json.loads(line) for line in source.with_suffix(".times.jsonl").read_text(encoding="utf-8").splitlines()]
        report = source.read_text(encoding="utf-8")
        steps = [("step", "5"), ("wait",), ("step", "5"), ("stop",)]
        halted = source.with_name("halted.md")
        halted.write_text(named_report("halted", "Step 1. Goal"), encoding="utf-8")
        said(script, "step", "1", str(halted))
        for words, now in zip(steps, ("Step 5. Build", "Step 5. Build, waits for Charlie", "Step 5. Build", "Step 5. Build, stopped")):
            said(script, *words, str(halted))
            if f"- **Now at:** {now}\n" not in halted.read_text(encoding="utf-8"):
                return f"after run.py {words[0]} the report does not say: {now}"
        ended = halted.read_text(encoding="utf-8")
        if page.waits(ended) or not page.over(ended) or "Stopped" not in page.write(halted).read_text(encoding="utf-8"):
            return "the page does not show a run as stopped after run.py stop"
        older = source.with_name("older.md")
        older.write_text(ended, encoding="utf-8")
        for bad in (("step", "6", str(halted)), ("step", "7", str(older)), ("stop", str(halted)), ("wait", str(halted)), ("part", "1", "2", "x", str(halted)), ("stop", str(source)), ("stop", str(older)), ("wait", str(older)), ("part", "1", "2", "x", str(older)), ("wait", str(source.with_name("no-such-run.md")))):
            before = {path: path.read_text(encoding="utf-8") for path in source.parent.iterdir()}
            try:
                said(script, *bad)
                return f"the script goes on with a run that is over, or that has no log: {bad[0]}"
            except SystemExit:
                if {path: path.read_text(encoding="utf-8") for path in source.parent.iterdir()} != before:
                    return "the script writes something for a call that it refuses"
    if [row["step"] for row in rows] != ["1", "5", "5", "7", "10", "10", "finished"] or [row["turn"] for row in rows[:6]] != ["Claude", "Claude", "Claude", "Charlie", "Claude", "Charlie"]:
        return "the log does not say which step a run was at and whose turn it was"
    if (rows[2].get("done"), rows[2].get("of"), rows[2].get("what")) != (2, 3, "the page"):
        return "the log does not say which part of a step is finished"
    if any(abs(datetime.now(timezone.utc) - datetime.fromisoformat(row["at"])) > timedelta(minutes=2) for row in rows):
        return "the times in the log do not come from the computer's clock"
    if any(row.get("left") is None or row.get("runs") != 1 for row in rows[:5]):
        return "the log does not keep every estimate with what it is based on"
    if "- **Now at:** Finished" not in report:
        return "the script that logs a step does not bring the report to the same step"
    log = made_up_log()
    log[3]["left"], log[3]["runs"] = 60, 1  # at minute 15, after 5 minutes of work; the whole run took 80
    words = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", page.status_part(log, datetime.fromisoformat("2026-01-03T12:00:00+00:00"))))
    if not all(part in words for part in ("1 h 05 min", "1 h 20 min", "20 min waiting", "1 h 40 min")):
        return "a finished run does not show the first estimate next to the time it took: " + words[:200]
    for path in reports():
        log = path.with_suffix(".times.jsonl")
        if log.exists():
            rows = [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines()]
            if [row["at"] for row in rows] != [row["at"] for row in sorted(rows, key=lambda row: datetime.fromisoformat(row["at"]))]:
                return f"{log.name}: the times do not follow each other"
            if any(row["step"] in script.STEPS and row.get("turn") not in ("Charlie", "Claude") for row in rows):
                return f"{log.name}: a line does not say whose turn it was"
            now = field(parts(path.read_text(encoding="utf-8"))[0][1], "Now at")
            if script.place(rows) != now:
                return f"{log.name} and the report do not agree on the step: the report says {now}"
        elif "2026-12-25" <= path.name[:10] < "3" and path.name != "2026-12-25-one-live-page-and-automatic-shipping.md":  # older than the logs
            return f"{path.name}: the run has no log of its times"
    return None


def other_repos():
    """The checks on other repos, from tests/adopt.py next to this file."""
    spec = importlib.util.spec_from_file_location("adopt_checks", Path(__file__).with_name("tests") / "adopt.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.ROOT = ROOT
    return module.begin, module.a_adopt, module.a_drive, module.a_page, module.a_own, module.a_version, module.a_tools


begin_others, a_adopt, a_drive, a_page, a_own, a_version, a_tools = other_repos()

GROUPS = [
    ("The principles file", [
        ("One file holds principle 1 and nothing else.", p1),
        ("The file shows the loop as a flowchart with both lanes, every step and both loop-backs.", p2),
        ("For every step, the file says who acts, what they do and what must hold.", p3),
        ("The file says who owns the promises, the tests and the code, and who does the work.", p4),
        ("The file has no setting numbers; step labels are the only digits.", p5),
        ("A new Claude session in the repo is told to read the file first.", p6),
    ]),
    ("The run report", [
        ("The report opens with a summary: the goal in Charlie's words, the result, the file and line counts, and what still needs Charlie.", r2),
        ("The report has one section per step, in step order, and no step is left out. A skipped step says why, and a step that has not happened yet says what it is waiting for. The clean-up section lists what Claude proposes to delete, and nothing is deleted before Charlie approves it.", r3),
        ("Every step section has the same fields: who acted, what happened, the evidence, what changed, problems and fixes, and what is still open.", r4),
        ("The step 2 section lists every promise with its script result and the checker's result.", r5),
        ("The report quotes Charlie's own words for the goal, the yes and each correction.", r6),
        ("Each report is saved as one file in the repo, and the test command fails when a saved report misses a step or a field.", r7),
    ]),
    ("The status printout", [
        ("Every time Claude stops for Charlie, the message ends with a status printout.", s1),
        ("Every stop shows the whole loop as a flowchart: both lanes, all ten steps and every way back, with the finished steps and the current step marked.", s2),
        ("What needs Charlie is a table with one row per decision: the decision, Claude's recommendation, the reason, and the reply that accepts it.", s3),
        ("At step 3 each promise is drawn as a small flowchart: when it applies, what must happen and what must never happen. Each is marked new, changed, unchanged or dropped, and a changed one shows its old wording. From step 3 on the page shows the promises of the run this way.", s4),
        ("Each step in the flowchart shows what happened at that step in this run: the goal in Charlie's words, the promises, his yes, the tests and how they failed and passed, what was built, what the checker found, the verdict, the corrections and the cuts.", s_facts),
        ("After a way back, the flowchart shows which way back was taken. A finished step shows what each pass did, and a step that is open again is shown empty until it is done again.", s_back),
        ("The flowchart is one artifact page for the whole repo, always at the same link. It holds every run: Charlie switches between the runs by name, and it opens on the run that waits for him. Claude updates it every time a run moves to another step or finishes a part of one, not only at a stop. Where no artifact can be made, it is a text flowchart in chat.", s_page),
        ("A stop asks for at most four decisions; the number is a setting under the guardrails.", s6),
        ("The run report is still saved as a file, and Charlie is never asked to read it.", s7),
        ("Nothing shown to Charlie has a round number. A run is named by its goal, and there can be any number of runs.", s8),
        ("Each update of the page marks what is new since the update before: the steps and the lines that changed are highlighted, and one line at the top says what changed.", s_new),
        ("Each run has its own view on the page: a step that has not happened is empty, and nothing is carried over from another run.", s_fresh),
        ("At step 7 the printout and the page have a part \"What was delivered\", above the decisions: for each promise of the run, what was built for it, the new checks in plain words with what each would catch, their result, and what is still not covered. The new test cases come first, and the page draws each promise as a small flowchart. It ends with the totals and with Claude's reasons for and against accepting the build.", s_delivered),
    ]),
    ("What is tested", [
        ("One table shows every promise with the checks that prove it, their last result, and how each check was shown able to fail.", w1),
        ("A script breaks each promise on purpose, one break at a time, and the table shows how many of the breaks the checks caught.", w2),
        ("Everything the checks cannot see is on one list of gaps in the repo, in plain words, with its kind, who found it and whether Charlie accepted it. A gap has one of three kinds: a fault that is not fixed, a check that is too weak, or something no script can see. Nothing a checker finds is left only in a run report.", w3),
        ("A checker with a clean context reads the result at step 6, and once more after the last fix. When that second reading did not happen, the page says so.", w4),
        ("The page of a run has a part \"What is tested\" under the flowchart: three numbers (promises with a check, breaks caught, open gaps) and the table of promises and checks. It fills in at every stop, and Charlie judges it at step 7.", w5),
        ("At step 7 Claude proposes checks to cut or merge: a check that proves no promise, catches no break, or catches only what another check catches. At step 9 it makes the approved cuts and shows that as many breaks are caught as before.", w6),
    ]),
    ("The tests", [
        ("Charlie marks which promises must never break. All other promises are ordinary.", t1),
        ("Before Claude stops at step 6, a must-never-break promise has every break caught and no open gap. A fault that is not fixed is fixed before that stop, or it is a row in the decisions with the replies \"fix\" and \"accept\". An ordinary promise may carry weak checks and things no script can see, and Charlie is not asked about them.", t2),
        ("When new work makes an older check fail, Claude fixes the new work. An older check is changed or removed only when Charlie changes or drops the promise it guards, and the page lists every older check that changed in the run.", t3),
        ("A fault that Charlie finds and the checks missed becomes a failing check before it is fixed.", t4),
        ("The part of the page on tests opens with one verdict line and shows only the exceptions. The full table and the list of gaps stay in the repo for Claude. It also shows how much the tests grew in the run, and clean-up proposes merges when the tests grew more than what they test.", t5),
        ("A run closes the weak checks on the promises it changes before it adds new ones. At step 7 the page names every weak check that is still open on a promise the run changed, and it says so, with both counts, when more weak checks are open than when the run started.", t6),
        ("At step 7 a fault that is not fixed is shown in full. The weak checks are one count, and what no script can see is one standing line, \"Rests on Claude\", with its count. Neither of the two is listed row by row for Charlie.", t7),
    ]),
    ("Shipping", [
        ("The loop has a tenth step, Ship, after the clean-up: Claude runs /gstack-ship, which pushes the run's own branch to the public GitHub repo and opens a pull request. Nothing is deployed anywhere else.", h1),
        ("When Charlie says \"right\" at step 7, Claude cleans up, ships and merges the pull request into main without another word from him. Nothing is pushed or merged before that verdict or after \"not right\", and Claude merges only when the test command passes on the commit it merges.", h2),
        ("Claude runs /build-check at step 5, /review at step 6 and /gstack-ship at step 10. Claude answers a skill's question itself with the choice that spends no money, connects no outside service, deletes nothing and sends nothing private, and the report records the question and the answer. A question with no such choice stops the run and goes to Charlie. A shipped run's report says what each skill found.", h3),
    ]),
    ("Runs side by side", [
        ("Every message about a run opens with the name of the run and its step, in the same words as the page. A stop asks about one run only, and Charlie's answer counts for that run only. Other runs that wait are named in one line.", n_named),
        ("Several runs can be open at the same time in one session. Each has its own branch and its own folder, and no run changes the files of another. After one run is merged, every other open run takes in the new main and passes every check again before it is merged. A clash between the promises of two runs goes to Charlie.", n_apart),
        ("The page opens each run with its status: when it started, how long it has been running, a progress bar over the ten steps that also moves inside a step, and when it is expected to be done. The estimate says what it is based on, leaves out the time spent waiting for Charlie, and says so when it has passed or when there is nothing to base it on.", n_status),
        ("Every run keeps a log of its times, written by a script from the computer's clock: when each step and each part of a step began and ended, whose turn it was, and every estimate. When the run is finished, the page shows the first estimate next to the time it took.", n_log),
    ]),
    ("Other repos", [
        ("A repo on this computer adopts core with one sentence of Charlie's in this session, on a branch of its own, and its first run can open right after his yes. Adopting never removes a line that was there, and doing it twice changes nothing.", a_adopt),
        ("One session drives the runs of every repo with the one loop that lives in core: the ten steps, Charlie's two stops, the guardrails, the findings and the planted faults are the same everywhere. The guardrails are one list, and the limit on open runs counts all repos together.", a_drive),
        ("There is one page for all repos. It keeps its link whichever repo Claude works in, it shows the open and the past runs of every repo that adopted core, and each run carries the name of its repo.", a_page),
        ("A repo that adopted core holds only what is its own: a few lines in `CLAUDE.md`, its promises and tests, its run reports and the product. The rules, the scripts, the report form and the guardrails live in core and are never copied. The page is built and not committed, findings are issues on the GitHub page of the repo they are about, and a key or Charlie's own e-mail address in a commit is refused.", a_own),
        ("Every other repo works with the last shipped version of core, never with one that is being built. All of them move to a new version together, as soon as nothing is being built in another repo, and nothing in those repos has to be changed for it. A run that only waits for Charlie's yes does not hold a new version back. The page shows the version that all repos use, and a newer one that waits with the run it waits for. Each shipped change to the loop gets a version number, a tag and a short note, and each run report names the version of core and of gstack it was done with.", a_version),
        ("Core has one list of the tools it needs, with the oldest version that works and the version it was tested with: gstack, Claude Code, Python and GitHub's command line tool. A missing or too old tool is named with the command that fixes it, before a run opens or a file is written. A newer tool than the tested one does not stop a run, and the page says so.", a_tools),
    ]),
]


def main():
    begin_others()
    text = read("PRINCIPLES.md")
    total = failed = 0
    for title, checks in GROUPS:
        print(f"\n{title}")
        for number, (promise, check) in enumerate(checks, start=1):
            try:
                reason = "PRINCIPLES.md is missing" if not text else check(text) if check else "this promise has no check yet"
            except Exception as crash:  # one crashing check must not hide the results of the others
                reason = f"the check crashed: {type(crash).__name__}: {crash}"
            total += 1
            failed += bool(reason)
            print(f"  {'FAIL' if reason else 'pass'}  {number}. {promise}")
            if reason:
                print(f"        reason: {reason}")
    files = sorted(p for p in ROOT.rglob("*") if p.is_file() and not {".git", "__pycache__"} & set(p.parts))
    sizes = ", ".join(f"{p.relative_to(ROOT).as_posix()} {len(p.read_text(encoding='utf-8', errors='replace').splitlines())}"
                      for p in files)
    print(f"\n{total - failed} of {total} promises pass. Lines per file: {sizes}")
    return 1 if failed else 0


# ---- Merging ---------------------------------------------------------------

def blocked(root):
    """Why the commit in a folder may not be merged, or None when the test command passes on it."""
    done = subprocess.run([sys.executable, str(Path(root) / "test.py")], cwd=root, capture_output=True, text=True,
                          encoding="utf-8", env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    if done.returncode == 0:
        return None
    return "the test command fails on this commit: " + (done.stdout.strip().splitlines() or ["it printed nothing"])[-1][:120]


def git(*words, check=True):
    done = subprocess.run(["git", "-C", str(ROOT), *words], capture_output=True, text=True, encoding="utf-8")
    if check and done.returncode:
        sys.exit(f"refused: git {' '.join(words)} failed: {done.stderr.strip()}")
    return done.stdout.strip() if check else done.returncode


def merge():
    """Merge the run's branch into main as one merge commit made here, after the ship step has pushed the branch."""
    branch = git("rev-parse", "--abbrev-ref", "HEAD")
    if branch == "main":
        sys.exit("refused: this is main. Merge from the branch of the run.")
    if git("status", "--porcelain"):
        sys.exit("refused: a file differs from the last commit, so the checks would not run on the commit that is merged")
    head = git("rev-parse", "HEAD")
    git("fetch", "origin", "main", branch)
    if git("rev-parse", f"origin/{branch}") != head:
        sys.exit("refused: the branch is not pushed as it stands here")
    base = git("rev-parse", "origin/main")
    if git("merge-base", "--is-ancestor", head, base, check=False) == 0:
        print("nothing to merge: main already holds this commit")  # the wanted end state, so no refusal
        return 0
    if git("merge-base", "--is-ancestor", base, head, check=False) != 0:
        sys.exit("refused: main has moved on. Merge main into the branch first.")
    reason = blocked(ROOT)
    if reason:
        sys.exit(f"refused: {reason}")
    version = load_script("run.py").adoption().due(git)  # a changed loop needs a new version number
    merged = git("commit-tree", f"{head}^{{tree}}", "-p", base, "-p", head, "-m", f"Merge {branch} into main")
    git("push", "--atomic", "origin", f"{merged}:refs/heads/main", *([f"{merged}:refs/tags/{version}"] if version else []))
    if version:
        git("tag", version, merged)
    if git("merge-base", "--is-ancestor", "main", merged, check=False) == 0:  # the local main holds nothing that the merge lacks
        git("branch", "-f", "main", merged, check=False)  # git refuses this when another folder has main open; that folder then stays as it is
    print(f"merged {head[:7]} into main as {merged[:7]}; every check passed on it")
    return 0


if __name__ == "__main__":
    sys.exit(merge() if sys.argv[1:] == ["merge"] else main())
