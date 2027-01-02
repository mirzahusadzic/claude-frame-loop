"""The watch: the files the tool decides by, as the tool last left them, kept as a chain that every hook event looks
at; and the person's ticks and switch as the tool took them from the person's own hand.

A session with a shell can write any file, so the watch is no wall: it is a record against which each change is
told, whoever made it. Every hook event compares the files with the state the tool last recorded, says what changed
and how, and appends an entry of its own. Each entry carries the digest of the one before, and the head is kept again
in the session's live file and in the log, so a watch removed, cut short or rewritten is told as such.

The person's own hand (proposal.tick and machine.set_switch) appends an entry for each write, naming what it wrote
and the calls that were out. A write made while a call was out never counts; one made between calls counts from the
person's next prompt, or at once where no turn is under way. What counts is kept in the watch: the ticks, the sets
and the switch as the tool took them, so a tick another hand wrote into approved.json counts for nothing.
"""

from __future__ import annotations

import contextvars
import hashlib
import json
import os
import re
import time
from contextlib import contextmanager
from pathlib import Path
from typing import Iterable, Iterator, NamedTuple, Optional

from frameloop import approval, claims, host, machine

WATCH = machine.WATCH
FRAME_FILE = re.compile(r"(?:.+/)?\.frame/(?:.+/)?frame\.json")  # a project's frame file, by its path from the project
# Entries the chain keeps, and more while a write of a hand waits to be taken or looked past; an anchor older than
# the oldest kept is past checking.
KEEP = 256
ROWS = 4096  # digests of the log rows the hooks wrote, kept apart from the entries, so no long turn loses its rows
CALL_SECONDS = 3600  # a call whose after-hook never came, as of a session killed, is let go after this
AGENTS = ("Agent", "Task")  # the calls that may still run as their session's turn ends: a background agent's
WATCH_BYTES = 8 << 20
ANCHOR_BYTES = 16 << 10  # what of the log's end is read for its last row's anchor, at every event
WINDOW = ("SessionStart", "UserPromptSubmit")  # the events between turns, at which the person's writes are taken
OWN = (approval.FILE, machine.SWITCH)  # what only the person's own hand writes
# And what counts by the very bytes that hand left; the attempts are the hooks' record, which that hand alone gives one
# more in, or begins again.
ANSWERS = (machine.FILTERS, machine.REVIEWER, machine.LENSES, machine.LEFT_OPEN, machine.ATTEMPTS)
KINDS = ("foreign", "hand", "hand-in-call", "proposal", "frame", "watch", "watch-lost")
ENDS = ("PostToolUse", "PostToolUseFailure")  # the events that end a call
STOPPED = "TurnStopped"  # the event the band makes of a turn that raised no turn's end, as one the person stopped
SETTLED = "TurnSettled"  # the event of a turn a session never finished, settled once that session had ended
BEGINS = ("SessionStart", "UserPromptSubmit")  # the events a session is known by as at work, in the process it runs in
LET_GO = ("Stop", STOPPED, "UserPromptSubmit", "SessionEnd", SETTLED)  # the events that let a session's calls go
KEPT = "kept"  # the event of an entry that records a hook's own write in the middle of its event, which is no look
# The tool of a call out that is a check's command a hook runs: it runs as the person, so the person's own hand
# writes nothing while it runs, whatever the environment it was started with now says; refused as inside a hook.
COMMAND = "command"
# The bytes each hook write of a review left, by its path from the machine folder, kept apart from the entries as the
# rows are, so no bound of the chain ages a review out of being the hooks' own. Absent from a watch an older release
# kept, until its first hook write.
CONTENT = "content"
WHENS = ("since", "before", "during")
_EVENT = contextvars.ContextVar("frame_loop_watch_event", default=None)  # each event's watch, by folder


class _Event:
    """The watch an event reads, by machine folder, until the event's own writes replace it."""

    def __init__(self) -> None:
        self.opened: dict = {}

    def read(self, where: Path) -> tuple[Optional[dict], str]:
        if where not in self.opened:
            self.opened[where] = _read(where)
        return self.opened[where]

    def wrote(self, where: Path, held: dict) -> None:
        self.opened[where] = (held, "ok")


class Change(NamedTuple):
    """A file changed by a hand the tool did not record. Its name is a machine file's, proposals/<name>, or a frame
    file's path in the project; its kind says whose the change was; `when` is since the tool last looked, before this
    call, or during it; `tool` names the call."""

    name: str
    kind: str
    when: str
    tool: str = ""


class Trust(NamedTuple):
    """The person's word as the tool took it from their own hand: ticks, sets by place, the switch, and their trust in
    the project's Git filters."""

    ticks: frozenset
    sets: dict
    switch: bool
    filters: bool = False


class Looked(NamedTuple):
    changes: list
    trust: Trust
    anchor: dict


class Wrote(NamedTuple):
    """What a write of the person's own hand did: its result, the files it wrote by the watch's names for them, and
    what it ticked or switched, and the filter trust it set; and what of the person's it took out, as an approval
    does of a plan it retires."""

    result: object
    wrote: list
    ticked: list = []
    sets: Optional[dict] = None
    switch: Optional[bool] = None
    filters: Optional[bool] = None
    unticked: list = []


def _empty() -> dict:
    """A new watch, begun where there was none or where one was lost. No bytes are the digest its chain's head starts
    with, so it is told from a watch an older release kept, whose records are taken as they stand (`_adoptable`)."""
    return {
        "chain": {},
        "files": {},
        "calls": {},
        "kept": {"ticks": [], "sets": {}, "switch": "off", "upto": -1},
        "rows": [],
        CONTENT: {machine.SNAPSHOTS: ""},
    }


def _active(project: Path) -> Optional[set]:
    """The plans the frame still names, the joined plan included, across every place; None where the frame cannot be
    read, so every own record on disk still counts as kept."""
    try:
        tree = claims.load(project)
    except Exception:
        return None
    if tree.faults:
        return None
    found = set()
    for frame in tree.frames.values():
        found |= claims.plans(frame)
    return found


def files(where: Path, project: Path) -> dict:
    """The state of each file the tool decides by, from its entry alone: the machine folder's records and proposals,
    and every frame file of the project. Only the plans the frame still names are kept; a finished plan's records
    beside them."""
    return machine._hashes(where, project, _active(project))


def look(
    where: Path,
    project: Path,
    event: str,
    session: str,
    call: str = "",
    tool: str = "",
    agent: str = "",
    ended: float = 0,
    running: Optional[list] = None,
    away: bool = False,
) -> Looked:
    """What changed since the tool last looked, and how; the calls out kept, this one added or let go; the person's
    own writes taken where the turn allows it; and an entry of this event appended. `ended` is when the session's last
    turn ended and `running` its agents that run on, where a prompt or a turn's end says so; `away` where the session is
    at work in another project by now, so it leaves its turn here as one that ended does. Raises machine.Locked."""
    with machine._locked(where):
        held, changes = _opened(where, project, session, call, tool)
        plans = _active(project)
        now = machine._hashes(where, project, plans)
        if held.get("baseline"):
            held.pop("baseline")
        else:
            when = "before" if event == "PreToolUse" else "during" if call else "since"
            found = _changed(where, held, now, when, tool, plans)
            if not held["files"] and not any(entry["by"] == "hook" for entry in held["chain"].values()):
                found = [change for change in found if change.name in OWN]  # the first look after the hand's alone
            changes += found
        took = _take(held, event, session)
        changes = [change for change in changes if change.kind != "hand" or _pending(held, change.name)]
        changes = _calls(held, event, session, call, tool, changes, agent, ended, running)
        held["files"] = now
        entry = {"by": "hook", "event": event, "session": session, "call": call, "at": time.time()}
        _append(held, {**entry, **({"took": took} if took else {}), **({"away": True} if away else {})})
        _write(where, held)
        return Looked(changes, trust_of(held), anchor_of(held))


