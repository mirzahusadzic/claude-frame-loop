"""Up: each claim's tension from the person's ticks and how each piece stands; a row above the pieces due once what
rests on it passed; and equilibrium.

Nothing here calls anything. Each answer is what the frame files, the ticks and the pieces show now, and nothing is
stored as done.
"""

from __future__ import annotations

from typing import NamedTuple, Optional

from frameloop import approval, claims, ledger

CLOSED = ("fulfilled", "rest")


class Standing(NamedTuple):
    tension: str  # open, unread, opened, fulfilled, rest, or project: not ticked by the person
    mismatch: bool  # a reading that stands goes against the claim's prediction


class Piece(NamedTuple):
    """How a row of a piece stands now, as the chain and the kept readings show it: its piece declared done, its
    piece's address moved since that done, every command of it held at the address now, a command of it failing at
    its last run, the row's kept reading at the address now that stands, and whether the row was ever judged."""

    done: bool
    moved: bool
    checked: bool
    failing: bool
    reading: Optional[dict]
    ever: bool
    parts: tuple = ()  # each part it reads, as (words, its reading's outcome at the address now, or None)
    held: tuple = ()  # each command of it, as (words, whether it held at the address now)
    across: bool = False  # opened across a contract of its plan that did not hold at its last run
    closed: tuple = ()  # the words of each part the person closed as it stands: never read, settled for the row above


def standings(
    tree: claims.Tree,
    ticks: set[str],
    on: bool,
    sets: Optional[dict] = None,
    failing: frozenset = frozenset(),
    pieces: Optional[dict] = None,
) -> dict:
    """Each claim's standing by (place, claim id). With the reading off nothing is fulfilled. A row of a piece stands
    with its piece (`pieces`), a row above the pieces by its own reading once it is due, and a row of no piece known
    is unread. A place whose claims or holds are not the set the person ticked there opens every claim of theirs it
    holds, and so does each place in `failing`, where a path rule did not hold at its last change, until it holds."""
    shown: dict = {}
    sets = sets or {}
    reaches: dict = {}  # each frame's reach, built once however many rows above it holds
    closed: dict = {}  # each frame's rows above, as `tasks` gives them, built once

    def standing(place: str, frame: dict, claim: dict) -> Standing:
        cid = claims.row_id(place, claim)
        if not approval.claim_is_persons(ticks, place, frame, claim):
            return Standing("project", False)
        if claim["state"] != "open":
            return Standing(claim["state"], False)
        if claims.drift(frame, sets.get(place)) or place in failing:
            return Standing("open", False)
        if place not in reaches:
            reaches[place], closed[place] = ledger.reach(frame), tasks(frame)
        if claim["owner"] == "parts":
            due_ = on and due(place, frame, claim, pieces or {}, reaches[place])
            return above_standing((pieces or {}).get((place, cid)), due_, ledger.self_checked(frame, claim))
        row = piece_row(frame, claim)
        if row is not None and spent(frame, row, reaches[place], closed[place]):
            return Standing("rest", False)  # its every row above closed by the person: it opens no more
        if (place, cid) in (pieces or {}):
            return piece_standing(pieces[(place, cid)], claim, on)
        return Standing("unread", False)  # no piece known: with the reading off, as no snapshot was made

    for place in sorted(tree.frames):
        frame = tree.frames[place]
        for claim in sorted(frame["claims"], key=lambda each: each["owner"] == "parts"):  # a row above its pieces last
            shown[(place, claims.row_id(place, claim))] = standing(place, frame, claim)
    return shown


def _items(frame: dict, row: dict) -> list[tuple]:
    """Each item of a piece, as (its id, whether it is a part, the part or the command): its parts, then its
    commands."""
    parts = [(part["id"], True, part) for part in (row.get("ledger") or {}).get("parts") or []]
    held = [
        (h.get("ledger", {}).get("id"), False, h)
        for h in frame["holds"]
        if h.get("piece") == row["words"] and claims.plan_of(h) == claims.plan_of(row)
    ]
    return parts + held


