"""What nobody but the person can settle: the steps a turn's end leaves with nothing more for Claude to do, and the rows
nothing here can check, how each stands, and the one ask of them the picker opens by itself.

An ask is a proposal like any other, kept as one and approved as one, each of its rows by itself. A yes closes the
step or the row; a no keeps the digest of how it stood, so it is neither asked about nor sent back until that moved.
"""

from __future__ import annotations

from pathlib import Path
from typing import Optional

from frameloop import (
    approval,
    claims,
    hold,
    hooks,
    ledger,
    machine,
    proposal,
    recoil,
    review,
    watch,
    whole,
    wider,
    words,
)

FACTS = ("address", "state", "told")  # what an answer rests on: the step's own work, and what is wrong with it


def steps(seen: hooks.Seen) -> dict:
    """Each open step of the person's that something keeps from passing though it was declared done, and each task its
    own review keeps from it though the rows under it passed, by its words, as (its row, how it stands): how an ask of
    it is kept (`proposal.ASKED_KEYS`)."""
    return {**work_steps(seen), **whole.turned_down(seen)}


def work_steps(seen: hooks.Seen) -> dict:
    """The steps among those alone, which say when the tasks of a plan are asked about."""
    found = {}
    for row in (seen.tree.frames.get("") or {"claims": []})["claims"]:
        key = ("", claims.row_id("", row))
        if row["owner"] != "work" or row["narrows"] is not None or row["state"] != "open":
            continue
        state = hooks._piece_state(seen, row["words"], {}, {}) if seen.shown[key].tension != "project" else None
        if state is not None and state[0] != "undone" and state[1] != words.BLOCK_TO_RUN:
            found[row["words"]] = (row, _how(seen, row, key, state))
    return found


def _how(seen: hooks.Seen, row: dict, key: tuple, state: tuple) -> dict:
    now = seen.pieces.get(key)
    return {
        "plan": claims.plan_of(row),
        "step": key[1],
        "state": state[0],
        "why": state[1],
        "address": getattr(now, "address", None),
        "told": _told(seen, row, state, getattr(now, "parts", ())),
    }


def _told(seen: hooks.Seen, row: dict, state: tuple, parts: tuple) -> list[str]:
    """What keeps a step from passing, a line each: every row its review said no to with the reviewer's sentence after
    it, every command of it or contract across it that did not hold, else its state with why."""
    if state[0] == "gap":
        said = [(words.SEP.join([words.STATE_FAILED, part]), why) for part, got, why in parts if got == "gap"]
        return [line for each in said for line in each if line]
    if state[0] == "failed":
        mine = (claims.plan_of(row), row["words"])
        ran = {key: thing for _, _, thing, key in hold.applying(seen.tree, seen.sets)}
        return [
            words.SEP.join([words.result_said(last["result"]), last["name"]])
            for key, last in sorted(seen.lasts.items())
            if (claims.plan_of(ran.get(key, {})), ran.get(key, {}).get("piece")) == mine
            or row["words"] in hooks._crossed(last)
        ]
    return [words.SEP.join(filter(None, [words.PIECE_STATES[state[0]], state[1]]))]


def rows(seen: hooks.Seen) -> list[tuple]:
    """Each row that needs opening, as (its step's row, its words, how it stands), once nothing but such rows keeps its
    plan from finishing: its step declared done and not changed since, and with every one of them taken as closed all
    else of the plan passed or is settled. One the person closed, or of a finished plan, is none."""
    waits = {}
    for row in (seen.tree.frames.get("") or {"claims": []})["claims"]:
        key = ("", claims.row_id("", row))
        now, over = seen.pieces.get(key), claims.plan_of(row) in seen.tree.over
        if now is None or row["narrows"] is not None or row["state"] != "open" or over or not now.done or now.moved:
            continue
        mine = [said for said in ledger.marked(row) if said not in now.closed]
        if mine and seen.shown[key].tension not in ("project", "rest"):
            waits[key] = row, mine
    if not waits:
        return []
    pieces = {key: now._replace(closed=(*now.closed, *waits.get(key, ((), ()))[1])) for key, now in seen.pieces.items()}
    adrift = proposal.adrift(seen.where, seen.tree, seen.sets, seen.ticks)
    shown = recoil.standings(seen.tree, seen.ticks, seen.on, seen.sets, seen.failing, pieces, adrift)
    seen_ = whole.laid(seen._replace(shown=shown, pieces=pieces, whole={}))  # a task turned down keeps it open too
    over = hooks.worked_out(seen_)  # what its work added is asked about beside them
    return [
        (row, said, _waits(seen, row, said))
        for row, mine in waits.values()
        if claims.plan_of(row) in over
        for said in mine
    ]


def _waits(seen: hooks.Seen, row: dict, said: str) -> dict:
    """How a row that needs opening stands, as an ask of it is kept: open, over the work its step was done with."""
    step = claims.row_id("", row)
    why = words.AT_END
    address = getattr(seen.pieces.get(("", step)), "address", None)
    told = [words.SEP.join([why, row["words"]])]
    return {"plan": claims.plan_of(row), "step": step, "state": "open", "why": why, "address": address, "told": told}


def name(item: dict, how: dict) -> str:
    """What a no to an item of an ask is kept under: its step's id, or for one row of a step a digest of both."""
    return how["step"] if item["narrows"] is None else claims.digest("row", how["step"], item["words"])


def left_rows(seen: hooks.Seen, row: dict) -> set:
    """The words of each row of a step that needs opening and that the person left open, as it still stands."""
    kept = machine.left_open(seen.where).get(claims.plan_of(row), {})
    hows = {said: _waits(seen, row, said) for said in ledger.marked(row)}
    return {said for said, how in hows.items() if kept.get(name({"narrows": row, "words": said}, how)) == mark(how)}


