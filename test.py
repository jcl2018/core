"""One simple check per approved promise. Run: python test.py"""
import importlib.util
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # loading the repo's scripts must leave no cache files behind
ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent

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
PROMISES = ["#", "Promise", "Status"]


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


def s4(text):
    rows = table_with(text, PROMISES)
    if not rows or len(rows) < 2:
        return "the section has no example table with the columns: " + ", ".join(PROMISES)
    for row in rows[1:]:
        if len(row) != len(PROMISES) or not re.match(r"(New|Changed|Unchanged|Dropped)\b", row[2]):
            return "a promise row is not marked New, Changed, Unchanged or Dropped"
        if row[2].startswith("Changed") and "Was:" not in row[2]:
            return "a changed promise does not show its old wording"
    if not any(row[2].startswith("Dropped") for row in rows[1:]) or "dropped" not in status(text).replace("Dropped", ""):
        return "the section does not show a dropped promise as its own row marked Dropped"
    if "at step 3" not in status(text).lower():
        return "the section does not say the promises table belongs to step 3"
    return None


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


def sample_page(now="Step 3. Yes", checker="", tested=""):
    """The page of a made-up run: the template, gone back to step 2 once and now waiting at step 3."""
    page = load_page()
    if page is None:
        return None, "page.py is missing"
    report = read("runs/TEMPLATE.md")
    report = re.sub(r"(?m)^- \*\*Now at:\*\* .*$", f"- **Now at:** {now}", report)
    report = re.sub(r"(?m)^- \*\*Checker:\*\* .*$", f"- **Checker:** {checker}", report)
    report = re.sub(r"(?m)^- \*\*Ways back taken:\*\* .*$", "- **Ways back taken:** the want is new: back to 2 (once)", report)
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
    html, reason = sample_page()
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
    if 'data-state="current"' not in card(html, 3)[:300]:
        return "the page does not mark the step the report says the run is at"
    return None


def s_back(text):
    if "it shows which way back was taken and what each pass did" not in status(text):
        return "the section does not say the flowchart shows which way back was taken"
    html, reason = sample_page()
    if reason:
        return reason
    for part in ("Pass 1", "fact-2-old", "Pass 2", "fact-2-new"):
        if part not in card(html, 2):
            return "a step that was done twice does not show what each pass did"
    if "Pass 1" not in card(html, 8) or "said in one breath&quot;</li>" not in card(html, 8):
        return "a step shown from an earlier pass loses its pass label, or a quote is cut at its semicolon"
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
    for words in ("artifact page", "one per run", "updated at every stop", "link", "text flowchart"):
        if words not in about:
            return f"the section does not say: {words}"
    html, reason = sample_page()
    if reason:
        return reason
    if not html.startswith("<!DOCTYPE html>") or "<title>" not in html or 'name="claude:search"' not in html:
        return "page.py does not build a complete page"
    if "**Page:**" not in read("runs/TEMPLATE.md"):
        return "the template has no place for the link of the run's page"
    return None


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
GAPS = ["#", "Gap", "Promise", "Found by", "Charlie accepted", "State"]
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
    rows = table_in("GAPS.md", GAPS)
    if not rows or len(rows) < 2:
        return "GAPS.md has no table with the columns: " + ", ".join(GAPS)
    for row in rows[1:]:
        if len(row) != len(GAPS) or not all(row):
            return "a gap has an empty or missing cell"
        if not re.match(r"(Claude|Checker|Charlie|Break script)\b", row[3]):
            return f"gap {row[0]} does not say who found it"
        if row[4] not in ("Not asked", "Accepted", "Refused"):
            return f"gap {row[0]} does not say whether Charlie accepted it"
        if not re.match(r"(Open|Closed)\b", row[5]):
            return f"gap {row[0]} is neither open nor closed"
    for path in reports():
        if path.name == "TEMPLATE.md":
            continue
        bodies, _reason = step_bodies(path.read_text(encoding="utf-8"))
        if bodies and "hole" in bodies[6].lower() and not any(path.stem in row[3] for row in rows[1:]):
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


def t2(_text):
    about = section(tests_file(), MUST)
    if "every break caught and no open gap" not in about or "is not asked about them" not in about:
        return "TESTS.md does not say what holds for a must-never-break promise and that Charlie is not asked about the gaps of the others"
    rows = {row[2]: row for row in (table_in("TESTED.md", TESTED) or [])[1:] if len(row) == len(TESTED)}
    for promise in marked():
        row = rows.get(promise)
        if not row:
            return f"TESTED.md has no row for the must-never-break promise: {promise[:60]}"
        some, _of, every = row[5].partition(" of ")
        if row[4] != "pass" or some != every or every == "0" or row[7] != "None":
            return f"a must-never-break promise does not have every break caught: {promise[:60]}"
        if row[8] != "None":
            return f"a must-never-break promise has an open gap: {promise[:60]}"
        named = next(f"{title}, {number}" for title, checks in GROUPS for number, (line, _c) in enumerate(checks, start=1) if line == promise)
        if any(len(gap) == len(GAPS) and gap[2] == named and gap[5].startswith("Open") for gap in (table_in("GAPS.md", GAPS) or [])[1:]):
            return f"a must-never-break promise has an open gap on the list of gaps: {promise[:60]}"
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
    for part in ("made-up-must", "120", "40", "The tests grew more than what they test"):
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


def said_ship(body):
    """True when the text quotes Charlie saying ship, and the quote does not refuse it."""
    return any(re.search(r"\bship\b", quote, re.I) and not re.search(r"\b(not|no|never|don'?t)\b", quote, re.I)
               for quote in re.findall(r'Charlie[^".\n]*"([^"\n]*)"', body))


