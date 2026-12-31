"""Whether a task is done as the person approved it: once every step of its plan stands, one call for the plan asks a
reviewer about each task in its own words, beside the change of every step of the plan. The rows under a task may ask
for less than it says, and a later step may go round what an earlier one did, so a task whose rows passed stands open
until that call said yes. Only the lines the plan's own steps changed count for a yes. What it said is kept at an
address made of those steps' work, so the same words are never asked about twice over the same work."""

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import NamedTuple, Optional

from frameloop import (
    claims,
    history,
    hooks,
    ledger,
    lens,
    machine,
    now,
    piece,
    recoil,
    review,
    router,
    settle,
    watch,
    wider,
    words,
    work,
)

PENDING = ("unread", words.BLOCK_TO_RUN)  # what stands for a task not asked about yet
ANSWER = ("lines", "sentence", "verdict")
GOES = ("no", "yes", None)  # which of two answers kept of the same words goes first
STANDS = {  # how a task stands by what was said of it
    "rests": recoil.Standing("fulfilled", False),
    "gap": recoil.Standing("open", True),
    "unreviewed": recoil.Standing("unreviewed", False),
    "unread": recoil.Standing("open", False),
}


class Look(NamedTuple):
    """One plan's tasks whose rows passed: the address its steps' work stands at, None while a step of it is still to
    do; each such task's words by its key; and its steps that hold work, by claim id, each with its address, those that
    do not stand at a done of theirs in `before`."""

    plan: str
    address: Optional[str]
    tasks: dict
    order: dict
    before: frozenset

    def name(self) -> str:
        return review.name_of(review.Step(self.plan, "", self.address, ()))


class Asked(NamedTuple):
    """What the calls of a turn's end came to: by a task's words what was said of it, for each call the words it was
    about with what it took and who answered, and each file held back from one."""

    given: dict
    spent: tuple
    back: frozenset


def near(seen: hooks.Seen) -> bool:
    """Whether each step of some open plan with a task was declared done or needs no done, as one the person closed or
    whose every task they did, at a look that reads no more work: only then can a plan be at its end, and only then is
    the frame looked at whole once more."""
    frame = seen.tree.frames.get("")
    if not seen.on or seen.snap is None or frame is None:
        return False
    held, ends = work.chain(seen.project, seen.where), {}
    rows = [row for row in frame["claims"] if row["narrows"] is None and row["state"] == "open"]
    asks = {claims.plan_of(row) for row in rows if row["owner"] == "parts"} - set(seen.tree.over)
    for row in rows:
        if row["owner"] == "work" and claims.plan_of(row) in asks:
            ends.setdefault(claims.plan_of(row), []).append(_ended(seen, held, row))
    return any(all(done) for done in ends.values())


def _ended(seen: hooks.Seen, held: work.Chain, row: dict) -> bool:
    cid = claims.row_id("", row)
    return seen.shown[("", cid)].tension in recoil.SETTLED or piece.last_done(held, cid) is not None


def looks(seen: hooks.Seen) -> list[Look]:
    """The tasks to be asked about in their own words, a look a plan: each the person approved whose rows passed, a row
    a review answered among them. None where the check is off or no snapshot shows the work, none of a plan that has
    finished or for which Scope is not ticked, and none of one every turn of which an older release ended."""
    frame = seen.tree.frames.get("")
    if not seen.on or seen.snap is None or frame is None or not seen.pieces:
        return []
    ticks, reach, found = machine.lenses(seen.where), ledger.reach(frame), {}
    for row in frame["claims"]:
        key, plan = ("", claims.row_id("", row)), claims.plan_of(row)
        if row["owner"] != "parts" or row["narrows"] is not None or row["state"] != "open" or plan in seen.tree.over:
            continue
        passed = seen.shown[key].tension == "fulfilled" or key in seen.whole  # by its rows, whatever was laid over
        if passed and lens.SCOPE in lens.ticked(ticks, plan) and _reviewed(seen, frame, row, reach):
            found.setdefault(plan, {})[key] = row["words"]
    held = work.chain(seen.project, seen.where) if found else None
    return [_look(seen, frame, held, plan, tasks) for plan, tasks in found.items() if not _older(seen, held, plan)]


def _reviewed(seen: hooks.Seen, frame: dict, task: dict, reach: dict) -> bool:
    """Whether a review answered a row under a task, and the person settled none there: where they closed one, or a
    whole step, what they left out of the work is no longer the task's to be held to. A risk they took settles
    nothing. A task its commands alone show passes by them."""
    ident, answered = task["ledger"]["id"], False
    for row in _steps(frame, claims.plan_of(task)):
        stood, whole = seen.pieces.get(("", claims.row_id("", row))), ident in recoil._rests(row)
        parts = {part["words"] for at, is_part, part in recoil._items(frame, row) if is_part and ident in reach[at]}
        if not parts and not whole:
            continue
        if row["state"] == "rest" and row.get("ground") != words.RISK_TAKEN:
            return False
        if stood is None:
            continue
        if stood.closed and (whole or parts & set(stood.closed)):
            return False
        answered = answered or any(outcome == "rests" for said, outcome, _ in stood.parts if whole or said in parts)
    return answered