def mark(how: dict) -> str:
    """The digest of how a step, or a row of it, stood as the person answered no."""
    return claims.digest("left-open", *(how[each] for each in FACTS))


def left(seen: hooks.Seen, open_=None) -> set:
    """The words of each step the person left open, which stands now as it did then: of those in `open_`, or of those
    it gives where it is called, as only a no kept is worth the look."""
    kept = machine.left_open(seen.where)
    if not kept:
        return set()
    open_ = steps(seen) if open_ is None else open_(seen) if callable(open_) else open_
    return {said for said, (_, how) in open_.items() if kept.get(how["plan"], {}).get(how["step"]) == mark(how)}


def still(seen: hooks.Seen, item: dict, ask: dict) -> bool:
    """Whether a step, or a row of it, stands as it was asked about: the same work with the same thing wrong. With the
    check off nothing is known to be wrong, so the same work is enough."""
    if item["narrows"] is None:
        found = [how for _, how in steps(seen).values()]
    else:
        found = [how for _, said, how in rows(seen) if said == item["words"]]
    now = next((how for how in found if how["step"] == ask["step"]), None)
    return now is not None and (mark(now) == mark(ask) or (not seen.on and now["address"] == ask["address"]))


def cause(where: Path, how: dict) -> Optional[str]:
    """Why a step has no review, as its record says it (`review.TAKEN` and those beside it); None where it
    has one, or where an older release kept that it has none.
    A last look at replaced code that could read nothing (`wider.shut`) is the person's to settle."""
    if how["state"] != "unreviewed" or how["address"] is None:
        return None
    kept = review.kept(where, how["plan"], how["address"]) or {}
    return review.ASKED if wider.shut(kept) else kept.get("cause")


def ask(seen: hooks.Seen, session: str, turns: list, wrong: set, others: set) -> Optional[str]:
    """The id of the ask a turn's end leaves the person, kept where it is not the one before it; None where there is
    nothing to ask. Asked about is each step no review could answer for, each of `wrong`, what this turn would be sent
    back for once more, and each asked about before that still stands so. None in another open session's hands
    (`others`), none whose every task the person closed, and none they left open as it stands. So is each row nothing
    here can check, once it alone keeps its plan open (`rows`). While the picker holds a plan, which may settle one,
    nothing is asked that was not before."""
    open_, before = steps(seen), _before(seen.where, session, turns)
    asked = {
        (name(item, each), mark(each)) for held in before for item, each in zip(held["items"], held[proposal.ASKS])
    }
    new = wrong | {
        said for said, (_, how) in open_.items() if cause(seen.where, how) in (*review.MENDABLE, review.ASKED)
    }
    busy = watch.waiting(seen.where, session)
    new = set() if busy else new
    passed = others | left(seen, open_)
    chosen = [
        (row, None, how)
        for said, (row, how) in open_.items()
        if said not in passed and (said in new or (how["step"], mark(how)) in asked)
    ]
    chosen += [
        (row, said, how)
        for row, said, how in rows(seen)
        if row["words"] not in others and said not in left_rows(seen, row)
        if not busy or (name({"narrows": row, "words": said}, how), mark(how)) in asked
    ]
    if not chosen:
        return None
    held = proposal.settling(seen.tree.frames[""], chosen)
    same = (each["id"] for each in before if {key: said for key, said in each.items() if key != "id"} == held)
    return next(same, None) or proposal.keep(seen.where, held)[0]


def last(rows: list, session: str) -> Optional[str]:
    """The id of the ask the session's own newest turn's end left; None where it left none."""
    mine = (row for row in reversed(rows) if row.get("event") == "turn" and row.get("session") == session)
    return next(mine, {}).get("asks")


def _before(where: Path, session: str, rows: list) -> list[dict]:
    """The asks left that are this session's to go on with: that of its own newest turn's end, and that of the newest of
    each session that has ended, which nobody else would ask again."""
    return _asks(where, _newest(rows, watch.still_open(where) - {session, None}))


def _newest(rows: list, less) -> list:
    """The id of the ask the newest turn's end of each session left, but of those of `less`."""
    newest = {}
    for row in rows:
        if row.get("event") == "turn" and row.get("session") not in less:
            newest[row.get("session")] = row.get("asks")
    return list(dict.fromkeys(newest.values()))


def _asks(where: Path, ids: list) -> list[dict]:
    """Each ask kept under one of the ids."""
    found = (proposal.read(where, each) for each in ids if isinstance(each, str))
    return [held for held, _ in filter(None, found) if held["kind"] == proposal.SETTLE]


def standing(where: Path, tree: claims.Tree, ident: Optional[str]) -> bool:
    """Whether an ask still has something to be answered for: a step open in the frame, or a row of one they did not
    close, that the person did not leave open."""
    held = proposal.read(where, ident) if isinstance(ident, str) and ident.isdigit() else None
    frame = tree.frames.get("")
    if held is None or held[0]["kind"] != proposal.SETTLE or frame is None:
        return False
    open_ = {claims.row_id("", row): row for row in frame["claims"] if row["state"] == "open"}
    kept, ticks = machine.left_open(where), approval.approved(where)
    return any(
        each["step"] in open_
        and kept.get(each["plan"], {}).get(name(item, each)) != mark(each)
        and (item["narrows"] is None or claims.part_tick("", open_[each["step"]], item["words"]) not in ticks)
        for item, each in zip(held[0]["items"], held[0][proposal.ASKS])
    )
