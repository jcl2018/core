"""The checks on the limits for this computer. `test.py` loads this file and runs one check for each promise.

The measurements and the clock are made up, so nothing waits for real; one short look measures the real computer.
"""
import ctypes
import itertools
import json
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
ROOT = load_script = read = side = in_made_up_repo = made_up_repo = rails_reason = refused = said = view = None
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
    run, rules = load_script("run.py"), read("GUARDRAILS.md")
    for name in machine.NAMES:
        found = re.search(rf"(?m)^\| {name} \| (\d+) % \|[^|\n]*\|([^|\n]*)\|$", rules)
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
        for name in ("test.py", "tests/machine.py"):
            shutil.copy(ROOT / name, home / name)
        (home / "run.py").write_text("import sys\ndef room(what):\n    print('asked for', what)\n", encoding="utf-8")
        alone, copy = (subprocess.run([sys.executable, str(home / "test.py"), *words], capture_output=True, text=True, encoding="utf-8").stdout for words in ((), (folder,)))
    if not alone.startswith("asked for all checks") or "asked for" in copy or "promises pass" not in copy:
        return "a run of all checks does not ask for room first, or the checks on a copy ask too"
    calls = planted(machine)[0]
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
    levels = iter([(95, 50), (50, 95), FREE])
    computer = SimpleNamespace(full=machine.full, measure=lambda: next(levels), NAMES=machine.NAMES)
    stand_in = SimpleNamespace(GROUPS=[], open_findings=list, repo=lambda: "a/b", computer=lambda: computer, allowed=lambda: [90, 90], room=lambda what: calls.append(f"room for {what}"))

    def try_all(faults, _names, _machine, room):
        calls.extend(["the faults" if faults is script.BREAKS else "other faults", [room(), room(), room()]])
        sys.exit("far enough")
    script.load, script.run, script.try_all = lambda _name: stand_in, lambda _root: calls.append("all checks once"), try_all
    kept = sys.stdout
    refused(lambda: script.main() if hasattr(sys.stdout, "reconfigure") else (setattr(sys.stdout, "reconfigure", lambda **_more: None), script.main()))
    sys.stdout = kept
    return calls[:3], calls[3:]


def m_told(text):
    if "for room on this computer" not in side(text) or "does not count as work time" not in side(text):
        return "PRINCIPLES.md does not say that heavy work waits for room on this computer, and that this does not count as work time"
    return in_made_up_repo(waiting_run, load_script("run.py"))


def waiting_run(home, script):
    """A run whose work waits for the computer: what its log, its work time and the page say."""
    home, asked = made_up_repo(home, script), []
    script.ROOT = script.open_run("one", "One")
    mine = next((script.ROOT / "runs").glob("*one.md"))
    rows, page = lambda: script.read_log(script.log_of(mine)), load_script("page.py")
    processor, memory = script.RESOURCES

    def room(*full, what="all checks", fails=None):
        def wait_for_room(limits, tell):
            asked.append(list(limits))
            if full:
                tell(list(full), 0)
            if fails:
                raise fails
        script.computer = lambda: SimpleNamespace(wait_for_room=wait_for_room)
        script.room(what)
        return rows()
    script.main(["step", "5", str(mine)])
    before = rows()
    if room() != before or asked != [[80, 70]]:
        return f"the log grows although nothing waits, or the limits are not the ones of the guardrails: {asked}"
    began, waits, after = room(processor)[-3:]
    if waits["turn"] in ("Claude", "Charlie") or (waits.get("waits"), waits.get("full")) != ("all checks", [processor]) or after["turn"] != "Claude" or {row["step"] for row in (waits, after)} != {"5"}:
        return f"the log does not say what waits for the computer and why, and then that the work goes on: {waits}, {after}"
    noon = datetime.now().astimezone() - timedelta(minutes=80)
    hour = [row | {"at": (noon + timedelta(minutes=passed)).isoformat()} for passed, row in ((0, began), (10, waits), (70, after))]
    if round(60 * script.counts(mine, hour, noon + timedelta(minutes=80))[0][1]) != 20:
        return "an hour of waiting for the computer counts as work time"
    html = page.status_part(hour[:2], noon + timedelta(minutes=40))
    if any(words not in html for words in ("Waiting for the computer", "all checks", processor, page.clock_time(noon + timedelta(minutes=10)))) or "data-eta" in html:
        return "the page does not show what waits for the computer, why and since when, or still names a time at which it is done"
    ended = page.status_part(hour + [{"at": (noon + timedelta(minutes=80)).isoformat(), "step": "finished"}], noon)
    if "20 min of Claude" not in ended or not re.search(r"1 h 00 min waiting for the computer", ended):
        return "a finished run does not say how long it waited for the computer"
    script.log_of(mine).write_text("".join(json.dumps(row) + "\n" for row in hour[:2]), encoding="utf-8")
    if room()[-1]["turn"] != "Claude":
        return "when the waiting is broken off, the run waits in its log for good"
    if "cannot measure" not in said(SimpleNamespace(__name__="run.py", main=lambda: room(fails=OSError("cannot measure")))):
        return "on a computer that cannot be measured the work does not say so, or does not start"
    script.main(["step", "7", str(mine)])
    if [row["turn"] for row in room(memory)[-2:]] != ["Claude", "Charlie"]:
        return "while a run waits for Charlie, waiting for the computer is written as somebody else's turn"
    script.main(["step", "5", str(mine)])
    page.script = lambda name: {"run": script, "machine": SimpleNamespace(measure=lambda: (40.2, 35))}[name]
    shares = lambda html: re.findall(r'data-share="(\d+)"><b>(?:%s)</b><span>([\d.]+ %%)' % "|".join(script.RESOURCES), view(html, mine.stem))
    if shares(page.write(mine).read_text(encoding="utf-8")):
        return "the page shows how much of the computer is in use without a measurement"
    page.__file__ = str(script.ROOT / "page.py")
    said(page, str(mine))
    if shares((home / "pages" / "live.html").read_text(encoding="utf-8")) != [("50", "40 %"), ("50", "35 %")]:
        return "the page of a run does not show how much of the processor and of the memory is in use next to its limit"
    script.log_of(mine).write_text("{", encoding="utf-8")
    script.room("all checks")
    return None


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
    if room != [[False, False, True]]:
        return f"the planted faults do not look at both limits before another one starts: {calls + room}"
    script, copies = load_script("breaks.py"), []
    if not {"machine.py"} <= set(script.TESTED_BY_THEM) or not {"tests/machine.py"} <= set(script.TESTS):
        return "breaks.py does not count machine.py and its checks"
    with tempfile.TemporaryDirectory() as folder:
        script.ROOT = Path(folder)
        (script.ROOT / "a.txt").write_text("word", encoding="utf-8")
        script.run = lambda copy: (copies.append(copy), (copy / "a.txt").read_text(encoding="utf-8"))[1]
        faults = [("one", "x", script.swap("a.txt", "word", "first")), ("one", "y", script.swap("a.txt", "gone", "x")), ("two", "z", script.swap("a.txt", "word", "third"))]
        told = script.try_all(faults, {"one", "two"}, machine, lambda: True)
        if (told[0], told[2]) != ("first", "third") or not isinstance(told[1], LookupError) or len(set(copies)) != 2 or (script.ROOT / "a.txt").read_text(encoding="utf-8") != "word":
            return f"each fault is not tried on a copy of its own, or one that no longer fits stops the others: {told}"
        if "no longer exists: two" not in refused(script.try_all, faults, {"one"}, machine, lambda: True) or len(copies) != 2:
            return "faults are tried although one is aimed at a check that no longer exists"
    return None
