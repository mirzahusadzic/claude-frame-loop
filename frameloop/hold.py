"""What holds: paths a turn must not touch, each file of them broken until it is put back; a piece's commands, run once
as the piece is declared done; and a plan's contracts, each run as a piece it joins is done.

Only what the person ticked is run: a command that arrives in a frame file is the project's until then, and is
never run. Only a command that ran and passed holds. A contract's command that does not hold opens the pieces
across it (across).
"""

from __future__ import annotations

import fnmatch
import time
from pathlib import Path
from typing import Callable, Iterator, Optional

from frameloop import approval, claims, machine, now, piece, screen, watch, words, work

NOT_STARTED = (126, 127)  # the shell's exit for a command it could not execute, or could not find
RESERVE = 30.0  # seconds a turn's end keeps for each command still to come, so one slow command fails alone
MOMENT = 1.0  # the least time a command is given, however many follow it


def checks(
    tree: claims.Tree, ticks: set[str], changed: list[str], sets: Optional[dict] = None, down: Optional[dict] = None
) -> list[tuple]:
    """Each path rule a change bears on, as (kind, name, result, paths, key, place): the person's failed where `down`
    names files of it broken (`broken`), or where the change touched any it keeps, with no `down` to go by; and
    unticked where the person did not tick it. The holds of a place are its frame file's, and the person's own as they
    ticked them there, so a hold gone from the file by another hand is held all the same. A command is run as its piece
    is done (`done`), never here."""
    found = []
    for place, kind, thing, key in applying(tree, sets):
        if kind == "path":
            persons = approval.hold_is_persons(ticks, place, thing)
            paths = sorted(down[key]) if persons and key in (down or {}) else changed
            found += [(*each, key, place) for each in _untouched(thing, paths, persons)]
    return found


def last_rules(held: work.Chain, upto: Optional[int] = None) -> dict:
    """The path rules as the newest turn's end of the chain left them, before its index `upto` where one is given."""
    return next((snap.rules for snap in reversed(held.snaps[:upto]) if snap.kind == "turn"), {})


def broken(
    project: Path,
    where: Path,
    held: work.Chain,
    rows: list,
    at: Optional[int],
    tree: claims.Tree,
    ticks: set[str],
    sets: dict,
    work_now: str,
    begun: Optional[str] = None,
) -> dict:
    """By the key of each path rule of the person's, each file of it that does not stand as they left it, with the entry
    it should have, None where none: what a turn's end keeps with its turn, so a file broken stays so until it is put
    back. What changed after the last turn's end and before the next prompt is the person's own, and stands as they left
    it. Where this session's turn began before that end, at `at`, another's ended while it ran, or its own held it open
    and it went on with no prompt: its changes are read from there too. A rule approved since the last turn's end is
    held from the prompt that took it, as nothing before was under it. In a turn that began with no prompt, the work as
    its first call found it, `begun`, is as the person left it."""
    mine = {
        key: thing
        for place, kind, thing, key in applying(tree, sets)
        if kind == "path" and approval.hold_is_persons(ticks, place, thing)
    }
    last = max((n for n, snap in enumerate(held.snaps) if snap.kind == "turn"), default=None)
    after = held.snaps[0 if last is None else last + 1 :]
    if not mine or (last is None and not after):
        return {}
    end = after[0].tree if last is None else held.snaps[last].tree
    left = begun or (after[0].tree if after and at != last else end)  # the work as the person left it
    beside = last_rules(held, at + 1) if at is not None and last is not None and at < last else {}
    before, found = last_rules(held), {}
    for key, thing in mine.items():
        if key in before:
            stood, theirs = (_entries(project, where, each, before[key]) for each in (end, left))
            should = {path: entry for path, entry in before[key].items() if stood[path] == theirs[path]}
            trees = [held.snaps[at].tree, left] if key in beside else [left]
        else:
            should, trees = {}, [_taken_at(where, rows) or left]
        for each in trees:
            paths = _under(thing, work.changed(project, where, each, work_now))
            should = {**_entries(project, where, each, paths), **should}
        stands = _entries(project, where, work_now, should)
        found[key] = {path: entry for path, entry in sorted(should.items()) if stands[path] != entry}
    return found


def _entries(project: Path, where: Path, tree: str, paths) -> dict:
    """Each path's mode and object in a snapshot, as one word; None where it holds no such file."""
    held = work.entries(project, where, tree, sorted(paths))
    return {path: ":".join(held[path]) if path in held else None for path in paths}


def _taken_at(where: Path, rows: list) -> Optional[str]:
    """The work at the prompt that took the newest approval, where that came since the last turn's end."""
    boundary = watch.request_boundary(where)
    since = rows[max((n for n, row in enumerate(rows) if machine.ends_turn(row)), default=-1) + 1 :]
    return next((row.get("tree") for row in since if row.get("event") == "prompt" and watch.after(row, boundary)), None)


def _persons(ticks: set[str], now: Callable[[str], bool], place: str, hold: dict) -> Callable[[], bool]:
    """Whether a hold is the person's, asked right before its command would run: ticked by them, and its tick as
    `now` reads it at that moment."""
    return lambda: approval.hold_is_persons(ticks, place, hold) and now(claims.hold_tick(place, hold))


