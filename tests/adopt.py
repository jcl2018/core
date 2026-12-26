"""The checks of the promises on other repos. `test.py` loads this file and runs one check for each promise.

Everything happens in a made-up world in a temp folder: a copy of core, a stand-in for GitHub, and two repos
that adopt it. Their owner, the versions of the tools and the keys are made up too.
"""
import contextlib
import functools
import importlib.util
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path

ROOT = named_report = MADE = None  # the folder under test, the made-up report of test.py, and the made-up world to copy
OWNER = "owner@example.invalid"
SCRIPT = "loop/scripts/adopt.py"
GOOD = {"gstack": "9999.0", "Claude Code": "9999.0", "Python": "9999.0", "GitHub's command line tool": "9999.0"}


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
    rails = (home / "core" / "GUARDRAILS.md").read_text(encoding="utf-8")
    write(home / "core" / "GUARDRAILS.md", re.sub(r"(?m)^(\| Runs open at once \| )\d+", r"\g<1>2", rails))  # a small limit keeps the check short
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


def adoption(core, **versions):
    """The script that adopts a repo, from a made-up core, with made-up versions of the tools."""
    script = load(core / SCRIPT)
    script.version_of = lambda tool: {**GOOD, **versions}[tool["Tool"]]
    return script


def runner(core, **versions):
    """run.py of a made-up core, with the same made-up tools."""
    script, helper = load(core / "run.py"), adoption(core, **versions)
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
    write(repo / "runs" / f"{name}.md", named_report(name, {"3": "Step 3. Yes", "5": "Step 5. Build"}.get(step, "Finished")))
    rows = [{"at": datetime.now().astimezone().isoformat(), "step": step, "turn": turn}, *more]
    write(repo / "runs" / f"{name}.times.jsonl", "".join(json.dumps(row) + "\n" for row in rows))
    return repo / "runs" / f"{name}.md"


def ship(core, number):
    """Change the loop of a made-up core on a branch, and merge it the way step 10 does."""
    git(core, "switch", "-q", "--no-track", "-c", f"run/change-{number or 'none'}", "origin/main")
    with (core / "PRINCIPLES.md").open("a", encoding="utf-8", newline="\n") as out:
        out.write("\nOne more rule.\n")
    if number:
        text = (core / "CHANGELOG.md").read_text(encoding="utf-8")
        write(core / "CHANGELOG.md", text.replace("# Changelog\n", f"# Changelog\n\n## {number}\n\nA change.\n", 1))
    commit(core)
    git(core, "push", "-q", "origin", "HEAD")
    merger = load(core / "test.py")
    merger.ROOT, merger.blocked = core, lambda _root: None
    return refused(merger.merge)


# ---- the checks, one for each promise -------------------------------------------

CHECKS = ["a_adopt", "a_drive", "a_work", "a_page", "a_own", "a_version", "a_tools"]


@functools.cache
def begin():
    """Git is slow, so the checks run next to each other, each in a process of its own, and next to the older checks."""
    return start("all", ROOT)


@functools.cache
def results():
    return json.loads(begin().communicate()[0])


def start(*words):
    return subprocess.Popen([sys.executable, __file__, *map(str, words)], stdout=subprocess.PIPE, stderr=subprocess.PIPE, encoding="utf-8", env={**os.environ, "PYTHONIOENCODING": "utf-8"})


