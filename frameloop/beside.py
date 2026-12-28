"""Two sessions at work in one project at once: whose each change is, by the call that made it. While another session
is at work, the hook after each call keeps the work as it stands and as it was before what the call changed
(`hooks._strayed`), and a turn's end reads from both sessions' rows which paths are whose (`piece.turn_owners`)."""

from __future__ import annotations

from pathlib import Path
from typing import NamedTuple, Optional

from frameloop import machine, watch, work


def at_work(rows: list) -> set:
    """The sessions with a prompt among the log's rows and no turn's end after it."""
    found: set = set()
    for row in rows:
        if row.get("event") == "prompt":
            found.add(row.get("session"))
        elif machine.ends_turn(row):
            found.discard(row.get("session"))
    return found


def others(where: Path, rows: list, session: str) -> bool:
    """Whether another session is at work in the project, but one that ended with its turn unfinished, or was at any
    moment of this session's turn: from then on each call of the turn is told, so none is taken for the other's."""
    if all(row.get("session") in (session, None) for row in rows):
        return False
    start = machine.turn_start(rows, session)
    began = next((n for n in range(start + 1, len(rows)) if rows[n].get("session") == session), len(rows))
    during = any(row.get("session") not in (session, None) for row in rows[began:])
    return during or bool(at_work(rows) - {session} - watch.left(where))


def own_change(
    project: Path, where: Path, rows: list, since: float, now: str, named: Optional[str]
) -> tuple[list[str], dict]:
    """The paths the call that ends at the snapshot `now`, out since a moment, changed itself, and what its row keeps
    of them: `before`, the work less that change, and the number of the watch's entry it began at. A path is its own
    where the disk shows it touched meanwhile (`work.by_calls`) and it stands otherwise than before the call, or than a
    call that ended meanwhile left it. One that names its file changed that one alone, and whatever another call that
    ended meanwhile took of it."""
    begun = watch.begun(where, since)
    kept = [row for row in rows if isinstance(row.get("tree"), str)]
    early = [row for row in kept if not watch.after(row, begun - 1)] or kept[:1]
    was = early[-1]["tree"]
    paths = work.by_calls(project, where, since, was, now, work.changed(project, where, was, now))
    paths = [path for path in paths if named in (None, path)]
    stood, there = work.entries(project, where, was, paths), work.entries(project, where, now, paths)
    for row in kept[len(early) :] if paths else ():
        _, left = _claim(project, where, row)
        # what a command that ended meanwhile holds of a file as it stands now may be this call's, which names it
        stood.update(
            {path: left[path] for path in left.keys() & paths if not (named and left[path] == there.get(path))}
        )
    own = [path for path in paths if stood.get(path) != there.get(path)]
    before = work.rewritten(project, where, now, {path: stood.get(path) for path in own})
    return own, {"before": before, "begun": begun} if own else {}


def _claim(project: Path, where: Path, row: dict) -> tuple[dict, dict]:
    """What a call changed itself, as its row keeps it: by path, the entry before it and the one it left, None where
    there is none. Nothing for any other row, or one whose tree is gone from the store."""
    before = row.get("from", row.get("before"))
    if row.get("event") != "stray" or not isinstance(before, str) or not isinstance(row.get("tree"), str):
        return {}, {}
    try:
        paths = work.changed(project, where, before, row["tree"])
        sides = [work.entries(project, where, tree, paths) for tree in (before, row["tree"])]
    except work.GitFailed:
        return {}, {}
    return {path: sides[0].get(path) for path in paths}, {path: sides[1].get(path) for path in paths}


def theirs_alone(project: Path, where: Path, rows: list, was: str, now: str, paths: list[str]) -> set[str]:
    """Those of the `paths` that stand otherwise at the snapshot `now` than at `was` by the calls of `rows` alone: each
    call changed the path as the one before left it, and the last left it as it stands now."""
    stood, there = work.entries(project, where, was, paths), work.entries(project, where, now, paths)
    for _, before, left in ((row, *_claim(project, where, row)) for row in rows if paths):
        stood.update({path: left[path] for path in left if before[path] == stood.get(path)})
    return {path for path in paths if stood.get(path) == there.get(path)}


class Parted(NamedTuple):
    """A turn's rows, each tree of them with what only other sessions changed as it stands now, so no stretch of the
    turn's holds it as a change."""

    rows: list  # the session's own, and each call's of another's that changed a path both did
    alone: dict  # by path only other sessions changed, its entry now
    left: frozenset  # of those, each a session changed that ended with its turn unfinished, which will tell none


