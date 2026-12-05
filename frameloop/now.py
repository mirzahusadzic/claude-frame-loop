"""What runs now, for the band: while a turn's end reading runs, the session's live file holds it under "now", with
when it began and the counts so far that the tool knows; it is taken out as the run ends, whatever way it ends, and
the spend is told once, in one sentence.

What is known, and when:

- writer calls: each `claude -p` the account's writer starts, counted as it starts;
- reader records: each record Gadfly keeps, one a call, read from its records as they grow, since Gadfly writes and
  flushes each record as its call ends;
- tokens: the usage the records give, input and output summed; unknown where no record gives any.

As a run ends, what it spent is added to the session's own under "spent" in the same file, tokens and model calls,
for the band's resting line.

The hooks write it as their own write, which the watch records, at most every NOW_SECONDS and at least every
BEAT_SECONDS while the run goes on; a write the watch's lock refuses is let go, never made unrecorded. A run whose
process is killed leaves its "now" behind: the hooks drop one whose process is gone at their next write of the line,
and the band takes one as ended once its last write is older than its own bound, or its hook's limit passed.
"""

from __future__ import annotations

import json
import os
import re
import threading
import time
from contextlib import contextmanager
from pathlib import Path
from typing import Callable, Iterator, NamedTuple, Optional

from frameloop import claims, machine

TICK_SECONDS = 1  # while a program runs, the records are looked at this often
HALT_SECONDS = 0.2  # and the switch this often, so the person's off stops a program in flight at once
NOW_SECONDS = 2  # a change of what runs, or of its counts, is written at most this often
BEAT_SECONDS = 10  # and the file is written at least this often while the run goes on, so the band knows it lives
PAST_DEADLINE = 60  # a run's hook is ended by the host this long after its deadline: 600 s against 540
CLEARED = 3  # tries at taking "now" out, each a wait for the watch's lock
HEARD_LINES, HEARD_CHARS = 40, 1000  # what of a call's error output the log keeps: its last lines, each so long
ENVIRON = re.compile(r"^\s*(?:export\s+)?[A-Za-z_][A-Za-z0-9_]*=")  # a line that looks like the environment


class Spent(NamedTuple):
    """What a run spent, as far as known: its seconds, writer calls, reader records, and tokens."""

    seconds: int
    writer: int
    records: int
    tokens: Optional[int]

    @property
    def called(self) -> bool:
        return bool(self.writer or self.records)


class Counts(NamedTuple):
    records: int = 0
    tokens: Optional[int] = None

    def __add__(self, other: "Counts") -> "Counts":
        tokens = None if self.tokens is None and other.tokens is None else (self.tokens or 0) + (other.tokens or 0)
        return Counts(self.records + other.records, tokens)


class Run:
    """One run: what it is doing, its counts, and when the live file was last written for it."""

    def __init__(self, where: Path, session: str, said: str, until: float, about: int = 0) -> None:
        self.where, self.session, self.said, self.until = where, session, said, until
        self.about = about  # about how many reader calls it takes, where known: the band counts its calls against it
        self.first = said  # what it runs, as it began
        self.began, self.start = time.time(), time.monotonic()
        self.writer, self.done, self.reading = 0, Counts(), None
        self.counts = Counts()  # the counts as last read, the current command's records with them
        self.shown: Optional[tuple] = None  # what the live file last showed of the run
        self.wrote = self.read = float("-inf")  # time.monotonic() of the last write, and of the last read of records
        self.on, self.halted = machine.reading_on(where), False  # the switch as the run began; switched off since
        self.foreign = False  # whether that off was another hand's: the chain keeps the switch on all the same

    def held(self) -> dict:
        return {
            "said": self.said,
            "began": self.began,
            "at": time.time(),
            "until": self.until,
            "pid": os.getpid(),
            "writer": self.writer,
            "records": self.counts.records,
            "tokens": self.counts.tokens,
            **({"about": self.about} if self.about else {}),
        }

    def recount(self) -> None:
        self.read = time.monotonic()
        self.counts = self.done + (counted(self.where, self.reading) if self.reading is not None else Counts())

    def write(self, force: bool = False) -> None:
        """The live file written where what it shows changed, NOW_SECONDS after the last write; where BEAT_SECONDS
        passed with no write; or at once where forced. Never while this process holds the watch's lock."""
        if not self.session or machine.holding():
            return
        shown = (self.said, self.writer, *self.counts)
        since = time.monotonic() - self.wrote
        if force or (shown != self.shown and since >= NOW_SECONDS) or since >= BEAT_SECONDS:
            if machine.set_now(self.where, self.session, self.held()):
                self.shown, self.wrote = shown, time.monotonic()

    def spent(self) -> Spent:
        self.recount()
        return Spent(
            round(time.monotonic() - self.start),
            self.writer,
            self.counts.records,
            self.counts.tokens,
        )


_RUN: Optional[Run] = None


