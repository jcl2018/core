"""The checks on the limits for this computer. `test.py` loads this file and runs one check for each promise.

The measurements and the clock are made up, so nothing waits for real; one short look measures the real computer.
"""
import ctypes
import itertools
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timedelta
from pathlib import Path
from types import SimpleNamespace

# given by test.py: the folder under test, how to load a script and read a file from it, a made-up repo, and what a script or the page then says
ROOT = load_script = read = side = in_made_up_repo = named_report = rails_reason = made_up_limits = refused = said = view = None
FREE, NORMAL, LOWER = (50, 50), 0x20, 0x4000  # a made-up measurement with room, and two of the priorities of Windows


def m_limits(_text):
    machine = load_script("machine.py")
    if machine is None:
        return "there is no machine.py that measures this computer"
    if round(machine.busy((1000, 2000, 500), (1060, 2070, 530))) != 40:  # 100 passed, 60 of them idle; the second number holds the idle time too
        return "the processor in use is not worked out from the idle time and all the time that passed"
    asked = []
    if sys.platform == "win32":
        used = machine.measure(lambda seconds: (asked.append(seconds), time.sleep(0.1)))
        if len(used) != 2 or not 0 <= used[0] <= 100 or not 1 < used[1] < 100 or sum(asked) < 1:
            return f"this computer is measured as {used}, over {sum(asked)} seconds"
    real, sys.platform = sys.platform, "another system"
    try:
        return f"on another system it guesses: {machine.measure(lambda seconds: None)}"
    except OSError as fault:
        if "cannot measure" not in str(fault):
            return f"on another system it does not say plainly that it cannot measure: {fault}"
    finally:
        sys.platform = real
    run, rules = load_script("run.py"), read("human-doc/3-guardrails.md")
    for name in machine.NAMES:
        found = re.search(rf"(?m)^\| {name} \| (\d+) % \| Hard limit \|[^|\n]*\|([^|\n]*)\|$", rules)
        if not found or "waits" not in found.group(2) or name not in run.COUNTED or run.limits()[name] != int(found.group(1)):
            return f"the guardrails have no line that a script reads and that lets heavy work wait: {name}"
        if rails_reason(rules, run.COUNTED) or not rails_reason(rules.replace(f"| {name} | {found.group(1)} % | ", f"| {name} | {int(found.group(1)) + 1} % | ", 1), run.COUNTED):
            return f"the number is not the last one that Charlie gave, or another number is not caught: {name}"
    return None if tuple(run.computer().NAMES) == tuple(run.RESOURCES) == tuple(machine.NAMES) else "run.py and machine.py do not name the same two numbers"


def waited(machine, levels, limits=(90, 90)):
    """Wait in made-up time, where each measurement takes one second: the seconds waited, what was told, and the seconds that passed."""
    now, told, levels = [1000], [], itertools.chain(levels, itertools.repeat(FREE, 50))

    def sleep(seconds):
        now[0] += seconds

    def measure(sleep):
        sleep(1)
        return next(levels)
    result = machine.wait_for_room(limits, lambda full, since: told.append((full, since)), measure, lambda: now[0], sleep)
    return result, told, now[0] - 1000


