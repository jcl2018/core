"""Open a run, move it from step to step, and keep the log of its times.

    python run.py open short-name "Name of the run"      a new run on its own branch, in its own folder
    python run.py step 4 runs/REPORT.md                  the run is at step 4 now (or: finished)
    python run.py part 2 5 "the page" runs/REPORT.md     part 2 of 5 of the current step is finished
    python run.py wait runs/REPORT.md                    the run waits for Charlie in a step of Claude's
    python run.py stop runs/REPORT.md                    Charlie stopped the run before its end

Every time comes from the computer's clock. The log lies next to the report, as
runs/REPORT.times.jsonl, one line for each move. The estimate of the work that is
left comes from the logs of finished runs, and it leaves out waiting for Charlie.
"""
import functools
import importlib.util
import itertools
import json
import re
import statistics
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).parent
STEPS = {"1": "Goal", "2": "Promises", "3": "Yes", "4": "Tests fail first", "5": "Build", "6": "Evidence",
         "7": "Real run", "8": "Correction", "9": "Clean-up", "10": "Ship"}
CHARLIES = ("3", "7")  # the steps at which a run waits for his answer
STRAIGHT = [step for step in STEPS if step != "8"]  # the way of a run that he calls right the first time
OVER = ("finished", "stopped")


@functools.cache
def adoption():
    """The script that knows the versions of core and of the tools."""
    spec = importlib.util.spec_from_file_location("adopt", Path(__file__).parent / "loop" / "scripts" / "adopt.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# ---- the log ---------------------------------------------------------------

def log_of(report):
    return Path(report).with_suffix(".times.jsonl")


def read_log(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()] if path.exists() else []


def finished_logs(folder):
    logs = [read_log(path) for path in sorted(Path(folder).glob("*.times.jsonl"))]
    return [log for log in logs if log and log[-1]["step"] == "finished"]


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


def one_pass(log, step):
    """Minutes of Claude's work in a step of a past run, for one pass through it: a run that went back did some steps more than once."""
    passes = sum(row["step"] == step and (n == 0 or log[n - 1]["step"] != step) for n, row in enumerate(log))
    return minutes(log, "Claude").get(step, 0) / max(1, passes)


def this_visit(log):
    """The rows since the run came to the step it is at now."""
    start = len(log) - 1
    while start and log[start - 1]["step"] == log[start]["step"]:
        start -= 1
    return log[start:]


def left(log, history, now):
    """Minutes of Claude's work that are left, from the finished runs, or None when there is no finished run."""
    if not history or not log:
        return None
    step = log[-1]["step"]
    if step in OVER:
        return 0
    usual = {name: statistics.median(one_pass(past, name) for past in history) for name in STEPS}
    visit = this_visit(log)
    spent = minutes(visit, "Claude", now).get(step, 0)
    counted = [row for row in visit if row.get("done")]
    if counted:  # parts of this step are finished: the pace of those parts or the usual time, whichever is slower
        last = counted[-1]
        pace = minutes(visit[:visit.index(last)] + [last], "Claude").get(step, 0) / last["done"]
        here = max(pace, usual[step] / last["of"]) * (last["of"] - last["done"])
    else:
        here = max(0, usual[step] - spent)
    behind = 3 if step == "8" else int(step)  # from a correction the run goes back to step 4 at least
    return here + sum(usual[name] for name in STRAIGHT if int(name) > behind)


# ---- moving a run ------------------------------------------------------------

def place(log):
    """The words of the report's summary for where a run is: its step, and whether it waits for Charlie inside it or was stopped."""
    if log[-1]["step"] == "finished":
        return "Finished"
    last = [row for row in log if row["step"] in STEPS][-1]
    note = ", stopped" if log[-1]["step"] == "stopped" else ", waits for Charlie" if last["turn"] == "Charlie" and last["step"] not in CHARLIES else ""
    return f"Step {last['step']}. {STEPS[last['step']]}{note}"


def move(report, step, done=None, of=None, what=None, wait=False):
    """Write one line in the log of a run, with the time from the clock, and bring the report to the same step."""
    report, now = Path(report), datetime.now().astimezone()
    if step not in OVER and step not in STEPS:
        sys.exit(f"refused: there is no step {step}")
    if of is not None and not 0 < done <= of:
        sys.exit(f"refused: part {done} of {of} is not a part")
    if not report.exists():
        sys.exit(f"refused: there is no report {report}")
    path = log_of(report)
    log = read_log(path)
    if not log and step != "1":
        sys.exit("refused: this run has no log, and only step 1 starts one")
    if log and (log[-1]["step"] == "stopped" or (step in OVER and log[-1]["step"] in OVER)):
        sys.exit(f"refused: this run is over: {log[-1]['step']}")
    row = {"at": now.isoformat(timespec="seconds"), "step": step}
    if step not in OVER:
        row["turn"] = "Charlie" if wait or step in CHARLIES else "Claude"
    if of:
        row.update(done=done, of=of, what=what)
    history = finished_logs(report.parent)
    estimate = left(log + [row], history, now)
    if estimate is not None and step not in OVER:
        row.update(left=round(estimate), runs=len(history))
    with path.open("a", encoding="utf-8", newline="\n") as out:
        out.write(json.dumps(row, ensure_ascii=False) + "\n")
    text = report.read_text(encoding="utf-8")
    text = re.sub(r"(?m)^- \*\*Made with:\*\* .*\n", "", text)
    report.write_text(re.sub(r"(?m)^- \*\*Now at:\*\* .*$", f"- **Now at:** {place(log + [row])}\n- **Made with:** {adoption().made_with()}", text, count=1), encoding="utf-8", newline="\n")
    return row


# ---- opening a run -----------------------------------------------------------

def git(where, *words, check=True):
    done = subprocess.run(["git", "-C", str(where), *words], capture_output=True, text=True, encoding="utf-8")
    if check and done.returncode:
        sys.exit(f"refused: git {' '.join(words)} failed: {done.stderr.strip()}")
    return done.stdout.strip() if check else done.returncode


def limit():
    found = re.search(r"at most (\d+) runs open at the same time", (ROOT / "CLAUDE.md").read_text(encoding="utf-8"))
    return int(found.group(1)) if found else 1


def folders():
    """The folders of this repo with the branch each is on, the first one first. It lists a folder that somebody deleted by hand too."""
    parts = [dict(line.split(" ", 1) for line in part.splitlines() if " " in line) for part in git(ROOT, "worktree", "list", "--porcelain").split("\n\n")]
    return {Path(part["worktree"]): part.get("branch", "").removeprefix("refs/heads/") for part in parts if "worktree" in part}


def free(folder):
    """A folder is free when everything in it is merged: no file differs from the commit, and main holds the commit."""
    return not git(folder, "status", "--porcelain") and git(folder, "merge-base", "--is-ancestor", "HEAD", "origin/main", check=False) == 0


def halted(folder, branch):
    """True when the run of a folder was stopped: it keeps its folder, because nothing is deleted without Charlie, and takes no place."""
    log = read_log(folder / "runs" / f"{branch.removeprefix('run/')}.times.jsonl")
    return bool(log) and log[-1]["step"] == "stopped"


def open_run(short, name):
    """Start a run from the newest main: a branch and a folder of its own, its report and its log."""
    adoption().need_tools()
    git(ROOT, "fetch", "-q", "origin", "main")
    known = folders()
    first = next(iter(known))
    # only the folders of runs, and the first folder while it is on main; any other folder is somebody else's work
    ours = [folder for folder, branch in known.items() if folder.exists() and (branch.startswith("run/") or (folder == first and branch == "main"))]
    empty = [folder for folder in ours if free(folder)]
    still = [folder for folder in ours if folder not in empty and not halted(folder, known[folder])]
    if len(still) >= limit():
        sys.exit(f"refused: {len(still)} runs are open, and that is the limit")
    title = f"{datetime.now():%Y-%m-%d}-{short}"
    if git(ROOT, "cat-file", "-e", f"origin/main:runs/{title}.md", check=False) == 0:
        sys.exit(f"refused: main already holds a run with the name {title}")
    if empty:  # nothing is deleted: the folder of a merged run is used again
        folder = empty[0]
        git(folder, "switch", "-q", "--no-track", "-c", f"run/{title}", "origin/main")
    else:
        names = (first.with_name(f"{first.name}-{number}") for number in itertools.count(2))
        folder = next(name for name in names if name not in known and not name.exists())
        git(ROOT, "worktree", "add", "-q", "--no-track", "-b", f"run/{title}", str(folder), "origin/main")
    report = folder / "runs" / f"{title}.md"
    text = (folder / "runs" / "TEMPLATE.md").read_text(encoding="utf-8")
    text = re.sub(r"(?s)<!--.*?-->\n\n?", "", text, count=1).replace("<name of the run>", name)
    report.write_text(text, encoding="utf-8", newline="\n")
    move(report, "1")
    print(f"{name}: branch run/{title}, folder {folder}")
    return folder


def step_of(report):
    log = read_log(log_of(report))
    return log[-1]["step"] if log else sys.exit(f"refused: there is no log of {report}")


def main(words):
    if len(words) == 3 and words[0] == "open":
        open_run(words[1], words[2])
    elif len(words) == 3 and words[0] == "step":
        print(move(words[2], words[1]))
    elif len(words) == 5 and words[0] == "part":
        print(move(words[4], step_of(words[4]), int(words[1]), int(words[2]), words[3]))
    elif len(words) == 2 and words[0] == "wait":
        print(move(words[1], step_of(words[1]), wait=True))
    elif len(words) == 2 and words[0] == "stop":
        print(move(words[1], "stopped"))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    adoption().settle()  # a new version of core reaches the other repos as soon as nothing is being built in them
    main(sys.argv[1:])
    adoption().settle()
