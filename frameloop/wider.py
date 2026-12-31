"""What a step's own change does not show, looked for in the other finished steps of its plan.

Work is often written under another step than the one whose row it makes so. So a row that a step's own review answered
no, or a step with no code of its own to read, is asked about once more, beside the change of every step of the plan
that is done: one call for all such rows of a plan, in the same measured form. That answer never fails a row. It
passes one only where it is a yes that rests on a line of another step, and only while that step's work stays as it
was read.

A plan laid out again may leave out a step whose code still stands, and lay another in its place. That one's own change
is only what it added, so the lines of the step it replaced that still stand are shown there too, to it alone.

A step that passed keeps its pass once later steps replaced all of its code, until nothing else of its plan is left to
do. Then its rows are asked about in the same way, beside the code that took its place, and there a no counts."""

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import NamedTuple, Optional

from frameloop import claims, ledger, machine, piece, review, watch, words, work

ALONE = (review.TAKEN, review.NOTHING)  # why a step has no change of its own to read, where another's may show its rows


class Look(NamedTuple):
    """A step with rows its own change does not show: where it is, its words, its plan, its address now, those rows, and
    by claim id the address of each other step they may be looked for in, what is kept of its own review, and which of
    those others its plan left out as this one took their place; and where later steps replaced all of its code, or of a
    step a row of it rests on, `last`, the steps whose code stands there now, without which nothing can be asked, with
    the words of those the frame holds, and whether it is this step's own code that is gone."""

    place: str
    cid: str
    words: str
    plan: str
    address: str
    rows: tuple
    others: dict
    record: dict
    before: frozenset = frozenset()
    last: Optional[frozenset] = None
    over: tuple = ()
    bare: bool = False


class Gone(NamedTuple):
    """A step all of whose code later steps replaced: those whose code stands in its place, by claim id, and its rows
    that passed as it was last done with code of its own."""

    by: frozenset
    passed: frozenset


def there(tree: claims.Tree, pieced: dict, stood: dict, ticks: frozenset) -> dict:
    """By plan, the address of each of its steps, by claim id, whose work stands as its last done left it, or as it is
    now where the person closed it: what a row of another step may lean on. `stood` is `piece.stands`."""
    found, built = {}, {}
    for (place, cid), (_, address, done) in stood.items():
        each = pieced[(place, cid)]
        if done is None:
            continue
        if done[1] == address or piece.closed(tree, place, each, built) or piece.all_closed(place, each, ticks):
            found.setdefault(claims.plan_of(each["rows"][0]), {})[cid] = address
    return found


def given(project: Path, where: Path, tree: claims.Tree, started: dict, new: dict) -> Optional[dict]:
    """The record of the steps a plan left out as it was laid out again, by id, each with those that took its place: as
    it is first found gone, the ones first found ticked, `new`, under a task it served in the same plan, and one there
    already that has a row of it now; none where the plan laid none there, so no later step is taken for one. A draft
    the person never approved gives none: only what they ticked has started, and while a step there is not theirs yet,
    nothing is said. One too large to review hands nothing on, as a split has its edits made again. With them stand
    those of the person's steps the frame holds, so the plans beside it, as many as ever were, are read only once one
    of these is gone. None where the record stays as it is; with none yet, whose place those gone by now took is not
    known, and none is told of them."""
    root = tree.frames.get("")
    if root is None:
        return None
    held = _record(where)
    links, stood = held or ({}, set())
    here = {claims.row_id("", each): each for each in root["claims"]}
    stands = {cid for cid in here if cid in started or cid in new}
    if gone := stood - here.keys():
        out = claims.dropped_rows(project, root)
        links = {cid: by for cid, by in links.items() if cid in out}
        for cid in gone & out.keys():
            plan, (tasks, rows) = claims.plan_of(out[cid]), _served(out[cid])
            there = [(one, _served(each)) for one, each in here.items() if claims.plan_of(each) == plan]
            by = {one for one, (mine, held_) in there if mine & tasks and (one not in started or held_ & rows)}
            if by <= started.keys() | new.keys():
                links[cid] = [] if by and piece.too_large(project, where, cid, plan) else sorted(by)
            else:
                stands.add(cid)  # looked for again, until the steps there are the person's
    return None if held == (links, stands) else {"version": 1, "steps": links, "stands": sorted(stands)}