def _steps(frame: dict, plan: str) -> list[dict]:
    """The work rows of a plan, those put with another too."""
    return [row for row in frame["claims"] if claims.plan_of(row) == plan and claims.piece_of(frame, row) is not None]


def _older(seen: hooks.Seen, held: work.Chain, plan: str) -> bool:
    """Whether a release that asked nothing of the kind ended the turn in which each open step of a plan was last done,
    all but those that need no done: what it finished stays as it told it, with no new call."""
    rows = [row for row in _steps(seen.tree.frames[""], plan) if row["narrows"] is None and row["state"] == "open"]
    done = [piece.last_done(held, claims.row_id("", row)) for row in rows if _ended(seen, held, row)]
    done = [held.snaps[at[0]] for at in done if at is not None]
    return all(_ended(seen, held, row) for row in rows) and bool(done) and not any(snap.whole for snap in done)


def _look(seen: hooks.Seen, frame: dict, held: work.Chain, plan: str, tasks: dict) -> Look:
    if not due(seen, frame, plan):
        return Look(plan, None, tasks, {}, frozenset())
    return stood(seen, frame, held, plan, tasks)


def stood(seen: hooks.Seen, frame: dict, held: work.Chain, plan: str, tasks: dict) -> Look:
    """The work of a plan's steps as it stands, whatever of it is still to be mended."""
    order, before = {}, set()
    for row in _steps(frame, plan):
        cid = claims.row_id("", row)
        turns, now_ = piece.turns(held, cid), seen.pieces.get(("", cid))
        if row["narrows"] is not None or not turns:  # with no turn it holds no work, as a risk the person took
            continue
        if now_ is not None and now_.done and not now_.moved and now_.address and piece.last_done(held, cid):
            order[cid] = now_.address
        else:  # closed or left open by the person as it stands: what others changed in it since brings no new call
            order[cid] = claims.digest("left", cid, held.snaps[turns[-1]].commit)
            before.add(cid)
    return Look(plan, claims.digest("whole", plan, sorted(order.items())), tasks, order, frozenset(before))


def due(seen: hooks.Seen, frame: dict, plan: str, stays: frozenset = frozenset()) -> bool:
    """Whether nothing of a plan is left to do or to review: each of its steps passed or was settled, was left open by
    the person as it stands, or waits for them alone, by a row nothing here can check. A step that holds open none but
    tasks the person closed is left to do for nobody. So is one of `stays`, by its words, which did not pass and which
    the agent is sent back for no more, where that is enough for who asks."""
    left, reach = None, ledger.reach(frame)
    shut = {ident for (of, ident), closed in recoil.tasks(frame).items() if of == plan and closed}
    for row in _steps(frame, plan):
        key = ("", claims.row_id("", row))
        if seen.shown[key].tension in recoil.SETTLED:
            continue
        stood, marked = seen.pieces.get(key), ledger.marked(row)
        if stood is not None and marked:
            closed = stood._replace(closed=(*stood.closed, *marked))
            if recoil.piece_standing(closed, row, True).tension in recoil.SETTLED:
                continue
        holds = recoil.holding("", frame, row, seen.pieces, reach, ("rests", "skipped", "unreviewed"))
        if holds and holds <= shut:
            continue
        left = settle.left(seen, settle.work_steps) | stays if left is None else left
        if claims.piece_of(frame, row) not in left:
            return False
    return True


# How a task stands by what was said of it.


def laid(seen: hooks.Seen) -> hooks.Seen:
    """What is seen, with each task whose rows passed standing by what was said of its own words: passed on a yes,
    failed on a no, not reviewed where nothing could be shown, and open while it was not asked about."""
    found, shown = {}, dict(seen.shown)
    for look in looks(seen):
        record = review.kept(seen.where, look.plan, look.address) if look.address is not None else None
        for key, said in look.tasks.items():
            found[key] = outcome, _ = _said(record, said)
            shown[key] = STANDS[outcome]
    return seen._replace(whole=found, shown=shown) if found else seen