def due(tree: claims.Tree, addresses: dict, kept: set, sets: Optional[dict] = None) -> list[tuple]:
    """The commands of each piece declared done in this turn, by `addresses`, and of each contract joining one, in
    order, as (place, the hold, its key, the digest of where it is checked, the addresses that is of, whether it held
    there before): one that held at the same content, as `kept` knows, holds and is not run again."""
    found = []

    def once(place: str, thing: dict, *at: str) -> None:
        checked = piece.checked_at(place, thing, *at)
        found.append((place, thing, claims.hold_tick(place, thing), checked, at, checked in kept))

    built: dict = {}
    for (place, cid), each in sorted(piece.unfinished(tree, sets).items()):
        if piece.closed(
            tree, place, each, built
        ):  # closed by the person, or every task it serves: its commands run no more
            continue
        for thing in each["holds"] if cid in addresses else []:
            once(place, thing, addresses[cid])
    for place, thing, named in pacts(tree, sets):  # each contract joining a piece done in this turn, run once
        plan = claims.plan_of(thing)  # a contract names its pieces inside its own plan
        done = sorted(
            addresses[claims.claim_id(place, said, plan)]
            for said in named
            if claims.claim_id(place, said, plan) in addresses
        )
        if done:
            once(place, thing, *done)
    return found


def put_off(found: list[tuple], now_at: set, urgent: set, was: dict, kept: set) -> tuple[list[tuple], dict]:
    """Of the commands due, those this turn's end runs, and apart, by the key of its result, the tick of each put off to
    the end of its plan. It runs those of a piece at an address of `now_at`, as one finished in this turn, and each
    `urgent` by its tick, as one that did not hold when it last ran. So is one that never held at its piece's last done,
    `was` giving that done's address by the one the piece has now."""
    runs, later = [], {}
    for each in found:
        place, thing, key, checked, at, _ = each
        before = "contract" in thing or piece.checked_at(place, thing, *(was.get(one, one) for one in at)) in kept
        if now_at & set(at) or key in urgent or not before:
            runs.append(each)
        elif "contract" not in thing:
            later[checked] = key
    return runs, later


def share(left: float, after: int) -> float:
    """The seconds a command may take of the `left` a turn's end has: all of it where none follows, else less a reserve
    for each command still to come, and never less than an even share of what is left, nor than a moment. Past
    STOP_SECONDS / RESERVE commands the reserve alone would leave the first a moment each."""
    return left if after == 0 else max(MOMENT, left - after * RESERVE, left / (after + 1))


def to_run(found: list[tuple]) -> int:
    """How many of the commands due will run: all but those that held at the same content before."""
    return sum(1 for *_, held in found if not held)


def done(
    found: list[tuple],
    ticks: set[str],
    project: Path,
    deadline: float,
    ticked: Optional[Callable[[str], bool]] = None,
) -> tuple[list[tuple], dict, list[tuple]]:
    """Each command due, run in order, inside a run that tells the band how many run: one that held there before holds
    unrun, and one cut short runs once more where the others left it the time (_again). Gives each as `checks` gives
    it, and the result of each command that ran, by the digest of its tick and the address, for the chain; and apart,
    as (its tick, the addresses), each that gave way to an OK or a message of the person's, for the next turn's end."""
    current = ticked or (lambda digest: digest in ticks)
    checks, results, late = [], {}, []
    TAILS.clear()
    order = [at for at, each in enumerate(found) if not each[5]]  # those to run, for the band to say how far it is

    def run(at: int, seconds: float) -> tuple:
        place, thing, key, *_ = found[at]
        now.doing(words.now_command(order.index(at) + 1, len(order)))  # they may run for minutes
        persons, own = _persons(ticks, current, place, thing), time.monotonic() + seconds
        kind, name, result, extras, code = _run("command", thing["words"], thing["command"], persons, project, own)
        return kind, name, result, extras, key, place, code, seconds  # how it ended and the time it had, for its row

    after = to_run(found)
    for at, (place, thing, key, checked, _, held) in enumerate(found):
        if held:  # the same command at the same content: checked once
            checks.append(("command", thing["words"], "held", [], key, place))
            continue
        after -= 1  # the commands still to come after this one, each kept its reserve
        seconds = _given(deadline, after)
        checks.append(run(at, seconds))
        results[checked] = checks[at][2]
        if results[checked] == "late" and not checks[at][3]:  # what it left running would meet a second run
            late.append((at, seconds))
    for at, ended in _again(late, run, deadline):
        checks[at] = ended
        results[found[at][3]] = ended[2]
    gave_way = [(each[2], each[4]) for each, check in zip(found, checks) if check[2] == GAVE_WAY]
    results = {key: result for key, result in results.items() if result != GAVE_WAY}
    return [check for check in checks if check[2] != GAVE_WAY], results, gave_way


def _given(deadline: float, after: int) -> float:
    """The seconds a command may take now, by its share of what is left, and never past the deadline."""
    left = deadline - time.monotonic()
    return min(left, share(left, after))


