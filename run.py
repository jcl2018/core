"""Open a run, move it from step to step, keep the log of its times and its limits, and keep the findings.

    python run.py open short-name "Name of the run"      a new run on its own branch, in its own folder
    python run.py step 4 runs/REPORT.md                  the run is at step 4 now (or: finished)
    python run.py part 2 5 "the page" runs/REPORT.md     part 2 of 5 of the current step is finished
    python run.py stop runs/REPORT.md                    Charlie stopped the run before its end
    python run.py try "Shipping, 3" runs/REPORT.md       a fix is made: does the check of that promise pass now?
    python run.py ask "the question" runs/REPORT.md      nothing can go on without Charlie's answer: abort the run
    python run.py go "Charlie's words" runs/REPORT.md    he answered: an aborted run goes on
    python run.py wait OTHER-RUN "what" runs/REPORT.md   the run needs code of another run that is not settled; it goes on with step or part
    python run.py room "the browser" runs/REPORT.md      wait until the computer has room for heavy work
    python run.py find KIND "Shipping, 3" "Checker in RUN" "Title" words.md    a finding becomes an open issue
    python run.py close 7 "what closed it"               close the issue of a finding
    python run.py next                                   open one run for the planned faults, or name the one they join
    python run.py skills "Next run"                      the skills that fit there (or: Status, Self-improvement, or the number of a step)

When a run comes to another step, the first command prints at most three lines for the chat.

Every time comes from the computer's clock. The log lies next to the report, as
runs/REPORT.times.jsonl, one line for each move. The estimate of the work that is
left comes from the logs of finished runs, and it leaves out waiting for Charlie.
The first four commands with the path of a report, and open, find, close and next with the
path of another repo as one more word at the end, work on the repo of that path. A repo that
adopted core is driven by the shipped version, in the folder core-shipped next to core.
The limits and the warnings are the lines in 3-guardrails.md. The findings are the open issues of the
repo on GitHub, read and written with gh.
"""
import contextlib
import functools
import importlib.util
import itertools
import json
import os
import re
import statistics
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).parent
HOME = None  # the repo of the run, when it is another one than core
STEPS = {"1": "Goal", "2": "Promises", "3": "Yes", "4": "Build", "5": "Evidence", "6": "Real run", "7": "Correction", "8": "Clean-up", "9": "Ship"}
TEN = {"1": "Goal", "2": "Promises", "3": "Yes", "4": "Tests fail first", "5": "Build", "6": "Evidence", "7": "Real run", "8": "Correction", "9": "Clean-up", "10": "Ship"}  # a run that began with ten steps keeps them
TODAY = {n: next(now for now, name in STEPS.items() if name == step.replace("Tests fail first", "Build")) for n, step in TEN.items()}  # which step of today each of the ten is
CHARLIES = ("Yes", "Real run")  # the steps at which a run waits for his answer
STAYS = "No old test case goes or changes."
YES = re.compile(r'Yes: ["\u201c](?!\W*(?:no|nope|not yet|not now|never|don.t|his words|their words)\W*["\u201d])[^"\u201c\u201d<>]*\w[^"\u201c\u201d<>]*["\u201d]', re.I)  # Claude writes down that it is a yes, and Charlie's words. What they mean is no question for a script; only a bare no is refused
NO = re.compile(r'No: ["\u201c](?!\W*his words|\W*their words)[^"\u201c\u201d<>]*\w[^"\u201c\u201d<>]*["\u201d]', re.I)  # an answer too: that test case stays as it is
OVER = ("finished", "stopped")
LONGEST = 400  # letters in one line for the chat
WHY_MISSED = "Why no test case caught it:"  # the line that every fault has to answer
HARD, WARNS = "Hard limit", "Warning"  # the two kinds of lines in 3-guardrails.md
OF_TESTS = PROMISES, FAULTS, CHECKS, PLANTED = ("Promises", "Planted faults", "Time for all checks", "Time for all planted faults")
COUNTED = TRIES, OPEN, ASKED, TIME, IDLE, *_tests = ("Tries on one failing check", "Runs open at once", "Decisions at one stop", "Work time in one run", "Standing still", *OF_TESTS)
NOBODY = "nobody"  # whose turn it was while a run stood still
COUNTED += (SENT := "Private things going to GitHub", *(RESOURCES := ("Processor in use", "Memory in use")))  # these abort nothing whatever their kind: private things stay here, and heavy work waits
COMPUTER = "the computer"  # whose turn it is while work waits for room
KINDS = {"fault": ("What goes wrong", "A check in `test.py` fails on it first, and the fix then makes that check pass."),
         "weak check": ("What nobody would notice", "`breaks.py` plants a fault of this kind and `python test.py` catches it."),
         "rests on Claude": ("What no script can see", "A script can see it after all, or it can no longer happen.")}


