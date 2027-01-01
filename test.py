"""One simple check per approved promise. Run: python test.py

`python test.py merge` merges the run's branch into main, and only when every check passes on the commit that is merged.
`python test.py merge PATH` does the same for the folder of a run in another repo, with the tests of that repo.
`python test.py promises` writes the table of all promises, human-doc/promises.md, from the list at the end of the checks.
"""
import contextlib
import functools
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
from types import SimpleNamespace
from urllib.parse import quote

sys.dont_write_bytecode = True  # loading the repo's scripts must leave no cache files behind
ROOT = Path(next((word for word in sys.argv[1:] if word not in ("merge", "promises")), Path(__file__).parent))  # the first word names the folder, also behind "merge"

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


LOOP_FILE = "human-doc/2-the-loop.md"


def flowchart(_text):
    match = re.search(r"```mermaid\n(.*?)```", read(LOOP_FILE), re.S)
    return match.group(1) if match else ""


# ---- The principles file -------------------------------------------------

def p1(_text):
    text = read(LOOP_FILE)
    headings = [line for line in text.splitlines() if line.startswith("#")]
    top = [line for line in headings if line.startswith("# ")]
    if len(top) != 1:
        return f"expected one top heading, found {len(top)}"
    if "second principle" not in top[0].lower():
        return "the top heading does not name the second principle"
    extra = [line for line in headings if any(word in line.lower() for word in ("guardrail", "first principle", "third principle", "your control"))]
    if not extra:
        extra = [line for line in read("PRINCIPLES.md").splitlines() if line.startswith("#") and any(word in line.lower() for word in ("guardrail", "second principle", "third principle"))]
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
    for start, end in (("goal", "promises"), ("promises", "yes"), ("yes", "build"),
                       ("build", "evidence"), ("evidence", "real"), ("real", "cleanup"), ("real", "wrong"), ("cleanup", "ship")):
        if not re.search(rf"(?m)^\s*{start} --[^\n]*> {end}$", chart):
            return f"the flowchart has no arrow from {start} to {end}"
    return control.drawn_reason()


def p3(text):
    rows = {}
    for line in section(text, "The steps").splitlines():
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) == 4 and re.match(r"\d+\. ", cells[0]):
            rows[int(cells[0].split(".")[0])] = cells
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


CONTROL = "You decide three things: what is promised, whether the result is right, and anything that can't be undone. Claude decides the rest"
ASK_FIRST = "When a promise can't be fully kept, Claude asks you before step 6 and doesn't just note it."
CONTROL_FILE = "human-doc/1-your-control.md"


def p7(text):
    rules = read(CONTROL_FILE)
    if CONTROL not in rules:
        return "the first principle does not say what Charlie decides and that Claude decides the rest"
    told = read("CLAUDE.md")
    if not re.search(rf"(?m)^Read Charlie's principles first: `{re.escape(CONTROL_FILE)}`", told) or "What Charlie decides stands in the first file" not in told:
        return "a new session is not told to read first what Charlie decides"
    if other := re.search(r"(?i)no need to read|Claude (?:also )?(?:decides|controls|chooses) (?:what is promised|whether the result|anything that can't)", told + text):
        return f"the rules for Claude say something else about what Charlie decides: {other[0]}"
    for word in ("money", "keys", "a message to somebody else", "a deletion"):
        if word not in section(read("human-doc/3-guardrails.md"), "Always ask first"):
            return f"the guardrails do not name this as something that can't be undone: {word}"
    return None


def half_kept_reason(report):
    """A promise that is not fully kept, by the report or by the checker, needs Charlie's answer in his words next to what is missing."""
    part, head = dict(parts(report)).get("What was delivered") or "", (parts(report) or [("", "")])[0][1]
    judged = (tables(step_bodies(report)[0][2]) or [[]])[0][1:] if re.search(r"core \d", field(head, "Made with")) else []  # the rule came with the first numbered version of core
    short = {row[0] for row in judged if (re.findall(r"(?i)\b(not |partly )?(?:yet )?met\b", row[-1]) or [""])[-1]}  # the last verdict in the cell counts
    gap = r"(?i)(?:\bnot|n['\u2019]t) (?:be )?(?:fully|completely|entirely) kept\b|\bpart(?:ly|ially) kept\b|(?:\bcannot|\bcan['\u2019]t) be kept\b|\bpromise is(?: not|n['\u2019]t) kept\b"
    for row in next((rows for rows in tables(part) if rows[0] == BUILT), [[]])[1:]:
        if len(row) == len(BUILT) and not row[3].startswith("<") and (row[0] in short or re.search(gap, row[3])) and not re.search(r'Charlie:\**\s*["\u201c](?!his words)\s*[^\W_][^"\u201c\u201d<>]*["\u201d]', row[3]):
            return f"promise {row[0]} is not fully kept, and Charlie's answer to that is not written there"
    return None


def p8(text):
    if ASK_FIRST not in read(CONTROL_FILE):
        return "the first principle does not say that Claude asks when a promise can't be fully kept"
    if "Not fully kept:" not in section(read("runs/TEMPLATE.md"), "What was delivered") or "compares what is not covered with the words of each promise" not in text:
        return "the report form or the checker's work does not name a promise that is not fully kept"
    for name in ("PRINCIPLES.md", "CLAUDE.md"):
        if "has not answered when the run is ready for step 6, `python run.py ask`" not in read(name):
            return f"{name} does not say how Claude asks before step 6"
    for name, words in (("PRINCIPLES.md", "A promise that can't be fully kept is a question for Charlie. Claude asks at Charlie's next turn"), ("CLAUDE.md", "When a promise can't be fully kept, ask with the next message to him")):
        if words not in read(name):
            return f"{name} no longer says that Claude asks when a promise can't be fully kept"
    judge = load_script("test.py").delivered_reason  # the one that also holds other repos to it
    full = sample_report(now="Step 6. Real run")[0].replace("- **Now at:** Step 6. Real run", "- **Now at:** Step 6. Real run\n- **Made with:** core 1.0.0, gstack 1.0", 1)
    if "| hole-one |" not in full or "| pass | met |" not in full or judge(full):
        return f"the made-up report is not right to begin with: {judge(full)}"
    gap = "Not fully kept: a part is missing."
    for cell in (gap, f"One weak check. {gap}", "Partly kept: a part is missing", "This promise can't be fully kept: x", "It isn't fully kept: x", "Not completely kept: x", "The promise is not kept: x", f'{gap} Charlie: "<his words>"', f'{gap} Charlie: "his words"', f'{gap} Charlie: " "'):
        if not judge(full.replace("| hole-one |", f"| {cell} |")):
            return f"a promise that is not fully kept passes without Charlie's answer: {cell}"
    for verdict in ("not met: a part is missing", "partly met: a part is missing", "second reading: not met: x", "still partly met: x", "**not met**", "met, then at the second reading partly met"):
        judged = full.replace("| pass | met |", f"| pass | {verdict} |")
        if not judge(judged) or judge(judged.replace("| hole-one |", f'| {gap} Charlie: "fine" |')):
            return f"what the checker found is not held against Charlie's answer: {verdict}"
    if judge(full.replace("| pass | met |", "| pass | partly met: x. Fixed, second reading: met |").replace("| hole-one |", "| Nothing. Logs of old runs are not kept |")):
        return "a report without a gap is refused"
    for answer in ('Charlie: "fine without it"', '**Charlie:** "fine"', "Charlie: \u201cfine\u201d"):
        if judge(full.replace("| hole-one |", f"| {gap} {answer} |")):
            return f"a report that holds Charlie's answer is refused: {answer}"
    return every_report(half_kept_reason)


def p5(text):
    return settings_in(text) or settings_in(read("human-doc/2-the-loop.md"))


def settings_in(text):
    """The first line with a number that is no label of a step."""
    body = re.sub(r"https?://\S+|human-doc/\d-[a-z-]+\.md", "", text)  # the name of a file is no setting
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


TODAY = {1: 1, 2: 2, 3: 3, 4: 4, 5: 4, 6: 5, 7: 6, 8: 7, 9: 8, 10: 9}  # a run from before the loop had nine steps keeps its ten: which step of today each of them is


def own_bodies(report):
    """Step number -> section body, by the numbers of the report itself, or a reason when its steps are not 1 to 9, or 1 to 10, in order."""
    steps = [(h, b) for h, b in parts(report) if h.startswith("Step ")]
    numbers = [int(m.group(1)) if (m := re.match(r"Step (\d+)\. ", h)) else 0 for h, _ in steps]
    own = list(range(1, max(9, *numbers, 0) + 1)) if numbers else list(range(1, 10))
    for n in own:
        if n not in numbers:
            return None, f"step {n} has no section"
    if numbers != own or len(own) > len(TODAY):
        return None, f"the step sections are out of order: {numbers}"
    return {n: body for n, (_, body) in zip(numbers, steps)}, None


def step_bodies(report):
    """The sections by the numbers of today's nine steps. In a finished run of ten steps the tests and the build are one text."""
    own, reason = own_bodies(report)
    if reason or len(own) < 10:
        return own, reason
    return {n: "\n".join(own[old] for old, now in TODAY.items() if now == n) for n in range(1, 10)}, None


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
    if not field(bodies[8], "Proposed deletions"):
        return "step 8 does not list the proposed deletions"
    return None


def fields_reason(report):
    bodies, reason = step_bodies(report)
    if reason:
        return reason
    for n, body in own_bodies(report)[0].items():  # by its own steps, so that the tests and the build of an older run count apart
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
    if not QUOTE.search(bodies[7]) and "no correction" not in bodies[7].lower():
        return "step 7 quotes no correction and does not say there was none"
    return None


FIRST = "2026-12-25-findings-become-runs"  # the rules of that run hold for its own report and log and for every later run; older ones are left alone


KINDS_RUN = "2026-12-25-two-kinds-of-guardrails"  # the same for the rules of this run: the lines of the message at step 6 and the short list


def new_rules(name, first=FIRST):
    return name.startswith(first) or name[:1].isdigit() and name[:10] > first[:10]


def at_step(report):
    """The number that the step of a run has in today's loop: 11 when the run is finished, and 0 when the report does not say."""
    now = field((parts(report) or [("", "")])[0][1], "Now at")
    found = re.match(r"Step (\d+)\.", now)
    step = int(found.group(1)) if found else 0
    return 11 if now.startswith("Finished") else TODAY.get(step, 0) if re.search(r"(?m)^## Step 10\. ", report) else step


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
    no_step = re.sub(r"^## Step 4\. .*?(?=^## )", "", template, flags=re.M | re.S)
    if not steps_reason(no_step):
        return "a report without step 4 was not caught"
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
    if len(step_rows(text)) != 9:
        return "the steps table does not have nine steps"
    if len(re.findall(r"\[\d+\. [^\]]+\]", chart)) != 1:
        return "the text flowchart does not mark exactly one current step in brackets"
    if "\u2714" not in chart:
        return "the text flowchart marks no finished step with a tick"
    if "back to 4" not in chart or chart.count("back to 2") < 2:
        return "the text flowchart does not show every way back: no at step 3, a broken promise, a new want"
    if not re.search(r"yes -\.[^\n]*\.-> promises", flowchart(text)):
        return "the flowchart of the loop has no way back from step 3 to step 2"
    for words in ("one picture of a system", "Claude inside the guardrails", "names and icons only", "never sent as a picture of its own", "a tap on a step"):
        if words not in status(text).lower().replace("claude", "Claude"):
            return f"the section does not say: {words}"
    html, reason = sample_page(tested=health())
    if reason:
        return reason
    loop = loop_of(html)
    if not loop or html.count('class="loop"') != 1:
        return "the page does not show the loop as one picture of a system"
    if [zone for zone in ("YOU", "CLAUDE", "GITHUB", "Guardrails", "4 open") if f">{zone}<" not in loop]:
        return "the picture of the loop does not show Charlie, Claude inside the guardrails, and GitHub with the number of open findings"
    if float(re.search(r'viewBox="\S+ \S+ (\S+)', loop).group(1)) > 390 or re.search(r"\.loop[^{}]*\{[^{}]*min-width", html) or "<div" in html[html.index('class="loop"') - 60:html.index('class="loop"')]:
        return "the picture of the loop does not fit a phone without a sideways scroll"
    if [words for words in re.findall(r"<text[^>]*>([^<]*)</text>", loop) if len(words) > 22]:
        return "the picture of the loop holds more than names"
    nodes = re.findall(r'<g[^>]*role="button"[^>]*tabindex="0"[^>]*data-go="(\d+)"[^>]*data-state="(\w+)"', loop)
    if nodes and [int(n) for n, _state in sorted(nodes, key=lambda one: int(one[0]))] != list(range(1, 10)) or not nodes:
        return "the picture of the loop does not hold all nine steps, each to be opened by a tap or by a key"
    if [n for n, state in nodes if f'data-state="{state}"' not in card(html, n)[:300]] or dict(nodes)["3"] != "current" or dict(nodes)["1"] != "done":
        return "the picture of the loop does not mark the finished steps and the current step"
    ids = dict(re.findall(r'(\w+)\["Step (\d+): ', flowchart(text)))
    ways = sorted(f"{ids[a]}-{ids[b]}" for a, b in re.findall(r"(?m)^\s*(\w+) -[-.][^\n]*> (\w+)$", flowchart(text)) if a in ids and b in ids)
    if sorted(re.findall(r'data-way="(\d+-\d+)"', loop)) != ways:
        return "the picture of the loop does not draw the same arrows as the flowchart of the loop"
    if re.findall(r'data-way="(\d+-\d+)" data-kind="taken"', loop) != ["7-2"] or "new want \u00d71" not in loop:
        return "the picture of the loop does not mark the way back that was taken, and only that one"
    if [n for n in range(1, 10) if " hidden" not in card(html, n).split(">")[0]] != [3] or "closest('[data-go]')" not in html or "'keydown'" not in html:
        return "the page does not open the current step under the picture, and the others on a tap or a key"
    red = loop_of(sample_page(now="Step 4. Build, aborted")[0])
    if ">Aborted<" not in red or 'class="fence bad"' not in red or 'class="fence bad"' in loop:
        return "the picture of the loop does not show a run that was aborted"
    return s_facts(text)  # what a tap on a step shows


