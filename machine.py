"""How much of this computer is in use, waiting until there is room, and trying things side by side.

The limits are never in this file: whoever calls it passes the numbers that Charlie gave.
"""
import contextlib
import ctypes
import json
import os
import sys
import time
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait

NAMES = ("Processor in use", "Memory in use")  # as in 3-guardrails.md
CALM = 10  # seconds that both must have been under their limits before waiting work starts
FAR = 1 << 20  # the place of the lock in a note, behind its words, so that others can read them
LOWER, LOWEST, THIS = 0x4000, 0x40, ctypes.c_void_p(-1)  # two priorities of Windows, and its handle for this program


# ---- measuring ---------------------------------------------------------------

def windows(call, *values):
    if sys.platform != "win32":
        raise OSError("machine.py cannot measure this computer: it only knows Windows")
    answer = getattr(ctypes.WinDLL("kernel32", use_last_error=True), call)(*values)
    if not answer:
        raise ctypes.WinError(ctypes.get_last_error())
    return answer


def processor_times():
    """Three counters over all processors since the computer started: idle, the system's work with the idle time in it, and the programs' work."""
    times = [ctypes.c_ulonglong() for _ in range(3)]
    windows("GetSystemTimes", *map(ctypes.byref, times))
    return [one.value for one in times]


def busy(before, after):
    """The percentage of the processor that was in use between two readings of the counters."""
    idle, system, programs = (new - old for old, new in zip(before, after))
    return 100 * (1 - idle / (system + programs))


def measure(sleep=time.sleep):
    """The processor in use over one second and the memory in use, in percent, over all programs."""
    before = processor_times()
    sleep(1)
    memory = (ctypes.c_ulonglong * 8)(64)  # Windows wants the size of this list first, and fills in all the memory and the free memory next
    windows("GlobalMemoryStatusEx", memory)
    return busy(before, processor_times()), 100 * (1 - memory[2] / memory[1])


# ---- waiting -------------------------------------------------------------------

def full(used, limits):
    """The names of what is at its limit or over it. Nothing in the list means that there is room."""
    return [name for name, now, limit in zip(NAMES, used, limits) if now >= limit]


def wait_for_room(limits, tell, measure=measure, clock=time.time, sleep=time.sleep):
    """Return at once when there is room, and else when both were under their limits for ten seconds in a row. It never gives up.

    When it has to wait it calls tell(what is full, since when) once. It returns the seconds it waited."""
    began, calm, told = clock(), None, False
    while True:
        look = clock()
        reached = full(measure(sleep), limits)
        if not reached and not told:
            return 0
        if not told:
            tell(reached, began)
            told = True
        calm = None if reached else look if calm is None else calm
        if calm is not None and clock() - calm >= CALM:
            return clock() - began


def hold(path, words):
    """Write a note about work that waits and keep it locked. The lock ends with this program, however that ends."""
    import msvcrt  # only on Windows, as the measuring: elsewhere nothing waits
    note = open(path, "w+b")
    note.seek(FAR)
    msvcrt.locking(note.fileno(), msvcrt.LK_LOCK, 1)
    note.seek(0)
    note.write(json.dumps(words).encode())
    note.flush()
    return note


def held(path):
    """Whether the program that wrote a note still runs."""
    import msvcrt
    with open(path, "rb") as note:
        note.seek(FAR)
        try:
            msvcrt.locking(note.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError:
            return True
        note.seek(FAR)
        msvcrt.locking(note.fileno(), msvcrt.LK_UNLCK, 1)
        return False


# ---- side by side ----------------------------------------------------------------

@contextlib.contextmanager
def giving_way():
    """Meanwhile this program, and every program it starts, lets the other programs of the computer go first."""
    before = windows("GetPriorityClass", THIS) if sys.platform == "win32" else LOWEST
    if before != LOWEST:
        windows("SetPriorityClass", THIS, LOWER)
    try:
        yield
    finally:
        if before != LOWEST:
            windows("SetPriorityClass", THIS, before)


def side_by_side(faults, attempt, room, workers=os.cpu_count() or 1):
    """The answers of attempt(fault) in the order of the faults, as if they were tried one after the other.

    Another one starts only when room() says so. One is always going, so that this never stands still: also at a limit,
    and on a computer that cannot be measured. An error in an attempt starts no other one and is raised."""
    def another():
        try:
            return room()
        except OSError:
            return False
    started, going = [], set()
    with giving_way(), ThreadPoolExecutor(workers) as pool:
        for fault in faults:
            while going and (len(going) >= workers or not another()):
                done, going = wait(going, timeout=1, return_when=FIRST_COMPLETED)
                for one in done:
                    one.result()
            started.append(pool.submit(attempt, fault))
            going.add(started[-1])
    return [one.result() for one in started]