def apart(check):
    return functools.wraps(check)(lambda text: check(text) if __name__ == "__main__" else results()[check.__name__])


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
        if git(repo, "diff", "--name-only", "main", "adopt-core") != "CLAUDE.md" or git(repo, "rev-parse", "adopt-core~1") != main:
            return "adopting does more than one commit on a branch of its own that changes CLAUDE.md"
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
        if git(empty, "ls-tree", "-r", "--name-only", "adopt-core") != "CLAUDE.md" or git(empty, "branch", "--format=%(refname:short)") != "adopt-core":
            return "an empty repo does not adopt core on a branch of its own"
        git(empty, "push", "-q", "origin", "adopt-core:main")  # Charlie said yes, and it is merged
        reason = refused(runner(home / "core-shipped").main, ["open", "first", "The first", str(empty)])
        if reason:
            return f"after his yes the first run of a repo does not open: {reason.strip()[:150]}"
        if len(list(home.glob("empty*/runs/*first.md"))) != 1:
            return "the first run of a repo has no report in that repo"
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
        if [name for name in ("run.py", "PRINCIPLES.md", "GUARDRAILS.md", "loop", "runs/TEMPLATE.md") if (folder / name).exists()]:
            return "a run in another repo makes a copy of the loop there"
        if "yes" not in move("4") or move("2") or "yes" not in move("5") or move("3") or "yes" not in move("4"):
            return "a run in another repo builds before Charlie's yes"
        text = report.read_text(encoding="utf-8").replace("<Charlie's yes and his edits, with his words in quotes: \"...\">", 'Charlie said "yes, build it".')
        write(report, text)
        if move("4") or move("2") or "yes" not in move("4"):
            return "after Charlie's yes a run in another repo does not go on, or new promises are built on an old yes"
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
        return working(home, script, next((folder / "runs").glob("*letter.md")), folder)


def working(home, script, report, folder):
    shared, sent = home / "core-shipped", []
    git(folder, "remote", "set-url", "origin", "https://github.com/owner/newsletter.git")
    script.gh = lambda path, data=None, method="POST": sent.append(path) or ({"number": 7} if data else [])
    write(home / "words.md", "The letter has no end.\n")
    script.main(["find", "fault", "The letter, 1", "Claude in a-run", "No end", str(home / "words.md"), str(folder)])
    script.main(["next", str(folder)])
    if not sent or [path for path in sent if not path.startswith("repos/owner/newsletter/issues")]:
        return "a finding about another repo is not an issue of that repo"
    git(folder, "remote", "set-url", "origin", "../github-newsletter")
    faults = [{"what": "no greeting", "file": "letter.txt", "old": "hello", "new": "bye"}, {"what": "a longer greeting", "file": "letter.txt", "old": "hello", "new": "hello all"}]
    write(folder / "tests" / "faults.json", json.dumps(faults[:1]))
    breaker = load(shared / "breaks.py")
    if refused(breaker.main, str(folder)):
        return "a planted fault that the tests of another repo catch is not counted as caught"
    write(folder / "tests" / "faults.json", json.dumps(faults))
    if "a longer greeting" not in refused(breaker.main, str(folder)) or "bye" in (folder / "letter.txt").read_text(encoding="utf-8"):
        return "a planted fault that the tests of another repo miss is not named, or it stays in the repo"
    def merge(wanted):
        commit(folder)
        git(folder, "merge", "-q", "origin/main")
        git(folder, "push", "-q", "origin", "HEAD")
        merger = load(shared / "test.py")
        merger.ROOT = folder
        told = refused(merger.merge)
        return (wanted in told if wanted else not told) and (git(folder, "rev-parse", "origin/main^{tree}") == git(folder, "rev-parse", "HEAD^{tree}")) != bool(wanted)
    write(folder / "letter.txt", "bye\n")
    if not merge("fails"):
        return "a run in another repo is merged although the tests of that repo fail"
    write(folder / "letter.txt", "hello again\n")
    if not merge("") or git(folder, "tag"):
        return "a run in another repo whose tests pass is not merged, or gets a version of core"
    write(folder / "key.txt", "ghp" + "_a1B2c3D4e5F6g7H8i9J0k1L2m3N4o5P6q7R8\n")
    if not merge("a key"):
        return "a run in another repo is merged with a key in it"
    write(folder / "new.txt", "ghp" + "_b1B2c3D4e5F6g7H8i9J0k1L2m3N4o5P6q7R8\n")
    head = git(folder, "rev-parse", "HEAD")
    if "not saved" not in refused(script.main, ["ask", "Which one?", str(report)]) or git(folder, "rev-parse", "HEAD") != head:
        return "an abort commits a key"
    return None


