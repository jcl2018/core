"""The checks of the promises on other repos. `test.py` loads this file and runs one check for each promise.

Everything happens in a made-up world in a temp folder: a copy of core, a stand-in for GitHub, and two repos
that adopt it. Their owner, the version of gstack and the keys are made up too.
"""
import contextlib
import functools
import importlib.util
import io
import json
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timedelta
from pathlib import Path

ROOT = named_report = rails_reason = parts = tables = MADE = None  # the folder under test, four helpers of test.py, and the made-up world to copy
OWNER = "owner@example.invalid"
SCRIPT = "loop/scripts/adopt.py"
FAKE = "FAKE0fake" * 4  # every key in these checks is made up from this when they run, so no file holds one


# ---- the made-up world --------------------------------------------------------

def git(where, *words):
    done = subprocess.run(["git", "-C", str(where), *words], capture_output=True, text=True, encoding="utf-8")
    if done.returncode:
        raise RuntimeError(f"git {' '.join(words[:2])}: {done.stderr.strip()[:200]}")
    return done.stdout.strip()


def commit(where, message="work"):
    git(where, "add", "-A")
    git(where, "commit", "-q", "-m", message)


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def first_world(home):
    """Core with version 1.0.0 shipped, and two repos with a main of their own. Every check gets a copy of it."""
    shutil.copytree(ROOT, home / "core", ignore=shutil.ignore_patterns(".git", ".gstack", "pages", "__pycache__", "2026-*"))
    write(home / "core" / "CHANGELOG.md", "# Changelog\n\n## 1.0.0\n\nThe first version.\n")
    checks = load(Path(__file__).resolve().parents[1] / "test.py")
    write(home / "core" / "human-doc" / "3-guardrails.md", checks.made_up_limits())  # a small limit keeps the check short
    write(home / "core" / "runs" / "TEMPLATE.md", checks.plain_form((ROOT / "runs" / "TEMPLATE.md").read_text(encoding="utf-8")))
    machine = (home / "core" / "machine.py").read_text(encoding="utf-8")
    write(home / "core" / "machine.py", machine + "\n\ndef measure(_sleep=None):\n    return 50, 50\n")  # there is always room, and no look at this computer
    write(home / "newsletter" / "check.py", "import sys\nsys.exit('hello' not in open('letter.txt').read())\n")
    write(home / "newsletter" / "CLAUDE.md", "# Newsletter\n\n<!-- gstack:verify: python check.py -->\nNo line at the end of this file: keep it so.\r\nmine")
    write(home / "newsletter" / "letter.txt", "hello\n")
    write(home / "trading" / "readme.txt", "hello\n")
    for name in ("core", "newsletter", "trading"):
        git(home, "init", "-q", "-b", "main", name)
        commit(home / name, "start")
        git(home, "init", "-q", "--bare", "-b", "main", f"github-{name}")
        git(home / name, "remote", "add", "origin", f"../github-{name}")
        git(home / name, "push", "-q", "origin", "main")
    git(home / "core", "tag", "v1.0.0")


@contextlib.contextmanager
def world(make=lambda home: shutil.copytree(MADE, home)):
    """The made-up world, or a copy of it. Git knows only the made-up owner there, and nothing is printed."""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        config = Path(folder) / "gitconfig"
        write(config, "[user]\n\tname = Owner\n\temail = 1+owner@users.noreply.github.com\n[core]\n\tautocrlf = false\n[init]\n\tdefaultBranch = main\n\ttemplateDir =\n[gc]\n\tauto = 0\n")
        names = {"GIT_CONFIG_GLOBAL": str(config), "GIT_CONFIG_NOSYSTEM": "1"}
        kept = {name: os.environ.get(name) for name in names}
        os.environ.update(names)
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                make(Path(folder) / "code")
                yield Path(folder) / "code"
        finally:
            for name, value in kept.items():
                os.environ.pop(name) if value is None else os.environ.update({name: value})


