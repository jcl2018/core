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
    for n in range(1, 10):
        if f'"Step {n}: ' not in chart:
            return f"missing step {n} in the flowchart"
    for back in ("back to 4", "back to 2"):
        if back not in chart:
            return f"missing loop-back: {back}"
    for start, end in (("goal", "promises"), ("promises", "yes"), ("yes", "tests"), ("tests", "build"),
                       ("build", "evidence"), ("evidence", "real"), ("real", "cleanup"), ("real", "wrong")):
        if not re.search(rf"(?m)^\s*{start} --[^\n]*> {end}$", chart):
            return f"the flowchart has no arrow from {start} to {end}"
    return None


def p3(text):
    rows = {}
    for line in section(text, "The steps").splitlines():
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) == 4 and re.match(r"[1-9]\. ", cells[0]):
            rows[int(cells[0][0])] = cells
    for n in range(1, 10):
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
    body = re.sub(r"\b[1-9]\. ", "", body)  # a step label: "3. Yes"
    body = re.sub(r"\bsteps? [1-9](?:(?:, | and | to )[1-9])*", "", body, flags=re.I)  # "steps 4 to 6"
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
    """Step number -> section body, or a reason when the steps are not 1 to 9 in order."""
    steps = [(h, b) for h, b in parts(report) if h.startswith("Step ")]
    numbers = [int(m.group(1)) if (m := re.match(r"Step (\d+)\. ", h)) else 0 for h, _ in steps]
    for n in range(1, 10):
        if n not in numbers:
            return None, f"step {n} has no section"
    if numbers != list(range(1, 10)):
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
        if len(cells) == 4 and re.match(r"[1-9]\. ", cells[0]):
            rows[int(cells[0][0])] = cells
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
    if len(step_rows(text)) != 9:
        return "the steps table does not have nine steps"
    if len(re.findall(r"\[[1-9]\. [^\]]+\]", chart)) != 1:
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
    if count != 9:
        return None, f"the template has an 'In short' field in {count} of the nine steps"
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


def about_tests(text):
    return section(text, "What is tested")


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
        ("Every stop shows the whole loop as a flowchart: both lanes, all nine steps and every way back, with the finished steps and the current step marked.", s2),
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