@apart
def a_page(_text):
    """Test cases 3 and 4: the runs of every repo on one page, each with the name of its repo, and one link."""
    with world() as home:
        core, repo = home / "core", home / "newsletter"
        adoption(core).main(["repo", str(repo)])
        own, other = at_step(core, "blue", "5"), at_step(repo, "red", "3", "Charlie")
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
            if "Run in newsletter" not in told or "red" not in re.search(r"<main[^>]*data-run=[^>]*>", html).group(0):
                return "the view of a run does not name its repo, or the page does not open on the run that waits, in whichever repo"
        if "claude.ai/" in git(repo, "show", "adopt-core:CLAUDE.md"):
            return "a repo that adopts core gets a link of its own"
    return None


@apart
def a_own(_text):
    """Test case 14: a key, the owner's own e-mail address and a copy of the loop are refused."""
    if missing(SCRIPT, "x"):
        return "nothing refuses a key, an e-mail address or a copy of the loop in a commit"
    key, long = "ghp" + "_a1B2c3D4e5F6g7H8i9J0k1L2m3N4o5P6q7R8", "a1b2c3d4e5f6g7h8"
    bad = {"a key": {"a.txt": f"use {key} here\n", "b.pem": "-----BEGIN RSA " + "PRIVATE KEY-----\n", "c.py": f'api_key = "{long}"\n', ".env": f"MAIL_TOKEN={long}\n"},
           "e-mail address": {"d.txt": f"write to {OWNER.upper()}\n"},
           "copy of the loop": {"tools/start.py": (ROOT / "run.py").read_text(encoding="utf-8").replace("Charlie", "The owner"), "rules.md": (ROOT / "PRINCIPLES.md").read_text(encoding="utf-8")}}
    with world() as home:
        script, repo = adoption(home / "core"), home / "newsletter"
        git(repo, "config", "--add", "user.email", OWNER)
        if "e-mail address" not in refused(script.main, ["repo", str(repo)]) or git(repo, "branch", "--format=%(refname:short)") != "main":
            return "a repo adopts core with a commit that carries Charlie's own e-mail address"
        git(repo, "config", "user.email", "1+owner@users.noreply.github.com")
        write(home / "gitconfig", f"[user]\n\temail = {OWNER}\n[core]\n\tautocrlf = false\n")
        os.environ["GIT_CONFIG_GLOBAL"] = str(home / "gitconfig")
        script.main(["repo", str(repo)])
        git(repo, "switch", "-q", "-c", "run/x", "adopt-core")
        write(repo / "runs" / "2026-12-26-x.md", (ROOT / "runs" / "TEMPLATE.md").read_text(encoding="utf-8").replace("<name of the run>", "X"))
        write(repo / "fine.py", 'token = get_token("v2_of_the_name_of_it")\nlock = "9f86d081884c7d659a2feaa0c55ad015a3bf4f1b"\nmail = "somebody@example.com"\n')
        git(repo, "add", "-A")
        told = refused(script.main, ["check", str(repo)])
        if told:
            return f"a commit with nothing private in it is refused: {told[:150]}"
        commit(repo)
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
        git(repo, "switch", "-q", "-c", "run/staged", "adopt-core")
        for name, text in [one for files in bad.values() for one in files.items()]:
            write(repo / name, text)
        git(repo, "add", "-f", ".")
        told = refused(script.main, ["check", str(repo)]).splitlines()
        for what, name in [(what, name) for what, files in bad.items() for name in files]:
            if not [line for line in told if what in line and f"in {name}," in line]:
                return f"{what} in {name} is not refused before the commit"
        if len(told) != 7 or key in str(told) or OWNER in str(told).lower():
            return "a file with nothing private in it is refused, or the private words are printed"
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
        at_step(repo, "red", "5")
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
        own = at_step(core, "blue", "5")
        if "1.1.0 waits for the run red in newsletter" not in page.write(own).read_text(encoding="utf-8"):
            return "the page does not show the version that waits, with the run it waits for"
        at_step(repo, "red", "3", "Charlie")
        kept = state(repo), state(home / "trading")
        subprocess.run([sys.executable, str(shared / "run.py"), "none"], capture_output=True)  # any command of the loop brings the repos along
        if used() != "v1.1.0" or "One more rule" not in (shared / "PRINCIPLES.md").read_text(encoding="utf-8"):
            return "a new version waits for a run that only waits for Charlie's yes, or no repo gets it"
        if (state(repo), state(home / "trading")) != kept:
            return "a file of another repo changes with a new version"
        known = script.folders(repo)
        script.adopted, script.folders = lambda: [repo], lambda _repo: known
        for step, held in (("4", True), ("10", True), ("finished", False), ("stopped", False), ("aborted", False), ("2", False)):
            at_step(repo, "red", step)
            if bool(script.building()) != held:
                return f"a run at step {step} {'does not hold' if held else 'holds'} a new version back"
        write(shared / "PRINCIPLES.md", "changed by hand\n")
        if refused(script.settle) or "by hand" not in " ".join(script.notes()):
            return "a shipped version that was changed by hand stops the loop, or nobody is told"
        runner(core).main(["step", "2", str(own)])
        if "**Made with:** core 1.1.0, gstack 9999.0" not in own.read_text(encoding="utf-8"):
            return "a run report does not name the version of core and of gstack"
    return None