def load(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def adoption(core, gstack="9999.0"):
    """The script that adopts a repo, from a made-up core, with a made-up version of gstack."""
    script = load(core / SCRIPT)
    script.gstack = lambda: gstack
    return script


def runner(core, gstack="9999.0"):
    """run.py of a made-up core, with the same made-up gstack."""
    script, helper = load(core / "run.py"), adoption(core, gstack)
    script.adoption = lambda: helper
    return script


def refused(call, *words):
    """What a script says when it refuses a call, or nothing when it goes on."""
    try:
        call(*words)
        return ""
    except SystemExit as stop:
        return str(stop) if stop.code else ""


def missing(name, reason):
    return None if (ROOT / name).exists() else reason


def state(repo):
    """Everything git knows of a repo and every file in it: equal before and after when nothing changed."""
    return (git(repo, "for-each-ref", "refs/heads", "refs/tags"), git(repo, "status", "--porcelain", "--branch"),
            {path.name: path.read_bytes() for path in repo.iterdir() if path.is_file()})


def at_step(repo, name, step, turn="Claude", *more):
    """A made-up run of a repo in the folder of that repo, at one step."""
    if not (repo / ".git" / "HEAD").read_text().strip().endswith(f"/run/{name}"):
        git(repo, "switch", "-q", "-c", f"run/{name}")
    write(repo / "runs" / f"{name}.md", named_report(name, {"3": "Step 3. Yes", "4": "Step 4. Build"}.get(step, "Finished")))
    rows = [{"at": datetime.now().astimezone().isoformat(), "step": step, "turn": turn, "steps": 9}, *more]
    write(repo / "runs" / f"{name}.times.jsonl", "".join(json.dumps(row) + "\n" for row in rows))
    return repo / "runs" / f"{name}.md"


def ship(core, number):
    """Change the loop of a made-up core on a branch, and merge it the way step 9 does."""
    git(core, "switch", "-q", "--no-track", "-c", f"run/change-{number or 'none'}", "origin/main")
    with (core / "PRINCIPLES.md").open("a", encoding="utf-8", newline="\n") as out:
        out.write("\nOne more rule.\n")
    if number:
        text = (core / "CHANGELOG.md").read_text(encoding="utf-8")
        write(core / "CHANGELOG.md", text.replace("# Changelog\n", f"# Changelog\n\n## {number}\n\nA change.\n", 1))
    commit(core)
    git(core, "push", "-q", "origin", "HEAD")
    merger = load(core / "test.py")
    merger.ROOT, merger.blocked, merger.control.open_reason = core, lambda _root: None, lambda _branch: None  # this made-up core has no reports
    return refused(merger.merge)


def done_report(old, new=""):
    """A real finished report of core, which stands at the clean-up with Charlie's verdict in it, with one thing in it changed."""
    text = (ROOT / "runs" / "2026-12-25-findings-become-runs.md").read_text(encoding="utf-8")
    text = re.sub(r"(?m)^- \*\*Now at:\*\* .*$", "- **Now at:** Step 8. Clean-up", text)  # that run is over by now
    text = text.replace("\n- **Page:** ", '\n- **Changed in human-doc:** `promises.md`: the promises of this run. Yes: "yes"\n- **Page:** ', 1)  # and this line
    text = text.replace("\n## Step 1. Goal\n", "\n## What went wrong\n\nNo bug was found.\n\n## Step 1. Goal\n", 1)  # the form got this part later
    text = as_today(text)
    assert old in text
    return text.replace(old, new)


def as_today(text):
    """A saved report of ten steps in the form of today: the tests and the build are one step, and it says where each idea goes and what failed first."""
    tests, build = (re.search(rf"(?ms)^## Step {n}\. .*?(?=^## )", text)[0] for n in (4, 5))
    marks = [(row[0], row[4]) for rows in tables(dict(parts(text)).get("The promises of this run", "")) for row in rows[1:] if len(row) == 6]
    text = re.sub(r"(?m)^## Step (\d+)\. ", lambda n: f"## Step {int(n[1]) - (int(n[1]) > 4)}. ", text.replace(tests, "").replace(build, build.replace("\n- **Evidence:**", "\n- **Failed first:** " + "; ".join(f'{n}: "it is not there"' for n in [n for n, _mark in marks] or ["1"]) + "\n- **Evidence:**", 1)))
    rows = "".join(f"| idea {n} | None: it is new | {'No promise' if mark == 'New' else chr(84) + 'he words don' + chr(39) + 't fit'}: promise {n} | Yes: \"yes\" |\n" for n, mark in marks if mark in ("New", "Changed")) or "| the goal | The tests, 1 | A part is missing: promise 1 | - |\n"
    form = "## Where each idea goes\n\n| Idea or bug | Closest promise | Where it goes | Charlie |\n| --- | --- | --- | --- |\n" + rows
    return text.replace("\n## Step 1. Goal\n", f"\n{form}\n## Test cases that go or change\n\nNo old test case goes or changes.\n\n## Step 1. Goal\n", 1)


def sorted_out(text):
    """A new report in which the one idea of the run goes to a promise that is there already."""
    return re.sub(r"(?m)^\| <the idea or the bug[^\n]*$", "| idea-one | The tests, 1 | A part is missing: promise 1 | - |", text, count=1)


def told_by(call, *words):
    """What a script prints, and what it says when it refuses."""
    with contextlib.redirect_stdout(io.StringIO()) as out:
        stop = refused(call, *words)
    return out.getvalue() + stop


def merge(script, folder):
    """The merge of a run in another repo, as the ship step does it: pushed first, then merged by the shipped core. Its table of promises holds the ones of its report."""
    listed = re.findall(r"(?m)^\| (\d+) \| ([^|\n]+) \| ([^|\n]+) \| ([^|\n]+) \| (?:New|Changed|Unchanged) \|", max((folder / "runs").glob("*.md"), key=lambda path: path.stat().st_mtime).read_text(encoding="utf-8"))
    write(folder / "human-doc" / "promises.md", "# The promises\n\n| Topic | # | When | What must happen | What must never happen |\n| --- | --- | --- | --- | --- |\n" + "".join(f"| All | {' | '.join(row)} |\n" for row in listed))
    commit(folder)
    git(folder, "merge", "-q", "origin/main")
    git(folder, "push", "-q", "origin", "HEAD")
    merger = load(script / "test.py")
    merger.ROOT = folder
    return told_by(merger.merge)


# ---- the checks, one for each promise -------------------------------------------

CHECKS = {"a_adopt": ["a_first"], "a_list": [], "a_drive": ["a_work", "a_safe"], "a_page": [], "a_own": [], "a_version": [], "a_private": []}  # each with its other parts
BEGUN = []


def begin():
    """Git is slow, so the checks run next to each other, each in a process of its own, and next to the older checks."""
    BEGUN.append(start("all", ROOT))


@functools.cache
def results(*names):
    """What the checks say: all of them when they have begun, or else only the ones that are asked for, as for one planted fault."""
    return json.loads((BEGUN[0] if BEGUN else start("all", ROOT, *names)).communicate()[0])


def start(*words):
    return subprocess.Popen([sys.executable, __file__, *map(str, words)], stdout=subprocess.PIPE, stderr=subprocess.PIPE, encoding="utf-8", env={**os.environ, "PYTHONIOENCODING": "utf-8"})


def apart(check):
    return functools.wraps(check)(lambda text: check(text) if __name__ == "__main__" else results(*([] if BEGUN else [check.__name__]))[check.__name__])


@apart
def a_adopt(_text):
    """Test cases 5, 6 and 7: an empty repo, a repo with its own files, and a second time."""
    if missing(SCRIPT, "x"):
        return "no script adopts a repo"
    if f"python {SCRIPT} repo" not in (ROOT / "CLAUDE.md").read_text(encoding="utf-8"):
        return "CLAUDE.md does not name the command that adopts a repo"
    with world() as home:
        script, repo, empty = adoption(home / "core"), home / "newsletter", home / "empty"
        write(repo / "letter.txt", "not saved yet\n")  # somebody is working in it
        before, main = state(repo), git(repo, "rev-parse", "main")
        script.main(["repo", str(repo)])
        after = state(repo)
        if git(repo, "rev-parse", "main", "origin/main").split() != [main, main] or after[1:] != before[1:]:
            return "adopting changes main, or the folder somebody works in"
        if git(repo, "diff", "--name-only", "main", "adopt-core").split() != ["CLAUDE.md", "human-doc/promises.md"] or git(repo, "rev-parse", "adopt-core~1") != main:
            return "adopting does more than one commit on a branch of its own that changes CLAUDE.md and makes the table of promises"
        old, new = (subprocess.run(["git", "-C", str(repo), "show", f"{branch}:CLAUDE.md"], capture_output=True).stdout for branch in ("main", "adopt-core"))
        if not new.startswith(old + b"\n") or not 3 <= new[len(old):].count(b"\n") <= 15:
            return "a line that was there is lost or changed, or more than a few lines are added"
        script.main(["repo", str(repo)])
        if state(repo) != after:
            return "adopting a second time changes something"
        git(repo, "commit", "-q", "-am", "somebody's work")
        git(repo, "merge", "-q", "adopt-core")
        git(repo, "push", "-q", "origin", "main")
        git(home, "clone", "-q", "github-newsletter", "again")  # merged, and the branch is gone
        after = state(home / "again")
        script.main(["repo", str(home / "again")])
        if state(home / "again") != after:
            return "adopting a repo that has adopted core before changes something"
        for path, words in ((home / "core", "core itself"), (home / "nowhere", "no git repo")):
            if words not in refused(script.main, ["repo", str(path)]):
                return f"{words} is not refused as a repo to adopt core"
        git(home / "trading", "branch", "adopt-core")
        before = state(home / "trading")
        if not refused(script.main, ["repo", str(home / "trading")]) or state(home / "trading") != before:
            return "a branch of somebody else with the same name is used or overwritten"
        git(home, "init", "-q", "empty")
        git(home, "init", "-q", "--bare", "github-empty")
        git(empty, "remote", "add", "origin", "../github-empty")
        write(empty / "CLAUDE.md", "mine\n")
        if "not in a commit" not in refused(script.main, ["repo", str(empty)]):
            return "a CLAUDE.md that is in no commit yet stands in the way of the lines, and nobody is told"
        (empty / "CLAUDE.md").rename(empty / "notes.txt")
        script.main(["repo", str(empty)])
        if git(empty, "ls-tree", "-r", "--name-only", "adopt-core").split() != ["CLAUDE.md", "human-doc/promises.md"] or git(empty, "branch", "--format=%(refname:short)") != "adopt-core":
            return "an empty repo does not adopt core on a branch of its own"
        git(empty, "push", "-q", "origin", "adopt-core:main")  # Charlie said yes, and it is merged
        reason = refused(runner(home / "core-shipped").main, ["open", "first", "The first", str(empty)])
        if reason:
            return f"after his yes the first run of a repo does not open: {reason.strip()[:150]}"
        if len(list(home.glob("empty*/runs/*first.md"))) != 1:
            return "the first run of a repo has no report in that repo"
    return None


def a_first(_text):
    """More of test case 5: an empty repo, from adopting to its first run on main. Its result counts for a_adopt."""
    if f"python {SCRIPT} merge PATH" not in (ROOT / "CLAUDE.md").read_text(encoding="utf-8"):
        return "CLAUDE.md does not name the command that brings the lines to main after his yes"
    with world() as home:
        script, repo = adoption(home / "core"), home / "empty"
        git(home, "init", "-q", "empty")
        git(home, "init", "-q", "--bare", "github-empty")
        script.main(["repo", str(repo)])
        if "no remote" not in refused(script.main, ["merge", str(repo), "yes"]):
            return "a repo without a remote gets no plain word when its lines are to be merged"
        git(repo, "remote", "add", "origin", "../github-empty")
        early = refused(runner(home / "core-shipped").main, ["open", "first", "The first", str(repo)])
        if "his yes" not in early or "fatal" in early:
            return "a run before the yes, in a repo without a main, is refused with git's own words"
        for words in ("", "no, not yet"):
            if "yes" not in refused(script.main, ["merge", str(repo), words]) or git(repo, "ls-remote", "origin"):
                return "the lines get to main without Charlie's yes"
        reason = refused(script.main, ["merge", str(repo), "yes, do it"])
        if reason or git(repo, "ls-remote", "origin", "refs/heads/main").split()[0] != git(repo, "rev-parse", "adopt-core"):
            return f"after his yes the lines of an empty repo do not get to main: {reason[:150]}"
        if not (repo / "CLAUDE.md").exists() or git(repo, "status", "--porcelain", "--branch") != "## main":
            return "after the first merge the folder of an empty repo is not at main"
        kept = state(repo)
        if refused(script.main, ["merge", str(repo), "yes"]) or state(repo) != kept:
            return "merging the lines a second time changes something"
        git(home / "newsletter", "commit", "-q", "--allow-empty", "-m", "only here")
        script.main(["repo", str(home / "newsletter")])
        if "behind" not in told_by(script.main, ["merge", str(home / "newsletter"), "Yes"]) or "adopt-core" not in git(home / "newsletter", "log", "-1", "--format=%s", "origin/main"):
            return "a repo that has a main does not get the lines, or nobody is told that its folder is behind"
        trading = home / "trading"
        script.main(["repo", str(trading)])
        git(trading, "switch", "-q", "adopt-core")
        write(trading / "extra.txt", "nobody showed this to Charlie\n")
        commit(trading)
        git(trading, "switch", "-q", "main")
        write(trading / "newer.txt", "main moved on\n")
        commit(trading)
        git(trading, "push", "-q", "origin", "main")
        reason = refused(script.main, ["merge", str(trading), "yes"])
        if reason or sorted(git(trading, "ls-tree", "--name-only", "origin/main").split()) != ["CLAUDE.md", "human-doc", "newer.txt", "readme.txt"]:
            return f"the merge brings along what somebody else put on the branch, or does not go on when main has moved: {reason[:100]}"
        return first_run(home, repo)


@apart
def a_list(_text):
    """Adopting makes the table of all promises, or moves the list there that the repo has. Its result counts for the promise on that table."""
    place, mine = "human-doc/promises.md", "# Promises\r\n\r\nMine: keep it so.\r\n\n| # | When |\n| --- | --- |\n| 1 | always |"
    head = "| Topic | # | When | What must happen | What must never happen |"
    show = lambda repo, name: subprocess.run(["git", "-C", str(repo), "show", f"adopt-core:{name}"], capture_output=True).stdout
    with world() as home:
        script, repo = adoption(home / "core"), home / "newsletter"
        if "table is empty" not in told_by(script.main, ["repo", str(repo)]):
            return "nobody is told that the table of a repo without a list is empty"
        table = show(repo, place).decode("utf-8")
        if [line for line in table.splitlines() if line.startswith("|")] != [head, "| --- | --- | --- | --- | --- |"]:
            return "a repo that adopts core gets no empty table for its promises"
        if place not in show(repo, "CLAUDE.md").decode("utf-8"):
            return "the lines in the CLAUDE.md of another repo do not name the table of its promises"
        for name, start in (("Promises.md", home / "trading"), (place, home / "other"), ("human-doc/Promises.md", home / "third")):
            if not start.exists():
                git(home, "init", "-q", "-b", "main", start.name)
            (start / name).parent.mkdir(exist_ok=True)
            (start / name).write_bytes(mine.encode())
            write(start / "readme.txt", f"See {name}.\n")
            commit(start)
            git(start, "push", "-q", "origin", "main") if git(start, "remote") else None  # what counts is the main on GitHub
            told = told_by(script.main, ["repo", str(start)])
            files = git(start, "ls-tree", "-r", "--name-only", "adopt-core").split()
            if show(start, place) != mine.encode() or sorted(files) != ["CLAUDE.md", place, "readme.txt"]:
                return f"the list of promises that a repo has is changed, lost or doubled when it adopts core: {files}"
            if ("readme.txt" in told) != (name != place):
                return "nobody is told which files still name the old place of the list, or somebody is told so for nothing"
            if not (start / name).exists() or git(start, "status", "--porcelain"):
                return "the folder that somebody works in changes when the list of promises is moved"
        for name, words in (("fourth", "not in a commit"), ("fifth", "two lists")):
            git(home, "init", "-q", "-b", "main", name)
            for one in ("PROMISES.md", place) if name == "fifth" else ("readme.txt",):
                write(home / name / one, "# Promises\n")
            commit(home / name)
            write(home / name / "PROMISES.md", "# Promises\n")
            if words not in refused(script.main, ["repo", str(home / name)]) or "adopt-core" in git(home / name, "branch"):
                return f"a repo adopts core although its list of promises could get lost: {words}"
    return None


def first_run(home, repo):
    """The first run of a repo that was empty: its tests, a folder called pages, its planted faults, its open issues on the page, and the merge."""
    shared = home / "core-shipped"
    script = runner(shared)
    folder = script.main(["open", "first", "The first", str(repo)]) or home / "empty-2"
    report = next((folder / "runs").glob("*first.md"))
    write(folder / "pages" / "home.txt", "hello\n")
    write(folder / "check.py", "import sys\nsys.exit('hello' not in open('pages/home.txt').read())\n")
    with (folder / "CLAUDE.md").open("a", encoding="utf-8", newline="\n") as out:
        out.write("\n<!-- gstack:verify: python check.py -->\n")
    raw = [{"number": 7, "title": "No end", "user": {"login": "owner"}, "labels": [{"name": "fault"}, {"name": "planned"}], "body": "**A fault.**\n\nThe page has no end.\n\n**The promise it belongs to** (The page, 1)"}]
    breaker, asked = load(shared / "breaks.py"), []
    findings = lambda *_words: setattr(script, "HOME", None) or script
    script.gh, script.repo = lambda path, *_more: asked.append(path) or raw, lambda: "owner/empty" if script.HOME == repo else "owner/core"
    breaker.load = findings
    page, real = load(shared / "page.py"), load(shared / "page.py").script
    page.script = lambda name: breaker if name == "breaks" else real(name)
    if "no TESTED.md" not in refused(page.main, ["message", str(report)]):
        return "in a repo without a table of what is tested the lines for step 6 get no plain word"
    if "faults.json" not in refused(breaker.main, str(folder)):
        return "a repo without a list of faults gets no plain word"
    write(folder / "tests" / "faults.json", json.dumps([{"what": "no greeting", "where": "The page, 1", "file": "pages/home.txt", "old": "hello", "new": "bye"}]))
    os.utime(report, (1, 1))
    looks, breaker.EVERY, script.is_full = [], 999, lambda: looks.append(1) or len(looks) == 2  # the computer is full only when the planted fault is tried
    reason = refused(breaker.main, str(folder))
    if reason:
        return f"a repo with a folder called pages cannot plant its faults: {reason[:100]}"
    table = (folder / "TESTED.md").read_text(encoding="utf-8") if (folder / "TESTED.md").exists() else ""
    if "1 of 1" not in table or "no greeting" not in table or "The page has no end" not in table or "repos/owner/core" in str(asked):
        return "the planted faults and the open issues of another repo are not written in that repo"
    kept = script.numbers_of(report)
    if kept.get("Planted faults") != 1 or "Time for all checks" not in kept or "Promises" in kept or [*home.glob("core*/runs/*.numbers.json")]:
        return f"the numbers of the tests of another repo are not kept next to the report of its run, or are kept in core: {kept}"
    if kept.get("full") != {"Time for all checks": False, "Time for all planted faults": True} or len(looks) != 3:  # before the pass, before the fault and after it
        return f"the times of another repo do not say when the computer was full: {kept.get('full')}"
    if report.stat().st_mtime < 1000:
        return "a run in another repo looks as if it stands still while its faults are planted"
    raw[0]["body"] = raw[0]["body"].replace("has no end", "has no start")  # what is open now, not what was open then
    told = told_by(page.main, [str(report)])
    html = (home / "core" / "pages" / "live.html").read_text(encoding="utf-8")
    if "The page has no start" not in html or "1 planned" not in html or "no greeting" not in html:
        return "the page does not show the tests and the open faults of another repo"
    if "1 <i>of 400 planted faults" not in html or "not counted in another repo" not in html or "First, this run" not in html:
        return "the page does not show the numbers of the tests of another repo, or does not say which one is not counted there"
    write(report, named_report("first", "Step 6. Real run"))
    asked.clear()
    told = told_by(page.main, ["message", str(report)])
    if "[1 planned](https://github.com/owner/empty/issues" not in told or "Warnings passed" not in told or "repos/owner/core" in str(asked):
        return "the lines for step 6 of a run in another repo do not hold the open issues of that repo"
    write(report, done_report("# Run report: Findings become runs", "# Run report: The first"))
    if "merged" not in merge(shared, folder) or git(folder, "rev-parse", "origin/main^{tree}") != git(folder, "rev-parse", "HEAD^{tree}"):
        return "the first run of a repo that was empty is not merged"
    if git(repo, "rev-parse", "HEAD") != git(repo, "rev-parse", "origin/main") or not (repo / "check.py").exists():
        return "after a merge the first folder of the repo is not at the new main"
    write(repo / "check.py", "somebody's work\n")
    write(folder / "more.txt", "more\n")
    if "behind" not in merge(shared, folder) or (repo / "check.py").read_text(encoding="utf-8") != "somebody's work\n":
        return "a first folder that somebody works in is changed by a merge, or nobody is told that it is behind"
    return None


@apart
def a_drive(_text):
    """Test cases 1 and 2: the same refusals in every repo, and one limit over all of them. Then the parts of the loop that work on the repo of a run."""
    with world() as home:
        core, repo, shared = home / "core", home / "newsletter", home / "core-shipped"
        adoption(core).main(["repo", str(repo)])
        adoption(core).main(["repo", str(home / "trading")])
        script = runner(shared)
        if "his yes" not in refused(script.main, ["open", "letter", "The letter", str(repo)]):
            return "a run opens in another repo before its lines are on main"
        for name in ("newsletter", "trading"):
            git(home / name, "push", "-q", "origin", "adopt-core:main")
        if "core-shipped" not in refused(runner(core).main, ["open", "letter", "The letter", str(repo)]):
            return "a run opens in another repo with the core that is being built"
        reason = refused(script.main, ["open", "letter", "The letter", str(repo)])
        reports = list(home.glob("newsletter*/runs/*letter.md"))
        if reason or len(reports) != 1:
            return f"no run can be opened in another repo: {reason.strip()[:80]}"
        report, folder, move = reports[0], reports[0].parent.parent, lambda step: refused(script.main, ["step", step, str(reports[0])])
        if [name for name in ("run.py", "PRINCIPLES.md", "loop", "runs/TEMPLATE.md") if (folder / name).exists()] or [path.name for path in (folder / "human-doc").rglob("*")] != ["promises.md"]:
            return "a run in another repo makes a copy of the loop there"
        if "yes" not in move("4") or move("2") or "yes" not in move("5") or move("3") or "yes" not in move("4"):
            return "a run in another repo builds before Charlie's yes"
        text = report.read_text(encoding="utf-8").replace("<Charlie's yes and his edits, with his words in quotes: \"...\">", 'Charlie said "yes, build it".')
        write(report, text)
        if "old test case" not in move("4"):
            return "a run in another repo builds before the report says which old test cases go"
        text = text.replace("## Test cases that go or change\n", "## Test cases that go or change\n\nNo old test case goes or changes.\n", 1)
        write(report, text)
        if "idea" not in move("4"):
            return "a run in another repo builds before the report says where each idea goes"
        text = sorted_out(text)
        write(report, text)
        if move("4") or move("2") or "yes" not in move("4"):
            return "after Charlie's yes a run in another repo does not go on, or new promises are built on an old yes"
        skilled = re.sub(r"(?ms)(^## Step 2\. .*?\n- \*\*In short:\*\* )[^\n]*", r"\1Pass 1: once | Pass 2: what-was-done\n- **Skills:** -", report.read_text(encoding="utf-8"))  # the same rules on the skills of a step as in core
        skilled = re.sub(r"(?m)^- \*\*Needs Charlie:\*\* .*$", "- **Needs Charlie:** his yes", skilled)
        write(report, skilled)
        if "write-spec" not in move("3"):
            return "a run in another repo leaves a step before its report says what the skills found"
        write(report, skilled.replace("- **Skills:** -", "- **Skills:** Pass 1: old | Pass 2: write-spec: found-spec; synthesize-research: not run, there were no notes"))
        with contextlib.redirect_stdout(io.StringIO()) as out:
            script.main(["step", "3", str(report)])
        if "in newsletter" not in out.getvalue() or "write-spec: found-spec" not in out.getvalue():
            return "the words for the chat do not say in which repo the run is, or what a skill found there"
        script.main(["open", "own", "Core's own"]) if refused(script.main, ["open", "own", "Core's own"]) else None
        for more in ([str(home / "trading")], []):
            if "limit" not in refused(script.main, ["open", "third", "A third", *more]):
                return "with as many runs open as the limit allows, one more is opened in another repo or in core"
    return None


def a_work(_text):
    """More of test case 1: findings, planted faults, the merge and an abort, each in the repo of the run. Its result counts for a_drive."""
    with world() as home:
        adoption(home / "core").main(["repo", str(home / "newsletter")])
        git(home / "newsletter", "push", "-q", "origin", "adopt-core:main")
        script = runner(home / "core-shipped")
        folder = script.main(["open", "letter", "The letter", str(home / "newsletter")]) or home / "newsletter-2"
        report = next((folder / "runs").glob("*letter.md"))
        return waiting(home, script, report) or working(home, script, report, folder)


def waiting(home, script, report):
    """A run in another repo waits for the code of another run of that repo."""
    script.main(["open", "greeting", "The greeting", str(home / "newsletter")])
    other = next(home.glob("newsletter-*/runs/*greeting.md"))
    if reason := refused(script.main, ["wait", other.stem, "how a letter begins", str(report)]):
        return f"a run in another repo cannot wait for a run of that repo: {reason[:80]}"
    page = load(home / "core" / "page.py")
    shown = lambda: told_by(page.main, [str(report)]) and (home / "core" / "pages" / "live.html").read_text(encoding="utf-8")
    if "It goes on when that code is settled" not in shown():
        return "the page does not say what a run in another repo waits for"
    log = script.log_of(other)
    write(log, log.read_text(encoding="utf-8").replace('"step": "1"', '"step": "5"'))
    commit(other.parent.parent)
    if "this run can go on" not in shown():
        return "the page does not say that a run in another repo can go on"
    if "is settled" not in refused(script.main, ["wait", other.stem, "how a letter ends", str(report)]):
        return "a run in another repo waits for code of that repo that is settled"
    now, folder = datetime.now().astimezone(), report.parent.parent
    log = [{"at": (now - timedelta(hours=1)).isoformat(), "step": "1", "turn": "Claude", "steps": 9}]
    for path in (path for path in folder.rglob("*") if path.is_file()):
        os.utime(path, (1, 1))
    if len(script.looked(report, log, now)) != 2:
        return "a run in another repo in which nothing changed for an hour does not stand still"
    write(folder / "pages" / "home.txt", "hello\n")  # the product of this repo lives in a folder with the name of core's own
    if len(script.looked(report, log, now)) != 1:
        return "work in a folder called pages of another repo counts as standing still"
    script.main(["stop", str(other)])
    script.main(["step", "1", str(report)])
    return None


def working(home, script, report, folder):
    shared, sent = home / "core-shipped", []
    git(folder, "remote", "set-url", "origin", "https://github.com/owner/newsletter.git")
    script.gh = lambda path, data=None, method="POST": sent.append(path) or ({"number": 7} if data else [])
    write(home / "words.md", "The letter has no end.\n\nWhy no test case caught it: no letter was read to its end.\n")
    script.main(["find", "fault", "The letter, 1", "Claude in the run The letter", "No end", str(home / "words.md"), str(folder)])
    script.main(["next", str(folder)])
    if not sent or [path for path in sent if not path.startswith("repos/owner/newsletter/issues")]:
        return "a finding about another repo is not an issue of that repo"
    git(folder, "remote", "set-url", "origin", "../github-newsletter")
    faults = [{"what": "no greeting", "file": "letter.txt", "old": "hello", "new": "bye"}, {"what": "a longer greeting", "file": "letter.txt", "old": "hello", "new": "hello all"}]
    write(folder / "tests" / "faults.json", json.dumps(faults[:1]))
    breaker = load(shared / "breaks.py")
    waited, script.room = [], lambda *words: waited.append(words)
    breaker.load, script.gh, script.repo = lambda _name: script, lambda *_words: [], lambda: "owner/newsletter"
    if refused(breaker.main, str(folder)):
        return "a planted fault that the tests of another repo catch is not counted as caught"
    if waited != [("the planted faults", report)]:
        return "the planted faults of another repo do not wait for room on this computer"
    write(folder / "tests" / "faults.json", json.dumps(faults))
    if "a longer greeting" not in refused(breaker.main, str(folder)) or "bye" in (folder / "letter.txt").read_text(encoding="utf-8"):
        return "a planted fault that the tests of another repo miss is not named, or it stays in the repo"
    own = [("the check of its promise", "python -c \"open('letter.txt').read().index('hello')\""), ("a check that sees nothing", "python -c pass"), ("a check that is not there", "python no-such-check.py")]
    write(folder / "tests" / "faults.json", json.dumps([{**faults[0], "what": what, "where": f"The letter, {number}", "check": check} for number, (what, check) in enumerate(own, start=1)]))
    told, table = refused(breaker.main, str(folder)), (folder / "TESTED.md").read_text(encoding="utf-8")
    if "sees nothing" not in told or "is not there" not in told or "the check of its promise" in told:
        return f"a planted fault of another repo is tried with other checks than the one of its promise, or a check that does not run counts: {told[:150]}"
    if "letter, 2 catches no break" not in table.lower() or "letter, 1 catches no break" in table.lower():
        return "the table of another repo does not name the checks that catch no break, as work for Claude"
    def merges(wanted):
        told = merge(shared, folder)
        return (f"refused: {wanted}" in told if wanted else "refused" not in told) and (git(folder, "rev-parse", "origin/main^{tree}") == git(folder, "rev-parse", "HEAD^{tree}")) != bool(wanted)
    verdict = re.search(r"(?ms)^## Step 6\..*?(?=^## )", done_report("## Step 6.", "## Step 6.")).group(0)
    template = report.read_text(encoding="utf-8")
    for text in (template, done_report("Step 8. Clean-up", "Step 4. Build"), done_report("Step 8. Clean-up", "Step 8. Clean-up, aborted"), done_report(verdict, verdict.replace('"', "'")),
                 done_report("- **Files and lines:** ", "- **Files and lines:** <each file with its line count> ")):
        write(report, text)
        if not merges("the run is not finished"):
            return "a run in another repo is merged before its report is filled in, with Charlie's verdict in it"
    write(report, done_report("- **Skill questions:** None", "- **Skill questions:** None. The letter opens with an <h1> and a <b>."))
    write(folder / "letter.txt", "bye\n")
    if not merges("the test command fails"):
        return "a run in another repo is merged although the tests of that repo fail"
    write(folder / "letter.txt", "hello again\n")
    if not merges("") or git(folder, "tag"):
        return "a run in another repo whose tests pass is not merged, or gets a version of core"
    git(home / "newsletter", "merge", "-q", "--ff-only", "origin/main")  # the main of this repo is open in its own folder
    git(folder, "switch", "-q", "-c", "run/the-next-one")
    kept = json.loads((folder / "tests" / "faults.json").read_text(encoding="utf-8"))[:2]
    write(folder / "tests" / "faults.json", json.dumps([{**kept[0], "check": "python -c pass"}, kept[1]]))
    refused(breaker.main, str(folder))
    asks = (folder / "TESTED.md").read_text(encoding="utf-8").split("## Test cases that need Charlie's yes")[-1].split("\n## ")[0]
    if 'Weaker: the tests for "The letter, 1" (it no longer catches: the check of its promise)' not in asks or 'Taken out: the planted fault "a check that is not there"' not in asks:
        return f"a test case of another repo that went or got weaker does not ask for Charlie's yes: {asks.strip()[:150]}"
    return None


def a_safe(_text):
    """More of test cases 1 and 2: a private finding never goes to core, and one damaged folder stops nothing else. Its result counts for a_drive."""
    with world() as home:
        core, repo, shared = home / "core", home / "newsletter", home / "core-shipped"
        for name in ("newsletter", "trading"):
            adoption(core).main(["repo", str(home / name)])
            git(home / name, "push", "-q", "origin", "adopt-core:main")
        report = at_step(repo, "2026-01-02-letter", "4")
        write(home / "words.md", "The letter has no end.\n\nWhy no test case caught it: no letter was read to its end.\n")
        find = lambda core, finder, *more, text="No end": refused(core.main, ["find", "fault", "All", finder, text, str(home / "words.md"), *more])
        here, there, sent = runner(core), runner(shared), []
        for one in (here, there):
            one.gh, one.repo = lambda path, *_more: sent.append(path) or {"number": 7}, lambda: "owner/x"
        if "core-shipped" not in find(there, "Claude in a chat") or "core-shipped" not in refused(there.main, ["close", "7", "solved"]):
            return "a finding from core-shipped without the path of a repo goes to core's public issues"
        for finder, text in (("Checker in 2026-01-02-letter", "x"), ("Claude in the run 2026-01-02-Letter", "x"), ("Claude in letter", "x"), ("Claude in a chat", "seen in 2026-01-02-letter")):
            if "newsletter" not in find(here, finder, text=text) or "newsletter" not in find(there, finder, str(home / "trading"), text=text) or sent:
                return "a finding that names a run of one repo goes to another repo"
        for finder in ("Checker in 2026-01-02-lettre", "Claude in a chat"):
            if "no run" not in find(here, finder) or "no run" not in find(there, finder, str(repo)) or sent:
                return "a finding that names a run nobody knows is sent"
        write(core / "runs" / "2026-01-02-more.md", "# Run report: More of it\n")
        commit(core)
        git(core, "push", "-q", "origin", "main")
        if find(there, "Checker in 2026-01-02-letter", str(repo)) or find(here, "Claude in the run More of it, second reading") or len(sent) != 2:
            return "a finding is refused although it goes to the repo of its run"
        if os.name == "nt":
            (home / "trading").rename(home / "Trading")
            if adoption(core).damaged():
                return "a repo counts as damaged when only the capital letters of its folder changed"
        (home / "trading" / ".git" / "HEAD").rename(home / "trading" / ".git" / "HEAD-lost")
        for core_or_shared, words in ((shared, ["part", "1", "2", "a part", str(report)]), (core, ["open", "more", "More"])):
            one = runner(core_or_shared)
            told = told_by(lambda: (one.adoption().settle(), one.main(words)))
            if "refused" in told:
                return f"one damaged folder stops the work on every other repo: {told[:150]}"
        told = told_by(load(shared / "page.py").main, [str(report)]).lower()
        if "trading" not in told or "trading" not in (core / "pages" / "live.html").read_text(encoding="utf-8").split('class="versions"', 1)[-1][:900].lower():
            return "a damaged repo is not named on the page and in the message"
    return None


@apart
def a_page(_text):
    """Test cases 3 and 4: the runs of every repo on one page, each with the name of its repo, and one link."""
    with world() as home:
        core, repo = home / "core", home / "newsletter"
        adoption(core).main(["repo", str(repo)])
        own, other = at_step(core, "blue", "4"), at_step(repo, "red", "3", "Charlie")
        for script, report in ((core, own), (home / "core-shipped", other), (home / "core-shipped", own)):
            page = load(script / "page.py")
            built = page.write(report)
            if built != core / "pages" / "live.html" or (repo / "pages").exists():
                return "the page of a run in another repo is a second page"
            html = built.read_text(encoding="utf-8")
            for name, its in (("blue", "core"), ("red", "newsletter")):
                button = re.search(rf'<button[^>]*data-to="[^"]*{name}"[^>]*>(.*?)</button>', html)
                if not button or its not in button.group(1) or not re.search(rf'<(?:main|template)[^>]*data-run="[^"]*{name}"', html):
                    return f"the page does not show the run of {its} with the name of its repo"
            told = re.search(rf'<(?:main|template)[^>]*data-run="[^"]*red"[^>]*>(.*?)</(?:main|template)>', html, re.S).group(1)
            line = f"Run: {'Red in newsletter' if report == other else 'Blue'}. Now at step {3 if report == other else 4} of 9"
            said = told_by(page.main, [str(report)])
            if line not in said or line not in re.sub(r"<[^>]+>", "", html) or ("Red in newsletter" not in said and "red in newsletter" not in said):
                return "the lines for the chat do not name the repo of a run that is not core's"
            if "Run in newsletter" not in told or "red" not in re.search(r"<main[^>]*data-run=[^>]*>", html).group(0):
                return "the view of a run does not name its repo, or the page does not open on the run that waits, in whichever repo"
        if "claude.ai/" in git(repo, "show", "adopt-core:CLAUDE.md"):
            return "a repo that adopts core gets a link of its own"
    return None


@apart
def a_own(_text):
    """Test case 12: a copy of the loop in another repo is refused."""
    copies = {"tools/start.py": (ROOT / "run.py").read_text(encoding="utf-8").replace("Charlie", "The owner"), "rules.md": (ROOT / "PRINCIPLES.md").read_text(encoding="utf-8"),
              "tools/room.py": (ROOT / "machine.py").read_text(encoding="utf-8").replace("Charlie", "The owner")}
    with world() as home:
        script, repo = adoption(home / "core"), home / "newsletter"
        script.main(["repo", str(repo)])
        git(repo, "switch", "-q", "-c", "run/x", "adopt-core")
        write(repo / "runs" / "2026-01-02-x.md", (ROOT / "runs" / "TEMPLATE.md").read_text(encoding="utf-8").replace("<name of the run>", "X"))
        git(repo, "add", "-A")
        if refused(script.main, ["check", str(repo)]):
            return "a run report counts as a copy of the loop"
        for name, text in copies.items():
            write(repo / name, text)
        git(repo, "add", "-A")
        told = refused(script.main, ["check", str(repo)]).splitlines()
        if [name for name in copies if not [line for line in told if "copy of the loop" in line and f"in {name}," in line]] or len(told) != len(copies):
            return "a copy of the loop in another repo is not refused"
        commit(repo)
        if "copy of the loop" not in refused(script.main, ["check", str(repo)]):
            return "a copy of the loop that is in a commit already is not refused"
    return None


@apart
def a_version(_text):
    """Test cases 10 to 13: numbers and notes, waiting for builds, never the core that is being built, and all repos together."""
    if missing("CHANGELOG.md", "x"):
        return "core has no version: there is no CHANGELOG.md"
    head = re.search(r"(?m)^## (\d+\.\d+\.\d+)", (ROOT / "CHANGELOG.md").read_text(encoding="utf-8"))
    if not head:
        return "CHANGELOG.md names no version"
    for path in sorted((ROOT / "runs").glob("2*.md")):
        text = path.read_text(encoding="utf-8")
        if (path.stem == "2026-12-25-adopt-in-other-repos" or path.name[:10] > "2026-12-25") and not re.search(r"(?m)^- \*\*Made with:\*\* .*core.*gstack \d", text):
            return f"{path.name}: the report does not name the version of core and of gstack"
    with world() as home:
        core, repo, shared = home / "core", home / "newsletter", home / "core-shipped"
        script = adoption(core)
        for name in ("newsletter", "trading"):
            script.main(["repo", str(home / name)])
        lines = git(repo, "show", "adopt-core:CLAUDE.md")
        if "core-shipped" not in lines or str(home) in lines and home.is_relative_to(Path.home()):
            return "the lines in a repo do not lead to the shipped version, or hold a path with the name of the user"
        for number, note in (("1.0.0", "Again."), ("0.9.0", "Older."), ("1.1.0", "")):
            if "version" not in refused(script.due, lambda *words: {"diff": "run.py", "show": f"# Changelog\n\n## {number}\n\n{note}\n\n## 0.1.0\n\nOld.\n", "tag": "v1.0.0"}[words[0]]):
                return f"a changed loop ships without a new version number and a note: {number}"
        if "version" not in ship(core, ""):
            return "a changed loop ships without a new version number"
        used = lambda: git(shared, "describe", "--tags", "--exact-match")
        git(core, "tag", "v1.0.5")  # on a branch that is not merged
        script.settle()
        if used() != "v1.0.0" or "One more rule" in (shared / "PRINCIPLES.md").read_text(encoding="utf-8"):
            return "another repo uses a core that is still being built"
        at_step(repo, "red", "4")
        reason = ship(core, "1.1.0")
        if reason or git(core, "rev-parse", "v1.1.0") != git(core, "rev-parse", "origin/main") or "v1.1.0" not in git(core, "ls-remote", "--tags", "origin"):
            return f"a shipped loop gets no tag on main, here and on GitHub: {reason}"
        script.settle()
        waiting = " ".join(script.notes())
        if used() != "v1.0.0":
            return "a new version does not wait while something is being built in another repo"
        if [word for word in ("1.0.0", "1.1.0", "newsletter", "red") if word not in waiting]:
            return "the page is not told which version all repos use, and which one waits for which run"
        page = load(core / "page.py")
        own = at_step(core, "blue", "4")
        if "1.1.0 waits for the run red in newsletter" not in page.write(own).read_text(encoding="utf-8"):
            return "the page does not show the version that waits, with the run it waits for"
        at_step(repo, "red", "3", "Charlie")
        head = home / "trading" / ".git" / "HEAD"
        head.rename(head.with_name("HEAD-lost"))
        script.settle()
        if used() != "v1.0.0" or "1.1.0 waits for trading, which git cannot read" not in " ".join(script.notes()):
            return "the version changes while git cannot read a repo that may be building, or the page does not name that repo"
        head.with_name("HEAD-lost").rename(head)
        kept = state(repo), state(home / "trading")
        subprocess.run([sys.executable, str(shared / "run.py"), "none"], capture_output=True)  # any command of the loop brings the repos along
        if used() != "v1.1.0" or "One more rule" not in (shared / "PRINCIPLES.md").read_text(encoding="utf-8"):
            return "a new version waits for a run that only waits for Charlie's yes, or no repo gets it"
        if (state(repo), state(home / "trading")) != kept:
            return "a file of another repo changes with a new version"
        known = script.folders(repo)
        script.adopted, script.folders = lambda: [repo], lambda _repo: known
        for step, held in (("4", True), ("9", True), ("finished", False), ("stopped", False), ("2", False), ("3 aborted", False), ("4 aborted", True)):
            at_step(repo, "red", step.split()[0], "Claude", *([{"step": "aborted", "turn": "Charlie"}] if " " in step else []))
            if bool(script.building()) != held:
                return f"a run at step {step} {'does not hold' if held else 'holds'} a new version back"
        if "red in newsletter, which was aborted" not in " ".join(script.building()):
            return "nobody is told that the run a new version waits for was aborted"
        write(shared / "PRINCIPLES.md", "changed by hand\n")
        if refused(script.settle) or "by hand" not in " ".join(script.notes()):
            return "a shipped version that was changed by hand stops the loop, or nobody is told"
        runner(core).main(["step", "2", str(own)])
        if "**Made with:** core 1.1.0, gstack 9999.0" not in own.read_text(encoding="utf-8"):
            return "a run report does not name the version of core and of gstack"
        def made(step, version):
            runner(core, version).main(["step", step, str(own)])
            return re.findall(r"(?m)^- \*\*Made with:\*\* (.*)$", own.read_text(encoding="utf-8"))
        own = at_step(core, "green", "3", "Charlie")
        write(own, sorted_out(own.read_text(encoding="utf-8")).replace('with his words in quotes: "..."', "").replace("## Step 3. Yes\n", '## Step 3. Yes\n\nCharlie: "yes"\n').replace("## Test cases that go or change\n", "## Test cases that go or change\n\nNo old test case goes or changes.\n", 1))
        made("3", "1.0")
        if made("4", "2.0") != ["core 1.1.0, gstack 2.0"] or made("4", "2.0") != ["core 1.1.0, gstack 2.0"] or made("5", "3.0") != ["core 1.1.0, gstack 2.0; from step 5: core 1.1.0, gstack 3.0"] or len(made("6", "3.0")[0].split(";")) != 2:
            return "the version a run was built with is written over by a later one"
    return None


@apart
def a_private(_text):
    """Test cases 13 to 16: nothing private goes to GitHub, and the number for it stands in the list of guardrails."""
    rules, line, script = (ROOT / "human-doc" / "3-guardrails.md").read_text(encoding="utf-8"), "| Private things going to GitHub | 0 things | Hard limit |", load(ROOT / "run.py")
    if rules.count(line) != 2 or not rails_reason(rules.replace(line, line.replace("0", "1"), 1), script.COUNTED):
        return "the list of guardrails has no line that lets 0 private things go to GitHub, or its number can change without Charlie's words"
    for name, words in (("CLAUDE.md", "right before every push"), ("PRINCIPLES.md", "Right before every push")):
        if not re.search(rf"{words}[^\n]*`python {SCRIPT} check", (ROOT / name).read_text(encoding="utf-8")):
            return f"{name} does not name the command that must find nothing private before a push"
    key, long = f"ghp_{FAKE}", FAKE[:18]
    bad = {"a key": {"a.txt": f"use {key} here\n", "b.pem": "-----BEGIN RSA " + "PRIVATE KEY-----\n", "c.py": f'api_key = "{long}"\n', ".env": f"MAIL_TOKEN={'FAKE' * 5}\n",
                     "sendgrid.txt": f"SG.{FAKE[:22]}.{FAKE}\n", "mailchimp.txt": "fa4e" * 8 + "-us21\n", "resend.txt": f"re_{FAKE[:8]}_{FAKE[:24]}\n", "stripe.txt": f"use sk_live_{FAKE[:24]}\n",
                     "slack.txt": f"https://hooks.slack.com/services/T{FAKE[:8]}/B{FAKE[:8]}/{FAKE[:24]}\n", "smtp.txt": f"smtp://owner:{long}@mail.example.com:587\n",
                     "head.py": f'send(headers={{"Authorization": "Bearer {long}"}})\n', "head.js": f'"Authorization": "Token {long}",\n', "set.py": f'os.environ["MAIL_API_KEY"] = "{long}"\n', "Dockerfile": f"ENV X_API_KEY {long}\n",
                     "set.sh": f"export X_API_KEY={long}\n", "indented.txt": f"    MAIL_TOKEN={long}\n", "settings.py": f'SECRET_KEY = "{long}"\n', "lower.ini": f"mail_password={long}\n", "app.yaml": f"mail:\n  api_token: {long}\n",
                     "gitlab.txt": f"use glpat-{long}ab\n", "npm.txt": f"//registry/:_authToken=npm_{FAKE}\n", "hf.txt": f"use hf_{FAKE}\n", "comment.env": f"# MAIL_TOKEN={long}\n",
                     "short.env": "DB_PASSWORD=" + "hunter22x\n", "short.yaml": "password: " + "Summer2026\n", "quoted.toml": "password = " + '"correcthorsebattery"\n',
                     "mark.env": b"\xef\xbb\xbf" + f"MAIL_TOKEN={long}\r\n".encode(), "wide.txt": f"MAIL_TOKEN={long}\r\n".encode("utf-16"), "hidden.dat": f"{key}\n", "plus.txt": f"++ {key}\n", "raw.bin": b"\0\1name\0" + key.encode(),
                     "groups.env": "API_KEY=" + "abcd-1234-efgh-5678\n", "groups.toml": "api_key = " + '"abcd-1234-efgh-5678"\n', "year.env": "MAIL_PASSWORD=" + "Winter-2026-Berlin\n",
                     "comma.txt": "PASSWORD: " + "Summer2026,\n", "slashes.txt": "// password: " + "Summer2026\n", "pwd.yaml": "pwd: " + "Summer2026\n", "old.env": f"NAME=x\rMAIL_TOKEN={long}\rLAST=y\r"},
           "e-mail address": {"d.txt": f"write to {OWNER.upper()}\n"}}
    with world() as home:
        script, repo = adoption(home / "core"), home / "newsletter"
        git(repo, "config", "--add", "user.email", OWNER)
        if "e-mail address" not in refused(script.main, ["repo", str(repo)]) or git(repo, "branch", "--format=%(refname:short)") != "main":
            return "a repo adopts core with a commit that carries Charlie's own e-mail address"
        git(repo, "config", "user.email", "1+owner@users.noreply.github.com")
        write(home / "gitconfig", f"[user]\n\temail = {OWNER}\n[core]\n\tautocrlf = false\n")
        os.environ["GIT_CONFIG_GLOBAL"] = str(home / "gitconfig")
        script.main(["repo", str(repo)])
        git(repo, "config", "user.email", OWNER)
        if "e-mail address" not in refused(script.main, ["merge", str(repo), "yes"]):
            return "the lines get to main in a merge that carries Charlie's own e-mail address"
        git(repo, "config", "user.email", "1+owner@users.noreply.github.com")
        git(repo, "switch", "-q", "-c", "run/x", "adopt-core")
        write(repo / "rules.yaml", 'password: at-least-12-characters\nmail_password: at-least-12-characters,\n"version_token": "release-2026-12-25",\ndb_password: "${DB_PASSWORD_2026}"\npassword: "/run/secrets/db_password"\n')
        write(repo / "spin.css", ".sk-fading-circle-container-large {}\n")
        (repo / "picture.png").write_bytes(b"\x89PNG\r\n\x1a\n" + random.Random(1).randbytes(300_000))
        write(repo / "fine.py", 'token = get_token("v2_of_the_name_of_it")\nlock = "9f86d081884c7d659a2feaa0c55ad015a3bf4f1b"\nmail = "somebody@example.com"\n')
        write(repo / "reads.py", 'import os\nAPI_KEY=os.environ["X_API_KEY"]\ntoken = os.environ["X_API_KEY"]\nsend(\n    token=token_from_file_v2,\n    API_KEY=os.environ["X_API_KEY"])\nurl = f"smtp://{user}:{password}@mail"\n')
        write(repo / ".env.example", "X_API_KEY=\nMAIL_TOKEN=\nmail_password=\nSMTP_URL=\n")
        write(repo / "send.sh", 'export X_API_KEY="${X_API_KEY}"\nexport MAIL_TOKEN=$OTHER_MAIL_TOKEN\nAPI_KEY=os.environ["X_API_KEY"] python send.py\n')
        write(repo / "words.env", "KEYWORDS=economy,markets,tech\nCAMPAIGN=re_engagement_campaign_subject_line\nSMTP_PASSWORD=change-me-please\nMAIL_TOKEN_FILE=/run/secrets/mail\nSECRET_KEY_FILE=/run/secrets/key\n")
        write(repo / "head.py", 'send(headers={"Authorization": f"Bearer {token_from_file_v2}"})\n')
        write(repo / "work.yml", "with:\n  api_token: ${{ secrets.X_API_KEY }}\n  key: linux-pip-3-12-cache\n  max_tokens: 100000000000\n")
        git(repo, "add", "-A")
        told = refused(script.main, ["check", str(repo)])
        if told:
            return f"a commit with nothing private in it is refused: {told[:150]}"
        commit(repo)
        if refused(script.main, ["check", str(repo)]):
            return "a commit with a picture in it is refused once it is made"
        git(repo, "switch", "-q", "-c", "run/author", "adopt-core")
        git(repo, "-c", f"user.email={OWNER}", "commit", "-q", "--allow-empty", "-m", "by hand")
        if "e-mail address" not in refused(script.main, ["check", str(repo)]):
            return "a commit that carries Charlie's own e-mail address as its author is not refused"
        git(repo, "switch", "-q", "-c", "run/earlier", "adopt-core")
        for text in (f"use {key} here\n", "gone\n"):
            write(repo / "a.txt", text)
            commit(repo)
        if "a key" not in refused(script.main, ["check", str(repo)]):
            return "a key in an earlier commit of the branch is not seen"
        for line, let in (("- **No key:** `a.txt`.", False), ('- **No key:** `b.txt`. Charlie: "that is no key"', False), ('- **No key:** `a.txt`. Charlie: "that is no key"', True)):
            write(repo / "runs" / "earlier.md", f"# Run report: Earlier\n\n{line}\n")
            if bool(refused(script.main, ["check", str(repo)])) == let:
                return "what only looks like a key has no way out, or gets out without Charlie's words or for another file"
        write(repo / "a.txt", f"write to {OWNER}\n")
        git(repo, "add", "a.txt")
        if "e-mail address" not in refused(script.main, ["check", str(repo)]):
            return "a file that holds no key may hold the owner's own e-mail address"
        git(repo, "commit", "-q", "-m", "gone", "a.txt")
        git(repo, "switch", "-q", "-c", "run/staged", "adopt-core")
        write(repo / ".gitattributes", "*.dat -diff\n")
        for name, text in [one for files in bad.values() for one in files.items()]:
            (repo / name).write_bytes(text if isinstance(text, bytes) else text.encode())
        git(repo, "add", "-f", ".")
        for moment in ("before", "after"):
            told = [line for line in refused(script.main, ["check", str(repo)]).splitlines() if "**No key:**" not in line]
            for what, name in [(what, name) for what, files in bad.items() for name in files]:
                if not [line for line in told if what in line and f"in {name}," in line]:
                    return f"{what} in {name} is not refused {moment} the commit"
            if len(told) != sum(map(len, bad.values())) or key in str(told) or OWNER in str(told).lower():
                return "a file with nothing private in it is refused, or the private words are printed"
            git(repo, "commit", "-q", "--allow-empty", "-m", "work")
        git(repo, "switch", "-q", "-c", "run/names", "adopt-core")
        for name, text in ((f"{key}.txt", f"{key}\n"), (f"{OWNER}.txt", "")):
            write(repo / name, text)
        git(repo, "add", "-A")
        told = refused(script.main, ["check", str(repo)])
        if "something like a key in a file name" not in told or "e-mail address in a file name" not in told or key in told or OWNER in told:
            return "something private in the name of a file is not seen, or the name is printed"
        return ways_out(home, key)


def ways_out(home, key):
    """Every way to GitHub that a script of core controls. With a key in it each is closed and names the place; with nothing private each is open."""
    core, sent = home / "core", []
    script, merger, page = runner(core), load(core / "test.py"), load(core / "page.py")
    script.gh, script.repo, merger.ROOT = lambda path, *_more: sent.append(path) or {"number": 7}, lambda: "owner/core", core
    git(core, "config", "user.email", "1+owner@users.noreply.github.com")
    report = at_step(core, "2026-01-02-blue", "9")
    for title, words, what, where in ((f"The key {key}", "It has no end.", "something like a key", "the title"), ("No end", f"The key is {key} here.", "something like a key", "the words"),
                                      ("No end", f"Write to {OWNER}.", "the owner's own e-mail address", "the words"), ("No end", "It has no end.", "", "")):
        write(home / "words.md", f"{words}\n\nWhy no test case caught it: nobody looked there.\n")
        told = refused(script.main, ["find", "fault", "All", "Claude in blue", title, str(home / "words.md")])
        if f"{what} in {where} of the issue" not in told if what else told or len(sent) != 1:
            return f"a new issue with {what or 'nothing private'} in {where or 'it'} is {'not refused with its place' if what else 'refused'}"
        if what and (sent or key in told or OWNER in told):
            return "a new issue with something private in it is sent, or the private words are printed"
    write(core / "test.py", "print('every check passes')\n")
    commit(core)
    git(core, "switch", "-q", "-c", "other")
    write(core / "both.txt", "theirs\n")
    commit(core)
    git(core, "switch", "-q", "run/2026-01-02-blue")
    write(core / "both.txt", "ours\n")
    commit(core)
    told = refused(script.main, ["step", "9", str(report)])
    shown = lambda: (told_by(page.main, [str(report)]), (core / "pages" / "live.html").read_text(encoding="utf-8"))
    if told or 'data-share="0"><b>Private things' not in shown()[1]:
        return f"a run with nothing private in it does not go to step 9, or the page does not show the count: {told[:100]}"
    script.main(["step", "9", str(report)])
    commit(core)
    subprocess.run(["git", "-C", str(core), "merge", "-q", "other"], capture_output=True)  # both changed one file, so somebody writes how it goes on
    write(core / "both.txt", f"use {key} here\n")
    commit(core)
    before = report.read_text(encoding="utf-8")
    for step in ("9", "10", "finished"):
        told = refused(script.main, ["step", step, str(report)])
        if "something like a key in both.txt" not in told or key in told or report.read_text(encoding="utf-8") != before:
            return f"a run with a key in it goes to step {step}, or the message does not name the place"
    if [text for text in shown() if "something like a key in both.txt" not in text or key in text] or 'data-share="100"><b>Private things' not in shown()[1]:
        return "the page or the lines for the chat do not name the place of a key, or they show the key"
    script.main(["part", "1", "2", "the rest", str(report)])
    commit(core)
    git(core, "push", "-q", "origin", "HEAD")
    told = told_by(merger.merge)
    if "something like a key in both.txt" not in told or git(core, "ls-remote", "origin", "refs/heads/main").split()[0] == git(core, "rev-parse", "HEAD"):
        return "a run is merged with a key in it"
    rules, helper = (core / "human-doc" / "3-guardrails.md").read_text(encoding="utf-8"), adoption(core)
    write(core / "human-doc" / "3-guardrails.md", rules.replace("| 0 things |", "| 1 things |"))
    one = helper.problems(core)
    write(core / f"{key}.txt", f"{key}2\n")
    git(core, "add", "-A")
    if one or not helper.problems(core):
        return "how many private things may go out is not read from the list of guardrails"
    write(core / "human-doc" / "3-guardrails.md", rules)
    head = git(core, "rev-parse", "HEAD")
    git(core, "restore", "--staged", f"{key}.txt")
    told = told_by(script.main, ["ask", "Which one?", str(report)])
    if "not saved" not in told or git(core, "rev-parse", "HEAD") != head:
        return "the work of an aborted run is saved with a key in it"
    if key in told or [text for text in shown() if key in text] or key in report.read_text(encoding="utf-8"):
        return "after an abort the message, the report or the page shows a key that is the name of a file"
    return None


if __name__ == "__main__":
    ROOT = Path(sys.argv[2])
    if sys.argv[1] == "all":
        with world(first_world) as made:
            asked = {name: start(name, ROOT, made) for check in sys.argv[3:] or CHECKS for name in (check, *CHECKS[check])}
            told = {name: one.communicate() for name, one in asked.items()}
        told = {name: json.loads(out) if out else "the check crashed: " + (fault.strip().splitlines() or ["no word"])[-1] for name, (out, fault) in told.items()}
        print(json.dumps({check: next((told[name] for name in (check, *CHECKS[check]) if told[name]), None) for check in CHECKS if check in told}))
    else:
        name, MADE, sys.argv = sys.argv[1], sys.argv[3], ["test.py", str(ROOT)]
        tests = load(Path(__file__).resolve().parents[1] / "test.py")
        named_report, rails_reason, parts, tables = tests.named_report, tests.rails_reason, tests.parts, tests.tables
        print(json.dumps(globals()[name]("")))
