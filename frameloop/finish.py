"""The finished plans the frame still holds, each as it stood when a hook found it finished: no later work opens it.

While the frame has such a plan in the same rows and checks, its steps stand as they stood then: nothing of it is moved,
owed or taken as done again, no command of it runs, and no marker takes up a step of it. A plan brought back and
approved anew has other rows or checks, so it is open again, and so is one another hand changed.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Optional

from frameloop import claims, hooks, machine, piece, watch, words, work

KEYS = {"plan", "on", "rows", "steps"}
MAYBE = {"added"}  # the address what its work added is kept at, where a review was asked for that
NOTED = "finished"  # the log's row of the plans one event noted as finished, with that event's session
BROUGHT = "brought-up"  # the row of those a prompt has brought up since


def taken(where: Path, tree: claims.Tree, on: bool) -> claims.Tree:
    """The tree with each finished plan of its root as it stood then (`claims.Tree.over`). One that finished with the
    check off, so that nothing of it was reviewed, counts only while it is off: once on, its steps are owed a review."""
    root = tree.frames.get("")
    kept = _read(where) if root is not None else {}
    over = {plan: held for plan, held in kept.items() if (held["on"] or not on) and held["plan"] == _digest(root, plan)}
    return claims.Tree(tree.frames, tree.faults, over) if over else tree


def note(seen: hooks.Seen, session: str) -> dict:
    """Notes each plan that finished since, as it stands in `seen`, and lets go of those that left the frame. One is not
    kept while a session has a step of it in hand, or may still mend one, nor while a review of it is owed; and one is
    let go where a lens the person sent there once more found something, as that is to be mended. One asked only since
    for what its work added, as where the person's own answer ended it, is noted with that. Where the watch's lock
    cannot be had, the next event keeps it. Gives the log's row of the plans it noted: each with its tasks as they
    ended (`_tasks`), and with how many additions stood then, as a report counts them; nothing where it noted none."""
    over = set(seen.tree.over)
    new = hooks.finished(seen) - over
    again = over and over & _looked_at(seen, hooks._recorded(seen.where))
    since = {plan: hooks.added.asked(seen, plan) for plan, held in seen.tree.over.items() if "added" not in held}
    since = {plan: at for plan, at in since.items() if at is not None}
    if not again and not since and (not new or not _settled(seen, new)):
        return {}
    ended, more = {}, {}  # filled under the lock, and logged there
    stand = {each.plan: words.added_count([each]) for each in hooks.added.standing(seen)}

    def write() -> None:
        root = seen.tree.frames[""]
        stay = set(claims.plans(root)) - _looked_at(seen, hooks._recorded(seen.where))
        found = {plan: held for plan, held in _read(seen.where).items() if plan in stay}
        found.update({plan: {**found[plan], "added": at} for plan, at in since.items() if plan in found})
        ended.update({plan: _tasks(seen, root, plan) for plan in _settled(seen, new)})  # asked under the lock
        more.update({plan: stand[plan] for plan in ended if stand.get(plan)})
        found.update({plan: _as_it_stands(seen, root, plan) for plan in ended})
        machine.keep_json(seen.where / machine.FINISHED, {"version": 1, "plans": found})

    try:
        row = {"event": NOTED, "session": session, "plans": ended, "added": more}
        return row if watch.kept(seen.where, (machine.FINISHED,), write, (row,), optional=True) else {}
    except (OSError, machine.Linked, machine.Locked):
        return {}


def brought_up(seen: hooks.Seen, session: str, rows: list, noted: dict) -> list[tuple]:
    """The tasks of each plan that finished and that no prompt has brought up, and how many additions its work held,
    from the log's `rows` and the one this event `noted`: this session's, and those of a session that has ended. Each
    is brought up once, at the first prompt since, whatever is then told of it, so nobody is asked later about one that
    finished while Crossings kept nothing. One that is open again waits until it finishes. What another session's
    prompt took since `rows` was read is looked for again under the lock that notes it, and nothing is brought up that
    cannot be noted."""
    others = watch.still_open(seen.where) - {session}
    ended = [row for row in rows if row.get("event") == NOTED and row["session"] not in others] + [noted]
    more = {plan: counted for row in ended for plan, counted in row.get("added", {}).items()}
    found = {plan: tasks for row in ended for plan, tasks in row.get("plans", {}).items()}
    found = {
        plan: [[said, _named(state)] for said, state in tasks]  # an earlier build logged an extra's as it stood
        for plan, tasks in found.items()
        if plan not in _before(rows)
    }
    if not found:
        return []
    held = claims.plans(seen.tree.frames.get("") or {})
    closed = taken(seen.where, claims.Tree(seen.tree.frames, seen.tree.faults), seen.on).over
    mine: list = []  # filled under the lock, and logged there

    def write() -> None:
        before = _before(hooks._recorded(seen.where))
        mine.extend(each for each in found if each not in before and (each in closed or each not in held))
        if not mine:
            raise _Taken

    try:
        row = {"event": BROUGHT, "session": session, "plans": mine}
        kept = watch.kept(seen.where, (), write, (row,), optional=True)
    except (OSError, machine.Linked, _Taken):
        return []
    return [(found[plan], more.get(plan, [])) for plan in mine if found[plan]] if kept else []


class _Taken(Exception):
    """Nothing is left to bring up, so nothing is logged."""


def _before(rows: list) -> set:
    """The plans some prompt has brought up."""
    return {plan for row in rows if row.get("event") == BROUGHT for plan in row["plans"]}


def _tasks(seen: hooks.Seen, root: dict, plan: str) -> list:
    """The person's tasks and extras of a finished plan as they ended, each its words and its state (`_named`)."""
    mine = {claim["words"]: claims.row_id("", claim) for claim in root["claims"] if claims.plan_of(claim) == plan}
    said = [each for _, _, each in piece.numbered(seen.tree)[0] if each in mine]
    return [[each, _named(seen.shown[("", mine[each])].tension)] for each in said]


def _named(tension: str) -> str:
    """A state of a finished plan's task by the block's own name for it. An extra that no review read stands unread, a
    task open: both finished with the check off."""
    return {"fulfilled": "rests", "open": "skipped", "unread": "skipped"}.get(tension, tension)


def _as_it_stands(seen: hooks.Seen, root: dict, plan: str) -> dict:
    """How a plan stands: the digest of its rows and checks, whether the check was on, each row's state, and each step's
    address, none for one the person closed that was never done; and where what its work added is kept."""
    rows = {claims.row_id("", claim): claim for claim in root["claims"] if claims.plan_of(claim) == plan}
    now = {cid: seen.pieces.get(("", cid)) for cid, claim in rows.items() if claim["owner"] == "work"}
    added = hooks.added.asked(seen, plan)
    return {
        "plan": _digest(root, plan),
        "on": seen.on,
        "rows": {cid: seen.shown[("", cid)].tension for cid in rows},
        "steps": {cid: each.address if each is not None and each.done else None for cid, each in now.items()},
        **({"added": added} if added is not None else {}),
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
    keyed = isinstance(held, dict) and KEYS <= set(held) <= KEYS | MAYBE
    texts: Optional[tuple] = (held["rows"], held["steps"]) if keyed else None
    return (
        texts is not None
        and isinstance(held["plan"], str)
        and type(held["on"]) is bool
        and isinstance(held.get("added", ""), str)
        and all(isinstance(each, dict) for each in texts)
        and all(isinstance(each, str) for each in held["rows"].values())
        and all(each is None or isinstance(each, str) for each in held["steps"].values())
    )