def close(
    where: Path,
    project: Path,
    event: str,
    session: str,
    row_of,
    ended: float = 0,
    running: Optional[list] = None,
) -> Looked:
    """The end of an event that writes records of its own (a prompt, a turn's end): what another hand changed while
    it ran, then the row `row_of` makes of that appended to the log with the watch's head, and an entry naming the
    row's digest, so a row no hook wrote is known as such. Every write of the event's own was recorded as it was
    made (`kept`), so no change found here is taken for the tool's own. `ended` and `running` as `look` takes them: a
    check that ends late lets go no call of the turn begun since."""
    with machine._locked(where):
        held, late = _opened(where, project, session, "", "")
        plans = _active(project)
        if held.pop("baseline", False) is False:
            late += _changed(where, held, machine._hashes(where, project, plans), "since", "", plans)
        row = {**row_of(late), "watch": anchor_of(held)}
        machine.log(where, row)
        machine.trim_log(where)  # the tool's own write, recorded with the row
        held["files"] = files(where, project)
        _calls(held, event, session, "", "", late, "", ended, running)
        _append(
            held,
            {
                "by": "hook",
                "event": event,
                "session": session,
                "call": "",
                "at": time.time(),
                "row": claims.digest("row", row),
            },
        )
        _write(where, held)
        return Looked(late, trust_of(held), anchor_of(held))


class CallOut(Exception):
    """A call is out on this machine, of any session, as the person's own hand would write: nothing is written."""


class Answered(Exception):
    """The person gave a newer answer than the one that waited to be written: nothing is written, and theirs stands."""


def hand(
    where: Path,
    write,
    project: Optional[Path] = None,
    strict: bool = False,
    journal: bool = False,
    answer: str = "",
    given: Optional[float] = None,
    of: Optional[str] = None,
):
    """The person's own hand writes, by `write`, which gives a Wrote, and records the write in the same hold of the
    lock: what it wrote, as each file then stands (a frame file by its path in `project`), what it ticked or switched,
    and the calls out at that moment, of any session. It takes nothing as the person's itself; the hooks do. Gives
    the write's result; raises machine.Locked before anything is written. `strict`, as the command line writes, raises
    CallOut with the tool of a call out instead, as the hold of the lock finds one: a call that began after the command
    line looked writes nothing either, so the band never keeps a word written in a call. With no `write`, it finishes
    or drops an approval journal it finds; an approval writes with `journal`, beside the entry that seals it. `given`,
    when the person gave an `answer`, by its file, that has waited since: Answered is raised, and nothing written,
    where they gave a newer one. `of` is the lens an answer is about, where one file holds an answer for each. Past the
    time its caller gave it (`no_later`) it writes nothing, as where the lock is held."""
    from frameloop import proposal as writer

    with machine._locked(where):
        if write is not None and _TRY[0] is not None and time.time() >= _TRY[0].until:
            raise machine.Locked()  # looked at in the lock's hold: who has it past that time knows nothing comes after
        held, how = _read(where)
        if how != "ok":
            held = _empty()  # a new chain, which the hooks find shorter than its anchors, and tell
        _age(held)
        cut, digest = writer.journal(where) if project is not None else (None, None)
        if cut is not None:
            authentic = bool(cut) and any(
                entry.get("journal") == cut.get("id") and entry.get("journal-digest") == digest
                for entry in held["chain"].values()
            )
            sealed = authentic and any(
                entry["by"] == "hand"
                and entry.get("journal") == cut.get("id")
                and entry.get("journal-digest") == digest
                for entry in held["chain"].values()
            )
            if authentic and not sealed and writer.finish_journal(where, project, cut):
                stand = {
                    name: machine._digest(where / name if machine.watched(name) else project / name)
                    for name in cut["wrote"]
                }
                _append(
                    held,
                    {
                        "by": "hand",
                        "wrote": stand,
                        "ticked": sorted(cut["ticked"]),
                        **({"unticked": sorted(cut["unticked"])} if cut["unticked"] else {}),
                        "sets": cut["sets"],
                        "switch": None,
                        "journal": cut["id"],
                        "journal-digest": digest,
                        "during": [],
                        "at": cut["at"],
                    },
                )
                _write(where, held)
            writer.drop_journal(where)
        if write is None:
            return None
        if given is not None and _answered_since(held, answer, of, given):
            raise Answered()
        if strict and held["calls"]:
            raise CallOut(str(next(iter(held["calls"].values())).get("tool") or ""))
        done = write()
        cut, digest = writer.journal(where) if journal else (None, None)
        held_now, how_now = _read(where)
        if how_now == "ok":
            held = held_now  # the journal's own seal, written through this lock before the files
        stand = {
            name: machine._digest(where / name if machine.watched(name) else project / name) for name in done.wrote
        }
        for name in (
            each for each in done.wrote if each in ANSWERS
        ):  # its own bytes: another hand's are none of theirs
            held.setdefault(CONTENT, {})[name] = _content(where, name)
        entry = {
            "by": "hand",
            "wrote": stand,
            "ticked": sorted(done.ticked),
            **({"unticked": sorted(done.unticked)} if done.unticked else {}),
            "sets": done.sets or {},
            "switch": None if done.switch is None else ("on" if done.switch else "off"),
            **({} if done.filters is None else {"filters": "on" if done.filters else "off"}),
            "during": sorted(held["calls"]),
            **(
                {"journal": cut["id"], "journal-digest": digest} if cut else {"journal": attempt()} if attempt() else {}
            ),
            "at": cut["at"] if cut else time.time(),
            **({} if given is None else {"given": given}),
            **({} if of is None else {"of": of}),
        }
        _append(held, entry)
        try:
            _write(where, held)
        except OSError:
            if not cut:
                raise
            return done.result  # every file of it is written and its journal sealed: the next event records it here
        if cut:
            writer.drop_journal(where)
        return done.result


class Try(NamedTuple):
    """One attempt of the person's hand to write what they answered: the time it has, and its id."""

    until: float
    ident: str


_TRY: list[Optional[Try]] = [None]


@contextmanager
def no_later(tried: Optional[Try]) -> Iterator[None]:
    """What the person's own hand writes meanwhile it writes before that attempt's time is over, or not at all, and each
    entry it leaves names the attempt: whoever asked for it asks what became of it after (`entry_of`)."""
    _TRY[0] = tried
    try:
        yield
    finally:
        _TRY[0] = None


def attempt() -> str:
    """The id of the attempt whose writes these are; '' where they are of none."""
    return _TRY[0].ident if _TRY[0] is not None else ""


def entry_of(where: Path, ident: str, name: str, since: float) -> tuple[Optional[dict], bool]:
    """The entry of the person's hand by which one attempt wrote a file, None where the chain has none; and whether the
    chain goes back to `since`, so that an attempt begun after it and not there wrote nothing."""
    held, how = _read(where)
    chain = held["chain"].values() if how == "ok" else ()
    own = (each for each in chain if each["by"] == "hand" and each.get("journal") == ident and name in each["wrote"])
    return next(own, None), any(each["at"] < since for each in chain)