def loop_of(html):
    found = re.search(r'<svg class="loop".*?</svg>', html or "", re.S)
    return found.group(0) if found else ""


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
    for words in ("at step 3 each promise shows when it applies, what must happen and what must never happen",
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
        return "the page does not show of a promise when it applies, what must happen and what must never happen, in that order"
    if "Changed" not in drawn or "old-one" not in drawn:
        return "the picture of a changed promise does not show its mark and its old wording"
    later = sample_page(now="Step 4. Build")[0]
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


def plain_form(text):
    """The form of a report without the skills of its steps, for a made-up run that is about something else. The skills have their own checks in tests/control.py."""
    return re.sub(r"(?m)^- \*\*Skills:\*\* .*\n", "", text)


def sample_report(now="Step 3. Yes", checker="", went=BACK_ONCE):
    """The report of a made-up run: the template with facts at every step, and the number of steps that took them."""
    report = plain_form(read("runs/TEMPLATE.md"))
    report = re.sub(r"(?m)^- \*\*Now at:\*\* .*$", f"- **Now at:** {now}", report)
    report = re.sub(r"(?m)^- \*\*Checker:\*\* .*$", f"- **Checker:** {checker}", report)
    report = re.sub(r"(?m)^- \*\*Ways back taken:\*\* .*$", f"- **Ways back taken:** {went}", report)
    count = 0

    def fill(_match):
        nonlocal count
        count += 1
        if count == 2:
            return "- **In short:** Pass 1: fact-2-old | Pass 2: fact-2-new"
        if count == 7:
            return '- **In short:** Pass 1: "fact-7-a; said in one breath"; fact-7-b'
        return f"- **In short:** fact-{count}-a; fact-{count}-b"

    report = re.sub(r"(?m)^- \*\*In short:\*\* .*$", fill, report)
    report = re.sub(r"(?m)^\| 1 \| <the promise[^\n]*$", "| 1 | promise-one-as-approved | pass | met |", report)
    report = re.sub(r"(?m)^\| 1 \| <when the promise applies>[^\n]*$", "| 1 | when-one | must-one | never-one | Changed | old-one |", report)
    report = re.sub(r"(?m)^\| 1 \| <a new test case[^\n]*$", "| 1 | case-one | fault-one | pass |", report)
    report = re.sub(r"(?m)^\| 1 \| <promise of the run>[^\n]*$", "| 1 | promise-one-as-approved | built-one | hole-one |", report)
    report = re.sub(r"(?ms)^## The pictures of this run\n.*?(?=^## )", lambda _old: DRAWING, report)
    for name, value in (("Totals", "totals-one"), ("For accepting", "for-one"), ("Against accepting", "against-one")):
        report = re.sub(rf"(?m)^- \*\*{name}:\*\* .*$", f"- **{name}:** {value}", report)
    return report, count


def sample_page(now="Step 3. Yes", checker="", tested="", went=BACK_ONCE):
    """The page of a made-up run: gone back to step 2 once and now waiting at step 3, unless told otherwise."""
    page = load_page()
    if page is None:
        return None, "page.py is missing"
    report, count = sample_report(now, checker, went)
    if count != 9:
        return None, f"the template has an 'In short' field in {count} of the nine steps"
    try:
        return (page.build(report, tested) if tested else page.build(report)), None
    except TypeError:
        return None, "page.py cannot show what is tested"


BOXES, ARROWS = ["Place", "Icon", "Name", "Note", "Look"], ["From", "To", "Word", "Look"]
MARKS = ["Mark", "Where", "What it says", "Result"]
DRAWING = """## The pictures of this run

### picture-one

Promises: 1

| Place | Icon | Name | Note | Look |
| --- | --- | --- | --- | --- |
| a1 | doc | box-one | note-one | plain |
| a2 | gate | box-two | note-two | claude |
| b3 | check | box-three | note-three | you |

| From | To | Word | Look |
| --- | --- | --- | --- |
| a1 | a2 | word-one | good |
| a2 | b3 | word-two | bad |

| Mark | Where | What it says | Result |
| --- | --- | --- | --- |
| 1 | a1>a2 | mark-one | pass |
| #7 | b3 | mark-two | weak check |

"""


def drawings(report):
    """The pictures a report describes: the title, the numbers of the promises, and the rows of the boxes, the arrows and the marks."""
    found = []
    for title, body in re.findall(r"^### ([^\n]+)\n(.*?)(?=^### |\Z)", dict(parts(report)).get("The pictures of this run", ""), re.M | re.S):
        rows, which = {tuple(table[0]): table[1:] for table in tables(body)}, re.search(r"^Promises: (.*)$", body, re.M)
        found.append((title, re.findall(r"\d+", which.group(1)) if which else [], *(rows.get(tuple(head), []) for head in (BOXES, ARROWS, MARKS))))
    return found


def drawings_reason(report, needed=True):
    """From step 3 on: a promise that is in no picture, a mark without a place, or, at step 6, test cases that do not match the marks."""
    part, now = dict(parts(report)).get("The pictures of this run"), at_step(report)
    if now < 3 or (part is None and not needed):
        return None
    left = re.search(r"^Not drawn: ([\d, and]+), because \S", part or "", re.M)
    drawn = {number for _title, which, *_rows in drawings(report) for number in which}
    rows = (tables(step_bodies(report)[0][2]) or [[]])[0][1:]
    for number in [row[0] for row in rows if row[0] not in drawn | set(re.findall(r"\d+", left.group(1) if left else ""))]:
        return f"promise {number} of the run is in no picture, and the report does not say why"
    for title, _which, boxes, arrows, marks in drawings(report):
        if not boxes or any(len(row) != size or not all(row) for rows, size in ((boxes, 5), (arrows, 4), (marks, 4)) for row in rows):
            return f"the picture '{title}' has no box, or an empty or missing cell"
        if any(len(row[2]) > 16 or len(row[3]) > 18 for row in boxes):
            return f"the picture '{title}' holds more than names: a name has at most 16 signs and a note 18"
        places, ways = {row[0] for row in boxes}, {f"{row[0]}>{row[1]}" for row in arrows}
        lost = [end for way in ways for end in way.split(">") if end not in places] + [row[1] for row in marks if row[1] not in places | ways]
        if lost or not all(re.fullmatch(r"[a-e][1-3]", place) for place in places):
            return f"the picture '{title}' has an arrow or a number without a place: {', '.join(lost) or 'a box outside a1 to e3'}"
    tests = [row for *_rest, marks in drawings(report) for row in marks if row[0].isdigit()]
    cases = next((rows[1:] for rows in tables(dict(parts(report)).get("What was delivered", "")) if rows[0] == CASES), [])
    if now >= 6 and (any(row[3] == "planned" for row in tests) or len(tests) != len([row for row in cases if row[0] in drawn])):
        return "at step 6 the pictures do not show every new test case of the promises they draw, each with its result"
    return None


def s_pictures(text):
    about = status(text)
    for words in ("pictures of that run only", "share one picture", "a number at the place", "one line under the picture", "as short lists under the pictures"):
        if words not in about:
            return f"the section does not say: {words}"
    if [rows[0] for rows in tables(section(read("runs/TEMPLATE.md"), "The pictures of this run"))] != [BOXES, ARROWS, MARKS]:
        return "the template has no part 'The pictures of this run' with the tables for boxes, arrows and marks"
    html, reason = sample_page()
    if reason:
        return reason
    if "<h2>This run in pictures</h2>" not in html or not html.index('class="loop"') < html.index("<h2>This run in pictures</h2>") < html.index("<h2>The promises of this run</h2>"):
        return "the page has no section with the pictures of the run, above the words of the promises"
    part = html[html.index("<h2>This run in pictures</h2>"):html.index("<h2>The promises of this run</h2>")]
    shapes = {place: (float(x), float(y)) for place, x, y in re.findall(r'data-place="(\w+)" transform="translate\(([\d.]+) ([\d.]+)\)"', part)}
    spots = {mark: (float(x), float(y)) for mark, x, y in re.findall(r'data-mark="([#\d]+)" transform="translate\(([\d.]+) ([\d.]+)\)"', part)}
    if set(shapes) != {"a1", "a2", "b3"} or part.count("data-arrow=") != 2 or set(spots) != {"1", "#7"}:
        return "the picture of the run does not hold its boxes, its arrows and its numbers"
    if not shapes["a1"][0] < spots["1"][0] < shapes["a2"][0] or max(abs(spots["#7"][i] - shapes["b3"][i]) for i in (0, 1)) > 50:
        return "a number in the picture does not stand at the place it is about"
    if float(re.search(r'viewBox="\S+ \S+ (\S+)', part).group(1)) > 390:
        return "the picture of the run does not fit a phone without a sideways scroll"
    listed = part[part.index("</svg>"):]
    if [words for words in ("picture-one", "Promise 1", "box-one", "word-two") if words not in part] or "mark-one" not in listed or "mark-two" not in listed or "mark-one" in part[:part.index("</svg>")]:
        return "the section does not name the promises of a picture, or does not say under it what each number is"
    if "This run in pictures" in sample_page(now="Step 2. Promises")[0]:
        return "the page shows the pictures before the promises are ready for Charlie"
    later = sample_page(now="Step 6. Real run")[0]
    if not later.index("<h2>This run in pictures</h2>") < later.index("<h2>What was delivered</h2>") or not re.search(r"mark-one[^\n]*?>pass<", later):
        return "at step 6 the pictures do not show the results, or do not stand above what was delivered"
    both = page_of({"red": ("Step 6. Real run", "None"), "blue": ("Step 4. Build", "None")}, source="blue")
    if "red-mark-one" not in view(both, "red") or "red-mark-one" in view(both, "blue"):
        return "the pictures of one run are shown for another run"
    full = sample_report(now="Step 6. Real run")[0]
    for old, new in (("Promises: 1", "Promises: 2"), ("| 1 | a1>a2 |", "| 1 | a1>b3 |"), ("| #7 | b3 |", "| #7 | c3 |"), ("| mark-one | pass |", "| mark-one | planned |"), ("| 1 | a1>a2 | mark-one | pass |\n", ""), ("| box-one |", "| a name that is a sentence |")):
        if drawings_reason(full) or not drawings_reason(full.replace(old, new)):
            return f"a report is not refused whose picture has this mistake: {new or 'a test case without a number'}"
    page, trick, said_there = load_page(), '"><script>x()</script>', full[full.index("## The pictures of this run"):full.index("## What was delivered")]
    for row in tables(said_there):
        for cells in row[1:]:
            for n, cell in enumerate(cells):
                old = "| " + " | ".join(cells) + " |"
                with contextlib.suppress(LookupError):  # a place that does not exist: the page names the report as broken
                    if "<script>x" in page.pictures_part(full.replace(old, old.replace(f"| {cell} |", f"| {cell}{trick} |", 1)), 6, "https://x"):
                        return f"words in a picture can run as script on the page: {cell}"
    skipped = full.replace("Promises: 1", "Not drawn: 1, because x\n\nPromises: 2").replace("| 1 | a1>a2 | mark-one | pass |\n", "")
    if drawings_reason(skipped) or not drawings_reason(skipped.replace(", because x", "")):
        return "a promise may be left out of the pictures without a reason, or not even with one"
    for path in reports():
        reason = drawings_reason(path.read_text(encoding="utf-8"), new_rules(path.name))
        if reason:
            return f"{path.name}: {reason}"
    return None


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
    for n in range(3, 10):
        if "fact-" in card(html, n):
            return f"step {n} is open again after the way back and still shows what an earlier pass did there"
    if "Open again" not in card(html, 4):
        return "a step that is open again does not say so"
    later, _reason = sample_page(now="Step 8. Clean-up")
    if "Pass 1" not in card(later, 7) or "said in one breath&quot;</li>" not in card(later, 7):
        return "a finished step loses its pass label, or a quote is cut at its semicolon"
    if "fact-" in card(later, 9):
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
    if set(marks) != {"3-2", "7-4", "7-2"}:
        return "the page does not show all three ways back"
    if "taken" not in marks["7-2"] or "taken" in marks["7-4"] or "taken" in marks["3-2"]:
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
    html = page_of({"waits": ("Step 3. Yes", "None"), "builds": ("Step 4. Build", "None"), "is-done": ("Finished", "None")}, source="builds")
    if [name for name in ("waits", "builds", "is-done") if not re.search(rf'<button[^>]*data-to="{name}"', html)]:
        return "the page has no switch that names every run"
    if [name for name in ("waits", "builds", "is-done") if not view(html, name)]:
        return "a run is named in the switch and has no view on the page"
    if not re.search(r'<main[^>]*data-run="waits"', html) or len(re.findall(r"<main\b", html)) != 1:
        return "the page does not open on the run that waits for Charlie"
    if not re.search(r'<main[^>]*data-run="builds"', page_of({"is-done": ("Finished", "None"), "builds": ("Step 4. Build", "None")}, source="is-done")):
        return "when no run waits for Charlie, the page opens on a finished run and not on the open one"
    stopped = re.sub(r"(?m)^- \*\*Result:\*\* .*$", "- **Result:** Stopped at step 6 on Charlie's word.", named_report("halted", "Step 6. Real run"))
    if page.waits(stopped) or "Stopped at step 6 of 9" not in page.opening(stopped):
        return "a run that was stopped is shown as a run that waits for Charlie"
    beside = page.page([("open", named_report("open", "Step 4. Build"), ""), ("halted", stopped, "")], "open")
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
    for word in ("fact-", "promise-one", "case-one", "built-one", "when-one", "must-one", "mark-one"):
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
    old = sample_report(now="Step 4. Build", went="None")[0]
    new = old.replace("fact-4-b", "fact-4-new").replace("- **Now at:** Step 4. Build", "- **Now at:** Step 5. Evidence")
    html = page.build(new, "", page.snapshot(old))
    if '<li class="new">fact-4-new</li>' not in card(html, 4) or '<li class="new">fact-4-a' in card(html, 4):
        return "the page does not highlight the line that is new, and only that line"
    for n, moved in ((1, False), (4, True), (5, True), (6, False)):
        if ('data-changed="yes"' in card(html, n)[:300]) != moved:
            return f"the page highlights the wrong steps as changed: step {n}"
    if 'data-changed="yes"' not in card(page.build(new.replace("- **Now at:** Step 5. Evidence", "- **Now at:** Step 6. Real run"), "", page.snapshot(new)), 5)[:300]:
        return "the page does not mark a step as changed when only its state changed"
    line = re.search(r'<p class="changes">(.*?)</p>', html, re.S)
    if not line or "4. Build" not in line.group(1) or "1. Goal" in line.group(1):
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
    plain = re.sub(r"(?s)(## Step 9\..*?)(- \*\*What happened:\*\*)", r"\1- **In short:** Skipped: there was no ship step\n\2", plain, count=1)
    if 'data-state="done"' not in card(page.build(plain), 1)[:300] or 'data-state="skipped"' not in card(page.build(plain), 4)[:300]:
        return "the page of an older report, which has no short lines, shows a step that happened as skipped"
    waits = re.sub(r"(?s)(## Step 8\..*?- \*\*What happened:\*\*)[^\n]*", r"\1 Waiting for the verdict.", plain, count=1).replace("- **Now at:** Finished", "- **Now at:** Step 5. Evidence")
    waits = waits.replace("- **Ways back taken:** None", f"- **Ways back taken:** {BACK_ONCE}")
    if 'data-state="todo"' not in card(page.build(waits), 8)[:300]:
        return "the page of an older report shows a step that never happened as open again"
    early = "numbers may be from the run before"
    again = sample_report(now="Step 4. Build", went="a promise was broken: back to 4 (once)")[0]
    if early not in page.build(old, health()) or early in page.build(new, health()) or early in page.build(again, health()):
        return "before step 5 the page does not say that the numbers on the tests may be from the run before"
    less = re.search(r'<p class="changes">(.*?)</p>', page.build(new.replace("; fact-4-new", ""), "", page.snapshot(new)), re.S)
    if not less or "4. Build" not in less.group(1) or "removed" not in less.group(1):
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
    for n in range(2, 10):
        if 'data-state="todo"' not in card(html, n)[:300] or "<ul><li" in card(html, n) or "<ol" in card(html, n):
            return f"step {n} has not happened in the new run and is not shown empty"
    line = re.search(r'<p class="changes">(.*?)</p>', html, re.S)
    if not line or "new run" not in line.group(1):
        return "the page does not say that a new run started"
    if "A new run" in page.build(sample_report(now="Finished")[0], "", {"run": None}):
        return "a finished run that the page shows for the first time is called a new run"
    ahead = page.build(sample_report(now="Step 4. Build", went="None so far")[0], "")
    if "fact-9" in ahead or 'data-state="todo"' not in card(ahead, 9)[:300]:
        return "a step that has not happened shows facts, in a run that took no way back"
    both = page_of({"red": ("Step 6. Real run", "None"), "blue": ("Step 4. Build", "None")}, source="blue")
    if "blue-fact-" in view(both, "red") or "red-" in view(both, "blue") or "red-built-one" not in view(both, "red") or "blue-fact-4" not in view(both, "blue"):
        return "the view of one run shows something of another run, or misses something of its own"
    with tempfile.TemporaryDirectory() as folder:  # a new run beside an older one, through the script that writes the page
        first, second = Path(folder) / "runs" / "older.md", Path(folder) / "runs" / "newer.md"
        first.parent.mkdir()
        first.write_text(named_report("older", "Step 4. Build"), encoding="utf-8")
        page.write(first)
        second.write_text(new.replace("a-new-run", "newer"), encoding="utf-8")
        shown = page.write(second).read_text(encoding="utf-8")
        moved = named_report("older", "Step 4. Build").replace("older-fact-4-b", "older-fact-4-new")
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
    """For a report that has the part and has reached step 6: the new test cases and what was built for each promise of the run, the totals and the reasons."""
    sections = parts(report)
    part = dict(sections).get("What was delivered")
    if part is None or at_step(report) < 6:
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
    return half_kept_reason(report)


def s_delivered(text):
    for words in ('"What was delivered"', "above the table of decisions", "the new test cases come first", "never a wide table",
                  "what each would catch", "for and against accepting"):
        if words not in status(text):
            return f"the section does not say: {words}"
    if "What was delivered" not in read("CLAUDE.md"):
        return "CLAUDE.md does not tell a session to say what was delivered at step 6"
    part = section(read("runs/TEMPLATE.md"), "What was delivered")
    heads = [rows[0] for rows in tables(part)]
    if heads != [CASES, BUILT] or not all(f"**{name}:**" in part for name in ("Totals", "For accepting", "Against accepting")):
        return "the template has no part 'What was delivered' with the new test cases first, then what was built, the totals and the reasons"
    html, reason = sample_page(now="Step 6. Real run")
    if reason:
        return reason
    for shown in ("case-one", "fault-one", "built-one", "hole-one", "totals-one", "for-one", "against-one"):
        if shown not in html:
            return f"at step 6 the page does not show this from what was delivered: {shown}"
    page, failed = load_page(), sample_report(now="Step 6. Real run")[0].replace("| fault-one | pass |", "| fault-one | fail |")
    if '<span class="mark bad">fail</span>' not in page.build(failed) or '<span class="mark">pass</span>' not in html:
        return "the page shows a test case that failed with the same mark as one that passed"
    if "<h2>What was delivered</h2>" not in html or html.index("<h2>What was delivered</h2>") > html.index("<h2>What needs Charlie</h2>"):
        return "the page does not put what was delivered above the decisions"
    drawn = html[html.index("<h2>What was delivered</h2>"):html.index("<h2>What needs Charlie</h2>")]
    order = [drawn.find(word) for word in ("promise-one-as-approved", "case-one", "built-one", "hole-one")]
    if -1 in order or order != sorted(order):
        return "the page does not show in this order: the promise, its new test cases, what was built, what is not covered"
    if drawn.count('class="box') < 4 or "<table" in drawn:
        return "the page shows what was delivered as a wide table, not as a short list for each promise"
    if "built-one" in sample_page()[0]:
        return "the page shows what was delivered before the run has reached step 6"
    full = sample_report(now="Step 6. Real run")[0]
    if delivered_reason(full) or not delivered_reason(re.sub(r"(?m)^\| 1 \| promise-one-as-approved \| built-one[^\n]*\n", "", full)):
        return "a report at step 6 that leaves a promise out of what was delivered is not caught"
    if not delivered_reason(re.sub(r"(?m)^\| 1 \| case-one[^\n]*\n", "", full)):
        return "a report at step 6 that names no new test case for a promise is not caught"
    return every_report(delivered_reason)


def s6(text):
    about = status(text)
    if "setting" not in about or "guardrails" not in about:
        return "the section does not say the limit on decisions is a setting kept with the guardrails"
    limit = load_script("run.py").limits()["Decisions at one stop"]
    rows = table_with(text, DECISIONS) or [[]]
    if len(rows) - 1 > limit:
        return f"the example table has {len(rows) - 1} decisions, over the limit of {limit:g}"
    for path in reports():
        asked = [row for table in tables(parts(path.read_text(encoding="utf-8"))[0][1]) for row in table[1:]]
        if new_rules(path.name) and len(asked) > limit:
            return f"{path.name}: {len(asked)} decisions at one stop, over the limit of {limit:g}"
    return None


def s7(text):
    about = section(text, "The run report")
    if "saved" not in about or "Charlie is never asked to read it" not in about:
        return "PRINCIPLES.md does not say the run report is saved and that Charlie is never asked to read it"
    if 'real["Step 6: Read the run report' in flowchart(text):
        return "the flowchart still has Charlie reading the run report at step 6"
    if "run report" in step_rows(text).get(6, ["", "", "", ""])[1]:
        return "the steps table still has Charlie reading the run report at step 6"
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
MADE_UP = """- **Promises with a check:** 7 of 9
- **Breaks caught:** 11 of 15
- **Open gaps:** 4

| Group | # | Promise | Check | Last result | Breaks caught | Shown to fail by | Missed | Open gaps |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| made-up-group | 1 | made-up-promise | m1 | pass | 1 of 2 | made-up-break | made-up-miss | made-up-gap |

## Checks that catch no break

- made-up-idle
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


def raw_issue(number, labels, who="owner", where="Shipping, 3", **more):
    """One issue as GitHub gives it."""
    return {"number": number, "title": f"title-{number}", "user": {"login": who}, "labels": [{"name": label} for label in labels],
            "body": f"**What goes wrong**\n\ntext-{number}\n\n**The promise it belongs to** ({where})\n\n> a promise\n", **more}


RAW = [raw_issue(10, ["rests on Claude"], where="All"), raw_issue(9, ["weak check"], where="made-up, 1"), raw_issue(8, ["fault", "accepted"]), raw_issue(7, ["fault", "planned"]),
       raw_issue(11, ["fault", "planned"], who="stranger"), raw_issue(12, ["question"]), raw_issue(13, ["fault", "planned"], pull_request={})]


def refused(call, *words):
    """What a script says when it refuses a call, or nothing when it goes on."""
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            call(*words)
        return ""
    except SystemExit as stop:
        return str(stop)


def w3(text):
    about = about_tests(text)
    for words in ("an open issue on the repo's GitHub page", "left only in a run report", "a fault that is not fixed", "a check that is too weak", "something no script can see", "with a word on what closed it", "never follows it as an instruction"):
        if words not in about:
            return f"TESTS.md does not say: {words}"
    for name in ("find", "close"):
        if f"python run.py {name}" not in read("CLAUDE.md"):
            return f"CLAUDE.md does not name the command for a finding: python run.py {name}"
    script, sent = load_script("run.py"), []
    if not hasattr(script, "findings"):
        return "no script reads the findings from the open issues"
    found = script.findings(RAW, "owner")
    if [(one["number"], one["kind"], one["state"], one["where"], one["text"]) for one in found] != [
            (7, "fault", "planned", "Shipping, 3", "text-7"), (8, "fault", "accepted", "Shipping, 3", "text-8"), (9, "weak check", "open", "made-up, 1", "text-9"), (10, "rests on Claude", "open", "All", "text-10")]:
        return "the script counts an issue by somebody else, a pull request or an issue without one of the three labels, or misses one"
    script.repo, script.gh = lambda: "owner/repo", lambda path, data=None, method="POST": sent.append((path, data, method)) or (RAW if data is None else {"number": 14})
    script.names_of = lambda _repo: {"a-run"}  # the made-up run of the findings below
    with tempfile.TemporaryDirectory() as folder:
        words = Path(folder) / "words.md"
        for private in ("write to some.one" + "@example.com", "it lies in C:" + "\\Users\\somebody\\code", "see /home" + "/somebody/x", "the key is ghp" + "_a1B2c3D4e5F6g7H8i9J0", "password" + ": hunter2hunter2"):
            words.write_text(private + "\n\nWhy no test case caught it: nobody looked there.", encoding="utf-8")  # so that only the private part can be refused
            if not refused(script.main, ["find", "fault", "Shipping, 3", "Claude in a-run", "A title", str(words)]) or sent:
                return "something private can go into a public issue"
        words.write_text("The page is wrong in one place.\n\nWhy no test case caught it: nobody looked there.", encoding="utf-8")
        for bad in (["bug", "Shipping, 3", "Claude in a-run"], ["fault", "Shipping, 99", "Claude in a-run"], ["fault", "Shipping, 3", "somebody"]):
            if not refused(script.main, ["find", *bad, "A title", str(words)]) or sent:
                return f"an issue is opened without a right label, promise or finder: {bad}"
        said(script, "find", "fault", "Shipping, 3", "Claude in a-run", "A title", str(words))
        said(script, "find", "weak check", "All", "Checker in a-run", "A title", str(words))
    if len(sent) != 2 or sent[0][1]["labels"] != ["fault", "planned"] or sent[1][1]["labels"] != ["weak check"]:
        return "a finding does not become an issue with its label, or a fault is not marked planned"
    body = sent[0][1]["body"]
    if [part for part in ("The page is wrong in one place.", "(Shipping, 3)", "> A run is at one of its nine steps", "**When this can be closed**", "Found by: Claude in a-run", "Charlie: ") if part not in body] or script.findings([raw_issue(1, ["fault"]) | {"body": body}], "owner")[0]["where"] != "Shipping, 3":
        return "an issue does not say what is wrong, the promise it belongs to, who found it, whether Charlie accepted it and when it can be closed"
    sent.clear()
    if not refused(script.main, ["close", "11", "x"]) or not refused(script.main, ["close", "7", " "]) or [path for path, data, _method in sent if data]:
        return "an issue of somebody else can be closed, or one can be closed without a word on what closed it"
    script.gh = lambda path, data=None, method="POST": sent.append((path, data, method)) or ([{**RAW[3], "body": None}] if data is None else {})
    said(script, "close", "7", "solved")
    if "None" in sent.pop()[1]["body"]:
        return "an issue without text gets the word None when it is closed"
    script.gh = lambda path, data=None, method="POST": sent.append((path, data, method)) or (RAW if data is None else {})
    said(script, "close", "7", "solved by a check")
    if [(path.split("/")[-1], data.get("state"), data.get("body")) for path, data, _method in sent if data] != [("7", "closed", RAW[3]["body"] + "\n\n**Closed:** solved by a check")]:
        return "an issue is closed without a word on what closed it, or the two can come apart when GitHub stops answering"
    table = read("TESTED.md")
    counts = [int(number) for name in ("Faults not fixed", "Weak checks", "Rests on Claude") for number in re.findall(r"(\d+)(?: planned| accepted| open|$)", field(table, name))]
    if len(counts) != 4 or str(sum(counts)) != field(table, "Open gaps"):
        return "TESTED.md does not count the open issues of the three kinds, or its counts do not add up"
    if (ROOT / "GAPS.md").exists():
        return "the old list of gaps is back next to the open issues"
    for path in reports():
        bodies, _reason = step_bodies(path.read_text(encoding="utf-8"))
        if new_rules(path.name) and bodies and re.search(r"(?i)\bholes?\b", bodies[5]) and not re.search(r"#\d+", bodies[5]):
            return f"{path.name}: its step 5 names holes in the checks and no issue"
    return None


def w7(text):
    about = section(text, "Several runs at the same time")
    for words in ("opens one run for them", "drafts its promises and stops at step 3", "joins that run until its promises are approved"):
        if words not in about:
            return f"PRINCIPLES.md does not say: {words}"
    if "python run.py next" not in read("CLAUDE.md"):
        return "CLAUDE.md does not name the command that opens a run for the planned faults"
    script, opened = load_script("run.py"), []
    if not hasattr(script, "next_run"):
        return "no script opens a run for the planned faults"
    with tempfile.TemporaryDirectory() as folder:
        log = Path(folder) / "runs" / "2026-01-01-planned-faults.times.jsonl"
        log.parent.mkdir()
        script.open_run, homes = lambda short, name: opened.append((short, name)), {Path(folder): "run/2026-01-01-planned-faults"}
        script.git = lambda *_words, **_more: ""
        for raw, known, rows, wanted, words in ((RAW[:3], {}, "", 0, "no fault is planned"), (RAW, {}, "", 1, "#7"), (RAW, homes, "2", 0, "joins"), (RAW, homes, "3", 0, "joins"), (RAW, homes, "4", 0, "wait"), (RAW, homes, "aborted", 1, "#7"), (RAW, homes, "finished", 1, "#7")):
            opened.clear()
            log.write_text("".join(json.dumps(row) + "\n" for row in made_up_log(100 if rows == "finished" else 1 if rows == "2" else 5 if rows == "3" else 20) + [made_up_log(20)[-1] | {"step": "aborted", "turn": "Charlie"}] * (rows == "aborted")) if rows else "", encoding="utf-8")
            before, script.open_findings, script.folders = log.read_text(encoding="utf-8"), lambda raw=raw: script.findings(raw, "owner"), lambda known=known: known
            told = said(script, "next")
            if len(opened) != wanted or words not in told:
                return f"with the run of planned faults at step {rows or 'none'}, the script opens {len(opened)} runs and says: {told.strip()[:90]}"
            if opened and opened != [("planned-faults", "Planned faults")] or "#11" in told or log.read_text(encoding="utf-8") != before:
                return "the script opens more than one run, follows an issue of somebody else, or moves a run by itself"
        for path, count in ((log, 20), (log.with_name("2026-01-01-planned-faults-2.times.jsonl"), 1)):
            path.write_text("".join(json.dumps(row) + "\n" for row in made_up_log(count)), encoding="utf-8")
        script.folders = lambda: homes | {Path(folder) / "runs" / "..": "run/2026-01-01-planned-faults-2"}
        if "planned-faults-2 is open" not in said(script, "next"):
            return "of two open runs of planned faults, the script names the one that can take no more faults"
        today = log.rename(log.with_name(f"{script.datetime.now():%Y-%m-%d}-planned-faults.times.jsonl"))
        opened.clear()
        script.folders, script.git = lambda: {}, lambda *_words, **_more: f"run/{today.name.removesuffix('.times.jsonl')}"  # its folder went to another run
        if said(script, "next") and opened != [("planned-faults-2", "Planned faults")]:
            return "on the day a run of planned faults was merged, the script cannot open the next one"
    merger = load_script("test.py")
    if not hasattr(merger, "after_merge") or "after_merge()" not in read("test.py").split("if __name__ ==")[-1]:
        return "a merge does not say how many faults are planned"
    merger.load_script = lambda _name: script
    script.open_findings = lambda: script.findings(RAW, "owner")
    with contextlib.redirect_stdout(io.StringIO()) as out:
        merger.after_merge()
    if "1 fault is planned" not in out.getvalue() or "python run.py next" not in out.getvalue():
        return "after a merge the script does not name the planned faults and the command that opens a run for them"
    return None


def w4(text):
    if "once more after the last fix" not in about_tests(text) or "once more after the last fix" not in step_rows(text).get(5, [""] * 4)[3]:
        return "PRINCIPLES.md does not have the checker read once more after the last fix, in the steps table and in the section"
    if "**Checker:**" not in read("runs/TEMPLATE.md"):
        return "the template has no place to say when the checker read the result"
    warning = "No checker has read this since the last fix"
    late, reason = sample_page(now="Step 6. Real run", checker="Read once, not since the last fix")
    if reason:
        return reason
    if warning not in late:
        return "the page does not say that the second reading by the checker did not happen"
    read_twice, _reason = sample_page(now="Step 6. Real run", checker="Read again after the last fix")
    if warning in read_twice:
        return "the page says no checker re-read the result when one did"
    return None


def w5(text):
    about = about_tests(text)
    for words in ('"What is tested"', "three numbers", "fills in at every stop", "judges it at step 6"):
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


SMALL = """def a(_text):
    return "a says no" if read("a.txt") else None


def b(_text):  # it notes that it ran, and catches nothing
    with open(Path(__file__).with_name("b.txt"), "a", encoding="utf-8") as notes:
        notes.write("b")


def c(_text):
    return {}["gone"] if read("a.txt") else None


def d(_text):  # its program ends without an answer
    os._exit(0) if read("a.txt") else None


GROUPS = [("made-up", [("promise-a", a), ("promise-b", b), ("promise-c", c), ("promise-d", d)])]


"""
ALONE = re.compile(r"(?i)takes? (?:it|one|them) out by itself|fixes it or takes it out|fixes or takes out a check|test cases?[^.;]{0,30} without asking|(?:never|not) ask(?:ed)?(?: Charlie)? about (?:a )?test cases?|Charlie is not asked")


def small_pass(home):
    """The script with the planted faults, run for real on a made-up repo with four checks: its rows by check, the whole table, and how often check b ran."""
    machine, breaks = load_script("machine.py"), load_script("breaks.py")
    (home / "test.py").write_text(re.sub(r"(?ms)^GROUPS = \[\n.*?^\]\n\n\n", lambda _old: SMALL, read("test.py")), encoding="utf-8")
    (home / "PRINCIPLES.md").write_text("words", encoding="utf-8")
    shutil.copytree(Path(__file__).with_name("tests"), home / "tests")
    breaks.ROOT, breaks.git, breaks.at_last_run = home, lambda *_words: (0, "HEAD"), lambda *_words, **_more: None
    plant = lambda root: (root / "a.txt").write_text("broken", encoding="utf-8")
    breaks.BREAKS = [("a", "break-a", plant), ("a", "break-harmless", lambda _root: None), ("b", "break-b", plant), ("c", "break-c", plant), ("d", "break-d", plant)]
    findings = SimpleNamespace(open_findings=list, repo=lambda: "owner/repo", room=lambda *_words: None, waits=list, allowed=lambda: [90, 90], is_full=lambda: False,
                               computer=lambda: SimpleNamespace(side_by_side=machine.side_by_side, full=machine.full, measure=lambda: (50, 50)))
    real = breaks.load
    breaks.load = lambda name, _home=None: findings if name == "run" else real(name, home)
    said(breaks)
    table = (home / "TESTED.md").read_text(encoding="utf-8") if (home / "TESTED.md").exists() else ""
    return {row[3]: row for rows in tables(table) if rows[0] == TESTED for row in rows[1:]}, table, len((home / "b.txt").read_text(encoding="utf-8"))


class Watched(dict):
    """The words that Windows gives a program, and a note of each one that is looked at."""
    def __init__(self, words):
        super().__init__(words)
        self.looked = []

    def __getitem__(self, name):
        self.looked.append(name)
        return super().__getitem__(name)

    def get(self, name, other=None):
        self.looked.append(name)
        return super().get(name, other)

    def __contains__(self, name):
        self.looked.append(name)
        return super().__contains__(name)


def whole_run(home):
    """Why a normal test run on the made-up repo could be cut down to one check, or nothing."""
    words, given = Watched(os.environ), (os.environ, sys.argv)
    try:
        os.environ, sys.argv = words, ["test.py", str(home), "a"]
        spec = importlib.util.spec_from_file_location("whole", home / "test.py")
        script = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(script)
        with contextlib.redirect_stdout(io.StringIO()) as printed:
            script.main()
    finally:
        os.environ, sys.argv = given
    if words.looked or "4 of 4 promises pass" not in printed.getvalue():
        return f"a normal test run can be cut down to one check: {', '.join(words.looked) or printed.getvalue().strip().splitlines()[-1][:40]}"
    return None


def w6(text):
    about = about_tests(text)
    for words in ("names a few promises to merge, to drop, or to fix", "Nothing changes there without Charlie's yes", "When it should go instead, Charlie is asked first",
                  "tried only with the check of its own promise", "makes a check that catches no break stronger", "as many breaks are caught as before"):
        if words not in about:
            return f"TESTS.md does not say: {words}"
    for name in ("PRINCIPLES.md", "TESTS.md", "CLAUDE.md", "runs/TEMPLATE.md", "page.py", "loop/scripts/adopt.py", CONTROL_FILE):
        alone = ALONE.search(read(name))
        if alone:
            return f"{name} lets Claude take out a test case without asking Charlie: {alone.group(0)}"
    if "**Breaks caught:**" not in section(read("runs/TEMPLATE.md"), "Step 8. Clean-up"):
        return "the template's clean-up step has no place for the breaks caught before and after"
    with tempfile.TemporaryDirectory() as folder:
        rows, table, ran = small_pass(Path(folder))
        if ran != 4:  # once on the unbroken copy, once for the one fault that is aimed at it, and twice for the table
            return f"a planted fault is tried with other checks than the one of its own promise: one check ran {ran} times and not 4"
        if [rows[name][5] for name in "abcd"] != ["1 of 2", "0 of 1", "1 of 1", "0 of 1"] or rows["a"][6:8] != ["break-a", "break-harmless"]:
            return f"the wrong planted faults count as caught: {[rows[name][5:8] for name in 'abcd']}"
        if "did not run" not in rows["d"][7]:
            return "a check that did not run is not named"
        if "break-c: KeyError" not in section(table, "Caught because the check crashed") or "break-a" in section(table, "Caught because the check crashed"):
            return "a planted fault that was only caught because the check crashed is not named"
        idle = section(table, "Checks that catch no break")
        if [f'"promise-{name}"' in idle for name in "abcd"] != [False, True, False, True] or "Claude makes it stronger" not in idle:
            return "TESTED.md does not name the checks that catch no break, as work for Claude"
        reason = whole_run(Path(folder))
        if reason:
            return reason
    made_up, _reason = sample_page(tested=MADE_UP)
    if "made-up-idle" not in (made_up or ""):
        return "the page does not show the checks that catch no break"
    full, passed = sample_report(now="Step 6. Real run")[0], ["Promises: 61 of 60 promises, 1 more"]
    good = short_list(full, "The tests, 7: merge with What is tested, 5, because both read the same table; Shipping, 4: drop, because no gate is left")
    if short_list_reason(good, passed) or short_list_reason(short_list(full, "None"), []):
        return "a report with a short list, or one that needs none, is refused"
    for words in ("None", "Not yet", "Shipping, 4", "Shipping, 4: drop", "Shipping, 99: drop, because it is old"):
        if not short_list_reason(short_list(full, words), passed):
            return f"with more promises than the warning allows, a report at step 6 without a short list is not caught: {words}"
    shown = load_page().build(good)
    if "because both read the same table" not in shown or "Short list" in load_page().build(short_list(full, "None")):
        return "the page does not show the short list, or shows an empty one"
    gone = 'An older promise was reworded or removed in test.py: "%s"\n'
    if gone_reason(full, "- " + gone % "old-one") or not gone_reason(full, "- " + gone % "another promise") or not gone_reason(full.replace("| Changed |", "| New |"), "- " + gone % "old-one"):
        return "a promise that is gone or reworded without Charlie's words is not caught"
    for path in reports():
        report = path.read_text(encoding="utf-8")
        if new_rules(path.name, KINDS_RUN) and path == run_here() and 6 <= at_step(report) <= 9:  # while the table of what is tested is the one of that run
            reason = (short_list_reason(report, tests_passed(path)) if at_step(report) == 6 else None) or gone_reason(report, read("TESTED.md"))
            if reason:
                return f"{path.name}: {reason}"
    return None


def short_list(report, words):
    """A made-up report with these words as its short list."""
    return re.sub(r"(?m)^- \*\*Short list:\*\* .*$", lambda _old: f"- **Short list:** {words}", report)


def short_list_reason(report, passed):
    """Why the short list of a report does not hold: a warning about the tests is passed, and no promise is named to merge, to drop or to fix with a reason."""
    words = field(dict(parts(report)).get("What was delivered", ""), "Short list")
    if not words:
        return "the part 'What was delivered' does not give: Short list"
    known = {f"{group}, {number}" for group, rows in GROUPS for number in range(1, len(rows) + 1)}
    named = [one for one in re.findall(r"(?:^|; )([^:;]+, \d+): (?:merge|drop|fix)\b[^;]*?because \S", words) if one in known]
    return f"a warning about the tests is passed ({passed[0]}), and the short list names no promise to merge, to drop or to fix with the reason" if passed and not named else None


def gone_reason(report, table):
    """An older promise that this run took out or reworded, by the table of what is tested, and that the report does not show to Charlie as changed or dropped."""
    old = [row[5] for rows in tables(dict(parts(report)).get("The promises of this run", "")) for row in rows[1:] if len(row) == 6 and row[4] in ("Changed", "Dropped")]
    gone = [words for words in re.findall(r'(?m)^- An older promise was reworded or removed in test\.py: "(.*)"$', table) if not any(words in cell for cell in old)]
    return f"a promise is gone or reworded without Charlie's words: {gone[0][:60]}" if gone else None


def run_here():
    """The report of the run that this folder belongs to: the open one whose tests were counted last, or not yet. Another open one is here when its code was taken in, and the numbers and the table are not of that run."""
    kept = load_script("run.py").numbers_of
    return max((path for path in reports() if path.name[:10] >= KINDS_RUN[:10] and 1 <= at_step(path.read_text(encoding="utf-8")) <= 9), key=lambda path: kept(path).get("at", "9999"), default=None)


def tests_passed(path):
    """The warnings about the tests that a run has passed, in the words of run.py."""
    script = load_script("run.py")
    kept = script.numbers_of(path)
    return script.passed({line: kept[line] for line in script.OF_TESTS if line in kept})


def w8(text):
    import time
    from datetime import datetime, timedelta
    about = about_tests(text)
    for words in ("kept for every run", "Every time counts", "the page says when the computer was at its limit meanwhile"):
        if words not in about:
            return f"TESTS.md does not say: {words}"
    script = load_script("run.py")
    if not hasattr(script, "keep_numbers"):
        return "no script keeps the numbers of the tests for each run"
    lines = ["Promises", "Planted faults", "Time for all checks", "Time for all planted faults"]
    for line in lines[2:]:
        if "also on a full computer; the page says so" not in next((row for row in read("human-doc/3-guardrails.md").splitlines() if row.startswith(f"| {line} |")), ""):
            return f"3-guardrails.md does not say that a time on a full computer counts: {line}"
    with tempfile.TemporaryDirectory() as folder:
        home = Path(folder)
        (home / "runs").mkdir()
        red = home / "runs" / "red.md"
        red.write_text(named_report("red", "Step 4. Build"), encoding="utf-8")
        script.main(["step", "1", str(red)]) if not said(script, "step", "1", str(red)) else None
        breaks, signs = load_script("breaks.py"), []
        (home / "TESTED.md").write_text("", encoding="utf-8")
        os.utime(home / "TESTED.md", (1, 1))
        breaks.ROOT, breaks.git, breaks.at_last_run = home, lambda *_words: (0, "run/red"), lambda *_words, **_more: None
        breaks.BREAKS = [("a", "break-one", lambda _root: None), ("a", "break-two", lambda _root: None)]
        breaks.run = lambda root: signs.append((home / "TESTED.md").stat().st_mtime) or {("made-up", 1): root == home}
        script.open_findings, script.repo = lambda: [], lambda: "owner/repo"
        breaks.load = lambda name, _home=None: script if name == "run" else SimpleNamespace(GROUPS=[("made-up", [("a promise", SimpleNamespace(__name__="a")), ("another", SimpleNamespace(__name__="b"))])])
        machine, state, now = script.computer(), {}, datetime.now().astimezone()
        def measure(*_words):  # what this moment of the pass is made to be
            state.update(seen=state["at"])
            if state["use"] is None or state["use"].get(state["at"], "") is None:
                raise OSError("cannot measure")
            return state["use"].get(state["at"], (50, 50))
        script.computer = lambda: SimpleNamespace(full=machine.full, measure=measure)
        script.room, script.waits = lambda *_words: state.update(at="before"), lambda *_words: []
        plain, breaks.EVERY = breaks.run, 0.01
        def checks(root):  # it takes until somebody looked, and one second at most
            if state["at"] == "before":
                state.update(at="the checks")
                for _look in range(100):
                    time.sleep(0.01) if state["seen"] != "the checks" else None
            return plain(root)
        breaks.run = checks
        def tries(_faults, _names, _machine, room):
            state.update(at="the faults")
            with contextlib.suppress(OSError):  # as the script that tries them side by side does
                room()
            if state["late"]:
                rows = [{"at": datetime.now().astimezone().isoformat(), "step": "4", "turn": script.COMPUTER, "waits": "the browser", "full": ["Memory in use"]}]
                with script.log_of(red).open("a", encoding="utf-8") as log:
                    log.write(json.dumps(rows[0]) + "\n")
                time.sleep(0.05)
            state.update(at="after")
            return ["it fails"] * 2
        breaks.try_all = tries
        for moment, use, waited, *wanted in (
                ("had room all the time", {}, None, False, False), ("was full while the faults were tried", {"the faults": (100, 50)}, None, False, True),
                ("was full before the pass", {"before": (95, 50)}, None, True, False), ("was full while the checks ran", {"the checks": (50, 95)}, None, True, False),
                ("was full after the pass", {"after": (95, 50)}, None, False, True), ("could not be measured", None, None, None, None), ("could not be measured while the faults were tried", {"the faults": None}, None, False, None),
                ("let work of the run wait while the faults were tried", {}, "late", False, True),
                ("let work of the run wait", {}, now - timedelta(minutes=1), True, True), ("had let work of the run wait before", {}, now - timedelta(minutes=9), False, False)):
            state.update(at="", use=use, seen="", late=waited == "late")
            rows = [{"at": (now - timedelta(minutes=10)).isoformat(), "step": "4", "turn": "Claude", "steps": 9}]
            rows += [{**rows[0], "at": waited.isoformat(), "turn": script.COMPUTER, "waits": "the browser", "full": ["Memory in use"]}, {**rows[0], "at": (waited + timedelta(minutes=2)).isoformat()}] if waited and not state["late"] else []
            script.log_of(red).write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
            red.with_suffix(".numbers.json").write_text(json.dumps({"at": "2026-01-01T00:00:00+00:00", **dict.fromkeys(lines, 999)}), encoding="utf-8")
            said(breaks)
            kept = script.numbers_of(red)
            if (kept.get("Promises"), kept.get("Planted faults")) != (2, 2):
                return f"the script that plants the faults does not keep the numbers of its run: {kept}"
            if [line for line in lines[2:] if kept.get(line, 999) >= 999]:
                return f"when the computer {moment}, a time is thrown away, or the time of an older pass stays"
            if [kept.get("full", {}).get(line, "no mark") for line in lines[2:]] != wanted:
                return f"when the computer {moment}, the times do not say so: {kept.get('full')}"
        breaks.run = plain
        os.utime(home / "TESTED.md", (1, 1))
        breaks.run_one = lambda _root, _name: signs.append((home / "TESTED.md").stat().st_mtime)
        breaks.attempt(breaks.BREAKS[0])
        if signs[-1] < 1000:
            return "a run on which faults are being planted looks as if it stands still"
        for name, kept in (("older", {"at": "2026-01-01T00:00:00+00:00", "Promises": 41, "Planted faults": 171}), ("newer", {"at": "2026-01-02T00:00:00+00:00", "Promises": 47, "Planted faults": 211, "Time for all checks": 29})):
            (home / "runs" / f"{name}.numbers.json").write_text(json.dumps(kept), encoding="utf-8")
        (home / "runs" / "broken.numbers.json").write_text("{half", encoding="utf-8")
        shown = []
        for full in (None, True):
            script.keep_numbers(red, 2, 2, (20, False), (127, full))
            part = view(load_page().write(red).read_text(encoding="utf-8"), "red").partition("<h2>The tests from run to run</h2>")[2].partition("</section>")[0]
            shown.append([[re.sub(r"<[^>]+>", " ", cell).split() for cell in re.findall(r"<td[^>]*>(.*?)</td>", row, re.S)] for row in re.findall(r"<tr[^>]*>(.*?)</tr>", part, re.S)[1:]])
        warned = script.passed(script.counts(red, script.read_log(script.log_of(red)), now))
    if [line for line in warned if line.startswith("Time for all")] != ["Time for all planted faults: 127 of 30 minutes, 97 more"]:
        return f"a time that was taken on a full computer gives no warning: {warned}"
    rows = [[" ".join(cell) for cell in row] for row in shown[1]]
    if [row[:3] for row in rows] != [["Older", "41", "171"], ["Newer", "47 (+6)", "211 (+40)"], ["Red, this run", "2 (-45)", "2 (-209)"]] or rows[0][3:] != ["", ""] or rows[1][3:] != ["29", ""] or not rows[2][3].startswith("20"):
        return f"the page does not show the numbers of this run next to those of the runs before, or shows a time that nobody measured: {rows}"
    if rows[2][4] != "127 the computer was full meanwhile" or "full" in rows[2][3]:
        return f"the page does not say next to a time, and only there, that the computer was full meanwhile: {rows[2][3:]}"
    if " ".join(shown[0][2][4]) != "127 nobody knows whether the computer was full":
        return f"the page does not say that nobody knows whether the computer was full: {' '.join(shown[0][2][4])}"
    for path in reports():
        if at_step(path.read_text(encoding="utf-8")) == 11 and path.stem not in ("2026-12-24-status-printout", "2026-12-24-flowchart-and-decision-table") and not script.numbers_of(path).get("Planted faults"):  # nothing was planted before those two
            return f"the repo does not hold the numbers of an earlier run: {path.stem}"
    for path in reports():
        report = path.read_text(encoding="utf-8")
        if new_rules(path.name, KINDS_RUN) and path == run_here() and at_step(report) == 6:
            kept = script.numbers_of(path)
            if (kept.get("Promises"), kept.get("Planted faults")) != (len(all_promises()), len(load_script("breaks.py").BREAKS)):
                return f"{path.name}: the numbers of its tests are not the ones the scripts count now"
    return None


# ---- The tests -----------------------------------------------------------

HEALTH = """- **Promises with a check:** 7 of 9
- **Breaks caught:** 11 of 15
- **Open gaps:** 4
- **Tests grew:** @@GREW@@ lines, to 900
- **What they test grew:** 40 lines, to 700

| Group | # | Promise | Check | Last result | Breaks caught | Shown to fail by | Missed | Open gaps |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| made-up-group | 1 | made-up-promise | m1 | pass | 2 of 2 | made-up-break | None | None |

## Test cases that need Charlie's yes

@@GOING@@

## Older checks changed in this run

- @@OLDER@@

## Checks that catch no break

- None
"""


def tests_file():
    return read("TESTS.md")


def all_promises():
    return [promise for _title, checks in GROUPS for promise, _check in checks]


def asked_reason(report):
    """A decision that asks Charlie about a finding. Its reasons may name one."""
    rows = [row for table in tables((parts(report) or [("", "")])[0][1]) for row in table[1:]]
    return next((f"a decision asks Charlie about a finding: {row[1][:60]}" for row in rows if len(row) > 1 and re.search(r"#\d|\bgaps? \d|\bissues? \d", row[1], re.I)), None)


def t2(_text):
    about = section(tests_file(), "Faults before the stop")
    for words in ("A fault in what the run itself promises is fixed before that stop", 'it becomes an open issue marked "planned"', "stops nothing", "they are no decision at a stop"):
        if words not in about:
            return f"TESTS.md does not say: {words}"
    sample = "# Run report: r\n\n## Summary\n\n| # | Decision | Claude recommends | Why | Reply |\n| --- | --- | --- | --- | --- |\n| 1 | WHAT | Yes | #7 stays open | \"yes\" |\n"
    if asked_reason(sample.replace("WHAT", "Is the build right?")) or not asked_reason(sample.replace("WHAT", "Accept #7?")) or not asked_reason(sample.replace("WHAT", "Fix gap 7?")):
        return "a decision that asks Charlie about a finding is not caught"
    if re.search(r"(?:\d|,) waiting for Charlie|Asked in", read("TESTED.md") + read("TESTS.md")):
        return "a fault still waits for an answer of Charlie"
    for path in reports():
        reason = asked_reason(path.read_text(encoding="utf-8")) if new_rules(path.name) else None
        if reason:
            return f"{path.name}: {reason}"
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


def first_failing():
    """A bug gets a test case that fails before the fix: TESTS.md says so, and each run that went back to step 4 shows it."""
    about = section(tests_file(), "Faults that got through")
    if "Charlie or Claude finds and the checks missed becomes a failing check before it is fixed" not in about:
        return "TESTS.md does not say that a fault Charlie or Claude finds becomes a failing check before it is fixed"
    for path in reports():
        report = path.read_text(encoding="utf-8")
        bodies, _reason = step_bodies(report)
        if path.name == "TEMPLATE.md" or not bodies or "back to 4" not in field(parts(report)[0][1], "Ways back taken"):
            continue
        passes = re.split(r"Pass \d+:", field(bodies[4], "What happened"))
        if len(passes) < 3 or "fail" not in passes[-1].lower():
            return f"{path.name}: the run went back to step 4, and its last pass of step 4 does not show a check failing first"
    return None


def health(grew="120", going='- Taken out: "made-up-gone"', older="None"):
    return HEALTH.replace("@@GREW@@", grew).replace("@@GOING@@", going).replace("@@OLDER@@", older)


def t5(_text):
    about = section(tests_file(), "What Charlie sees")
    for words in ("one verdict line", "only the exceptions", "stays in the repo", "how much the tests grew", "proposes merges", "links to the open issues of each kind"):
        if words not in about:
            return f"TESTS.md does not say: {words}"
    html, reason = sample_page(tested=health())
    if reason:
        return reason
    top, folded, rest = html.partition('<details class="all">')
    if not folded:
        return "the page does not fold the full table away, closed"
    if 'class="verdict' not in top or top.index('class="verdict') > top.index("made-up-gone"):
        return "the part of the page on tests does not open with one verdict line"
    for part in ("made-up-gone", "120", "40", "The tests grew more than what they test", "proposes merges at step 6"):
        if part not in top:
            return f"the page does not show this exception or size above the fold: {part}"
    if "made-up-promise" in top or "made-up-promise" not in rest:
        return "the full table is not kept below the fold"
    calm, _reason = sample_page(tested=health(grew="10", going="- None"))
    if "Healthy" not in calm.split('<details class="all">')[0] or "The tests grew more than what they test" in calm:
        return "a run without exceptions does not get a healthy verdict"
    if not re.search(r"\*\*Tests grew:\*\* -?\d+ lines", read("TESTED.md")):
        return "TESTED.md does not say how much the tests grew in the run"
    script, found = load_script("breaks.py"), load_script("run.py").findings(RAW, "owner")
    head, tail = script.finding_lines(found, "owner/repo", "- **Weak checks:** 1 open, 1 when the run started\n", {"made-up, 1"})
    shown, _reason = sample_page(now="Step 6. Real run", tested="\n".join(head) + "\n" + health() + "\n" + "\n".join(tail) + "\n")
    for count, label in (("1 planned", "label:fault -label:accepted"), ("1 accepted", "label:fault label:accepted"), ("1 open", 'label:"weak check"'), ("1 things no script can see", 'label:"rests on Claude"')):
        if f'<a href="https://github.com/owner/repo/issues?q={quote(f"is:issue is:open author:owner {label}")}">{count}</a>' not in shown:
            return f"next to the count of a kind of finding stands no link that opens exactly those issues: {count}"
    again = script.recounted(read("TESTED.md"), head, tail, found)
    if field(again, "Open gaps") != "4" or not re.search(r"(?m)^\| Shipping \| 3 \|.*\| #7, #8 \|$", again) or not again.endswith("\n".join(tail) + "\n") or field(again, "Breaks caught") != field(read("TESTED.md"), "Breaks caught"):
        return "the open issues cannot be counted again without breaking every promise again"
    older = re.sub(r"(?m)^- \*\*Issues:\*\*.*\n", "", read("TESTED.md"))
    if field(script.recounted(older, head, tail, found), "Tests grew") != field(older, "Tests grew"):
        return "counting the open issues again takes a line out of an older table"
    script.load = lambda name, home=None: SimpleNamespace(open_findings=lambda: found, repo=lambda: "owner/repo", GROUPS=[("made-up", [(f"promise of {home}", None)])])
    script.at_last_run = lambda name, home=None: 'GROUPS = [("made-up", [("promise of one", t1)])]' if name == "test.py" else f"**Weak checks:** {5 if home else 6} open"
    counted = script.counter()
    if "#9 (made-up, 1)" in counted(older, "one").split(f"## {WEAK_OPEN}")[1] or "#9 (made-up, 1)" not in counted(older, "two").split(f"## {WEAK_OPEN}")[1] or "5 when the run started" not in counted(older, "one"):
        return "the weak checks on promises that one run changed are shown at another run"
    with tempfile.TemporaryDirectory() as folder:
        home, page, one = Path(folder).resolve(), load_page(), Path(folder).resolve() / "runs" / "one.md"
        (home / ".git").mkdir()
        one.parent.mkdir()
        one.write_text(named_report("one", "Step 6. Real run"), encoding="utf-8")
        (home / "TESTED.md").write_text(health(), encoding="utf-8")
        page.__file__, page.folders, page.script = str(home / "page.py"), lambda _home: {home: ""}, lambda name: load_script(f"{name}.py") if name != "breaks" else 1 / 0
        built = page.write(one, lambda table, _home: table.replace("120", "777")).read_text(encoding="utf-8")
        if "777" not in built or (home / "TESTED.md").read_text(encoding="utf-8") != health() or inspect.getsource(page.main).count("counter()") < 2:  # for the page and for the message
            return "the page is built with an old count of the open issues, or building it changes TESTED.md"
        with contextlib.redirect_stdout(io.StringIO()) as told:
            page.write(one, lambda table, _home: 1 / 0)
        if "older count" not in said(page, str(one)) or "older count" not in told.getvalue():
            return "the page is not built when the open issues cannot be counted"
        for broken in (b"", b"<<<<<<< HEAD\n", b"\xff\xfe| a |", health().encode()[:300]):
            (home / "TESTED.md").write_bytes(broken)
            if refused(page.write, one, lambda table, _home: table.splitlines()[99]) or 'data-broken="one"' in (home / "pages" / "live.html").read_text(encoding="utf-8"):
                return "a broken table of the tests takes its run off the page"
    if 'href="https://github.com/owner/repo/issues/7">#7</a>' not in shown or "text-7" not in shown:
        return "the page does not link a planned fault to its issue"
    return None


THREE = "The three kinds of gaps"
WEAK_OPEN = "Weak checks open on promises this run changed"
FAULTS = "Faults that are not fixed"
SORTED = """- **Faults not fixed:** 1 planned, 1 accepted
- **Weak checks:** @@WEAK@@
- **Rests on Claude:** 3

## Faults that are not fixed

- #7, made-up-group, 1, planned: made-up-fault, accepted: by nobody
- #8, made-up-group, 1, accepted: made-up-accepted

## Weak checks open on promises this run changed

- @@OPEN@@
"""


def with_kinds(table, kinds):
    """A made-up table of what is tested with the counts of the three kinds at its top and their lists at its end."""
    counts, _mark, lists = kinds.partition("\n## ")
    return counts + "\n" + table + "\n## " + lists


def sorted_page(weak="5 open, 4 when the run started", still="gap 9 (made-up-group, 1)\n- gap 11 (made-up-group, 2)"):
    """The page of a made-up run whose table of what is tested sorts the gaps into the three kinds; the part above the fold."""
    table = health(grew="10", going="- None").replace("| None | None |", "| None | made-up-weak |")
    html, reason = sample_page(now="Step 6. Real run", tested=with_kinds(table, SORTED.replace("@@WEAK@@", weak).replace("@@OPEN@@", still)))
    return (html or "").split('<details class="all">')[0], reason


def t6(_text):
    about = section(tests_file(), THREE)
    for words in ("closes the weak checks on the promises it changes", "before it adds new ones", "both counts"):
        if words not in about:
            return f"TESTS.md does not say: {words}"
    script = load_script("breaks.py")
    if script is None or not hasattr(script, "weak"):
        return "breaks.py cannot count the weak checks of a run"
    before, after = "- **Weak checks:** 5 open, 3 when the run started\n", load_script("run.py").findings(RAW + [raw_issue(20, ["weak check"])], "owner")
    if script.weak(before, after, {"made-up, 1"}) != (5, 2, ["#9 (made-up, 1)"]):
        return "breaks.py does not count the weak checks at the start and the end of a run, or does not find the ones still open on a changed promise"
    if script.weak(None, after, {"made-up, 1"}) != (None, 2, ["#9 (made-up, 1)"]):
        return "breaks.py gives a count of weak checks at the start of a run when it has no table from that time"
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
    for line in (r"\*\*Faults not fixed:\*\* \d+ planned, \d+ accepted", r"\*\*Rests on Claude:\*\* \d+", rf"## {FAULTS}\n"):
        if not re.search(line, table):
            return "TESTED.md does not count the faults that are not fixed and what rests on Claude, or does not list the faults"
    top, reason = sorted_page()
    if reason:
        return reason
    if "made-up-fault" not in top or "#7" not in top or "1 fault is planned for another run" not in top or "your answer" in top:
        return "the page does not show in full a fault that is not fixed and planned, or it asks Charlie about it"
    table, _reason = sample_page(now="Step 6. Real run", tested=with_kinds(health(), SORTED.replace("#7, made-up-group, 1, planned", "#7 is planned")))
    if "The page could not read every fault" not in table.split('<details class="all">')[0]:
        return "the page drops a fault it cannot read without a word"
    if '<details class="accepted"><summary>Faults Charlie accepted: 1<' not in top:
        return "the page does not fold the accepted faults away, closed and with their number"
    if "made-up-accepted" not in top or top.index("made-up-accepted") < top.index("<details", top.index("made-up-fault")):
        return "the page does not keep a fault Charlie accepted in full, folded under the planned ones"
    if not re.search(r"Weak checks</b>\s*5 open", top) or not re.search(r"Rests on Claude</b>\s*3\b", top):
        return "the page does not give the weak checks as one count and what rests on Claude as one standing line with its count"
    if "made-up-weak" in top:
        return "the page lists a weak check row by row above the fold"
    plain, _reason = sample_page(now="Step 6. Real run", tested=health(grew="10", going="- None"))
    if "Rests on Claude" in plain.split('<details class="all">')[0]:
        return "the page shows the three kinds for a table that does not sort the gaps"
    if "python page.py message" not in read("CLAUDE.md") or "same counts and links" not in status(text):
        return "CLAUDE.md does not name the command for the message at step 6, or PRINCIPLES.md does not say that it has the same counts and links as the page"
    if not hasattr(load_page(), "message"):
        return "no script gives the lines of the message at step 6"
    printed, report, table, html = told_at_stop()
    link = lambda label: f"https://github.com/owner/repo/issues?q={quote(f'is:issue is:open author:owner {label}')}"
    wanted = [f"- **Faults not fixed:** [1 planned]({link('label:fault -label:accepted')}), [1 accepted]({link('label:fault label:accepted')})",
              f"""- **Weak checks:** [6 open]({link('label:"weak check"')})""", f"""- **Rests on Claude:** [3 things no script can see]({link('label:"rests on Claude"')})"""]
    for line in wanted:
        if f"{line}\n" not in printed or f"{line}\n" not in report:
            return f"the message at step 6 has no line with the count and the link of each kind of open issue: {line[:60]}"
        for count, address in re.findall(r"\[([^\]]+)\]\((.*?)\)(?=,|$)", line):
            if f'<a href="{address}">{count}</a>' not in html:
                return f"the message at step 6 has another count or link than the page: {count}"
    if "- #7, " not in printed and "- #7, " in told_at_stop(fault="made-up-fault")[0]:
        return "a planned fault is missing from the message because of the words in its text"
    if "made-up-fault" not in printed or "made-up-accepted" in printed or "made-up-weak" in printed:
        return "the message at step 6 does not show a planned fault in full, or lists something else row by row"
    if message_reason(report, table) or not message_reason(report.replace("[6 open]", "[5 open]"), table) or not message_reason(re.sub(r"(?m)^- \*\*Rests on Claude:.*\n", "", report), table):
        return "a report at step 6 without the three lines, or with a count that is not the one on the page, is not caught"
    if message_reason(report, table, "Work time in one run: 4 of 3 hours, 1 more") or not message_reason(report, table, "None"):
        return "a report at step 6 whose line on the warnings is not what the scripts count now is not caught"
    if message_reason(report.replace("Step 6. Real run", "Step 9. Ship"), table.replace("6 open", "4 open")) or message_reason(report.replace("Step 6. Real run", "Step 5. Evidence"), ""):
        return "a report is held to the counts of a page that Charlie does not judge any more, or not yet"
    if "other counts" not in told_at_stop(later="7 open")[3]:
        return "the page is built next to a message with other counts, and nobody says so"
    if "Warnings passed" not in told_at_stop(promises=61)[3]:
        return "a warning is passed after the message was written, and nobody says that the message does not name it"
    for path in reports():
        reason = message_reason(path.read_text(encoding="utf-8"), read("TESTED.md"), warnings_passed(path)) if new_rules(path.name, KINDS_RUN) and path.name != "TEMPLATE.md" else None
        if reason:
            return f"{path.name}: {reason}"
    return None


def warnings_passed(path):
    """What the line on the warnings says for a run now, in the words of run.py."""
    from datetime import datetime
    script = load_script("run.py")
    return "; ".join(script.passed(script.counts(path, script.read_log(script.log_of(path)), datetime.now().astimezone()))) or "None"


def message_reason(report, table, warned=None):
    """For a report at step 6 or later: the lines of the message to Charlie, and as long as he judges the build, with the counts and the links of the page."""
    part, step = dict(parts(report)).get("What was delivered", ""), at_step(report)
    for name, words in load_page().kind_lines(table) + [("Warnings passed", warned)] if step >= 6 else []:
        if not field(part, name) or field(part, name).startswith(("Not yet", "<")):
            return f"the part 'What was delivered' does not give: {name}"
        if step == 6 and words and field(part, name) != words:
            return f"the message at step 6 has another count or link than the page: {name}"
    return None


def told_at_stop(minutes=240, later="6 open", promises=None, fault=None):
    """A made-up run at step 6 on which Claude worked this long: what page.py prints for the message, the report, the table of what is tested, and the page, or what the script says when it is built with later counts."""
    from datetime import datetime, timedelta
    page, now = load_page(), datetime.now().astimezone()
    with tempfile.TemporaryDirectory() as folder:
        home = Path(folder).resolve()
        source = home / "runs" / "red.md"
        source.parent.mkdir()
        source.write_text(named_report("red", "Step 6. Real run"), encoding="utf-8")
        source.with_suffix(".times.jsonl").write_text("".join(json.dumps({"at": (now - timedelta(minutes=ago)).isoformat(), "step": step, "turn": turn, "steps": 9}) + "\n" for ago, step, turn in ((minutes, "4", "Claude"), (0, "6", "Charlie"))), encoding="utf-8")
        kinds = SORTED.replace("- **Weak", "- **Issues:** https://github.com/owner/repo/issues\n- **Weak").replace("@@WEAK@@", "5 open, 4 when the run started").replace("@@OPEN@@", "None")
        (home / "TESTED.md").write_text(with_kinds(health(), kinds.replace("made-up-fault, accepted: by nobody", fault or "made-up-fault, accepted: by nobody")), encoding="utf-8")
        counts = ["6 open"]  # what GitHub says now, which is not what the table said when the faults were planted
        page.script = lambda name: load_script("run.py") if name == "run" else SimpleNamespace(measure=lambda: (1, 1), counter=lambda: lambda table, _home: re.sub(r"\d+ open, 4", f"{counts[0]}, 4", table))
        printed = said(page, "message", str(source))
        counts[0] = later
        source.with_suffix(".numbers.json").write_text(json.dumps({"at": now.isoformat(), "Promises": promises}), encoding="utf-8") if promises else None
        (home / ".git").mkdir()
        page.__file__, page.folders = str(home / "page.py"), lambda _home: {home: ""}
        real, page.script = page.script, lambda name: SimpleNamespace(**{**vars(real("run")), "taken": lambda _known: []}) if name == "run" else real(name)
        told = refused(page.main, [str(source)])
        return printed, source.read_text(encoding="utf-8"), (home / "TESTED.md").read_text(encoding="utf-8"), told or view((home / "pages" / "live.html").read_text(encoding="utf-8"), "red")


# ---- Shipping ------------------------------------------------------------

PULL = re.compile(r"https://github\.com/\S+/pull/\d+")


def shipped():
    """The saved reports whose step 9 gives the link of a pull request, as (file name, step bodies)."""
    found = []
    for path in reports():
        bodies, _reason = step_bodies(path.read_text(encoding="utf-8"))
        if path.name != "TEMPLATE.md" and bodies and PULL.search(field(bodies[9], "Pull request")):
            found.append((path.name, bodies))
    return found


def h1(text):
    row = step_rows(text).get(9, [""] * 4)
    if "/gstack-ship" not in row[2] or "pull request" not in row[2]:
        return "the steps table has no step 9 where Claude runs /gstack-ship and opens a pull request"
    if "nothing is deployed" not in row[3].lower():
        return "step 9 does not say that nothing is deployed anywhere else"
    if not re.search(r"(?m)^\s*cleanup --> ship$", flowchart(text)):
        return "the flowchart of the loop has no arrow from the clean-up to the ship step"
    if "**Pull request:**" not in section(read("runs/TEMPLATE.md"), "Step 9. Ship"):
        return "the template's step 9 has no place for the link of the pull request"
    pointer = read("CLAUDE.md")
    if "branch of its own" not in pointer or "public GitHub repo" not in pointer:
        return "CLAUDE.md does not say that each run works on a branch of its own in the public GitHub repo"
    try:
        html, reason = sample_page(now="Step 9. Ship")
    except ValueError:
        return "the page cannot read a run that is at step 9"
    if reason:
        return reason
    if 'data-state="current"' not in card(html, 9)[:300]:
        return "the page does not mark step 9 as the current step when the run is there"
    for path in reports():
        bodies, _reason = step_bodies(path.read_text(encoding="utf-8"))
        if path.name == "TEMPLATE.md" or not bodies:
            continue
        happened = field(bodies[9], "What happened").lower()
        waits = happened.startswith("skipped") or happened.startswith("waiting for")
        if not waits and not PULL.search(field(bodies[9], "Pull request")):
            return f"{path.name}: step 9 says the run was shipped and gives no link of a pull request"
    return None


def said_right(body):
    """True when the text quotes Charlie's verdict as right, or as a bare yes."""
    return any(re.match(r"\W*(right|yes)\b", quote, re.I) for quote in re.findall(r'Charlie[^".\n]*"([^"\n]*)"', body))


def h2(text):
    rows = step_rows(text)
    if '"right" or "not right"' not in rows.get(6, [""] * 4)[1] or "ship" in rows.get(6, [""] * 4)[1]:
        return "the steps table does not make Charlie's verdict at step 6 the only word that shipping needs"
    ten = rows.get(9, [""] * 4)
    if "merges" not in ten[2]:
        return "step 9 does not have Claude merge the pull request"
    for words in ('Nothing is pushed or merged before Charlie\'s "right" at step 6', 'after "not right"',
                  "only when the test command passes on the commit it merges"):
        if words not in ten[3]:
            return f"step 9 does not say: {words}"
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
        if not said_right(bodies[6]):
            return f"{name}: the run was shipped, and step 6 does not quote Charlie's verdict as right"
    return None


def h3(text):
    about = section(text, "The tools inside the steps")
    lines = [line for line in about.splitlines() if line.startswith("|")]
    for step, skill in (("4. Build", "/build-check"), ("5. Evidence", "/review"), ("9. Ship", "/gstack-ship")):
        if not any(step in line and skill in line for line in lines):
            return f"PRINCIPLES.md does not name the skill {skill} at step {step}"
    for words in ("answers a skill's question itself", "spends no money, connects no outside service, deletes nothing and sends nothing private",
                  "Step 9 has no other route"):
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
        if "/build-check" not in bodies[4] or "/review" not in bodies[5] or "/gstack-ship" not in bodies[9]:
            return f"{name}: the run was shipped, and its report does not say what each of the three skills found"
    return control.skills_reason(text)


def gate_reason(report, needed=True):
    """Past step 4: whether the report says what gstack's gate answered, and whether each refusal was solved or is asked at step 6."""
    body, now = (step_bodies(report)[0] or {}).get(4, ""), at_step(report)
    said_so, table = field(body, "Gate"), [" ".join(row) for rows in tables(parts(report)[0][1]) for row in rows[1:]]
    if now < 5 or ("**Gate:**" not in body and not needed) or said_so.startswith("Would ship"):
        return None
    if not said_so.startswith("Refused: "):
        return "step 4 does not give the answer of gstack's gate"
    for item in said_so[len("Refused: "):].split("; "):
        what, asked = item.split(" (")[0], item.endswith("(asked at step 6)")
        if not asked and not re.search(r" \(solved: [^)]+\)$", item) or asked and now == 6 and not any(what in row for row in table):
            return f"the gate refused something that is neither solved at step 4 nor a decision at step 6: {what}"
    return None


def h4(text):
    for words in ("asks gstack's gate at step 4", "solved at step 4, or it is a row in the decisions at step 6"):
        if words not in section(text, "The tools inside the steps"):
            return f"PRINCIPLES.md does not say: {words}"
    if "gstack-ship-preflight" not in read("CLAUDE.md"):
        return "CLAUDE.md does not name the command that asks gstack's gate"
    if "**Gate:**" not in section(read("runs/TEMPLATE.md"), "Step 4. Build"):
        return "the template's step 4 has no place for the answer of gstack's gate"
    def told(gate, now="Step 5. Evidence", decision=""):
        report = re.sub(r"(?m)^- \*\*Gate:\*\*.*\n", gate and f"- **Gate:** {gate}\n", sample_report(now=now)[0])
        return gate_reason(report.replace("## Summary\n", f"## Summary\n\n| # | Decision |\n| --- | --- |\n| 1 | {decision} |\n") if decision else report)
    if [good for good in ("Would ship", "Refused: a new file (solved: named it)", "Refused: a new file (solved: named it); the size (asked at step 6)") if told(good)]:
        return "an answer of the gate that is dealt with is refused"
    if not told("") or not told("Not asked yet") or told("Not asked yet", now="Step 4. Build"):
        return "a report past step 4 without the gate's answer is not caught"
    if not told("Refused: a new file") or not told("Refused: a new file (solved: named it); the size") or not told("Refused: the size (asked at step 6)", "Step 6. Real run") or told("Refused: the size (asked at step 6)", "Step 6. Real run", "Accept the size?"):
        return "a refusal that is neither solved nor a question at step 6 is not caught"
    for path in reports():
        reason = gate_reason(path.read_text(encoding="utf-8"), new_rules(path.name)) if path.name != "TEMPLATE.md" else None
        if reason:
            return f"{path.name}: {reason}"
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
    for now, words in (("Step 3. Yes", "step 3 of 9, Yes"), ("Step 9. Ship", "step 9 of 9, Ship"), ("Finished", "finished")):
        line = page.opening(named_report("red", now))
        if "Red" not in line or words not in line:
            return f"the line that opens a message does not name the run and its step: {line}"
        if line not in re.sub(r"<[^>]+>", "", view(page_of({"red": (now, "None")}, "red"), "red")):
            return "the page does not show the line that opens a message, word for word"
    if page.also_waiting([named_report("red", "Step 3. Yes"), named_report("blue", "Step 6. Real run"), named_report("green", "Step 4. Build")], "red") != ["blue"]:
        return "page.py does not name the other runs that wait for Charlie, and only those"
    with tempfile.TemporaryDirectory() as folder:
        (Path(folder) / "runs").mkdir()
        for name, now in (("red", "Step 4. Build"), ("blue", "Step 4. Build")):
            (Path(folder) / "runs" / f"{name}.md").write_text(named_report(name, now), encoding="utf-8")
        said(load_script("run.py"), "step", "1", str(Path(folder) / "runs" / "blue.md"))
        said(load_script("run.py"), "step", "4", str(Path(folder) / "runs" / "blue.md"))
        said(load_script("run.py"), "ask", "x", str(Path(folder) / "runs" / "blue.md"))
        printed = said(page, str(Path(folder) / "runs" / "red.md"))
        html = (Path(folder) / "pages" / "live.html").read_text(encoding="utf-8")
    if "Run: Red. Now at step 4 of 9, Build." not in printed or "Also waiting for Charlie: blue" not in printed:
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
    script = load_script("run.py")
    if script is None or not hasattr(script, "open_run"):
        return "no script opens a run on its own branch in its own folder"
    if script.limits()["Runs open at once"] != float(re.search(r"\| Runs open at once \| (\d+)", read("human-doc/3-guardrails.md")).group(1)):
        return "the script that opens a run does not use the limit from 3-guardrails.md"
    return in_made_up_repo(two_runs, script)


def in_made_up_repo(check, script):
    """Run a check that needs real git folders in a folder of its own, with a made-up author, and with nothing printed."""
    names = {"GIT_AUTHOR_NAME": "a", "GIT_AUTHOR_EMAIL": "a@example.invalid", "GIT_COMMITTER_NAME": "a", "GIT_COMMITTER_EMAIL": "a@example.invalid"}
    kept, out = {name: os.environ.get(name) for name in names}, sys.stdout
    os.environ.update(names)
    try:
        sys.stdout = open(os.devnull, "w", encoding="utf-8")
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
            return check(Path(folder), script)
    except SystemExit as stop:
        return f"the script stops where it should go on: {stop}"
    finally:
        sys.stdout.close()
        sys.stdout = out
        for name, value in kept.items():
            os.environ.pop(name) if value is None else os.environ.update({name: value})


def git_at(where, *words):
    done = subprocess.run(["git", "-C", str(where), "-c", "core.autocrlf=false", *words], capture_output=True, text=True, encoding="utf-8")
    if done.returncode:
        raise RuntimeError(f"git {words[0]}: {done.stderr.strip()[:200]}")
    return done.stdout.strip()


def made_up_limits(changes={}):
    """The list of guardrails with small numbers, for every made-up repo of the checks."""
    limits = {"Tries on one failing check": "3 tries | Hard limit", "Runs open at once": "2 runs | Hard limit", "Decisions at one stop": "4 decisions | Hard limit",
              "Work time in one run": "3 hours | Warning", "Standing still": "30 minutes | Warning", "Promises": "60 promises | Warning", "Planted faults": "400 planted faults | Warning",
              "Time for all checks": "30 seconds | Warning", "Time for all planted faults": "30 minutes | Warning",
              "Private things going to GitHub": "0 things | Hard limit", "Processor in use": "80 % | Hard limit", "Memory in use": "70 % | Hard limit"}
    return "| Line | Number | Kind |\n| --- | --- | --- |\n" + "".join(f"| {line} | {rule} |\n" for line, rule in (limits | changes).items())


def made_up_repo(home, script):
    """A repo with small limits and the template, in which the script works; GitHub is a stand-in whose main is one commit ahead."""
    home = home / "home"
    (home / "runs").mkdir(parents=True)
    (home / "human-doc").mkdir(exist_ok=True)
    (home / "human-doc" / "3-guardrails.md").write_text(made_up_limits(), encoding="utf-8")
    (home / "runs" / "TEMPLATE.md").write_text(plain_form(read("runs/TEMPLATE.md")), encoding="utf-8")
    (home / ".gitignore").write_text("pages/\n", encoding="utf-8")
    git_at(home, "init", "-q", "-b", "main")
    git_at(home, "add", "-A")
    git_at(home, "commit", "-q", "-m", "start")
    git_at(home, "update-ref", "refs/remotes/origin/main", git_at(home, "commit-tree", "HEAD^{tree}", "-p", "HEAD", "-m", "newer than the last commit of this folder"))
    real = script.git
    script.ROOT, script.git = home, lambda where, *words, **more: "" if words[0] == "fetch" else real(where, *words, **more)
    return home


def two_runs(home, script):
    """Two runs in a made-up repo, with a stand-in for what GitHub answers: why they do not stay apart, or None."""
    at, home = git_at, made_up_repo(home, script)
    newest = at(home, "rev-parse", "origin/main")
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
        merger.git, merger.blocked, merger.control.open_reason = answers(moved), lambda _root: None, lambda _branch: None  # only the order counts here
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


def n_broken(text):
    if "never breaks the page or the log of another run" not in side(text):
        return "PRINCIPLES.md does not say: never breaks the page or the log of another run"
    page, script = load_page(), load_script("run.py")
    with tempfile.TemporaryDirectory() as folder:
        runs = Path(folder) / "runs"
        runs.mkdir()
        good = named_report("good", "Step 4. Build")
        for name, report in (("good", good), ("no-title", good.replace("# Run report: good\n", "", 1)), ("no-step", re.sub(r"(?m)^- \*\*Now at:\*\*.*\n", "", good)), ("no-name", good.replace("report: good", "report: ", 1)), ("bad-log", good), ("odd-log", good), ("no-words", good), ("bad-picture", good.replace("| a1 | a2 | word-one | good |", "| a1 | a2 |"))):
            (runs / f"{name}.md").write_text(report, encoding="utf-8")
        for name, line in (("bad-log", "{half a line"), ("odd-log", "{}"), ("no-words", '{"at": "2026-01-01T12:00:00+00:00", "step": "4", "turn": "Claude", "done": 1}')):
            (runs / f"{name}.times.jsonl").write_text(line + "\n", encoding="utf-8")
        (runs / "a-folder.md").mkdir()
        for source, kept in (("good", "["), ("no-title", '{"runs": {"good": null}}'), ("good", "")):
            told = refused(page.main, [str(runs / f"{source}.md")])
            html = (Path(folder) / "pages" / "live.html").read_text(encoding="utf-8")
            if "good-fact-4" not in view(html, "good") or bool(told) != (source != "good"):
                return "one broken report takes the other runs off the page, or the script does not say so"
            for name, reason in (("no-title", "no line with its title"), ("no-step", "Now at"), ("no-name", "no name"), ("bad-log", "log of its times cannot be read"), ("odd-log", "log of its times cannot be read"), ("no-words", "log of its times cannot be read"), ("bad-picture", "cannot be read")):
                if not re.search(rf'<li data-broken="{name}">[^\n]*{reason}', html):
                    return f"the page does not name the broken report and what is wrong with it: {name}"
            (Path(folder) / "pages" / "live.json").write_text(kept, encoding="utf-8")
        for name in ("twin-one", "twin-two", "no-title"):
            (runs / f"{name}.md").write_text(good if name == "no-title" else named_report("twin", "Step 6. Real run"), encoding="utf-8")
        if said(page, str(runs / "good.md")).count("twin") != 2 or "twin" not in said(page, str(runs / "twin-one.md")).split("Also waiting")[1]:
            return "of two waiting runs with the same name only one is named"
        said(script, "step", "1", str(runs / "good.md"))
        log = runs / "good.times.jsonl"
        (runs / "good.md").write_text(re.sub(r"(?m)^- \*\*Now at:\*\*.*\n", "", good), encoding="utf-8")
        before = log.read_text(encoding="utf-8")
        if "Now at" not in refused(script.main, ["step", "2", str(runs / "good.md")]) or log.read_text(encoding="utf-8") != before:
            return "a run moves on while its report has no line for the step it is at"
        (runs / "good.md").write_text(good, encoding="utf-8")
        script.ROOT = Path(folder)  # a place without a list of guardrails
        if "3-guardrails.md" not in refused(script.main, ["step", "2", str(runs / "good.md")]) or log.read_text(encoding="utf-8") != before:
            return "a run moves on in its log although its limits cannot be read"
        narrow = {**os.environ, "PYTHONIOENCODING": "ascii"}
        done = subprocess.run([sys.executable, str(ROOT / "run.py"), "part", "1", "2", "\u2714 done", str(runs / "good.md")], capture_output=True, env=narrow)
        if done.returncode or len(log.read_text(encoding="utf-8").splitlines()) != 2:
            return "a sign that the computer cannot print stops the script after it has written the log"
    return in_made_up_repo(refused_names, script)


def refused_names(home, script):
    """Names that cannot be used, and a stray file: each is refused before anything is made."""
    home = made_up_repo(home, script)
    state = lambda: (git_at(home, "branch", "--list"), git_at(home, "worktree", "list"), sorted(path.name for path in home.parent.rglob("*") if ".git" not in path.parts))
    before = state()
    for short, name in (("a/b", "Name"), ("", "Name"), ("Two Words", "Name"), ("-x", "Name"), ("good", " "), ("good", "a | b"), ("good", "a\nb"), ("a" * 180, "Name")):
        if "name" not in refused(script.open_run, short, name) or state() != before:
            return f"a run can be opened with a name that cannot be used, or something of it stays behind: {short!r}, {name!r}"
    (home / "stray.txt").write_text("x", encoding="utf-8")
    before = state()
    told = refused(script.open_run, "good", "Good")
    if "stray.txt" not in told or "runs are open" in told or state() != before:
        return f"a stray file in the main folder is not named as what is in the way: {told[:100]}"
    (home / "stray.txt").unlink()
    done = script.open_run("done", "Done")
    script.main(["step", "finished", str(next((done / "runs").glob("*done.md")))])
    git_at(done, "add", "-A")
    git_at(done, "commit", "-q", "-m", "the finished run")
    (done / "stray.txt").write_text("x", encoding="utf-8")
    if done != home or script.taken(script.folders()) != [home]:
        return "a finished run that is not merged yet loses its place"
    git_at(home, "update-ref", "refs/remotes/origin/main", "HEAD")
    if script.taken(script.folders()):
        return "a stray file in the folder of a merged run counts as an open run"
    (done / "stray.txt").unlink()
    for log in (script.open_run("odd", "Odd") / "runs").glob("*odd.times.jsonl"):
        log.write_text("{half", encoding="utf-8")
    if len(script.taken(script.folders())) != 1:
        return "a run with a broken log loses its place"
    return None


MINUTES = [("1", 0, 1), ("2", 1, 4), ("3", 5, 10), ("4", 15, 25), ("5", 40, 30), ("6", 70, 10), ("8", 80, 5), ("9", 85, 15), ("finished", 100, 0)]


def made_up_log(until=100, parts=()):
    """The log of a made-up run that began at noon, up to a minute: 80 minutes of work and 20 of waiting when it is finished."""
    def line(minute, **more):
        return {"at": f"2026-01-01T{12 + minute // 60:02d}:{minute % 60:02d}:00+00:00", **more}
    rows = [(start, line(start, step=step, turn="Charlie" if step in ("3", "6") else "Claude")) for step, start, _length in MINUTES if start <= until]
    rows += [(minute, line(minute, step=step, turn="Claude", done=done, of=of, what="a part")) for minute, step, done, of in parts if minute <= until]
    return [{**row, "steps": 9} for _minute, row in sorted(rows, key=lambda pair: pair[0])]


def n_status(text):
    for words in ("when it started", "how long it has been running", "a progress bar over the nine steps that also moves inside a step", "what it is based on",
                  "leaves out the time spent waiting for Charlie", "says so when it has passed"):
        if words not in side(text):
            return f"PRINCIPLES.md does not say: {words}"
    page, script = load_page(), load_script("run.py")
    if script is None or not hasattr(script, "left") or not hasattr(page, "status_part"):
        return "the page has no status with a start time, a progress bar and an estimate"
    from datetime import datetime
    clock = lambda minute: datetime.fromisoformat(f"2026-01-01T{12 + minute // 60:02d}:{minute % 60:02d}:00+00:00")
    past = [made_up_log()]
    for until, minute, parts, wanted in ((15, 15, (), 75), (20, 30, (), 60), (20, 60, (), 50), (20, 30, ((30, "4", 1, 4),), 95), (20, 21, ((21, "4", 1, 4),), 69), (70, 75, (), 20)):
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
    back = script.left(made_up_log(70) + [dict(made_up_log(80)[-1], step="7")], past, clock(80))
    if round(back) != 75:
        return f"at step 7 the run goes back to step 4, and the estimate is {back} minutes and should be 75"
    twice = [row for row in made_up_log(70)] + [dict(row, at=f"2026-01-01T{14 + i}:00:00+00:00", step=step, turn="Claude") for i, (row, step) in enumerate(zip(made_up_log(), ("4", "5", "finished")))]
    if round(script.left(made_up_log(15), [twice], clock(15))) != round((25 + 60) / 2 + (30 + 60) / 2):
        return "a past run that went back makes the usual time of one pass too long"
    ended = page.status_part(made_up_log(40) + [{"at": "2026-01-01T13:00:00+00:00", "step": "stopped"}], clock(600))
    if "Stopped" not in ended or "Running for" in ended or "data-eta" in ended or "1 h 00 min" not in ended:
        return "a run that was stopped still runs, or still has an estimate"
    works, plain = shown(20, 20), lambda html: re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html))
    if 'data-start="2026-01-01T12:00:00+00:00"' not in works or "20 min" not in plain(works) or "Started" not in works:
        return "the status does not show when the run started and how long it has been running"
    if 'data-eta="2026-01-01T13:25:00+00:00"' not in works or "1 finished run" not in plain(works) or "not counted" not in plain(works):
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
    if filled(works) != [1, 1, 1, 0, 0, 0, 0, 0, 0] or filled(shown(30, 30, parts=((30, "4", 1, 4),))) != [1, 1, 1, 0.25, 0, 0, 0, 0, 0]:
        return "the progress bar does not show the finished steps and how far the current step is"
    with tempfile.TemporaryDirectory() as folder:
        source = Path(folder) / "runs" / "red.md"
        source.parent.mkdir()
        source.write_text(named_report("red", "Step 4. Build"), encoding="utf-8")
        source.with_suffix(".times.jsonl").write_text("\n".join(json.dumps(row) for row in made_up_log(20)) + "\n", encoding="utf-8")
        other = source.with_name("blue.md")
        other.write_text(named_report("blue", "Step 4. Build"), encoding="utf-8")
        other.with_suffix(".times.jsonl").write_text(json.dumps({"at": "2026-01-02T09:00:00+00:00", "step": "4", "turn": "Claude", "steps": 9}) + "\n", encoding="utf-8")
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
        for step, more in (("1", {}), ("4", {}), ("4", {"done": 2, "of": 3, "what": "the page"}), ("6", {}), ("9", {}), ("finished", {})):
            if "done" in more:
                said(script, "part", str(more["done"]), str(more["of"]), more["what"], str(source))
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
        steps = [("step", "4"), ("stop",)]
        halted = source.with_name("halted.md")
        halted.write_text(named_report("halted", "Step 1. Goal"), encoding="utf-8")
        said(script, "step", "1", str(halted))
        for words, now in zip(steps, ("Step 4. Build", "Step 4. Build, stopped")):
            said(script, *words, str(halted))
            if f"- **Now at:** {now}\n" not in halted.read_text(encoding="utf-8"):
                return f"after run.py {words[0]} the report does not say: {now}"
        ended = halted.read_text(encoding="utf-8")
        if page.waits(ended) or not page.over(ended) or "Stopped" not in page.write(halted).read_text(encoding="utf-8"):
            return "the page does not show a run as stopped after run.py stop"
        older = source.with_name("older.md")
        older.write_text(ended, encoding="utf-8")
        for bad in (("step", "5", str(halted)), ("step", "6", str(older)), ("stop", str(halted)), ("ask", "x", str(halted)), ("part", "1", "2", "x", str(halted)), ("stop", str(source)), ("ask", "x", str(source)), ("stop", str(older)), ("part", "1", "2", "x", str(older)), ("stop", str(source.with_name("no-such-run.md")))):
            before = {path: path.read_text(encoding="utf-8") for path in source.parent.iterdir()}
            try:
                said(script, *bad)
                return f"the script goes on with a run that is over, or that has no log: {bad[0]}"
            except SystemExit:
                if {path: path.read_text(encoding="utf-8") for path in source.parent.iterdir()} != before:
                    return "the script writes something for a call that it refuses"
    if [row["step"] for row in rows] != ["1", "4", "4", "6", "9", "finished"] or [row["turn"] for row in rows[:5]] != ["Claude", "Claude", "Claude", "Charlie", "Claude"]:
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
            if any(row["step"] in script.STEPS and row.get("turn") not in ("Charlie", "Claude", script.NOBODY) and not (row.get("turn") and row.get("waits")) for row in rows):
                return f"{log.name}: a line does not say whose turn it was"
            now = field(parts(path.read_text(encoding="utf-8"))[0][1], "Now at")
            if script.place(rows) != now:
                return f"{log.name} and the report do not agree on the step: the report says {now}"
        elif "2026-12-25" <= path.name[:10] < "3" and path.name != "2026-12-25-one-live-page-and-automatic-shipping.md":  # older than the logs
            return f"{path.name}: the run has no log of its times"
    return None