def _served(step: dict) -> tuple[set, set]:
    """The ids of the items a step rests on, and the words of its rows; none of what is out of its form, as a file
    beside the frame may hold it."""
    labels = step.get("ledger") if step.get("owner") == "work" else None
    rests, parts = (labels.get(key) if isinstance(labels, dict) else None for key in ("rests", "parts"))
    refs = [each for each in rests if isinstance(each, dict)] if isinstance(rests, list) else []
    rows = [each for each in parts if isinstance(each, dict)] if isinstance(parts, list) else []
    tasks = {ref["id"] for ref in refs if ref.get("kind") == "item" and isinstance(ref.get("id"), str)}
    return tasks, {row["words"] for row in rows if isinstance(row.get("words"), str)}


def unmade(project: Path, where: Path, tree: claims.Tree, now: str) -> dict:
    """By the id of each task a step too large to review served, and which was split, what no review read of it: by
    path, how many of its lines stand, or are out, that no smaller step made again (`piece.left_of`). Worked out anew
    from whose each line is now, so a line another hand or another step wrote over is none of it. Of code alone that a
    review would be sent."""
    owners, found = piece.owners_at(project, where, now), {}
    out = piece.split_steps(project, where, owners, tree) if owners is not None else frozenset()
    if not out:
        return found
    rows, reach = claims.dropped_rows(project, tree.frames[""]), ledger.reach(tree.frames[""])
    for cid in sorted(out):
        plan = claims.plan_of(rows[cid])
        if plan in tree.over:
            continue
        left = piece.left_of(project, where, work.chain(project, where), now, cid, owners)
        tasks = _tasks(project, where, tree.frames[""], cid, rows[cid], reach)
        for path in review.readable(project, where, now, left):
            for task in tasks:
                found.setdefault((plan, task), {}).setdefault(path, []).append(left[path])
    return found


def _tasks(project: Path, where: Path, frame: dict, cid: str, step: dict, reach: dict) -> set:
    """The tasks a step taken out of its plan served, as that plan has them now. Where it has none of them, as laid out
    again under other ids, those of the steps that came after it."""
    mine = [each for each in frame["claims"] if claims.plan_of(each) == claims.plan_of(step)]
    served = _served(step)[0] & {(each.get("ledger") or {}).get("id") for each in mine}
    if not served:
        at = {snap.commit: n for n, snap in enumerate(work.chain(project, where).snaps)}
        began = {one: at.get(commit, -1) for one, commit in machine.starts(where).items()}
        later = [each for each in mine if began.get(claims.row_id("", each), -1) > began.get(cid, -1)]
        served = {ident for each in later for ident in _served(each)[0]}
    return {task for ident in served for task in reach.get(ident, ())}


def gone(
    project: Path, where: Path, tree: claims.Tree, held: work.Chain, now: str, pieced: dict, near: dict, passes
) -> tuple[dict, dict]:
    """What a pass of a plan may lean on no more once every step of it stands as it was done: by plan, the address of
    each step all of whose code later steps replaced (`piece.emptied`), as `Gone`, `passes` giving the rows of a step
    that passed at an address by its own change. A row that rests on one was read in code that is gone, so it is looked
    for once more, and until every step stands its pass is left alone, as the code may change again. And `near`, as
    `there` gives it, with each of those steps that is of another plan: at its last done where that plan is over or
    left, and else as it stands, or not at all while it is worked on."""
    found, more, plans = {}, {}, {}
    for key, each in pieced.items():
        plans.setdefault(claims.plan_of(each["rows"][0]), {})[key[1]] = key
    whose = {cid: plan for plan, mine in plans.items() for cid in mine}
    for plan, mine in plans.items():
        here = near.get(plan, {})
        if plan in tree.over or not all(cid in here for cid in mine):
            continue
        for cid in mine:
            at = piece.emptied(project, where, held, cid, now)
            if at is None:
                continue
            by, was = piece.replacers(project, where, held, cid), dict(held.snaps[at].addresses).get(cid)
            found.setdefault(plan, {})[here[cid]] = Gone(by, passes(mine[cid], was) if was else frozenset())
            for one in by - set(mine):
                if whose.get(one) in (None, *tree.over):
                    at = (piece.last_done(held, one) or (0, None))[1]
                else:
                    at = near.get(whose[one], {}).get(one)
                more.setdefault(plan, {}).update({one: at} if at else {})
    return {plan: {**each, **more.get(plan, {})} for plan, each in near.items()}, found