def m_waits(_text):
    machine = load_script("machine.py")
    if machine is None:
        return "there is no machine.py that waits for room"
    processor, memory = machine.NAMES
    for what, levels, limits, wanted in (
            ("with room at the first look", [(89.9, 89.9)], (90, 90), (0, [], 1)),
            ("with the processor at its limit", [(90, 50)], (90, 90), (11, [([processor], 1000)], 11)),
            ("with the memory at its limit", [(50, 90)], (90, 90), (11, [([memory], 1000)], 11)),
            ("with other limits, first both reached and then one", [(70, 41)] + [(59, 40)] * 50 + [(59, 39)] * 10, (60, 40), (61, [([processor, memory], 1000)], 61)),
            ("when nine free seconds are followed by a full one", [(95, 50)] + [FREE] * 9 + [(50, 95)], (90, 90), (21, [([processor], 1000)], 21)),
            ("after a full hour", [(100, 50)] * 3600, (90, 90), (3610, [([processor], 1000)], 3610))):
        got = waited(machine, levels, limits)
        if got != wanted:
            return f"{what} it waited, told and took {got}, and should have {wanted}"
    with tempfile.TemporaryDirectory() as folder:  # the test command asks first, and not when it is given a copy, as breaks.py does
        home = Path(folder)
        (home / "tests").mkdir()
        for name in ("test.py", "tests/machine.py", "tests/adopt.py", "tests/control.py"):
            shutil.copy(ROOT / name, home / name)
        (home / "run.py").write_text("def room(what, *more):\n    print('asked for', what)\n    open('asked.txt', 'a').write(what)\n", encoding="utf-8")
        alone, merge = (subprocess.run([sys.executable, "test.py", *words], cwd=home, capture_output=True, text=True, encoding="utf-8").stdout for words in ((), ("merge",)))
        asked = (home / "asked.txt").read_text(encoding="utf-8") if (home / "asked.txt").exists() else ""
        copy = load_script("test.py").blocked(home)
        again = (home / "asked.txt").read_text(encoding="utf-8") if asked else ""
    if not alone.startswith("asked for all checks"):
        return "a run of all checks does not ask for room first"
    if not merge.startswith("asked for") or again != asked:
        return "the merge does not ask for room itself, on the screen, or the checks it starts ask once more where nobody sees it"
    if "promises pass" not in (copy or ""):
        return f"the checks on a copy do not run: {copy}"
    table = read("TESTED.md")
    calls = planted(machine)[0]
    if read("TESTED.md") != table:
        return "a check writes into the real table of what is tested"
    if calls[:3] != ["room for the planted faults", "all checks once", "the faults"]:
        return f"the planted faults do not ask for room first: {calls}"
    asked, script = [], load_script("run.py")
    script.room = lambda *words: asked.append(words)
    script.main(["room", "a new builder", "x.md"])
    if asked != [("a new builder", "x.md")] or not all(words in read("CLAUDE.md") for words in ('python run.py room "the browser"', '"a new builder"')):
        return "there is no command that asks for room for the browser and for a new builder, or CLAUDE.md does not name it"
    return None


def planted(machine):
    """What the script with the planted faults does, in order, up to the moment it tries them, and what it says about room for another one."""
    script, calls = load_script("breaks.py"), []
    levels, others = iter([(95, 50), (50, 95), FREE, FREE]), iter([[], [], ["the browser"], [], []])
    computer = SimpleNamespace(full=machine.full, measure=lambda: next(levels), NAMES=machine.NAMES)
    stand_in = SimpleNamespace(GROUPS=[], open_findings=list, repo=lambda: "a/b", computer=lambda: computer, allowed=lambda: [90, 90], is_full=lambda: False, waits=lambda: next(others), room=lambda what: calls.append(f"room for {what}"))

    def try_all(faults, _names, _machine, room):
        calls.extend(["the faults" if faults is script.BREAKS else "other faults", [room() for _look in range(4)]])
        sys.exit("far enough")
    script.load, script.run, script.try_all = lambda _name: stand_in, lambda _root: calls.append("all checks once"), try_all
    kept = sys.stdout
    with tempfile.TemporaryDirectory() as folder:  # not in this repo: the pass writes into its table
        script.ROOT, script.tests_now = Path(folder), lambda _root: ""
        refused(lambda: script.main() if hasattr(sys.stdout, "reconfigure") else (setattr(sys.stdout, "reconfigure", lambda **_more: None), script.main()))
    sys.stdout = kept
    return calls[:3], calls[3:]


def m_told(text):
    if "for room on this computer" not in side(text) or "does not count as work time" not in side(text):
        return "PRINCIPLES.md does not say that heavy work waits for room on this computer, and that this does not count as work time"
    return in_made_up_repo(waiting_run, load_script("run.py"))


