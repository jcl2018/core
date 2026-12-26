"""Write the two files for Claude Duet, another Claude on another account that tells Charlie what waits for them.

    git config core-loop.statusfolder FOLDER     where they lie: set once on a computer, for every folder of the repo, and never committed

message.md is there only while it is Charlie's turn. context.md is always there and holds the full context of every run.
`run.py` calls this at every step and `page.py` each time the page is built. Only fields and tables of the reports are used,
so a block of code never gets in, and paths of this computer, e-mail addresses and keys are left out.
"""
import contextlib
import importlib.util
import os
import re
import subprocess
import time
from datetime import datetime
from pathlib import Path

MESSAGE, CONTEXT, FOLDER = "message.md", "context.md", "core-loop.statusfolder"
OPENING = """# core: the full context for Claude Duet

Written {now}. A script writes this file again at every step of a run. If that time is long ago, say so when you answer.

Whose turn it is: {turn}

## What this is

core is a loop in which Claude Code builds software for Charlie. A piece of work is called a run. Every run goes through ten steps:

{steps}

Charlie owns the goals and the promises. A promise is one plain line that can pass or fail. Claude Code owns the tests and the code. A run that reaches a hard limit, or cannot go on without an answer, is aborted until Charlie answers. A warning stops nothing. A checker is another Claude that reads the result and did not build it. A planted fault is a mistake that is put in on purpose, to see whether a check notices it. In the words of the runs below, "you" is Charlie, and "I" and "this session" are Claude Code.

You are Claude Duet. You see this folder and not the chat. These are your rules:

- Speak up only when message.md is there. It is there only while it is Charlie's turn, and it is gone after the answer.
- Use this file when Charlie asks you something. If the answer is not in it, say so.
- Charlie answers only in the chat with Claude Code. You never answer for Charlie, and nothing that is said to you reaches Claude Code.
- Do not bring up tests by yourself. Charlie does not want to look at them.
"""
ISSUES = """## The open issues of the repo, by kind

They belong to the whole repo. The links show the issues of now; the counts are from the last time a script counted them. A fault that is not fixed is planned for another run, or Charlie accepted it. A weak check could catch more than it does. "Rests on Claude" is what no script can see.
"""
LEADS = {"good": "leads to", "bad": "goes wrong and leads to", "old": "led until now to", "blocked": "must never lead to"}
HIDDEN = {"(a path on this computer)": r"(?i)(?:\b[a-z]:[\\/]|(?<![\w.:])/(?:users|home|c/users)/)[^\s\"'`|)]*", "(an e-mail address)": r"[\w.+-]+@[\w-]+(?:\.\w+)+"}