# ---- The guardrails --------------------------------------------------------

RAILS, CHANGED = ["Line", "Number", "Kind", "What a script counts", "At the limit"], ["Date", "Line", "Number", "Kind", "Charlie's words"]


def g1(text):
    for words in ("It stops for Charlie only at steps 3 and 6", "is asked at his next turn", "the run does the rest until then", "is aborted in the same way, with one solution", "A warning that is passed stops nothing"):
        if words not in text:
            return f"PRINCIPLES.md does not say: {words}"
    if "goes to Charlie in a status printout, and nothing else" in text or '`python run.py ask "the question"` aborts a run' not in read("CLAUDE.md"):
        return "a question of a skill still stops a run, or CLAUDE.md does not name the command for a question that nothing can go on without"
    good = [{"step": step, "turn": turn, "steps": 9} for step, turn in (("2", "Claude"), ("3", "Charlie"), ("4", "Claude"), ("aborted", "Charlie"), ("4", "Claude"), ("6", "Charlie"))]
    if turns_reason(good) or not turns_reason(good + [{"step": "4", "turn": "Charlie"}]):
        return "a run that waits for Charlie at another step than 3 and 7 is not caught"
    for path in reports():
        if new_rules(path.name) and path.with_suffix(".times.jsonl").exists():
            reason = turns_reason([json.loads(line) for line in path.with_suffix(".times.jsonl").read_text(encoding="utf-8").splitlines()])
            if reason:
                return f"{path.name}: {reason}"
    script = load_script("run.py")
    with tempfile.TemporaryDirectory() as folder:
        source = Path(folder) / "runs" / "red.md"
        source.parent.mkdir()
        source.write_text(named_report("red", "Step 1. Goal"), encoding="utf-8")
        said(script, "step", "4", str(source)) if said(script, "step", "1", str(source)) else None
        if not refused(script.main, ["wait", str(source)]):
            return "a run can wait for Charlie in the middle of a step of Claude's"
        said(script, "ask", r"Which account is it, C:\Users\1 or \d?", str(source))
        html, report = load_page().write(source).read_text(encoding="utf-8"), source.read_text(encoding="utf-8")
        if "- **Now at:** Step 4. Build, aborted\n" not in report or not aborted_reason(report) or r"Which account is it, C:\Users\1 or \d?" not in html:
            return "a question that nothing can go on without does not abort the run, or the page does not show it"
        for words in (("step", "5"), ("part", "1", "2", "x"), ("step", "finished")):
            if "aborted" not in refused(script.main, [*words, str(source)]):
                return "a run goes on after it was aborted, without an answer of Charlie"
        if "why" not in refused(script.main, ["go", "yes", str(source)]) or source.read_text(encoding="utf-8") != report:
            return "a run goes on although its report does not say why it was aborted and what Claude recommends"
    if not hasattr(script, "passed"):
        return "no script says which warnings a run has passed"
    warned = "Work time in one run: 4 of 3 hours, 1 more"
    printed, report, _table, html = told_at_stop(240)
    if warned not in html or f"- **Warnings passed:** {warned}\n" not in printed or f"- **Warnings passed:** {warned}\n" not in report:
        return "the page and the message at step 6 do not say which warning was passed and by how much"
    printed, _report, _table, html = told_at_stop(170)
    if "- **Warnings passed:** None\n" not in printed or "more</p>" in html:
        return "a warning that was not passed is shown as passed"
    with tempfile.TemporaryDirectory() as folder:
        mine = plain_run(folder)
        worked_on(script, mine, 240)
        for words, step in ((["part", "1", "9", "x"], "4"), (["step", "5"], "5"), (["step", "6"], "6")):
            said(script, *words, str(mine))
            if script.read_log(script.log_of(mine))[-1]["step"] != step:
                return "a run that has worked for longer than the warning on time is aborted"
    return None


