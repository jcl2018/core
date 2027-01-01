"""The checks on Charlie's control and on how the tests get better. `test.py` loads this file and runs one check for each promise.

The rules about a report stand here too, because a run of another repo is held to them before it is merged.
"""
import ast
import contextlib
import importlib.util
import inspect
import io
import json
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from types import SimpleNamespace
from xml.etree import ElementTree

# given by test.py: the folder under test, and what the other checks use
ROOT = load_script = read = section = tables = parts = field = at_step = reports = new_rules = sample_report = refused = load_page = adopted_list = flowchart = card = step_bodies = in_a_repo = a_repo = git_at = None

HUMAN = {"human-doc/1-your-control.md": "# The first principle: your control", "human-doc/2-the-loop.md": "# The second principle: the loop",
         "human-doc/3-guardrails.md": "# The third principle: the guardrails"}
FOR_CLAUDE = ["CLAUDE.md", "PRINCIPLES.md", "TESTS.md"]
LONGEST = 1000  # words in one file: about five minutes. The list of old changes at the end of the guardrails does not count
THIS_RUN = "2026-12-29-control-and-self-improvement"  # the rules hold for the report of this run and for every later one
RULES = ["You decide three things: what is promised, whether the result is right, and anything that can't be undone.", "A promise may stay broad. The test cases make it exact.",
         "Before a test case is taken out, merged or made weaker, Claude shows you", "It happens only after your yes.", "New and stricter test cases need no yes.", "What that is stands at the top of the guardrails.", "Only your yes changes a file in this folder."]
BETTER = ["Every mistake and every idea has to make the work better, but not every one needs a new promise.", "For a bug it also says what went wrong, and why no test case caught it.", "tells you in one line where it goes", "Claude adds the missing test cases, shows them failing, and builds: back to step 4.", "You see the old and the new words: back to step 2.",
          "Claude shows you one promise for both: back to step 2.", "Claude writes a new promise: back to step 2.", "it names the closest promise and asks you", "waits as an open issue", "A bug always gets a test case that fails before the fix."]
ASKS = ["money or keys", "a message to somebody else", "a deletion of something you may want back", "Claude asks first, every time."]
HOME = {"human-doc/1-your-control.md": (None, RULES), "human-doc/2-the-loop.md": ("Self-improvement", BETTER), "human-doc/3-guardrails.md": ("Always ask first", ASKS)}  # each rule has one place: its file, and there its part
PICTURE = "human-doc/loop.svg"  # what the loop looks like, with self-improvement in it
LINES = ["For a bug, Claude also says why no test case caught it.", "Only a part is missing: tests are added, back to 4", "Its words don\u2019t fit, or there is none: you see the words, back to 2", "Two say nearly the same: you see one for both, back to 2",
         "Not sure: Claude names the closest one and asks you.", "Not part of this run? It waits for a run of its own.", "No test case goes or gets weaker without your yes."]  # what the picture says about self-improvement
IMPROVE = "Self-improvement, at any time"
BOXES = [("claude", "Next run", "choose what to build"), ("you", "1 Goal", "say what you want"), ("claude", "2 Promises", "and old tests that go"), ("you", "3 Yes", "or no: back to 2"), ("claude", "4 Build", "tests fail, then pass"),
         ("claude", "5 Evidence", "a fresh reader checks"), ("you", "6 Real run", "right or not right"), ("you", "7 Correction", "what is wrong"), ("claude", "8 Clean-up", "what you approved"), ("claude", "9 Ship", "GitHub, then merge"),
         ("part", IMPROVE, " ".join(["a bug, a gap or your idea is compared with the promises", *LINES]))]
LABELS = {"the next run starts": "Next run", "a fault": IMPROVE, "right": "8", "not right": "7"}  # the words at an arrow, and where that arrow ends
WAYS = [("Next run", "1"), ("1", "2"), ("2", "3"), ("3", "4"), ("4", "5"), ("5", "6"), ("6", "7"), ("6", "8"), ("8", "9"), ("9", "Next run"), ("3", "2"), ("7", "4"), ("7", "2"), ("5", IMPROVE), ("7", IMPROVE), (IMPROVE, "4"), (IMPROVE, "2"), (IMPROVE, "Next run")]
LEAVES = {"4": LINES[1], "2": LINES[2], "Next run": LINES[5]}  # the line of self-improvement at which the arrow to that step leaves
ELSEWHERE = ["Charlie controls what is promised", "Claude decides what is promised", "Claude controls what is promised", "Charlie decides what is promised", "Charlie marks which promises", "Charlie is not asked about them", "Charlie is not asked;", "never ask Charlie about test cases", "He is not asked about test cases",
             "takes out a check that catches no break", "Only Charlie adds, changes or drops", "only Charlie can skip a step", "is skipped only on Charlie's word", "Nothing is pushed or merged before the verdict",
             "changes only after Charlie's yes", "Nothing is built before Charlie's yes"]  # his control in other words, or the rule from before
GOES = re.compile(r"(?i)(?<!not )(?<!never )\b(?:delet|drop|remov|weaken|merg|reword)\w*\b[^.\n]{0,40}\b(?:promises?|test cases?|(?:older )checks?)\b|\btakes? (?:a|one|an older) (?:promise|test case|check) out\b")  # words on something that is Charlie's
HIS = re.compile(r"\bCharlie|\byou(?:rs?)?\b")
BUGS = ["What went wrong", "Why no test case caught it", "What happens to the test cases", "Failed before the fix"]
GOING = ["Test case", "What it catches today", "Why it goes or changes", "What catches it afterwards", "Charlie"]
NEEDS_YES = "Test cases that need Charlie's yes"
YES = re.compile(r'Yes: ["\u201c](?!\W*(?:no|nope|not yet|not now|never|don.t|his words|their words)\W*["\u201d])[^"\u201c\u201d<>]*\w[^"\u201c\u201d<>]*["\u201d]', re.I)  # Claude writes down that it is a yes, and Charlie's words. What they mean is no question for a script; only a bare no is refused
LIST = "human-doc/promises.md"  # every repo has it, with all its promises
LISTED = ["Topic", "#", "When", "What must happen", "What must never happen"]
PROMISED = ["#", "When", "What must happen", "What must never happen", "Mark", "Old wording"]
NO_BUG = "No bug was found."
FAILED = re.compile(r'(?:Failed|Planted fault|New promise): ["\u201c][^"\u201d]*\w')  # what the new test case said before the fix, the planted fault that nothing caught, or the promise that something missing became
TIMES = {"once": 1, "twice": 2, **{f"{word} times": n for n, word in enumerate(("three", "four", "five", "six", "seven", "eight", "nine", "ten"), 3)}}

STAYS = "No old test case goes or changes."
SORT = "Where each idea goes"  # the part of a report, and its table: one row for each idea and each bug
SORT_HEAD = ["Idea or bug", "Closest promise", "Where it goes", "Charlie"]
KINDS = {"A part is missing": None, "The words don't fit": "Changed", "Two say the same": "Changed", "No promise": "New", "Not sure": None}  # and the mark that a promise of the run then has
GOES_TO = re.compile(rf"({'|'.join(KINDS)})(?:: promises? (\d+(?:(?:, | and )\d+)*))?")
CLOSEST = re.compile(r"None: \w.*|[^\W\d][^,|]*, \d+(?:(?:, | and )[^\W\d][^,|]*, \d+)*")


def nine(report):
    """Whether a report is one of today's loop. A run from before keeps its ten steps and the rules of its time."""
    return bool(re.search(r"(?m)^## Step 9\. Ship$", report))


def before_build_reason(report):
    """Why nothing may be built yet, as the script that moves a run says it: one answer at step 3 covers the promises and the old test cases."""
    return compares("run").unanswered(report) if nine(report) and 4 <= at_step(report) <= 11 else None


def failed_first_reason(report):
    """After the build: what the new test cases of each promise that is new, changed or got a missing part said before there was anything to pass them."""
    if not nine(report) or not 5 <= at_step(report) <= 11:
        return None
    said, bugs = field(section(report, "Step 4. Build"), "Failed first"), [row[0] for row in rows_of(report, "What went wrong", BUGS) if not row[3].startswith("New promise")]
    parts_missing = [(row[0], re.findall(r"\d+", row[2])) for row in rows_of(report, SORT, SORT_HEAD) if row[2].startswith("A part is missing") and row[0] not in bugs]  # a bug says it in its own table
    if unnamed := next((what for what, numbers in parts_missing if not numbers), None):
        return f"a part of an old promise was missing, and the report does not say which promise of the run that is: {unnamed[:60]}"
    for number in dict.fromkeys([number for number, mark in marks_of(report) if mark in ("New", "Changed")] + [number for _what, numbers in parts_missing for number in numbers]):
        if not re.search(rf'(?:^|; ){number}: ["\u201c][^"\u201d<>]*\w', said):
            return f"promise {number} was built, and the report does not say what its new test case said before the build"
    return None


def marks_of(report):
    """The number and the mark of each promise of the run."""
    return [(row[0], row[4]) for row in rows_of(report, "The promises of this run", PROMISED)]


def known_to(report, here, now, before):
    """The promises that the report of the run open in this folder can name: today's, and those from before it, because it may merge one away. Every other report keeps the names of its time."""
    return now | before if report == here else None


def sorted_reason(report, known=None):
    """From step 3 on: an idea or a bug that nobody compared with the promises there are, or a promise that is new, reworded or merged without one."""
    if not nine(report) or not 3 <= at_step(report) <= 11:
        return None
    rows, last = rows_of(report, SORT, SORT_HEAD), at_step(report) >= 4
    if not rows:
        return "the report does not say where each idea goes"
    named = {}
    for what, closest, where, charlie in rows:
        goes = GOES_TO.fullmatch(where.replace("\u2019", "'"))
        if not goes:
            return f"the report does not say in one of the known ways where this goes: {what[:60]}"
        if not CLOSEST.fullmatch(closest) or known and closest[:4] != "None" and any(one not in known for one in re.split(r"(?<=\d)(?:, | and )(?=[^\W\d])", closest)):
            return f"an idea names no closest promise, or one that is not there: {what[:60]}"
        if goes[1] == "Not sure" and last:
            return f"Claude was not sure where an idea goes, and it was built before Charlie said: {what[:60]}"
        if last and goes[1] != "A part is missing" and not YES.fullmatch(charlie):
            return f"a promise is new, reworded or merged without Charlie's own yes: {what[:60]}"
        for number in re.findall(r"\d+", goes[2] or ""):
            named.setdefault(number, set()).add(KINDS[goes[1]])
    for number, mark in marks_of(report):
        if mark in ("New", "Changed") and mark not in named.get(number, set()):
            return f"promise {number} of the run is {mark.lower()}, and no idea says why no old promise covers it"
    if lost := next((row[0] for row in rows_of(report, "What went wrong", BUGS) if row[0] not in [one[0] for one in rows]), None):
        return f"a bug has no line that says where it goes: {lost[:60]}"
    return None



def rows_of(report, title, head):
    """The filled rows of the table with this head in one part of a report."""
    found = next((rows for rows in tables(dict(parts(report)).get(title, "")) if rows[0] == head), [])
    return [row for row in found[1:] if len(row) == len(head) and not any(cell.startswith("<") for cell in row)]


def alone_in(text):
    """The first sentence on taking out, merging or weakening a promise or a test case that does not name Charlie."""
    return next((found[0] for part in re.split(r"[.\n]", text) if (found := GOES.search(part)) and not HIS.search(part)), None)


def bugs_reason(report):
    """A run that fixed a bug, found by Charlie or by Claude, and that does not say what went wrong, why no test case caught it and what now does. From step 6 on a run without one says that there was none."""
    rows = rows_of(report, "What went wrong", BUGS)
    if not rows and re.search(r"back to [45]", field((parts(report) or [("", "")])[0][1], "Ways back taken")):
        return "a bug was fixed, and the report does not say what went wrong and why no test case caught it"
    if not rows:
        told = at_step(report) < 6 or NO_BUG in dict(parts(report)).get("What went wrong", "")
        return None if told else f"the report does not say which bugs were fixed, or: {NO_BUG}"
    empty = next((name for row in rows for name, cell in zip(BUGS, row) if cell in ("", "-", "None", "Not yet")), None)
    if empty or any(not FAILED.match(row[3]) for row in rows):
        return f"a bug was fixed, and this is left open: {empty or BUGS[3]}"
    back = sum(TIMES.get(word) or int((re.match(r"\d+", word) or ["1"])[0]) for word in re.findall(r"back to [45] \(([^)]*)\)", field(parts(report)[0][1], "Ways back taken")))
    return f"the run went back {back} times for a fault, and the report tells about {len(rows)}" if len(rows) < back else None


def going_reason(report, table):
    """A test case that is gone, switched off or weaker, by the table of what is tested, and that Charlie has not said yes to in his words."""
    rows = rows_of(report, "Test cases that go or change", GOING)
    for name in re.findall(r"(?m)^- ((?:Taken out|Weaker|Merged|Unknown): .+)$", section(table, NEEDS_YES)):
        if name.startswith("Unknown"):
            return f"the test cases could not be compared with the last finished run: {name}"
        row = next((row for row in rows if name.replace("|", "/") in row[0]), None)  # the whole line, so that a yes to one change is no yes to another
        if row is None:
            return f"a test case is gone or weaker, and Charlie was not shown it: {name[:80]}"
        if any(cell in ("", "-") for cell in row[1:4]) or not YES.fullmatch(row[4]):
            return f"a test case is gone or weaker without Charlie's yes in his words: {name[:80]}"
    return None


def entry_of(said, name):
    """What the report says of one file of Charlie's: each has an entry of its own, which begins with its name and a colon and ends where the next one begins."""
    return re.split(r"`(?:\d-[\w-]+\.md|promises\.md|loop\.svg)`:", said.partition(f"`{name}`:")[2])[0]


def human_reason(report, changed):
    """A file in the folder of Charlie's that is new, changed or gone, and that the report does not name; after the verdict it needs his yes to the text too."""
    said = field((parts(report) or [("", "")])[0][1], "Changed in human-doc")
    left = [name for name in changed if name.split("/")[-1] not in said]
    if left:
        return f"a file of Charlie's changed, and the report does not name it: {left[0]}"
    for name in changed if at_step(report) >= 7 else []:
        own = entry_of(said, name.split("/")[-1])
        if not YES.search(own) or "No: " in own:
            return f"a file of Charlie's changed without his yes in his words: {name}"
    return None


def changed_here(home=None):
    """The files of Charlie's that differ from the last finished run, in core or in another repo. None outside a git repo, as in the copies that breaks.py makes."""
    home = Path(home or ROOT)
    def git(*words):
        return subprocess.run(["git", "-C", str(home), *words], capture_output=True, text=True, encoding="utf-8")
    if not (home / ".git").exists() or (base := git("merge-base", compares().last_main(home) or "HEAD", "HEAD")).returncode:
        return []
    told = git("diff", "--name-only", base.stdout.strip(), "--", "human-doc").stdout + git("ls-files", "--others", "--exclude-standard", "--", "human-doc").stdout
    return sorted(set(told.split("\n")) - {""})


NOTE = re.compile(r"(?ms)^<!--.*?-->")  # what nobody sees on the page; one inside a line is part of the words


def table_rows(text):
    """The rows of a table with the columns When, What must happen and What must never happen, in any text of another repo: the topic, if there is one, and the three cells. Nothing when there is no such table."""
    found = [rows for rows in tables(NOTE.sub("", text)) if set(LISTED[2:]) <= set(rows[0])]
    full = lambda rows, row: dict(zip(rows[0], [*row, *[""] * len(rows[0])]))  # a row with a cell too few or too many is a promise, too
    return [(cells.get("Topic", ""), tuple(cells[name] for name in LISTED[2:])) for rows in found for cells in (full(rows, row) for row in rows[1:])]