def turned_down(seen: hooks.Seen) -> dict:
    """Each task its own review said no to, or could not be made for, by its words, as (its row, how it stands), as
    `settle.steps` gives a step: with the address the answer is of, so another over other work is another."""
    if all(outcome not in ("gap", "unreviewed") for outcome, _ in seen.whole.values()):
        return {}
    rows, found = {("", claims.row_id("", row)): row for row in seen.tree.frames[""]["claims"]}, {}
    for look in looks(seen):
        for key, said in look.tasks.items():
            state, why = seen.whole.get(key, PENDING)
            if state in ("gap", "unreviewed"):
                lead = words.STATE_FAILED if state == "gap" else words.STATE_NOT_REVIEWED
                how = {"plan": look.plan, "step": key[1], "state": state, "why": None if state == "gap" else why}
                found[said] = (
                    rows[key],
                    {**how, "address": look.address, "told": [words.SEP.join(filter(None, [lead, why]))]},
                )
    return found


def _said(record: Optional[dict], said: str) -> tuple[str, Optional[str]]:
    """What a record says of a task by its words, as (outcome, why)."""
    row = _rows(record).get(said)
    if row is None:
        return PENDING if record is None or not record["why"] else ("unread", record["why"])
    if "verdict" not in row:
        return "unreviewed", row["why"]
    return ("rests", None) if row["verdict"] == "yes" else ("gap", words.sentence(row["sentence"]))


def _rows(record: Optional[dict]) -> dict:
    return {row["words"]: row for row in (record or {}).get("rows", [])}


# The call.


def ask(seen: hooks.Seen, event: dict, deadline: float) -> Asked:
    """Each plan whose steps all stand asked about once, its tasks with no answer yet in one call, under the reviews'
    own lock: nothing is asked where it cannot be had in time, and the next turn's end asks. With none to ask about the
    lock is left alone, or this turn's report would wait for what another window's check reviews."""
    given, spent, back = {}, [], set()
    if not _open(seen):
        return Asked(given, (), frozenset())
    try:
        with (
            machine.waited(seen.where, machine.READING_LOCK, deadline - review.SPARE_SECONDS, now.waiting),
            watch.event(),
        ):
            due = _open(seen)  # looked at again, as another window's check may have asked meanwhile
            for n, (look, todo) in enumerate(due, 1):
                now.doing(words.now_review(n, len(due)))
                said, cost, files = _ask(seen, look, todo, event, deadline)
                given.update(said)
                spent += [(words.tasks_asked(todo), cost)] if cost is not None else []
                back.update(files)
    except (machine.Locked, machine.Linked):
        pass
    return Asked(given, tuple(spent), frozenset(back))


def _open(seen: hooks.Seen) -> list[tuple]:
    """Each plan at its end with a task nothing is kept of, with those tasks."""
    return [(look, todo) for look in looks(seen) if look.address is not None and (todo := _todo(seen, look))]


def _todo(seen: hooks.Seen, look: Look) -> list[str]:
    """The words of each task of a plan nothing is kept of, as its work stands."""
    rows = _rows(review.kept(seen.where, look.plan, look.address))
    return [said for said in look.tasks.values() if said not in rows]


def _ask(seen: hooks.Seen, look: Look, todo: list, event: dict, deadline: float) -> tuple:
    """The tasks of one plan asked about beside all its steps' changes, and what was said kept: what stands for each
    now, what the call took with who answered, None where none was made, and the files held back from it. Words asked
    about before over the very same lines keep that answer. A yes that names no line of the plan's own is none."""
    where, plan = seen.where, look.plan
    text, count, why, left = _shown(seen, look)
    left = {path: left[path] for path in review.held_back({"left": left})}
    patch = hashlib.sha256(text.encode("utf-8")).hexdigest()
    rows = {said: {"why": why} for said in todo} if why is not None else _known(where, plan, patch, todo, count)
    asked, found, named = tuple(said for said in todo if said not in rows), review._spent(None, None), None
    if asked:
        named = machine.arranged(where)[0][router.ROLE]  # read as each review is asked
        step = review.Step(plan, "\n".join(asked), look.address, asked)
        sent = review.Sent(text, "", {})
        found, late = review._once(where, step, sent, (), True, review.reviewer(event), deadline, named)
        if late is not None:  # out of time or stopped: nothing is kept, and the next turn's end asks
            return {}, took(found, None), left
        answers, why = found.pop("answers", None) or (), found.pop("why", None)
        rows.update({said: _counted(answer, count) for said, answer in zip(asked, answers)})
        if why is not None and not found["tries"]:  # never sent, as a secret stands in it: no later call could be
            rows.update({said: {"why": why} for said in asked})
            why = None
    instead = found.pop("instead", None)
    had = _rows(review.kept(where, plan, look.address))
    kept = [
        {"words": said, **{key: each for key, each in row.items() if key != "words"}}
        for said, row in {**had, **rows}.items()
    ]
    record = {"version": review.VERSION, "whole": True, "why": why if asked else None, "step": words.tasks_asked(todo)}
    record.update({"address": look.address, "rows": kept, **found, "patch": patch, "left": left})
    record.update({"cause": review.ASKED} if any("why" in row for row in kept) else {})
    name = look.name()
    if not watch.kept(where, (name,), lambda: machine.keep_json(where / name, record), optional=True):
        return {}, took(found, None), left
    said = {each: _said(record, each) for each in todo}
    fresh = {each: said[each][0] for each in asked if said[each][0] in ("rests", "gap")}
    if fresh:
        history.remember(where, plan, fresh, review.digest(where, review.Step(plan, "", look.address, ())))
    by = words.reviewed_by({**record, **({"instead": instead} if instead else {})}, named) if fresh else None
    return said, took(found, by), left