def _again(late: list[tuple], run: Callable[[int, float], tuple], deadline: float) -> Iterator[tuple]:
    """Each command cut short, as (its place among those due, the seconds it had), run once more in the same order
    after all the others, only where it may now take a reserve longer than it had, as a second run of the same length
    would be cut the same: gives each whose second run came to a result of its own. One that the person stopped, or
    that never started, gives none, so the first result stands."""
    for n, (at, had) in enumerate(late):
        seconds = _given(deadline, len(late) - n - 1)
        if seconds >= had + RESERVE:
            ended = run(at, seconds)
            if ended[2] == "late" or ended[6] is not None:  # it ran, to its time or to an end
                yield at, ended


def pacts(tree: claims.Tree, sets: Optional[dict] = None) -> list[tuple]:
    """Each contract of a frame of pieces, as (place, the hold, the words of the pieces it joins: its provider first,
    then those that depend on it); none of a finished plan."""
    found, sets = [], sets or {}
    for place, frame in sorted(tree.frames.items()):
        gone = [hold for hold in sets.get(place, {"holds": []})["holds"] if hold not in frame["holds"]]
        for thing in [*frame["holds"], *gone]:
            if "contract" in thing and claims.plan_of(thing) not in tree.over:
                found.append((place, thing, [thing["contract"]["provider"], *thing["contract"]["dependents"]]))
    return found


def across(named: list[str], done: set) -> list[str]:
    """The pieces a contract that did not hold opens across it, by the pieces of it done in the turn: from its
    provider, those that depend on it; from one that depends on it, its provider; from both sides, every one."""
    provider, dependents = named[0], named[1:]
    opened = set(dependents) if provider in done else set()
    return sorted(opened | ({provider} if any(each in done for each in dependents) else set()))


def applying(tree: claims.Tree, sets: Optional[dict] = None) -> list[tuple]:
    """Every hold that applies, as (place, kind, the thing, its key): a place's holds are its frame file's and the
    person's own as they ticked them there, so a hold gone from the file by another hand applies all the same. Of a
    finished plan its path rules alone apply, until it leaves the frame. The key names its last result."""
    found, sets = [], sets or {}
    for place in sorted(set(tree.frames) | set(sets)):
        frame = tree.frames.get(place) or claims.empty_pieces(place)
        gone = [hold for hold in sets.get(place, {"holds": []})["holds"] if hold not in frame["holds"]]
        for hold in [*frame["holds"], *gone]:
            if "command" in hold and claims.plan_of(hold) in tree.over:
                continue
            found.append((place, "command" if "command" in hold else "path", hold, claims.hold_tick(place, hold)))
    return found


def _under(hold: dict, paths: list[str]) -> list[str]:
    """Those of the paths a path rule keeps untouched."""
    patterns = [pattern for glob in hold["untouched"] if (pattern := claims.path_pattern(glob)) is not None]
    return [path for path in paths if any(fnmatch.fnmatchcase(path, pattern) for pattern in patterns)]


def _untouched(hold: dict, changed: list[str], persons: bool) -> list[tuple]:
    touched = _under(hold, changed)
    if not persons:
        return [("path", hold["words"], "unticked", touched)] if touched else []
    return [("path", hold["words"], "failed" if touched else "held", touched)]


STOPPED = "stopped"  # a command the person's off stopped, or kept from starting: no result of its own
GAVE_WAY = "gave-way"  # one stopped, or kept from starting, as an OK or a message of theirs waits: it runs next time
TAILS: dict = {}  # by its words, each failed command's last lines this turn's end ran, for the session alone


def _run(kind: str, name: str, command: str, persons: Callable[[], bool], project: Path, deadline: float) -> tuple:
    """A command's result, never an error: held, failed, late, unstarted (it could not be started), or spent (the
    time for what holds was spent before its turn); and, held or failed, whether it left something running; then its
    exit code where it ran to an end. Whether it is the person's is asked right before it would run."""
    if not persons():
        return (kind, name, "unticked", [], None)
    left = deadline - time.monotonic()
    if left <= 0:
        return (kind, name, "spent", [], None)
    if now.halted():  # the person's off stopped this check: no command starts after it
        return (kind, name, STOPPED, [], None)
    if now.gives_way():
        return (kind, name, GAVE_WAY, [], None)
    ran = work.run(command, project, left)
    if now.halted():  # and one it stopped is told stopped, never failed, its last result left as it was
        return (kind, name, STOPPED, [], None)
    if now.gives_way():
        return (kind, name, GAVE_WAY, [], None)
    # the shell's own 126 and 127: a command it could not execute or could not find, never the work failing
    unstarted = not ran.started or ran.code in NOT_STARTED
    result = "unstarted" if unstarted else "late" if ran.code is None else "held" if ran.code == 0 else "failed"
    if result == "failed" and ran.tail and screen.secret_in(ran.tail) is None:  # nothing told that looks like a secret
        TAILS[name] = ran.tail
    return (kind, name, result, ["lingers"] if ran.lingers else [], ran.code)
