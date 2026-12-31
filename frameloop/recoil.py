"""Up: each claim's tension from the person's ticks and how each piece stands; a row above the pieces passed once what
rests on it passed; and equilibrium.

Nothing here calls anything. Each answer is what the frame files, the ticks and the pieces show now, and nothing is
stored as done.
"""

from __future__ import annotations

from typing import NamedTuple, Optional

from frameloop import approval, claims, ledger, words

# Where nothing is open: passed, closed by the person, or documents alone, which settle by their commands unread.
CLOSED = ("fulfilled", "rest", "documents")
# Where no answer came, as no review could give one, or none was asked with Scope off: never passed.
UNANSWERED = ("unreviewed", "skipped")
# Where the work is asked nothing more: closed, or unanswered, which a plan may finish with and is never ready with.
SETTLED = (*CLOSED, *UNANSWERED)
# How each piece is to stand, whatever a row of it that needs opening leaves to the person (`predicts` in the frame).
PLANNED = "fulfilled"


class Standing(NamedTuple):
    tension: str  # open, unread, opened, fulfilled, unreviewed, skipped, rest, documents, or project: not the person's
    mismatch: bool  # an answer that stands goes against the claim's prediction


class Piece(NamedTuple):
    """How a row of a piece stands now, as the chain and the kept reviews show it: its piece declared done, its
    piece's address moved since that done, every command of it held at the address now, a command of it failing at
    its last run, and what was answered for the row at the address now, by its `outcome` and `why`."""

    done: bool
    moved: bool
    checked: bool
    failing: bool
    answer: Optional[dict]
    parts: tuple = ()  # each row its review answers for, as (words, what stands at the address now or None, why)
    held: tuple = ()  # each command of it, as (words, whether it held at the address now)
    across: bool = False  # opened across a contract of its plan that did not hold at its last run
    closed: tuple = ()  # the words of each row the person closed as it stands: never asked, settled for the task above
    documents: bool = False  # done, not moved, and its own work documents alone: never reviewed (`piece.documents`)
    shut: tuple = ()  # its own files nobody can read now: nothing of it passes until they can be (`review.unread`)
    address: Optional[str] = None  # its piece's address now, which a one-time attempt at it is held to


def standings(
    tree: claims.Tree,
    ticks: set[str],
    on: bool,
    sets: Optional[dict] = None,
    failing: frozenset = frozenset(),
    pieces: Optional[dict] = None,
    adrift: Optional[dict] = None,
) -> dict:
    """Each claim's standing by (place, claim id). With the check off nothing is fulfilled, and a row above the pieces
    is open but where its every piece is documents alone or settled by the person. A row of a piece stands with its
    piece (`pieces`), a row above the pieces by the pieces under it, and a row of no piece known is unread. A plan whose
    claims or holds are not the set the person ticked there opens every claim of theirs it holds: those of `adrift` by
    place (`proposal.adrift`), or, with none given, every plan of a place that drifts. So does each place in `failing`,
    where a path rule did not hold at its last change, until it holds; but a finished plan stands as it did when it
    finished (`finish`)."""
    shown: dict = {}
    if adrift is None:
        drifted = [place for place, frame in tree.frames.items() if claims.drift(frame, (sets or {}).get(place))]
        adrift = {place: claims.plans(tree.frames[place]) for place in drifted}
    reaches: dict = {}  # each frame's reach, built once however many rows above it holds
    closed: dict = {}  # each frame's rows above, as `tasks` gives them, built once

    def standing(place: str, frame: dict, claim: dict) -> Standing:
        cid = claims.row_id(place, claim)
        if not approval.claim_is_persons(ticks, place, frame, claim):
            return Standing("project", False)
        if claim["state"] != "open":
            return Standing("unreviewed" if accepted(claim) else claim["state"], False)
        if claims.plan_of(claim) in tree.over:  # finished: it stands as it did then, whatever changed since
            return Standing(tree.over[claims.plan_of(claim)]["rows"].get(cid, "unread"), False)
        if claims.plan_of(claim) in adrift.get(place, ()) or place in failing:
            return Standing("open", False)
        if place not in reaches:
            reaches[place], closed[place] = ledger.reach(frame), tasks(frame)
        if claim["owner"] == "parts":
            tension = above(place, frame, claim, pieces or {}, reaches[place])
            # no switch has a document read, nor what the person settled
            return Standing(tension if on or tension in ("documents", "rest") else "open", False)
        row = piece_row(frame, claim)
        if row is not None and spent(frame, row, reaches[place], closed[place]):
            return Standing("rest", False)  # its every row above closed by the person: it opens no more
        if (place, cid) in (pieces or {}):
            return piece_standing(pieces[(place, cid)], claim, on)
        return Standing("unread", False)  # no piece known: with the check off, as no snapshot was made

    for place in sorted(tree.frames):
        frame = tree.frames[place]
        for claim in sorted(frame["claims"], key=lambda each: each["owner"] == "parts"):  # a row above its pieces last
            shown[(place, claims.row_id(place, claim))] = standing(place, frame, claim)
    return shown