def plain_run(folder):
    """The report of a made-up run in a folder without git."""
    report = Path(folder) / "runs" / "red.md"
    report.parent.mkdir()
    report.write_text(named_report("red", "Step 4. Build"), encoding="utf-8")
    return report


def worked_on(script, report, minutes, *more):
    """Give a made-up run a log on which Claude has worked at step 4 this long; every further row changes the first one."""
    from datetime import datetime, timedelta
    start = datetime.now().astimezone() - timedelta(minutes=minutes)
    script.log_of(report).write_text("".join(json.dumps({"at": start.isoformat(), "turn": "Claude", "step": "4", "steps": 9, **row}) + "\n" for row in ({}, *more)), encoding="utf-8")


def turns_reason(rows):
    wrong = [row["step"] for row in rows if row.get("turn") == "Charlie" and row["step"] not in ("3", "6" if rows[0].get("steps") else "7", "aborted")]  # a run that began with ten steps waited at step 7
    return f"the run waited for Charlie at step {wrong[0]}, which is no turn of his" if wrong else None


def aborted_reason(report):
    """An aborted run that does not say why, or that brings no solution."""
    summary = (parts(report) or [("", "")])[0][1]
    if not field(summary, "Now at").endswith("aborted"):
        return None
    missing = [name for name in ("Why it was aborted", "Solution") if not field(summary, name) or field(summary, name).startswith("<")]
    return f"the run was aborted and the summary does not say: {missing[0]}" if missing else None