def list_reason(root, report):
    """Why the table of promises of another repo does not hold what Charlie approved: it is the list itself, so each difference from the last finished run has to stand in the report of this one."""
    def git(*words):
        return subprocess.run(["git", "-C", str(root), "-c", "core.quotePath=false", *words], capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
    look = lambda name: (Path(root) / name).read_text(encoding="utf-8", errors="replace")
    here = [name for name in git("ls-files", "-co", "--exclude-standard").splitlines() if (Path(root) / name).exists()]
    text = NOTE.sub("", look(LIST)) if (Path(root) / LIST).exists() else ""
    if [rows[0] for rows in tables(text)] != [LISTED]:
        return f"{LIST} holds no table with the columns {', '.join(LISTED)}, or more than that one table"
    if odd := next((row for row in tables(text)[0] if len(row) != len(LISTED)), None):
        return f"a row in {LIST} does not have its five cells: {' | '.join(odd)[:60]}"
    if LIST not in here:
        return f"{LIST} is not in git"
    second = [name for name in here if name != LIST and (name.lower() == "promises.md" or name.lower().startswith("human-doc/") or name.lower().endswith(".md") and not name.startswith("runs/") and table_rows(look(name)))]
    if second:
        return f"its promises stand in a second list, {second[0]}: keep only {LIST}, and nothing next to it"
    rows = table_rows(text)
    topics = [topic for n, (topic, _promise) in enumerate(rows) if n == 0 or rows[n - 1][0] != topic]
    if len(topics) != len(set(topics)):
        return f"{LIST} is not sorted by topic"
    now = [promise for _topic, promise in rows]
    if len(now) != len(set(now)):
        return f"a promise stands twice in {LIST}"
    shown = next((rows[1:] for rows in tables(dict(parts(report)).get("The promises of this run", "")) if rows[0] == PROMISED), [])
    run = [(tuple(row[1:4]), row[4], row[5]) for row in shown if len(row) == len(PROMISED)]
    if lost := next((promise for promise, mark, _old in run if mark != "Dropped" and promise not in now), None):
        return f"a promise of the run is missing in {LIST}: {lost[0][:60]}"
    main = compares().last_main(root) or "HEAD"
    top = next((name for name in git("ls-tree", "--name-only", main).splitlines() if name.lower() == "promises.md"), "")
    was = [git("show", f"{main}:{name}") for name in (LIST, top) if name]
    before = [promise for _topic, promise in next((rows for rows in map(table_rows, was) if rows), [])]
    plain = lambda words: " ".join(re.sub(r"[*_`|]", " ", words).split())
    pieces = [] if before else [plain(cell) for one in was for line in one.splitlines() if re.match(r"\s*(?:[-*+|]|\d+[.)])\s", line) for cell in re.sub(r"^\s*(?:[-*+]|\d+[.)])\s", "", line).split("|")]
    if lost := next((piece for piece in pieces if len(piece.split()) > 2 and piece not in plain(text + report)), None):
        return f"the old list on main is no such table, and a line of it stands neither in {LIST} nor under the old wording in the report: {lost[:60]}"
    if wrong := next((new for new, mark, _old in run if before and mark in ("Dropped", "Unchanged") and new not in before), None):
        return f"a promise is marked as dropped or unchanged, and the last finished run has none with these words: {wrong[0][:60]}"
    if (before or git("ls-tree", main, "--", LIST) or top) and (more := next((promise for promise in now if promise not in before and promise not in [one for one, _mark, _old in run]), None)):
        return f"a promise is new in {LIST}, and Charlie was not shown it: {more[0][:60]}"
    covers = lambda new, old, promise: all(cell in old or cell in new for cell in promise)
    for promise in before:
        ends = [new for new, mark, old in run if mark == "Dropped" and new == promise or mark == "Changed" and new != promise and covers(new, old, promise)]
        if promise not in now and not ends:
            return f"a promise is gone from {LIST}, and no line of the report drops it or shows its old words: {promise[0][:60]}"
        if promise in now and any(not any(one not in now and covers(new, old, one) for one in before) for new, mark, old in run if new in ends) and not any(new == promise and mark != "Dropped" for new, mark, _old in run):
            return f"a promise that was dropped or changed still stands in {LIST} with its old words: {promise[0][:60]}"
    return human_reason(report, changed_here(root))


def promises_in(source):
    """Every promise of core in the text of its test.py: the topic and the words."""
    groups = [item.elts for item in compares().listed(source, "GROUPS") if len(item.elts) == 2 and isinstance(item.elts[1], ast.List)]
    return [(title.value, row.elts[0].value) for title, rows in groups for row in rows.elts]


def promises_then():
    """The promises of core at the last finished run."""
    done = subprocess.run(["git", "-C", str(ROOT), "show", f"{compares().last_main(ROOT) or 'HEAD'}:test.py"], capture_output=True, text=True, encoding="utf-8")
    return promises_in(done.stdout)


def promises_now():
    return promises_in(read("test.py"))


def table_reason(report, then, now):
    """A promise of core that is new or has other words, and that the entry on the table of all promises does not name, such as: Your control, 2. A yes to one is no yes to another."""
    entry, counted = entry_of(field(report, "Changed in human-doc"), "promises.md"), {}
    for topic, promise in now:
        counted[topic] = counted.get(topic, 0) + 1
        if promise not in [one for _topic, one in then] and not re.search(rf"\b{re.escape(topic)}, {counted[topic]}\b", entry, re.I):
            return f"a promise is new or has other words, and Changed in human-doc does not name it under `promises.md`: {topic}, {counted[topic]}"
    return None


def report_here():
    """The report of the branch that is open in this folder, or nothing."""
    done = subprocess.run(["git", "-C", str(ROOT), "branch", "--show-current"], capture_output=True, text=True, encoding="utf-8") if (ROOT / ".git").exists() else None
    path = ROOT / "runs" / f"{done.stdout.strip().removeprefix('run/')}.md" if done and done.stdout.startswith("run/") else None
    return path.read_text(encoding="utf-8") if path and path.exists() else ""


def open_reason(branch):
    """Why a run of core is not ready to be merged. Only a branch with the report of a run, at the clean-up or later, is held to every rule."""
    report = ROOT / "runs" / f"{branch.removeprefix('run/')}.md"
    if not branch.startswith("run/") or not report.exists():
        return f"the branch {branch} has no report of a run, so nothing holds its test cases"
    text = report.read_text(encoding="utf-8")
    over = field(parts(text)[0][1], "Now at").endswith(("aborted", "stopped"))
    return None if 8 <= at_step(text) <= 11 and not over else "its report does not stand at step 8 or later"


def compares(name="breaks"):
    """A script of core, also when another repo is merged: the one that compares the test cases, or the one that moves a run."""
    spec = importlib.util.spec_from_file_location(name, Path(__file__).resolve().parents[1] / f"{name}.py")
    script = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(script)
    return script


def stale_reason(home):
    """A test case or a planted fault that changed after the last pass over the planted faults, so that nobody knows what it still catches."""
    table = Path(home) / "TESTED.md"
    told = table.read_text(encoding="utf-8") if table.exists() else ""
    sign = field(told, "Test files tried")
    script = compares()
    if told and script.signed(told) != told:
        return "TESTED.md was changed after the script wrote it: run python breaks.py"
    return None if sign == script.tests_now(home) else "the test cases changed after the planted faults were tried, or were never tried: run python breaks.py"


def words(name):
    return len(read(name).partition("\n## The changes")[0].split())


def ready_to_merge(told):
    """The report of a made-up run of another repo that stands at the clean-up with nothing left open."""
    ready = re.sub(r"<[^<>\n]+>", "made-up", told.replace("Step 6. Real run", "Step 8. Clean-up", 1))
    for step, said in (("3", '"yes, go"'), ("6", '"right"'), ("7", "There was no correction.")):
        ready = re.sub(rf"(?ms)(^## Step {step}\. .*?\n- \*\*What happened:\*\* )[^\n]*", lambda found: f"{found[1]}Charlie: {said}", ready)
    ready = re.sub(r"(?m)^- \*\*Gate:\*\* .*$", "- **Gate:** Would ship", ready)
    ready = with_table(ready, SORT, SORT_HEAD, 'made-up | made-up, 1 | The words don\'t fit: promise 1 | Yes: "yes"').replace("\n| made-up | made-up | made-up | made-up |\n", f"\n{BUG}", 1)
    ready = ready.replace("| made-up | made-up | made-up | made-up | made-up |\n", '| made-up | made-up | made-up | made-up | Yes: "yes" |\n', 1)
    ready = re.sub(r"(?m)^- \*\*Failed first:\*\* .*$", '- **Failed first:** 1: "made-up"', ready)
    ready = re.sub(r"(?m)^- \*\*Changed in human-doc:\*\* .*$", '- **Changed in human-doc:** `promises.md`: made-up. Yes: "yes"', ready)
    return re.sub(r"(?m)^- \*\*Page:\*\* .*$", "- **Page:** https://claude.ai/artifact/made-up", ready)


def in_another_repo(told, row, table):
    """A run of another repo is held to the same rules before its merge: its report is refused with a test case gone, or a bug fixed, that Charlie was not told about."""
    tester, ready = load_script("test.py"), ready_to_merge(told)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        report = Path(folder) / "runs" / "made-up.md"
        report.parent.mkdir()
        made_up_repo(folder, ("tests/faults.json", "[]"), ("tests/test_x.py", "def test_x(): pass\n"), (LIST, ONE_PROMISE))
        (Path(folder) / "TESTED.md").write_text(load_script("breaks.py").signed(f"- **Test files tried:** {load_script('breaks.py').tests_now(folder)}\n\n{table}"), encoding="utf-8")
        tester.git = lambda *_words, **_more: "run/made-up"
        said = []
        for text in (ready, ready.replace(row + "\n", "").replace("## Test cases that go or change\n", f"## Test cases that go or change\n\n{STAYS}\n", 1), re.sub(r"(?m)^- \*\*Ways back taken:\*\* .*$", "- **Ways back taken:** a promise was broken: back to 4 (once)", ready).replace(BUG, "", 1)):
            report.write_text(text, encoding="utf-8")
            said.append(tester.unfinished(folder) or "")
        report.write_text(ready, encoding="utf-8")
        (Path(folder) / "tests" / "faults.json").write_text('["a fault less"]', encoding="utf-8")
        said.append(tester.unfinished(folder) or "")
        (Path(folder) / "TESTED.md").unlink()
        said.append(tester.unfinished(folder) or "")
        for name in ("faults.json", "test_x.py"):  # no list of planted faults, and a test is deleted
            (Path(folder) / "tests" / name).unlink()
        said.append(tester.unfinished(folder) or "")
    if said[0]:
        return f"a run of another repo is refused although Charlie was told everything: {said[0]}"
    if 'the test "test_x"' not in said[5]:
        return f"a run of another repo without a list of planted faults can be merged with a test deleted: {said[5]}"
    if "python breaks.py" not in said[3] or "python breaks.py" not in said[4]:
        return f"a run of another repo can be merged although its test cases changed after they were tried, or were never tried: {said[3:]}"
    return None if "gone or weaker" in said[1] and "a bug was fixed" in said[2] else f"a run of another repo can be merged with a test case gone, or a bug fixed, that Charlie was not told about: {said}"


def made_up_repo(folder, *files):
    """A git repo with one commit on main and a branch of a run."""
    def git(*words):
        subprocess.run(["git", "-C", str(folder), "-c", "user.name=x", "-c", "user.email=x@example.invalid", "-c", "core.autocrlf=false", *words], capture_output=True, check=True)
    for name, text in files:
        (Path(folder) / name).parent.mkdir(parents=True, exist_ok=True)
        (Path(folder) / name).write_text(text, encoding="utf-8")
    git("init", "-q", "-b", "main")
    git("add", "-A")
    git("commit", "-q", "-m", "x")
    git("switch", "-q", "-c", "run/made-up")


def in_a_branch():
    """Whether the files of Charlie's that changed, and the report of the open run, are found in a real git repo."""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        rules = load_script("test.py").control
        rules.ROOT = Path(folder)
        made_up_repo(folder, ("human-doc/1-a.md", "one"), ("human-doc/2-b.md", "two"), ("runs/made-up.md", "the report of this run"))
        if rules.changed_here() or rules.report_here() != "the report of this run":
            return "the report of the open run is not found, or a file of Charlie's that did not change is said to have changed"
        (Path(folder) / "human-doc" / "1-a.md").write_text("another one", encoding="utf-8")
        (Path(folder) / "human-doc" / "3-c.md").write_text("three", encoding="utf-8")
        for words in ((), ("update-ref", "refs/remotes/origin/main", "main"), ("branch", "-m", "main", "other")):  # with a local main, with both, and with the one on GitHub only
            subprocess.run(["git", "-C", str(folder), *(words or ["status"])], capture_output=True, check=True)
            if rules.changed_here() != ["human-doc/1-a.md", "human-doc/3-c.md"]:
                return "a file of Charlie's that changed, or a new one, is not found"
    return None


def before_a_merge(told):
    """Whether a run of core itself can be merged before its report stands at the clean-up, or from a branch without a report, where no rule on test cases holds."""
    tester = load_script("test.py")
    if not hasattr(tester.control, "open_reason") or "open_reason(branch)" not in inspect.getsource(tester.merge):
        return "a run of core can be merged at any step, and from a branch where the rules on test cases do not hold"
    with tempfile.TemporaryDirectory() as folder:
        tester.control.ROOT = Path(folder)
        (Path(folder) / "runs").mkdir()
        for name, step in (("early", "Step 6. Real run"), ("ready", "Step 9. Ship")):
            (Path(folder) / "runs" / f"{name}.md").write_text(told.replace("- **Now at:** Step 6. Real run", f"- **Now at:** {step}"), encoding="utf-8")
        for name, step in (("aborted", "Step 8. Clean-up, aborted"), ("stopped", "Step 9. Ship, stopped")):
            (Path(folder) / "runs" / f"{name}.md").write_text(told.replace("- **Now at:** Step 6. Real run", f"- **Now at:** {step}"), encoding="utf-8")
        if [bool(tester.control.open_reason(name)) for name in ("run/early", "run/aborted", "run/stopped", "run/no-report", "another-name", "run/ready")] != [True] * 5 + [False]:
            return "a run of core is merged before its clean-up or without a report, or one that is ready is refused"
    return None


def after_an_edit():
    """Whether a test case that changes after the planted faults were tried is noticed."""
    rules, script = load_script("test.py").control, load_script("breaks.py")
    if not hasattr(rules, "stale_reason") or not hasattr(script, "tests_now"):
        return "nobody notices a test case that changes after the planted faults were tried"
    with tempfile.TemporaryDirectory() as folder:
        for name in ("test.py", "breaks.py", "tests/more.py", "page.py"):
            (Path(folder) / name).parent.mkdir(exist_ok=True)
            (Path(folder) / name).write_text("one\n", encoding="utf-8")
        (Path(folder) / "TESTED.md").write_text(script.signed(f"- **Test files tried:** {script.tests_now(folder)}\n"), encoding="utf-8")
        (Path(folder) / "page.py").write_text("two\n", encoding="utf-8")
        if rules.stale_reason(folder):
            return "a change outside of the tests asks for another pass of the planted faults"
        for name in ("test.py", "breaks.py", "tests/more.py"):
            (Path(folder) / name).write_text("two\n", encoding="utf-8")
            if not rules.stale_reason(folder):
                return f"a test case that changes after the planted faults were tried is not noticed: {name}"
            (Path(folder) / name).write_text("one\n", encoding="utf-8")
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:  # another repo keeps its tests where it wants
        made_up_repo(folder, ("CLAUDE.md", "<!-- gstack:verify: python check.py -->"), ("check.py", "one"), ("src/a.test.js", "one"), ("src/a.js", "one"), ("runs/x-tests.md", "one"), (".gitignore", "*.log\n"),
                     ("tests/faults.json", '[{"check": "node one-check.js \\"src/a.js\\""}]'), ("one-check.js", "one"))
        before = script.tests_now(folder)
        for name, counts in (("src/a.js", False), ("runs/x-tests.md", False), ("tests/out.log", False), ("TESTED.md", False), ("check.py", True), ("src/a.test.js", True), ("one-check.js", True)):
            old = (Path(folder) / name).read_text(encoding="utf-8") if (Path(folder) / name).exists() else ""
            (Path(folder) / name).write_text("two", encoding="utf-8")
            if (script.tests_now(folder) != before) != counts:
                return f"in another repo a changed test file is not noticed, or another file counts as one: {name}"
            (Path(folder) / name).write_text(old, encoding="utf-8")
    return None if "tests_now(ROOT)" in read("breaks.py") and "tests_now(home)" in read("breaks.py") else "the table does not keep which test files were tried"


def half_a_yes(rules):
    """Whether only an answer that Claude wrote down as a yes counts as one. What the words mean is Claude's to say; the script only wants the mark and the words."""
    for said in ('"yes"', 'Charlie: "yes"', 'No: "ok, dont do that"', 'Yes:', 'Yes: ""', 'Yes: "his words"', 'Yes: "not now"', 'Yes: "no"', 'Yes: "Nope."', 'Yes: "not yet"', 'Yes: "don\'t"', 'Yes: "yes" at first, then No: "leave it in"', "Yes: they agreed", 'Claude recommends Yes: "yes"'):
        if rules.YES.fullmatch(said):
            return f"an answer that is not written down as a yes counts as one: {said}"
    for said in ("yes", "ye s", "yes, no problem", "yes, it is not needed any more", "yes. can you also plan another run?", "remove all three", "looks good", "right, yes to all", "no problem, take it out", "No objection", "not needed any more, remove it", "never used it, remove it", "don't worry, take it out", "no, go ahead", "No. Remove it"):
        if not rules.YES.fullmatch(f'Yes: "{said}"'):
            return f"a yes of Charlie's is not taken as one: {said}"
    return None


def each_file(rules, full):
    """Whether a yes to one of Charlie's files also lets another one through."""
    two = ["human-doc/1-your-control.md", "human-doc/2-the-loop.md"]
    def said(words):
        return rules.human_reason(re.sub(r"(?m)^- \*\*Changed in human-doc:\*\* .*$", lambda _: f"- **Changed in human-doc:** {words}", full), two)
    for words in ('`1-your-control.md`: new. No: "leave it". `2-the-loop.md`: a step. Yes: "yes"', '`1-your-control.md`: not shown to Charlie yet. `2-the-loop.md`: a step. Yes: "yes"', '`2-the-loop.md`: a step. Yes: "yes". `1-your-control.md`: new', '`1-your-control.md` and `2-the-loop.md` are new. Yes: "yes to the second"',
                  '`1-your-control.md`: takes over a rule from `2-the-loop.md`. Yes: "yes". `2-the-loop.md`: a rule less. No: "leave it in"', '`1-your-control.md`: takes over a rule from `2-the-loop.md`. Yes: "yes". `2-the-loop.md`: a rule less. It waits for Charlie',
                  '`1-your-control.md`: waits for Charlie. `2-the-loop.md` (a step). Yes: "yes"'):
        if not said(words):
            return f"a yes to one of Charlie's files counts for another one: {words}"
    for words in ('`1-your-control.md`: new. Yes: "yes to both". `2-the-loop.md`: a step. Yes: "yes to both"', '`1-your-control.md`: takes over a rule from `2-the-loop.md`. Yes: "yes". `2-the-loop.md`: a rule less. Yes: "yes"'):
        if said(words):
            return f"a file with Charlie's yes is refused: {words}"
    two = ["human-doc/2-the-loop.md", PICTURE]
    for words in ('`2-the-loop.md`: a step. `loop.svg`: a step. Yes: "yes"', '`loop.svg`: a step. `2-the-loop.md`: a step. Yes: "yes"', '`2-the-loop.md`: a step. Yes: "yes"'):
        if not said(words):
            return f"a yes to the picture of the loop counts for its text, or the other way round: {words}"
    return "the picture of the loop is refused with Charlie's yes" if said('`2-the-loop.md`: a step. Yes: "yes". `loop.svg`: a step. Yes: "yes"') else None


def merged_cases(script):
    """Whether two test cases that become one, or one that is emptied while another takes over its planted faults, are listed."""
    one = OLD.replace("('promise-b', b)", "('promise-b', a)")
    moved = OLD_FAULTS.replace("('b', 'fault-three'", "('a', 'fault-three'")
    both = {"a": [*CAUGHT["a"], "fault-three"], "c": CAUGHT["c"]}
    if not any(line.startswith('Merged: "promise-b"') for line in script.lost_cases(OLD, one, OLD_FAULTS, moved, CAUGHT, both)):
        return "two test cases that were merged are not listed"
    if not any(line.startswith('Merged: "promise-b"') for line in script.lost_cases(OLD, OLD.replace("return 2", "return None"), OLD_FAULTS, moved, CAUGHT, {**both, "b": []})):
        return "a test case that was emptied is not listed when another one catches its planted faults"
    new = OLD.replace("def a(t):\n    return 1\n\ndef b(t):\n    return 2", "def ab(t):\n    return 1").replace("('promise-a', a), ('promise-b', b)", "('promise-a', ab), ('promise-b', ab)")
    found = script.lost_cases(OLD, new, OLD_FAULTS, OLD_FAULTS.replace("('a',", "('ab',").replace("('b',", "('ab',"), CAUGHT, {"ab": [*CAUGHT["a"], *CAUGHT["b"]], "c": CAUGHT["c"]})
    if [line[:18] for line in found] != ['Merged: "promise-a', 'Merged: "promise-b']:
        return f"two test cases that were merged into one with a new name are not listed: {found}"
    if script.lost_cases(OLD, OLD, OLD_FAULTS, OLD_FAULTS.replace("('a', 'fault-two'", "('b', 'fault-two'"), CAUGHT, {"a": ["fault-one"], "b": ["fault-three", "fault-two"], "c": CAUGHT["c"]}):
        return "a planted fault that another test case catches now counts as gone, although both test cases still catch something"
    names = [item.elts[1].value for item in script.listed(read("breaks.py"), "BREAKS") if len(item.elts) == 3 and isinstance(item.elts[1], ast.Constant)]
    twice = sorted({name for name in names if names.count(name) > 1})
    return f"two planted faults have the same name, so one can hide the other: {twice[0]}" if twice else None


def nothing_to_compare(script, told):
    """Whether a run can finish when the script has no older test cases to compare with."""
    rules = load_script("test.py").control
    if not hasattr(script, "uncompared"):
        return "a run can finish although the script had nothing to compare the test cases with"
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        made_up_repo(folder, ("test.py", "one"))
        def git(*words):
            subprocess.run(["git", "-C", str(folder), "-c", "user.name=x", "-c", "user.email=x@example.invalid", *words], capture_output=True, check=True)
        if script.uncompared(folder):
            return "a run that just began cannot compare its test cases"
        (Path(folder) / "test.py").write_text("two", encoding="utf-8")
        git("commit", "-q", "-a", "-m", "y")
        if script.uncompared(folder):
            return "a run with one commit cannot compare its test cases"
        git("branch", "-f", "main", "HEAD")
        git("commit", "-q", "--allow-empty", "-m", "z")
        git("branch", "-f", "main", "HEAD")
        git("reset", "-q", "--soft", "HEAD~1")
        if not script.uncompared(folder):
            return "a run that main already holds is compared with itself, and nobody says so"
        git("update-ref", "refs/remotes/origin/main", "main")
        if script.uncompared(folder):
            return "a run that begins behind the main on GitHub cannot compare its test cases"
        git("update-ref", "refs/remotes/origin/main", "HEAD~1")
        if script.uncompared(folder) or script.at_last_run("test.py", folder) != "one":
            return "a commit on the local main that GitHub does not have stops a run, or is taken as the last finished run"
        git("branch", "-m", "main", "other")
        if script.uncompared(folder) or script.at_last_run("test.py", folder) != "one":
            return "without a local main the run is not compared with the main on GitHub"
        git("update-ref", "-d", "refs/remotes/origin/main")
        if not script.uncompared(folder):
            return "without a local main nothing is compared, and nobody says so"
    if "uncompared(ROOT)" not in inspect.getsource(script.main) or "uncompared(home)" not in inspect.getsource(script.of_another_repo):
        return "the pass does not say that it had nothing to compare the test cases with"
    line = "Unknown: there is no local branch named main"  # also with a yes next to it
    return None if rules.going_reason(told.replace('Taken out: "promise-b"', line), f"## {NEEDS_YES}\n\n- {line}\n") else "a run can finish although the script had nothing to compare the test cases with"


def table_by_hand(rules, script):
    """Whether a line that is taken out of the table by hand is noticed."""
    if not hasattr(script, "signed"):
        return "a line can be taken out of the table of what is tested by hand"
    with tempfile.TemporaryDirectory() as folder:
        (Path(folder) / "test.py").write_text("one", encoding="utf-8")
        table = script.signed(f"- **Test files tried:** {script.tests_now(folder)}\n\n## {NEEDS_YES}\n\n- Taken out: \"promise-b\"\n")
        (Path(folder) / "TESTED.md").write_text(table, encoding="utf-8")
        if rules.stale_reason(folder):
            return "a table that nobody touched counts as changed by hand"
        (Path(folder) / "TESTED.md").write_text(table + "\n## Open issues\n\n- None\n", encoding="utf-8")
        if rules.stale_reason(folder):
            return "a table in which the page renewed the open issues counts as changed by hand"
        (Path(folder) / "TESTED.md").write_text(table.replace('- Taken out: "promise-b"', "- None"), encoding="utf-8")
        if not rules.stale_reason(folder):
            return "a line can be taken out of the table of what is tested by hand"
    return None if all("signed(" in inspect.getsource(writer) for writer in (script.main, script.of_another_repo)) else "the table is written without its sign"


def tests_elsewhere(script):
    """Whether a test that is deleted in another repo is found, also when no planted fault points to it."""
    if not hasattr(script, "lost_tests"):
        return "a test that is deleted in another repo is not found when no planted fault points to it"
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        made_up_repo(folder, ("tests/test_a.py", "def test_one():\n    pass\n\ndef test_two():\n    pass\n"), ("src/letter.spec.ts", "it('greets', () => {})\n"), ("spec/page_spec.rb", "it 'shows' do\nend\n"), ("tests/run.sh", "exit 0\n"), ("src/a.py", "def test_nothing(): pass\n"))
        here, before = Path(folder), script.tests_now(folder)
        if script.lost_tests(folder):
            return "tests of another repo that did not change count as gone"
        for name in ("src/letter.spec.ts", "spec/page_spec.rb"):
            old = (here / name).read_text(encoding="utf-8")
            (here / name).write_text(old + "\n", encoding="utf-8")
            if script.tests_now(folder) == before:
                return f"in another repo a changed test file is not noticed: {name}"
            (here / name).write_text(old, encoding="utf-8")
        (here / "tests" / "test_a.py").write_text("def test_one():\n    pass\n", encoding="utf-8")
        (here / "tests" / "test_b.py").write_text("def test_two():\n    pass\n", encoding="utf-8")
        if script.lost_tests(folder):
            return "a test that only moved to another file counts as gone"
        (here / "tests" / "test_b.py").write_text("def test_three():\n    pass\n", encoding="utf-8")
        for number, name in enumerate(("src/letter.spec.ts", "spec/page_spec.rb", "tests/run.sh")):
            (here / name).rename(here / f"old-{number}.txt")
        found = script.lost_tests(folder)
        for line in ('Taken out: the test "test_two"', 'Taken out: the test "greets"', 'Taken out: the test "shows"', "Taken out: the test file tests/run.sh"):
            if line not in found:
                return f"a test that is deleted in another repo is not found: {line}, only {found}"
    if reason := switched_off(script):
        return reason
    return None if "lost_tests(" in inspect.getsource(load_script("test.py").unfinished) else "a run of another repo is merged without a look at its deleted tests"


def switched_off(script):
    """Whether a test of another repo that is skipped, commented out or one of two with the same name is found, and whether nothing else counts as a test."""
    py, js, go = "def test_one():\n    assert 1\n\ndef test_two():\n    assert 2\n", "it('greets', () => {})\nit('waves', () => {})\n", "func TestOne(t *testing.T) {}\nfunc TestTwo(t *testing.T) {}\n"
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        made_up_repo(folder, ("tests/test_a.py", py), ("tests/test_b.py", "def test_one():\n    assert 3\n"), ("a.test.js", js), ("a_test.go", go), ("tests/t\u00e9st.sh", "exit 0\n"), ("data/latest.json", "1"))
        here = Path(folder)
        if script.lost_tests(folder):
            return f"tests of another repo that did not change count as gone: {script.lost_tests(folder)}"
        (here / "data" / "latest.json").rename(here / "data" / "new.json")
        if script.lost_tests(folder):
            return f"a file that is no test counts as one: {script.lost_tests(folder)}"
        (here / "tests" / "t\u00e9st.sh").rename(here / "data" / "moved.txt")
        if script.lost_tests(folder) != ["Taken out: the test file tests/t\u00e9st.sh"]:
            return f"a test file that is gone and has an accent in its name is not found: {script.lost_tests(folder)}"
        (here / "data" / "moved.txt").rename(here / "tests" / "t\u00e9st.sh")
        before = script.tests_now(folder)
        (here / "tests" / "t\u00e9st.sh").write_text("exit 1\n", encoding="utf-8")
        if script.tests_now(folder) == before:
            return "a test file with an accent in its name can change after the planted faults were tried"
        (here / "tests" / "t\u00e9st.sh").write_text("exit 0\n", encoding="utf-8")
        for above in ('@pytest.mark.parametrize("mode", ["keep", "skip"])', '@patch("app.skip_mail")'):
            (here / "tests" / "test_a.py").write_text(py.replace("def test_two", f"{above}\ndef test_two"), encoding="utf-8")
            if script.lost_tests(folder):
                return f"a test of another repo that still runs counts as switched off: {above}"
        for whole in ('pytestmark = pytest.mark.parametrize("mode", ["keep", "skip"])', "pytestmark = pytest.mark.slow  # do not skip", 'pytestmark = pytest.mark.skipif(sys.platform == "win32", reason="x")'):
            (here / "tests" / "test_a.py").write_text(f"{whole}\n{py}", encoding="utf-8")
            if script.lost_tests(folder):
                return f"the tests of a file that still runs count as switched off: {whole}"
            (here / "tests" / "test_a.py").write_text(f"{whole}\n{py}".replace("def test_two", "def helper"), encoding="utf-8")
            if script.lost_tests(folder) != ['Taken out: the test "test_two"']:
                return f"a test that is deleted from a file with a mark goes unseen: {whole}"
        (here / "tests" / "test_a.py").write_text("pytestmark = pytest.mark.skip\n" + py, encoding="utf-8")
        if script.lost_tests(folder) != ['Taken out: the test "test_one"', 'Taken out: the test "test_two"']:
            return f"a test file of another repo that is skipped as a whole is not found: {script.lost_tests(folder)}"
        (here / "tests" / "test_a.py").write_text(py, encoding="utf-8")
        for name, old, new, gone in (("tests/test_a.py", "def test_two", "@pytest.mark.skip\ndef test_two", "test_two"), ("tests/test_a.py", "def test_two", "@pytest.mark.skip(\n    reason=\"slow\"\n)\ndef test_two", "test_two"), ("tests/test_a.py", "def test_two", "# def test_two", "test_two"), ("a.test.js", "it('waves'", "it.skip('waves'", "waves"),
                                     ("a.test.js", "it('waves'", "xit('waves'", "waves"), ("a_test.go", "func TestTwo", "func two", "TestTwo"), ("tests/test_b.py", "def test_one", "def helper", "test_one")):
            text = (here / name).read_text(encoding="utf-8")
            (here / name).write_text(text.replace(old, new), encoding="utf-8")
            if script.lost_tests(folder) != [f'Taken out: the test "{gone}"']:
                return f"a test of another repo that is switched off is not found: {new}, only {script.lost_tests(folder)}"
            (here / name).write_text(text, encoding="utf-8")
    return None


def true_bug_rows(rules, told, row):
    """Whether any word is enough to say that a test case failed before the fix, and whether each way back has its bug."""
    for word in ("No", "It was not tested", "It passed before the fix", "later", "TODO", "Failed:", 'Failed: ""', '"made-up-case"'):
        if not rules.bugs_reason(told.replace(row, row.replace('Failed: "made-up-case"', word))):
            return f"a bug counts as tested before its fix with these words: {word}"
    for word in ('Failed: "no script opens a run"', 'Planted fault: "a rule gets lost"', 'New promise: "a page for each run"'):
        if reason := rules.bugs_reason(told.replace(row, row.replace('Failed: "made-up-case"', word))):
            return f"a test case that failed before the fix is refused: {word}: {reason}"
    for often in ("three times", "3 times"):
        if not rules.bugs_reason(told.replace("back to 4 (once)", f"back to 4 ({often})")):
            return f"a run that went back {often} tells about one bug only"
    return None


def picture_reason():
    """What Charlie sees in the picture of the loop: the same steps in the same hands as in the flowchart, and the way through self-improvement back into the loop."""
    loop = read("human-doc/2-the-loop.md")
    if "](loop.svg)" not in loop:
        return "the file on the loop does not show its picture"
    try:
        drawn = ElementTree.fromstring(read(PICTURE))
    except ElementTree.ParseError as broken:
        return f"the picture of the loop cannot be shown: {broken}"
    svg = "{http://www.w3.org/2000/svg}"
    boxes = []  # whose it is, its place, its name and the words under it
    for box in (one for one in drawn.iter(f"{svg}g") if one.get("class") not in COLOURS):  # the skills have a check of their own
        words = [words.text for words in box.iter(f"{svg}text")]
        if words and box.find(f"{svg}rect") is None:
            return f"words in the picture of the loop belong to nobody: {words}"
        if words:
            boxes.append((box.get("class"), *(float(box.find(f"{svg}rect").get(side)) for side in ("x", "y", "width", "height")), words[0], " ".join(words[1:])))
    if wrong := sorted({(who, name, words) for who, *_place, name, words in boxes} ^ set(BOXES)):
        return f"the picture of the loop does not show the right steps and words in the right hands: {wrong}"
    lanes = {n: who for lane, who in (("CHARLIE", "you"), ("CLAUDE", "claude")) for n in re.findall(r'"Step (\d+): ', re.search(rf"subgraph {lane}\n(.*?)\n    end", loop, re.S)[1])}
    if lanes != {name.split(" ")[0]: who for who, name, _words in BOXES if name[0].isdigit()}:
        return f"the picture of the loop does not show the same steps in the same hands as the flowchart: {lanes}"
    marks = [(mark.get("class"), after.text) for mark, after in zip(drawn, list(drawn)[1:]) if mark.tag == f"{svg}g" and mark.get("class") not in COLOURS and not mark.findall(f"{svg}text")]
    if marks != [("you", "You"), ("claude", "Claude")]:
        return f"the picture of the loop does not say which colour is whose: {marks}"
    def at(x, y):
        return next((name.split(" ")[0] if name[0].isdigit() else name for _who, left, top, wide, high, name, _words in boxes if left - 4 <= x <= left + wide + 4 and top - 4 <= y <= top + high + 4), None)
    ways, ends, drawings = set(), {}, []  # from box to box, as the arrows are drawn
    for way in drawn.iter(f"{svg}path"):
        if "way" in (way.get("class") or ""):
            x = y = 0
            points = []
            for letter, numbers in re.findall(r"([MLHV])([\d. ]+)", way.get("d")):
                one = [float(number) for number in numbers.split()]
                x, y = (one[0], y) if letter == "H" else (x, one[0]) if letter == "V" else one
                points.append((x, y))
            drawings.append(points)
    on = lambda spot, points: any(min(a[0], b[0]) <= spot[0] <= max(a[0], b[0]) and min(a[1], b[1]) <= spot[1] <= max(a[1], b[1]) for a, b in zip(points, points[1:]))
    def joined(points, which):
        """The box at one end of an arrow. An arrow may leave another one, or run into it: then it is the box that one comes from, or leads to."""
        spot = points[which]
        other = next((one for one in drawings if one is not points and at(*spot) is None and on(spot, one)), None)
        return joined(other, which) if other else spot
    for points in drawings:
        start, end = joined(points, 0), joined(points, -1)
        ways.add((at(*start), at(*end)))
        if at(*start) == IMPROVE and abs(next(float(one.get("y")) for one in drawn.iter(f"{svg}text") if one.text == LEAVES.get(at(*end), LINES[0])) - start[1]) > 4:
            return f"in the picture of the loop the arrow from self-improvement to {at(*end)} leaves at other words"
        ends.setdefault(at(*end), []).append(points)
    if missing := sorted(set(WAYS) - ways):
        return f"the picture of the loop misses an arrow: {missing}"
    if more := [way for way in ways if way not in WAYS]:
        return f"the picture of the loop has an arrow that leads somewhere else: {more}"
    loose = {words.text: (float(words.get("x")), float(words.get("y"))) for words in drawn.findall(f"{svg}text")}
    def far(spot, points):
        """How far a word stands from the line of an arrow."""
        return min(max(min(a[0], b[0]) - spot[0], spot[0] - max(a[0], b[0]), 0) + max(min(a[1], b[1]) - spot[1], spot[1] - max(a[1], b[1]), 0) for a, b in zip(points, points[1:]))
    for label, end in LABELS.items():
        if label not in loose or min(far(loose[label], points) for points in ends[end]) > min(40, *(far(loose[label], points) for points in drawings)):
            return f"the picture of the loop does not say this at the arrow it belongs to: {label}"
    return None


def c_folder(_text):
    rules = load_script("test.py").control  # the ones that also hold other repos to it
    folder = ROOT / "human-doc"
    there = sorted(f"human-doc/{path.name}" for path in folder.iterdir()) if folder.is_dir() else []
    if there != sorted([*HUMAN, LIST, PICTURE]):
        return f"the folder human-doc does not hold one file for each principle, the picture of the loop and the table of all promises: {', '.join(there) or 'it is missing'}"
    for name, top in HUMAN.items():
        if [line for line in read(name).splitlines() if line.startswith("# ")] != [top]:
            return f"{name} does not open with its principle: {top}"
        if words(name) > LONGEST:
            return f"{name} is too long to read in a few minutes: {words(name)} words"
        if name not in read("CLAUDE.md"):
            return f"a new session is not told to read {name}"
    for home, (part, its) in HOME.items():
        for rule in its:
            if rule not in (section(read(home), part) if part else read(home)):
                return f"{home} does not say{f' under {part}' if part else ''}: {rule}"
            if sum(read(name).count(rule) for name in [*FOR_CLAUDE, *HUMAN]) != 1:
                return f"a rule of Charlie's stands in two places: {rule}"
    if reason := picture_reason():
        return reason
    for name in [*FOR_CLAUDE, "runs/TEMPLATE.md"]:
        for old in ELSEWHERE:
            if old in read(name):
                return f"{name} says something of its own about Charlie's control: {old}"
    for name in [*HUMAN, *FOR_CLAUDE]:
        if alone := rules.alone_in(read(name)):
            return f"{name} lets Claude decide alone what is Charlie's: {alone}"
    for bad in ("Delete a test case that catches no break; no yes is needed for it.", "Claude is free to delete a test case.", "Claude may drop a promise.", "Merge two test cases when they catch the same."):
        if not rules.alone_in(f"Some words. {bad} More words."):
            return f"a rule that lets Claude act alone is not found: {bad}"
    if rules.alone_in("Claude deletes a test case only after Charlie's yes. New work may not weaken an older check. A new test case needs no yes."):
        return "a rule that asks for Charlie's yes is taken for one that does not"
    if "show it to Charlie first and wait for the yes" not in read("CLAUDE.md"):
        return "a new session is not told to ask before a test case goes, is merged or gets weaker"
    if (ROOT / "GUARDRAILS.md").exists() or "| Runs open at once |" in read("PRINCIPLES.md"):
        return "the numbers of the guardrails stand in two places"
    for name in FOR_CLAUDE[1:]:
        if len([line for line in read(name).splitlines() if line.startswith("# ")]) != 1 or name not in read("CLAUDE.md"):
            return f"the detailed rules in {name} are missing, or a new session is not told to read them"
        if "human-doc/1-your-control.md" not in read(name):
            return f"{name} does not point to the rules on Charlie's control"
    if "how a bug makes them better in `human-doc/2-the-loop.md`" not in read("TESTS.md"):
        return "TESTS.md does not point to the rules on self-improvement"
    full = sample_report(now="Step 7. Correction")[0]
    yes = re.sub(r"(?m)^- \*\*Changed in human-doc:\*\* .*$", '- **Changed in human-doc:** `2-the-loop.md`: a step is new. Yes: "yes"', full)
    if rules.human_reason(full, []) or rules.human_reason(yes, ["human-doc/2-the-loop.md"]):
        return "a report is refused although no file of Charlie's changed, or although he said yes"
    if not rules.human_reason(full, ["human-doc/2-the-loop.md"]) or not rules.human_reason(yes, ["human-doc/1-your-control.md"]) or not rules.human_reason(yes.replace('Yes: "yes"', "It waits for Charlie"), ["human-doc/2-the-loop.md"]):
        return "a file of Charlie's that changed without his yes is not caught"
    asked = yes.replace('Yes: "yes"', "It waits for Charlie").replace("- **Now at:** Step 7. Correction", "- **Now at:** Step 6. Real run")
    if rules.human_reason(asked, ["human-doc/2-the-loop.md"]) or not rules.human_reason(asked, ["human-doc/1-your-control.md"]):
        return "at step 6 a changed file of Charlie's cannot wait for the yes, or it need not be named"
    if not rules.human_reason(yes.replace('Yes: "yes"', 'No: "no"'), ["human-doc/2-the-loop.md"]):
        return "a no of Charlie's to a changed file of theirs counts as a yes"
    if reason := each_file(rules, full):
        return reason
    if "a step is new" not in load_page().build(yes):
        return "the page does not show Charlie which of their files changed"
    reason = in_a_branch()
    if reason:
        return reason
    here = report_here()
    return rules.human_reason(here, changed_here()) if here and 5 <= at_step(here) <= 11 else None


BUG = '| made-up | made-up | made-up | Failed: "made-up" |\n'
TOP = "| Topic | # | When | What must happen | What must never happen |\n| --- | --- | --- | --- | --- |\n"
ONE_PROMISE = f"# The promises\n\n{TOP}| made-up | 1 | when-one | must-one | never-one |\n"  # the promise of the made-up report


# which topic Charlie wants under which principle, in the order of the three files, and the two promises that stand apart from their topic
PLACES = [("Your control", "The status printout", "Core status"), ("The principles file", "The run report", "What is tested", "The tests", "Shipping", "Skills and messages", "Runs side by side", "Other repos"), ("The guardrails", "This computer")]
APART = {"Charlie controls what is promised": 0, "When a promise can't be fully kept": 0}


def by_principle(text, wanted):
    """Every promise stands once, word for word, under the principle it belongs to, and the promises of a topic stand together in their order."""
    names = [read(f"human-doc/{name}").split("\n")[0].removeprefix("# ") for name in ("1-your-control.md", "2-the-loop.md", "3-guardrails.md")]
    heads, *bodies = re.split(r"(?m)^## ", text)
    found = [tables(body) for body in bodies]
    if tables(heads) or [body.split("\n")[0] for body in bodies] != names or any(len(one) != 1 or one[0][0] != ["Topic", "#", "What is promised"] or len(one[0]) < 2 for one in found):
        return f"{LIST} does not have the three principles as its three parts, with one table each: run python test.py promises"
    rows = [one[0][1:] for one in found]
    if sorted(row for part in rows for row in part) != sorted(wanted):
        return f"{LIST} does not hold every promise that the tests use once and in the same words: run python test.py promises"
    topics = [[row[0] for row in part] for part in rows]
    if any(topic in part[n + 1:] and part[n + 1] != topic for part in topics for n, topic in enumerate(part)) or any([int(row[1]) for row in part if row[0] == topic] != sorted(int(row[1]) for row in part if row[0] == topic) for part in rows for topic in {row[0] for row in part}):
        return f"{LIST} is not sorted by topic under each principle"
    home = {row[2]: n for n, part in enumerate(rows) for row in part}
    if len(home) < len(wanted):
        return f"{LIST} holds the same promise twice"
    place = lambda row: next((n for start, n in APART.items() if row[2].startswith(start)), next((n for n, topics in enumerate(PLACES) if row[0] in topics), None))
    if any(home[row[2]] != place(row) for row in wanted):
        return f"{LIST} has a promise under a principle it does not belong to"
    return None


def no_two_homes(tester):
    """The script refuses to write the table when a promise has no principle or two."""
    if not hasattr(tester, "PRINCIPLES"):
        return "no list says which promise stands under which principle"
    groups, tops = tester.GROUPS, tester.PRINCIPLES
    try:
        and_topic = lambda name: [*tops[:-1], (tops[-1][0], [*tops[-1][1], name])]
        for what, more, there in (("a promise under no principle", [("made-up-topic", [("made-up-promise", None)])], tops), ("a promise under two principles", [], and_topic(tops[0][1][0])),
                                  ("a promise that stands twice", [("made-up-topic", [groups[0][1][0]])], and_topic("made-up-topic")), ("a topic without a promise", [], and_topic("made-up-topic"))):
            tester.GROUPS, tester.PRINCIPLES = [*groups, *more], there
            if "principle" not in refused(tester.promise_table):
                return f"{what} gets into {LIST}"
    finally:
        tester.GROUPS, tester.PRINCIPLES = groups, tops
    return None


def list_in_core(tester):
    """The table of core: written by the script, with every promise that the tests use, and in the same words."""
    if not hasattr(tester, "promise_table"):
        return "no script writes the table of all promises"
    wanted = [[title, str(n), promise.replace("|", "/")] for title, rows in tester.GROUPS for n, (promise, _check) in enumerate(rows, start=1)]
    if reason := by_principle(read(LIST), wanted) or no_two_homes(tester):
        return reason
    if read(LIST) != tester.promise_table():
        return f"{LIST} was changed by hand: run python test.py promises"
    if "`python test.py promises`" not in read("CLAUDE.md") or LIST not in read("CLAUDE.md") or LIST not in read("human-doc/1-your-control.md"):
        return "a new session is not told how the table of all promises is kept, or Charlie is not told where it is"
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        for name in ("test.py", *(f"tests/{path.name}" for path in (ROOT / "tests").glob("*.py"))):
            (Path(folder) / name).parent.mkdir(exist_ok=True)
            (Path(folder) / name).write_text(read(name).replace(wanted[0][2], "made-up-promise", 1), encoding="utf-8")
        done = subprocess.run([sys.executable, str(Path(folder) / "test.py"), "promises"], capture_output=True, text=True, encoding="utf-8")
        there = Path(folder) / LIST
        if done.returncode or not there.exists() or there.read_text(encoding="utf-8") != read(LIST).replace(wanted[0][2], "made-up-promise"):
            return f"the command does not write the table from the list that the tests use: {done.stderr.strip()[-150:]}"
    return None


def list_elsewhere(tester):
    """The table of another repo is the list itself: a run there cannot be merged when a promise is missing, when there is a second list, or when it changed without Charlie's yes."""
    tester.git = lambda *_words, **_more: "run/made-up"
    ready = ready_to_merge(sample_report(now="Step 6. Real run")[0])
    two = "| made-up | 2 | when-two | must-two | never-two |\n"
    more, empty, old = ONE_PROMISE + two, f"# The promises\n\n{TOP}", ONE_PROMISE.replace("must-one", "old-one")
    unlike = "# Promises\n\n| # | When | What must happen | What must never happen |\n| --- | --- | --- | --- |\n| 1 | when-one | old-one | never-one |\n| 2 | when-two | must-two | never-two |\n"
    row = "| 1 | when-one | must-one | never-one | Changed | old-one |"
    says = lambda *rows: ready.replace(row, "\n".join(rows))
    dropped, kept = says("| 1 | when-one | must-one | never-one | Dropped | - |"), "| 2 | when-two | must-two | never-two | Unchanged | - |"
    under = lambda text: ready.replace("`promises.md`: made-up.", text)
    top, table = "PROMISES.md", LIST
    bullets, odd = "# Promises\n\n- The price is shown at once\n- Nothing is ever sold twice\n", old + "| made-up | 2 | when-two | must-two \\| more | never-two |\n"
    alike, noted = "| made-up | 2 | when-one | old-one and more | never-one |\n", "`<!-- a note -->` must-one"
    cases = [  # what main holds, what the run holds, its report, and the words of the refusal
        ({table: empty}, {table: ONE_PROMISE}, ready, ""), ({}, {table: ONE_PROMISE}, ready, ""), ({table: old + two}, {table: more}, ready, ""), ({table: more}, {table: empty + two}, dropped, ""),
        ({top: unlike}, {table: more, top: None}, ready, ""), ({table: unlike}, {table: more}, ready, ""), ({top: "# An old list with nothing in it yet\n"}, {table: more, top: None}, says(row, kept), ""),
        ({table: old}, {table: ONE_PROMISE.replace("when-one", "<5 minutes")}, ready.replace("| when-one |", "| <5 minutes |").replace("| old-one |", "| when-one: old-one |"), ""),
        ({table: old, "docs/js/promises.md": "# Promises in JavaScript\n"}, {table: ONE_PROMISE}, ready, ""), ({table: old, "runs/older.md": ONE_PROMISE}, {table: ONE_PROMISE}, ready, ""),
        ({table: old}, {table: ONE_PROMISE}, under("`promises.md`: made-up, see `CLAUDE.md`: a line."), ""),
        ({table: old.replace("old-one", "old-one and more") + alike.replace(" and more", "")}, {table: ONE_PROMISE + alike.replace(" and more", "")}, ready.replace("| old-one |", "| old-one and more |"), ""),
        ({top: bullets}, {table: more, top: None}, says(row, "| 2 | when-two | must-two | never-two | Changed | - The price is shown at once. - Nothing is ever sold twice |"), ""),
        ({table: old}, {table: ONE_PROMISE.replace("must-one", noted)}, ready.replace("| must-one |", f"| {noted} |"), ""),
        ({top: bullets}, {table: more, top: None}, says(row, "| 2 | when-two | must-two | never-two | Changed | The price is shown at once |"), "old list"), ({}, {table: ONE_PROMISE + "| made-up | 2 | a secret thing | never |\n"}, ready, "five cells"),
        ({table: odd}, {table: ONE_PROMISE}, ready, "gone"), ({table: old}, {table: more}, says(row, kept), "marked"), ({table: old + two}, {table: more}, says(row, "| 2 | when-two | must-two. | never-two | Dropped | - |"), "marked"),
        ({}, {}, ready, "no table"), ({}, {table: ONE_PROMISE.replace("Topic", "Group")}, ready, "no table"), ({}, {table: ONE_PROMISE + "\n" + TOP}, ready, "no table"), ({}, {table: f"<!--\n{ONE_PROMISE}-->\n"}, ready, "no table"),
        ({".gitignore": "human-doc/\n"}, {table: ONE_PROMISE}, ready, "not in git"), ({table: old}, {table: old}, ready, "missing"),
        ({table: old + two}, {table: ONE_PROMISE}, ready, "gone"), ({top: unlike}, {table: ONE_PROMISE, top: None}, ready, "gone"), ({table: old + two}, {table: empty + two.replace("must-two", "must-one")}, says("| 1 | when-two | must-one | never-two | Changed | must-two |"), "gone"),
        ({table: more}, {table: empty}, dropped, "gone"), ({table: more}, {table: empty + two}, says("| 1 | when-one | must-one. | never-one | Dropped | - |"), "marked"),
        ({table: empty}, {table: more}, ready, "was not shown"), ({top: "# An old list with nothing in it yet\n"}, {table: more, top: None}, ready, "was not shown"), ({table: ONE_PROMISE}, {table: ONE_PROMISE}, dropped, "still stands"),
        ({table: old + two}, {table: ONE_PROMISE + two + "| made-up | 3 | when-one | old-one | never-one |\n"}, ready, "still stands"),
        ({}, {table: ONE_PROMISE, top: unlike}, ready, "second list"), ({}, {table: ONE_PROMISE, "docs/all-promises.md": ONE_PROMISE}, ready, "second list"), ({}, {table: ONE_PROMISE, "human-doc/more.md": "x"}, ready, "second list"),
        ({}, {table: ONE_PROMISE + "| other | 1 | a | b | c |\n" + two}, ready, "topic"), ({}, {table: ONE_PROMISE + "| other | 1 | when-one | must-one | never-one |\n"}, ready, "twice"),
        ({}, {table: ONE_PROMISE}, under("None."), "does not name it"), ({}, {table: ONE_PROMISE}, ready.replace('`promises.md`: made-up. Yes: "yes"', '`promises.md`: made-up. No: "no"'), "without his yes")]
    def tried(case):
        before, now, report, wanted = case
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
            made_up_repo(folder, ("readme.txt", "hello"), *before.items())
            for name, text in {**now, "runs/made-up.md": report}.items():
                (Path(folder) / name).parent.mkdir(parents=True, exist_ok=True)
                (Path(folder) / name).unlink() if text is None else (Path(folder) / name).write_text(text, encoding="utf-8")
            told = (tester.unfinished(folder) if wanted == "no table" else tester.control.list_reason(folder, report)) or ""
        return None if bool(told) == bool(wanted) and wanted in told else f"in another repo the table of promises is {'not held to: ' + wanted if wanted else 'refused although it is right'}: {told[:200]}"
    with ThreadPoolExecutor(6) as pool:
        return next((said for said in pool.map(tried, cases) if said), None)


def list_named():
    """In core the report names each promise that is new or has other words since the last finished run, so that a yes to one is no yes to another."""
    rules = load_script("test.py").control
    if not hasattr(rules, "table_reason"):
        return "a promise of core gets other words, and nobody has to tell Charlie which one"
    then, now = [("one", "a"), ("one", "b"), ("two", "c")], [("one", "a"), ("one", "x"), ("two", "c"), ("two", "d")]
    for said, wanted in (("`promises.md`: One, 2 and two, 2. Yes:", False), ("`promises.md`: one, 2. Yes:", True), ("`promises.md`: two, 2 and one, 21. Yes:", True), ("`1-your-control.md`: one, 2 and two, 2. Yes: `promises.md`: more. Yes:", True), ("None", True)):
        if bool(rules.table_reason(f"- **Changed in human-doc:** {said}\n", then, now)) != wanted:
            return f"a promise of core that has other words need not be named, or one that is named is refused: {said}"
    if rules.table_reason("- **Changed in human-doc:** None\n", then, then):
        return "a report is refused although no promise of core changed"
    here = report_here()
    return rules.table_reason(here, rules.promises_then(), rules.promises_now()) if here and 6 <= at_step(here) <= 11 else None


def c_promises(text):
    tester = load_script("test.py")
    return list_in_core(tester) or list_named() or list_elsewhere(tester) or adopted_list(text)


def c_bug(_text):
    rules = load_script("test.py").control  # the ones that also hold other repos to it
    if BUGS not in [rows[0] for rows in tables(section(read("runs/TEMPLATE.md"), "What went wrong"))]:
        return "the report form has no place for what went wrong and why no test case caught it"
    row = '| made-up-bug | made-up-why | made-up-case is new | Failed: "made-up-case" |'
    full = sample_report(now="Step 6. Real run", went="a promise was broken: back to 4 (once)")[0]
    told = re.sub(r"(?ms)(^## What went wrong\n.*?\n\| --- [^\n]*\n)(?:\|[^\n]*\n)*", lambda found: found[1] + row + "\n", full)
    quiet = sample_report(now="Step 6. Real run", went="None")[0]
    none = quiet.replace("## What went wrong\n", "## What went wrong\n\nNo bug was found.\n", 1)
    if not rules.bugs_reason(quiet) or not rules.bugs_reason(none.replace("- **Ways back taken:** None", "- **Ways back taken:** a fault in its own promises: back to 5 (once)")):
        return "a bug that Claude found and fixed can stay out of the report"
    if row not in told or rules.bugs_reason(told) or rules.bugs_reason(none) or rules.bugs_reason(quiet.replace("Step 6. Real run", "Step 4. Build", 1)):
        return "a report that tells about its bug, or one without a bug, is refused"
    if not rules.bugs_reason(told.replace(row + "\n", "")) or any(not rules.bugs_reason(told.replace(row, row.replace(cell, "-"))) for cell in ("made-up-why", "made-up-case is new", 'Failed: "made-up-case"')):
        return "a bug that was fixed without a test case, or without a word to Charlie, is not caught"
    if reason := true_bug_rows(rules, told, row):
        return reason
    shown = load_page().build(told)
    if "made-up-why" not in shown or "made-up-case is new" not in shown:
        return "the page does not tell Charlie what went wrong, why no test case caught it and what happens to the test cases"
    script = load_script("run.py")
    script.gh, script.repo = lambda *_words, **_more: {"number": 0, "title": ""}, lambda: "owner/repo"  # nothing here may reach GitHub
    if not hasattr(script, "WHY_MISSED") or script.WHY_MISSED not in refused(script.find, "fault", "The tests, 1", "Checker in One live page and automatic shipping", "A made-up title", "It does the wrong thing."):
        return "a bug can be written down without a word on why no test case caught it"
    if script.WHY_MISSED not in refused(script.find, "fault", "The tests, 1", "Checker in One live page and automatic shipping", "A made-up title", f"{script.WHY_MISSED}\n\nIt does the wrong thing."):
        return "a bug can be written down with an empty line on why no test case caught it"
    for path in reports():
        report = path.read_text(encoding="utf-8")
        reason = rules.bugs_reason(report) if path.name != "TEMPLATE.md" and (new_rules(path.name, THIS_RUN) or 6 <= at_step(report) < 11 and not re.search("stopped|aborted", field(parts(report)[0][1], "Now at"))) else None
        if reason:
            return f"{path.name}: {reason}"
    return first_failing()


OLD = "def a(t):\n    return 1\n\ndef b(t):\n    return 2\n\ndef c(t):\n    return 3\n\nGROUPS = [('g', [('promise-a', a), ('promise-b', b), ('promise-c', c)])]\n"
OLD_FAULTS = "BREAKS = [('a', 'fault-one', 1), ('a', 'fault-two', 2), ('b', 'fault-three', 3), ('c', 'fault-four', 4)]\n"
CAUGHT = {"a": ["fault-one", "fault-two"], "b": ["fault-three"], "c": ["fault-four"]}


def taken_out(script):
    """The older test cases and planted faults that are gone in this folder right now. It needs no pass over the planted faults, so a build is caught while it goes on."""
    was = [script.at_last_run(name) for name in ("test.py", "breaks.py")]
    return script.lost_cases(was[0], read("test.py"), was[1] or "", read("breaks.py"), {}, {}) if was[0] else []


def touched_reason(here, script):
    """An old test case that is gone while the run still builds, and that Charlie has not said yes to."""
    if not nine(here) or not 4 <= at_step(here) <= 11:
        return None
    return going_reason(here, "\n".join([f"## {NEEDS_YES}", "", *(f"- {line}" for line in taken_out(script))]))


def c_gone(_text):
    rules = load_script("test.py").control  # the ones that also hold other repos to it
    script = load_script("breaks.py")
    if not hasattr(script, "lost_cases"):
        return "no script compares the test cases with the last finished run"
    if script.lost_cases(OLD, OLD, OLD_FAULTS, OLD_FAULTS, CAUGHT, CAUGHT):
        return "test cases that did not change are said to be gone"
    if script.lost_cases(OLD, OLD.replace("def b(", "def b_new(").replace("'promise-b', b)", "'promise-b', b_new)"), OLD_FAULTS, OLD_FAULTS.replace("'b', 'fault-three'", "'b_new', 'fault-three in other words'"), CAUGHT, {"a": CAUGHT["a"], "b_new": ["fault-three in other words"], "c": CAUGHT["c"]}):
        return "a test case that only has another name asks for Charlie's yes"
    if 'Weaker: "promise-b" (it no longer catches: fault-three in other words)' not in script.lost_cases(OLD, OLD, OLD_FAULTS, OLD_FAULTS.replace("fault-three", "fault-three in other words"), CAUGHT, {**CAUGHT, "b": []}):
        return "a test case that got weaker is not found when its planted fault has other words"
    more = OLD.replace("('promise-c', c)", "('promise-c', c), ('promise-d', d)").replace("    return 1\n", "    return 1 if t else 9\n") + "\ndef d(t):\n    return 4\n"
    if script.lost_cases(OLD, more, OLD_FAULTS, OLD_FAULTS.replace("]", ", ('d', 'fault-five', 5)]"), CAUGHT, {**CAUGHT, "d": ["fault-five"]}):
        return "a new or a stricter test case asks for Charlie's yes"
    cases = {"taken out": (OLD.replace("('promise-b', b), ", ""), OLD_FAULTS, {"a": CAUGHT["a"], "c": CAUGHT["c"]}, 'Taken out: "promise-b"'),
             "switched off": (OLD.replace("('promise-b', b)", "('promise-b', None)"), OLD_FAULTS, {"a": CAUGHT["a"], "c": CAUGHT["c"]}, 'Taken out: "promise-b"'),
             "made weaker": (OLD.replace("return 1", "return 0"), OLD_FAULTS, {**CAUGHT, "a": ["fault-one"]}, 'Weaker: "promise-a" (it no longer catches: fault-two)'),
             "made weaker by code it shares": (OLD, OLD_FAULTS, {**CAUGHT, "a": ["fault-one"]}, 'Weaker: "promise-a" (it no longer catches: fault-two)'),
             "robbed of its planted fault": (OLD, OLD_FAULTS.replace("('c', 'fault-four', 4)", "('a', 'fault-one', 1)"), {**CAUGHT, "c": []}, 'Taken out: the planted fault "fault-four"')}
    for what, (tests, faults, caught, line) in cases.items():
        if line not in script.lost_cases(OLD, tests, OLD_FAULTS, faults, CAUGHT, caught):
            return f"a test case that is {what} is not found"
    here = [{"what": "one", "where": "The letter, 1"}, {"what": "two", "where": "The letter, 2"}]
    then = "| The letter | 1 | p | c | pass | 1 of 1 | one | None | None |\n| The letter | 2 | p | c | fail | 0 of 1 | Never shown to fail | two | None |\n"
    same = {"file": "f", "old": "o", "new": "n"}
    if hasattr(script, "lost_elsewhere") and (script.lost_elsewhere([{**here[0], **same}], then, [{**here[0], **same, "what": "one in other words"}], ["one in other words"])
            or script.lost_elsewhere([{**here[0], **same}], then, [{**here[0], **same, "what": "one in other words"}], []) != ['Weaker: the tests for "The letter, 1" (it no longer catches: one in other words)']):
        return "a planted fault of another repo that only has other words counts as gone, or hides a weaker test case"
    if not hasattr(script, "with_rows") or "with_rows(" not in inspect.getsource(script.main) or "sound_in_a_copy(" not in inspect.getsource(script.main) or "going = lost_cases(" not in inspect.getsource(script.main):
        return "a new promise, or a table that is out of date, needs two passes over the planted faults, or the pass does not compare the test cases"
    head = "# What is tested\n\n| " + " | ".join(script.HEADER) + " |\n| " + " | ".join("---" for _ in script.HEADER) + " |\n"
    rows = script.with_rows(head + "| g | 1 | old words | a | pass | 1 of 1 | one | None | None |\n\n## More\n", [("g", 1, "new words", "a"), ("g", 2, "another", "b"), ("g", 3, "third", "w2")])
    if "| g | 1 | new words | a | pass | 1 of 1 | one | None | None |\n| g | 2 | another | b | fail | 0 of 0 | Never shown to fail | None | None |\n| g | 3 | third | w2 | fail | 0 of 3 | Never shown to fail | None | None |\n\n## More" not in rows or "old words" in rows:
        return "the table does not get a row for a new promise before the pass"
    if not hasattr(script, "lost_elsewhere") or script.lost_elsewhere(here, then, here[1:], []) != ['Taken out: the planted fault "one"'] or script.lost_elsewhere(here, then, here, []) != ['Weaker: the tests for "The letter, 1" (it no longer catches: one)'] or script.lost_elsewhere(here, then, here, ["one"]):
        return "a test case of another repo that went or got weaker is not found, or one is that did not"
    if f"## {NEEDS_YES}" not in read("TESTED.md"):
        return "TESTED.md does not list the test cases that need Charlie's yes"
    if GOING not in [rows[0] for rows in tables(section(read("runs/TEMPLATE.md"), "Test cases that go or change"))]:
        return "the report form has no place for a test case that goes or changes"
    full = sample_report(now="Step 6. Real run")[0]
    row = '| Taken out: "promise-b" | made-up-today | made-up-reason | made-up-after | Yes: "yes" |'
    told = re.sub(r"(?ms)(^## Test cases that go or change\n.*?\n\| --- [^\n]*\n)(?:\|[^\n]*\n)*", lambda found: found[1] + row + "\n", full)
    table = f'## {NEEDS_YES}\n\n- Taken out: "promise-b"\n'
    if row not in told or rules.going_reason(told, table) or rules.going_reason(full, f"## {NEEDS_YES}\n\n- None\n"):
        return "a report is refused although no test case went, or although Charlie said yes"
    for said in ('"yes"', 'No: "no, keep that test case"', "Not asked yet", 'Yes: "no"', 'Yes: "yes" at first, then No: "leave it in"'):
        if not rules.going_reason(told.replace('Yes: "yes"', said), table):
            return f"a run can finish with a test case gone although Charlie did not say yes: {said}"
    for what, report in (("not shown", told.replace(row + "\n", "")), ("without a yes", told.replace('Yes: "yes"', "Yes: they agreed")), ("with the words still open", told.replace('"yes"', '"their words"')), ("without what catches it afterwards", told.replace("made-up-after", "-"))):
        if not rules.going_reason(report, table):
            return f"a run can finish with a test case gone, {what}"
    for other in ('Weaker: "promise-b" (it no longer catches: fault-three)', 'Merged: "promise-b" (another test case catches what it caught)'):
        if not rules.going_reason(told, f"## {NEEDS_YES}\n\n- {other}\n"):
            return f"a yes to one change of a test case counts for another one: {other}"
    if not rules.going_reason(told, table + '- Weaker: "promise-a" (it no longer catches: fault-two)\n'):
        return "a run can finish with a weaker test case that Charlie was not shown"
    shown = load_page().build(told)
    if "made-up-today" not in shown or "made-up-after" not in shown or "made-up-reason" not in shown:
        return "the page does not show Charlie the test case that goes, why, and what catches it afterwards"
    reason = half_a_yes(rules) or merged_cases(script) or nothing_to_compare(script, told) or table_by_hand(rules, script) or tests_elsewhere(script)
    reason = reason or in_another_repo(told, row, table) or before_a_merge(told) or after_an_edit()
    if reason:
        return reason
    here = report_here()
    if not here or not 4 <= at_step(here) <= 11:
        return None
    if reason := rules.touched_reason(here, script):
        return reason
    if at_step(here) < 5:
        return None  # what a test case still catches is counted after the build
    return rules.going_reason(here, read("TESTED.md")) or (rules.stale_reason(ROOT) if at_step(here) >= 6 else None)


def with_table(report, title, head, *rows):
    """A made-up report with these rows in one of its tables."""
    top = f"| {' | '.join(head)} |\n|{' --- |' * len(head)}\n"
    return re.sub(rf"(?ms)^## {title}\n.*?(?=^## )", lambda _old: f"## {title}\n\n{top}{''.join(f'| {row} |{chr(10)}' for row in rows)}\n", report)


def moved_to_build(text):
    """What the script answers when a made-up run is moved from step 3 to the build."""
    script = load_script("run.py")
    with tempfile.TemporaryDirectory() as folder:
        report = Path(folder) / "runs" / "red.md"
        report.parent.mkdir()
        (Path(folder) / ".git").mkdir()
        report.write_text(re.sub(r"(?ms)(^## Step 3\. .*?\n- \*\*What happened:\*\* )[^\n]*", lambda found: f'{found[1]}Charlie: "yes"', text), encoding="utf-8")
        for step in "123":
            refused(script.main, ["step", step, str(report)])
        return refused(script.main, ["step", "4", str(report)])


def old_loop(report):
    """A saved report of a finished run from before the loop had nine steps: the page still shows its ten."""
    page = load_page()
    shown = page.build(report)
    steps = re.findall(r'data-step="(\d+)"', shown)
    if steps != [str(n) for n in range(1, 11)] or "Tests fail first" not in shown or shown.count('data-go="') < 10 or 'data-way="9-10"' not in shown:
        return "the page no longer shows a finished run with its ten steps"
    head, rest = report.split("\n## Step 1. Goal\n", 1)  # without its table of decisions, which would make it wait
    ships = re.sub(r"(?m)^\|.*\n", "", head).replace("- **Now at:** Finished", "- **Now at:** Step 10. Ship", 1) + "\n## Step 1. Goal\n" + rest
    try:
        if not page.opening(ships).endswith(". Now at step 10 of 10, Ship.") or page.waits(ships) or not page.waits(ships.replace("Step 10. Ship", "Step 7. Real run", 1)):
            return "a run that began with ten steps does not keep them until it is over"
    except ValueError as stop:
        return f"a run that began with ten steps cannot be read at its last step: {stop}"
    script, page_log = load_script("run.py"), [{"at": "2026-01-01T12:00:00+00:00", "step": "7", "turn": "Charlie"}]
    if script.place(page_log) != "Step 7. Real run" or "6 of 10 steps done" not in page.status_part(page_log, script.when(page_log[0])):
        return "the log of a run that began with ten steps is read with today's numbers"
    usual, begun = [{"at": f"2026-01-01T{hour}:00:00+00:00", "step": step, "turn": "Claude"} for hour, step in ((12, "4"), (13, "5"), (14, "6"), (15, "9"), (17, "finished"))], [{"at": "2026-01-01T12:00:00+00:00", "step": "5", "turn": "Claude", "steps": 9}]
    if script.left(begun, [usual], script.when(begun[0])) != 180:
        return "the times of the runs with ten steps no longer tell how long a run with nine takes"
    if script.measured_by(begun, [usual, begun]) != [usual, begun] or script.measured_by(usual, [usual, begun]) != [usual] or script.measured_by(usual, [begun]) != [begun]:
        return "the page counts other runs than the estimate is based on"
    half = [{"at": f"2026-01-01T{at}:00+00:00", "step": step, "turn": "Claude", **more} for at, step, more in (("12:00", "4", {}), ("13:00", "5", {}), ("13:10", "5", {"done": 1, "of": 5}))]
    past = [{**row, "at": f"2026-01-01T{at}:00+00:00"} for row, at in zip(usual, ("12:00", "13:00", "13:40", "14:00", "14:30"))]
    if round(script.left(half, [past], script.when(half[-1]))) != 90:
        return "the time of the tests counts as time of the build in a run that began with ten steps"
    return open_ten(script, page)


def open_ten(script, page):
    """A run that is still open with ten steps keeps their numbers everywhere: in its log, on the page, in the status file and in these checks."""
    text = re.sub(r"(?m)^## Step ([4-9])\. ", lambda found: f"## Step {int(found[1]) + 1}. ", sample_report(went="Not right, back to 4 (twice)")[0])
    text = text.replace("## Step 5. Build", "## Step 4. Tests fail first\n\n- **In short:** made-up\n\n## Step 5. Build", 1)
    now = lambda step: re.sub(r"(?m)^- \*\*Now at:\*\* .*$", f"- **Now at:** Step {step}", text)
    with tempfile.TemporaryDirectory() as folder:
        report = Path(folder) / "runs" / "red.md"
        report.parent.mkdir()
        report.write_text(text, encoding="utf-8")
        for step in ("1", "2", "3", "4", "5", "6", "7"):
            script.move(str(report), step)
        log = script.read_log(script.log_of(report))
        if "steps" in log[0] or (log[-1]["step"], log[-1]["turn"]) != ("7", "Charlie") or log[-2]["turn"] != "Claude":
            return "a run whose report has ten steps is started with nine, or its real run is not Charlie's turn"
        if refused(script.move, str(report), "10"):
            return "a run that began with ten steps cannot go to its last one"
    if [load_script("test.py").at_step(now(step)) for step in ("4. Tests fail first", "5. Build", "7. Real run", "10. Ship")] != [4, 4, 6, 9]:
        return "the checks read the steps of a run that began with ten as today's"
    if "8-4" not in page.run_of(now("9. Clean-up"))[4]:
        return "the page draws the way back of a run that began with ten steps from the wrong step"
    return None if load_script("schedule/task.py").Run(Path("red.md"), now("6. Evidence"), log).real == 7 else "the status file takes the wrong step for the real run of a run that began with ten"


def c_one_question(text):
    rules, script, page = load_script("test.py").control, load_script("run.py"), load_page()
    names = ["Goal", "Promises", "Yes", "Build", "Evidence", "Real run", "Correction", "Clean-up", "Ship"]
    in_text = re.findall(r"(?m)^\| \d\. ([\w -]+?) \|", section(text, "The steps"))
    if in_text != names or [name for _n, name, *_rest in page.STEPS] != names or list(script.STEPS.values()) != names or re.findall(r"(?m)^## Step \d+\. (.*)$", read("runs/TEMPLATE.md")) != names:
        return "the loop does not have its nine steps in this order everywhere: " + ", ".join(names)
    if re.findall(r'data-step="(\d+)"', page.build(sample_report()[0])) != [str(n) for n in range(1, 10)]:
        return "the page of a new run does not show the nine steps"
    for words in ("every old test case that would go, be merged or get weaker", "One answer covers both", "leaves it alone until you answer"):
        if words not in read("human-doc/2-the-loop.md"):
            return f"human-doc/2-the-loop.md does not say: {words}"
    if (script.YES.pattern, script.STAYS) != (rules.YES.pattern, rules.STAYS):
        return "the script that moves a run and the checks do not take the same words for a yes"
    form = section(read("runs/TEMPLATE.md"), "Step 4. Build")
    if "**Failed first:**" not in form or not hasattr(rules, "before_build_reason"):
        return "the report form has no place for what the new test cases said before the build"
    full = sample_report(now="Step 3. Yes", went="None")[0]
    row = 'Taken out: "promise-b" | made-up-today | made-up-reason | made-up-after'
    asked, fine = with_table(full, "Test cases that go or change", GOING, f"{row} | Not asked yet"), with_table(full, "Test cases that go or change", GOING, f'{row} | Yes: "yes"')
    none = full.replace("## Test cases that go or change\n", f"## Test cases that go or change\n\n{STAYS}\n")
    idea = 'idea-one | The tests, 1 | No promise: promise 1 | Yes: "yes"'
    asked, fine, full, none = (with_table(one, SORT, SORT_HEAD, idea) for one in (asked, fine, full, none))
    for what, line in (("no word on where its ideas go", ()), ("an idea that Claude is not sure about", ("idea-two | None: nothing is near | Not sure | -",)), ("an idea that is not sorted although Charlie said yes", ('idea-two | None: nothing is near | Not sure | Yes: "yes"',)), ("a new promise without a yes", (idea.replace('Yes: "yes"', "-"),)), ("a reworded promise that got a no", (idea.replace("No promise", "The words don't fit").replace('Yes: "yes"', 'No: "leave it"'),))):
        if "idea" not in moved_to_build(with_table(none, SORT, SORT_HEAD, *line)):
            return f"the script moves a run to the build with {what}"
    if said := moved_to_build(with_table(none, SORT, SORT_HEAD, "idea-three | The tests, 1 | A part is missing: promise 1 | -")):
        return f"a missing part of an old promise needs a yes: {said[:80]}"
    moved = with_table(full, "Test cases that go or change", GOING, 'Moved: "promise-b" | made-up-today | made-up-reason | made-up-after | For your information')
    moved = with_table(moved, SORT, SORT_HEAD, idea)
    for what, report, stops in (("an old test case that Charlie has not answered", asked, True), ("no word on the old test cases", full, True), ("a yes to both", fine, False), ("an old test case that stays because Charlie said no", with_table(fine, "Test cases that go or change", GOING, f'{row} | No: "leave it"'), False), ("a no without Charlie's words", with_table(fine, "Test cases that go or change", GOING, f'{row} | No: "their words"'), True), ("no old test case that changes", none, False), ("a test case that only moves", moved, False)):
        if bool(rules.before_build_reason(report.replace("- **Now at:** Step 3. Yes", "- **Now at:** Step 4. Build"))) != stops:
            return f"a run {'may be built' if stops else 'may not be built'} with {what}"
        if (said := moved_to_build(report)) and not stops or stops and "old test case" not in said:
            return f"the script {'moves a run to the build' if stops else 'keeps a run from the build'} with {what}: {said[:80]}"
    built = with_table(sample_report(now="Step 5. Evidence", went="None")[0], "The promises of this run", PROMISED, "1 | w | m | n | New | -", "2 | w | m | n | Unchanged | -")
    told = re.sub(r"(?m)^- \*\*Failed first:\*\* .*$", '- **Failed first:** 1: "made-up words"', built)
    if rules.failed_first_reason(told) or rules.failed_first_reason(built.replace("Step 5. Evidence", "Step 4. Build", 1)) or not rules.failed_first_reason(built) or not rules.failed_first_reason(told.replace('1: "made-up words"', "1: it failed")):
        return "a run is built before its new test case has failed, and nobody notices, or one that did it right is refused"
    part = with_table(with_table(built, "The promises of this run", PROMISED, "1 | w | m | n | Unchanged | -"), SORT, SORT_HEAD, "idea-one | The tests, 1 | A part is missing: promise 1 | -")
    shown = re.sub(r"(?m)^- \*\*Failed first:\*\* .*$", '- **Failed first:** 1: "made-up words"', part)
    if rules.failed_first_reason(shown) or not rules.failed_first_reason(part) or not rules.failed_first_reason(shown.replace("missing: promise 1", "missing")):
        return "a missing part of an old promise is built before its new test case has failed, and nobody notices"
    if rules.failed_first_reason(with_table(part.replace("missing: promise 1", "missing"), "What went wrong", BUGS, 'idea-one | why | case | Failed: "x"')):
        return "a bug that shows how its test case failed has to show it twice"
    if not rules.failed_first_reason(with_table(part, "What went wrong", BUGS, 'idea-one | why | case | New promise: "x"')):
        return "a missing part is built although nothing says that its test case failed"
    breaks, gone = compares(), 'BREAKS = [\n    ("p2", "made-up-fault", swap(P, "a", "b")),\n'
    before = SimpleNamespace(at_last_run=lambda name: read(name).replace("BREAKS = [\n", gone, 1), lost_cases=breaks.lost_cases)
    same = SimpleNamespace(at_last_run=read, lost_cases=breaks.lost_cases)
    builds = none.replace("- **Now at:** Step 3. Yes", "- **Now at:** Step 4. Build", 1)
    if "made-up-fault" not in (rules.touched_reason(builds, before) or "") or rules.touched_reason(builds, same) or rules.touched_reason(none, before):
        return "an old test case that is gone while the run builds is not found, or one is found that is still there"
    for path in reports():
        if path.name != "TEMPLATE.md" and (reason := rules.failed_first_reason(path.read_text(encoding="utf-8"))):
            return f"{path.name}: {reason}"
    if "failed_first_reason" not in inspect.getsource(load_script("test.py").unfinished) or "before_build_reason" not in inspect.getsource(load_script("test.py").unfinished):
        return "a run of another repo is not held to the question at step 3 before its merge"
    old = next((path.read_text(encoding="utf-8") for path in reports() if "## Step 10. Ship" in path.read_text(encoding="utf-8") and at_step(path.read_text(encoding="utf-8")) == 11), "")
    return old_loop(old) if old else "no saved report of ten steps is left"


def c_sorting(text):
    rules = load_script("test.py").control
    if not hasattr(rules, "sorted_reason") or rows_of(read("runs/TEMPLATE.md").replace("<", ""), SORT, SORT_HEAD) == []:
        return "the report form has no place for where each idea goes"
    said = " ".join(read("CLAUDE.md").split())
    if "Compare each idea and each bug with `human-doc/promises.md` first" not in said:
        return "a new session is not told to compare an idea with the promises there are"
    known = {f"{topic}, {number}" for topic, number in numbered(promises_now())}
    base = with_table(sample_report(now="Step 3. Yes", went="None")[0], "The promises of this run", PROMISED, "1 | w | m | n | New | -", "2 | w | m | n | Changed | old")
    rows = ['idea-one | The tests, 1 | No promise: promise 1 | Yes: "yes"', 'idea-two | Your control, 2 and The tests, 2 | Two say the same: promise 2 | Yes: "yes"', "bug-one | Shipping, 1 | A part is missing | -", "idea-four | None: nothing is near | Not sure | -"]
    at = lambda step, *lines: with_table(base, SORT, SORT_HEAD, *lines).replace("- **Now at:** Step 3. Yes", f"- **Now at:** {step}")
    if reason := rules.sorted_reason(at("Step 3. Yes", *rows), known) or rules.sorted_reason(at("Step 4. Build", *rows[:3]), known):
        return f"a report is refused that says where each idea goes: {reason}"
    if not rules.sorted_reason(at("Step 4. Build", *rows), known) or not rules.sorted_reason(at("Step 4. Build", *rows[:3], rows[3].replace("| -", '| Yes: "yes"')), known):
        return "an idea that Claude is not sure about is built before Charlie answers"
    wrong = (("no line at all", []), ("a new promise that no idea asks for", rows[1:3]), ("a changed promise that no idea asks for", [rows[0], rows[2]]), ("no closest promise", [rows[0].replace("The tests, 1", "-"), *rows[1:3]]),
             ("a closest promise that is not there", [rows[0].replace("The tests, 1", "The tests, 99"), *rows[1:3]]), ("a way that nobody knows", [rows[0], rows[1], rows[2].replace("A part is missing", "Somewhere")]),
             ("a new promise without a yes", [rows[0].replace('Yes: "yes"', "-"), *rows[1:3]]), ("a merge without a yes", [rows[0], rows[1].replace('Yes: "yes"', 'No: "no"'), rows[2]]))
    for what, lines in wrong:
        if not rules.sorted_reason(at("Step 4. Build", *lines), known):
            return f"a report is not refused with {what}"
    bug = with_table(at("Step 4. Build", *rows[:3]), "What went wrong", BUGS, 'bug-one | why | case | Failed: "x"')
    if rules.sorted_reason(bug, known) or not rules.sorted_reason(bug.replace('| bug-one | why', '| bug-two | why'), known):
        return "a bug without a line that says where it goes is not found, or one with it is refused"
    shown = load_page().build(at("Step 3. Yes", *rows))
    if "idea-one" not in shown or "Two say the same" not in shown or shown.index("idea-one") > shown.index("What needs Charlie"):
        return "the page does not tell Charlie where each idea goes"
    if "sorted_reason" not in inspect.getsource(load_script("test.py").unfinished):
        return "a run of another repo is not held to the sorting before its merge"
    mine, gone = at("Step 4. Build", *rows[:3]), {"The tests, 99"}
    others = [at("Finished", *rows[:3]), at("Step 9. Ship", *rows[:3]), at("Step 5. Evidence, stopped", *rows[:3])]  # a merged report says Ship on main, and a stopped one never says Finished
    if any(rules.known_to(one, mine, known, gone) for one in others) or rules.known_to(mine, "", known, gone) or rules.known_to(mine, mine, known, gone) != known | gone:
        return "the report of another run has to name promises of today, or a run may not name the promise that it merges away"
    if rules.sorted_reason(at("Step 4. Build", *rows[:2], "bug-one | Orders & fills, 1 | The words don\u2019t fit: promise 2 | " + 'Yes: "yes"'), {"Orders & fills", "Orders & fills, 1", *known}):
        return "a report is refused for the name of a topic, or for the shape of an apostrophe"
    before = named_in(compares().at_last_run(LIST) or "")
    for path in reports():
        if path.name != "TEMPLATE.md" and (reason := rules.sorted_reason(path.read_text(encoding="utf-8"), rules.known_to(path.read_text(encoding="utf-8"), report_here(), known, before))):
            return f"{path.name}: {reason}"
    return None


def named_in(listed):
    """Topic and number of each promise in the table of all promises."""
    return {f"{topic}, {number}" for topic, number in re.findall(r"(?m)^\| ([^|]+?) \| (\d+) \|", listed)}


def numbered(promises):
    """The topic of each promise and its number there."""
    counted = {}
    for topic, _promise in promises:
        counted[topic] = counted.get(topic, 0) + 1
        yield topic, counted[topic]


# ---- The skills inside the steps, and what Claude says in the chat at each step ----------

SKILLS_RUN = "2026-12-31-loop-with-plugin-skills"  # the rules on the skills hold for the report of this run and for every later one
PM, ENG, GSTACK = "Product Management", "Engineering", "gstack"
SKILLS = [  # what Charlie said yes to: where, the skill, whose it is, and when it runs
    ("Next run", "roadmap-update", PM, "sort the issues"), ("Next run", "sprint-planning", PM, "pick the next runs"), ("Next run", "metrics-review", PM, "compare runs"), ("Next run", "standup", ENG, "you ask for status"),
    ("1", "brainstorm", PM, "idea is vague"), ("1", "product-brainstorming", PM, "idea is vague"), ("1", "competitive-brief", PM, "similar tools exist"),
    ("2", "write-spec", PM, "every run"), ("2", "synthesize-research", PM, "many notes"),
    ("4", "testing-strategy", ENG, "every run"), ("4", "system-design", ENG, "a new part"), ("4", "architecture", ENG, "two or more ways"), ("4", "debug", ENG, "cause is unclear"), ("4", "/build-check", GSTACK, "every run"),
    ("5", "code-review", ENG, "every run"), ("5", "/review", GSTACK, "every run"),
    ("8", "tech-debt", ENG, "every run"), ("8", "documentation", ENG, "usage changed"),
    ("9", "deploy-checklist", ENG, "every run"), ("9", "stakeholder-update", PM, "others must know"), ("9", "/gstack-ship", GSTACK, "every run"),
    ("Self-improvement", "incident-response", ENG, "a bug reached main")]
COLOURS = {"pm": PM, "eng": ENG, "gs": GSTACK}  # the dot of a skill in the picture
NONE_HERE = {"3": "No skill here. This is your decision.", "6": "No skill here. This is your decision.", "7": "Then debug finds the cause at step 4."}
SVG = "{http://www.w3.org/2000/svg}"


def skills_at(step):
    return [name for where, name, _whose, _when in SKILLS if where == str(step)]


def found_line(step, **other):
    """The line of a made-up report on the skills of a step. A name with another word than usual stands in `other`, with _ for - and without /."""
    return "; ".join(f"{name}: {other.get(name.strip('/').replace('-', '_'), f'found-{name.strip("/")}')}" for name in skills_at(step))


def made_up(step, done=None):
    """A report at a step, with facts and skills at every step before it."""
    text = read("runs/TEMPLATE.md")
    text = re.sub(r"(?m)^- \*\*Now at:\*\* .*$", f"- **Now at:** {step}", text).replace("<name of the run>", "a-made-up-run")
    text = re.sub(r"(?m)^- \*\*Needs Charlie:\*\* .*$", "- **Needs Charlie:** needs-one", text)
    for n in range(1, 10):
        body = re.search(rf"(?ms)^## Step {n}\. .*?(?=^## |\Z)", text)[0]
        new = re.sub(r"(?m)^- \*\*In short:\*\* .*$", f"- **In short:** fact-{n}-a; fact-{n}-b", body)
        new = re.sub(r"(?m)^- \*\*Skills:\*\* .*$", lambda _old: f"- **Skills:** {(done or {}).get(n, found_line(n))}", new)
        text = text.replace(body, new)
    return text


def skills_reason(text):
    """Shipping, 3: the rules name the skills that Charlie said yes to, no run leaves a step before its report says what each one found, and the page shows it."""
    about, script = section(text, "The tools inside the steps"), load_script("run.py")
    if not hasattr(script, "skills"):
        return "the script does not know the skills of the steps"
    listed = [(where if not where[0].isdigit() else where[0], name, whose, when) for where, name, whose, when, _gives in script.skills()]
    if wrong := sorted(set(listed) ^ set(SKILLS)):
        return f"the rules do not name the skills that Charlie said yes to, each at its step: {wrong[0]}"
    if len(listed) != len(SKILLS) or [row for row in script.skills() if not row[4]]:
        return "a skill is listed twice, or the rules do not say what it gives"
    for words in ("by itself, without asking", "decides nothing for Charlie", "no document of its own", "reads its file and follows it", "What `stakeholder-update` writes goes to nobody without Charlie's word", "waits as an issue"):
        if words not in about:
            return f"PRINCIPLES.md does not say about the skills: {words}"
    if "`Skills`" not in read("CLAUDE.md") or "python run.py skills" not in read("CLAUDE.md"):
        return "a new session is not told where the report names the skills, or how to see which ones a step has"
    form = {n: re.search(rf"(?ms)^## Step {n}\. .*?(?=^## |\Z)", read("runs/TEMPLATE.md"))[0] for n in range(1, 10)}
    for n, body in form.items():
        if ("- **Skills:**" in body) != bool(skills_at(n)) or [name for name in skills_at(n) if f"{name}: " not in field(body, "Skills")]:
            return f"the template has no place at step {n} for its skills, or has one where there is none"
    for n in (1, 2, 4, 5, 8, 9):
        whole, first = made_up("Step 9. Ship"), skills_at(n)[0]
        always = next((name for where, name, _whose, when in SKILLS if where == str(n) and when == "every run"), None)
        skipped = made_up("Step 9. Ship", {n: "; ".join(f"{name}: {'Not run, a fault came first' if name == always else 'found-it'}" for name in skills_at(n))})
        if always and (not script.unsaid(skipped, str(n)) or script.unsaid(skipped, str(n), True)):
            return f"a run may go on from step {n} without the skill of every run, or may not go back before it ran"
        key = first.strip("/").replace("-", "_")
        for good in (found_line(n), f"Pass 1: nothing | Pass 2: {found_line(n)}", *([] if always == first else [found_line(n, **{key: "not run, there was no need"})])):
            if why := script.unsaid(made_up("Step 9. Ship", {n: good}), str(n)):
                return f"a report that says what each skill of step {n} found is refused: {why}"
        for bad, what in (("; ".join(found_line(n).split("; ")[1:]) or "-", "leaves one out"), ("-", "says nothing"), ("None", "says none"), (found_line(n, **{key: "not run"}), "does not say why one did not run"), (found_line(n, **{key: "Not run."}), "does not say why one did not run"), (found_line(n, **{key: "found ..., or not run, and why"}), "still has the words of the form"), *((found_line(n, **{key: other}), f"says in other words that one did not run: {other}") for other in ("skipped, no time", "did not run, no time", "was not run, no time", "could not be called", "none", "n/a", "not yet", "two gaps", "found", "Found.")), (found_line(n, **{key: "<two gaps>"}), "still has a place to fill in"), (found_line(n, **{key: " "}), "names one without a word"),
                          (f"{found_line(n)}; made-up-skill: found-more", "names one that is not of this step"), (f"Pass 1: {found_line(n)} | Pass 2: -", "says nothing about the last pass"), (f"{found_line(n)}; {found_line(n)}", "names one twice")):
            if not script.unsaid(made_up("Step 9. Ship", {n: bad}), str(n)):
                return f"a run may leave step {n} although its report {what}"
        own = re.search(rf"(?ms)^## Step {n}\. .*?(?=^## |\Z)", whole)[0]
        left = lambda words: whole.replace(own, re.sub(r"(?m)^- \*\*Skills:\*\* .*", "- **Skills:** -", own).replace(f"fact-{n}-a; fact-{n}-b", words))
        if script.unsaid(left('Skipped, Charlie said "go on without it"'), str(n)) or not script.unsaid(left("Skipped, no time"), str(n)):
            return f"at step {n}, which Charlie skipped, the report has to say what the skills found, or a step is skipped without his words"
        if not script.unsaid(whole.replace(own, re.sub(r"(?m)^- \*\*Skills:\*\* .*\n", "", own)), str(n)):
            return f"a run may leave step {n} although its report has no place for the skills there"
        if script.unsaid(re.sub(r"(?m)^- \*\*Skills:\*\* .*\n", "", whole), str(n)):
            return "a run from before the skills is held to them"
    if not script.unsaid(made_up("Step 9. Ship").replace("fact-3-a", "Skipped, no time"), "3"):
        return "the yes is skipped without Charlie's words"
    if script.unsaid(made_up("Step 9. Ship"), "3") or not script.unsaid(made_up("Step 9. Ship").replace("- **In short:** fact-3-a", "- **Skills:** write-spec: found a yes\n- **In short:** fact-3-a"), "3"):
        return "a skill may take part in Charlie's decision at step 3"
    html = load_page().build(made_up("Step 5. Evidence"))
    for n in (1, 2, 4, 5):  # at the step where the run is now, too
        if [name for name in skills_at(n) if f"found-{name.strip('/')}" not in card(html, n)]:
            return f"the page does not show at step {n} what its skills found"
    page, twice = load_page(), made_up("Step 5. Evidence", {4: f"Pass 1: {found_line(4, debug='found-once')} | Pass 2: {found_line(4)}"})
    newer = page.build(twice.replace("found-testing-strategy", "found-more"), before=page.snapshot(twice))
    if "found-once" not in card(newer, 4) or '<li class="new">testing-strategy: found-more</li>' not in card(newer, 4) or '<li class="new">debug' in card(newer, 4) or "Nothing in the steps" in newer:
        return "the page does not mark what a skill found since the last time, or shows only the last pass"
    for path in reports():
        report = path.read_text(encoding="utf-8")
        if path.name == "TEMPLATE.md" or not new_rules(path.name, SKILLS_RUN):
            continue
        for n in range(1, min(at_step(report), 10)):
            body = (step_bodies(report)[0] or {}).get(n, "")
            if skills_at(n) and "- **Skills:**" not in body:
                return f"{path.name}: step {n} does not name its skills"
            if why := script.unsaid(report, str(n)):
                return f"{path.name}: {why}"
    return None


def chat_of(script, report, step):
    """What the script prints when a run moves to a step."""
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        script.main(["step", step, str(report)])
    return out.getvalue()


def k_chat(text):
    """Skills and messages, 1: the script prints the words for the chat each time a run comes to another step."""
    about, script, page = section(text, "The tools inside the steps"), load_script("run.py"), load_page()
    for words in ("at most three short lines", "sends these lines in the chat", "at each step, also one that goes back"):
        if words not in about:
            return f"PRINCIPLES.md does not say about the chat: {words}"
    if "Send the lines that it prints for the chat" not in read("CLAUDE.md"):
        return "a new session is not told to send the lines for the chat at every step"
    if not hasattr(script, "message"):
        return "the script has no words for the chat"
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        report = Path(folder) / "runs" / "2026-01-02-a.md"
        report.parent.mkdir()
        subprocess.run(["git", "init", "-q", folder], check=True)  # as in a real repo, so that the rules on leaving a step hold
        for name, words in (("user.name", "a"), ("user.email", "1+a@users.noreply.github.com")):
            subprocess.run(["git", "-C", folder, "config", name, words], check=True)
        script.adoption().first_of = lambda _folder: folder  # the made-up repo counts as the one of the script
        fill = lambda step, **more: report.write_text(re.sub(r'(?ms)(^## Step 3\..*?What happened:\*\* )[^\n]*', r'\1"yes, build"', made_up(step, **more)).replace("| <the idea or the bug, in a few plain words> |", "| idea |").replace(
            '| <A part is missing: promise 1; The words don\'t fit: promise 1; Two say the same: promise 1; No promise: promise 1; or Not sure> |', "| A part is missing: promise 1 |").replace("## Test cases that go or change\n", f"## Test cases that go or change\n\n{script.STAYS}\n"), encoding="utf-8")
        fill("Step 1. Goal")
        first = [line for line in chat_of(script, report, "1").splitlines() if not line.startswith("{")]
        if not first or "made-up-run" not in first[0] or len(first) > 3:
            return f"the first step of a run has no words for the chat: {first}"
        seen = {}
        for n, name in list(script.STEPS.items())[1:6] + [("7", "Correction"), ("4", "Build"), ("5", "Evidence"), ("6", "Real run"), ("8", "Clean-up"), ("9", "Ship"), ("finished", "")]:
            before = script.last_step(script.read_log(script.log_of(report)))
            if n == "6":  # another question than at step 3
                report.write_text(report.read_text(encoding="utf-8").replace("needs-one", "needs-two"), encoding="utf-8")
            lines = [line for line in chat_of(script, report, n).splitlines() if line and not line.startswith("{")]
            now = report.read_text(encoding="utf-8")
            if len(lines) != 3 or max(map(len, lines)) > script.LONGEST:
                return f"at step {n} the words for the chat are not three short lines: {lines}"
            if not lines[0].startswith(page.opening(now)):
                return f"the words for the chat do not open with the line of the page: {lines[0]}"
            if [skill for skill in skills_at(n) if skill not in lines[0]]:
                return f"the words for the chat do not say which skills step {n} will use: {lines[0]}"
            if n in ("3", "6") and ("needs-one" if n == "3" else "needs-two") not in lines[0]:
                return f"at step {n} the words for the chat do not say what it needs from Charlie"
            if [word for word in (f"{before}, {script.STEPS[before]}", f"fact-{before}-a", f"fact-{before}-b", *(f"{skill}: found-{skill.strip('/')}" for skill in skills_at(before))) if word not in lines[1]]:
                return f"the words for the chat do not say what was done at step {before} and what each skill found: {lines[1]}"
            if not re.match(r"Next: .*step \d" if n != "finished" else "Next: .*next run", lines[2]) or "roadmap-update" in lines[2]:
                return f"the words for the chat do not say what comes after step {n}: {lines[-1]}"
            seen[n] = lines
            if n == "7":  # a second pass says what was done then, and not the old words again
                text = report.read_text(encoding="utf-8")
                chat_of(script, report, "4")
                if not refused(script.main, ["step", "5", str(report)]):
                    return "after a way back the script takes the words of the first pass for those of the second"
                script.log_of(report).write_text("".join(f"{line}\n" for line in script.log_of(report).read_text(encoding="utf-8").splitlines()[:-1]), encoding="utf-8")
                for step in (4, 5, 6):
                    part = re.search(rf"(?ms)^## Step {step}\. .*?(?=^## )", text)[0]
                    text = text.replace(part, re.sub(r"(?m)^- \*\*(In short|Skills):\*\* (.*)$", r"- **\1:** Pass 1: old-words | Pass 2: \2", part))
                report.write_text(text, encoding="utf-8")
        if "step 8" not in seen["6"][2] or "step 7" not in seen["6"][2] or "step 2" not in seen["7"][2]:
            return "the words for the chat do not say where the run goes after Charlie's verdict"
        told = script.message(made_up("Step 6. Real run").replace("needs-one", "needs-one " * 90), "6", "5", "another-repo").splitlines()
        if "in another-repo" not in told[0] or len(told) != 3 or len(told[0]) > script.LONGEST or "the rest is on the page" not in told[0]:
            return f"the words for the chat leave out the repo, or cut a long question without saying so: {told[0]}"
        def again(**more):
            """The run stands at step 4, and its log has only that."""
            fill("Step 4. Build", **more)
            script.log_of(report).write_text('{"at": "2026-01-02T10:00:00+00:00", "step": "4", "turn": "Claude", "steps": 9}\n', encoding="utf-8")
        again()  # 1: no step is jumped over
        if "step 5" not in refused(script.main, ["step", "6", str(report)]):
            return "the script lets a run jump over a step"
        report.write_text(report.read_text(encoding="utf-8").replace("fact-5-a; fact-5-b", "Skipped, no time"), encoding="utf-8")
        if "his words" not in refused(script.main, ["step", "6", str(report)]):
            return "the script lets a run skip a step without Charlie's words"
        report.write_text(report.read_text(encoding="utf-8").replace("Skipped, no time", 'Skipped, Charlie said "go on without it"'), encoding="utf-8")
        if said := refused(script.main, ["step", "6", str(report)]):
            return f"a step that Charlie skipped stops the run: {said}"
        line = lambda step, **more: json.dumps({"at": "2026-01-02T10:00:00+00:00", "step": step, "turn": "Charlie" if step in "1367" else "Claude", "steps": 9, **more}) + "\n"
        script.log_of(report).write_text("".join(map(line, "46")) + line("7"), encoding="utf-8")
        if "step 4 or step 2" not in refused(script.main, ["step", "8", str(report)]):
            return "the script lets a run go on to the clean-up after Charlie said that it is not right"
        script.log_of(report).write_text("".join(map(line, "4674")), encoding="utf-8")
        text = report.read_text(encoding="utf-8").replace("fact-4-a; fact-4-b", "Pass 1: old | Pass 2: new").replace("**Skills:** testing", "**Skills:** Pass 2: testing")
        report.write_text(text, encoding="utf-8")
        if "step 5" not in refused(script.main, ["step", "6", str(report)]):
            return "a step that Charlie skipped once is skipped again after a way back"
        script.log_of(report).write_text("".join(map(line, "46745")), encoding="utf-8")
        report.write_text(text.replace('Skipped, Charlie said "go on without it"', 'Pass 1: Skipped, Charlie said "go on without it" | Pass 2: done').replace("**Skills:** code-review", "**Skills:** Pass 2: code-review"), encoding="utf-8")
        if said := refused(script.main, ["step", "6", str(report)]):
            return f"a run cannot go on from a step that was skipped in the first pass: {said}"
        for empty in ("Nothing", "Nothing now. The decisions are answered.", "nothing yet", "None.", "waiting for step 5", "-", "<what Charlie has to answer>"):  # 6: a stop says what it needs
            again()
            script.log_of(report).write_text(script.log_of(report).read_text(encoding="utf-8").replace('"4"', '"5"'), encoding="utf-8")
            report.write_text(report.read_text(encoding="utf-8").replace("needs-one", empty), encoding="utf-8")
            if "Needs Charlie" not in refused(script.main, ["step", "6", str(report)]):
                return f"a run may stop for Charlie without saying what it needs: {empty}"
        again()
        script.log_of(report).write_text(line("3", asks="needs-one") + line("5"), encoding="utf-8")
        if "the same words" not in refused(script.main, ["step", "6", str(report)]):
            return "at step 6 a run asks Charlie again what it asked at step 3"
        again()
        chat_of(script, report, "5"), chat_of(script, report, "6")
        if script.read_log(script.log_of(report))[-1].get("asks") != "needs-one":
            return "the log does not keep what a run asked Charlie"
        quoted = made_up("Step 5. Evidence", {4: found_line(4, debug='found "x; y | z" there')}).replace("fact-4-a; fact-4-b", 'fact-4-a; they said "a | b; c"')  # 8: the same words as on the page
        if script.unsaid(quoted, "4") or 'they said "a | b; c"' not in script.what_was_done(quoted, "4") or 'debug: found "x; y | z" there' not in script.what_was_done(quoted, "4"):
            return "the words for the chat cut a quote that the page shows whole"
        again()  # 5: a limit ends the work at the next step
        subprocess.run(["git", "-C", folder, "switch", "-q", "-c", f"run/{report.stem}"], check=True)
        rules = script.rules
        script.rules = lambda: rules() | {script.TRIES: (0, "times", script.HARD)}
        lines = [line for line in chat_of(script, report, "5").splitlines() if line.startswith(("Run: ", "Done: ", "Next: "))]
        script.rules = rules
        if len(lines) != 3 or "Aborted at step 5" not in lines[0] or script.TRIES not in lines[0] or "Skills:" in lines[0] or "your answer" not in lines[2] or "step 6" in lines[2]:
            return f"the words for the chat do not say that a run was aborted, why, and that it needs Charlie's answer: {lines}"
        fill("Step 4. Build", done={4: found_line(4, debug="not run, every cause was clear")})
        script.append(report, [{"at": "2026-01-02T10:00:00+00:00", "step": "4", "turn": "Claude", "steps": 9}]) if script.log_of(report).unlink() is None else None
        lines = chat_of(script, report, "5").splitlines()
        if "debug" in " ".join(lines[1:]):
            return "the words for the chat name a skill that did not run"
        for bad, what in (({4: "-"}, "a step without a word on its skills"), ({4: found_line(4, debug="found " + "long " * 120)}, "a long text")):
            fill("Step 4. Build", **{"done": bad})
            script.log_of(report).unlink()
            script.append(report, [{"at": "2026-01-02T10:00:00+00:00", "step": "4", "turn": "Claude", "steps": 9}])
            kept = script.log_of(report).read_text(encoding="utf-8")
            if not refused(script.main, ["step", "5", str(report)]) or script.log_of(report).read_text(encoding="utf-8") != kept:
                return f"the script lets a run go on with {what}"
        fill("Step 4. Build")
        report.write_text(report.read_text(encoding="utf-8").replace("fact-4-a; fact-4-b", "-"), encoding="utf-8")
        if not refused(script.main, ["step", "5", str(report)]):
            return "the script lets a run go on without a word on what was done"
    return in_a_repo(opened, load_script("run.py"))


def opened(home, script):
    """4: a run that is opened says at once that it stands at step 1, and which skills it will use."""
    home = a_repo(home, script)
    (home / "runs" / "TEMPLATE.md").write_text(read("runs/TEMPLATE.md"), encoding="utf-8")
    git_at(home, "add", "-A")
    git_at(home, "commit", "-q", "-m", "the form with the skills")
    git_at(home, "update-ref", "refs/remotes/origin/main", "HEAD")
    with contextlib.redirect_stdout(io.StringIO()) as out:
        script.open_run("one", "One")
    if "Run: One. Now at step 1 of 9, Goal. Skills: " not in out.getvalue() or "Next: step 2" not in out.getvalue():
        return "a run that is opened has no words for the chat"
    return None


def k_offer(text):
    """Skills and messages, 2: outside the nine steps the script only names the skills, and the rules say that one runs on Charlie's word."""
    about, script = section(text, "The tools inside the steps"), load_script("run.py")
    for words in ("only after Charlie's word", "does not offer them again until the next run is chosen", "never by itself"):
        if words not in about:
            return f"PRINCIPLES.md does not say about the skills outside the nine steps: {words}"
    if 'python run.py skills "Next run"' not in read("CLAUDE.md") or 'python run.py skills "Self-improvement"' not in read("CLAUDE.md"):
        return "a new session is not told how to offer the skills"
    for where in ("Next run", "Status", "Self-improvement", "4"):
        fits = ["standup"] if where == "Status" else [name for name in skills_at(where) if name != "standup"]  # that one is for when Charlie asks how it stands
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            script.main(["skills", where])
        lines = [line for line in out.getvalue().splitlines() if line.startswith("- ")]
        gives = {row[1]: row[4] for row in script.skills()}
        if [re.match(r"- (\S+) ", line)[1] for line in lines] != fits or [name for name, line in zip(fits, lines) if gives[name] not in line]:
            return f"the script does not say which skills fit here and what each gives: {where}"
        if ("only after Charlie's word" in out.getvalue()) != (where != "4"):
            return f"the script does not say whether a skill waits for Charlie's word: {where}"
    if not refused(script.main, ["skills", "Nowhere"]):
        return "the script offers skills at a place that is not there"
    merger = load_script("test.py")
    for other in (None, "another-repo"):  # in core and in the repo of another run
        out, merger.other_repo = io.StringIO(), lambda _root, other=other: other
        merger.load_script = lambda name: SimpleNamespace(planned=lambda: [], offer=load_script(name).offer)
        with contextlib.redirect_stdout(out):
            merger.after_merge()
        if out.getvalue().count("- roadmap-update ") != 1 or "only after Charlie's word" not in out.getvalue():
            return "after a merge nobody offers the skills for the next run, or not once"
    return None


def drawn_reason():
    """The principles file, 2: the picture shows each skill beside its step, with when it runs and whose it is, and the flowchart under it says the same."""
    loop, drawn = read("human-doc/2-the-loop.md"), ElementTree.fromstring(read("human-doc/loop.svg"))
    boxes = []  # the name of a step or a part, and from where to where it goes down the picture
    for box in drawn.iter(f"{SVG}g"):
        if box.get("class") in ("you", "claude", "part") and box.findall(f"{SVG}text"):
            name, rect = box.find(f"{SVG}text").text, box.find(f"{SVG}rect")
            boxes.append((name.split(" ")[0] if name[0].isdigit() else name.split(",")[0], float(rect.get("y")), float(rect.get("y")) + float(rect.get("height"))))
    beside = lambda y: next((name for name, top, end in boxes if top <= y <= end), None)
    shown = []
    for skill in drawn.iter(f"{SVG}g"):
        if skill.get("class") in COLOURS and skill.findall(f"{SVG}text"):
            words, dot = [(one.text, float(one.get("y"))) for one in skill.findall(f"{SVG}text")], float(skill.find(f"{SVG}circle").get("cy"))
            if len(words) != 2 or {y for _text, y in words} != {dot}:
                return f"a skill in the picture does not stand in one line with its dot and its words: {words}"
            shown.append((beside(dot), words[0][0], COLOURS[skill.get("class")], words[1][0]))
    if wrong := sorted(set(shown) ^ set(SKILLS), key=str):
        return f"the picture of the loop does not show the skills that Claude uses, each beside its step: {wrong[0]}"
    if len(shown) != len(SKILLS):
        return "the picture of the loop shows a skill twice"
    legend = [(mark.get("class"), after.text) for mark, after in zip(drawn, list(drawn)[1:]) if mark.tag == f"{SVG}g" and mark.get("class") in COLOURS and not mark.findall(f"{SVG}text")]
    if legend != list(COLOURS.items()):
        return f"the picture of the loop does not say whose skills a colour means: {legend}"
    for step, words in NONE_HERE.items():
        if [beside(float(one.get("y"))) for one in drawn.iter(f"{SVG}text") if one.text == words].count(step) != 1:
            return f"the picture of the loop does not say at step {step}: {words}"
    ends = [float(part) for part in drawn.get("viewBox").split()][2:]
    if [one.text for one in drawn.iter(f"{SVG}text") if not (0 < float(one.get("x")) < ends[0] and 0 < float(one.get("y")) < ends[1])]:
        return "a word stands outside the picture of the loop"
    loose = [one.text for one in drawn.findall(f"{SVG}text")]
    if sorted(loose) != sorted(["You", "Claude", *COLOURS.values(), *NONE_HERE.values(), *LABELS]):
        return f"the picture of the loop says something that belongs to no step: {loose}"
    chart = flowchart("")
    if strange := [line for line in chart.splitlines() if line.strip() and not re.fullmatch(r'flowchart TD|\s*(subgraph [A-Z]+|end|\w+\["[^"]+"\]|\w+ (-->|-- "[^"]+" -->|-\.->|-\. "[^"]+" \.->) \w+)', line)]:
        return f"a line of the flowchart is neither a box nor an arrow that the checks read: {strange[0].strip()}"
    nodes = {re.match(r"Step (\d)|[^:,]+", words)[1] or re.match(r"[^:,]+", words)[0]: re.split(", |<br/>", words.partition("<br/>")[2]) for _name, words in re.findall(r'(?m)^\s*(\w+)\["([^"]+)"\]$', chart)}
    if {where: [name for name in names if name] for where, names in nodes.items()} != {where: skills_at(where) for where in [*map(str, range(1, 10)), "Next run", "Self-improvement"]}:
        return f"the flowchart does not show the same skills at each step as the picture: {nodes}"
    ids = dict(re.findall(r'(?m)^\s*(\w+)\["(?:Step )?(\d|Next run|Self-improvement)', chart))
    ways = sorted((ids.get(start), ids.get(end)) for start, end in re.findall(r"(?m)^\s*(\w+) -[-.][^\n]*> (\w+)$", chart))
    if wrong := sorted({*ways} ^ {tuple(name.split(",")[0] for name in way) for way in WAYS}, key=str):
        return f"the flowchart does not have the same arrows as the picture: {wrong}"
    for words in ("without asking", "only offers them", "in at most three short lines", "At steps 3, 6 and 7 there is none"):
        if words not in section(loop, "The skills"):
            return f"the file on the loop does not say about the skills: {words}"
    return None