def h2(text):
    rows = step_rows(text)
    if "ship" not in rows.get(7, [""] * 4)[1]:
        return "the steps table does not have Charlie say at step 7 whether to ship"
    holds = rows.get(10, [""] * 4)[3]
    if 'Nothing is shipped before Charlie says "ship" at step 7' not in holds or "stays with Charlie" not in holds:
        return "step 10 does not say that nothing is shipped before Charlie's ship and that merging stays with Charlie"
    if "asks whether to ship" not in status(text):
        return "the section on the status printout has no row at step 7 that asks whether to ship"
    if 'ships only on the word "ship"' not in status(text):
        return "the section does not say that a plain yes to the whole table never ships"
    if "before Charlie's \"ship\"" not in read("CLAUDE.md"):
        return "CLAUDE.md does not forbid a push before Charlie's ship"
    for name, bodies in shipped():
        if not said_ship(bodies[7]):
            return f"{name}: the run was shipped, and step 7 does not quote Charlie saying ship"
    return None


def h3(text):
    about = section(text, "The tools inside the steps")
    lines = [line for line in about.splitlines() if line.startswith("|")]
    for step, skill in (("5. Build", "/build-check"), ("6. Evidence", "/review"), ("10. Ship", "/gstack-ship")):
        if not any(step in line and skill in line for line in lines):
            return f"PRINCIPLES.md does not name the skill {skill} at step {step}"
    if "one table of decisions" not in about:
        return "PRINCIPLES.md does not say that a skill's questions go into the one table of decisions"
    if "Step 10 has no other route" not in about:
        return "PRINCIPLES.md does not say that nothing is shipped by another route than /gstack-ship"
    for name, bodies in shipped():
        if "/build-check" not in bodies[5] or "/review" not in bodies[6] or "/gstack-ship" not in bodies[10]:
            return f"{name}: the run was shipped, and its report does not say what each of the three skills found"
    return None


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
        ("At step 3 the promises are a table that marks each line as new, changed, unchanged or dropped, and a changed line shows its old wording.", s4),
        ("Each step in the flowchart shows what happened at that step in this run: the goal in Charlie's words, the promises, his yes, the tests and how they failed and passed, what was built, what the checker found, the verdict, the corrections and the cuts.", s_facts),
        ("After a way back, the flowchart shows which way back was taken and what each pass did.", s_back),
        ("The flowchart is an artifact page, one per run, updated at every stop, and the message gives its link. Where no artifact can be made, it is a text flowchart in chat.", s_page),
        ("A stop asks for at most four decisions; the number is a setting under the guardrails.", s6),
        ("The run report is still saved as a file, and Charlie is never asked to read it.", s7),
        ("Nothing shown to Charlie has a round number. A run is named by its goal, and there can be any number of runs.", s8),
    ]),
    ("What is tested", [
        ("One table shows every promise with the checks that prove it, their last result, and how each check was shown able to fail.", w1),
        ("A script breaks each promise on purpose, one break at a time, and the table shows how many of the breaks the checks caught.", w2),
        ("Everything the checks cannot see is on one list of gaps in the repo, in plain words, with who found it and whether Charlie accepted it. Nothing a checker finds is left only in a run report.", w3),
        ("A checker with a clean context reads the result at step 6, and once more after the last fix. When that second reading did not happen, the page says so.", w4),
        ("The page of a run has a part \"What is tested\" under the flowchart: three numbers (promises with a check, breaks caught, open gaps) and the table of promises and checks. It fills in at every stop, and Charlie judges it at step 7.", w5),
        ("At step 7 Claude proposes checks to cut or merge: a check that proves no promise, catches no break, or catches only what another check catches. At step 9 it makes the approved cuts and shows that as many breaks are caught as before.", w6),
    ]),
    ("The tests", [
        ("Charlie marks which promises must never break. All other promises are ordinary.", t1),
        ("Before Claude stops at step 6, a must-never-break promise has every break caught and no open gap. An ordinary promise may carry gaps, and Charlie is not asked about them.", t2),
        ("When new work makes an older check fail, Claude fixes the new work. An older check is changed or removed only when Charlie changes or drops the promise it guards, and the page lists every older check that changed in the run.", t3),
        ("A fault that Charlie finds and the checks missed becomes a failing check before it is fixed.", t4),
        ("The part of the page on tests opens with one verdict line and shows only the exceptions. The full table and the list of gaps stay in the repo for Claude. It also shows how much the tests grew in the run, and clean-up proposes merges when the tests grew more than what they test.", t5),
    ]),
    ("Shipping", [
        ("The loop has a tenth step, Ship, after the clean-up: Claude runs /gstack-ship, which pushes the run's own branch to the public GitHub repo and opens a pull request. Nothing is deployed anywhere else.", h1),
        ("Nothing is shipped before Charlie says \"ship\" at step 7, in a row next to the verdict. Merging the pull request stays with Charlie.", h2),
        ("Claude runs /build-check at step 5, /review at step 6 and /gstack-ship at step 10. A skill's questions go into the one table of decisions, and a shipped run's report says what each skill found.", h3),
    ]),
]


def main():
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
    sizes = ", ".join(f"{p.relative_to(ROOT).as_posix()} {len(p.read_text(encoding='utf-8').splitlines())}"
                      for p in files)
    print(f"\n{total - failed} of {total} promises pass. Lines per file: {sizes}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