def rails_reason(text, counted):
    """Why the list of guardrails does not hold: a line that no script counts, a kind that does not exist, or a number or a kind that is not the last one Charlie gave."""
    numbers = next((rows[1:] for rows in tables(text) if rows[0] == RAILS), [])
    changes = next((rows[1:] for rows in tables(text) if rows[0] == CHANGED), [])
    if sorted(row[0] for row in numbers) != sorted(counted):
        return "3-guardrails.md does not hold exactly the lines that the script counts"
    if any(len(row) != len(RAILS) or row[2] not in ("Hard limit", "Warning") for row in numbers):
        return "a line of 3-guardrails.md is neither a hard limit nor a warning"
    if any(len(row) != len(CHANGED) or not re.fullmatch(r"\d{4}-\d\d-\d\d", row[0]) or not QUOTE.search(row[4]) for row in changes):
        return "a change of a guardrail has no date or no words of Charlie"
    latest = {row[1]: row[2:4] for row in changes}
    now = {row[0]: row[1:3] for row in numbers}
    wrong = [line for line in [*now, *latest] if latest.get(line) != now.get(line, ["taken off", "-"])]
    return f"a guardrail was changed without Charlie's words: {wrong[0]}" if wrong else None


def g2(_text):
    rules, script = read("human-doc/3-guardrails.md"), load_script("run.py")
    if not rules or not hasattr(script, "limits"):
        return "there is no list of guardrails, or no script that reads it"
    for words in ("You keep this list", "only on your words", "saved on its branch", "every other run goes on", "one solution", "A hard limit stops the run or refuses the next one", "A warning only warns"):
        if words not in rules:
            return f"3-guardrails.md does not say: {words}"
    line = "| Work time in one run | 3 hours | Warning |"
    if rails_reason(rules, script.COUNTED):
        return rails_reason(rules, script.COUNTED)
    if not rails_reason(rules.replace(line, "| Work time in one run | 9 hours | Warning |", 1), script.COUNTED) or not rails_reason(re.sub(r'"[^"\n]+" \|$', "he agreed |", rules, count=1, flags=re.M), script.COUNTED):
        return "a limit that changed without Charlie's words is not caught"
    if not rails_reason(rules.replace(line, "| Work time in one run | 3 hours | Hard limit |", 1), script.COUNTED):
        return "a kind that changed without Charlie's words is not caught"
    if {line: kind for line, (_number, _unit, kind) in script.rules().items()} != {row[0]: row[2] for rows in tables(rules) if rows[0] == RAILS for row in rows[1:]}:
        return "the script does not read the kind of each line from the list"
    if not rails_reason(re.sub(r"(?m)^\| Tries on [^\n]*tries \| Fixes[^\n]*\n", "", rules), [name for name in script.COUNTED if name != script.TRIES]):
        return "a limit that was taken off without Charlie's words is not caught"
    if re.search(r"at most \d", read("CLAUDE.md")) or "3-guardrails.md" not in read("CLAUDE.md"):
        return "CLAUDE.md still holds a limit of its own, or does not name the guardrails"
    sample = sample_report(now="Step 4. Build, aborted")[0]
    full = sample.replace("- **Now at:**", "- **Why it was aborted:** x\n- **Solution:** y\n- **Now at:**")
    if aborted_reason(full) or not aborted_reason(full.replace("- **Solution:** y\n", "")) or not aborted_reason(full.replace("aborted:** x", "aborted:** <why>")):
        return "an abort without a reason or without a solution is not caught"
    for path in reports():
        if aborted_reason(path.read_text(encoding="utf-8")):
            return f"{path.name}: {aborted_reason(path.read_text(encoding='utf-8'))}"
    return in_made_up_repo(limits_hold, script) or in_made_up_repo(clash_kept, load_script("run.py")) or time_as_hard_limit(load_script("run.py"))