def accepted(row: dict) -> bool:
    """Whether the person took a step too large to review as it stands, which its ground says: closed by them, and
    never told as passed, so what rests on it reads not reviewed."""
    lead = words.ACCEPTED.split("{")[0]
    return row["state"] == "rest" and row.get("whose") == "person" and str(row.get("ground")).startswith(lead)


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


def holding(place: str, frame: dict, row: dict, pieces: dict, reach: dict, answered: tuple = ("rests",)) -> set:
    """The ids of the rows above that a piece holds open, by its items: each that an item of it rests on, where the
    piece is not done, moved since its done or failing a command, or that item did not pass there. A row its review
    answers for passes where what stands for it is one of `answered`, a command where it held; a row that needs
    opening holds until the person closes it, and a risk they took holds nothing, nor a row they closed, whatever its
    piece does next, nor a row of a piece of documents alone. A row above it rests on through no item of its own, it
    holds until every row of it passed, as a piece whole. None where the person closed the piece, as a risk they took;
    all of them where they took it with no review, unless `answered` counts one not reviewed."""
    if row["state"] == "rest":
        if not accepted(row) or "unreviewed" in answered:
            return set()
        return _rests(row).union(*(reach.get(ident, set()) for ident, _, _ in _items(frame, row)))
    now = pieces.get((place, claims.row_id(place, row)))
    outcome = {said: found for said, found, _ in now.parts} if now is not None else {}
    held = dict(now.held) if now is not None else {}
    shut, marked = set(now.closed) if now is not None else set(), ledger.marked(row)
    found, reached = set(), set()
    for ident, is_part, item in _items(frame, row):
        reached |= reach.get(ident, set())
        if is_part and item["words"] in shut:  # closed by the person: settled, however its lines change
            continue
        if is_part and (item.get("check") or {}).get("how") not in ledger.READ:
            if item["words"] not in marked:  # a risk the person took
                continue
            ok = False  # nothing here answers for it: the person does, once all else is settled
        elif is_part and now is not None and now.documents:  # documents alone: never read, settled by its commands
            ok = True
        else:
            ok = outcome.get(item["words"]) in answered if is_part else held.get(item["words"], False)
        if now is None or not now.done or now.moved or now.across or now.failing or not ok:  # opened: all of it
            found |= reach.get(ident, set())
    whole = _rests(row) - reached
    return found | (whole if whole and not _passed(place, frame, row, pieces, answered) else set())


def let_go(frame: dict, row: dict, now: Optional[Piece], reach: dict) -> set:
    """The ids of the rows above that a piece serves through rows the person closed and nothing else of it: what the
    piece does next is told under none of them."""
    shut = set(now.closed) if now is not None else set()
    through: dict = {True: set(), False: set()}
    for ident, is_part, item in _items(frame, row):
        through[is_part and item["words"] in shut] |= reach.get(ident, set())
    return through[True] - through[False]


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


def _passed(place: str, frame: dict, row: dict, pieces: dict, answered: tuple) -> bool:
    """Whether every row of a piece passed, its own and those put with it, or settled as closed by the person or as
    documents alone, or as not reviewed or skipped where that is one of `answered`."""
    settled = (*CLOSED, *answered)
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
        if now is None or piece_standing(now, each, True).tension not in settled:
            return False
    return True


def above(place: str, frame: dict, claim: dict, pieces: dict, reach: Optional[dict] = None) -> str:
    """How a row above the pieces of a frame stands, by the pieces under it alone; what a review then said of its own
    words is laid over it (`whole.laid`). Open until an item of the work or more rests on it, at any depth, and no piece
    holds it open (`holding`), each row or command resting on it passed, whatever else its piece holds. Then fulfilled,
    where one of its own passed (`_shown`), else documents where a piece under it is documents alone, and rest where
    nothing but what the person settled is under it, a row they closed or a risk they took. Where only rows no review
    was asked about hold it, it is skipped, and unreviewed where only those and rows no review could answer for do."""
    ident = (claim.get("ledger") or {}).get("id")
    reach = reach if reach is not None else ledger.reach(frame)  # built once by a caller that asks for many
    resting = [
        each
        for each in frame["claims"]
        if each["owner"] == "work" and each["narrows"] is None
        if ident in _rests(each) or any(ident in reach.get(at, set()) for at, _, _ in _items(frame, each))
    ]
    if not resting:
        return "open"
    if any(ident in holding(place, frame, each, pieces, reach) for each in resting):
        for tension, given in (("skipped", ("rests", "skipped")), ("unreviewed", ("rests", "skipped", "unreviewed"))):
            if not any(ident in holding(place, frame, each, pieces, reach, given) for each in resting):
                return tension
        return "open"
    if any(_shown(place, frame, each, pieces, reach, ident) for each in resting):
        return "fulfilled"
    known = [pieces.get((place, claims.row_id(place, each))) for each in resting]
    return "documents" if any(now is not None and now.documents for now in known) else "rest"


