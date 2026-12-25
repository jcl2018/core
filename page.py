"""Build the status page of one run from its saved run report.

    python page.py runs/2026-12-24-some-goal.md

writes pages/2026-12-24-some-goal.html. The page is the flowchart Charlie reads:
the ten steps in two lanes, what happened at each step of this run, the ways
back that were taken, and the decisions that wait for him.
"""
import html
import json
import re
import sys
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
STATES = {"done": "Done", "current": "You are here", "earlier": "Done in an earlier pass", "skipped": "Skipped", "todo": "Not started"}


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
    for part in field(summary, "Ways back taken").split("; "):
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
    return "earlier" if facts else "todo"


def decisions(summary):
    rows = [[cell.strip() for cell in line.strip().strip("|").split("|")] for line in summary.splitlines() if line.strip().startswith("|")]
    return [row for row in rows if not all(re.fullmatch(r":?-+:?", cell) for cell in row)]


def promises(step_two):
    """The promises as they stand, from the table in the report's step 2, each with its script result."""
    rows = [row for row in decisions(step_two) if len(row) >= 3 and row[0].isdigit() and not row[1].startswith("<")]
    if not rows:
        return ""
    items = "".join(f'<li>{html.escape(row[1])} <span class="mark">{html.escape(row[2])}</span></li>' for row in rows)
    return f'<h4>The promises now, with the script result</h4><ol class="promises">{items}</ol>'


def bullets(text, heading):
    return [line[2:] for line in section(text, heading).splitlines() if line.startswith("- ") and line != "- None"]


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
                          "Claude proposes merges at clean-up, or says why none is possible.")
    exceptions += [f"Proposed cut or merge: {item}" for item in bullets(tested, "Checks to cut or merge")]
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
    return (f'{verdict}{listing}{facts}'
            f'<details class="all"><summary>Everything, for Claude: {len(rows)} promises, {esc(field(tested, "Breaks caught") or "-")} breaks caught, '
            f'{esc(field(tested, "Open gaps") or "-")} open gaps</summary>'
            f'<ul class="facts stats">{numbers}</ul>{what}{general_part}{look}{rest}</details>')


def build(report, tested=""):
    esc = html.escape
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

    cards = []
    for n, step, lane, col, row in STEPS:
        facts = passes(field(section(report, f"Step {n}."), "In short"))
        kind = state(n, now, facts)
        body = ""
        for label, items in facts:
            if label:
                body += f'<h4>{esc(label)}</h4>'
            body += "<ul>" + "".join(f"<li>{esc(item)}</li>" for item in items) + "</ul>"
        if n == 2:
            body += promises(section(report, "Step 2."))
        backs = "".join(
            f'<li class="back{" taken" if back in marks else ""}" data-back="{back}">{esc(label)}'
            + (f" · taken {esc(marks[back])}" if back in marks else "") + "</li>"
            for back, _word, label in BACKS if back.startswith(f"{n}-"))
        cards.append(
            f'<article class="step {kind}" data-step="{n}" data-state="{kind}" style="grid-column:{col};grid-row:{row};order:{n}">'
            f'<header><span class="num">{n}</span><h3>{n}. {esc(step)}</h3><span class="pill">{STATES[kind]}</span></header>'
            f'<p class="lane">{lane}</p>{body}'
            + (f'<ul class="backs">{backs}</ul>' if backs else "") + "</article>")

    table = decisions(summary)
    if len(table) > 1:
        head = "".join(f"<th>{esc(cell)}</th>" for cell in table[0])
        rows = "".join("<tr>" + "".join(f"<td>{esc(cell)}</td>" for cell in row) + "</tr>" for row in table[1:])
        needs = f'<div class="scroll"><table><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table></div>'
    else:
        needs = '<p class="quiet">Nothing needs Charlie right now.</p>'
    read_by = field(summary, "Checker")
    if now < 7:
        checker = ""
    elif read_by.startswith("Read again after the last fix"):
        checker = '<p class="quiet">A checker with a clean context read this again after the last fix.</p>'
    else:
        checker = '<p class="warn">No checker has read this since the last fix.</p>'
    went = "; ".join(f"{label} (taken {marks[back]})" for back, _word, label in BACKS if back in marks) or "None so far"
    title = name[0].upper() + name[1:]
    return (TEMPLATE
            .replace("@@TITLE@@", esc(title))
            .replace("@@GOAL@@", esc(field(summary, "Goal").strip('"')))
            .replace("@@NOW@@", esc(now_text or "Finished"))
            .replace("@@WENT@@", esc(went))
            .replace("@@NEEDS@@", needs)
            .replace("@@CHECKER@@", checker)
            .replace("@@TESTED@@", tested_part(tested))
            .replace("@@CARDS@@", "\n".join(cards))
            .replace("@@TAKEN@@", json.dumps(marks)))


TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@TITLE@@</title>
<meta name="claude:search" content="Status page of one run of a ten-step build loop. A two-lane flowchart shows every step with what happened there in this run, the ways back that were taken, and the step the run is at. A table lists the decisions that wait for the owner. Also called a run board or run status.">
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
.step.done { border-left: 4px solid var(--done); } .step.done .pill { background: var(--done-wash); color: var(--done); border-color: transparent; }
.step.current { border: 2px solid var(--here); background: var(--here-wash); } .step.current .pill { background: var(--here); color: var(--card); border-color: transparent; }
.step.earlier, .step.todo, .step.skipped { border-style: dashed; } .step.todo h3, .step.skipped h3 { color: var(--quiet); font-weight: 500; }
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
}
</style>
</head>
<body>
<main>
<section>
  <h2>Run</h2>
  <h1>@@TITLE@@</h1>
  <p class="goal">Goal, in Charlie's words: "@@GOAL@@"</p>
  <ul class="facts">
    <li><b>Now at</b><span class="now">@@NOW@@</span></li>
    <li><b>Ways back taken</b>@@WENT@@</li>
  </ul>
  @@CHECKER@@
</section>
<section>
  <h2>What needs Charlie</h2>
  @@NEEDS@@
</section>
<section>
  <h2>The loop in this run</h2>
  <div class="chart"><div class="chart-inner">
  <div class="lanes"><span>Charlie</span><span>Claude</span></div>
  <div id="board">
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
</section>
</main>
<script>
const TAKEN = @@TAKEN@@;
const board = document.getElementById('board'), wires = document.getElementById('wires');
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
draw();
new ResizeObserver(draw).observe(board);
if (document.fonts && document.fonts.ready) document.fonts.ready.then(draw);
</script>
</body>
</html>
"""


def main():
    source = Path(sys.argv[1])
    target = source.parent.parent / "pages" / (source.stem + ".html")
    target.parent.mkdir(exist_ok=True)
    table = source.parent.parent / "TESTED.md"
    tested = table.read_text(encoding="utf-8") if table.exists() else ""
    target.write_text(build(source.read_text(encoding="utf-8"), tested), encoding="utf-8", newline="\n")
    print(target)


if __name__ == "__main__":
    main()
