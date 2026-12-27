"""The finished plans the frame still holds, each as it stood when a hook found it finished: no later work opens it.

While the frame has such a plan in the same rows and checks, its steps stand as they stood then: nothing of it is moved,
owed or taken as done again, no command of it runs, and no marker takes up a step of it. A plan brought back and
approved anew has other rows or checks, so it is open again, and so is one another hand changed.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Optional

from frameloop import claims, hooks, machine, piece, watch, work

KEYS = {"plan", "on", "rows", "steps"}


def taken(where: Path, tree: claims.Tree, on: bool) -> claims.Tree:
    """The tree with each finished plan of its root as it stood then (`claims.Tree.over`). One that finished with the
    check off, so that nothing of it was reviewed, counts only while it is off: once on, its steps are owed a review."""
    root = tree.frames.get("")
    kept = _read(where) if root is not None else {}
    over = {plan: held for plan, held in kept.items() if (held["on"] or not on) and held["plan"] == _digest(root, plan)}
    return claims.Tree(tree.frames, tree.faults, over) if over else tree


def note(seen: hooks.Seen) -> None:
    """Notes each plan that finished since, as it stands in `seen`, and lets go of those that left the frame. One is not
    kept while a session has a step of it in hand, or may still mend one, nor while a review of it is owed; and one is
    let go where a lens the person sent there once more found something, as that is to be mended. Where the watch's
    lock cannot be had, the next event keeps it."""
    over = set(seen.tree.over)
    new = hooks.finished(seen) - over
    again = over and over & _looked_at(seen, hooks._recorded(seen.where))
    if not again and (not new or not _settled(seen, new)):
        return

    def write() -> None:
        root = seen.tree.frames[""]
        stay = set(claims.plans(root)) - _looked_at(seen, hooks._recorded(seen.where))
        found = {plan: held for plan, held in _read(seen.where).items() if plan in stay}
        found.update({plan: _as_it_stands(seen, root, plan) for plan in _settled(seen, new)})  # asked under the lock
        machine.keep_json(seen.where / machine.FINISHED, {"version": 1, "plans": found})

    try:
        watch.kept(seen.where, (machine.FINISHED,), write, optional=True)
    except (OSError, machine.Linked, machine.Locked):
        pass


def _as_it_stands(seen: hooks.Seen, root: dict, plan: str) -> dict:
    """How a plan stands: the digest of its rows and checks, whether the check was on, each row's state, and each step's
    address, none for one the person closed that was never done."""
    rows = {claims.row_id("", claim): claim for claim in root["claims"] if claims.plan_of(claim) == plan}
    now = {cid: seen.pieces.get(("", cid)) for cid, claim in rows.items() if claim["owner"] == "work"}
    return {
        "plan": _digest(root, plan),
        "on": seen.on,
        "rows": {cid: seen.shown[("", cid)].tension for cid in rows},
        "steps": {cid: each.address if each is not None and each.done else None for cid, each in now.items()},
    }


def _last(rows: list, session: str) -> dict:
    """The row of a session's last turn's end."""
    ends = (row for row in reversed(rows) if row.get("session") == session and row.get("event") == "turn")
    return next(ends, {})


def _looked_at(seen: hooks.Seen, rows: list) -> set:
    """The plans with a step a lens found something in at the last turn's end of a session still open, or gave no
    answer about: its next turn may mend that step."""
    steps = {step for session in watch.still_open(seen.where) for step in _last(rows, session).get("lensed", ())}
    return _plans_of(seen, steps)


def _plans_of(seen: hooks.Seen, rows: set) -> set:
    """The plan of each row named by its id."""
    return {claims.plan_of(c) for c in seen.tree.frames[""]["claims"] if claims.row_id("", c) in rows}


def _settled(seen: hooks.Seen, plans: set) -> set:
    """Those of the plans nobody is at work in: no session still open was sent back at its last turn's end, or told what
    a lens found in a step of it there, or named one since that began, or carries one, no command of it gave way to the
    person there, and with the check on no row of it is owed."""
    rows, named = hooks._recorded(seen.where), set()
    for session in watch.still_open(seen.where):
        if _last(rows, session).get("sent"):
            return set()
        since = [row for row in rows[machine.turn_start(rows, session) + 1 :] if row.get("session") == session]
        named |= {row.get("claim") for row in since if row.get("event") in ("carries", "done")}
        named.add(piece.carried_on(rows, session))
    named |= {cid for _, cid in hooks.steps.owed_of(rows)} if seen.on or seen.forged else set()
    named |= {cid for _, cid in piece.to_come(seen.tree, work.chain(seen.project, seen.where))}
    return plans - _plans_of(seen, named) - _looked_at(seen, rows)


def _digest(root: dict, plan: str) -> str:
    """The digest of a plan's rows and checks as the frame has them, in no order: what was found is no part of it."""
    mine = claims.only(root, plan)
    return claims.digest(
        *(sorted(json.dumps(each, sort_keys=True) for each in mine[key]) for key in ("claims", "holds"))
    )


def _read(where: Path) -> dict:
    """What the record holds by plan; nothing where another hand wrote it, or where it is not in its form."""
    try:
        raw = machine.mine(where, machine.FINISHED, machine.RECORD_BYTES)
        held = claims.strict(raw.decode("utf-8")) if watch.own(where, machine.FINISHED, raw, strict=True) else {}
    except (OSError, ValueError, RecursionError, claims.NotPlain, claims.TooLarge):
        return {}
    plans = held.get("plans") if isinstance(held, dict) and held.get("version") == 1 else None
    return {plan: each for plan, each in plans.items() if _formed(each)} if isinstance(plans, dict) else {}


def _formed(held) -> bool:
    texts: Optional[tuple] = (held["rows"], held["steps"]) if isinstance(held, dict) and set(held) == KEYS else None
    return (
        texts is not None
        and isinstance(held["plan"], str)
        and type(held["on"]) is bool
        and all(isinstance(each, dict) for each in texts)
        and all(isinstance(each, str) for each in held["rows"].values())
        and all(each is None or isinstance(each, str) for each in held["steps"].values())
    )
