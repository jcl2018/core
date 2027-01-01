"""Core status: how the runs of this repo stand, as one answer in the form of the core scheduler.

    python task.py     prints the answer and changes nothing

`run.py`, `page.py` and `machine.py` never call it, so no run waits for it. It uses the fields, tables and
logs of the reports, so a block of code never gets in, and paths of this computer, e-mail addresses and keys are left out.
It never uses the clock, so the same state of the runs gives the same words.
"""
import contextlib
import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # it only looks
ROOT = Path(__file__).resolve().parent.parent
WHERE = "the chat with Claude Code"
PAUSED = "Nothing: Charlie paused this run"  # how "Needs Charlie" begins while a run is paused
MISSING = "not written yet"
LONGEST, LAST = 300, 10  # signs in one line, and how many events are shown
ABOUT = """core is a loop in which Claude Code builds software for Charlie. A piece of work is called a run. Every run goes through nine steps: {steps}.
Charlie owns the goals and the promises. A promise is one plain line that can pass or fail. Claude Code owns the tests and the code. A run that reaches a hard limit, or cannot go on without an answer, is aborted until Charlie answers. A warning stops nothing. A checker is another Claude that reads the result and did not build it. In the words of the runs, "you" is Charlie, and "I" and "this session" are Claude Code.
If you are an agent that answers Charlie's questions with this: say so when the answer is not here. Charlie answers only in the chat with Claude Code. You never answer for Charlie, and nothing that is said to you reaches Claude Code."""
LEADS = {"good": "leads to", "bad": "goes wrong and leads to", "old": "led until now to", "blocked": "is blocked at"}
HIDDEN = {"(a path on this computer)": r"(?i)(?:\b[a-z]:[\\/](?:users[\\/][^\\/\s]+(?-i: [A-Z][\w-]*){0,2}(?=[\\/]))?|(?<![\w.:])/(?:users|home|[a-z]/users|mnt/[a-z])/|(?<![\w~])~[\\/]|(?<![\w\\])\\\\\w)[^\s\"'`|)]*", "(an e-mail address)": r"[\w.+-]+@[\w-]+(?:\.\w+)+"}


