"""What runs now, for the band: while a turn's end runs commands or reviews, the session's live file holds it under
"now", with when it began, the calls made so far, each counted as it starts, and the tokens each answer says it took;
it is taken out as the run ends, whatever way it ends, and the spend is told once, in one sentence.

As a run ends, what it spent is added to the session's own under "spent" in the same file, tokens and model calls,
for the band's resting line.

The hooks write it as their own write, which the watch records, at most every NOW_SECONDS and at least every
BEAT_SECONDS while the run goes on; a write the watch's lock refuses is let go, never made unrecorded. A run whose
process is killed leaves its "now" behind: the hooks drop one whose process is gone at their next write of the line,
and the band takes one as ended once its last write is older than its own bound, or its hook's limit passed.
"""

from __future__ import annotations

import os
import threading
import time
from contextlib import contextmanager
from pathlib import Path
from typing import Callable, Iterator, NamedTuple, Optional

from frameloop import machine

TICK_SECONDS = 1  # while a program runs, whether a write is due is looked at this often
HALT_SECONDS = 0.2  # and the switch this often, so the person's off stops a program in flight at once
NOW_SECONDS = 2  # a change of what runs, or of its counts, is written at most this often
BEAT_SECONDS = 10  # and the file is written at least this often while the run goes on, so the band knows it lives
PAST_DEADLINE = 60  # a run's hook is ended by the host this long after its deadline: 600 s against 540
CLEARED = 3  # tries at taking "now" out, each a wait for the watch's lock
GIVEN_SECONDS = 600  # how long a wish that commands give way stands: a turn's end's whole time


class Spent(NamedTuple):
    """What a run spent, as far as known: its seconds, its model calls and their tokens."""

    seconds: int
    calls: int
    tokens: int


class Run:
    """One run: what it is doing, its counts, and when the live file was last written for it."""

    def __init__(self, where: Path, session: str, said: str, until: float) -> None:
        self.where, self.session, self.said, self.until = where, session, said, until
        self.first = said  # what it runs, as it began
        self.began, self.start = time.time(), time.monotonic()
        self.calls = self.tokens = 0
        self.shown: Optional[tuple] = None  # what the live file last showed of the run
        self.wrote = float("-inf")  # time.monotonic() of the last write
        self.on, self.halted = machine.reading_on(where), False  # the switch as the run began; switched off since
        self.foreign = False  # whether that off was another hand's: the chain keeps the switch on all the same
        self.gave_way = False  # whether an OK, an answer or a message of the person's waits for its commands

    def held(self) -> dict:
        return {
            "said": self.said,
            "began": self.began,
            "at": time.time(),
            "until": self.until,
            "pid": os.getpid(),
            "calls": self.calls,
            "tokens": self.tokens,
        }

    def write(self, force: bool = False) -> None:
        """The live file written where what it shows changed, NOW_SECONDS after the last write; where BEAT_SECONDS
        passed with no write; or at once where forced. Never while this process holds the watch's lock."""
        if not self.session or machine.holding():
            return
        shown = (self.said, self.calls, self.tokens)
        since = time.monotonic() - self.wrote
        if force or (shown != self.shown and since >= NOW_SECONDS) or since >= BEAT_SECONDS:
            if machine.set_now(self.where, self.session, self.held()):
                self.shown, self.wrote = shown, time.monotonic()

    def spent(self) -> Spent:
        return Spent(round(time.monotonic() - self.start), self.calls, self.tokens)


_RUN: Optional[Run] = None


@contextmanager
def running(
    where: Path, session: str, said: str, deadline: float, began: Optional[float] = None, later: bool = False
) -> Iterator[Run]:
    """A run, from now until the block ends, however it ends: written into the session's live file as it first calls a
    model or says what it does, and taken out as it ends. `deadline` is time.monotonic()'s, and the host ends the hook
    PAST_DEADLINE after it; `began`, where given, the time since the epoch its time is told from, as a hook's start,
    so the runs of one turn's end tell one clock. With no session nothing is written, and the run is counted all the
    same. With `later` no command starts in it: each is left to the next turn's end, as one that gave way is."""
    global _RUN
    run = Run(where, session, said, time.time() + (deadline - time.monotonic()) + PAST_DEADLINE)
    run.began = run.began if began is None else began
    run.gave_way = later
    _RUN = run
    try:  # written once it has work to show, as its first program starts or it says what it does: a turn with nothing
        yield run  # to read draws nothing
    finally:
        _RUN = None
        if session:  # what it spent added to the session's, for the band's resting line
            spent = {"tokens": run.tokens, "calls": run.calls}
            for _ in range(CLEARED):
                if machine.set_now(where, session, None, spent):
                    break