def witness(where: Path, word: dict, waiting: Optional[tuple] = None) -> list[str]:
    """The band's look: approved.json and the switch put back to the person's word as the band keeps it in the host's
    own store, wherever they say other than it. The watch's own record is never changed from the word on stdin: only a
    recorded write of the hand, or a recorded anchor's recovery, may set what counts. The look is an entry of its own,
    which the hooks tell nothing of: the band tells it. `waiting`, where given, is (session, ids, refused): the
    proposals that session's picker holds, none of them approved, and those of them they turned down whole, kept with
    the entry for the turn's end to read. Gives the copies put back. Raises machine.Locked."""
    with machine._locked(where):
        found, restored = machine.copies(where), []
        for name in OWN:
            text = word.get(name)
            if not _same(name, found[name], text):
                machine.write_whole(where / name, text if text is not None else _NOTHING[name])
                restored.append(name)
        held, how = _read(where)
        if how != "ok":
            held = _empty()  # a new chain, which the hooks find shorter than its anchors, and tell
        _age(held)
        stand = {name: machine._digest(where / name) for name in restored if name != WATCH}
        _append(
            held,
            {
                "by": "hand",
                "look": True,
                "wrote": stand,
                "ticked": [],
                "sets": {},
                "switch": None,
                "during": sorted(held["calls"]),
                "at": time.time(),
                **({"waiting": _waits(*waiting)} if waiting else {}),
            },
        )
        _write(where, held)
        return restored


def _waits(session: str, ids: list, refused: list) -> dict:
    return {"session": session, "ids": list(ids), **({"refused": list(refused)} if refused else {})}


def waiting(where: Path, session: str) -> Optional[list[str]]:
    """The proposals the session's picker held, none of them approved, as the band's newest look for that session
    named them; None where no look the watch keeps named them, as where no band runs."""
    return _named(where, session, "ids")


def turned_down(where: Path, session: str) -> list[str]:
    """Those of them the person turned down whole, as the same look named them."""
    return _named(where, session, "refused") or []


def _named(where: Path, session: str, key: str) -> Optional[list[str]]:
    held, how = _read(where)
    if how != "ok":
        return None
    for n in reversed(_numbers(held)):
        entry = held["chain"][str(n)]
        found = entry.get("waiting")
        if (
            entry.get("by") == "hand"
            and entry.get("look")
            and isinstance(found, dict)
            and found.get("session") == session
        ):
            ids = found.get(key, [])
            return [each for each in ids if isinstance(each, str) and each.isdigit()] if isinstance(ids, list) else []
    return None


_NOTHING = {approval.FILE: approval.text_of((), {}), machine.SWITCH: machine.SWITCH_TEXT[False]}


def _same(name: str, copy: Optional[str], text: Optional[str]) -> bool:
    """Whether a copy says the word: the text itself, or, where the band keeps nothing, no file or one that says
    nothing ticked or the check off."""
    return copy == text if text is not None else copy in (None, _NOTHING[name])


def word_in_form(word) -> bool:
    """The person's word as the band sends it: approved.json's text in its form, and the switch's, each or null."""
    if not isinstance(word, dict) or set(word) != set(OWN):
        return False
    ticks, switch = word[approval.FILE], word[machine.SWITCH]
    return (ticks is None or isinstance(ticks, str) and approval.parse(ticks).fault is None) and switch in (
        None,
        *machine.SWITCH_TEXT.values(),
    )


def kept(
    where: Path,
    names: tuple,
    write=None,
    rows: tuple = (),
    optional: bool = False,
    seconds: Optional[float] = None,
) -> bool:
    """A hook's own write in the middle of its event, recorded as the hook's: `write` writes the files named, by
    their paths from the machine folder, and each row is appended to the log with the watch's head. Each file the
    watch keeps is recorded as the write left it, but only where it stood as the watch last left it, so another
    hand's change before it is still told; each row is recorded by its digest. Where the lock cannot be had, the
    write is made all the same and recorded by nothing, so the next look tells it; an `optional` one, as what runs
    now, is let go instead. `seconds` is the time it waits for the lock, where not as its event does. Gives whether it
    was written."""
    try:
        with machine._locked(where, seconds):
            held, how = _read(where)
            watched = [name for name in (*names, *((machine.LOG,) if rows else ())) if machine.watched(name)]
            was = {name: machine._digest(where / name) for name in watched}
            if write is not None:
                write()
            logged = [{**row, "watch": anchor_of(held)} if how == "ok" else row for row in rows]
            for row in logged:
                machine.log(where, row)
            if how != "ok":
                return True
            held.setdefault(CONTENT, {})  # a watch an older release kept holds none
            for name in watched:
                if held["files"].get(name) == was[name]:
                    held["files"].pop(name, None)
                    now = machine._digest(where / name)
                    if now is not None:
                        held["files"][name] = now
            for name in (each for each in names if _bytes_kept(each)):  # the bytes it left, the hook's own
                written = _content(where, name)
                held[CONTENT].pop(name, None)
                held[CONTENT].update({name: written} if written is not None else {})
            _append(
                held,
                {
                    "by": "hook",
                    "event": KEPT,
                    "session": "",
                    "call": "",
                    "at": time.time(),
                    "rows": [claims.digest("row", row) for row in logged],
                },
            )
            _write(where, held)
            return True
    except machine.Locked:
        if optional:
            return False
        if write is not None:
            write()
        for row in rows:
            machine.log(where, row)
        return True


@contextmanager
def commanding(where: Path, seconds: Optional[float] = None) -> Iterator[bool]:
    """A check's command runs as the person, from a hook that has no call of its own session out, and the hook's mark
    in its environment is all that tells it from the person: a command that takes the mark out could write as their
    own hand. So its run is a call out in the watch, of no session, begun before it starts and ended as it ends, with
    the hook's process id so a hook stopped mid-run leaves none: the command line refuses while it stands, and a write
    made in it is never taken as the person's. Yields whether the command may run, not where the watch's lock cannot
    be had within `seconds`, the command's own time, or LOCK_SECONDS; a watch absent or broken takes no write of the
    hand as the person's, so there it runs unrecorded."""
    call = f"command-{os.getpid()}-{time.time_ns()}"
    try:
        with machine._locked(where, seconds):
            held, how = _read(where)
            if how == "ok":
                _age(held)
                held["calls"][call] = {"tool": COMMAND, "at": time.time(), "found": [], "pid": os.getpid()}
                _append(held, {"by": "hook", "event": KEPT, "session": "", "call": call, "at": time.time()})
                _write(where, held)
    except machine.Locked:
        yield False
        return
    try:
        yield True
    finally:
        try:
            with machine._locked(where):
                held, how = _read(where)
                if how == "ok" and call in held["calls"]:
                    held["calls"].pop(call)
                    _append(held, {"by": "hook", "event": KEPT, "session": "", "call": call, "at": time.time()})
                    _write(where, held)
        except machine.Locked:  # left to its process id: let go once the hook ends
            pass


