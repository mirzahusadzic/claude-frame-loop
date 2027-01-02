"""An addition of a plan's work after it was found (`added`): what the agent says needs it, by a step and lines of code
and never in words of its own, and where it stands once the work changed. So each keeps its first words and its id, and
gets a verdict of its own from each later look, and none is cleared by an edit beside it."""

from __future__ import annotations

import re
from pathlib import Path
from typing import NamedTuple, Optional

from frameloop import added, claims, compare, finish, hooks, lens, machine, settle, steps, watch, words, work

NEEDS = "needs"  # the marker by which the agent names what needs an addition, and its row in the log
# The places such a marker ends on, each as path:line, as a report names them: lines and stretches after one path.
PLACE = re.compile(r"\s*(\S.*?):(\d+(?:-\d+)?(?:,\s*\d+(?:-\d+)?)*)(?=\s|$)")
VERSION = re.compile(r"index\x20[0-9a-f]+\.\.([0-9a-f]+)")  # in git's own diff: a file as the change leaves it
MOST_LINES = 200  # of a marker's stretches together, far more than any step needs to show


class Claim(NamedTuple):
    """What the agent says of an addition: the step that needs it, by its claim id, the lines of code that show it, and
    the work they were named in."""

    step: str
    at: tuple
    tree: Optional[str]


# What the agent says.


def say(project: Path, where: Path, session: str, name: str) -> str:
    """The session's word that a step of the plan needs an addition, each named by its handle, with the lines that show
    it: kept for the next look, where the reviewer alone decides on it. An addition it was read for once is read again
    only where the code changed since."""
    handle, _, rest = name.partition(" ")
    tree = finish.taken(where, claims.load(project), machine.switch_read(where)[0])
    plans = {plan for frame in tree.frames.values() for plan in claims.plans(frame)} - set(tree.over)
    known = {id_: (plan, *held) for plan in plans for id_, held in known_of(project, where, plan).items()}
    found = [id_ for id_ in known if re.fullmatch(r"[0-9a-f]{6,}", handle) and id_.startswith(handle)]
    if len(found) != 1:
        return words.needs_unknown(handle)
    plan, record, one = known[found[0]]
    if found[0] in settle.refused(where, plan):
        return words.NEEDS_REFUSED
    named, _, shown = rest.strip().partition(" ")
    step, refused = steps._take_up(project, where, named)
    if step is None:
        return refused
    rows = {claims.row_id("", row): claims.plan_of(row) for row in tree.frames[""]["claims"]}
    if rows.get(step[1]) != plan:
        own = [each for (_, cid), each in steps.handles(tree).items() if rows.get(cid) == plan]
        return words.carries_unknown(named, project.name, own)
    at = _places(shown)
    now = _snapshot(project, where)
    if not at or not _there(project, where, now, at):
        return words.NEEDS_NO_LINE
    row = {"event": NEEDS, "session": session, "plan": plan, "addition": found[0], "step": step[1], "at": at}
    watch.kept(where, (), rows=({**row, "tree": now},))
    return words.needs_noted(one["sentence"], found[0] in (record.get("answered") or {}))


def _places(said: str) -> list[str]:
    """Each place a marker names, as path:line, every line of a stretch by itself; none where any of it is no place."""
    found, end = [], 0
    while end < len(said.rstrip()):
        each = PLACE.match(said, end)
        if each is None:
            return []
        for stretch in each[2].split(","):
            first, _, last = stretch.partition("-")
            found += [f"{each[1]}:{n}" for n in range(int(first), min(int(last or first), int(first) + MOST_LINES) + 1)]
        end = each.end()
    return list(dict.fromkeys(found))[:MOST_LINES]


def _snapshot(project: Path, where: Path) -> Optional[str]:
    try:
        return work.snapshot(project, where)
    except (work.Filters, work.GitFailed, OSError):
        return None


def _there(project: Path, where: Path, tree: Optional[str], at: list) -> bool:
    """Whether each place is a line of a file as the work stands, where that can be told."""
    if tree is None:
        return True
    texts = {path: work.lines(project, where, tree, path) for path in {each.rpartition(":")[0] for each in at}}
    return all(0 < int(line) <= len(texts[path] or ()) for path, _, line in (each.rpartition(":") for each in at))


def claimed(where: Path) -> dict:
    """The newest claim for each addition, by its id, as the log holds them."""
    rows = [row for row in hooks._recorded(where) if row.get("event") == NEEDS]
    return {row["addition"]: Claim(row["step"], tuple(row["at"]), row["tree"]) for row in rows}