def holding(place: str, frame: dict, row: dict, pieces: dict, reach: dict) -> set:
    """The ids of the rows above that a piece holds open, by its items: each that an item of it rests on, where
    the piece is not done, moved since its done or failing a command, or that item did not pass there. A part read
    passes where its reading rests, a command where it held; a part that needs opening passes nothing, and a risk the
    person took holds nothing. A row above it rests on through no item of its own, it holds until every row of it
    passed, as a piece whole. None where the person closed the piece, as a risk they took."""
    if row["state"] == "rest":
        return set()
    now = pieces.get((place, claims.row_id(place, row)))
    outcome, held = (dict(now.parts), dict(now.held)) if now is not None else ({}, {})
    shut = set(now.closed) if now is not None else set()
    found, reached = set(), set()
    for ident, is_part, item in _items(frame, row):
        reached |= reach.get(ident, set())
        if is_part and item["words"] in shut:  # closed by the person as it stands: settled, never read
            ok = True
        elif is_part and (item.get("check") or {}).get("how") not in ledger.READ:
            if item["role"] == "unknown":  # a risk the person took
                continue
            ok = False  # it needs opening into rows that can be checked
        else:
            ok = outcome.get(item["words"]) == "rests" if is_part else held.get(item["words"], False)
        if now is None or not now.done or now.moved or now.across or now.failing or not ok:  # opened: all of it
            found |= reach.get(ident, set())
    whole = _rests(row) - reached
    return found | (whole if whole and not _passed(place, frame, row, pieces) else set())


def tasks(frame: dict) -> dict:
    """Each row above the pieces of a frame, by its plan and its ledger id: whether the person closed it."""
    return {
        (claims.plan_of(each), (each.get("ledger") or {}).get("id")): each["state"] == "rest"
        for each in frame["claims"]
        if each["owner"] == "parts" and each["narrows"] is None
    }


def spent(frame: dict, row: dict, reach: dict, closed: Optional[dict] = None) -> bool:
    """A piece every row above it serves, one at least, the person closed: its work stays as they closed it, so it
    opens no more, runs no command, is read no more and keeps no plan from finishing. `closed` is `tasks`, built once
    by a caller that asks for many."""
    closed = tasks(frame) if closed is None else closed
    plan = claims.plan_of(row)
    served = {ident for at in _rests(row) for ident in reach.get(at, {at})}
    for ident, _, _ in _items(frame, row):
        served |= reach.get(ident, set())
    mine = [closed[(plan, ident)] for ident in served if (plan, ident) in closed]
    return bool(mine) and all(mine)


def piece_row(frame: dict, claim: dict) -> Optional[dict]:
    """The piece's own row of a row of the work: itself, or the row it narrows in its own plan."""
    if claim["narrows"] is None:
        return claim
    said, plan = claim["narrows"].get("words"), claims.plan_of(claim)
    return next(
        (
            each
            for each in frame["claims"]
            if each["narrows"] is None and each["words"] == said and claims.plan_of(each) == plan
        ),
        None,
    )


def _rests(row: dict) -> set:
    """The ids of the rows above a piece's own row names among what it rests on."""
    return {ref.get("id") for ref in (row.get("ledger") or {}).get("rests") or []}


def _passed(place: str, frame: dict, row: dict, pieces: dict) -> bool:
    """Whether every row of a piece passed, its own and those put with it."""
    rows = [
        row,
        *(
            each
            for each in frame["claims"]
            if (each["narrows"] or {}).get("words") == row["words"] and claims.plan_of(each) == claims.plan_of(row)
        ),
    ]
    for each in rows:
        now = pieces.get((place, claims.row_id(place, each)))
        if now is None or piece_standing(now, each, True).tension != "fulfilled":
            return False
    return True