def drawn(where: Path, session_file: Path) -> Optional[dict]:
    """A session's line as the hooks wrote it: the live file, where the watch recorded it as it now stands, the
    watch's own chain whole; None where another hand wrote it after, or there is none to be sure of."""
    held, how = _read(where)
    name = session_file.relative_to(where).as_posix()
    if how != "ok" or held["files"].get(name) is None or held["files"][name] != machine._digest(session_file):
        return None
    found = machine.read_json(where, session_file, 1 << 16)
    return found if isinstance(found, dict) else None


def is_out(where: Path, call: str) -> bool:
    """Whether this call is out, as the hook before it recorded."""
    held, how = _read(where)
    return how == "ok" and bool(call) and call in held["calls"]


def since(where: Path, session: str, call: str, tools) -> Optional[float]:
    """When the oldest call that may have changed files as this one ran began, as the hook before each recorded: this
    one, and of the session's other agents the newest call of each where it is of these tools. The host runs an
    agent's calls that write one after another, so an older one still out was refused or stopped. None where this one
    is not out."""
    held, how = _read(where)
    calls = held["calls"] if how == "ok" else {}
    if call not in calls:
        return None
    newest = {
        str(each.get("agent")): each
        for each in sorted(calls.values(), key=lambda each: each["at"])
        if each.get("session") == session
    }
    newest[str(calls[call].get("agent"))] = calls[call]
    return min(each["at"] for each in newest.values() if each.get("tool") in tools)


def begun(where: Path, moment: float) -> int:
    """The number of the first entry kept at a moment or after it: a row logged since holds it, or a later one."""
    held, how = _read(where)
    numbers = _numbers(held) if how == "ok" else []
    return next((n for n in numbers if held["chain"][str(n)].get("at", 0) >= moment), numbers[-1] + 1 if numbers else 0)


def elsewhere(where: Path, session: str, tools) -> Optional[float]:
    """When the oldest call of these tools began that another session has out; None where none has."""
    held, how = _read(where)
    out = [each for each in held["calls"].values() if each.get("tool") in tools] if how == "ok" else []
    return min((each["at"] for each in out if each.get("session") not in (session, None)), default=None)


def calling(where: Path) -> dict:
    """Each session with a call out, with the digest of its newest message's row; None where it began again since, or
    the chain holds no message of it any more."""
    held, how = _read(where)
    out = {each["session"] for each in held["calls"].values() if each.get("session")} if how == "ok" else set()
    begun = [held["chain"][str(n)] for n in _numbers(held)] if out else []
    rows = {each.get("session"): each.get("row") for each in begun if each.get("event") in BEGINS}
    return {session: rows.get(session) for session in out}


def left(where: Path) -> set:
    """The sessions that ended, or went on in another project, by the newest entry of each."""
    return {session for session, entry in _newest(where).items() if entry.get("away") or _over(entry)}


def still_open(where: Path) -> set:
    """The sessions that have not ended, by the newest entry of each; one whose entries are all let go is none."""
    return {session for session, entry in _newest(where).items() if not _over(entry)}


def closed(where: Path, session: str) -> bool:
    """Whether a session ended, as one the person cleared does, and none of its messages came since: read past what a
    check of it that still ran then wrote after."""
    held, how = _read(where)
    for n in reversed(_numbers(held)) if how == "ok" else ():
        entry = held["chain"][str(n)]
        if entry.get("session") == session and entry.get("event") in BEGINS:
            return False
        if entry.get("session") == session and _over(entry):
            return True
    return False


def _over(entry: dict) -> bool:
    return entry.get("event") in ("SessionEnd", SETTLED)


def worked_until(where: Path, session: str, ended: bool = False) -> Optional[float]:
    """Until when a session worked on a turn that had no end of its own: its last call's end, or, with a call out, when
    the turn was stopped or the session closed. None where the session may be at work still, by what is recorded here,
    unless it is known to have `ended`."""
    held, how = _read(where)
    out, until, over = set(), None, False
    for entry in [held["chain"][str(n)] for n in _numbers(held)] if how == "ok" else []:
        event, at = entry.get("event"), entry["at"]
        if entry.get("session") != session or entry["by"] != "hook":
            continue
        if event == "UserPromptSubmit":
            out, until, over = set(), at, False
        elif event == "PreToolUse":
            out, until, over = {*out, entry.get("call")}, at, False
        elif event in ENDS:
            out, until = out - {entry.get("call")}, at
        elif event in ("SessionEnd", STOPPED):
            out, until, over = set(), at if out or until is None else until, over or event == "SessionEnd"
    return until if over or ended else None


def _newest(where: Path) -> dict:
    """The newest entry kept of each session."""
    held, how = _read(where)
    entries = [held["chain"][str(n)] for n in _numbers(held)] if how == "ok" else []
    return {entry.get("session"): entry for entry in entries}


def started(where: Path, session: str) -> Optional[int]:
    """The number of the entry a session's last start left; None where none is kept."""
    held, how = _read(where)
    for n in reversed(_numbers(held)) if how == "ok" else ():
        entry = held["chain"][str(n)]
        if entry.get("event") == "SessionStart" and entry.get("session") == session:
            return n
    return None


def out(where: Path) -> list[str]:
    """The tools of the calls out on this machine, of any session: the person's own hand writes nothing while one is."""
    held, how = _read(where)
    if how != "ok":
        return []
    _age(held)
    return [str(each.get("tool") or "") for each in held["calls"].values()]


GIVE_SECONDS = 10.0  # how long the person's own hand waits for the commands that run to give way to it
GIVE_POLL = 0.05


def cleared(where: Path) -> list[str]:
    """`out`, once each command that is the only thing out gave way to the person's own hand: each process that runs
    one is asked to stop it and to start no other, and waited for, GIVE_SECONDS at most. Where a session's own call is
    out too, that is waited for first, and no command is stopped for nothing."""
    until, asked = time.monotonic() + GIVE_SECONDS, set()
    while True:
        held, how = _read(where)
        if how == "ok":
            _age(held)
        calls = list(held["calls"].values()) if how == "ok" else []
        if not calls or any(each.get("tool") != COMMAND for each in calls) or time.monotonic() >= until:
            return [str(each.get("tool") or "") for each in calls]
        for pid in {each["pid"] for each in calls if type(each.get("pid")) is int} - asked:
            machine.mark(where, machine.GIVE_WAY, str(pid), pid)
            asked.add(pid)
        time.sleep(GIVE_POLL)


def end(where: Path, session: str, said: str = "SessionEnd") -> None:
    """A session that ended has no call out any more: as its own end `said`, or as SETTLED, where it was killed."""
    with machine._locked(where):
        held, how = _read(where)
        if how == "ok":
            held["calls"] = {call: each for call, each in held["calls"].items() if each.get("session") != session}
            _append(held, {"by": "hook", "event": said, "session": session, "call": "", "at": time.time()})
            _write(where, held)


def stopped(where: Path, session: str, ended: float, running: Optional[list] = None, away: bool = False) -> bool:
    """A session's turn ended at `ended` with no turn's end, as the person stopped it or refused a call: what it left
    out is let go now, not first at their next message, so nothing of theirs waits for it. A prompt since carried that
    word itself, and with nothing to let go nothing is recorded. A command of an agent in `running` is out still, and
    of every agent where nobody says which run. It is no look: what another hand changed is found by the next one.
    `away` where the session is at work in another project. Gives whether that turn is still its newest."""
    with machine._locked(where):
        held, how = _read(where)
        if how != "ok" or any(
            entry.get("event") == "UserPromptSubmit" and entry.get("session") == session and entry["at"] >= ended
            for entry in held["chain"].values()
        ):
            return False
        calls = _less_ended(held["calls"], session, ended, running)
        if len(calls) < len(held["calls"]):
            held["calls"] = calls
            entry = {"by": "hook", "event": STOPPED, "session": session, "call": "", "at": time.time()}
            _append(held, {**entry, **({"away": True} if away else {})})
            _write(where, held)
        return True