def script(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


page, run = script("page"), script("run")
KEYS = [r"(?i)\b(?:sk|gh[a-z]|github_pat|xox[a-z]|akia|aiza)[-_]?[a-z0-9_-]{12,}|-----BEGIN", run.PRIVATE["a password or a long code"], *run.adoption().KEYS, *run.adoption().PLAIN]


def clean(what):
    """The same answer without what belongs to this computer only."""
    if isinstance(what, dict):
        return {clean(key): clean(value) for key, value in what.items()}
    if isinstance(what, list):
        return [clean(one) for one in what]
    if isinstance(what, str):
        for words, pattern in [*HIDDEN.items(), *(("(a key)", key) for key in KEYS)]:
            what = re.sub(pattern, words, what, flags=re.M)
        return what.replace("`", "")
    return what


def line(text):
    """One line that fits the form, also when nothing is written."""
    text = "".join(sign for sign in " ".join(clean(text).split()) if sign.isprintable()) or MISSING
    return text if len(text) <= LONGEST else text[:LONGEST - 4].rsplit(" ", 1)[0] + " ..."


def dot(text):
    return text if text.endswith((".", "?", "!", '"')) else f"{text}."


def step_name(n, steps=page.STEPS):
    return f"{n}. {steps[n - 1][1]}"


class Run:
    """What the report and the log of one run say now."""

    def __init__(self, path, report, log):
        self.path, self.report, self.log = path, report, log
        _name, self.summary, _words, now, _marks, self.steps = page.run_of(report)
        self.title, self.now, self.last = line(page.title_of(report)), min(now, len(page.steps_of(report))), (log or [{}])[-1]
        self.loop, self.real = page.steps_of(report), page.step_no(report, "Real run")
        self.over, self.aborted = page.over(report), page.aborted(report)
        words = page.field(self.summary, "Needs Charlie")
        self.paused = words if words.startswith(PAUSED) and not self.over else ""
        self.waits = page.waits(report) and not self.paused and (self.aborted or self.now in (3, self.real) or not words.startswith("Nothing"))  # a table that is answered stays in the report
        self.state = ("stopped" if page.stopped(report) else "finished") if self.over else "paused by you" if self.paused else "waits for you" if self.waits else "waits" if self.last.get("waits") else "Claude works"

    def next(self):
        """The step that comes next, and whether Charlie takes it."""
        return None if self.over or self.now == len(self.loop) else step_name(self.now + 1, self.loop) + (" (you)" if self.loop[self.now][2] == "Charlie" else "")

    def since(self):
        """Since when the run is where it is now."""
        return (self.last if self.aborted else run.this_visit(self.log)[0])["at"] if self.log else None

    def asks(self):
        """What the run asks Charlie now, as rows like those in its table of decisions."""
        rows = []
        if self.aborted:
            number, unit = 0, ""
            with contextlib.suppress(LookupError):  # the answer is asked for also when no limit can be read
                number, unit, _kind = run.rules()[self.last.get("limit")]
            rows = [["Aborted", f"The run was aborted: {self.last.get('count', 'the report says why')}", page.field(self.summary, "Solution"), page.field(self.summary, "Why it was aborted"), f'"do it"{f", {chr(34)}{number:g} more {unit}{chr(34)}" if number else ", the answer"} or "leave it"']]
        rows += [row if len(row) == 5 else [row[0], " | ".join(row[1:]), *["see the page"] * 3] for row in page.decisions(self.summary)[1:]]
        rows = [[MISSING if re.fullmatch(r"<[^<>]*>", cell) or line(cell) == MISSING else cell for cell in row] for row in rows]
        return rows or [["1", "The questions are not written yet", "Wait for the next report", "Claude Code is writing them", "nothing yet"]]


def ended(path, log):
    """The log of a run without a wait whose program is gone."""
    return run.settled(path, log)


def look(home):
    """Every run, the ones that wait for Charlie first and the ones that are over last, by when they ended, the newest first; and what cannot be read."""
    runs, lost = [], []
    for key, (path, report) in sorted(page.every_run(home / "runs" / "any.md", page.folders(home)).items(), reverse=True):
        try:
            title = page.title_of(report)
        except ValueError as fault:
            lost.append([line(key), line(f"its report cannot be read: {fault}")])
            continue
        log = []
        try:
            log = ended(path, run.read_log(run.log_of(path)))
        except SystemExit:
            lost.append([line(title), "the log of its times cannot be read"])
        runs.append(Run(path, report, log))
    over = sorted((one for one in runs if one.over), key=lambda one: run.when(one.last).timestamp() if one.log else 0, reverse=True)
    titles = [one.title for one in runs]
    for one in runs:
        one.title += f" ({one.path.stem})" if titles.count(one.title) > 1 else ""
    return sorted((one for one in runs if not one.over), key=lambda one: not one.waits) + over, lost


def happened(row, steps=page.STEPS):
    """One line of a log in words, or nothing when it tells no news."""
    if row["step"] == "aborted":
        return f"aborted: {row.get('count', '')}"
    if row["step"] in run.OVER:
        return row["step"]
    if row.get("done"):
        return f"{step_name(int(row['step']), steps)}, part {row['done']} of {row['of']} done: {row['what']}"
    if row.get("go"):
        return f"goes on: {row['go']}"
    if "check" in row:
        return f"{row['check']}: {'it passes' if row['passed'] else 'it still fails'}"
    return f"waits for {row['waits']}" if row.get("waits") else ""


def events(runs):
    """The last events of all runs, the newest first."""
    found = []
    for one in runs:
        step = None
        for n, row in enumerate(one.log):
            words = happened(row, one.loop) or (f"step {step_name(int(row['step']), one.loop)}" if row["step"] != step else "")
            step = row["step"] if row["step"] != "aborted" else step
            if words:
                found.append((run.when(row), one.path.stem, n, [row["at"], line(one.title), line(words)]))
    return [row for *_order, row in sorted(found, key=lambda one: one[:3], reverse=True)[:LAST]]


def decided(rows):
    return "\n".join(f"{number}. {dot(what)} Claude recommends: {dot(advice)} Why: {dot(why)} The words to answer with: {reply}" for number, what, advice, why, reply in rows)


def background(one):
    """Everything about a run that Charlie may ask about, except the test cases."""
    report, part = one.report, page.section(one.report, "What was delivered")
    said = lambda text, field: "" if (words := page.field(text, field)).startswith(("<", "Not yet", "None yet")) else words
    listed = lambda text, *fields: [f"- {field}: {said(text, field)}" for field in fields if said(text, field)]
    out = [page.opening(report), f"State: {one.state}.", *listed(one.summary, "Goal", "Needs Charlie", "Result", "Why it was aborted", "Solution", "Not saved", "Aborted before", "Ways back taken", "Checker", "Page")]
    if one.since():
        out.append(f"- Here since: {one.since()}")
    if one.last.get("waits"):
        out.append(f"- Waits for {one.last['waits']}, since {one.last.get('since', one.last['at'])}")
    out += ["", "The steps:"]
    for n, step, lane, *_rest in one.loop:
        kind, facts = one.steps[n]
        if kind != "todo":
            out.append(f"- {n}. {step} ({lane}): " + " ".join([f"{page.STATES[kind].replace('You are here', 'The run is here now')}.", *(dot(f"{label}{': ' if label else ''}{'; '.join(items)}") for label, items in facts)]))
    out += [f"- Still to come: {', '.join(f'{n}. {step} ({lane})' for n, step, lane, *_rest in one.loop if one.steps[n][0] == 'todo') or 'nothing'}", "", "The promises:"]
    drawn = {row[0]: row[1:] for row in page.picture_rows(report)}
    for number, words, *_rest in page.promise_rows(page.section(report, "Step 2.")):
        when, must, never, mark, old = drawn.get(number, [""] * 5)
        out.append(f"- Promise {number}{f', {mark.lower()}' if mark else ''}: {dot(words)}" + (f" When: {dot(when)} What must happen: {dot(must)} What must never happen: {dot(never)}" if must else "") + (f" The old words: {old}" if old.strip("- ") else ""))
    for title, body in re.findall(r"^### ([^<\n]+)\n(.*?)(?=^### |\Z)", page.section(report, "The pictures of this run"), re.M | re.S):
        table = page.decisions(body)
        boxes = {row[0]: f"{row[2]} ({row[3]})" for row in table if len(row) == 5 and row[0] != "Place"}
        ways = [row for row in table if len(row) == 4 and row[0] in boxes and row[1] in boxes]
        out += ["", f"The picture \"{title}\", in words:"] + [f"- {boxes[start]} {LEADS.get(mark, LEADS['good'])} {boxes[end]}" + (f": {word}" if word.strip("-") else "") for start, end, word, mark in ways]
    built = page.delivered_rows(report) if one.now >= one.real else []  # like the page: before the real run it is what an earlier pass built
    part = part if built else ""
    out += ["", "What was built, and what is not covered:"] + ([f"- Promise {number}. Built: {dot(made)} Not covered: {hole}" for number, _promise, made, hole, _cases in built] or [f"- It is told from step {one.real} on."])
    out += [f"- {label}: {said(part, field)}" for field, label in (("Totals", "Totals"), ("For accepting", "Reasons for accepting it"), ("Against accepting", "Reasons against accepting it"), ("Short list", "Promises to merge, to drop or to fix")) if said(part, field)]
    if one.waits or page.waits(report):
        out += ["", "The decisions that wait for Charlie now:" if one.waits else "The decisions on the page, which wait for no answer now:", decided(one.asks())]
    answers = [f"- At step {n}: {words}" for n in (3, one.real, one.real + 1) if (words := said(page.section(report, f"Step {n}."), "What happened")) and not words.startswith(("Waiting", "No correction yet"))]
    out += ["", "What Charlie answered in this run:"] + (answers or ["- Nothing yet."])
    kinds = listed(part, *(kind for kind, _counts in page.open_kinds("")))  # the report has them from step 6 on
    return "\n".join(out + (["", f"The open issues when this run came to step {one.real}:", *kinds] if kinds else []))


def issues(home):
    """The open issues of the repo by kind, with each fault that is planned, as the newest table of what is tested has them."""
    newest = subprocess.run(["git", "-C", str(home), "show", "origin/main:TESTED.md"], capture_output=True, text=True, encoding="utf-8")
    path = home / "TESTED.md"
    tested = newest.stdout if not newest.returncode else path.read_text(encoding="utf-8", errors="replace") if path.is_file() else ""
    if not page.field(tested, "Issues"):
        return "No table of the open issues was found."
    planned = [f"- {item}" for item in page.bullets(tested, "Faults that are not fixed") if ", planned: " in item]
    return "\n".join(["They belong to the whole repo. The links show the issues of now; the counts are from the last time a script counted them.", *(f"- {kind}: {words}" for kind, words in page.kind_lines(tested)), *(["The faults that are planned:", *planned] if planned else [])])


def answer(home=ROOT):
    """How the runs stand, in the form of the core scheduler."""
    runs, lost = look(home)
    open_ones, details = [one for one in runs if not one.over], {}
    for one in open_ones:
        try:  # one report with a wrong row leaves the others alone
            details[one.title] = background(one)
        except (Exception, SystemExit) as fault:
            lost.append([line(one.title), f"the rest of its report cannot be read ({type(fault).__name__})"])
    links = [link[0].rstrip(".:") for one in runs if (link := re.search(r"https://[\w./#?=&%+~:-]+", page.field(one.summary, "Page")))]
    return clean({
        "needs_you": [{"item": line(f"{one.title}, {'aborted at ' if one.aborted else ''}step {step_name(one.now, one.loop)}"),
                       "ask": [{"q": line(what), "advice": line(advice), "why": line(why), "answer": line(reply)} for _n, what, advice, why, reply in one.asks()], "where": WHERE} for one in runs if one.waits],
        "blocked": [[line(one.title), line(one.last["waits"])] for one in open_ones if one.state == "waits"],
        "failed": lost,
        "succeeded": [[line(one.title), "finished"] for one in runs if one.state == "finished"][:3],
        "progress": [[line(one.title), one.now - 1, len(one.loop), "steps", f"now {step_name(one.now, one.loop)}" + (f", then {one.next()}" if one.next() else "")] for one in open_ones if not one.paused],
        "sections": [{"id": "runs", "type": "table", "title": "All runs", "cols": [["Run", "text"], ["Step", "text"], ["State", "text"], ["Next", "text"]],
                      "rows": [[line(one.title), step_name(one.now, one.loop), one.state, one.next()] for one in runs]},
                     {"id": "events", "type": "table", "title": "The last events", "cols": [["When", "time"], ["Run", "text"], ["What", "text"]], "rows": events(runs)},
                     *({"id": "page", "type": "link", "title": "The page with everything", "url": link} for link in links[:1])],
        "details": {"about": ABOUT.format(steps=", ".join(f"{n}. {step} ({lane})" for n, step, lane, *_rest in page.STEPS)), "runs": details,
                    "over": [f"{one.title}: {one.state}. {page.field(one.summary, 'Result')}" for one in runs if one.over], "issues": issues(home)},
    })


if __name__ == "__main__":
    print(json.dumps(answer()))  # plain signs only, whatever this computer can print
