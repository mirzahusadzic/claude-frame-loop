"""What nobody but the person can settle: the steps a turn's end leaves with nothing more for Claude to do, how each
stands, and the one ask of them the picker opens by itself.

An ask is a proposal like any other, kept as one and approved as one, each of its steps by itself. A yes closes the
step; a no keeps the digest of how it stood, so it is neither asked about nor sent back again until that moved.
"""

from __future__ import annotations

from pathlib import Path
from typing import Optional

from frameloop import claims, hold, hooks, machine, proposal, review, watch, words

FACTS = ("address", "state", "told")  # what an answer rests on: the step's own work, and what is wrong with it


def steps(seen: hooks.Seen) -> dict:
    """Each open step of the person's that something keeps from passing though it was declared done, by its words, as
    (its row, how it stands): how an ask of it is kept (`proposal.ASKED_KEYS`)."""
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
        failed = [
            words.SEP.join([words.result_said(last["result"]), last["name"]])
            for key, last in sorted(seen.lasts.items())
            if (claims.plan_of(ran.get(key, {})), ran.get(key, {}).get("piece")) == mine
            or row["words"] in hooks._crossed(last)
        ]
        if failed:
            return failed
    return [words.SEP.join(filter(None, [words.PIECE_STATES[state[0]], state[1]]))]


def mark(how: dict) -> str:
    """The digest of how a step stood as the person answered no."""
    return claims.digest("left-open", *(how[each] for each in FACTS))


def left(seen: hooks.Seen, open_: Optional[dict] = None) -> set:
    """The words of each step the person left open, which stands now as it did then."""
    kept = machine.left_open(seen.where)
    if not kept:
        return set()
    open_ = steps(seen) if open_ is None else open_
    return {said for said, (_, how) in open_.items() if kept.get(how["plan"], {}).get(how["step"]) == mark(how)}


def still(seen: hooks.Seen, ask: dict) -> bool:
    """Whether a step stands as it was asked about: the same work with the same thing wrong. With the check off nothing
    is known to be wrong, so the same work is enough."""
    now = next((how for _, how in steps(seen).values() if how["step"] == ask["step"]), None)
    return now is not None and (mark(now) == mark(ask) or (not seen.on and now["address"] == ask["address"]))


def cause(where: Path, how: dict) -> Optional[str]:
    """Why a step has no review, as its record says it (`review.TAKEN` and those beside it); None where it
    has one, or where an older release kept that it has none."""
    if how["state"] != "unreviewed" or how["address"] is None:
        return None
    return (review.kept(where, how["plan"], how["address"]) or {}).get("cause")


def ask(seen: hooks.Seen, session: str, rows: list, wrong: set, others: set) -> Optional[str]:
    """The id of the ask a turn's end leaves the person, kept where it is not the one before it; None where there is
    nothing to ask. Asked about is each step no review could answer for, each of `wrong`, what this turn would be sent
    back for once more, and each asked about before that still stands so. None in another open session's hands
    (`others`), none whose every task the person closed, and none they left open as it stands. While the picker holds
    a plan, which may settle one, nothing is asked that was not before."""
    open_, before = steps(seen), _before(seen.where, session, rows)
    asked = {(each["step"], mark(each)) for held in before for each in held[proposal.ASKS]}
    new = wrong | {
        said for said, (_, how) in open_.items() if cause(seen.where, how) in (*review.MENDABLE, review.ASKED)
    }
    new = set() if watch.waiting(seen.where, session) else new
    passed = others | left(seen, open_)
    chosen = [
        (row, how)
        for said, (row, how) in open_.items()
        if said not in passed and (said in new or (how["step"], mark(how)) in asked)
    ]
    if not chosen:
        return None
    held = proposal.settling(seen.tree.frames[""], chosen)
    same = (each["id"] for each in before if {key: said for key, said in each.items() if key != "id"} == held)
    return next(same, None) or proposal.keep(seen.where, held)[0]


def waiting(seen: hooks.Seen) -> set:
    """Each plan that waits for the person alone: over but for the steps asked of them, by any session's newest turn's
    end, or left open by them, each of which stands as it did then."""
    open_, newest = steps(seen), _newest(hooks._recorded(seen.where), frozenset())
    asked = {(each["step"], mark(each)) for held in _asks(seen.where, newest) for each in held[proposal.ASKS]}
    named = {said for said, (_, how) in open_.items() if (how["step"], mark(how)) in asked}
    return hooks.over(seen, frozenset(named | left(seen, open_))) - hooks.finished(seen)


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
    """Whether an ask still has a step to be answered for: one open in the frame that the person did not leave open."""
    held = proposal.read(where, ident) if isinstance(ident, str) and ident.isdigit() else None
    frame = tree.frames.get("")
    if held is None or held[0]["kind"] != proposal.SETTLE or frame is None:
        return False
    open_ = {claims.row_id("", row) for row in frame["claims"] if row["state"] == "open"}
    kept = machine.left_open(where)
    return any(
        each["step"] in open_ and kept.get(each["plan"], {}).get(each["step"]) != mark(each)
        for each in held[0][proposal.ASKS]
    )