def took(found: dict, by: Optional[str]) -> Optional[tuple]:
    """What a call took, as ((model calls, tokens), who answered); None where none was made."""
    return ((found["tries"], sum(found["tokens"].values())), by) if found["tries"] else None


def _counted(answer: dict, count: int) -> dict:
    """An answer as it counts, one made now or one kept before: a yes has to name a line the plan's own steps changed,
    of the `count` numbered ones."""
    if answer.get("verdict") == "yes" and not any(1 <= line <= count for line in answer["lines"]):
        return {"why": words.WHOLE_UNNAMED}
    return answer


def _known(where: Path, plan: str, patch: str, todo: list, count: int) -> dict:
    """What a review of the plan said before of these very words beside the very same lines, by the words, as it counts
    here (`_counted`): a step's own review, a look in its other steps, or an earlier call about the plan's tasks. Of
    two, a no goes before a yes, and a yes before none."""
    found: dict = {}
    for path in sorted(review._kept_in(where, plan).glob("*.json")):
        record = review.kept(where, plan, path.stem) or {}
        for held in (record, record.get("wider") or {}):
            for row in held.get("rows", []) if held.get("patch") == patch else []:
                if row["words"] in todo and ("verdict" in row or record.get("whole")) and "over" not in row:
                    given = _counted({key: row[key] for key in (*ANSWER, "why") if key in row}, count)
                    had = found.get(row["words"], {}).get("verdict")
                    if row["words"] not in found or GOES.index(given.get("verdict")) < GOES.index(had):
                        found[row["words"]] = given
    return found


# What it is asked beside.


def _shown(seen: hooks.Seen, look: Look, apart: frozenset = frozenset()) -> tuple[str, int, Optional[str], dict]:
    """The change of every step of a plan as a review reads it, with how many of its lines are numbered, why it cannot
    be shown, None where it can, and the files no review is sent of it, each with why. Beside the plan's steps as they
    are now stand those it was laid out without since, as far as their lines stand, but those in `apart`. It is not
    shown in part, as a yes would then say nothing of the rest, nor where nobody can say whose a line of it is."""
    project, where = seen.project, seen.where
    held, owners = work.chain(project, where), piece.owners_at(project, where, seen.snap)
    if owners is None:
        return "", 0, words.GIT_UNSHOWN, {}
    order, before, out = dict(look.order), set(look.before), {}
    rows, gone = claims.dropped_rows(project, seen.tree.frames[""]), set()
    for cid in piece.dropped(project, owners, seen.tree):
        if claims.plan_of(rows[cid]) != look.plan or cid in apart:
            continue
        gone.add(cid)
        if cid not in piece.split_steps(project, where, owners, seen.tree):
            order[cid] = piece.address_left(project, where, held, seen.snap, cid, owners)
            before.add(cid)
    text, spans = wider._changes(project, where, held, order, set(), frozenset(before), out)
    left = {path: why for _, files in out.values() for path, why in files.items()}
    count = max((max(at) for at in spans.values()), default=0)
    for why, _ in out.values():
        if why is not None:
            return text, count, words.whole_unshown(why), left
    if not count:
        back = review.held_back({"left": left})
        return text, count, words.review_held_back(back) if back else words.REVIEW_NO_CODE, left
    shown = {at.rpartition(":")[0] for at in lens.places(text)}
    large = {path for path in shown if piece._unfollowed(owners.get(path))}
    return text, count, _mixed(project, where, held, order, gone, large), left


def _mixed(project: Path, where: Path, held: work.Chain, order: dict, gone: set, paths: set) -> Optional[str]:
    """Why files whose lines are not followed cannot be shown as the plan's own work, None where they can: such a file
    is shown whole, so each change of it since the first step in `order` began has to be that of one of those, or of a
    step `gone` from the plan."""
    if not paths:
        return None
    first = min(n for cid in order for n in piece.turns(held, cid))
    whose = {path: piece.changed_by(project, where, held, path, first) for path in paths}
    strange = sorted(path for path, by in whose.items() if by is not None and by - set(order) - gone)
    if strange:
        return words.whole_mixed(strange[0])
    return None if all(whose.values()) else words.GIT_UNSHOWN