def _record(where: Path) -> Optional[tuple[dict, set]]:
    """What the record holds: by each step left out those that took its place, and the steps that stood; None with no
    record, one another hand wrote, or one not in its form."""
    try:
        raw = machine.mine(where, machine.REPLACED, machine.RECORD_BYTES)
        held = claims.strict(raw.decode("utf-8")) if watch.own(where, machine.REPLACED, raw, strict=True) else None
    except (OSError, ValueError, RecursionError, claims.NotPlain, claims.TooLarge):
        return None
    if not isinstance(held, dict) or held.get("version") != 1:
        return None
    steps, stood = held.get("steps"), held.get("stands")
    lists = [*steps.values(), stood] if isinstance(steps, dict) else [None]
    formed = all(isinstance(each, list) and all(isinstance(one, str) for one in each) for each in lists)
    return (steps, set(stood)) if formed else None


def handed(
    project: Path, where: Path, tree: claims.Tree, held: work.Chain, now: str, pieced: dict, near: dict
) -> tuple[dict, dict]:
    """`near`, as `there` gives it, with the steps a plan left out as others took their place, and by the id of each
    that did those it took, with their address at the snapshot `now`: those alone of which a line still stands, and only
    for a step whose own review leaves a row to look for, or had one looked for."""
    owners = piece.owners_at(project, where, now)
    out = piece.dropped(project, owners, tree) if owners else frozenset()
    links = (_record(where) or ({}, set()))[0] if out else {}
    if not links:
        return near, {}
    found, more = {}, {}
    for (_, cid), each in pieced.items():
        plan = claims.plan_of(each["rows"][0])
        before = _before(links, cid) & out if cid in near.get(plan, {}) else ()
        if not before or not _short(review.kept(where, plan, near[plan][cid])):
            continue
        found[cid] = {old: piece.address_left(project, where, held, now, old, owners) for old in sorted(before)}
        more.setdefault(plan, {}).update(found[cid])
    return {plan: {**each, **more.get(plan, {})} for plan, each in near.items()}, found


def _before(links: dict, cid: str) -> set:
    """Each step whose place this one took, and each whose place that one had taken, each looked at once."""
    found: set = set()
    left = {cid}
    while left:
        left = {old for old, by in links.items() if not left.isdisjoint(by)} - found
        found |= left
    return found


def _short(record: Optional[dict]) -> bool:
    """Whether a step's own review left a row to look for in others, or had one looked for."""
    if record is None:
        return False
    return "wider" in record or any(lacks(record, *review.said(record, each["words"])) for each in record["rows"])


def lacks(record: dict, outcome: Optional[str], why: Optional[str]) -> bool:
    """Whether a row, as it stands by its step's record, is one to look for in the other steps: a no, one with no change
    of its own step's to read, one that passed and whose ground changed since, or one whose last look could read
    nothing."""
    bare = record.get("cause") in ALONE or record["why"] in (None, words.REVIEW_NO_CODE)
    return outcome == "gap" or (outcome == "unreviewed" and bare) or (outcome, why) == ("unread", words.BLOCK_TO_RUN)


def last(record: dict, address: str, rows: tuple, out: dict) -> Optional[frozenset]:
    """The steps whose code stands in the place of what `rows` of a step passed on, by claim id, `out` as `gone` gives
    it for their plan; None where none of them passed on code that is gone."""
    leans = {at for each in (record.get("wider") or {}).get("rows", ()) if each["words"] in rows for at in each["on"]}
    own = {address} if address in out and out[address].passed & set(rows) else set()
    rests = [out[at].by for at in own | leans if at in out]
    return frozenset().union(*rests) if rests else None