def trust(where: Path, take: bool = True) -> Trust:
    """What counts as the person's, read without writing: what the tool took, and, as at a prompt, each write of
    the person's own hand made with no call out; with `take` false, what the tool took alone. A broken watch keeps
    nothing; with none at all yet, what is there is the person's, as at the first look."""
    held, how = _read(where)
    if how == "absent":
        return _found(where)._replace(filters=False)  # filter trust needs the hand's recorded write, never a file alone
    anchors = _anchors(where, "", held if how == "ok" else None)
    if how != "ok" or not _anchored(held, anchors) or not _licensed(held, anchors):
        return Trust(frozenset(), {}, False)
    if take:
        _take(held, "UserPromptSubmit", "")
    return trust_of(held)


@contextmanager
def event():
    """One hook event or turn's end: each watch is read and parsed once, and this process's writes replace the copy."""
    token = _EVENT.set(_EVENT.get() or _Event())
    try:
        yield
    finally:
        _EVENT.reset(token)


def recorded(where: Path) -> set:
    """The digests of the log rows the hooks wrote, the last ROWS of them, kept apart from the chain's entries so that
    no turn of many calls loses its rows: a row any other hand appended is none of them."""
    held, how = _read(where)
    return set(held["rows"]) if how == "ok" else set()


def own(where: Path, name: str, data: Optional[bytes] = None, strict: bool = False) -> bool:
    """Whether a record of the machine folder holds the bytes a hook's own write left there, by its path from the
    machine folder. Where no watch is kept, as in a measure's own folder, or where an older release kept it before any
    bytes were recorded, every record counts as it did, but `strict` counts none there; where the watch is broken,
    none does. `data`, where given, is the file's bytes as its caller read them, so the answer and what the caller
    acts on cannot part. Inside an event, the watch is read once (`event`)."""
    event = _EVENT.get()
    held, how = event.read(where) if event is not None else _read(where)
    if how != "ok":
        return how == "absent" and not strict
    if CONTENT not in held:
        return not strict
    found = hashlib.sha256(data).hexdigest() if data is not None else _content(where, name)
    return found is not None and held[CONTENT].get(name) == found


def as_left(where: Path, name: str, data: Optional[bytes]) -> bool:
    """Whether a record is as the hooks' own writes left it: the very bytes of the last, or, with `data` None, not there
    where none ever wrote it. One gone since, one another hand wrote and one with no sound watch beside it is not."""
    event = _EVENT.get()
    held, how = event.read(where) if event is not None else _read(where)
    left = held.get(CONTENT, {}).get(name) if how == "ok" else None
    return how == "ok" and left == (None if data is None else hashlib.sha256(data).hexdigest())


def _answered_since(held: dict, answer: str, of: Optional[str], given: float) -> bool:
    """Whether the person's own hand wrote this answer, by its file and the lens it is `of`, in one they gave after
    `given`: by when they gave it, where it waited, else by when it was written."""
    return any(
        entry["by"] == "hand"
        and answer in entry.get("wrote", {})
        and entry.get("of") == of
        and not entry.get("look")
        and entry.get("given", entry.get("at", 0)) > given
        for entry in held["chain"].values()
    )


def switched_since(where: Path, at) -> bool:
    """Whether the person's own hand set the switch after `at`, out of any call, as the watch recorded it: read
    without writing; none where the watch is broken or keeps no such entry."""
    held, how = _read(where)
    if how != "ok" or not isinstance(at, (int, float)):
        return False
    return any(
        entry["by"] == "hand"
        and entry.get("switch") in ("on", "off")
        and not entry.get("during")
        and entry.get("at", 0) > at
        for entry in held["chain"].values()
    )


def switched_untold(where: Path, session: str) -> bool:
    """Whether the person's own hand set the switch, out of any call, after the last start or prompt of a session: what
    that told it of the switch may no longer stand. False where the watch keeps neither. Read without writing."""
    held, how = _read(where)
    since = False
    for n in reversed(_numbers(held)) if how == "ok" else ():
        entry = held["chain"][str(n)]
        if entry.get("event") in ("SessionStart", "UserPromptSubmit") and entry.get("session") == session:
            return since
        since = since or (entry["by"] == "hand" and entry.get("switch") in ("on", "off") and not entry.get("during"))
    return False


def _bytes_kept(name: str) -> bool:
    """Whether the watch keeps the bytes a hook's write of this record left: a review, the attempts, the finished
    plans, the steps replaced, the addresses, the index, a reading of an older release, holds.json, the chain's head, a
    session file and the history for Crossings."""
    return name in (
        machine.ATTEMPTS,
        machine.FINISHED,
        machine.REPLACED,
        machine.HISTORY,
        machine.ADDRESSES,
        machine.INDEX,
        machine.READINGS,
        machine.LAST,
        machine.SNAPSHOTS,
    ) or name.startswith((f"{machine.REVIEWS}/", f"{machine.READINGS_DIR}/", f"../{machine.SESSIONS}/"))


def _content(where: Path, name: str) -> Optional[str]:
    """The digest of a record's bytes, read as every record here is; None where it is no plain file of the folder."""
    try:
        return hashlib.sha256(machine.mine(where, name, machine.RECORD_BYTES)).hexdigest()
    except (OSError, ValueError, claims.NotPlain, claims.TooLarge):
        return None


def request_boundary(where: Path) -> Optional[int]:
    """The watch's entry for the newest approval, where the person's hand set a place whole: the request before it is
    finished. None where the watch is absent or broken, or no approval is kept there."""
    held, how = _read(where)
    if how != "ok":
        return None
    if type(held.get("boundary")) is int:
        return held["boundary"]
    for n in reversed(_numbers(held)):
        entry = held["chain"][str(n)]
        if entry["by"] == "hand" and entry.get("sets"):
            return n
    return None


def after(row: dict, boundary: Optional[int]) -> bool:
    """Whether a recorded row was written after the watch entry numbered `boundary`; all are, where none is kept."""
    at = number(row)
    return boundary is None or (at is not None and at > boundary)


def number(row: dict) -> Optional[int]:
    """The number of the watch's newest entry as a row was logged; None where it holds none."""
    anchor = row.get("watch")
    return anchor["n"] if isinstance(anchor, dict) and type(anchor.get("n")) is int else None


def anchor_of(held: dict) -> dict:
    numbers = _numbers(held)
    if not numbers:
        return {"n": -1, "head": "", "kept": _kept_digest(held["kept"])}
    return {"n": numbers[-1], "head": _digest(held["chain"][str(numbers[-1])]), "kept": _kept_digest(held["kept"])}


def trust_of(held: dict) -> Trust:
    kept = held["kept"]
    return Trust(frozenset(kept["ticks"]), dict(kept["sets"]), kept["switch"] == "on", kept.get("filters") == "on")


def _kept_of(trust: Trust, upto: int) -> dict:
    """What the watch keeps of the person's word: filter trust only where it is on, so a watch kept before it was
    kept reads the same."""
    kept = {"ticks": sorted(trust.ticks), "sets": trust.sets, "switch": "on" if trust.switch else "off", "upto": upto}
    return {**kept, "filters": "on"} if trust.filters else kept