@contextmanager
def running(
    where: Path, session: str, said: str, deadline: float, began: Optional[float] = None, about: int = 0
) -> Iterator[Run]:
    """A run, from now until the block ends, however it ends: written into the session's live file as it first calls a
    model or says what it does, and taken out as it ends. `deadline` is time.monotonic()'s, and the host ends the hook
    PAST_DEADLINE after it; `began`, where given, the time since the epoch its time is told from, as a hook's start,
    so the runs of one turn's end tell one clock; `about`, about how many reader calls it takes. With no session
    nothing is written, and the run is counted all the same."""
    global _RUN
    run = Run(where, session, said, time.time() + (deadline - time.monotonic()) + PAST_DEADLINE, about)
    run.began = run.began if began is None else began
    _RUN = run
    try:  # written once it has work to show, as its first program starts or it says what it does: a turn with nothing
        yield run  # to read draws nothing
    finally:
        run.recount()
        _RUN = None
        if session:  # what it spent added to the session's, for the band's resting line
            spent = {"tokens": run.counts.tokens or 0, "calls": run.writer + run.counts.records}
            for _ in range(CLEARED):
                if machine.set_now(where, session, None, spent):
                    break


def current() -> bool:
    return _RUN is not None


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


def _others_off(where: Path) -> bool:
    """Whether a switch first seen off is another hand's, by the chain, read once. The person's own hand writes the
    switch and then its record in one hold of the watch's lock, so the chain is read inside that lock: a look
    between the two writes would name their own off another's. Where this process holds the lock itself, or cannot
    have it in time, the chain is read as it stands."""
    from frameloop import watch

    if machine.holding():
        return watch.trust(where).switch
    try:
        with machine._locked(where):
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


@contextmanager
def phase(said: str) -> Iterator[None]:
    """What the run does inside this block, and what it did before once the block ends."""
    was = _RUN.said if _RUN is not None else None
    doing(said)
    try:
        yield
    finally:
        if was is not None and _RUN is not None:
            _RUN.said = was


def heard(command: str, code: Optional[int], lines: list) -> Optional[Path]:
    """A Gadfly command's own error output, as it comes during a run: its last lines kept as one row of the tool's
    log, the hooks' own write, each line that looks like a secret or the environment held back, so the log keeps
    no key, no token and no environment, and none in the line told of a failure either. Gives the log where a row
    was kept; None outside a run or for none."""
    from frameloop import screen, watch, words

    for n, line in enumerate(lines):  # held back in place, so no line told of it holds one either
        held = screen.secret_in(line) or ENVIRON.match(line)
        lines[n] = words.GADFLY_WITHHELD if held else line[:HEARD_CHARS]
    run = _RUN
    if run is None or not lines:
        return None
    row = {"event": "gadfly", "command": command, "code": code, "said": lines[-HEARD_LINES:]}
    watch.kept(run.where, (), rows=(row,))
    return run.where / machine.LOG


def writer_called() -> None:
    if _RUN is not None:
        _RUN.writer += 1
        _RUN.write()


@contextmanager
def records(location: Optional[Path]) -> Iterator[None]:
    """A Gadfly command that keeps its records at `location`, a folder of runs or one file, while the block runs:
    its records counted as they grow, and kept in the run's counts once it ends."""
    run = _RUN
    if run is None or location is None:
        yield
        return
    run.reading = location
    try:
        yield
    finally:
        run.done, run.reading = run.done + counted(run.where, location), None
        run.recount()
        run.write()


def refresh() -> None:
    """Between waits for a program or a lock: the records read again, NOW_SECONDS after the last read, and the live
    file written where what it shows changed, or where a beat is due."""
    run = _RUN
    if run is None:
        return
    if time.monotonic() - run.read >= NOW_SECONDS:
        run.recount()
    run.write()


@contextmanager
def ticking(halt: Optional[Callable[[], None]] = None) -> Iterator[None]:
    """While this process waits for a program inside a run: `refresh` every TICK_SECONDS, from a thread of its own that
    ends before the block does, so nothing else of the run moves while it writes; and `halt`, where given, called
    once the person's switch is seen off, looked at every HALT_SECONDS."""
    if _RUN is None:
        yield
        return
    if halt is not None:  # its first call to a model, the writer or a reader: the band is told what runs
        _begun()
    stop = threading.Event()

    def beat() -> None:
        last, stopped = time.monotonic(), False
        while not stop.wait(HALT_SECONDS):
            try:
                if halt is not None and not stopped and halted():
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
    """While the run waits for the reading's own lock, held by another turn's end."""
    from frameloop import words

    doing(words.NOW_WAITING)
    refresh()


def counted(where: Path, location: Path) -> Counts:
    """The records a Gadfly command kept so far: how many, and their tokens. Each file is read as a plain file of the
    machine folder; a line not yet whole, as one in mid-write, is not counted."""
    try:
        files = sorted(location.glob("*.jsonl")) if location.is_dir() else [location] if location.is_file() else []
    except OSError:
        return Counts()
    total, tokens = 0, None
    for path in files:
        try:
            text = machine.mine(where, path.relative_to(where).as_posix(), machine.RECORD_BYTES).decode(
                "utf-8", "replace"
            )
        except (OSError, ValueError, claims.NotPlain, claims.TooLarge):
            continue
        for line in text.split("\n"):
            try:
                record = json.loads(line)
            except ValueError:
                continue
            if not isinstance(record, dict):
                continue
            total += 1
            usage = record.get("usage") if isinstance(record.get("usage"), dict) else {}
            used = [
                usage[key]
                for key in ("input_tokens", "output_tokens")
                if isinstance(usage.get(key), int) and not isinstance(usage.get(key), bool)
            ]
            if used:
                tokens = (tokens or 0) + sum(used)
    return Counts(total, tokens)
