"""The one attempt a lens's own reviewer has at a step, where the person has it asked once a step: written down before
anything is sent, with none of the code in it, and spent from then on whatever comes of it. A reviewer has one at each
step, known by the step's own id, so a mend, a restart or another session never earns it a second.

Each call of a reviewer whose money the person limited is written down here too, asked once or not, with the most it
can cost: set aside before it is sent, and settled by what its answer says it took.

The record counts only while the watch vouches for it. Where it cannot be trusted or written, nothing is sent.

Only the person's own hand gives a reviewer one more attempt at a step (`give`), or begins the record again."""

import json
import uuid
from pathlib import Path
from typing import NamedTuple, Optional

from frameloop import claims, machine, watch, words

FILE = machine.ATTEMPTS
VERSION = 1  # the form of the record
KEEP = 512  # the attempts kept of plans that are no longer open, the newest; one of an open plan is never let go
ANEW = "record"  # what the person names to begin the record again, and no attempt's id
TRIES = 3  # tries at a write, each a wait for the watch's lock


class Unsure(Exception):
    """The record is not as a hook's own write left it, or could not be written: who was asked what is not known."""


class Over(Exception):
    """The most a call can cost is past what is left of its reviewer's money for the plan, given as what is left."""


class Unknown(Exception):
    """No attempt is kept by that name, or the person gave one more in its place before."""


class Attempt(NamedTuple):
    """One attempt before it is sent: its plan, its step by its own id and by its words, who is asked by the model's
    name and its effort, None for the session's own, the lenses, the step's address, which is the version that is seen,
    the digest of the change that is sent, whether it is the one attempt there, and the most it can cost, in the
    router's unit, where its reviewer's money is limited."""

    plan: str
    step: str
    words: str
    model: Optional[str]
    effort: Optional[str]
    lenses: tuple
    address: str
    patch: str
    once: bool = True
    most: Optional[int] = None


def kept(where: Path, every: bool = False) -> list[dict]:
    """Every one-time attempt written down, the oldest first, or with `every` each call; Unsure as `_held` has it."""
    return [each for each in _held(where) if every or each["once"]]


def _held(where: Path) -> list[dict]:
    """Every call written down, the oldest first; Unsure where the record is not the one a hook's own write left, one
    that is gone with it."""
    try:
        raw = machine.mine(where, FILE, machine.RECORD_BYTES)
    except FileNotFoundError:
        raw = None
    except (OSError, ValueError, claims.NotPlain, claims.TooLarge) as why:
        raise Unsure from why
    if not watch.as_left(where, FILE, raw):
        raise Unsure
    return json.loads(raw)["attempts"] if raw is not None else []


def spent(held: list, plan: str, step: str, by: tuple, name: str) -> Optional[dict]:
    """The attempt of `held` that spent a lens's one look at a step: the newest about that lens, whoever had it, else
    the newest its reviewer now, `by` its model and effort, had there about others, as another would show them its
    mend. None where there is none, or the person gave one more in its place."""
    theirs = _theirs(held, plan, step, by, (name,))
    last = next((a for a in reversed(theirs) if name in a["lenses"]), theirs[-1] if theirs else None)
    return None if last is None or "again" in last else last


def _theirs(held: list, plan: str, step: str, by: tuple, names) -> list[dict]:
    """The one-time attempts at a step about any of these lenses, or by this reviewer."""
    return [a for a in held if a["once"] and (a["plan"], a["step"]) == (plan, step) and _alike(a, by, names)]


def _alike(call: dict, by: tuple, names) -> bool:
    return (call["model"], call["effort"]) == by or bool({*call["lenses"]} & {*names})


def given(held: list) -> list[dict]:
    """The attempts of `held` the person gave one more in the place of, which no turn's end has tried to make yet."""
    return [a for a in held if a.get("again") and not a.get("tried")]


def tried(where: Path, plan: str, step: str, by: tuple, names) -> None:
    """The one more attempt the person gave there was tried at a turn's end: one that could not be sent is still theirs,
    and goes out at the step's next done, so no turn's end after this one tells why again."""
    try:
        idents = {a["id"] for a in _theirs(given(_held(where)), plan, step, by, names)}
    except Unsure:
        return
    if idents:
        _again(where, lambda held: [{**each, "tried": True} if each["id"] in idents else each for each in held])