def unread(seen: hooks.Seen, plan: str, record: Optional[dict]) -> dict:
    """The claims, by its addition's id, no reviewer read yet beside the work of a record that has an answer: none for
    one the person approved, or said no to."""
    some = {added.ident(plan, record, one) for one in (record or {}).get("added") or ()}
    some = {id_ for id_ in some if claims.addition_tick(id_) not in seen.ticks}
    some -= {*((record or {}).get("answered") or {}), *(settle.refused(seen.where, plan) if some else ())}
    return {id_: claim for id_, claim in claimed(seen.where).items() if id_ in some} if some else {}


# Where it stands.


def known_of(project: Path, where: Path, plan: str) -> dict:
    """Each addition ever found in a plan, by its id, as the newest record that names it holds it: (that record, the
    addition). One the reviewer found needed is among them, as it may be needed no more."""
    order = {snap.tree: n for n, snap in enumerate(work.chain(project, where).snaps)}
    records = sorted(added._records(where, plan), key=lambda record: order.get(record.get("tree"), -1))
    return {
        added.ident(plan, record, one): (record, one)
        for record in records
        for one in [*(record["added"] or ()), *(record.get("needed") or ())]
    }


def still(seen: hooks.Seen, plan: str) -> list[dict]:
    """Each addition known before whose code still stands in the work as it is now, with its id, its first words, where
    it stands now, the newest claim for it, and what the person said of it: that it is approved, or `refused`, what they
    approved of the plan `since`, and whether that no is `held` whatever a reviewer says, as that is nothing. One taken
    out is none of them, though other code may read the same."""
    found, said, noes = [], claimed(seen.where), settle.refused(seen.where, plan)
    for id_, (record, one) in known_of(seen.project, seen.where, plan).items():
        at = moved(seen, record.get("tree"), one["at"])
        if not at:
            continue
        had = (record.get("answered") or {}).get(id_)
        claim = said.get(id_) or (Claim(had["step"], tuple(had["at"]), had["tree"]) if had else None)
        needed = one in (record.get("needed") or ())
        agreed = claims.addition_tick(id_) in seen.ticks
        told = {"agreed": agreed, "refused": id_ in noes and not agreed}
        told["since"] = added.since(seen, plan, str(noes[id_])) if told["refused"] else ()
        told["held"] = told["refused"] and not told["since"]
        found.append({**one, "id": id_, "at": at, "claim": claim, "needed": needed and not told["held"], **told})
    return found


def moved(seen: hooks.Seen, then: Optional[str], at) -> list[str]:
    """Where lines named as path:line in the work `then` stand now, those that do, in their order; none where what is
    left of them are signs alone, as a bracket. With no such work known they are taken where they were."""
    if then is None or then == seen.snap:
        return list(at)
    found, words_ = [], False
    maps = {path: _since(seen, f"{then}:{path}", path) for path in {each.rpartition(":")[0] for each in at}}
    for path, _, line in (each.rpartition(":") for each in at):
        now = (int(line), path) if maps[path] is None else maps[path].get(int(line))
        if now is not None:
            found.append(f"{path}:{now[0]}")
            words_ = words_ or re.search(r"\w", now[1]) is not None
    return found if words_ else []


def placed(seen: hooks.Seen, text: str) -> list[str]:
    """Where each numbered line of a change stands in the work as it is now, as path:line. A change shows each file as
    its step left it, and a step after that one may have moved the line. One taken out, or that nobody can follow, is
    named as the change has it."""
    found, maps, version, at = [], {}, "", iter(lens.places(text))
    for line in text.split("\n"):
        named, mark = VERSION.match(line), lens.NUMBERED.match(line)
        version = named[1] if named else version
        if not mark:
            continue
        place = next(at)
        path, _, n = place.rpartition(":")
        if mark[1] == "+":
            if (path, version) not in maps:
                maps[path, version] = _since(seen, version, path) or {}
            now = maps[path, version].get(int(n))
            place = f"{path}:{now[0]}" if now is not None else place
        found.append(place)
    return found


def _since(seen: hooks.Seen, then: str, path: str) -> Optional[dict]:
    """By its number in an earlier version of a file, as git names one, each line that stands now, with its number now
    and its text; None where nobody can read it line by line, so what stands in it is not known."""
    was = work.lines_of(seen.project, seen.where, then)
    now = work.lines(seen.project, seen.where, seen.snap, path)
    if work.UNREAD in (was, now):
        return None
    found = {}
    for kind, i1, i2, j1, _ in compare.opcodes(was or [], now):
        if kind == "equal":
            found.update({i1 + n + 1: (j1 + n + 1, was[i1 + n]) for n in range(i2 - i1)})
    return found