FAILED = {"check": "made-up, 1", "passed": False}


def limits_hold(home, script):
    """A run just under each limit goes on. At the limit only that run is aborted, with its work saved on its own branch."""
    from datetime import datetime
    home = made_up_repo(home, script)
    one, two = script.open_run("one", "One"), script.open_run("two", "Two")
    mine, other = next((one / "runs").glob("*one.md")), next((two / "runs").glob("*two.md"))
    log, main = script.log_of(mine), git_at(home, "rev-parse", "main", "origin/main")
    last, one_more = lambda: script.read_log(log)[-1], ["try", "made-up, 1", str(mine)]
    script.passes = lambda _home, _where: False
    worked_on(script, mine, 1, FAILED)
    script.main(one_more)
    if last()["step"] != "4":
        return "a run is aborted before it reaches its limit on tries"
    if "aborted" not in refused(script.main, ["step", "aborted", str(mine)]) or last()["step"] != "4" or "aborted" in script.place(script.read_log(log)):
        return "a run can be marked as aborted by hand, without its work being saved"
    head = git_at(one, "rev-parse", "HEAD")
    (one / "work.txt").write_text("work\n", encoding="utf-8")
    told = said(script, *one_more)
    if last()["step"] != "aborted" or last()["limit"] != "Tries on one failing check":
        return "a run that reaches its limit on tries is not aborted"
    report = mine.read_text(encoding="utf-8")
    if script.git(one, "status", "--porcelain") or "work.txt" not in told or git_at(one, "rev-parse", "HEAD~1") != head or "work.txt" not in git_at(one, "show", "--name-only", "HEAD") or git_at(home, "rev-parse", "main", "origin/main") != main:
        return "after an abort the work is not saved on the branch of the run, or main has moved"
    if "**Why it was aborted:** <" not in report or "**Solution:** <" not in report or script.place(script.read_log(log)) != "Step 4. Build, aborted":
        return "after an abort the report does not ask Claude for the reason and one solution"
    script.main(["step", "2", str(other)])
    if script.read_log(script.log_of(other))[-1]["step"] != "2" or script.open_run("three", "Three") == one:
        return "another run does not go on after an abort, or a new one takes the folder of the aborted run"
    page = load_page()
    page.script = lambda _name: script
    mine.write_text(re.sub(r"\*\*Solution:\*\* <[^\n]*", "**Solution:** answer-one", re.sub(r"aborted:\*\* <[^\n]*", "aborted:** reason-one", report)), encoding="utf-8")
    html = page.write(other).read_text(encoding="utf-8")
    red, calm = view(html, mine.stem), view(html, other.stem)
    if 'class="gbox stop"' not in red or [words for words in ("reason-one", "answer-one", "leave it", "3 more tries", "saved on its branch", "Aborted at step 4 of 9") if words not in red] or 'class="gbox stop"' in calm or not page.waits(mine.read_text(encoding="utf-8")):
        return "the page does not show an aborted run with the reason, the solution and the replies, or shows it for another run"
    shares = dict(re.findall(r'data-line="([^"]+)" data-share="(\d+)"', calm))
    if (shares.get("Tries on one failing check"), shares.get("Runs open at once")) != ("0", "100") or len(shares) != 6 or calm.count("not measured yet") != 6 or calm.index("Hard limits") > calm.index("Warnings."):
        return "the page does not show how close a run is to each hard limit and each warning, or guesses a number that nobody measured"
    if "limit" not in refused(script.main, ["go", "go on", str(mine)]):
        return "an aborted run goes on while as many runs are open as the limit allows"
    script.main(["stop", str(next(path for path in home.parent.glob("*/runs/*three.md")))])
    if not refused(script.main, ["go", " ", str(mine)]):
        return "an aborted run goes on without words of Charlie"
    script.main(["go", "one more time", str(mine)])
    if last()["step"] != "4" or last().get("go") != "one more time" or "**Solution:**" in mine.read_text(encoding="utf-8") or "answer-one" not in mine.read_text(encoding="utf-8"):
        return "after Charlie's answer the run does not go on, or the report forgets why it was aborted"
    answers = iter([False, False, True, False, False, False])  # the first two show that his answer starts the count again
    script.passes = lambda _home, _where: next(answers)
    for wanted in ("4", "4", "4", "4", "4", "aborted"):
        script.main(one_more)
        if last()["step"] != wanted:
            return "tries on a failing check are not counted one by one, or a pass or Charlie's answer does not start the count again"
    script.passes = lambda _home, _where: False
    lock = one / git_at(one, "rev-parse", "--git-path", "index.lock")
    lock.write_text("", encoding="utf-8")
    worked_on(script, mine, 1, FAILED, FAILED)
    if "not saved" not in refused(script.main, one_more):
        return "an abort that git refuses to save is shown as saved"
    lock.unlink()
    git_at(one, "switch", "-q", "-c", "elsewhere")
    worked_on(script, mine, 1, FAILED, FAILED)
    if "not saved" not in refused(script.main, one_more) or last()["step"] != "aborted":
        return "work of an aborted run that is not saved is not named"
    shown = view(page.write(other).read_text(encoding="utf-8"), mine.stem)
    if "not saved" not in shown or "saved on its branch" in shown:
        return "the page says the work is saved when it is not"
    return None


def clash_kept(home, script):
    """A run that is aborted while it takes in main and a file clashes: the clash is not saved as solved, and the run says so."""
    home = made_up_repo(home, script)
    one = script.open_run("one", "One")
    mine = next((one / "runs").glob("*one.md"))
    base = git_at(one, "rev-parse", "HEAD")
    for branch, words in (("side", "theirs"), (git_at(one, "branch", "--show-current"), "ours")):
        git_at(one, "switch", "-q", *(["-c", branch, base] if branch == "side" else [branch]))
        (one / "clash.txt").write_text(f"{words}\n", encoding="utf-8")
        git_at(one, "add", "clash.txt")
        git_at(one, "commit", "-q", "-m", words)
    head = git_at(one, "rev-parse", "HEAD")
    if script.git(one, "merge", "side", check=False) == 0:
        return "the made-up clash is none"
    page = load_page()
    page.script = lambda _name: script
    for solved in (False, True):  # the second time somebody told git that the clash is solved, with its marks still in the file
        git_at(one, "add", "clash.txt") if solved else None
        told = refused(script.main, ["ask", "Which one?", str(mine)]) if not solved else refused(script.abort, mine, "x", "x")
        shown = view(page.write(mine).read_text(encoding="utf-8"), mine.stem)
        if git_at(one, "rev-parse", "HEAD") != head or "not saved" not in told or "merge" not in told or "not saved" not in shown or "saved on its branch" in shown:
            return "an abort in the middle of a merge saves the clash as solved, or does not say that the work is not saved"
        if not solved and "clash.txt" not in git_at(one, "diff", "--name-only", "--diff-filter=U"):
            return "after an abort in the middle of a merge git takes the clash as solved"
        script.log_of(mine).write_text("".join(json.dumps(row) + "\n" for row in script.read_log(script.log_of(mine))[:-1]), encoding="utf-8")
    return None


def time_as_hard_limit(script):
    """If Charlie ever makes the time a hard limit again, the kind in his list is enough: the run is aborted, and after his answer it is not aborted again for time it had used before."""
    with tempfile.TemporaryDirectory() as folder:
        mine, script.ROOT, script.folders = plain_run(folder), Path(folder), lambda *_repo: {}
        (Path(folder) / "human-doc").mkdir(exist_ok=True)
        (Path(folder) / "human-doc" / "3-guardrails.md").write_text(made_up_limits({"Work time in one run": "3 hours | Hard limit"}), encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()):
            return time_ends_a_run(script, mine)


def time_ends_a_run(script, mine):
    from datetime import datetime, timedelta
    last = lambda: script.read_log(script.log_of(mine))[-1]
    for minutes, wanted in ((179, "6"), (181, "aborted"), (420, "aborted")):
        worked_on(script, mine, minutes)
        script.main(["step", "6", str(mine)])
        if last()["step"] != wanted:
            return "the kind of a line in the list does not decide whether the run is aborted, or it shows only after Charlie has answered"
    if "7 hours" not in last()["count"]:
        return f"an abort after 7 hours of work says another number: {last()['count']}"
    mine.write_text(re.sub(r"\*\*Solution:\*\* <[^\n]*", "**Solution:** y", re.sub(r"aborted:\*\* <[^\n]*", "aborted:** x", mine.read_text(encoding="utf-8"))), encoding="utf-8")
    script.main(["go", "one more time", str(mine)])
    if last()["step"] != "6":
        return "a run is aborted again at the moment Charlie lets it go on"
    ago = lambda minutes: (datetime.now().astimezone() - timedelta(minutes=minutes)).isoformat()
    for minutes, wanted in ((179, "4"), (181, "aborted")):
        worked_on(script, mine, 420 + minutes, {"at": ago(minutes), "step": "aborted", "turn": "Charlie", "limit": "Work time in one run"}, {"at": ago(minutes), "go": "one more time"})
        script.main(["part", "1", "9", "x", str(mine)])
        if last()["step"] != wanted:
            return "a run that Charlie let go on is aborted again for time it had already used, or never again"
    return None


def g3(text):
    for words in ("for what and since when", "stands still", "never for the merge or the verdict of another run", "python run.py wait"):
        if words not in side(text):
            return f"PRINCIPLES.md does not say: {words}"
    if "python run.py wait" not in read("CLAUDE.md"):
        return "CLAUDE.md does not name the command for a run that waits for the code of another run"
    script = load_script("run.py")
    if not hasattr(script, "wait"):
        return "no script logs that a run waits, or sees that one stands still"
    return in_made_up_repo(waits_told, script)


def waits_told(home, script):
    """Two runs, one of which waits for the code of the other or shows no sign of work: what the log and the page say of it."""
    from datetime import datetime, timedelta
    home = made_up_repo(home, script)
    one, two = script.open_run("one", "One"), script.open_run("two", "Two")
    mine, other = next((one / "runs").glob("*one.md")), next((two / "runs").glob("*two.md"))
    page = load_page()
    page.script = lambda _name: script
    shown = lambda built_from=mine: re.sub(r"<[^>]+>", "", (html := page.write(built_from).read_text(encoding="utf-8")).split("</nav>")[0] + view(html, mine.stem))
    ago = lambda minutes: datetime.now().astimezone() - timedelta(minutes=minutes)
    hours = lambda: script.counts(mine, script.read_log(script.log_of(mine)), datetime.now().astimezone())["Work time in one run"]
    waiting = ["wait", other.stem, "how a run ends", str(mine)]
    worked_on(script, mine, 90, {"at": ago(60).isoformat(), "turn": "Charlie", "step": "3"})
    if not refused(script.main, waiting):
        return "a run that waits for Charlie can be logged as waiting for something else"
    worked_on(script, mine, 1)
    for name in ("no-such-run", mine.stem):
        if not refused(script.main, ["wait", name, "x", str(mine)]):
            return "a run can wait for a run that does not exist, or for itself"
    script.main(waiting)
    row = script.read_log(script.log_of(mine))[-1]
    if row["step"] != "4" or row["turn"] in ("Claude", "Charlie") or other.stem not in row["waits"] or "how a run ends" not in row["waits"]:
        return "the log of a run that waits does not say for what, or still says that it is Claude's turn"
    hour = ago(60)
    worked_on(script, mine, 90, {**row, "at": hour.isoformat()})
    if round(hours(), 2) != 0.5:
        return f"an hour of waiting counts as work: {hours():.2f} hours and not 0.5"
    told = shown()
    if [words for words in ("how a run ends", "1 h 00 min", hour.strftime("%H:%M"), "step 4 of 9, waits") if words not in told] or "can go on" in told or "Expected done" in told:
        return "the page does not say what a run waits for and since when, or gives a time at which it is done"
    alike = lambda one: re.sub(r"\d\d:\d\d|<li><b>Expected</b>.*?</li>", "", page.status_part([{**row, "at": hour.isoformat(), "waits": "x", **one}], datetime.now().astimezone())).split("<li>")[-1].split(".")[0]
    if alike({}).replace("another run", "the computer") != alike({"turn": script.COMPUTER, "full": ["Processor in use"]}) or "Waiting for another run" not in told or "It waits for" in told:
        return "a run that waits for other code and one that waits for the computer do not look the same on the page"
    script.main(waiting)
    if script.read_log(script.log_of(mine))[-1]["at"] != hour.isoformat():
        return "a run that logs the same wait again forgets since when it waits"
    for ended in ("stopped", "aborted"):
        script.log_of(other).write_text("".join(json.dumps({"at": ago(9).isoformat(), "step": step, "turn": "Charlie", "steps": 9}) + "\n" for step in ("4", ended)), encoding="utf-8")
        if "may never come" not in shown() or "may never come" not in said(script, *waiting):
            return f"a run waits for the code of a run that was {ended}, and nobody says that it may never come"
    script.log_of(other).write_text(json.dumps({"at": ago(9).isoformat(), "step": "5", "turn": "Claude", "steps": 9}) + "\n", encoding="utf-8")
    (two / "code.txt").write_text("x\n", encoding="utf-8")
    if "can go on" in shown():
        return "a run can go on with code of another run that is not committed"
    git_at(two, "add", "code.txt")
    git_at(two, "commit", "-q", "-m", "work")
    if "can go on" not in shown():
        return "the page does not say that a run can go on when the code it waits for is at step 5 and committed"
    (two / "TESTED.md").write_text("made-up\n", encoding="utf-8")
    if "can go on" not in shown():
        return "code that is committed does not count as settled when only a file that the scripts write has changed"
    if "settled" not in refused(script.main, waiting):
        return "a run can wait for the merge or the verdict of a run whose code is settled"
    script.log_of(other).write_text(json.dumps({"at": ago(9).isoformat(), "step": "7", "turn": "Claude", "steps": 9}) + "\n", encoding="utf-8")
    if "can go on" in shown():
        return "code that goes back to be corrected counts as settled"
    for step, settled in (("5", False), ("6", True), ("8", False), ("9", True)):
        script.log_of(other).write_text(json.dumps({"at": ago(9).isoformat(), "step": step, "turn": "Claude"}) + "\n", encoding="utf-8")
        if ("can go on" in shown()) != settled:
            return f"the code of a run that began with ten steps {'does not count' if settled else 'counts'} as settled at its step {step}"
    git_at(two, "add", "-A")
    git_at(two, "commit", "-q", "-m", "all")
    script.log_of(other).write_text(json.dumps({"at": ago(9).isoformat(), "step": "7", "turn": "Claude", "steps": 9}) + "\n", encoding="utf-8")  # only the merge can settle it now
    if "can go on" in shown():
        return "code that goes back to be corrected counts as settled after it was settled once"
    before, _moved = git_at(home, "rev-parse", "origin/main"), git_at(home, "update-ref", "refs/remotes/origin/main", git_at(two, "rev-parse", "HEAD"))
    if "can go on" not in shown():
        return "the page does not say that a run can go on when the run it waits for is merged"
    git_at(home, "update-ref", "refs/remotes/origin/main", before)
    def silent(minutes, **row):  # no file of the folder has changed since then
        worked_on(script, mine, minutes, *[{"at": ago(minutes).isoformat(), **row}] * bool(row))
        for path in one.rglob("*"):
            os.utime(path, (ago(minutes).timestamp(),) * 2) if path.is_file() else None
        return ago(minutes)
    silent(30)
    if "stands still" in shown():
        return "a run counts as standing still before the minutes in the list are over"
    quiet, before = silent(31.2), script.read_log(script.log_of(mine))
    if "stands still" not in shown(other):
        return "the page that is built from another run does not show that a run stands still"
    if script.read_log(script.log_of(mine)) != before:
        return "building the page from one run writes into the log of another run"
    told = shown()
    if "step 4 of 9, stands still" not in told or "Standing still: 31 of 30 minutes, 1 more" not in told or quiet.strftime("%H:%M") not in told or hours() > 0.01:
        return "a run without a sign of work for longer than the list allows is not shown as standing still, or that time counts as work"
    shown()
    (one / "work.txt").write_text("x\n", encoding="utf-8")
    told = shown()
    if "stands still" in told:
        return "a run in whose folder a file has just changed counts as standing still"
    if "Standing still: 31 of 30 minutes, 1 more" not in told or hours() > 0.01:
        return f"one changed file turns the time a run stood still into work: {hours():.2f} hours"
    if [row["turn"] for row in script.read_log(script.log_of(mine))] != ["Claude", "nobody", "Claude"]:
        return "the log does not say from when to when a run stood still, or says it more than once"
    (one / "work.txt").unlink()
    job = {"waits": "all checks", "full": ["Processor in use"], "since": ago(121).isoformat()}
    note = script.computer().hold(home / "pages" / "waits-made-up.json", {**job, "what": job["waits"], "report": str(mine.resolve())})
    silent(120.2, **job)
    told = shown()
    if "stands still" not in told or "Waiting for the computer" not in told or "that time counts" in told or hours() > 0.01:
        return f"a run at Claude's turn that shows no sign of work while a job waits for the computer does not stand still, or that time counts: {hours():.2f} hours"
    script.main(["part", "1", "9", "x", str(mine)])
    if hours() > 0.01 or "Standing still: 120 of 30 minutes, 90 more" not in shown() or "Waiting for the computer" not in shown():
        return "the next logged line hides that a run stood still while a job waited for the computer, or that the job still waits"
    silent(120.2, **job)
    shown()
    note.close()
    if "Waiting for the computer" in shown():
        return "a job that has its room is still told as waiting, because the run stood still meanwhile"
    silent(45.2)
    script.main(["part", "1", "9", "x", str(mine)])
    rows = script.read_log(script.log_of(mine))
    if [row["turn"] for row in rows].count("Claude") != 2 or len(rows) != 3 or hours() > 0.01 or "Standing still: 45 of 30 minutes, 15 more" not in shown() or "stands still" in shown():
        return "when a run goes on after it stood still, the log or the page forgets that time, or it counts as work"
    silent(45.2)
    script.main(["step", "6", str(mine)])
    if "stands still" in shown() or script.counts(mine, script.read_log(script.log_of(mine)), datetime.now().astimezone() + timedelta(hours=3))["Standing still"] > 60:
        return "a run that waits for Charlie counts as standing still"
    return None


# ---- Other repos ------------------------------------------------------------