def give(where: Path, name: str, strict: bool = False, given: Optional[float] = None) -> None:
    """The person's own hand gives a reviewer one more attempt at a step, in the place of the attempt whose id begins
    with `name`: Unknown where there is none, or more than one. `strict` and `given` as for the switch."""

    def write():
        held = _held(where)
        mine = [a["id"] for a in held if a["once"] and "again" not in a and a["id"].startswith(name)]
        if len(mine) != 1:
            raise Unknown
        _keep(where, [{**each, "again": True} if each["id"] in mine else each for each in held])
        return watch.Wrote(None, [FILE])

    watch.hand(where, write, strict=strict, answer=FILE, given=given, of=name)


def anew(where: Path, strict: bool = False, given: Optional[float] = None) -> None:
    """The person's own hand begins the record again, where it can no longer be trusted: every reviewer may then be
    asked once a step as if never asked, and each amount of money is whole. Unknown where it stands as it was left."""

    def write():
        try:
            _held(where)
        except Unsure:
            _keep(where, [])
            return watch.Wrote(None, [FILE])
        raise Unknown

    watch.hand(where, write, strict=strict, answer=FILE, given=given, of=ANEW)


def said(attempt: dict, name: str) -> dict:
    """What an attempt says of a lens, as `lens.answers` gave it: a finding with its sentence and where it stands, in
    the version the attempt saw; nothing in it where none was found; or why there is no answer."""
    if name not in attempt["lenses"]:
        return {"unasked": words.ONCE["had"]}
    found = attempt.get("answers")
    return found.get(name, found) if found is not None else {"why": words.ONCE["lost"]}


def left(held: list, asked: Attempt, limit: int) -> int:
    """What is left of the `limit` a reviewer has for the plan of a call, taken off it each other call of theirs or
    about its lenses, so another reviewer named midway has no money of its own again: each at what it cost, or at the
    most it can where that is not known."""
    by = asked.model, asked.effort
    mine = [a for a in held if a["plan"] == asked.plan and a["most"] is not None and _alike(a, by, asked.lenses)]
    return limit - sum(each.get("cost", each["most"]) for each in mine)


def begin(where: Path, asked: Attempt, at: float, plans=(), limit: Optional[int] = None) -> str:
    """A call written down, before it is sent, by the id it is kept under, the most it can cost set aside in the same
    write. Unsure where the record cannot be trusted or written, or holds the one look of any of its lenses at that step
    by now, and Over where that most is past what is left of the `limit`: then nothing may be sent. `plans` are those
    open."""
    ident = uuid.uuid4().hex

    def added(held: list) -> list:
        by = asked.model, asked.effort
        if asked.once and any(spent(held, asked.plan, asked.step, by, name) for name in asked.lenses):
            raise Unsure
        if limit is not None and asked.most > left(held, asked, limit):
            raise Over(left(held, asked, limit))
        old = [each["id"] for each in held if each["plan"] not in plans][:-KEEP]
        said = {"id": ident, "at": at, **asked._asdict(), "lenses": list(asked.lenses)}
        return [*(each for each in held if each["id"] not in old), said]

    _written(where, added)
    return ident


def settle(where: Path, ident: str, found: dict) -> bool:
    """What came of an attempt, kept with it; False where that could not be written, which leaves it as it was sent:
    spent, with no answer."""
    return _again(where, lambda held: [{**each, **found} if each["id"] == ident else each for each in held])


def told(where: Path, idents) -> bool:
    """The attempts whose answers a turn's end has told now, so none is told as new again: one cut before it was told
    is told by the next."""
    return _again(where, lambda held: [{**each, "told": True} if each["id"] in idents else each for each in held])


def unsent(where: Path, ident: str) -> bool:
    """An attempt that never left this computer, taken back; one that cannot be written stays spent."""
    return _again(where, lambda held: [each for each in held if each["id"] != ident])


def _keep(where: Path, attempts: list) -> None:
    machine.keep_json(where / FILE, {"version": VERSION, "attempts": attempts})


def _again(where: Path, change) -> bool:
    for _ in range(TRIES):
        try:
            _written(where, change)
            return True
        except Unsure:
            continue
    return False


def _written(where: Path, change) -> None:
    """The record as `change` makes it of the attempts it holds, read and written in one hold of the watch's lock, and
    looked at again: only a write the watch recorded as the hook's own counts."""

    def write():
        _keep(where, change(_held(where)))

    try:
        done = watch.kept(where, (FILE,), write, optional=True)
        if done:
            _held(where)
    except OSError as why:
        raise Unsure from why
    if not done:
        raise Unsure