def halted() -> bool:
    """Whether the switch, on as this run began, was turned off since: looked at again each time it is asked, and
    kept once seen, so no call starts after it. Outside a run, or in one begun with the switch off, never."""
    run = _RUN
    if run is None or not run.on:
        return False
    if not run.halted and machine.marked(run.where, machine.STOP, run.session, machine.BEHIND_GRACE):
        run.halted, run.foreign = True, False  # the person's off, asked before their switch could be written
    if not run.halted and not machine.reading_on(run.where):
        run.halted, run.foreign = True, _others_off(run.where)
    return run.halted


def gives_way() -> bool:
    """Whether an OK, an answer or a message of the person's waits for this process's commands (`machine.GIVE_WAY`):
    looked at again each time it is asked, and kept once seen, so no command starts after it. Outside a run, never."""
    run = _RUN
    if run is None:
        return False
    run.gave_way = run.gave_way or waited_for(run.where)
    return run.gave_way


def waited_for(where: Path) -> bool:
    """Whether something of the person's waits for this process now, in a run or before one."""
    return machine.marked(where, machine.GIVE_WAY, str(os.getpid()), PAST_DEADLINE + GIVEN_SECONDS)


def commands_stop() -> bool:
    """Whether no command runs on: the person's switch is off, or something of theirs waits."""
    return halted() or gives_way()


def _others_off(where: Path) -> bool:
    """Whether a switch first seen off is another hand's, by the chain, read once. The person's own hand writes the
    switch and then its record in one hold of the watch's lock, so the chain is read inside that lock: a look
    between the two writes would name their own off another's. Where this process holds the lock itself, or cannot
    have it in time, the chain is read as it stands."""
    from frameloop import watch

    if machine.holding():
        return watch.trust(where).switch
    try:
        with machine._locked(where, machine.LOCK_SECONDS):  # asked while a program runs, which it must not hold up
            return watch.trust(where).switch
    except machine.Locked:
        return watch.trust(where).switch


def stopped_why() -> str:
    """Why a halted run's claims were not checked: the person's own off, as the chain takes it, or another hand's."""
    from frameloop import words

    return words.STOPPED_OTHER if _RUN is not None and _RUN.foreign else words.STOPPED


def doing(said: str) -> None:
    """What the run does now, in the sentence the band shows; its first write says what the run does as it began."""
    if _RUN is not None:
        _begun()
        _RUN.said = said
        _RUN.write()


def _begun() -> None:
    """The run's first write, as it first has work to show: what it does as it began, so the band says it first."""
    if _RUN is not None and _RUN.shown is None:
        now, _RUN.said = _RUN.said, _RUN.first
        _RUN.write(force=True)
        _RUN.said = now


def resumed() -> None:
    """Back to what the run does, as it began, after it waited: written only where the run had shown something."""
    if _RUN is not None:
        _RUN.said = _RUN.first
        if _RUN.shown is not None:
            _RUN.write()


def called() -> None:
    """One call to the person's own Claude begun, counted as it starts."""
    if _RUN is not None:
        _RUN.calls += 1
        _RUN.write()


def answered(tokens: int) -> None:
    """What a call took, as its own answer tells it, added to the run's."""
    if _RUN is not None and tokens:
        _RUN.tokens += tokens
        _RUN.write()


def refresh() -> None:
    """Between waits for a program or a lock: the live file written where what it shows changed, or where a beat is
    due."""
    if _RUN is not None:
        _RUN.write()


@contextmanager
def ticking(halt: Optional[Callable[[], None]] = None, due: Callable[[], bool] = halted) -> Iterator[None]:
    """While this process waits for a program inside a run: `refresh` every TICK_SECONDS, from a thread of its own that
    ends before the block does, so nothing else of the run moves while it writes; and `halt`, where given, called
    once `due`, the person's switch seen off where nothing else is given, looked at every HALT_SECONDS."""
    if _RUN is None:
        yield
        return
    if halt is not None:  # its first command or call to a model: the band is told what runs
        _begun()
    stop = threading.Event()

    def beat() -> None:
        last, stopped = time.monotonic(), False
        while not stop.wait(HALT_SECONDS):
            try:
                if halt is not None and not stopped and due():
                    stopped = True
                    halt()
                if time.monotonic() - last >= TICK_SECONDS:
                    last = time.monotonic()
                    refresh()
            except Exception:  # the band's line is never worth a failed hook
                pass

    thread = threading.Thread(target=beat, daemon=True)
    thread.start()
    try:
        yield
    finally:
        stop.set()
        thread.join()


def waiting() -> None:
    """While the run waits for the reviews' own lock, held by another turn's end."""
    from frameloop import words

    doing(words.NOW_WAITING)
    refresh()