def waiting_run(home, script):
    """A run whose work waits for the computer: what its log, its work time and the page say. The folder is a repo by name only, with other numbers than the real ones."""
    machine, page, asked = load_script("machine.py"), load_script("page.py"), []
    processor, memory = script.RESOURCES
    for name in (".git", "runs", "pages"):
        (home / name).mkdir()
    (home / "human-doc").mkdir(exist_ok=True)
    (home / "human-doc" / "3-guardrails.md").write_text(made_up_limits({"Work time in one run": "3 hours | Hard limit"}), encoding="utf-8")  # a hard limit on the time shows what counts as work, and what a line about waiting does
    mine, now = home / "runs" / "one.md", datetime.now().astimezone()
    mine.write_text(named_report("one", "Step 4. Build"), encoding="utf-8")
    script.ROOT, script.git = home, lambda *_words, **_more: "run/one"
    rows, last = lambda: script.read_log(script.log_of(mine)), lambda: rows()[-1]
    ago = lambda minutes, **row: {"at": (now - timedelta(minutes=minutes)).isoformat(), "step": "4", "turn": "Claude", "steps": 9, **row}
    logged = lambda *some: script.log_of(mine).write_text("".join(json.dumps(row) + "\n" for row in some), encoding="utf-8")

    def room(*full, what="all checks", during=lambda: None, fails=None):
        def wait_for_room(limits, tell, look):
            asked.append(list(limits))
            if fails:
                raise fails
            if full:
                tell(list(full), time.time())
                look(None)
                during()
        script.computer = lambda: SimpleNamespace(**{**vars(machine), "wait_for_room": wait_for_room, "measure": lambda _sleep: FREE})
        kept = script.computer
        script.room(what)
        script.computer = kept
    logged(ago(10))
    before = rows()
    room()
    if rows() != before or asked != [[80, 70]]:
        return f"the log grows although nothing waits, or the limits are not the ones of the guardrails: {asked}"
    stopped, kept = [], script.abort
    script.abort = lambda _report, line, _count: stopped.append((line, len(rows())))
    room(processor, during=lambda: [script.move(mine, "4", check="x", passed=False) for _try in range(int(script.limits()[script.TRIES]))])
    logged(ago(300))
    room(processor, during=lambda: script.main(["part", "1", "2", "x", str(mine)]))
    script.abort = kept
    if stopped != [(script.TRIES, 2 + int(script.limits()[script.TRIES])), (script.TIME, 3)]:
        return f"while a job waits, a try or a part that Claude logs is not held against the limits, or a line about waiting is: {stopped}"
    logged(ago(10))
    seen = []

    def meanwhile():
        look = lambda: seen.append((last()["turn"], last().get("waits"), last().get("full")))
        look()
        room(memory, what="the browser", during=look)
        look()
        room(what="a new builder")
        script.main(["part", "1", "2", "x", str(mine)])
        look()
        seen.append(len(script.waits()) if script.settled(mine, rows()) == rows() else "over")
    room(processor, during=meanwhile)
    if seen[0] != (script.COMPUTER, "all checks", [processor]) or script.COMPUTER in ("Claude", "Charlie") or last()["turn"] != "Claude" or {row["step"] for row in rows()} != {"4"}:
        return f"the log does not say what waits for the computer and why, and then that the work goes on: {seen}, {last()}"
    if seen[3][0] != "Claude":
        return f"what Claude does while a job waits in the background does not count as work from the line it logs: {seen[3]}"
    if seen[1:] != [(script.COMPUTER, "all checks, the browser", [processor, memory]), seen[0], ("Claude", *seen[0][1:]), 1] or script.waits():
        return f"while one of two jobs still waits, the log says that the work goes on, or not what waits: {seen[1:]}"
    hour = [ago(80), ago(70, turn=script.COMPUTER, waits="all checks", full=[processor]), ago(10)]
    if round(60 * script.counts(mine, hour, now)[script.TIME]) != 20:
        return "an hour of waiting for the computer counts as work time"
    html = page.status_part(hour[:2], now)
    if any(words not in html for words in ("Waiting for the computer", "all checks", processor, page.clock_time(now - timedelta(minutes=70)))) or "data-eta" in html:
        return "the page does not show what waits for the computer, why and since when, or still names a time at which it is done"
    beside = hour[:2] + [ago(30, waits="all checks", full=[processor])]
    if round(60 * script.worked(beside, now)) != 40 or "waits" in script.settled(mine, beside)[-1]:
        return "work beside a job that waits does not count until the next line, or that wait stays in the log after its program is gone"
    html = page.status_part(beside, now)
    if "Waiting for the computer" not in html or "not counted as work" in html:
        return "the page does not show a job that waits while Claude works, or says that this work does not count"
    ended = page.status_part(hour + [{"at": now.isoformat(), "step": "finished"}], now)
    if "20 min of Claude" not in ended or not re.search(r"1 h 00 min waiting for the computer", ended):
        return "a finished run does not say how long it waited for the computer"
    # a wait that was killed: its note is still there, last touched 50 minutes ago, and no program holds it any more
    note = home / "pages" / "waits-made-up.json"
    machine.hold(note, {"what": "all checks", "full": [processor], "since": now.isoformat(), "report": str(mine.resolve())}).close()
    os.utime(note, times=((now - timedelta(minutes=50)).timestamp(),) * 2)
    logged(*hour[:2])
    if script.waits() or round(60 * script.counts(mine, script.settled(mine, rows()), now)[script.TIME]) != 60:
        return "a wait that was killed goes on for good, or the work after it does not count"
    page.script = lambda name: {"run": script, "machine": SimpleNamespace(measure=lambda: (40.2, 35))}[name]
    page.__file__, page.folders, script.taken = str(home / "page.py"), lambda _root: {home.resolve(): "run/one"}, lambda _known: []
    said(page, str(mine))
    html = view((home / "pages" / "live.html").read_text(encoding="utf-8"), "one")
    if "Waiting for the computer" in html or not html:
        return "the page still says that work waits, although its program was killed"
    if re.findall(r'data-share="(\d+)"><b>(?:%s)</b><span>([\d.]+) <i>of \d+ %%' % "|".join(script.RESOURCES), html) != [("50", "40.2"), ("50", "35")]:
        return "the page of a run does not show how much of the processor and of the memory is in use next to its limit"
    before, page.script = rows(), lambda name: {"run": script, "machine": SimpleNamespace(measure=lambda: (100, 35))}[name]
    said(page, str(mine))
    html = view((home / "pages" / "live.html").read_text(encoding="utf-8"), "one")
    if 'data-line="Processor in use" data-share="100"' not in html or 'gbar hit" data-line="Processor' in html or rows() != before or set(script.RESOURCES) & set(script.counts(mine, before, now)):
        return "a full computer is shown as the end of the run, or counts among what can abort it"
    room(processor)
    if [row["turn"] for row in rows()] != ["Claude", script.COMPUTER, "Claude", script.COMPUTER, "Claude"] or abs(script.when(rows()[2]) - now + timedelta(minutes=50)) > timedelta(seconds=2) or list((home / "pages").glob("waits-*")):
        return "the end of a wait that was killed is not put in the log, or notes of waiting stay behind"
    logged(ago(300))
    room(processor)
    if [row["turn"] for row in rows()] != ["Claude", script.COMPUTER, "Claude"] or "aborted" in mine.read_text(encoding="utf-8"):
        return "a line about waiting aborts a run that is over its limit on time"
    for why, breaks in (("a folder that takes no lines", lambda: setattr(script, "append", fail)), ("a broken log", lambda: logged("no row"))):
        kept, went_on = script.append, []

        def fail(*_words):
            raise PermissionError("no lines here")
        breaks()
        told = said(SimpleNamespace(__name__="run.py", main=lambda: room(processor, during=lambda: went_on.append(1))))
        script.append = kept
        if not went_on or "could not be written" not in told or "without a look" in told:
            return f"with {why} the work does not go on waiting, or does not say that the log could not be written: {told}"
    logged(ago(10))
    if "cannot measure" not in said(SimpleNamespace(__name__="run.py", main=lambda: room(fails=OSError("cannot measure")))):
        return "on a computer that cannot be measured the work does not say so, or does not start"
    if "nothere.md" not in refused(script.main, ["room", "the browser", str(home / "runs" / "nothere.md")]):
        return "a report that does not exist is accepted in silence"
    job, clock = {"waits": "all checks", "full": [processor], "since": ago(121)["at"]}, lambda: datetime.now().astimezone()

    def quiet():
        """Claude logged a line while the job waits, and then nothing happened for two hours."""
        logged(ago(121), ago(120, **job))
        for path in home.rglob("*"):
            os.utime(path, times=((now - timedelta(minutes=120)).timestamp(),) * 2) if path.is_file() else None
    room(processor, during=quiet)
    if script.worked(rows(), clock()) > 0.1 or script.counts(mine, rows(), clock())[script.IDLE] < 119:
        return f"when a job gets its room, the 120 quiet minutes before it become work: {script.worked(rows(), clock()):.2f} hours"
    machine.hold(note, {"what": "all checks", "full": [processor], "since": now.isoformat(), "report": str(mine.resolve())}).close()
    quiet()
    os.utime(note, times=((now - timedelta(minutes=20)).timestamp(),) * 2)
    script.main(["part", "1", "2", "x", str(mine)])
    if not 0.3 < script.worked(rows(), clock()) < 0.45 or script.counts(mine, rows(), clock())[script.IDLE] < 99:
        return f"when a job that waited was killed, the quiet minutes before its end become work: {script.worked(rows(), clock()):.2f} hours"
    logged(ago(10), ago(5, step="6", turn="Charlie"))
    room(memory)
    return None if len(rows()) == 2 else "while a run waits for Charlie, waiting for the computer is written as somebody else's turn"