@functools.cache
def adoption():
    """The script that knows the other repos, the versions of core, and what may not go to GitHub."""
    spec = importlib.util.spec_from_file_location("adopt", Path(__file__).parent / "loop" / "scripts" / "adopt.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# ---- the skills inside the steps, and the words for the chat ---------------------

def skills():
    """The skills of the loop, from the table in PRINCIPLES.md: where each belongs, its name, whose it is, when it runs and what it gives."""
    about = Path(__file__).with_name("PRINCIPLES.md").read_text(encoding="utf-8").partition("\n## The tools inside the steps\n")[2].partition("\n## ")[0]
    rows = [[cell.strip().strip("`") for cell in line.strip("| ").split("|")] for line in about.splitlines() if line.startswith("|")]
    return [row for row in rows if len(row) == 5 and row[1:] != ["---"] * 4 and row[0] != "Step"]


def skills_of(step):
    """The skills of a step by its number, or of a place outside the steps by its name."""
    return [row for row in skills() if step in (row[0], row[0].split(".")[0])]


@functools.cache
def page_script():
    """The script of the page: the chat says the same words, cut at the same places."""
    spec = importlib.util.spec_from_file_location("page", Path(__file__).with_name("page.py"))
    page = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(page)
    return page


def told_at(text, step, name):
    """A field of a step in a report as it is after the last pass: the name of that pass, and its items."""
    part = (re.search(rf"(?ms)^## Step {step}\. .*?(?=^## |\Z)", text) or [""])[0]
    return (page_script().passes(page_script().field(part, name)) or [("", [])])[-1]


def found_by(text, step):
    """What the report says of each skill of a step: pairs of its name and what it found, or that it did not run."""
    return [tuple(part.strip() for part in one.partition(": ")[::2]) for one in told_at(text, step, "Skills")[1]]


def what_was_done(text, step):
    """The line for the chat on a step that is over: what was done, and what each skill found that ran."""
    ran = "; ".join(f"{name}: {words}" for name, words in found_by(text, step) if not words.lower().startswith("not run"))
    return f"Done: step {step}, {STEPS[step]}: {'; '.join(told_at(text, step, 'In short')[1])}." + (f" Skills: {ran}." if ran else " No skill ran." if skills_of(step) else "")


def skipped(text, step):
    """Whether the last pass through a step says that Charlie skipped it, with his words in quotes, and whether it says that it was skipped at all."""
    short = "; ".join(told_at(text, step, "In short")[1])
    return bool(re.match(r'(?i)skipped\b.*"[^"]*\w[^"]*"', short)), short.lower().startswith("skipped")


def unsaid(text, step, back=False, visit=1):
    """Why a run may not leave a step yet: its report says what was done there, and of every skill of the step what it found or why it did not run.

    One of every run has to run before the run goes on. Only a run that goes back may leave it out, with the reason. A later visit has words of its own."""
    if "- **Skills:**" not in text or step not in STEPS:
        return None  # a run that began before the steps had their skills
    told, rows, (his, left_out) = found_by(text, step), skills_of(step), skipped(text, step)
    if left_out and not his:
        return f"step {step} of its report says that it was skipped, and does not quote his words. Only Charlie can skip a step"
    names = [row[1] for row in rows]
    if strange := next((name for name, _words in told if name not in names), None):
        return f'"{strange}" is no skill of step {step}. Only the skills are split by "; "'
    for _where, name, _whose, when, _gives in rows if not his else []:
        words = [words for one, words in told if one == name]
        if len(words) != 1 or not re.match(r"(?i)(found|not run)\b(?! \.\.\.).*\w", words[0]) or "<" in words[0]:
            return f'step {step} of its report does not say once "{name}: found ...", or "{name}: not run, and why"'
        if when == "every run" and not back and words[0].lower().startswith("not run"):
            return f"{name} runs at step {step} in every run, and its report says that it did not"
    if not told_at(text, step, "In short")[1]:
        return f"step {step} of its report does not say in short what was done"
    for name in ("In short", *(["Skills"] if rows and not his else [])):
        if visit > 1 and told_at(text, step, name)[0] != f"Pass {visit}":
            return f'the run is at step {step} for the {visit}. time, and "{name}" there does not say it: Pass 1: ... | Pass {visit}: ...'
    return f"the words on step {step} are too long for the chat: {len(what_was_done(text, step))} letters, and {LONGEST} are allowed" if len(what_was_done(text, step)) > LONGEST else None


def stays_at(text, log, step):
    """Why a run may not go from its step to another one: something is unsaid, a step would be jumped over, or a stop does not say what it needs from Charlie."""
    last = last_step(log)
    if "- **Skills:**" not in text or last not in STEPS:
        return None
    path = [0, *(int(row["step"]) for row in log if row["step"] in STEPS)]
    came = lambda n: sum(a < n <= b or b == n < a for a, b in zip(path, path[1:]))  # how many times the run came to a step, or went past it
    if left_out := unsaid(text, last, step in STEPS and int(step) < int(last), came(int(last))):
        return left_out
    if STEPS[last] == "Correction" and step not in ("4", "2"):
        return "a correction leads back: to step 4 or step 2"
    for between in range(int(last) + 1, int(step) if step in STEPS else len(STEPS) + 1):
        if STEPS[str(between)] != "Correction" and not (skipped(text, between)[0] and told_at(text, between, "In short")[0] in (f"Pass {came(between) + 1}", *([""] if not came(between) else []))):
            return f"step {between}, {STEPS[str(between)]}, comes first. Only Charlie can skip a step, and its report quotes his words"
    if step in STEPS and STEPS[step] in CHARLIES:
        asks = page_script().field(text, "Needs Charlie")
        if re.match(r"(?i)(nothing|none|waiting|not yet)\b|\W*$|<", asks):
            return f'the line "Needs Charlie" in the summary does not say what step {step} needs from Charlie'
        if (stop := next((row for row in reversed(log) if row.get("asks")), None)) and stop["step"] != step and stop["asks"] == asks:
            return f'the line "Needs Charlie" in the summary has the same words as at step {stop["step"]}'
    return None


def message(text, step, before, repo="", reached=""):
    """The words for the chat when a run comes to a step: at most three short lines, in the words of the page."""
    now = [row[1:4:2] for row in skills_of(step)]
    always, others = [name for name, when in now if when == "every run"], [f"{name} ({when})" for name, when in now if when != "every run"]
    here = f" Skills: {', '.join(always)}{'; ' if always and others else ''}{'when it fits: ' + ', '.join(others) if others else ''}." if now else ""
    if step in STEPS and STEPS[step] in CHARLIES:
        here = f" From you: {page_script().field(text, 'Needs Charlie') or 'your answer'}."
    after = {"3": "after your yes step 4, Build", "6": "step 8, Clean-up, when it is right, or step 7, Correction, when it is not", "7": "back to step 4, Build, or to step 2, Promises, when the want is new",
             "9": "the merge, and then step 9 is done and the run is finished", "finished": "you choose the next run"}
    following = f"Next: {after.get(step) or f'step {int(step) + 1}, {STEPS[str(int(step) + 1)]}'}."
    if reached:
        here, following = f" The reason: {reached}.", "Next: Claude writes down why, and one solution. The run goes on after your answer."
    first, rest = page_script().opening(text, repo) + here, " … the rest is on the page."
    return "\n".join([first if len(first) <= LONGEST else first[:LONGEST - len(rest)] + rest, *([what_was_done(text, before)] if before else []), following])


def offer(where):
    """The skills that fit at a place, one line for each, and that one outside the nine steps runs only after Charlie's word. The one for the status is offered only when Charlie asks for it."""
    status = lambda row: row[3] == "you ask for status"
    rows = [row for row in (skills() if where == "Status" else skills_of(where)) if status(row) == (where == "Status")] or sys.exit(f"refused: there are no skills at {where!r}. Take one of: " + ", ".join(dict.fromkeys(row[0] for row in skills())))
    return "\n".join([*(f"- {name} ({whose}), {when}: {gives}" for _where, name, whose, when, gives in rows), *([] if where[0].isdigit() else ["Each of them runs only after Charlie's word."])])


# ---- the log ---------------------------------------------------------------

def log_of(report):
    return Path(report).with_suffix(".times.jsonl")


def read_log(path):
    """The rows of a log. It refuses a log with a row that nothing can be read from."""
    try:
        rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()] if path.exists() else []
        if all(row["step"] in (*TEN, *OVER, "aborted") and when(row).tzinfo and ("turn" in row or row["step"] in OVER) and (not row.get("done") or row["of"] and row["what"]) for row in rows):
            return rows
    except (LookupError, TypeError, ValueError, OSError):
        pass
    sys.exit(f"refused: the log of its times cannot be read: {path.name}")