def parted(
    project: Path,
    where: Path,
    rows: list,
    walked: list,
    session: str,
    base: str,
    now: str,
    out: Optional[float],
    first: Optional[int],
) -> Parted:
    """The rows `walked` of a session's turn, from the work at `base` to `now`, parted from what other sessions at work
    changed meanwhile. A path both changed, or that changed too where no call tells it, is followed call by call: its
    rows hold it, under `shared`, as it was before each call and after. A call that began before the turn did, by the
    number `first` of the watch's entry there, is followed from the turn's own beginning. What another session's call
    still out, since `out`, changed so far is that one's too (`_so_far`)."""
    if out is None and all(row.get("session") == session for row in walked):
        return Parted(walked, {}, frozenset())
    claimed = [(row, *_claim(project, where, row)) for row in walked]
    if out is not None:
        begun = watch.begun(where, out)
        claimed.append(({"begun": begun}, *_so_far(project, where, claimed, base, now, out, begun)))
    began = work.entries(project, where, base, sorted({path for _, _, left in claimed for path in left}))
    theirs: dict = {}  # by path, the other sessions that changed it
    for row, was, left in claimed:
        if row.get("session") != session:
            if first is not None and row.get("begun", 0) <= first:
                was.update({path: began.get(path) for path in left if path not in theirs})
            for path in [path for path in left if was[path] == left[path]]:
                del left[path]
            for path in left:
                theirs.setdefault(path, set()).add(row.get("session"))
    ended = at_work(rows) & watch.left(where)
    there = work.entries(project, where, now, sorted(theirs))
    both = _both(claimed, session, theirs, began, there)
    alone = {path: there.get(path) for path in theirs if path not in both}
    return Parted(
        _followed(project, where, claimed, session, both, began, alone),
        alone,
        frozenset(path for path in alone if theirs[path] & ended),
    )


def _both(claimed: list, session: str, theirs: dict, began: dict, there: dict) -> dict:
    """Of the paths other sessions changed, `theirs`, each this one changed too, or that changed where no call tells
    it, as this session's own before the other began: as the first call to change it found it."""
    found = {path for row, _, left in claimed if row.get("session") == session for path in left} & theirs.keys()
    stood, first = dict(began), {}
    for _, was, left in claimed:
        found |= {path for path in left.keys() & theirs.keys() if stood.get(path) != was[path]}
        first.update({path: was[path] for path in left.keys() - first.keys()})
        stood.update(left)
    found |= {path for path in theirs if stood.get(path) != there.get(path)}
    return {path: first[path] for path in found}


def _followed(
    project: Path, where: Path, claimed: list, session: str, both: dict, began: dict, alone: dict
) -> list[dict]:
    """The rows a turn is walked by. A file is written before the hook after its call runs, so a tree of the turn's may
    hold a change no call told yet: each path `both` changed stands there as the last call to end left it."""
    found, last = [], {path: entry for path, entry in both.items() if entry == began.get(path)}
    for row, was, left in claimed:
        sides = [{path: side[path] for path in left.keys() & both.keys()} for side in (was, left)]
        before, last = {**last, **sides[0]}, {**last, **sides[1]}
        shared = {"shared": sides} if sides[0] else {}
        if row.get("session") != session:
            found += [{**row, **shared}] if shared else []
            continue
        trees = {"tree": held_at(project, where, row["tree"], {**alone, **last})}
        if "from" in row:  # with no piece carried, the call's own change is known by its trees
            trees["from"], shared = held_at(project, where, row["from"], {**alone, **before}), {}
        found.append({**row, **trees, **shared})
    return found


def _so_far(
    project: Path, where: Path, claimed: list, base: str, now: str, out: float, begun: int
) -> tuple[dict, dict]:
    """What another session's call still out, since `out`, changed so far, as `_claim` gives it: each path touched
    since it began that stands otherwise than the last call to end since left it, or than before it began."""
    before = [row["tree"] for row, _, _ in claimed if not watch.after(row, begun - 1)][-1:] or [base]
    try:
        paths = work.by_calls(project, where, out, base, now, work.changed(project, where, base, now))
        stood, there = work.entries(project, where, before[0], paths), work.entries(project, where, now, paths)
    except work.GitFailed:
        return {}, {}
    for row, _, left in claimed:
        stood.update(left if watch.after(row, begun - 1) else {})
    paths = [path for path in paths if stood.get(path) != there.get(path)]
    return {path: stood.get(path) for path in paths}, {path: there.get(path) for path in paths}


def held_at(project: Path, where: Path, tree: str, files: dict) -> str:
    """A snapshot with each path of `files` as it is given there; as it is, where the store holds it no more."""
    try:
        return work.rewritten(project, where, tree, files)
    except work.GitFailed:
        return tree
