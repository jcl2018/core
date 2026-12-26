"""The checks on the limits for this computer. `test.py` loads this file and runs one check for each promise.

The measurements and the clock are made up, so nothing waits for real; one short look measures the real computer.
"""
import ctypes
import itertools
import subprocess
import sys
import time

load_script = None  # loads a script from the folder under test, given by test.py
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
    return "part B is not built: the guardrails have no lines for the processor and the memory, with Charlie's words"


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
    return "part B is not built: no heavy work asks for room before it starts"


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
        late = time.monotonic() + 10  # what never happens must not hold the check for good
        while time.monotonic() < late and not set(holds.get(fault, ())) <= set(order):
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
    return "part B is not built: breaks.py still tries the faults one after the other"