def append(report, rows):
    if rows:
        with log_of(report).open("a", encoding="utf-8", newline="\n") as out:
            out.write("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows))


def finished_logs(folder):
    logs = []
    for path in sorted(Path(folder).glob("*.times.jsonl")):
        with contextlib.suppress(SystemExit):  # the broken log of another run is left out
            logs.append(read_log(path))
    return [log for log in logs if log and log[-1]["step"] == "finished"]


def steps_of(log):
    """The steps of the loop that a run goes through: a log that began with today's nine says so in its first line."""
    return STEPS if log and log[0].get("steps") == len(STEPS) else TEN


def by_today(log):
    """A log by the numbers of today's steps, so that runs of both loops can be compared. The parts of the old step 4 say nothing about the build."""
    if steps_of(log) is STEPS:
        return log
    return [{**{key: value for key, value in row.items() if row["step"] != "4" or key not in ("done", "of", "what")}, "step": TODAY.get(row["step"], row["step"])} for row in log]


def when(row):
    return datetime.fromisoformat(row["at"])


def minutes(log, turn, until=None):
    """Minutes spent on one side, for each step: Claude's work, or waiting for Charlie."""
    spent = {}
    ends = [when(row) for row in log[1:]] + [until or when(log[-1])]
    for row, end in zip(log, ends):
        if row["step"] not in OVER and row["turn"] == turn:
            spent[row["step"]] = spent.get(row["step"], 0) + max(0, (end - when(row)).total_seconds() / 60)
    return spent


def worked(log, until=None):
    """The hours of Claude's work in a log."""
    return sum(minutes(log, "Claude", until).values()) / 60


def signs(report, log):
    """When there was a sign of work since the last line of a log: that line, and each file in the folder of the run that changed later. The log itself is none, because the scripts write it when they look."""
    found, own, page = [when(log[-1])], log_of(report).name, (shared() or ROOT / "pages").resolve()
    for folder, inside, files in os.walk(Path(report).resolve().parent.parent):
        inside[:] = [name for name in inside if name not in (".git", "__pycache__") and Path(folder, name) != page]  # git writes there, and the page script of core; a folder called pages in another repo is work
        for name in files:
            with contextlib.suppress(OSError):  # it is gone again
                found.append(datetime.fromtimestamp(os.stat(os.path.join(folder, name)).st_mtime).astimezone().replace(microsecond=0))
                found.pop() if name == own or found[-1] <= found[0] else None
    return sorted(found)


def looked(report, log, now):
    """The log with what a look at the folder adds: the end of a wait whose program is gone, since when a run at Claude's turn stands still, with no sign of work for more whole minutes than 3-guardrails.md allows, and since when there is work again."""
    over = settled(report, log)
    if len(over) > len(log):  # first the quiet time before the end of the wait, then that end
        return looked(report, quiet(report, log, when(over[-1])) + over[-1:], now)
    return quiet(report, log, now)


def quiet(report, log, now):
    """The log with since when a run at Claude's turn stood still, and since when there was work again, as far as the files show it up to a moment."""
    turn = log[-1].get("turn") if log else None
    if turn not in ("Claude", NOBODY):
        return log
    seen, row = [sign for sign in signs(report, log) if sign <= max(now, when(log[-1]))], {"step": last_step(log), **{name: log[-1][name] for name in ("left", "runs", "waits", "full", "since") if name in log[-1]}}  # a job that waits for room meanwhile still waits
    if turn == NOBODY:
        return quiet(report, log + [{"at": seen[1].isoformat(timespec="seconds"), **row, "turn": "Claude"}], now) if len(seen) > 1 else log
    if (now - seen[-1]).total_seconds() // 60 > limits()[IDLE]:
        return log + [{"at": seen[-1].isoformat(timespec="seconds"), **row, "turn": NOBODY}]
    return log


def look(report, now):
    """Read the log of the script's own run and write down at once what a look adds, because the next changed file hides when the folder was quiet."""
    log = read_log(log_of(report))
    more = looked(report, log, now)
    with contextlib.suppress(OSError):  # a log that nobody can write now is still shown
        append(report, more[len(log):])
    return more


def last_step(log):
    """The step a run is at. An aborted run is still at the step where it was aborted."""
    return [row["step"] for row in log if row["step"] != "aborted"][-1]


def one_pass(log, step):
    """Minutes of Claude's work in a step of a past run, for one pass through it: a run that went back did some steps more than once."""
    passes = sum(row["step"] == step and (n == 0 or log[n - 1]["step"] not in (step, "aborted")) for n, row in enumerate(log))
    return minutes(log, "Claude").get(step, 0) / max(1, passes)


def this_visit(log):
    """The rows since the run came to the step it is at now."""
    start = len(log) - 1
    while start and log[start - 1]["step"] in (last_step(log), "aborted"):
        start -= 1
    return log[start:]


def measured_by(log, history):
    """The finished runs that the estimate of a run is based on: for a run of ten steps its own kind, as long as there is one."""
    return [past for past in history if steps_of(past) is TEN] or history if steps_of(log) is TEN else history


def left(log, history, now):
    """Minutes of Claude's work that are left, from the finished runs, or None when there is no finished run."""
    if not history or not log:
        return None
    history = measured_by(log, history)
    steps, history = (TEN, history) if steps_of(log) is TEN and steps_of(history[0]) is TEN else (STEPS, [by_today(past) for past in history])
    log = log if steps is TEN else by_today(log)
    step, fix = last_step(log), next(n for n, name in steps.items() if name == "Correction")
    if step in OVER:
        return 0
    usual = {name: statistics.median(one_pass(past, name) for past in history) for name in steps}
    visit = this_visit(log)
    spent = minutes(visit, "Claude", now).get(step, 0)
    counted = [row for row in visit if row.get("done")]
    if counted:  # parts of this step are finished: the pace of those parts or the usual time, whichever is slower
        last = counted[-1]
        pace = minutes(visit[:visit.index(last)] + [last], "Claude").get(step, 0) / last["done"]
        here = max(pace, usual[step] / last["of"]) * (last["of"] - last["done"])
    else:
        here = max(0, usual[step] - spent)
    behind = 3 if step == fix else int(step)  # from a correction the run goes back to step 4 at least
    return here + sum(usual[name] for name in steps if name != fix and int(name) > behind)  # Charlie calls it right the first time


# ---- moving a run ------------------------------------------------------------

def place(log):
    """The words of the report's summary for where a run is: its step, and whether it was stopped or aborted there."""
    if log[-1]["step"] == "finished":
        return "Finished"
    last = [row for row in log if row["step"] in TEN][-1]
    note = f", {log[-1]['step']}" if log[-1]["step"] in ("stopped", "aborted") else ""
    return f"Step {last['step']}. {steps_of(log)[last['step']]}{note}"


def move(report, step, done=None, of=None, what=None, **more):
    """Write one line in the log of a run, with the time from the clock, and bring the report to the same step."""
    report, now = Path(report), datetime.now().astimezone()
    if step not in (*OVER, "aborted", *TEN):
        sys.exit(f"refused: there is no step {step}")
    if step == "aborted" and "limit" not in more:  # only abort() saves the work and asks for a reason and a solution
        sys.exit("refused: nobody marks a run as aborted by hand. When nothing can go on without Charlie: python run.py ask")
    if of is not None and not 0 < done <= of:
        sys.exit(f"refused: part {done} of {of} is not a part")
    if not report.exists():
        sys.exit(f"refused: there is no report {report}")
    path = log_of(report)
    log = read_log(path)
    if not log and step != "1":
        sys.exit("refused: this run has no log, and only step 1 starts one")
    if log and (log[-1]["step"] == "stopped" or (step in (*OVER, "aborted") and log[-1]["step"] in OVER)):
        sys.exit(f"refused: this run is over: {log[-1]['step']}")
    if log and log[-1]["step"] == "aborted" and step != "stopped" and not more.get("go"):
        sys.exit('refused: this run is aborted. When Charlie answers, it goes on with: python run.py go "his words"')
    text = report.read_text(encoding="utf-8")
    if not re.search(r"(?m)^- \*\*Now at:\*\* .*$", text):  # before anything is written: the log and the report move together or not at all
        sys.exit(f"refused: {report.name} has no line '- **Now at:** ...' in its summary, so the report would stay behind")
    steps = steps_of(log) if log else TEN if re.search(r"(?m)^## Step 10\. ", text) else STEPS
    if step not in (*OVER, "aborted", *steps):
        sys.exit(f"refused: there is no step {step}")
    if log and (report.resolve().parent.parent / ".git").exists() and step in steps and int(step) >= 4 and last_step(log) in ("1", "2", "3"):
        yes = re.sub(r"<[^>\n]*>", "", (re.search(r"(?ms)^## Step 3\..*?(?=^## |\Z)", text) or [""])[0])
        if last_step(log) == "2" or not re.search(r'"[^"\n]{2,}"', yes):
            sys.exit("refused: nothing is built before Charlie's yes. The run comes from step 3, and step 3 of its report quotes his words.")
        if steps is STEPS and (left_open := unanswered(text)):
            sys.exit(f"refused: nothing is built before Charlie's yes, and it covers the old test cases and the ideas too: {left_open}")
    if log and (report.resolve().parent.parent / ".git").exists() and step not in ("stopped", "aborted", last_step(log)) and steps is STEPS and (left_out := stays_at(text, log, step)):
        sys.exit(f"refused: the run does not leave step {last_step(log)} yet: {left_out}")
    old, before = len(log), log[-1].get("turn") if log else None
    try:
        log = looked(report, log, now)  # the time without a sign of work is nobody's
    except (LookupError, OSError) as fault:
        sys.exit(f"refused: the limits of 3-guardrails.md cannot be read: {fault}")
    row = {"at": now.isoformat(timespec="seconds"), "step": step}
    if step not in OVER:
        row["turn"] = "Charlie" if step == "aborted" or steps[step] in CHARLIES else "Claude"
    if not log and steps is STEPS:
        row["steps"] = len(STEPS)
    if step in steps and steps[step] in CHARLIES and "- **Skills:**" in text:
        row["asks"] = page_script().field(text, "Needs Charlie")
    row.update(more)
    if row.get("turn") == "Claude":  # it works while a job waits: the line is Claude's own, and says what waits
        row.update(waiting(report))
    if of:
        row.update(done=done, of=of, what=what)
    history = finished_logs(report.parent)
    estimate = left(log + [row], history, now)
    if estimate is not None and step not in OVER:
        row.update(left=round(estimate), runs=len(measured_by(log or [row], history)))
    reached = None  # the hard limits hold for Claude's work, also at the moment it goes to Charlie, and never while a run waits for him. They are read before the log is written.
    if step in steps and row["turn"] != COMPUTER and (row["turn"] == "Claude" or before in ("Claude", NOBODY, COMPUTER)):
        try:
            lines = rules()
            for line, count in counts(report, log + [row], now).items():
                number, unit, kind = lines[line]
                if kind == HARD and count - (forgiven(log + [row]) if line == TIME else 0) >= number:
                    reached = reached or (line, f"{line}, {round(count, 1):g} {unit}")
        except (LookupError, OSError) as fault:
            sys.exit(f"refused: the limits of 3-guardrails.md cannot be read: {fault}")
    append(report, log[old:] + [row])
    made, made_now = re.search(r"(?m)^- \*\*Made with:\*\* (.*)\n", text), adoption().made_with()
    if made and any(old["step"] in steps and int(old["step"]) >= 4 for old in log):  # the version a run was built with stays, and a later one is added
        made_now = made[1] if re.sub(r"^from step \d+: ", "", made[1].split("; ")[-1]) == made_now else f"{made[1]}; from step {last_step(log + [row])}: {made_now}"
    text = re.sub(r"(?m)^- \*\*Made with:\*\* .*\n", "", text)
    report.write_text(re.sub(r"(?m)^- \*\*Now at:\*\* .*$", f"- **Now at:** {place(log + [row])}\n- **Made with:** {made_now}", text, count=1), encoding="utf-8", newline="\n")
    if reached:
        abort(report, *reached)
    return row


def filled_in(text, title):
    """A part of a report, and the rows of its table that somebody filled in."""
    part = (re.search(rf"(?ms)^## {title}\n(.*?)(?=^## |\Z)", text) or ["", ""])[1]
    rows = [[cell.strip() for cell in line.strip().strip("|").split("|")] for line in part.splitlines() if line.strip().startswith("|")][2:]
    return part, [row for row in rows if not row[0].startswith("<")]


def unanswered(text):
    """Why nothing may be built yet: Charlie's one answer at step 3 covers the old test cases too. Each that goes, is merged or gets weaker stands in the report with Charlie's answer, or the report says that there is none. And each idea says where it goes, with a yes when that is a new, a reworded or a merged promise."""
    _part, ideas = filled_in(text, "Where each idea goes")
    if not ideas:
        return "the report does not say where each idea goes"
    for idea in ideas:
        if len(idea) < 4 or idea[2].startswith("Not sure") or not idea[2].startswith("A part is missing") and not YES.fullmatch(idea[3]):
            return f"an idea needs Charlie's word on where it goes: {idea[0][:80]}"
    part, rows = filled_in(text, "Test cases that go or change")
    if not rows and STAYS not in part:
        return f"the report does not say which old test cases go or change, or: {STAYS}"
    left = next((row for row in rows if not row[0].startswith("Moved: ") and not YES.fullmatch(row[-1]) and not NO.fullmatch(row[-1])), None)
    return f"an old test case goes or changes, and Charlie has not answered: {left[0][:80]}" if left else None


# ---- the limits ----------------------------------------------------------------

def rules():
    """The lines of 3-guardrails.md: the number, its unit and the kind of each."""
    text = (ROOT / "human-doc" / "3-guardrails.md").read_text(encoding="utf-8")
    found = {line: re.search(rf"(?m)^\| {line} \| ([\d.]+) ([^|]*?) \| ({HARD}|{WARNS}) \|", text) for line in COUNTED}
    if None in found.values():
        raise LookupError("3-guardrails.md has no number with a kind for: " + ", ".join(line for line in found if not found[line]))
    return {line: (float(one.group(1)), one.group(2), one.group(3)) for line, one in found.items()}


def limits():
    return {line: number for line, (number, _unit, _kind) in rules().items()}


def allowed():
    """How much of the processor and of the memory may be in use."""
    numbers = limits()
    return [numbers[name] for name in RESOURCES]


def computer():
    spec = importlib.util.spec_from_file_location("machine", Path(__file__).with_name("machine.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def shared():
    """The folder that git ignores in the first folder of the repo, which every run can see; None outside a repo."""
    link = ROOT / ".git"
    if link.is_file():  # the folder of a run: it names a place in the first folder
        return Path(link.read_text(encoding="utf-8").split("gitdir: ")[1].strip()).parents[2] / "pages"
    return ROOT / "pages" if link.exists() else None


def notes():
    """What waits for room in any run of this repo: a note for each, its words, and whether its program still runs."""
    if shared():
        for path in sorted(shared().glob("waits-*.json")):
            with contextlib.suppress(OSError, ValueError):  # a note that is written or taken away just now
                yield path, json.loads(path.read_text(encoding="utf-8")), computer().held(path)


def waits(report=None):
    """The work that waits for room now, the first one first: of one run, or of all."""
    return sorted((words for _path, words, alive in notes() if alive and (report is None or words["report"] == str(Path(report).resolve()))), key=lambda words: words["since"])


def waiting(report):
    """What a line of the log says about the work of a run that waits now: nothing when none does."""
    others = waits(report)
    return dict(waits=", ".join(one["what"] for one in others), full=[name for name in RESOURCES if any(name in one["full"] for one in others)], since=others[0]["since"]) if others else {}


def settled(report, log):
    """The log of a run, with the end of a wait whose program is gone: the last moment it touched its note."""
    if not log or log[-1].get("turn") not in ("Claude", COMPUTER, NOBODY) or "waits" not in log[-1] or waits(report):
        return log
    seen = [datetime.fromtimestamp(path.stat().st_mtime).astimezone() for path, words, _alive in notes() if words["report"] == str(Path(report).resolve())]
    kept = {key: log[-1][key] for key in ("step", "left", "runs") if key in log[-1]}
    return log + [{"at": max([when(log[-1]), *seen]).isoformat(timespec="seconds"), **kept, "turn": "Claude"}]


@contextlib.contextmanager
def said_only(what):
    """Work that waits is not stopped, and does not start, because of a log or a note that cannot be written."""
    try:
        yield
    except (SystemExit, OSError, ValueError) as fault:
        print(f"{what}: that it waits could not be written: {fault}", flush=True)


def room(what, report=None):
    """Return when the computer has room for heavy work. While it waits, a note and the log of the run say so; without a report that is the run of this folder, and with "" it is no run."""
    if report and not Path(report).exists():
        sys.exit(f"refused: there is no report {report}")
    if report is None and shared():
        report = ROOT / "runs" / f"{git(ROOT, 'branch', '--show-current').removeprefix('run/')}.md"
    report, held, machine = Path(report).resolve() if report else None, [], computer()

    def line():
        """Bring the log to what waits now: never in the turn of Charlie, or after the end of a run."""
        log = read_log(log_of(report)) if report else []
        if log and log[-1].get("turn") in ("Claude", COMPUTER, NOBODY):
            append(report, looked(report, log, datetime.now().astimezone())[len(log):])
            for path, words, alive in list(notes()):  # the log has the end of their waits now
                if not alive and words["report"] in ("", str(report)):
                    path.unlink()
            if now := waiting(report):
                move(report, log[-1]["step"], turn=COMPUTER, **now)

    def tell(full, since):
        print(f"{what}: waits for the computer since {datetime.fromtimestamp(since):%H:%M}, at its limit: {', '.join(full)}", flush=True)
        with said_only(what):
            line()
        with said_only(what):
            if shared():
                shared().mkdir(exist_ok=True)
                path = shared() / f"waits-{os.getpid()}-{time.time_ns()}.json"
                held.append((path, machine.hold(path, {"what": what, "full": full, "since": datetime.fromtimestamp(since).astimezone().isoformat(timespec="seconds"), "report": str(report or "")})))
        with said_only(what):
            line()

    def look(sleep):
        with contextlib.suppress(OSError):
            for path, _note in held:
                os.utime(path)  # the last sign of life, for when this program is killed
        return machine.measure(sleep)
    try:
        machine.wait_for_room(allowed(), tell, look)
    except OSError as fault:
        print(f"{what}: starts without a look at the computer: {fault}")
    finally:
        for path, note in held:
            with said_only(what):
                os.utime(path)
                note.close()
                line()
            with contextlib.suppress(OSError):
                path.unlink()


def tried(log):
    """The most fixes in a row after which one check still failed. A pass starts its count again, and so does Charlie's word after an abort for it."""
    failed = {}
    for row, before in zip(log, [{}] + log):
        if row.get("go") and before.get("limit") == TRIES:
            failed = {}
        elif "check" in row:
            failed[row["check"]] = 0 if row["passed"] else failed.get(row["check"], 0) + 1
    return max(failed.values(), default=0)


def forgiven(log):
    """The hours of work a run had used when Charlie last let it go on after an abort for its time: they do not abort it again."""
    again = [n for n, (row, before) in enumerate(zip(log[1:], log), start=2) if row.get("go") and before.get("limit") == TIME]
    return worked(log[:again[-1]]) if again else 0


def counts(report, log, now):
    """What is counted of one run, by the line in 3-guardrails.md and in its unit. A line that nobody measured is left out, and never guessed."""
    log, kept = looked(report, log, now), numbers_of(report)
    stood = [(end - when(row)).total_seconds() // 60 for row, end in zip(log, [when(row) for row in log[1:]] + [now]) if row.get("turn") == NOBODY]
    if log and log[-1].get("turn") == "Claude":  # quiet, but not yet for as long as the list allows
        stood.append((now - signs(report, log)[-1]).total_seconds() // 60)
    return {TRIES: tried(log), TIME: worked(log, now), IDLE: max([0, *stood]), **{line: kept[line] for line in OF_TESTS if line in kept}}


def passed(found):
    """The warnings that are passed, in words: which number, and by how much."""
    counted = [(line, round(found.get(line, 0), 1), number, unit) for line, (number, unit, kind) in rules().items() if kind == WARNS]
    return [f"{line}: {count:g} of {number:g} {unit}, {count - number:g} more" for line, count, number, unit in counted if count > number]


# ---- the numbers of the tests, kept for every run ---------------------------------

def is_full():
    """Whether the computer is at a limit of 3-guardrails.md now, or None when it cannot be measured."""
    with contextlib.suppress(OSError):
        return bool(computer().full(computer().measure(), allowed()))
    return None


def was_full(report, since, until, looks):
    """Whether the computer was at a limit between two moments: at one of the looks, or because work of the run waited for room meanwhile. None when a look could not tell."""
    log = read_log(log_of(report))
    ends = [when(row) for row in log[1:]] + [datetime.now().astimezone()]
    if True in looks or any("full" in row and end > since and when(row) < until for row, end in zip(log, ends)):
        return True
    return None if None in looks else False


def numbers_of(report):
    """The numbers of the tests of one run, or nothing when no script has counted them or they cannot be read."""
    with contextlib.suppress(OSError, ValueError):
        kept = json.loads(Path(report).with_suffix(".numbers.json").read_text(encoding="utf-8"))
        return {name: value for name, value in kept.items() if name == "at" or isinstance(value, dict if name == FULL else (int, float))} if isinstance(kept, dict) and "at" in kept else {}
    return {}


FULL = "full"  # in the file with the numbers: for each time whether the computer was full meanwhile, and null when nobody knows


def keep_numbers(report, promises, faults, checks, planted):
    """Keep how many promises and planted faults a run has, and how long each pass took, with a mark: (how long, whether the computer was full). It takes the place of an older pass."""
    kept = {"at": datetime.now().astimezone().isoformat(timespec="seconds"), PROMISES: promises, FAULTS: faults,
            CHECKS: round(checks[0], 1), PLANTED: round(planted[0], 1), FULL: {CHECKS: checks[1], PLANTED: planted[1]}}
    Path(report).with_suffix(".numbers.json").write_text(json.dumps(kept) + "\n", encoding="utf-8", newline="\n")


# ---- ending and going on -----------------------------------------------------------

def abort(report, line, count):
    """End the work on one run: log it, ask Claude for the reason and one solution in the report, and save the work on the branch of the run."""
    report = Path(report)
    move(report, "aborted", limit=line, count=count)
    note = lambda words: report.write_text(re.sub(r"(?m)^- \*\*Now at:\*\* .*$", lambda found: found.group(0) + words, report.read_text(encoding="utf-8"), count=1), encoding="utf-8", newline="\n")
    note(f"\n- **Why it was aborted:** <why, after {count}, the work is not done>\n- **Solution:** <the one solution that Claude recommends>")
    home = report.resolve().parent.parent
    print(f"aborted: {count}. Write why and one solution in the summary of {report.name}. Every other run goes on.")
    if (home / ".git").exists():
        fault = "this folder is not on the branch of the run" if git(home, "branch", "--show-current") != f"run/{report.stem}" else ""
        new = git(home, "ls-files", "--others", "--exclude-standard").replace("\n", ", ") or "none"
        clash = git(home, "diff", "--name-only", "--diff-filter=U").replace("\n", ", ")
        if clash or git(home, "rev-parse", "-q", "--verify", "MERGE_HEAD", check=False) == 0:  # a commit now would tell git that the clash is solved
            fault = fault or "a merge was not finished, and its files lie in the folder as they were" + (f"; these clash: {clash}" if clash else "")
        if not fault:
            fault = "git did not take the files" if git(home, "add", "-A", check=False) else "; ".join(adoption().problems(home))
            fault = fault or "git did not take the commit" if fault or git(home, "commit", "-q", "-m", f"Save the work of an aborted run: {count}", check=False) else ""
        if fault:
            note(f"\n- **Not saved:** {fault}")
            sys.exit(f"the work is not saved: {fault}")
        print("New files that are saved with it:", new)


def go(report, words):
    """Charlie answered: an aborted run goes on at its step, and the report keeps why it was aborted."""
    report = Path(report)
    log = read_log(log_of(report))
    if not log or log[-1]["step"] != "aborted" or not words.strip():
        sys.exit("refused: only an aborted run goes on, and only on Charlie's words")
    told = r"(?m)^(?:- \*\*Not saved:\*\* .*\n)?- \*\*Why it was aborted:\*\* ([^<\n].*)\n- \*\*Solution:\*\* ([^<\n].*)$"
    if not re.search(told, report.read_text(encoding="utf-8")):
        sys.exit("refused: the report does not say why the run was aborted, and then one solution")
    if len(taken(everywhere())) >= limits()[OPEN]:
        sys.exit("refused: as many runs are open as the limit allows")
    row = move(report, last_step(log), go=words)
    report.write_text(re.sub(told, lambda found: f"- **Aborted before:** {log[-1]['count']}. Why: {found.group(1)} Solution: {found.group(2)} Charlie: \"{words}\"", report.read_text(encoding="utf-8")), encoding="utf-8", newline="\n")
    return row


def open_log(name, home):
    """The folder of an open run in the repo of a folder, and its log, or nothing when no folder is on its branch."""
    return [(folder, read_log(folder / "runs" / f"{name}.times.jsonl")) for folder, branch in folders(home).items() if branch == f"run/{name}" and folder.exists()]


def may_never_come(name, home):
    """A sentence when the run whose code another one waits for was stopped or aborted, or nothing."""
    ended = [log[-1]["step"] for _folder, log in open_log(name, home) if log and log[-1]["step"] in ("stopped", "aborted")]
    return f"The run {name} was {ended[0]}: its code may never come." if ended else ""


def code_settled(name, home):
    """Whether other runs can build on the code of a run: it is merged, or its run is at step 5 or later with all code committed."""
    if git(home, "cat-file", "-e", f"origin/main:runs/{name}.md", check=False) == 0:
        return True
    for folder, log in open_log(name, home):
        return bool(log) and last_step(by_today(log)) in ("5", "6", "8", "9", "finished") and not git(folder, "status", "--porcelain", "--", ".", ":(exclude)runs", ":(exclude)TESTED.md")
    return False


def goes_on(other, home=None):
    """What the page says of a run that waits for the code of another one in its repo: whether it can go on."""
    home = home or ROOT
    with contextlib.suppress(SystemExit):  # the other run cannot be read, so nobody knows
        return "That code is settled: this run can go on." if code_settled(other, home) else may_never_come(other, home) or "It goes on when that code is settled."
    return "Nobody knows whether that code is settled: the log of that run cannot be read."


def wait(other, what, report):
    """Log that a run waits for the code of another run: only at Claude's turn, and only while that code is not settled."""
    log, home = read_log(log_of(report)), HOME or ROOT
    if not log or log[-1].get("turn") in (None, "Charlie") or not what.strip():
        sys.exit("refused: only a run at Claude's turn waits for other code, and it says what it needs")
    if other != Path(report).stem and code_settled(other, home):
        sys.exit(f"refused: the code of {other} is settled, so this run goes on. Nothing waits for a merge or a verdict.")
    if other == Path(report).stem or f"run/{other}" not in folders().values():
        sys.exit(f"refused: there is no other open run with the name {other}")
    words = f"the code of {other}: {what}"
    if lost := may_never_come(other, home):
        print(lost)
    if log[-1].get("waits") == words:  # it waits for this already, and the log keeps since when
        return log[-1]
    return move(report, last_step(log), turn="another run", waits=words, other=other)


def passes(home, where):
    """Whether the check of one promise passes now, from what the test command of a folder prints. The tests of another repo count as one check."""
    if HOME:
        return subprocess.run(adoption().test_command(home), cwd=home, shell=True, capture_output=True).returncode == 0
    group, _, number = where.rpartition(", ")
    out = subprocess.run([sys.executable, str(home / "test.py")], capture_output=True, text=True, encoding="utf-8", env={**os.environ, "PYTHONIOENCODING": "utf-8"}).stdout
    found = re.search(rf"(?m)^{re.escape(group)}\n(?:  .*\n)*?  (pass|FAIL)  {re.escape(number)}\. ", out)
    return found.group(1) == "pass" if found else sys.exit(f"refused: the test command prints no promise {where}")


# ---- opening a run -----------------------------------------------------------

def git(where, *words, check=True):
    done = subprocess.run(["git", "-C", str(where), *words], capture_output=True, text=True, encoding="utf-8")
    if check and done.returncode:
        sys.exit(f"refused: git {' '.join(words)} failed: {done.stderr.strip()}")
    return done.stdout.strip() if check else done.returncode


def folders(repo=None):
    """The folders of the repo of the run with the branch each is on, the first one first. It lists a folder that somebody deleted by hand too."""
    parts = [dict(line.split(" ", 1) for line in part.splitlines() if " " in line) for part in git(repo or HOME or ROOT, "worktree", "list", "--porcelain").split("\n\n")]
    return {Path(part["worktree"]): part.get("branch", "").removeprefix("refs/heads/") for part in parts if "worktree" in part}


def free(folder):
    """A folder is free when everything in it is merged: no file differs from the commit, and main holds the commit."""
    with contextlib.suppress(SystemExit):  # a folder that git cannot read is not free, and it stops no other run
        return not git(folder, "status", "--porcelain") and git(folder, "merge-base", "--is-ancestor", "HEAD", "origin/main", check=False) == 0
    return False


def halted(folder, branch):
    """True when the run of a folder was stopped: it keeps its folder, because nothing is deleted without Charlie, and takes no place. The same holds for an aborted run, and for a merged one with something left in its folder."""
    with contextlib.suppress(SystemExit):  # nobody knows where a run with a broken log is, so it keeps its place
        log = read_log(folder / "runs" / f"{branch.removeprefix('run/')}.times.jsonl")
        merged = log and log[-1]["step"] == "finished" and git(folder, "merge-base", "--is-ancestor", "HEAD", "origin/main", check=False) == 0
        return bool(log) and (merged or log[-1]["step"] in ("stopped", "aborted"))
    return False


def taken(known):
    """The folders of the runs that take a place: not merged, and neither stopped nor aborted."""
    return [folder for folder, branch in known.items() if branch.startswith("run/") and folder.exists() and not halted(folder, branch) and not free(folder)]


def everywhere():
    """The folders of core and of every repo that adopted it: one limit counts the open runs in all of them."""
    return {folder: branch for repo in [ROOT, *adoption().adopted(ROOT)] for folder, branch in folders(repo).items()}


def open_run(short, name):
    """Start a run from the newest main: a branch and a folder of its own, its report and its log. It refuses before it makes anything."""
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,59}", short):
        sys.exit(f"refused: the short name {short!r} cannot be used. Take small letters, numbers and hyphens, 60 at most.")
    if not name.strip() or re.search(r"[|<>\r\n]|@@", name):
        sys.exit(f"refused: the name {name!r} cannot be used. Take a line of words without | < > and @@.")
    here = HOME or ROOT
    fetched = git(here, "fetch", "-q", "origin", "main", check=not HOME)
    if HOME and (fetched or adoption().MARK.encode() not in adoption().claude_md(HOME, "origin/main")[1]):
        sys.exit(f"refused: {'main of ' + HOME.name + ' cannot be read on GitHub' if fetched else 'the lines of core are not on main of ' + HOME.name + ' yet'}. They get there after his yes: python loop/scripts/adopt.py merge PATH \"his words\"")
    known = folders()
    first = next(iter(known))
    # only the folders of runs, and the first folder of core while it is on main; any other folder is somebody else's work
    ours = [folder for folder, branch in known.items() if folder.exists() and (branch.startswith("run/") or (folder == first and branch == "main" and not HOME))]
    empty = [folder for folder in ours if free(folder)]
    if known[first] == "main" and first in ours and first not in empty:
        there = ", ".join(line.split(maxsplit=1)[1] for line in git(first, "status", "--porcelain").splitlines()) or "a commit that GitHub's main does not have"
        sys.exit(f"refused: the main folder {first} holds something that belongs to no run: {there}. Move it to the run it belongs to, and try again.")
    still = taken(everywhere())
    if len(still) >= limits()[OPEN]:
        sys.exit(f"refused: {len(still)} runs are open, and that is the limit")
    title = f"{datetime.now():%Y-%m-%d}-{short}"
    if git(here, "cat-file", "-e", f"origin/main:runs/{title}.md", check=False) == 0:
        sys.exit(f"refused: main already holds a run with the name {title}")
    if empty:  # nothing is deleted: the folder of a merged run is used again
        folder = empty[0]
        git(folder, "switch", "-q", "--no-track", "-c", f"run/{title}", "origin/main")
    else:
        names = (first.with_name(f"{first.name}-{number}") for number in itertools.count(2))
        folder = next(name for name in names if name not in known and not name.exists())
        git(here, "worktree", "add", "-q", "--no-track", "-b", f"run/{title}", str(folder), "origin/main")
    report = folder / "runs" / f"{title}.md"
    report.parent.mkdir(exist_ok=True)
    text = ((ROOT if HOME else folder) / "runs" / "TEMPLATE.md").read_text(encoding="utf-8")
    text = re.sub(r"(?s)<!--.*?-->\n\n?", "", text, count=1).replace("<name of the run>", name)
    report.write_text(text, encoding="utf-8", newline="\n")
    move(report, "1")
    text = report.read_text(encoding="utf-8")
    print("\n".join([f"{name}: branch run/{title}, folder {folder}", *(adoption().damaged() if (ROOT / ".git").exists() else []), *([message(text, "1", None, HOME.name if HOME else "")] if "- **Skills:**" in text else [])]))
    return folder


def step_of(report):
    log = read_log(log_of(report))
    return log[-1]["step"] if log else sys.exit(f"refused: there is no log of {report}")


# ---- the findings: the open issues of the repo ----------------------------------

def repo():
    """The repo on GitHub, as owner/name."""
    found = re.search(r"github\.com[:/]([^/\s]+/[^/\s]+?)(?:\.git)?$", git(HOME or ROOT, "remote", "get-url", "origin"))
    return found.group(1) if found else sys.exit("refused: this repo has no home on GitHub")


def gh(path, data=None, method="POST"):
    """What GitHub answers. Without data it reads every page of a list."""
    words = ["--paginate", "--slurp"] if data is None else ["--method", method, "--input", "-"]
    try:
        done = subprocess.run(["gh", "api", path, *words], input=json.dumps(data or {}), capture_output=True, text=True, encoding="utf-8")
    except OSError as fault:
        sys.exit(f"refused: gh cannot be started: {fault}")
    if done.returncode:
        sys.exit(f"refused: GitHub did not answer: {done.stderr.strip()[:200]}")
    answer = json.loads(done.stdout)
    return [item for page in answer for item in page] if data is None else answer


def findings(raw, owner):
    """The findings among the open issues: the ones the owner of the repo opened with one of the three labels. Comments are never read."""
    found = []
    for issue in raw:
        labels, body = {label["name"] for label in issue["labels"]}, issue.get("body") or ""
        if "pull_request" in issue or issue["user"]["login"].lower() != owner.lower() or len(labels & set(KINDS)) != 1:
            continue
        kind, where = (labels & set(KINDS)).pop(), re.search(r"\*\*The promise it belongs to\*\* \(([^)\n]*)\)", body)
        text = re.match(r"\s*\*\*[^\n]*\*\*\s+(.*?)\s*(?=\n\*\*The promise|\Z)", body, re.S)
        found.append({"number": issue["number"], "title": issue["title"], "kind": kind, "where": where.group(1) if where else "All",
                      "state": "open" if kind != "fault" else "accepted" if "accepted" in labels else "planned",
                      "text": " ".join((text.group(1) if text else issue["title"]).split())})
    return sorted(found, key=lambda one: one["number"])


def open_findings():
    return findings(gh(f"repos/{repo()}/issues?state=open&per_page=100"), repo().split("/")[0])


def planned():
    return [one for one in open_findings() if one["state"] == "planned"]


PRIVATE = {"an e-mail address": r"[\w.+-]+@[\w-]+\.\w", "a path in somebody's home folder": r"(?i)[a-z]:[\\/]+users[\\/]|/(?:users|home|c/users)/\w",
           "a password or a long code": r"(?i)(?:password|token|secret|api[ _-]?key)\s*[:=]\s*\S{6,}|\b(?=\w*\d)(?=\w*[a-z])\w{32,}\b"}


def public(*texts):
    """Refuse words that may not go into a public issue: private things, counted as in everything else that goes to GitHub, and what PRIVATE names."""
    names = ("the words of the issue", "the title of the issue", "the finder")
    found = adoption().private(HOME or ROOT, [("which anyone can read", "", {name: text.splitlines() for name, text in zip(names, reversed(texts))})])
    if len(found) > adoption().allowed():
        sys.exit("refused: " + "\n".join(found))
    for what, pattern in PRIVATE.items():
        if any(re.search(pattern, text) for text in texts):
            sys.exit(f"refused: the issue is public and the text holds {what}")


def names_of(repo):
    """What a finding can call the runs of a repo, in small letters: the name of the report, its short name and its title."""
    reports = {path for folder in folders(repo) if folder.exists() for path in (folder / "runs").glob("2*.md")}
    return {name.lower() for path in reports for name in (path.stem, path.stem[11:], path.read_text(encoding="utf-8", errors="replace").split("\n")[0].partition(": ")[2])} - {""}


def at_home(finder, *texts):
    """Refuse a finding that names a run of another repo than the one it goes to, or a run that nobody knows: it may be a private one."""
    if not (ROOT / ".git").exists():
        return
    said, run = " ".join([finder, *texts]).lower(), re.sub(r"^(?:the )?run ", "", finder.partition(" in ")[2].strip().lower())
    names = lambda some: any(re.match(re.escape(name) + r"(?=$|[,.;:]| \()", run) for name in some)
    target = adoption().first_of(HOME or ROOT)
    mine = names_of(target)
    for repo in [adoption().first_of(ROOT), *adoption().adopted(ROOT)]:
        others = names_of(repo) - mine if repo != target else set()
        if names(others) or [name for name in others if re.match(r"\d{4}-", name) and name in said]:
            sys.exit(f"refused: this names a run of {repo.name}, so it goes to the issues of {repo.name} and nowhere else")
    if not names(mine):
        sys.exit(f"refused: {target.name} has no run that is called {finder.partition(' in ')[2]!r}. Name the run as its report does.")


def find(kind, where, finder, title, words):
    """Open an issue for a finding, written so that somebody who does not know the run can follow it."""
    spec = importlib.util.spec_from_file_location("checks", Path(__file__).with_name("test.py"))
    checks = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(checks)
    known = {f"{group}, {n}": promise for group, rows in checks.GROUPS for n, (promise, _check) in enumerate(rows, start=1)} | {"All": "It touches every promise."}
    if HOME:  # the promises of another repo are in its own tests
        known = {"All": known["All"], **({where: f"Promise {where} of {HOME.name}"} if re.fullmatch(r"[^()\n]+, \d+", where) else {})}
    if kind not in KINDS or where not in known or not re.match(r"(Claude|Checker|Charlie|Break script) in \S", finder) or not title.strip() or not words.strip():
        sys.exit(f"refused: a finding has one of the kinds {', '.join(KINDS)}, a promise as the test command prints it, such as \"Shipping, 3\", or All, a finder such as \"Checker in RUN\", a title and a text")
    public(finder, title, words)
    at_home(finder, title, words)
    if kind == "fault" and not re.search(rf"(?mi)^\W*{WHY_MISSED}[^\w\n]*\w", words):
        sys.exit(f"refused: Charlie reads with each fault why the test cases missed it. Add a line to the text: {WHY_MISSED} ...")
    head, close_when = KINDS[kind]
    body = (f"**{head}**\n\n{words.strip()}\n\n**The promise it belongs to** ({where})\n\n> {known[where]}\n\n**When this can be closed**\n\n{close_when} Close it with one line on what solved it.\n\n---\n\n"
            f"- Found by: {finder}\n- Charlie: was not asked{'; it is planned for another run' if kind == 'fault' else ''}\n- Before you work on it, read the folder `human-doc`, `PRINCIPLES.md` and `TESTS.md`.\n")
    made = gh(f"repos/{repo()}/issues", {"title": title, "body": body, "labels": [kind] + (["planned"] if kind == "fault" else [])})
    print(f"#{made['number']}: {title}")


def close(number, words):
    """Close the issue of a finding, with a word on what closed it."""
    raw = gh(f"repos/{repo()}/issues?state=open&per_page=100")
    if not words.strip() or number not in [str(one["number"]) for one in findings(raw, repo().split("/")[0])]:
        sys.exit(f"refused: #{number} is no open finding, or nothing says what closed it")
    public(words)
    body = next(issue.get("body") or "" for issue in raw if str(issue["number"]) == number)  # one call, so that no issue is closed without a word or gets a word and stays open
    gh(f"repos/{repo()}/issues/{number}", {"state": "closed", "state_reason": "completed", "body": f"{body}\n\n**Closed:** {words}"}, "PATCH")
    print(f"#{number} is closed: {words}")


def next_run():
    """One run for all planned faults: open it, or name the open one they join while its promises are not approved. It never moves a run."""
    faults = planned()
    if not faults:
        return print("no fault is planned")
    known, wanted = folders(), r"run/([\d-]+)-planned-faults(?:-(\d+))?"
    listed = "\n".join(f"  #{one['number']} ({one['where']}): {one['title']}" for one in faults)
    logs = {branch: read_log(folder / "runs" / f"{branch.removeprefix('run/')}.times.jsonl") for folder, branch in known.items() if re.fullmatch(wanted, branch)}
    for branch, log in sorted(logs.items(), key=lambda one: not one[1] or last_step(one[1]) not in ("1", "2", "3")):  # first the one that can still take faults
        if log and log[-1]["step"] not in OVER and (log[-1]["step"] != "aborted" or int(last_step(log)) <= 3):  # one that was aborted later holds up no other fault
            step = last_step(log)
            told = "each of these joins it, if it is not there yet" if int(step) <= 3 else "its promises are approved, so faults that are not in it wait for the next one"
            return print(f"the run {branch} is open at step {step}: {told}\n{listed}")
    today = [int(found.group(2) or 1) for branch in git(HOME or ROOT, "branch", "--list", "--format=%(refname:short)").splitlines() if (found := re.fullmatch(wanted, branch)) and found.group(1) == f"{datetime.now():%Y-%m-%d}"]
    open_run(f"planned-faults-{max(today) + 1}" if today else "planned-faults", "Planned faults")
    print(f"draft its promises from these issues and stop at step 3\n{listed}")


def main(words):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="replace")  # a sign the computer cannot print stops nothing
    global HOME
    more = {"open": 4, "find": 7, "close": 4, "next": 2, "skills": 3}.get(words[0] if words else "")  # as many words when the last one is a repo
    place = Path(words[-1]) if more == len(words) else Path(words[-1]).resolve().parent.parent if words and more is None else None
    HOME = adoption().repo_for_run(place) if place and (more or (place / ".git").exists()) and adoption().first_of(place) != adoption().first_of(ROOT) else None
    if more == len(words):
        words = words[:-1] if HOME else sys.exit(f"refused: {place} is no other repo")
    elif words and words[0] in ("find", "close") and (ROOT / ".git").exists() and ROOT.resolve() == adoption().shared():
        sys.exit("refused: core-shipped works for other repos, and the issues of core are public. Give the path of the repo as the last word, or use the scripts of core for a finding about core.")
    if len(words) == 3 and words[0] == "open":
        open_run(words[1], words[2])
    elif len(words) == 3 and words[0] == "step":
        home = Path(words[2]).resolve().parent.parent
        found = adoption().problems(home) if words[1] in ("9", "10", "finished") and (home / ".git").exists() else []  # the last moments before a push that a script sees
        if found:
            sys.exit("refused: this may not go to GitHub. Take it out first; the run goes on.\n" + "\n".join(found))
        log = read_log(log_of(words[2])) if Path(words[2]).exists() else []
        before = last_step(log) if log else None
        print(move(words[2], words[1]))
        text = Path(words[2]).read_text(encoding="utf-8")
        if words[1] not in OVER[1:] and words[1] != before and "- **Skills:**" in text:
            last = read_log(log_of(words[2]))[-1]
            print(message(text, words[1], before, HOME.name if HOME else "", str(last.get("limit")) if last["step"] == "aborted" else ""))
    elif len(words) == 2 and words[0] == "skills":
        print(offer(words[1]))
    elif len(words) == 5 and words[0] == "part":
        print(move(words[4], step_of(words[4]), int(words[1]), int(words[2]), words[3]))
    elif len(words) == 2 and words[0] == "stop":
        print(move(words[1], "stopped"))
    elif len(words) == 3 and words[0] == "try":
        step, passed = step_of(words[2]), passes(Path(words[2]).resolve().parent.parent, words[1])
        print("it passes" if passed else "it still fails")
        print(move(words[2], step, check=words[1], passed=passed))
    elif len(words) == 3 and words[0] == "ask":
        abort(words[2], "A question only Charlie can answer", words[1])
    elif len(words) == 3 and words[0] == "go":
        print(go(words[2], words[1]))
    elif len(words) == 4 and words[0] == "wait":
        print(wait(*words[1:]))
    elif len(words) == 3 and words[0] == "room":
        room(words[1], words[2])
    elif len(words) == 6 and words[0] == "find":
        find(*words[1:5], Path(words[5]).read_text(encoding="utf-8"))
    elif len(words) == 3 and words[0] == "close":
        close(words[1], words[2])
    elif words == ["next"]:
        next_run()
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    adoption().settle()  # a new version of core reaches the other repos as soon as nothing is being built in them
    main(sys.argv[1:])
    adoption().settle()