def repeated(where: Path, held: work.Chain, look: Look) -> Look:
    """A last look less each row that one before it answered beside the very same work, as the step was only declared
    done again with nothing changed: that answer, a no too, is kept with its record now, and no call is made for it."""
    for snap in reversed(held.snaps) if look.last is not None else ():
        at = dict(snap.addresses).get(look.cid)
        before = (review.kept(where, look.plan, at) or {}).get("wider") if at not in (None, look.address) else None
        if before is None or not set(look.others.values()) <= set(before["among"]):
            continue
        rows = [each for each in before["rows"] if "over" in each and each["words"] in look.rows]
        if rows:
            taken = {each["words"] for each in rows}
            mine = look._replace(rows=tuple(row for row in look.rows if row in taken))
            _keep(where, mine, {**before, **review._spent(None, None), "rows": rows})
            record = review.kept(where, look.plan, look.address) or look.record
            return look._replace(rows=tuple(row for row in look.rows if row not in taken), record=record)
    return look


def unkept(said: str, address: str) -> dict:
    """The record a last look at a step begins from where an older release's pass is all that is kept of it."""
    return {"version": review.VERSION, "why": None, "step": said, "address": address, "rows": []}


def shut(record: Optional[dict]) -> set:
    """The rows of a step whose last look could read nothing, so nobody but the person can settle them."""
    return {each["words"] for each in ((record or {}).get("wider") or {}).get("rows", ()) if "why" in each}


def looked(record: dict) -> set:
    """The addresses of the steps a step's rows were looked for in already."""
    return set((record.get("wider") or {}).get("among", ()))


def settled(record: dict, closed: tuple) -> bool:
    """Whether no row of a step whose own change gave no review waits for the person: another step's change shows it,
    Scope was off, or it is among those they `closed`."""
    shown = {each["words"] for each in (record.get("wider") or {}).get("rows", []) if each["on"]}
    return all(each["words"] in shown or "why" in each or each["words"] in closed for each in record["rows"])


def ask(project: Path, where: Path, held: work.Chain, looks: list, who: tuple, deadline: float, named) -> tuple:
    """The rows of `looks`, all of one plan, asked about in one call, beside the change of every step they may be looked
    for in, and what it said kept with each step's own review. Gives what it took, as (model calls, tokens), and its
    record, for who answered, none where none of those steps holds code to ask about; nothing is kept where it could
    not be asked now, so the next turn's end asks it. A last look (`Look.last`) is not asked where the code it is about
    cannot be shown, as a no would then say nothing, and is kept with why."""
    order = {cid: at for look in looks for cid, at in ((look.cid, look.address), *look.others.items())}
    before = frozenset().union(*(look.before for look in looks))
    first, out = {look.cid for look in looks}.union(*(look.last or () for look in looks)), {}
    text, spans = _changes(project, where, held, order, first, before, out)
    shut = [_unshown(project, where, held, look, order, spans, out) for look in looks]
    asked = [(look, row) for look, why in zip(looks, shut) if why is None for row in look.rows]
    found, late = review._spent(None, None), None
    if any(at in spans for look, _ in asked for at in look.others.values()):
        said = "\n".join(dict.fromkeys(look.words for look, _ in asked))
        step = review.Step(looks[0].plan, said, "", tuple(row for _, row in asked))
        found, late = review._once(where, step, review.Sent(text, "", {}), (), True, who, deadline, named)
    if late is not None:
        return (found["tries"], sum(found["tokens"].values())), None
    answers = found.pop("answers", None) or [None] * len(asked)
    instead = found.pop("instead", None)
    patch = hashlib.sha256(text.encode("utf-8")).hexdigest()
    found = {"why": None, **found}
    failed = found["tries"] and found["why"] is not None  # asked, with no answer: the next turn's end asks once more
    for look, why in zip(looks, shut):
        rows = [
            {"words": row, **answer, "on": _on(look, answer, spans)}
            for (mine, row), answer in zip(asked, answers)
            if mine is look and answer is not None
        ]
        if look.last is not None and not failed and not rows:  # nothing to ask about, or a secret in all of it
            rows = [{"words": row, "why": why or found["why"], "on": []} for row in look.rows]
        rows = rows if look.last is None else [{**each, "over": list(look.over)} for each in rows]
        among = [] if failed and why is None else sorted(look.others.values())
        _keep(where, look, {**found, "among": among, "patch": patch, "rows": rows})
    record = {**found, **({"instead": instead} if instead else {})}
    return (found["tries"], sum(found["tokens"].values())), record if found["tries"] else None