def _shown(place: str, frame: dict, row: dict, pieces: dict, reach: dict, ident: str) -> bool:
    """Whether a piece that holds a row above it open no more shows that very row: an item of it that rests there, at
    any depth, was answered yes or held, or, where the row above rests on the piece as a whole, a row of the piece
    passed. Another row's answer in the same piece shows nothing of it, nor does what the person closed or took, nor a
    piece of documents alone, whose commands held and which nobody read."""
    now = pieces.get((place, claims.row_id(place, row)))
    if now is None or row["state"] == "rest" or now.documents:
        return False
    mine = [(is_part, item) for at, is_part, item in _items(frame, row) if ident in reach.get(at, set())]
    if not mine:
        return piece_standing(now, row, True).tension == "fulfilled"
    outcome, held = {said: got for said, got, _ in now.parts}, dict(now.held)
    return any(outcome.get(item["words"]) == "rests" if part else held.get(item["words"]) for part, item in mine)


def piece_standing(now: Piece, claim: dict, on: bool) -> Standing:
    """A row of a piece, reviewed with its piece and never by itself: closed where the person closed every row of it and
    no command holds it, however its lines change; open where a command of its piece failed; opened where its piece
    moved since it was done; documents where its piece is done, its own work documents alone and its
    commands held, never reviewed and never passed; fulfilled where its piece is done, checked and every row of it
    was answered yes at the address now, open where one was answered no or its change was too large to review,
    unreviewed where no review could be made, and skipped where none was asked about it, as Scope was off; unread
    otherwise, and always with the check off but where a change opened it. One that would be fulfilled is open, as the
    plan says, while a row of it that needs opening waits for the person (`ledger.marked`); it hides nothing else."""
    parts = (claim.get("ledger") or {}).get("parts") or []
    asked = [part["words"] for part in parts if (part.get("check") or {}).get("how") in ledger.READ]
    marked = ledger.marked(claim)
    settled = {*asked, *marked}  # what the person can close; any other part is a risk they took
    if settled and settled <= set(now.closed) and not now.held:  # each closed by the person, no command to hold it:
        return Standing("rest", False)  # closed by them, as a risk they took
    if now.failing:
        return Standing("open", False)
    if now.moved:
        return Standing("opened", False)
    if now.documents and now.checked:  # no model reads a document: it settles by its commands, whatever the switch
        return Standing("documents", False)
    waits = bool(set(marked) - set(now.closed))
    if claim["step"] is None or (marked and not asked):  # its commands alone show it: it passes as they hold at its
        # done, with no review; one with no command shows nothing, so it never passes so
        shows = on and now.done and now.checked and (waits or now.held)
        return Standing("unread" if not shows else "open" if waits else "fulfilled", False)
    if not on or not now.done or not now.checked or now.answer is None or now.answer["outcome"] == "unread":
        return Standing("unread", False)
    given = now.answer["outcome"]
    if given in UNANSWERED:
        return Standing(given, False)
    tension = "fulfilled" if given == "rests" else "open"
    return Standing("open" if waits else tension, tension != PLANNED)


def ready(
    tree: claims.Tree, ticks: set[str], shown: dict, sets: Optional[dict] = None, failing: frozenset = frozenset()
) -> bool:
    """Equilibrium: a frame with every file taken, every claim fulfilled, at rest or refused with no mismatch, every
    hold the person's, and every place as the person ticked it, so that nothing is open and no tick is waited for."""
    if tree.faults or not shown or any(s.tension not in CLOSED or s.mismatch for s in shown.values()):
        return False
    if failing or any(claims.drift(tree.frames.get(at), held, ticks, at) for at, held in (sets or {}).items()):
        return False
    for place, frame in tree.frames.items():
        if not all(approval.hold_is_persons(ticks, place, hold) for hold in frame["holds"]):
            return False
    return True


def borne(tree: claims.Tree, changed: list[str]) -> list:
    """The claims a change bears on, by (place, claim id): those owned by the work at a place it touched, but for a risk
    the person took, which no work answers for."""
    return [
        (place, claims.row_id(place, each))
        for place, frame in sorted(tree.frames.items())
        if any(claims.inside(path, place) for path in changed)
        for each in frame["claims"]
        if each["owner"] == "work" and each.get("ground") != words.RISK_TAKEN
    ]