def due(place: str, frame: dict, claim: dict, pieces: dict, reach: Optional[dict] = None) -> bool:
    """A row above the pieces of a frame of pieces is due when one item of the work or more rests on it, at any
    depth, and no piece holds it open (`holding`): each part or command resting on it passed, whatever else its
    piece holds."""
    ident = (claim.get("ledger") or {}).get("id")
    reach = reach if reach is not None else ledger.reach(frame)  # built once by a caller that asks for many
    rows = [each for each in frame["claims"] if each["owner"] == "work" and each["narrows"] is None]
    resting = [
        each
        for each in rows
        if ident in _rests(each) or any(ident in reach.get(at, set()) for at, _, _ in _items(frame, each))
    ]
    return bool(resting) and not any(ident in holding(place, frame, each, pieces, reach) for each in resting)


def above_standing(now: Optional[Piece], due: bool, own: bool = False) -> Standing:
    """A row above the pieces: open until it is due, every piece resting on it passed; then fulfilled where its own
    reading at its address now rests, open where that reading does not, and unread before it is read. No row above
    passes by its pieces alone, but one with a check of its own (`own`, `ledger.self_checked`): due, its check and
    all resting on it passed, it is fulfilled, and no reading of its words, before or since, counts."""
    if not due:
        return Standing("open", False)
    if own:
        return Standing("fulfilled", False)
    if now is None or now.reading is None or now.reading["outcome"] == "unread":
        return Standing("unread", False)
    return Standing("fulfilled" if now.reading["outcome"] == "rests" else "open", False)


def piece_standing(now: Piece, claim: dict, on: bool) -> Standing:
    """A row of a piece, read with its piece and never by itself: open where a command of its piece failed; opened
    where its piece moved since it was done; fulfilled where its piece is done, checked and its reading at the
    address now rests, open where that reading does not; unread otherwise, and always with the reading off but where
    a change opened it."""
    if now.failing:
        return Standing("open", False)
    if now.moved:
        return Standing("opened", False)
    rows = {part["words"] for part in (claim.get("ledger") or {}).get("parts") or []}
    if rows and rows <= set(now.closed) and not now.held:  # every row closed by the person, no command to hold it:
        return Standing("rest", False)  # closed by them, as a risk they took
    if claim["step"] is None:  # a piece its commands alone show: it passes as they hold at its done, with no reading;
        # one with no command shows nothing, so it never passes so
        return Standing("fulfilled" if on and now.done and now.checked and now.held else "unread", False)
    if not on or not now.done or not now.checked or now.reading is None or now.reading["outcome"] == "unread":
        return Standing("unread", False)
    tension = "fulfilled" if now.reading["outcome"] == "rests" else "open"
    return Standing(tension, tension != claim["predicts"])


def ready(
    tree: claims.Tree, ticks: set[str], shown: dict, sets: Optional[dict] = None, failing: frozenset = frozenset()
) -> bool:
    """Equilibrium: a frame with every file taken, every claim fulfilled, at rest or refused with no mismatch, every
    hold the person's, and every place as the person ticked it, so that nothing is open and no tick is waited for."""
    if tree.faults or not shown or any(s.tension not in CLOSED or s.mismatch for s in shown.values()):
        return False
    if failing or any(claims.drift(tree.frames.get(place), held) for place, held in (sets or {}).items()):
        return False
    for place, frame in tree.frames.items():
        if not all(approval.hold_is_persons(ticks, place, hold) for hold in frame["holds"]):
            return False
    return True


def borne(tree: claims.Tree, changed: list[str]) -> list:
    """The claims a change bears on, by (place, claim id): those owned by the work at a place it touched."""
    return [
        (place, claims.row_id(place, each))
        for place, frame in sorted(tree.frames.items())
        if any(claims.inside(path, place) for path in changed)
        for each in frame["claims"]
        if each["owner"] == "work"
    ]