def _unshown(
    project: Path, where: Path, held: work.Chain, look: Look, order: dict, spans: dict, out: dict
) -> Optional[str]:
    """Why a last look cannot be asked now or as the work stands: the code of a step in the place of what is gone is
    left out of the call, whole or in a file the gone code stood in, or none of them has any. None where it can be, and
    for any other look."""
    if look.last is None:
        return None
    files = {
        path for cid, at in order.items() if at not in spans for path in piece.footprint(project, where, held, cid)
    }
    for cid in sorted(look.last & out.keys()):
        why, back = out[cid]
        kept = sorted(files & set(back))
        if why or kept:
            return why or words.review_held_back(kept)
    return None if any(at in spans for at in look.others.values()) else words.REVIEW_NO_CODE


def _changes(
    project: Path,
    where: Path,
    held: work.Chain,
    order: dict,
    first: set,
    before: frozenset = frozenset(),
    out: Optional[dict] = None,
) -> tuple[str, dict]:
    """The change of each step in `order`, by claim id, one after another as they were done, its lines numbered on
    through all of them, and by its address the numbers it has there. The steps in `first` are taken before the others,
    then those in `before`, whose place they took and which may never have been done, and one that would take the whole
    past what a review reads is left out: `out` is given each such step with why, and each a file of which is held back
    with those files, each with why."""
    texts, size, out = {}, 0, {} if out is None else out
    for cid in sorted(order, key=lambda each: (each not in first, each not in before)):
        try:
            text, left = review.change(project, where, review.spans(project, where, held, cid, cid in before))
        except review.Large as large:
            out[cid] = words.review_too_large(large.args[0], review.LIMIT_BYTES), {}
            continue
        except work.GitFailed:
            out[cid] = words.GIT_UNSHOWN, {}
            continue
        more = len(text.encode("utf-8"))
        if size + more > review.LIMIT_BYTES:
            out[cid] = words.review_too_large(size + more, review.LIMIT_BYTES), {}
            continue
        out[cid] = None, {path: left[path] for path in review.held_back({"left": left})}
        if text:
            texts[cid], size = text, size + more
    parts, spans, count = [], {}, 0

    def ended(cid: str) -> tuple:
        return (piece.turns(held, cid)[-1], 0) if cid in before else (piece.last_done(held, cid)[0], 1)

    for cid in sorted(texts, key=ended):
        text, last = review.numbered(texts[cid], count)
        parts.append(text)
        spans[order[cid]], count = range(count + 1, last + 1), last
    return "".join(parts), spans


def _on(look: Look, answer: dict, spans: dict) -> list[str]:
    """The addresses of the other steps a yes rests on, by the lines it names; every one it was asked beside where it
    names none of theirs and its own step has no code there, or signs alone, as a bracket, once later steps replaced its
    code. None of a no, nor of a yes that rests on its own step's lines alone: those were read before, and answered
    no."""
    if answer["verdict"] != "yes":
        return []
    others = set(look.others.values()) & set(spans)  # another step asked about beside it may have been shown one more
    named = {at for at in others if set(spans[at]) & set(answer["lines"])}
    if not named and (look.bare or (look.address not in spans and (look.last is not None or not answer["lines"]))):
        named = others
    return sorted(named)


def _keep(where: Path, look: Look, found: dict) -> None:
    """What the other steps showed of a step's rows, kept in its own review's record, beside each row that passed so
    before and was not asked about now, or that a last look asked about and got no answer for."""
    before = (look.record.get("wider") or {}).get("rows", [])
    asked = {each["words"] for each in found["rows"]} if look.last is not None else look.rows
    rows = [*(each for each in before if each["words"] not in asked), *found["rows"]]
    name = review.name_of(review.Step(look.plan, look.words, look.address, ()))
    record = {**look.record, "wider": {**found, "rows": rows}}
    watch.kept(where, (name,), lambda: machine.keep_json(where / name, record), optional=True)