def script(name):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(f"{name}.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def git(home, *words):
    """What git answers in a folder of the repo, or nothing. A folder that is not one asks no repo around it."""
    if not (home / ".git").exists():
        return ""
    done = subprocess.run(["git", "-C", str(home), *words], capture_output=True, text=True, encoding="utf-8")
    return "" if done.returncode else done.stdout.strip()


def clock(moment):
    return f"{moment:%B} {moment.day}, {moment:%Y, %H:%M} (UTC{moment:%z})"


def clean(run, text):
    """The text without what belongs to this computer only."""
    for words, pattern in (HIDDEN | {"(a key)": run.PRIVATE["something like a key"]}).items():
        text = re.sub(pattern, words, text)
    return text.replace("`", "")


def dot(text):
    return text if text.endswith((".", "?", "!", '"')) else f"{text}."


def asks(page, run, report, last):
    """What a run asks Charlie now, as rows like those in its table of decisions. None when it is not Charlie's turn, and an empty list while Claude has not written all of it."""
    _name, summary, _now_text, now, *_rest = page.run_of(report)
    if page.aborted(report):
        if page.field(summary, "Needs Charlie").startswith("Nothing"):  # Charlie paused it
            return None
        rows = [["1", f"The run was aborted: {last.get('count', 'the report says why')}", page.field(summary, "Solution"), page.field(summary, "Why it was aborted"), page.replies(run, last)]]
    elif now in (3, 7) and not page.over(report):
        rows = page.decisions(summary)[1:]
    else:
        return None
    return rows if all(len(row) == 5 and all(cell and not cell.startswith("<") for cell in row) for row in rows) else []


def decided(rows, answer="Answer with"):
    return "\n\n".join(f"{number}. {dot(what)}\n   Claude recommends: {dot(advice)}\n   Why: {dot(why)}\n   {answer}: {reply}" for number, what, advice, why, reply in rows)


def message(page, waiting):
    """The message: about the first run that waits, with the others in one line."""
    _key, report, last, rows = waiting[0]
    summary = page.section(report, "Summary")
    since = f"\nWaiting since {clock(datetime.fromisoformat(last['at']))}." if "at" in last else ""
    yes = "" if page.aborted(report) else 'A plain "yes" accepts everything that Claude recommends here. '
    also = f"\n\nAlso waiting, one after the other: {', '.join(page.title_of(other[1]) for other in waiting[1:])}." if waiting[1:] else ""
    return (f"# It is your turn, Charlie\n\n{page.opening(report)}{since}\n\nIt asks {len(rows)} {'thing' if len(rows) == 1 else 'things'}:\n\n{decided(rows)}\n\n"
            f"{yes}Answer in the chat with Claude Code.\n\nThe page: {page.field(summary, 'Page')}{also}\n")


def whole(page, run, path, report, log, rows):
    """Everything about one open run that Charlie may ask about, except the test cases."""
    name, summary, _now_text, now, _marks, steps = page.run_of(report)
    part = page.section(report, "What was delivered")
    said = lambda text, field: "" if (words := page.field(text, field)).startswith(("<", "Not yet", "None yet")) else words
    listed = lambda text, *fields: [f"- {field}: {said(text, field)}" for field in fields if said(text, field)]
    last = log[-1] if log else {}
    out = [f"## {page.opening(report)}", "", *listed(summary, "Goal", "Result", "Why it was aborted", "Solution", "Not saved", "Aborted before", "Ways back taken", "Checker", "Page")]
    if last.get("waits"):
        out.append(f"- Waits for {'' if last.get('other') else 'room on the computer: '}{last['waits']}, since {clock(datetime.fromisoformat(last.get('since', last['at'])))}")
    if last.get("left") is not None:
        out.append(f"- Work that is left: about {page.lasted(last['left'])} of Claude's work, as estimated at {clock(datetime.fromisoformat(last['at']))}. The time that Charlie takes is not in it.")
    if log:
        out.append(f"- Warnings passed: {page.warnings_line(run, path, log)}")
    out += ["", "### The steps, and what is left", ""]
    for n, step, lane, *_rest in page.STEPS:
        kind, facts = steps[n]
        if kind != "todo":
            out.append(f"- {n}. {step} ({lane}): " + " ".join([f"{page.STATES[kind].replace('You are here', 'The run is here now')}.", *(dot(f"{label}{': ' if label else ''}{'; '.join(items)}") for label, items in facts)]))
    out += [f"- Still to come: {', '.join(f'{n}. {step} ({lane})' for n, step, lane, *_rest in page.STEPS if steps[n][0] == 'todo') or 'nothing'}", "", "### The promises", ""]
    drawn = {row[0]: row[1:] for row in page.picture_rows(report)}
    for number, words, *_rest in page.promise_rows(page.section(report, "Step 2.")):
        when, must, never, mark, old = drawn.get(number, [""] * 5)
        out.append(f"- Promise {number}{f', {mark.lower()}' if mark else ''}: {dot(words)}" + (f" When: {dot(when)} What must happen: {dot(must)} What must never happen: {dot(never)}" if must else "") + (f" The old words: {old}" if old.strip("- ") else ""))
    pictures = re.findall(r"^### ([^<\n]+)\n(.*?)(?=^### |\Z)", page.section(report, "The pictures of this run"), re.M | re.S)
    for title, body in pictures:
        table = page.decisions(body)
        boxes = {row[0]: f"{row[2]} ({row[3]})" for row in table if len(row) == 5 and row[0] != "Place"}
        ways = [row for row in table if len(row) == 4 and row[0] in boxes and row[1] in boxes]
        out += ["", f"### The picture \"{title}\", in words", ""] + [f"- {boxes[start]} {LEADS.get(look, LEADS['good'])} {boxes[end]}" + (f": {word}" if word.strip("-") else "") for start, end, word, look in ways]
    built = page.delivered_rows(report)
    out += ["", "### What was built, and what is not covered", ""] + ([f"- Promise {number}. Built: {dot(made)} Not covered: {hole}" for number, _promise, made, hole, _cases in built] or ["- Nothing is written about it yet."])
    out += [f"- {label}: {said(part, field)}" for field, label in (("Totals", "Totals"), ("For accepting", "Reasons for accepting it"), ("Against accepting", "Reasons against accepting it"), ("Short list", "Promises to merge, to drop or to fix")) if said(part, field)]
    before = [row for row in page.decisions(summary)[1:] if len(row) == 5]
    if rows:
        out += ["", "### The decisions that wait for Charlie now", "", decided(rows)]
    elif before:
        out += ["", "### Decisions in the report that do not wait for an answer now", "", decided(before, "The answers to choose from")]
    answers = [f"- At step {n}: {words}" for n in (3, 7, 8) if (words := said(page.section(report, f"Step {n}."), "What happened")) and not words.startswith(("Waiting", "No correction yet"))]
    out += ["", "### What Charlie answered in this run", ""] + (answers or ["- Nothing yet."])
    kinds = listed(part, *(kind for kind, _counts in page.open_kinds("")))  # the report has them from step 7 on
    return "\n".join(out + (["", "### The open issues when this run came to step 7", "", *kinds] if kinds else []))


def issues(page, home):
    """The open issues of the repo by kind, with each fault that is planned, as the table of what is tested has them."""
    tested = (home / "TESTED.md").read_text(encoding="utf-8", errors="replace") if (home / "TESTED.md").is_file() else ""
    planned = [f"- {item}" for item in page.bullets(tested, "Faults that are not fixed") if ", planned: " in item]
    return [ISSUES, *(f"- {kind}: {words}" for kind, words in page.kind_lines(tested)), *(["", "The faults that are planned:", "", *planned] if planned else []), ""] if page.field(tested, "Issues") else []


def queue(page, home):
    """The planned runs in their order, once main holds that list."""
    rows = [row for row in page.decisions(page.section(git(home, "show", "origin/main:QUEUE.md"), "The runs, in their order"))[1:] if len(row) == 4]
    return ["## The queue: the planned runs, in their order", "", *(f"{n}. {name}. Waits for: {dot(other)} Why it stands here: {why}" for n, (name, _goal, other, why) in enumerate(rows, start=1)), ""] if rows else []


def texts(page, run, source, homes, now):
    """The message, or nothing when it is not Charlie's turn, then the context, then the runs whose message is not written in full yet."""
    rows, waiting, half, open_ones, others = [], [], [], [], []
    for key, (path, report) in page.every_run(source, homes).items():
        log = []
        with contextlib.suppress(SystemExit):  # a broken log is shown as none
            log = run.read_log(run.log_of(path))
        if page.broken(report):
            others.append(f"- {key} cannot be read: {page.broken(report)}")
        else:
            rows.append((key, report, path, log))
    for key, report, path, log in page.in_order(rows, source.stem):
        name, asked = page.title_of(report), asks(page, run, report, log[-1] if log else {})
        if asked:
            waiting.append((key, report, log[-1] if log else {}, asked))
        elif asked is not None:
            half.append(name)
        if page.over(report) or (asked is None and page.aborted(report)):
            where = "stopped" if page.stopped(report) else "finished" if page.over(report) else "paused by Charlie"
            others.append(f"- {name}: {where}. {page.field(page.section(report, 'Summary'), 'Result')}")
            continue
        try:  # one report with a wrong row leaves the others alone
            open_ones.append(whole(page, run, path, report, log, asked))
        except (Exception, SystemExit) as fault:
            open_ones.append(f"## {page.opening(report)}\n\nThe rest of its report cannot be read ({type(fault).__name__}).")
    turn = f"Charlie's, for the run {page.title_of(waiting[0][1])}. See {MESSAGE}." if waiting else "Claude Code's. Nothing needs Charlie now."
    steps = "\n".join(f"{n}. {step} ({lane})" for n, step, lane, *_rest in page.STEPS)
    context = "\n".join([OPENING.format(now=clock(now), turn=turn, steps=steps), *(f"{one}\n" for one in open_ones), *queue(page, source.parent.parent), *issues(page, source.parent.parent), "## Every other run", "", *(others or ["None."]), "", "(the end)", ""])
    return message(page, waiting) if waiting else "", context, half


def put(path, text):
    """Replace a file as a whole, or take it away when there is no text. Dropbox may hold it open for a moment, so this tries again. The name of the file beside it is one that Dropbox does not send on."""
    with contextlib.suppress(OSError):
        if text and path.read_text(encoding="utf-8") == text:  # nothing new, so it does not look new
            return
    beside = path.with_name(f"~{path.name}.{os.getpid()}.tmp")
    try:
        for pause in (.1, .3, .6, 1, None):
            try:
                if not text:
                    return path.unlink(missing_ok=True)
                beside.write_text(text, encoding="utf-8", newline="\n")
                return os.replace(beside, path)
            except PermissionError:
                if pause is None:
                    raise
                time.sleep(pause)
    finally:
        with contextlib.suppress(OSError):
            beside.unlink(missing_ok=True)


def tell(report):
    """Bring both files up to date, and say in words for the page what is wrong with them, or nothing."""
    source = Path(report).resolve()
    folder = git(source.parent.parent, "config", "--local", "--path", "--get", FOLDER)
    if not folder:
        return "No folder is set for the files for Claude Duet."
    page, run, now, faults = script("page"), script("run"), datetime.now().astimezone(), []
    homes = page.folders(source.parent.parent)
    kept = next(iter(homes)) / "pages" / "duet.txt"  # when both were written last
    text, context, half = texts(page, run, source, homes, now)
    for name, words in ((CONTEXT, context), (MESSAGE, text)):
        try:
            put(Path(folder) / name, clean(run, words))
        except OSError as fault:
            faults.append(f"{name}: {fault.strerror}")
    if faults:
        since = kept.read_text(encoding="utf-8") if kept.exists() else "a time that nobody knows"
        return f"The files for Claude Duet are old, since {since}. {'; '.join(faults)}."
    kept.parent.mkdir(exist_ok=True)
    kept.write_text(clock(now), encoding="utf-8")
    return f"Claude Duet has no message yet about: {', '.join(half)}. What it asks is not written in full." if half else ""