# The chain.


def _opened(where: Path, project: Path, session: str, call: str, tool: str) -> tuple[dict, list]:
    """The watch as it stands, checked against itself and against the anchors kept elsewhere. A watch that is gone
    while an anchor is there, cut shorter than one, or rewritten is told, and begun again. A recorded anchor restores
    the word only where the copies match it; after a break, only the band's own look can put the copies back."""
    held, how = _read(where)
    anchors = _anchors(where, session, held if how == "ok" else None)
    if how == "ok" and not (_anchored(held, anchors) and _licensed(held, anchors)):
        how = "broken"
    if how == "absent" and (anchors or _records(where)) or how == "ok" and _begun_by_look(where, held):
        how = "broken"  # a watch gone beside records it kept: never a silent first look
    if how == "ok":
        if _looked(held):  # the band's look put the copies back; the next event keeps them as the word
            filters = held["kept"].get("filters") == "on"
            held["kept"] = _kept_of(_found(where)._replace(filters=filters), held["kept"]["upto"])
            # Of the files, only what the look put back is taken as it stands, by its own entry (`_changed`): every
            # other stays as the tool last recorded it, so another hand's change before the look is still told.
        return held, []
    fresh = _empty()
    fresh["files"] = files(where, project)
    found = _found(where)
    if how == "absent":  # the first look: what is there is taken as it is, but filter trust waits for a recorded hand
        fresh["kept"] = _kept_of(found._replace(filters=False), -1)
        fresh["baseline"] = True
        return fresh, []
    filters = held is not None and held["kept"].get("filters") == "on"
    kept = _kept_of(found._replace(filters=filters), -1)
    newest = max((anchor for anchor in anchors if anchor["_recorded"]), key=lambda anchor: anchor["n"], default={})
    restored = _looked(held) or newest.get("kept") == _kept_digest(kept)
    if restored:
        fresh["kept"] = kept
    fresh["kept"]["upto"] = max([anchor["n"] for anchor in anchors] + [-1])
    fresh["baseline"] = True
    when = "during" if call else "since"
    return fresh, [Change(WATCH, "watch" if restored else "watch-lost", when, tool)]


def _looked(held: Optional[dict]) -> bool:
    """Whether the newest entry is the band's look with no call out: the recorded hand that may put back the copies
    after a broken watch."""
    if not isinstance(held, dict) or not (numbers := _numbers(held)):
        return False
    entry = held["chain"][str(numbers[-1])]
    return entry.get("by") == "hand" and entry.get("look") is True and not entry.get("during")


def _begun_by_look(where: Path, held: dict) -> bool:
    """Whether the band's looks alone began this watch beside records they did not write: the one that kept those
    records is gone. A chain that dropped its first entry, as many looks in a row make it, tells no beginning."""
    entries = held["chain"].values()
    if "0" not in held["chain"] or not all(entry.get("look") for entry in entries):
        return False
    return _records(where, {name for entry in entries for name in entry["wrote"]})


def _records(where: Path, but: Iterable[str] = ()) -> bool:
    """Whether the machine folder holds any record the tool keeps beside its watch, as no first look finds it, none
    of those named in `but`."""
    if any(os.path.lexists(where / name) for name in machine.WATCHED if name not in but):
        return True
    for folder in (machine.READINGS_DIR, machine.REVIEWS):
        try:
            with os.scandir(where / folder) as held:
                if any(not entry.is_symlink() for entry in held):
                    return True
        except OSError:
            continue
    return False


def _found(where: Path) -> Trust:
    """approved.json, the switch and the filter trust as they stand."""
    held = approval.read(where)
    return Trust(frozenset(held.ticks), held.sets, machine.reading_on(where), machine.filters_written(where))


def _read(where: Path) -> tuple[Optional[dict], str]:
    try:
        held = claims.strict(machine.mine(where, WATCH, WATCH_BYTES).decode("utf-8"))
    except FileNotFoundError:
        return None, "absent"
    except (OSError, ValueError, RecursionError, claims.NotPlain, claims.TooLarge):
        return None, "broken"
    return (held, "ok") if _sound(held) else (None, "broken")


def _sound(held) -> bool:
    """A chain that hangs together: each entry numbered as it is keyed, in a run, carrying the digest of the one
    before; the last one's state the state the file holds; the calls and what is kept in their form."""
    base = {"chain", "files", "calls", "kept"}
    if not isinstance(held, dict) or not base <= set(held) <= {*base, "rows", CONTENT, "boundary"}:
        return False
    held.setdefault("rows", [])  # a watch kept before its rows were kept apart
    content = held.get(CONTENT, {})  # absent from a watch an older release kept, and so left
    if not isinstance(content, dict) or not all(isinstance(each, str) for each in content.values()):
        return False
    if not isinstance(held["rows"], list) or not all(isinstance(row, str) for row in held["rows"]):
        return False
    if not all(isinstance(held[key], dict) for key in ("chain", "files", "calls", "kept")):
        return False
    if not all(key.isdigit() and str(int(key)) == key for key in held["chain"]):
        return False
    numbers = _numbers(held)
    if numbers and numbers != list(range(numbers[0], numbers[-1] + 1)):
        return False
    if "boundary" in held and (
        type(held["boundary"]) is not int or held["boundary"] < 0 or not numbers or held["boundary"] > numbers[-1]
    ):
        return False
    for n in numbers:
        entry = held["chain"][str(n)]
        if not isinstance(entry, dict) or entry.get("n") != n or entry.get("by") not in ("hook", "hand"):
            return False
        if n - 1 in numbers and entry.get("prev") != _digest(held["chain"][str(n - 1)]):
            return False
    newest = max(
        (n for n in numbers if held["chain"][str(n)]["by"] == "hand" and held["chain"][str(n)].get("sets")),
        default=-1,
    )
    if "boundary" in held and newest > held["boundary"]:
        return False
    if numbers and held["chain"][str(numbers[-1])].get("state") != _state(held):
        return False
    kept = held["kept"]
    if set(kept) - {"filters"} != {"ticks", "sets", "switch", "upto"} or kept["switch"] not in ("on", "off"):
        return False
    if kept.get("filters", "on") != "on":  # kept only where it is on
        return False
    if not isinstance(kept["ticks"], list) or not isinstance(kept["sets"], dict) or type(kept["upto"]) is not int:
        return False
    if not all(isinstance(each, str) for each in kept["ticks"]):  # a tick is a digest, or the watch is not in form
        return False
    return all(
        isinstance(each, dict) and isinstance(each.get("at"), (int, float)) and isinstance(each.get("tool", ""), str)
        for each in held["calls"].values()
    )


def _anchors(where: Path, session: str, held: Optional[dict] = None) -> list[dict]:
    """The heads of the chain as kept elsewhere: this session's live file, where the watch recorded it, and the log's
    last row, where the watch recorded that row. A broken watch records neither, so neither can restore its word."""
    path = machine._live(where, session)
    name = path.relative_to(where).as_posix()
    live = machine.live(where, session).get("watch")
    found = (
        [{**live, "_recorded": held is not None and held["files"].get(name) == machine._digest(path)}]
        if isinstance(live, dict)
        else []
    )
    rows = machine.tail(where, ANCHOR_BYTES)
    if rows and isinstance(rows[-1].get("watch"), dict):
        found.append(
            {**rows[-1]["watch"], "_recorded": held is not None and claims.digest("row", rows[-1]) in held["rows"]}
        )
    return [
        each
        for each in found
        if isinstance(each, dict)
        and type(each.get("n")) is int
        and each["n"] >= 0
        and isinstance(each.get("head"), str)
    ]