def tried(machine, answers, holds, workers=4, fails=None):
    """Try four made-up faults: what came back, and all that happened in order. A fault ends only after what it holds for has happened; the last answer about room is repeated."""
    order, answers = [], itertools.chain(answers, itertools.repeat(answers[-1], 1000))  # it ends, so that work that stands still fails and does not hang

    def room():
        answer = next(answers)
        order.append("room" if answer else "no room")
        if answer is None:
            raise OSError("cannot measure")
        return answer

    def attempt(fault):
        order.append(f"begin {fault}")
        for _look in range(1000):  # what never happens must not hold the check for good. Counted in looks and not in seconds, because a full computer can stop this program for many seconds
            if set(holds.get(fault, ())) <= set(order):
                break
            time.sleep(0.002)
        time.sleep(0.02)
        order.append(f"end {fault}")
        if fault == fails:
            raise LookupError(fault)
        return fault * 10
    try:
        return machine.side_by_side(range(4), attempt, room, workers), order
    except LookupError as fault:
        return f"failed at {fault}", order


def priority(new=None):
    here = ctypes.c_void_p(-1)
    return ctypes.windll.kernel32.SetPriorityClass(here, new) if new else ctypes.windll.kernel32.GetPriorityClass(here)


def m_side(_text):
    machine = load_script("machine.py")
    if machine is None:
        return "there is no machine.py that tries the faults side by side"
    steps = lambda order: [step for step in order if "room" not in step]
    in_turn = [f"{what} {fault}" for fault in range(4) for what in ("begin", "end")]
    results, order = tried(machine, [True, False], {0: ("no room", "end 1"), 1: ("begin 0",)})
    if results != [0, 10, 20, 30]:
        return f"the results are not the same as one after the other: {results}"
    if set(steps(order)[:2]) != {"begin 0", "begin 1"} or steps(order)[2:] != ["end 1", "end 0", *in_turn[4:]]:
        return f"with room for a second fault and then for none it went: {', '.join(order)}"
    for why, answer in (("without room", False), ("on a computer that cannot be measured", None)):
        results, order = tried(machine, [answer], {0: ("no room",)})
        if results != [0, 10, 20, 30] or steps(order) != in_turn:
            return f"{why} the faults are not tried one at a time: {', '.join(order)}"
    results, order = tried(machine, [True], {0: ("begin 2",), 1: ("begin 0",)}, workers=2)
    if results != [0, 10, 20, 30] or "room" not in order[order.index("end 1"):order.index("begin 2")]:
        return f"a fault starts without a new look at the computer: {', '.join(order)}"
    for fails in (0, 3):
        results, order = tried(machine, [False], {}, fails=fails)
        if results != f"failed at {fails}" or steps(order) != in_turn[:2 * fails + 2]:
            return f"when fault {fails} cannot be tried it goes on, or nobody hears of it: {results}"
    if sys.platform == "win32":
        before = priority()
        priority(NORMAL)  # also when this check itself runs under a planted fault, which already has the lower one
        try:
            ask = "import ctypes; print(ctypes.windll.kernel32.GetPriorityClass(ctypes.c_void_p(-1)))"
            told = machine.side_by_side([0], lambda _fault: subprocess.run([sys.executable, "-c", ask], capture_output=True, text=True).stdout.strip(), lambda: True)
            if told != [str(LOWER)] or priority() != NORMAL:
                return f"a program that tries a fault has the priority {told}, or this one does not get its own priority back"
        finally:
            priority(before)
    calls, room = planted(machine)
    if room != [[False, False, False, True]]:
        return f"another planted fault starts at one of the two limits, or while other heavy work waits: {calls + room}"
    script, copies, looks = load_script("breaks.py"), [], []
    if not {"machine.py"} <= set(script.TESTED_BY_THEM) or not {"tests/machine.py"} <= set(script.TESTS):
        return "breaks.py does not count machine.py and its checks"
    with tempfile.TemporaryDirectory() as folder:
        script.ROOT = Path(folder)
        (script.ROOT / "a.txt").write_text("word", encoding="utf-8")
        script.run_one = lambda copy, _name: (copies.append(copy), (copy / "a.txt").read_text(encoding="utf-8"))[1]
        faults = [("one", "x", script.swap("a.txt", "word", "first")), ("one", "y", script.swap("a.txt", "gone", "x")), ("two", "z", script.swap("a.txt", "word", "third"))]
        told = script.try_all(faults, {"one", "two"}, machine, lambda: looks.append(1) or True)
        if (told[0], told[2]) != ("first", "third") or not isinstance(told[1], LookupError) or len(set(copies)) != 2 or (script.ROOT / "a.txt").read_text(encoding="utf-8") != "word":
            return f"each fault is not tried on a copy of its own, or one that no longer fits stops the others: {told}"
        if len(looks) < 2:
            return "the look at the computer does not reach the place where the next fault starts"
        if "no longer exists: two" not in refused(script.try_all, faults, {"one"}, machine, lambda: True) or len(copies) != 2:
            return "faults are tried although one is aimed at a check that no longer exists"
    return None