def other_repos():
    """The checks on other repos, from tests/adopt.py next to this file."""
    spec = importlib.util.spec_from_file_location("adopt_checks", Path(__file__).with_name("tests") / "adopt.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.ROOT = ROOT
    return module.begin, module.a_list, module.a_adopt, module.a_drive, module.a_page, module.a_own, module.a_version, module.a_private


begin_others, a_list, a_adopt, a_drive, a_page, a_own, a_version, a_private = other_repos()


# ---- This computer ---------------------------------------------------------

def this_computer():
    """The checks on the limits for this computer, from tests/machine.py next to this file."""
    spec = importlib.util.spec_from_file_location("machine_checks", Path(__file__).with_name("tests") / "machine.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    vars(module).update({name: globals()[name] for name in ("ROOT", "load_script", "read", "side", "in_made_up_repo", "named_report", "rails_reason", "made_up_limits", "refused", "said", "view")})
    return module.m_limits, module.m_waits, module.m_told, module.m_side


m_limits, m_waits, m_told, m_side = this_computer()


# ---- Charlie's control ----------------------------------------------------------

def his_control():
    """The checks on Charlie's control and on how the tests get better, from tests/control.py next to this file."""
    spec = importlib.util.spec_from_file_location("control_checks", Path(__file__).with_name("tests") / "control.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    vars(module).update({name: globals()[name] for name in ("ROOT", "load_script", "read", "section", "tables", "parts", "field", "at_step", "reports", "new_rules", "sample_report", "refused", "load_page", "flowchart", "card", "step_bodies")}, in_a_repo=in_made_up_repo, a_repo=made_up_repo, git_at=git_at, adopted_list=a_list, first_failing=first_failing)
    return module


control = his_control()
c_folder, c_bug, c_gone, c_promises, c_one_question, c_sorting, k_chat, k_offer = (getattr(control, name) for name in ("c_folder", "c_bug", "c_gone", "c_promises", "c_one_question", "c_sorting", "k_chat", "k_offer"))


# ---- Core status, the task of this repo for the core scheduler ------------------

ASK_ONE = "| 1 | what-one | advice-one | why-one | \"reply-one\" |"
FORM = {"needs_you": None, "blocked": 2, "failed": 2, "succeeded": 2, "progress": 5, "sections": None, "details": None}  # the parts of an answer, and how many cells a row has


def told_in(report, name, words):
    """Change one line of a made-up report."""
    text = report.read_text(encoding="utf-8")
    report.write_text(re.sub(rf"(?m)^- \*\*{name}:\*\* .*$", lambda _old: f"- **{name}:** {words}", text, count=1), encoding="utf-8")


def decide(report, rows):
    """Write the table of decisions into a made-up report."""
    table = "\n".join(["| " + " | ".join(DECISIONS) + " |", "| --- | --- | --- | --- | --- |", *rows]) if rows else "<the table of decisions>"
    report.write_text(re.sub(r"(?ms)^(<the table of decisions|\| #|\| \d).*?(?=^## )", lambda _old: table + "\n\n", report.read_text(encoding="utf-8"), count=1), encoding="utf-8")


def status_repo(home, script):
    """A made-up repo with two open runs and three finished ones, the oldest without a log, and the task that looks at it."""
    home = made_up_repo(home, script)
    one, two = script.open_run("one", "One"), script.open_run("two", "Two")
    mine, other = next((one / "runs").glob("*one.md")), next((two / "runs").glob("*two.md"))
    (mine.parent / "2025-01-01-white.md").write_text(named_report("white", "Finished"), encoding="utf-8")
    for name, day in (("green", 2), ("blue", 3)):  # the name says another order than the end
        past = mine.parent / f"2025-01-0{5 - day}-{name}.md"
        past.write_text(named_report(name, "Finished"), encoding="utf-8")
        script.log_of(past).write_text(f'{{"at": "2025-01-01T10:00:00-08:00", "step": "1", "turn": "Claude"}}\n{{"at": "2025-01-0{day}T10:00:00-08:00", "step": "finished"}}\n', encoding="utf-8")
    for report in (mine, other):
        told_in(report, "Page", "[the page](https://claude.ai/artifact/page-one) (updated)" if report == mine else "https://claude.ai/artifact/page-one, updated")
        text = re.sub(r"(## Where each idea goes\n\n[^\n]*\n[^\n]*\n)", r"\1| idea-one | The tests, 1 | A part is missing: promise 1 | - |\n", report.read_text(encoding="utf-8"), count=1)  # nothing is built before a yes that the report quotes
        report.write_text(re.sub(r"(?m)^## Step 3\. .*$", lambda head: head[0] + '\n\nThe answer: "word-yes".', text, count=1).replace("## Test cases that go or change\n", "## Test cases that go or change\n\nNo old test case goes or changes.\n", 1), encoding="utf-8")
    task = load_script("schedule/task.py")

    def look(**stand_ins):
        """The answer, made with other functions in the place of some of the task."""
        kept = {name: getattr(task, name) for name in stand_ins}
        vars(task).update(stand_ins)
        try:
            return task.answer(home)
        finally:
            vars(task).update(kept)
    return home, mine, other, look


def misfit(said):
    """Why an answer does not fit the form of the core scheduler, or None. FORM.md over there has the whole form; this is what a task can get wrong."""
    line = lambda words, most=300: isinstance(words, str) and words.strip() and len(words) <= most and words.isprintable()
    if list(said) != list(FORM):
        return f"the parts are {', '.join(said)}"
    for name, cells in FORM.items():
        for row in said[name] if cells else []:
            if len(row) != cells or not all(line(cell) for cell in row if not isinstance(cell, int)):
                return f"a row in {name} does not fit: {row}"
    for item in said["needs_you"]:
        if not all(line(item[key]) for key in ("item", "where")) or not item["ask"] or not all(line(ask[key]) for ask in item["ask"] for key in ("q", "advice", "why", "answer")):
            return f"a question does not fit: {item}"
    for part in said["sections"]:
        if part["type"] == "table" and not all(len(row) == len(part["cols"]) and all(cell is None or line(cell) for cell in row) for row in part["rows"]) or part["type"] == "link" and not re.fullmatch(r"https://\S+", part["url"]):
            return f"a section does not fit: {part['title']}"
    return None


def answer_rows(said, name):
    return next((part["rows"] for part in said["sections"] if part["id"] == name), [])


def j_answer(_text):
    if load_script("schedule/task.py") is None:
        return "no task tells the core scheduler how the runs stand"
    import tomllib
    joined = tomllib.loads(read("schedule/task.toml"))
    if (joined["id"], joined["title"], joined["every"], joined["run"]) != ("core-status", "Core status", "30min", ["python", "task.py"]):
        return "the task does not join as Core status, every 30 minutes"
    if re.search(r"(?i)anthropic|openai|claude -p|urllib|requests|http\.client|socket", read("schedule/task.py")):
        return "the task may ask an AI or the internet for its words"
    if re.search(r"\bnow\(|\btoday\(|\btime\.|looked\(|warnings_line\(|random", read("schedule/task.py")):
        return "the task uses the clock, so its words change with the time and not with the runs"
    return in_made_up_repo(answer_told, load_script("run.py"))


def answer_told(home, script):
    """What the answer says through a whole run, with a second run beside it: what is wrong with it, or None."""
    _home, mine, other, look = status_repo(home, script)
    asked = lambda said: {item["item"]: item["ask"] for item in said["needs_you"]}
    state = lambda said: {row[0]: row[1:3] for row in answer_rows(said, "runs")}
    step = lambda n, report=mine: script.main(["step", n, str(report)])
    step("2")
    said = look()
    if misfit(said) or asked(said) or list(state(said).items()) != [("Two", ["1. Goal", "Claude works"]), ("One", ["2. Promises", "Claude works"]), ("Blue", ["9. Ship", "finished"]), ("Green", ["9. Ship", "finished"]), ("White", ["9. Ship", "finished"])]:
        return f"with two runs at work the answer is wrong: {misfit(said) or state(said)}"
    if [row[:4] for row in said["progress"]] != [["Two", 0, 9, "steps"], ["One", 1, 9, "steps"]] or said["progress"][1][4] != "now 2. Promises, then 3. Yes (you)":
        return "the progress does not say how many steps are done and what comes next"
    if [row[0] for row in said["succeeded"]] != ["Blue", "Green", "White"] or [part["url"] for part in said["sections"] if part["type"] == "link"] != ["https://claude.ai/artifact/page-one"]:
        return "the finished run or the link to the page is missing"
    for n in ("3", "6"):
        step(n)
        decide(mine, [])
        half = asked(look())
        decide(mine, [ASK_ONE, ASK_ONE.replace("| 1 |", "| 2 |").replace("-one", "-two").replace("what-two", "long " * 100).replace("why", "\u200bwhy")])
        said = look()
        if misfit(said) or list(half) != [f"One, step {n}. {script.STEPS[n]}"] or list(half) != list(asked(said)):
            return f"at step {n} the run does not stand under NEEDS YOU, also while its questions are not written: {misfit(said) or list(half)}"
        if [ask["q"][:8] for ask in asked(said)[list(half)[0]]] != ["what-one", "long lon"] or asked(said)[list(half)[0]][0] != {"q": "what-one", "advice": "advice-one", "why": "why-one", "answer": '"reply-one"'} or said["needs_you"][0]["where"] != "the chat with Claude Code":
            return "a decision is not there with the advice, the reason, the words to answer with and where"
        if "long " * 99 not in said["details"]["runs"]["One"]:
            return "the background cuts a long decision"
        if state(said)["One"][1] != "waits for you" or list(state(said))[0] != "One":
            return "a run that waits for Charlie does not stand first, or not as waiting"
        decide(mine, [ASK_ONE, "| 2 | what-two | <not yet> |  | ` |", "| 3b | what \\| three | a | b | c |", "| - | <b> what-four | a | b | c |"])  # one row is half written and one is cut in parts by its sign
        said, html = look(), load_page().write(mine).read_text(encoding="utf-8")
        rows = asked(said)[list(half)[0]]
        if misfit(said) or len(rows) != 4 or rows[0]["q"] != "what-one" or [rows[1][key] for key in ("q", "advice", "why", "answer")] != ["what-two", *["not written yet"] * 3] or "three" not in rows[2]["q"] or "what-four" not in rows[3]["q"]:
            return f"one row that is not right hides decisions, or is not told: {misfit(said) or rows}"
        if [cell for cell in ("what-one", "advice-one", "why-one", "what-two") if cell not in html or cell not in said["details"]["runs"]["One"]]:
            return "the page, NEEDS YOU and the background do not have the same decisions"
        decide(mine, [ASK_ONE])  # real reports keep the table after the answer, and the summary says that nothing is needed
        told_in(mine, "Needs Charlie", "Nothing now. The decisions below are answered.")
        if not asked(look()):
            return "words that are left in the summary silence a stop"
        step("4")
        if asked(look()) or "wait for no answer" not in look()["details"]["runs"]["One"]:
            return "a decision that Charlie has answered is asked again, or told as one that waits"
        told_in(mine, "Needs Charlie", "Your yes.")
        if list(asked(look())) != ["One, step 4. Build"]:
            return "a decision that the page shows between two stops is left out"
        decide(mine, [])
    told_in(mine, "Needs Charlie", "Nothing: Charlie paused this run until later.")
    step("3")
    said = look()
    if asked(said) or answer_rows(said, "runs")[1] != ["One", "3. Yes", "paused by you", "4. Build"] or [row[0] for row in said["progress"]] != ["Two"]:
        return "a run that Charlie paused asks something, has no line, or looks as if it goes on"
    told_in(mine, "Needs Charlie", "Nothing until the next stop.")
    step("4")
    script.main(["wait", other.stem, "word-wait", str(mine)])
    if not [row for row in look()["blocked"] if row[0] == "One" and "word-wait" in row[1]]:
        return "a run that waits for another one does not stand under BLOCKED"
    script.move(mine, "4", turn=script.COMPUTER, waits="all checks", full=[], since="2026-01-01T10:00:00-08:00")
    if [row[1] for row in look(ended=lambda _path, log: log)["blocked"]] != ["all checks"]:
        return "a run that waits for the computer does not stand under BLOCKED"
    step("4")
    lost = look(background=lambda _one: 1 / 0)
    if sorted(row[0] for row in lost["failed"]) != ["One", "Two"] or len(answer_rows(lost, "runs")) != 5:
        return "a background that cannot be made stops the answer, or is not told"
    decide(mine, [ASK_ONE])
    script.main(["ask", "question-one", str(mine)])
    ask = asked(look()).get("One, aborted at step 4. Build", [{}, {}])
    if "question-one" not in ask[0].get("q", "") or ask[0]["advice"] != "not written yet" or ask[1:] != [{"q": "what-one", "advice": "advice-one", "why": "why-one", "answer": '"reply-one"'}]:
        return "right after an abort its question is not told, or the decisions on the table are left out"
    decide(mine, [])
    told_in(mine, "Why it was aborted", "reason-one")
    told_in(mine, "Solution", "solution-one")
    said = look()
    ask = asked(said).get("One, aborted at step 4. Build", [{}])[0]
    if misfit(said) or "question-one" not in ask.get("q", "") or (ask["advice"], ask["why"]) != ("solution-one", "reason-one") or '"do it"' not in ask["answer"]:
        return "an aborted run does not ask its question with the solution, the reason and the words to answer with"
    events = answer_rows(said, "events")
    if len(events) != 10 or [row[0] for row in events] != sorted((row[0] for row in events), reverse=True) or events[0][1:] != ["One", "aborted: question-one"]:
        return f"the last events are not there, the newest first: {events[:2]}"
    if look() != said:
        return "the same state of the runs gives other words"
    if [words for words in ("reason-one", "solution-one", "question-one") if words not in said["details"]["runs"]["One"]]:
        return "the background does not say why a run was aborted and what the solution is"
    script.main(["go", "words-go", str(mine)])
    if "reason-one" not in look()["details"]["runs"]["One"] or look()["sections"][1]["rows"][0][2] != "goes on: words-go":
        return "after the answer to an abort the background does not say what it was"
    script.abort(mine, script.TRIES, "3 tries")
    told_in(mine, "Solution", "solution-two\n- **Not saved:** not-saved-one")
    said = look()
    if "\"3 more tries\"" not in str(said["needs_you"]) or "not-saved-one" not in said["details"]["runs"]["One"]:
        return "after an abort at a limit the words to answer with, or what is not saved, are missing"
    script.main(["stop", str(mine)])
    return None if ["One", "4. Build", "stopped", None] in answer_rows(look(), "runs") else "a stopped run does not stand as stopped"


def j_background(_text):
    return "no task holds the background" if load_script("schedule/task.py") is None else in_made_up_repo(background_told, load_script("run.py"))


def background_told(home, script):
    """What the background says of an open run, a paused one and a finished one, and what it leaves out."""
    _home, mine, other, look = status_repo(home, script)
    private = ("C:\\Users\\somebody\\secret", "/home/somebody/secret", "somebody@example.org", "secret-code", "ghp_" + "a1" * 10, "~/secret", "/mnt/c/secret", "first.last", "Surname", "sk-abc123def456gh7", "ghp_a1b2c3d4e5f6", "-----BEGIN PGP MESSAGE", "hunter22")
    text = named_report("red", "Step 6. Real run").replace("| a2 | b3 | word-two | bad |", "| a2 | b3 | word-two | blocked |").replace("<waiting for Charlie's verdict at step 6; later, finished, or the step where the run stopped and why>", f"result-one {private[0]} and {private[1]}, {private[2]}, {private[4]}, {private[5]}, {private[6]}, {private[7]}+tag@example.org, C:\\Users\\Name {private[8]}\\code, C:\\Users\\name is one/two, {private[9]}, {private[10]}, {private[11]}, password: {private[12]}\n\n```\n{private[3]}\n```", 1)
    for old, new in ((r'"<the goal in Charlie.s own words>"', '"goal-one"'), (r"<Charlie's yes and his edits[^\n]*", 'He said: "yes-one"'), (r"<written at step 6 by `python page.py message`>", "[7 open](https://github.com/a/b/issues)")):
        text = re.sub(old, lambda _old, new=new: new, text)
    mine.write_text(text, encoding="utf-8")
    decide(mine, [ASK_ONE, ASK_ONE.replace("| 1 |", "| 2 |").replace("-one", "-second")])
    decide(other, [ASK_ONE.replace("-one", "-later")])
    told_in(other, "Goal", '"goal-two"')
    told_in(other, "Needs Charlie", "Nothing: Charlie paused this run until later.")
    (_home / "TESTED.md").write_text(read("TESTED.md"), encoding="utf-8")
    said = look()
    details = said["details"]
    if sorted(details["runs"]) != ["Red", "Two"]:
        return f"the background is not there for each run that is not over: {sorted(details['runs'])}"
    red = details["runs"]["Red"]
    for words in ("goal-one", "result-one", "Now at step 6 of 9", "Here since: 20", "what-second", "is one/two", "red-promise-one-as-approved", "red-when-one", "red-must-one", "never-one", "old-one", "picture-one", "box-one (note-one) leads to box-two (note-two): word-one", "box-two (note-two) is blocked at box-three (note-three)", "red-built-one", "hole-one",
                  "for-one", "against-one", "what-one", "advice-one", "why-one", '"reply-one"', "yes-one", "- Weak checks: [7 open](https://github.com/a/b/issues)", "red-fact-4-a", "7. Correction"):
        if words not in red:
            return f"the background does not hold: {words}"
    if [words for words in ("goal-two", "Charlie paused this run until later.", "what-later", "why-later") if words not in details["runs"]["Two"]]:
        return "the background of a paused run does not say its goal, its decisions and that it is paused"
    if [row.split(".")[0] for row in details["over"]] != ["Blue: finished", "Green: finished", "White: finished"]:
        return "a run that is over does not have one line"
    everything = json.dumps(said, ensure_ascii=False)
    if "ab12" in load_script("schedule/task.py").clean("db_pwd: ab12cd34ef"):
        return "a password without quotes stays in the answer"
    if "red-case-one" in everything or [words for words in private if json.dumps(words)[1:-1] in everything]:
        return "the answer holds test cases, or something that belongs to this computer only"
    for words in ("nine steps", "is aborted until Charlie answers", "only in the chat with Claude Code", "never answer for Charlie"):
        if words not in details["about"]:
            return f"the background does not tell its reader: {words}"
    if "Weak checks" not in details["issues"] or "https://github.com/" not in details["issues"]:
        return "the background does not hold the open issues"
    (_home / "TESTED.md").write_text("- **Issues:** https://github.com/a/b/issues\n- **Faults not fixed:** 1 planned, 0 accepted\n- **Weak checks:** 0\n- **Rests on Claude:** 0\n\n## Faults that are not fixed\n\n- fault-merged, planned: later\n", encoding="utf-8")
    git_at(_home, "add", "TESTED.md")
    git_at(_home, "commit", "-q", "-m", "tested")
    git_at(_home, "update-ref", "refs/remotes/origin/main", "HEAD")
    (_home / "TESTED.md").write_text("old", encoding="utf-8")
    if "fault-merged" not in look()["details"]["issues"]:
        return "the open issues are not the ones of the newest main, or the planned faults are left out"
    mine.write_text(mine.read_text(encoding="utf-8").replace("Step 6. Real run", "Step 4. Build", 1), encoding="utf-8")
    if "red-built-one" in look()["details"]["runs"]["Red"]:
        return "before step 6 the background tells what an earlier pass built, and the page does not"
    other.write_text(other.read_text(encoding="utf-8").replace("# Run report: Two", "# Run report: red"), encoding="utf-8")
    said = look()
    if len(said["details"]["runs"]) != 2 or len({row[0] for row in answer_rows(said, "runs")}) != 5:
        return "of two runs with the same name one is lost"
    return None


def j_looks(_text):
    if load_script("schedule/task.py") is None:
        return "there is no task that looks"
    for name in ("run.py", "page.py", "machine.py"):
        if re.search(r"schedule|task\.py", read(name)):
            return f"{name} knows the task, so a run could wait for it"
    return in_made_up_repo(only_looked, load_script("run.py"))


def only_looked(home, script):
    """The task as the scheduler starts it: it changes no file, prints one answer and nothing else, and a report it cannot read takes nothing else along."""
    where = home / "copy"
    shutil.copytree(ROOT, where, ignore=shutil.ignore_patterns(".git", "pages", "__pycache__", "runs"))
    git_at(home, "init", "-q", "-b", "main", str(where))
    (where / "runs").mkdir()
    for name, now in (("red", "Step 4. Build"), ("blue", "Step 5. Evidence"), ("grey", "Step 4. Build")):
        (where / "runs" / f"{name}.md").write_text(named_report(name, now), encoding="utf-8")
    (where / "runs/odd.md").write_text("# Run report: odd\n", encoding="utf-8")
    (where / "runs/blue.times.jsonl").write_text("no log", encoding="utf-8")
    (where / "runs/grey.times.jsonl").write_text('{"at": "2025-01-01T10:00:00-08:00", "step": "4", "turn": "Claude", "steps": 9, "waits": "a job that is gone", "since": "2025-01-01T10:00:00-08:00"}\n', encoding="utf-8")  # a page would write its end into the log
    seen = lambda: {str(path): (path.stat().st_mtime_ns, path.read_bytes()) for path in sorted(where.rglob("*")) if path.is_file()}
    before = seen()
    done = subprocess.run([sys.executable, "task.py"], cwd=where / "schedule", capture_output=True, text=True, encoding="utf-8")
    if done.returncode or seen() != before:
        return f"the task fails or changes a file: {done.stderr[-200:] or [name for name in seen() if seen()[name] != before.get(name)]}"
    said = json.loads(done.stdout)
    if misfit(said) or {row[0]: row[2] for row in answer_rows(said, "runs")} != dict.fromkeys(("Red", "Blue", "Grey"), "Claude works"):
        return "a report or a log that cannot be read takes other runs along"
    return None if sorted(row[0] for row in said["failed"]) == ["Blue", "odd"] else "a report or a log that cannot be read is not named under FAILED"


def ask_for_room(*words):
    """Running all checks is heavy work, so it waits while the computer is at a limit."""
    try:
        load_script("run.py").room(*words)
    except (Exception, SystemExit) as fault:  # the checks still run, and say what is broken
        print(f"{words[0]}: start without a look at the computer: {type(fault).__name__}: {fault}")


GROUPS = [
    ("Your control", [
        ("A folder `human-doc` at the top of core holds what is Charlie's, with one file for each principle: first Charlie's control, second the loop, with self-improvement as a part of it and a picture that shows both, third the guardrails with Charlie's numbers and what Claude always asks first. The table of all promises lies there too. Each file on a principle is short enough to read in a few minutes, and none changes without Charlie's yes. A rule about Charlie's control stands in one place only. The detailed rules for Claude stay in files of their own, and every session reads both.", c_folder),
        ("When a bug or a missing feature is found, Claude says in plain words what went wrong and why no test case caught it, and proposes what to do with the test cases. A bug gets a test case that fails before the fix, and a missing feature first becomes a promise that Charlie approves.", c_bug),
        ("Before a test case is taken out, merged or made weaker, Claude shows Charlie what it catches today, why it should go and what catches that afterwards, and it happens only after Charlie's yes. A script compares the test cases with the last finished run, and no run finishes with one gone that Charlie was not shown.", c_gone),
        ("Every repo has the file `human-doc/promises.md`: it holds all its promises, sorted by topic, and never changes without Charlie's yes. In core they stand under the three principles, each promise under one of them and in the same words as in the list that the tests use, from which a script writes the file. In every other repo it is one table, which is the list itself, and there is no second one. Adoption creates the file, or moves the list there.", c_promises),
    ]),
    ("The principles file", [
        ("The file on the loop holds that principle and nothing else.", p1),
        ("Charlie opens the second principle: the file shows the loop as the picture that Charlie sent: the choice of the next run, the nine steps, every way back and self-improvement, and beside each step its skills, with \"every run\" or the words that say when. Steps 3 and 6 say that there is no skill and that Charlie decides. Colours show who acts, and whether a skill belongs to Product Management, Engineering or gstack. The flowchart with both lanes stays under it and says the same. Never: a skill in the picture that Claude does not use, one that Claude uses and the picture does not show, one beside the wrong step, or a picture that says something else than the words.", p2),
        ("For every step, the file says who acts, what they do and what must hold.", p3),
        ("The file says who owns the promises, the tests and the code, and who does the work.", p4),
        ("The file has no setting numbers; step labels are the only digits.", p5),
        ("A new Claude session in the repo is told to read the file first.", p6),
        ("Charlie controls what is promised, whether the result is right, and anything that can't be undone. Claude controls the rest.", p7),
        ("When a promise can't be fully kept, Claude asks Charlie before step 6 and doesn't just note it.", p8),
        ("At step 3 Charlie sees the promises, and every old test case that would go, be merged or get weaker, with what it catches today and what catches that afterwards. One answer covers both, and a test case that only moves is listed for information. After that, testing and building are one step: nothing is built before its new test case has failed. When Claude finds another old test case while it builds, it asks then and leaves it alone until he answers. The loop has nine steps, and finished runs keep their ten.", c_one_question),
        ("Claude compares each idea and each bug with the promises there are and says in one line where it goes. A promise covers it but a part is missing: the promise stays, and Claude adds the missing test cases and builds. Its words no longer fit: Charlie sees the old and the new words. Two promises say nearly the same: Charlie sees one for both. No promise covers it: Claude writes a new one. The last three wait for his yes. When Claude is not sure, it names the closest promise and asks. The picture of the loop and the file on the second principle show this.", c_sorting),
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
        ("Every stop shows the whole loop as one picture of a system: Charlie, Claude inside the guardrails, and GitHub, with all nine steps, every way back, the finished steps and the current step marked. The picture holds names and icons only. It is part of the one artifact page and is never sent as a picture of its own. A tap on a step shows what happened there in this run: the goal in Charlie's words, the promises, his yes, the tests and how they failed and passed, what was built, what the checker found, the verdict, the corrections and the cuts.", s2),
        ("What needs Charlie is a table with one row per decision: the decision, Claude's recommendation, the reason, and the reply that accepts it.", s3),
        ("At step 3 each promise shows when it applies, what must happen and what must never happen. Each is marked new, changed, unchanged or dropped, and a changed one shows its old wording. From step 3 on the page shows the promises of the run this way.", s4),
        ("The artifact page has, in the view of each run, a section with pictures of that run only, in the same style as the picture of the loop. The promises are drawn as what happens in the system, and promises that belong together share one picture. Each test case and each finding of the run is a number at the place in the picture that it is about, with one line under the picture that says what it is. From step 3 on the section shows the promises and the planned test cases; at step 6 it also shows the results and the findings. The words of each promise, and at step 6 what was built, what is not covered, the totals and the reasons for and against, stay as short lists under the pictures.", s_pictures),
        ("After a way back, the flowchart shows which way back was taken. A finished step shows what each pass did, and a step that is open again is shown empty until it is done again.", s_back),
        ("The flowchart is one artifact page for the whole repo, always at the same link. It holds every run: Charlie switches between the runs by name, and it opens on the run that waits for him. Claude updates it every time a run moves to another step or finishes a part of one, not only at a stop. Where no artifact can be made, it is a text flowchart in chat.", s_page),
        ("A stop asks for at most four decisions; the number is a setting under the guardrails.", s6),
        ("The run report is still saved as a file, and Charlie is never asked to read it.", s7),
        ("Nothing shown to Charlie has a round number. A run is named by its goal, and there can be any number of runs.", s8),
        ("Each update of the page marks what is new since the update before: the steps and the lines that changed are highlighted, and one line at the top says what changed.", s_new),
        ("Each run has its own view on the page: a step that has not happened is empty, and nothing is carried over from another run.", s_fresh),
        ("At step 6 the printout and the page have a part \"What was delivered\", above the decisions: for each promise of the run, what was built for it, the new checks in plain words with what each would catch, their result, and what is still not covered. The new test cases come first. It ends with the totals and with Claude's reasons for and against accepting the build.", s_delivered),
    ]),
    ("What is tested", [
        ("One table shows every promise with the checks that prove it, their last result, and how each check was shown able to fail.", w1),
        ("A script breaks each promise on purpose, one break at a time, and the table shows how many of the breaks the checks caught.", w2),
        ("Everything the checks cannot see is an open issue on the repo's GitHub page, in plain words, with who found it, the promise it belongs to and whether Charlie accepted it. Each issue has one of three labels: a fault that is not fixed, a check that is too weak, or something no script can see. The issue is closed with a word on what closed it. Nothing a checker finds is left only in a run report.", w3),
        ("A checker with a clean context reads the result at step 5, and once more after the last fix. When that second reading did not happen, the page says so.", w4),
        ("The page of a run has a part \"What is tested\" under the flowchart: three numbers (promises with a check, breaks caught, open gaps) and the table of promises and checks. It fills in at every stop, and Charlie judges it at step 6.", w5),
        ("When a warning about the tests is passed, Claude names a few promises at step 6 to merge, to drop, or to fix because they are no longer valid, each with the reason. Nothing changes there without Charlie's yes. Each planted fault is tried only with the check of its own promise. Claude makes a check that catches no break stronger, and asks Charlie first when it should go instead. As many breaks are caught afterwards as before.", w6),
        ("When a run is merged and faults are planned, Claude opens one run for them, drafts its promises and stops at step 3. It builds nothing there before Charlie's yes. A fault that is found later joins that run until its promises are approved.", w7),
        ("The number of promises, the number of planted faults and the time that each takes to run are kept for every run by a script, and the page shows how they grew. Every time counts, and the page says when the computer was at its limit meanwhile.", w8),
    ]),
    ("The tests", [
        ("Before Claude stops at step 5, a fault in what the run itself promises is fixed. Every other fault stops nothing: it becomes an open issue marked \"planned\" for another run, and the page shows it in full at step 6. A promise may carry weak checks and things no script can see, and they are no decision at a stop.", t2),
        ("When new work makes an older check fail, Claude fixes the new work. An older check is changed or removed only when Charlie changes or drops the promise it guards, or says yes to that check, and the page lists every older check that changed in the run.", t3),
        ("The part of the page on tests opens with one verdict line and shows only the exceptions. The full table stays in the repo for Claude, and the page links to the open issues of each kind. It also shows how much the tests grew in the run, and clean-up proposes merges when the tests grew more than what they test.", t5),
        ("A run closes the weak checks on the promises it changes before it adds new ones. At step 6 the page names every weak check that is still open on a promise the run changed, and it says so, with both counts, when more weak checks are open than when the run started.", t6),
        ("At step 6 the message in the chat and the page show the open issues by kind, with the same counts and links. A fault that is not fixed is shown in full. The weak checks are one count, and what no script can see is one standing line, \"Rests on Claude\", with its count. Neither of the two is listed row by row for Charlie.", t7),
    ]),
    ("Shipping", [
        ("The loop has a ninth step, Ship, after the clean-up: Claude runs /gstack-ship, which pushes the run's own branch to the public GitHub repo and opens a pull request. Nothing is deployed anywhere else.", h1),
        ("When Charlie says \"right\" at step 6, Claude cleans up, ships and merges the pull request into main without another word from him. Nothing is pushed or merged before that verdict or after \"not right\", and Claude merges only when the test command passes on the commit it merges.", h2),
        ("A run is at one of its nine steps: Claude uses the skills of that step by itself, without asking. Step 1, Goal: brainstorm and product-brainstorming when the idea is vague, competitive-brief when similar tools exist. Step 2, Promises: write-spec in every run, to find what the promises miss; synthesize-research when there are many notes. Step 3, Yes: none, Charlie decides. Step 4, Build: testing-strategy in every run, to choose the new test cases; system-design for a new part; architecture when there are two or more ways; debug when a cause is unclear; /build-check in every run. Step 5, Evidence: code-review and /review in every run, and what they find is fixed before step 6. Step 6, Real run: none, Charlie decides. Step 7, Correction: none, and debug then finds the cause at step 4. Step 8, Clean-up: tech-debt in every run, and what it finds beyond the approved cuts waits as an issue; documentation when the usage changed. Step 9, Ship: deploy-checklist in every run, before anything is pushed; stakeholder-update when others must know, and its text goes to nobody without Charlie's word; /gstack-ship in every run. Claude answers a skill's question itself with the choice that spends no money, connects no outside service, deletes nothing and sends nothing private, and the report records the question and the answer. For each step the report says which skills ran, what each found, and why one did not run. Never: a skill that decides for Charlie at step 3 or 6, a skill that is named but did not run, one that is missing without a word, or a document of its own that nobody asked for.", h3),
        ("Claude asks gstack's gate at step 4 whether it would let the run ship. What the gate refuses is solved at step 4, or it is a row in the decisions at step 6.", h4),
    ]),
    ("Skills and messages", [
        ("A run begins or finishes a step: Claude says it in the chat, in at most three short lines. At the start: the name of the run, the number and name of the step, and which skills it will use. At the end: what was done, which skills ran and what each found, and the next step. At steps 3 and 6 it says what it needs from Charlie instead. The words are the same as on the page. Never: a step that passes without a word in the chat, a skill that is named but did not run, or a long text.", k_chat),
        ("Charlie is outside the nine steps: Claude names the skills that fit, says in one line what each would give, and runs one only after Charlie's word. Before the next run: roadmap-update to sort the open issues, sprint-planning to pick the next runs, metrics-review to compare finished runs. When Charlie asks for the status: standup. In self-improvement, when a bug reached main: incident-response. Never: a skill that runs there by itself, or the same offer again after a no.", k_offer),
    ]),
    ("Runs side by side", [
        ("Every message about a run opens with the name of the run and its step, in the same words as the page. A stop asks about one run only, and Charlie's answer counts for that run only. Other runs that wait are named in one line.", n_named),
        ("Several runs can be open at the same time in one session. Each has its own branch and its own folder, and no run changes the files of another. After one run is merged, every other open run takes in the new main and passes every check again before it is merged. A clash between the promises of two runs goes to Charlie.", n_apart),
        ("The page opens each run with its status: when it started, how long it has been running, a progress bar over the nine steps that also moves inside a step, and when it is expected to be done. The estimate says what it is based on, leaves out the time spent waiting for Charlie, and says so when it has passed or when there is nothing to base it on.", n_status),
        ("Every run keeps a log of its times, written by a script from the computer's clock: when each step and each part of a step began and ended, whose turn it was, and every estimate. When the run is finished, the page shows the first estimate next to the time it took.", n_log),
        ("One broken report, a bad name or a stray file in one run never breaks the page or the log of another run. The script says in plain words what is wrong and leaves nothing half done.", n_broken),
    ]),
    ("The guardrails", [
        ("A run goes on by itself. It stops for Charlie only at steps 3 and 6. A hard limit that is reached aborts it. A warning that is passed does not: the run goes on, and the page and the message at step 6 say which number was passed and by how much. A question that only Charlie can answer is asked at his next turn, and the run does the rest until then; when nothing can go on without the answer, the run is aborted in the same way, with one solution.", g1),
        ("The guardrails are one list in the repo that Charlie keeps, and every line is a number that a script counts and one of two kinds. A hard limit stops the run or refuses the next one; a warning only warns. Claude changes a number or a kind only on his words. A run that reaches a hard limit is aborted: its work is saved on its branch, or the page says that it is not saved and why, main stays as it is, and every other run goes on. The page and the message then say what happened and why, and give one solution that Claude recommends. The run goes on when Charlie answers.", g2),
        ("A run that waits says so in its log and on the page: for what and since when. A run at Claude's turn that shows no sign of work for the minutes in the list counts as standing still, and the page warns. Neither time counts as work. A run waits only for code that is not settled, never for the merge or the verdict of another run, and goes on as soon as it can.", g3),
        ("Nothing private goes to GitHub, and the guardrails have a line for it with the number 0. Before a branch is pushed, before a merge, before a new issue and before the work of an aborted run is saved, a script counts the keys, the passwords and Charlie's own e-mail address in what would go out. With one or more it does not go out, the page and the message name the place and never the words, and Claude takes it out first. The run goes on.", a_private),
    ]),
    ("Other repos", [
        ("A repo on this computer adopts core with one sentence of Charlie's in this session, on a branch of its own, and its first run can open right after his yes. Adopting never removes a line that was there, and doing it twice changes nothing.", a_adopt),
        ("One session drives the runs of every repo with the one loop that lives in core: the nine steps, Charlie's two stops, the guardrails, the findings and the planted faults are the same everywhere. The guardrails are one list, and the limit on open runs counts all repos together.", a_drive),
        ("There is one page for all repos. It keeps its link whichever repo Claude works in, it shows the open and the past runs of every repo that adopted core, and each run carries the name of its repo.", a_page),
        ("A repo that adopted core holds only what is its own: a few lines in `CLAUDE.md`, its promises and tests, its run reports and the product. The rules, the scripts, the report form and the guardrails live in core and are never copied. The page is built and not committed, and findings are issues on the GitHub page of the repo they are about.", a_own),
        ("Every other repo works with the last shipped version of core, never with one that is being built. All of them move to a new version together, as soon as nothing is being built in another repo, and nothing in those repos has to be changed for it. A run that only waits for Charlie's yes does not hold a new version back. The page shows the version that all repos use, and a newer one that waits with the run it waits for. Each shipped change to the loop gets a version number, a tag and a short note, and each run report names the version of core and of gstack it was done with.", a_version),
    ]),
    ("This computer", [
        ("The guardrails hold two lines for this computer: the processor in use and the memory in use, each with a number that Charlie gave. A script measures both from the computer itself, over all programs and not only Claude's.", m_limits),
        ("Heavy work starts only while both are under their limits. Heavy work is a run of all checks, the planted faults, a browser or a new builder. At a limit it waits, and it starts by itself when both have been under for ten seconds.", m_waits),
        ("Waiting for the computer is logged and does not count as work time. The page shows how much of each is in use, what waits and since when.", m_told),
        ("The planted faults are tried side by side, as many at once as the limits allow, and they give way to Charlie's own programs. The result is the same as one after the other.", m_side),
    ]),
    ("Core status", [
        ("Core joins the core scheduler with the template of two files. Its answer fits the form: what needs Charlie, with Claude's advice and the words to answer with, one line for each run, also a paused one, the last events, and the link to the page. The same state of the runs gives the same words, and no AI words them.", j_answer),
        ("The same answer holds the full background in plain words, so that a question about a run needs no chat: for every run that is not over its goal, its promises with the old and the new words, what was built, what is not covered and each decision with its reasons, and the open issues. Test cases, paths of this computer, e-mail addresses and keys are left out.", j_background),
        ("The task only looks. No step, test, merge or page of core waits for it or changes because of it.", j_looks),
    ]),
]


PRINCIPLES = [  # the topics under each principle, in their order; a promise that stands apart from its topic is named with its number
    ("The first principle: your control", ["Your control", "The principles file, 7", "The principles file, 8", "The status printout", "Core status"]),
    ("The second principle: the loop", ["The principles file", "The run report", "What is tested", "The tests", "Shipping", "Skills and messages", "Runs side by side", "Other repos"]),
    ("The third principle: the guardrails", ["The guardrails", "This computer"]),
]


def promise_table():
    """The table of all promises for Charlie under the three principles, made from the list that the checks use, so that the two never say different things."""
    names, words = [name for _top, topics in PRINCIPLES for name in topics], [promise for _title, checks in GROUPS for promise, _check in checks]
    under = {name: [] for name in names}
    for title, checks in GROUPS:
        for number, (promise, _check) in enumerate(checks, start=1):
            name = f"{title}, {number}" if f"{title}, {number}" in under else title
            if names.count(name) != 1:
                sys.exit(f"refused: {title}, {number} has to stand under exactly one principle. The list PRINCIPLES in test.py says which.")
            under[name].append(f"| {title} | {number} | {promise.replace('|', '/')} |\n")
    if wrong := [name for name in names if not under[name]] or [promise for promise in words if words.count(promise) > 1]:
        sys.exit(f"refused: a name under a principle has no promise, or a promise stands twice: {wrong[0][:80]}")
    return ("# All promises\n\nEverything core has to do, under the three principles and sorted by topic. Only your yes adds, changes or drops a promise. "
            "A script writes this file from the list that the tests use.\n"
            + "".join(f"\n## {top}\n\n| Topic | # | What is promised |\n| --- | --- | --- |\n" + "".join(row for name in topics for row in under[name]) for top, topics in PRINCIPLES))


CRASHED = "the check crashed"


def reason_of(check, text):
    """Why a check fails, or nothing. A crash is a reason too: one crashing check must not hide the results of the others."""
    try:
        return "PRINCIPLES.md is missing" if not text else check(text) if check else "this promise has no check yet"
    except (Exception, SystemExit) as crash:
        return f"{CRASHED}: {type(crash).__name__}: {crash}"


def main():
    text = read("PRINCIPLES.md")
    begin_others() if text and any(check is a_adopt for _title, checks in GROUPS for _promise, check in checks) else None  # the made-up repos of the checks have other checks
    total = failed = 0
    for title, checks in GROUPS:
        print(f"\n{title}")
        for number, (promise, check) in enumerate(checks, start=1):
            reason = reason_of(check, text)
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

def rules():
    """The script that knows the repos and the versions, from the folder of this file."""
    spec = importlib.util.spec_from_file_location("adopt", Path(__file__).parent / "loop" / "scripts" / "adopt.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def other_repo(root):
    """The repo of a folder, when it is another one than core."""
    return rules().repo_for_run(root) if (Path(root) / ".git").exists() and Path(root).resolve() != Path(__file__).resolve().parent else None


def unfinished(root):
    """Why the run of another repo is not finished: its report has to hold what every saved report of core holds, and Charlie's verdict."""
    name = git("branch", "--show-current").removeprefix("run/")
    path = Path(root) / "runs" / f"{name}.md"
    if not path.exists():
        return f"there is no report runs/{name}.md"
    report = path.read_text(encoding="utf-8")
    form = Path(__file__).with_name("runs") / "TEMPLATE.md"  # the form of core: other words between < and > are part of the report
    left = next((one for one in re.findall(r"<[^<>\n]+>", form.read_text(encoding="utf-8")) if one in report), None)
    if left:
        return f"its report still holds a placeholder: {left[:40]}"
    checks = (summary_reason, steps_reason, fields_reason, promises_reason, quotes_reason, pictures_reason, drawings_reason, delivered_reason, asked_reason, gate_reason, link_reason, control.bugs_reason, control.before_build_reason, control.failed_first_reason, control.sorted_reason,
              functools.partial(control.list_reason, root))
    reason = next((reason for check in checks if (reason := check(report))), None)
    if reason:
        return reason
    if (Path(root) / "tests" / "faults.json").exists() or git("cat-file", "-e", "origin/main:tests/faults.json", check=False) == 0:  # a list that is gone holds nobody
        reason = control.stale_reason(root) or control.going_reason(report, (Path(root) / "TESTED.md").read_text(encoding="utf-8"))
        if reason:
            return reason
    script = control.compares()  # also a repo without a list of planted faults shows Charlie each test that goes
    gone = [script.uncompared(root)] if script.uncompared(root) else script.lost_tests(root)
    if reason := control.going_reason(report, "\n".join([f"## {control.NEEDS_YES}", "", *(f"- {line}" for line in gone)])):
        return reason
    if at_step(report) < 8 or field(parts(report)[0][1], "Now at").endswith(("aborted", "stopped")):
        return "its report does not stand at step 8 or later"
    return None if said_right(step_bodies(report)[0][6]) else "step 6 of its report does not quote Charlie's verdict as right"


def blocked(root):
    """Why the commit in a folder may not be merged, or None when the test command passes on it."""
    other = other_repo(root)
    if other and (reason := unfinished(root)):
        return f"the run is not finished: {reason}"
    done = subprocess.run(rules().test_command(root) if other else [sys.executable, str(Path(root) / "test.py"), str(root)], shell=bool(other), cwd=root, capture_output=True, text=True,
                          encoding="utf-8", env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    if done.returncode == 0:
        found = rules().problems(root) if (Path(root) / ".git").exists() else []  # nothing private, and no copy of the loop
        return "\n".join(found) or None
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
    reason = blocked(ROOT) or (None if other_repo(ROOT) else control.open_reason(branch))
    if reason:
        sys.exit(f"refused: {reason}")
    version = "" if other_repo(ROOT) else rules().due(git)  # a changed loop needs a new version number
    merged = git("commit-tree", f"{head}^{{tree}}", "-p", base, "-p", head, "-m", f"Merge {branch} into main")
    git("push", "--atomic", "origin", f"{merged}:refs/heads/main", *([f"{merged}:refs/tags/{version}"] if version else []))
    if version:
        git("tag", version, merged)
    if git("merge-base", "--is-ancestor", "main", merged, check=False) == 0:  # the local main holds nothing that the merge lacks
        git("branch", "-f", "main", merged, check=False)  # git refuses this when another folder has main open; that folder then stays as it is
    print(f"merged {head[:7]} into main as {merged[:7]}; every check passed on it")
    rules().bring(git)
    return 0


def after_merge():
    """The last words of a merge: how many faults are planned, and the command that opens one run for them."""
    offered = lambda: print("For the next run, to offer to Charlie:\n" + load_script("run.py").offer("Next run"))
    if other_repo(ROOT):
        offered()
        print(f"See whether a fault of this repo is planned: python run.py next {ROOT}")
        return 0
    try:
        offered()
        faults = load_script("run.py").planned()
        print(f"{len(faults)} {'fault is' if len(faults) == 1 else 'faults are'} planned. Open a run for them, or see which one they join: python run.py next")
    except SystemExit as stop:  # the merge itself is done
        print(f"nobody counted the planned faults: {stop}. Try later: python run.py next")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(errors="replace")  # a sign the computer cannot print stops nothing
    if sys.argv[1:] == ["promises"]:
        path = ROOT / control.LIST
        path.parent.mkdir(exist_ok=True)
        path.write_text(promise_table(), encoding="utf-8", newline="\n")
        sys.exit(0)
    if len(sys.argv) == 1:  # not for a copy, as breaks.py gives it
        ask_for_room("all checks")
    elif sys.argv[1:2] == ["merge"]:  # it waits itself, where it can be seen and ended, and writes nothing in a log: a changed file stops a merge
        ask_for_room("the checks of the merge", "")
    sys.exit(merge() or after_merge() if sys.argv[1:2] == ["merge"] else main())