def _licensed(held: dict, anchors: list[dict]) -> bool:
    """Whether the word the watch keeps came to be as the chain shows, from the newest anchor on: each entry past it
    carries the digest of the word kept after it, and that word changes only where a hook took a write of the
    person's own hand made with no call out, or where the band's look set it with none out. A chain whose anchored
    entry carries no such digest, as one kept before it was, or whose anchor was trimmed away, is read as before."""
    numbers = _numbers(held)
    within = [anchor["n"] for anchor in anchors if numbers and numbers[0] <= anchor["n"] <= numbers[-1]]
    newest = max(within, default=-1)
    if newest < 0 or "word" not in held["chain"][str(newest)]:
        return True
    word, named = held["chain"][str(newest)]["word"], set()
    for n in numbers:
        entry = held["chain"][str(n)]
        if n > newest:
            if "word" not in entry:  # no entry drops the digest once the anchored one carries it
                return False
            if entry["word"] != word and not _licence(held, n, named):
                return False
            word = entry["word"]
        named |= set(entry.get("took") or [])  # a write of the person's hand is taken once
    return word == _kept_digest(held["kept"])


def _licence(held: dict, n: int, named: set) -> bool:
    """Whether entry n may change the word kept: a hook's that took writes of the person's own hand, each in the
    chain, before it, made with no call out and taken once; or the band's look, made with no call out, or the entry
    right after one, which carries the word that look put back."""
    entry = held["chain"][str(n)]
    prior = held["chain"].get(str(n - 1))
    if (
        prior is not None
        and prior["by"] == "hand"
        and prior.get("look") is True
        and not prior.get("during")
        and not _in_call(held, n - 1)
    ):
        return True
    if entry["by"] == "hand":
        return bool(entry.get("look")) and not entry.get("during") and not _in_call(held, n)
    took = entry.get("took")
    if not isinstance(took, list) or not took:
        return False
    for each in took:
        hand = held["chain"].get(str(each)) if type(each) is int and each < n and each not in named else None
        if not hand or hand["by"] != "hand" or hand.get("look") or hand.get("during") or _in_call(held, each):
            return False
    return True


def _in_call(held: dict, n: int) -> bool:
    """Whether entry n, a write of the person's own hand of any session or none, lies inside a call the chain shows
    out: begun before it by a hook, within the hour, and neither ended nor let go by its session's turn's end, its
    next prompt or its end; or a call out now, begun before it, by the calls kept. A call ends at the last end the
    chain holds for it before the same id begins again, so an end written before the real one ends nothing."""
    entry, chain = held["chain"][str(n)], held["chain"]
    hooked = [(m, chain[str(m)]) for m in _numbers(held) if chain[str(m)]["by"] == "hook"]
    for m, pre in hooked:
        if m >= n or pre.get("event") != "PreToolUse" or not pre.get("call"):
            continue
        later = [(k, each) for k, each in hooked if k > m]
        again = [k for k, each in later if each.get("event") == "PreToolUse" and each.get("call") == pre["call"]]
        bound = min(again, default=float("inf"))
        ends = [k for k, each in later if k < bound and each.get("event") in ENDS and each.get("call") == pre["call"]]
        let_go = any(
            m < k < n and each.get("event") in LET_GO and each.get("session") == pre.get("session") for k, each in later
        )
        if n < max(ends, default=bound) and not let_go and 0 <= entry.get("at", 0) - pre.get("at", 0) < CALL_SECONDS:
            return True
    return any(0 <= entry.get("at", 0) - each.get("at", 0) < CALL_SECONDS for each in held["calls"].values())


def _anchored(held: dict, anchors: list[dict]) -> bool:
    """Whether the chain is the one the anchors saw, grown since: none cut shorter, none rewritten."""
    numbers = _numbers(held)
    for anchor in anchors:
        if not numbers or anchor["n"] > numbers[-1]:
            return False
        if anchor["n"] >= numbers[0] and _digest(held["chain"][str(anchor["n"])]) != anchor["head"]:
            return False
    return True


def _changed(where: Path, held: dict, now: dict, when: str, tool: str, plans=None) -> list[Change]:
    """Each file whose state is not the one the tool last recorded, with whose the change was: the person's own
    hand's, as it recorded it, in a call or out of one; a proposal's or a frame file's; or another hand's. A plan no
    longer in the frame is no longer kept, silently: its own records gone since are no change, and one back with the
    very bytes a hook left there is none either, as its plan's file came back."""
    was, found = held["files"], []
    hands = [entry for entry in _since_hook(held) if entry["by"] == "hand"]
    wanted = None if plans is None else {machine.plan_folder(plan) for plan in plans if plan}
    for name in sorted(set(was) | set(now)):
        if was.get(name) == now.get(name):
            continue
        digest = machine._plan_digest(name)
        if digest is not None and wanted is not None and digest not in wanted:
            continue  # a plan no longer in the frame is no longer kept: silent
        ours = held.get(CONTENT, {}).get(name) if name not in was else None
        if ours is not None and ours == _content(where, name):
            continue
        if not machine.watched(name, plans) and FRAME_FILE.fullmatch(name) is None:
            continue  # a file no longer kept, as an older release's watch recorded it, such as an account's
        if name.startswith(f"{machine.PROPOSALS}/"):
            kind = "proposal"  # propose's own write is recorded, so one changed is another hand's
        elif not machine.watched(name, plans):
            writer = next((entry for entry in reversed(hands) if name in entry.get("wrote", {})), None)
            if writer is not None and writer["wrote"][name] == now.get(name) and not writer["during"]:
                continue  # written by the person's own writer as it ticked it, which the band tells
            kind = "frame"
        else:
            writer = next((entry for entry in reversed(hands) if name in entry.get("wrote", {})), None)
            mine = writer is not None and writer["wrote"][name] == now.get(name)
            if mine and writer.get("look"):
                continue  # put back by the band's look, which tells it itself
            if mine and name not in OWN and not writer["during"]:
                continue  # a record the tool's own writer kept between calls, as a review is
            kind = "foreign" if not mine else "hand-in-call" if writer["during"] else "hand"
        found.append(Change(name, kind, when, tool))
    return found


def _since_hook(held: dict) -> list[dict]:
    """The entries since the hooks last looked: a hook's own write in the middle of its event is no look, nor a
    session's end or a stopped turn, which lets calls go and records no file, so a write of the person's own hand
    before it is still theirs at the next look."""
    numbers = _numbers(held)
    last = max(
        (
            n
            for n in numbers
            if held["chain"][str(n)]["by"] == "hook"
            and held["chain"][str(n)].get("event") not in (KEPT, "SessionEnd", STOPPED)
        ),
        default=-1,
    )
    return [held["chain"][str(n)] for n in numbers if n > last]