@apart
def a_tools(_text):
    """Test cases 8 and 9: a missing or too old tool stops before anything is written, and a newer one does not."""
    if missing("loop/tools.md", "x"):
        return "core has no list of the tools it needs"
    real = load(ROOT / SCRIPT)
    listed = {tool["Tool"]: tool for tool in real.tools()}
    if set(listed) != set(GOOD):
        return f"the list of tools does not hold {', '.join(sorted(set(GOOD) ^ set(listed)))}"
    for name, tool in listed.items():
        if not all(tool.values()) or real.numbers(tool["Oldest that works"]) > real.numbers(tool["Tested with"]):
            return f"the list has an empty cell for {name}, or an oldest version above the tested one"
    if real.version_of({"Tool": "x", "Read with": "no-such-tool --version"}) or not real.version_of(listed["Python"]):
        return "the script does not see that a tool is missing, or does not read the version of one that is there"
    tested = {name: tool["Tested with"] for name, tool in listed.items()}
    with world() as home:
        core, repo = home / "core", home / "newsletter"
        before = state(repo), state(core)
        for name, tool in listed.items():
            for version, fix in (("", tool["When missing"]), ("0.0.1", tool["When too old"])):
                for call, words in ((adoption(core, **{**tested, name: version}).main, ["repo", str(repo)]), (runner(core, **{**tested, name: version}).main, ["open", "one", "One"])):
                    told = refused(call, words)
                    if name not in told or fix not in told or (home / "core-shipped").exists() or (home / "core-2").exists():
                        return f"{name} {version or 'missing'} does not stop '{words[0]}', or the command that fixes it is not named"
        if (state(repo), state(core)) != before:
            return "something is written before a missing or too old tool is named"
        script = adoption(core, **{**tested, "gstack": "9999.0"})
        script.main(["repo", str(repo)])
        page = load(core / "page.py")
        page.adoption = lambda: script
        html = page.write(at_step(core, "blue", "5")).read_text(encoding="utf-8")
        if git(repo, "branch", "--list", "adopt-core") == "" or "not tested with gstack 9999.0" not in html or "not tested with Python" in html:
            return "a newer gstack stops the work, or the page does not say that core was not tested with it"
    return None


if __name__ == "__main__":
    ROOT = Path(sys.argv[2])
    if sys.argv[1] == "all":
        with world(first_world) as made:
            asked = {name: start(name, ROOT, made) for name in CHECKS}
            told = {name: one.communicate() for name, one in asked.items()}
        told = {name: json.loads(out) if out else "the check crashed: " + (fault.strip().splitlines() or ["no word"])[-1] for name, (out, fault) in told.items()}
        print(json.dumps({**told, "a_drive": told["a_drive"] or told["a_work"]}))
    else:
        name, MADE, sys.argv = sys.argv[1], sys.argv[3], ["test.py", str(ROOT)]
        named_report = load(Path(__file__).resolve().parents[1] / "test.py").named_report
        print(json.dumps(globals()[name]("")))