def _take(held: dict, event: str, session: str) -> list[int]:
    """Takes the person's own writes as theirs, in order: one made while a call was out never, nor one the chain
    shows lay inside a call whatever it says; one made between calls once the turn it fell in is over, so at the
    next prompt, or at once where the session has no turn yet. Gives the writes it took, but the band's looks."""
    kept, chain, took = held["kept"], held["chain"], []
    start = float("inf") if event in WINDOW else _turn_start(held, session)
    for n in [n for n in _numbers(held) if n > kept["upto"]]:
        entry = chain[str(n)]
        if entry["by"] == "hand" and not entry.get("during") and not _in_call(held, n):
            if n > start:
                break
            took += [] if entry.get("look") else [n]
            gone = set(entry.get("unticked", []))  # a retired plan's ticks, out of approved.json by the same hand
            kept["ticks"] = sorted((set(kept["ticks"]) - gone) | set(entry.get("ticked", [])))
            kept["sets"] = {**kept["sets"], **(entry.get("sets") or {})}
            if entry.get("switch") in ("on", "off"):
                kept["switch"] = entry["switch"]
            if entry.get("filters") == "on":
                kept["filters"] = "on"
            elif entry.get("filters") == "off":
                kept.pop("filters", None)
        kept["upto"] = n
    return took


def _pending(held: dict, name: str) -> bool:
    """Whether a write of the person's own hand to this file waits to be taken."""
    return any(
        entry["by"] == "hand" and name in entry.get("wrote", {}) and not entry.get("during") and not entry.get("look")
        for n, entry in ((n, held["chain"][str(n)]) for n in _numbers(held))
        if n > held["kept"]["upto"]
    )


def _turn_start(held: dict, session: str) -> float:
    """Where the session's turn began in the chain: its last prompt or start, else its first entry; a session with
    none yet is at no turn."""
    mine = [
        n
        for n in _numbers(held)
        if held["chain"][str(n)].get("session") == session and held["chain"][str(n)]["by"] == "hook"
    ]
    begun = [n for n in mine if held["chain"][str(n)].get("event") in WINDOW]
    return float(begun[-1]) if begun else float(mine[0]) if mine else float("inf")


def _less_ended(calls: dict, session: str, ended: float, running: Optional[list]) -> dict:
    """The calls out but those of the session begun before its turn ended, which never end now, all but a call of an
    agent in `running`, or of any agent where that is none."""
    return {
        key: each
        for key, each in calls.items()
        if each.get("session") != session
        or not each["at"] < ended
        or (each.get("agent") and (running is None or each["agent"] in running))
    }


def _calls(
    held: dict,
    event: str,
    session: str,
    call: str,
    tool: str,
    changes: list,
    agent: str = "",
    ended: float = 0,
    running: Optional[list] = None,
) -> list:
    """The calls out: each change found goes to every call out, to be told after it; a call begun is added, with
    what was found as it began; a call ended is let go, and what was found while it was out is told with this. What a
    turn left out goes at its end and at the next prompt (`_less_ended`), by when it `ended` as the event says it; where
    the event says nothing, a turn's end is now, and a prompt goes by the last one kept."""
    _age(held)
    calls = held["calls"]
    if event == "Stop":  # the session's own calls still out were denied, but one that started an agent
        agents = {key: each for key, each in calls.items() if each.get("tool") in AGENTS}
        held["calls"] = calls = {**_less_ended(calls, session, ended or time.time(), running), **agents}
    if event == "UserPromptSubmit":
        stops = [each for each in held["chain"].values() if each.get("event") == "Stop"]
        last = max((each["at"] for each in stops if each.get("session") == session), default=0)
        held["calls"] = calls = _less_ended(calls, session, ended or last, running)
    if event in ("PostToolUse", "PostToolUseFailure"):
        over = calls.pop(call, None)
        carried = [Change(*each) for each in over["found"]] if over else []
        changes = [*carried, *(change for change in changes if change not in carried)]
    for each in calls.values():
        each["found"] = [
            *each["found"],
            *(list(change._replace(when="during", tool=each.get("tool", ""))) for change in changes),
        ]
    if event == "PreToolUse" and call:
        calls[call] = {
            "session": session,
            "tool": tool,
            "at": time.time(),
            "found": [list(change) for change in changes],
            **({"agent": agent} if agent else {}),  # the subagent whose call it is, absent for the session's own
        }
    return changes


def _age(held: dict) -> None:
    """Lets go a call out past the hour, and a check's command whose hook no longer lives."""
    held["calls"] = {
        call: each
        for call, each in held["calls"].items()
        if time.time() - each["at"] < CALL_SECONDS and (type(each.get("pid")) is not int or host.alive(each["pid"]))
    }


def _append(held: dict, entry: dict) -> None:
    held["rows"] = [*held["rows"], *([entry["row"]] if entry.get("row") else []), *(entry.get("rows") or [])][-ROWS:]
    numbers = _numbers(held)
    n = numbers[-1] + 1 if numbers else held["kept"]["upto"] + 1
    entry = {**entry, "n": n, "prev": _digest(held["chain"][str(n - 1)]) if str(n - 1) in held["chain"] else ""}
    newest = max(
        [n for n in numbers if held["chain"][str(n)]["by"] == "hand" and held["chain"][str(n)].get("sets")]
        + ([n] if entry["by"] == "hand" and entry.get("sets") else []),
        default=-1,
    )
    if newest > held.get("boundary", -1):
        held["boundary"] = newest
    entry["state"] = _state(held)
    entry["word"] = _kept_digest(held["kept"])
    held["chain"][str(n)] = entry
    kept = _kept_from(held)
    for old in _numbers(held)[:-KEEP]:
        if old >= kept:  # the oldest write of a hand that no hook has taken or looked past yet, and all after it
            break
        del held["chain"][str(old)]


def _kept_from(held: dict) -> float:
    """Where the chain is kept from whatever its length: the oldest entry of the person's own hand, or of the band's
    look, that no hook has taken yet or looked past since, so a long run's own writes never drop the person's word
    before it is taken, nor tell the look's own writes as another hand's."""
    numbers = _numbers(held)
    looked = max(
        (n for n in numbers if held["chain"][str(n)]["by"] == "hook" and held["chain"][str(n)].get("event") != KEPT),
        default=-1,
    )
    waiting = [n for n in numbers if held["chain"][str(n)]["by"] == "hand" and (n > held["kept"]["upto"] or n > looked)]
    waiting += held["chain"][str(looked)].get("took") or [] if looked >= 0 else []  # the newest look's licence
    return min(waiting, default=float("inf"))


def _write(where: Path, held: dict) -> None:
    held = {key: held[key] for key in ("chain", "files", "calls", "kept", "rows", CONTENT, "boundary") if key in held}
    machine.write_whole(where / WATCH, json.dumps(held, ensure_ascii=False, sort_keys=True) + "\n")
    event = _EVENT.get()
    if event is not None:
        event.wrote(where, held)


def _numbers(held: dict) -> list[int]:
    return sorted(int(key) for key in held["chain"])


def _digest(entry: dict) -> str:
    return claims.digest("watch-entry", entry)


def _state(held: dict) -> str:
    if "boundary" in held:
        return claims.digest("watch-state", held["files"], held["calls"], held["kept"], held["boundary"])
    return claims.digest("watch-state", held["files"], held["calls"], held["kept"])


def _kept_digest(kept: dict) -> str:
    filters = ("filters",) if kept.get("filters") == "on" else ()  # a watch kept before filter trust digests the same
    return claims.digest("watch-kept", sorted(kept["ticks"]), kept["sets"], kept["switch"], *filters)
