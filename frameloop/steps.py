"""The person's rows as the work leaves them: each step's handle, what the session declares, how each row of a step
stands now, what a turn's end owes, and the review of each finished step.

A step is judged once, at the turn's end that declares it done, where its commands held: one review of its change
answers yes or no for each of its rows (`review.step`), and that answer is the row's. A row an older release's check
passed stays passed where its reading was kept at the step's address now. What could not be asked in time is owed to
the next turn's end. A task above the steps is asked nothing: it stands by the steps under it (`recoil`).
"""

from __future__ import annotations

import os
import re
from pathlib import Path
from typing import NamedTuple, Optional

from frameloop import (
    approval,
    claims,
    finish,
    history,
    host,
    ledger,
    lens,
    machine,
    once,
    piece,
    recoil,
    review,
    router,
    watch,
    wider,
    words,
    work,
)
from frameloop import now as running

QUOTES = "«»“”‘’\"' "  # what a name may stand in
MISSED = ("gap", "large")  # what the work must still settle: a row the review said no to, a change past its limit


def handles(tree: claims.Tree) -> dict:
    """A short handle for each claim its work owns, by (place, claim id): the fewest hex digits of its id, at least
    six, that no other claim's id begins with. In a frame of pieces only a piece has one, since its rows are declared
    and read with it, and none of a finished plan, as nothing of that is taken up again."""
    ids = {(place, claims.row_id(place, each)) for place, frame in tree.frames.items() for each in frame["claims"]}
    short = _shortest({cid for _, cid in ids})
    found = {(place, cid): short[cid] for place, cid in ids}
    owned = {
        (place, claims.row_id(place, each))
        for place, frame in tree.frames.items()
        for each in frame["claims"]
        if each["owner"] == "work" and each["narrows"] is None and claims.plan_of(each) not in tree.over
    }
    return {key: handle for key, handle in found.items() if key in owned}


def known_handles(tree: claims.Tree) -> list[str]:
    """Each handle a marker may name, in the order the frame has them."""
    short = handles(tree)
    keys = [(place, claims.row_id(place, each)) for place, frame in tree.frames.items() for each in frame["claims"]]
    return [short[key] for key in keys if key in short]


class Check(NamedTuple):
    """The check of one row of a step, as `amend` may change it: the step's row, the id and the words of the row it
    checks, how it is checked, and, where a command checks it, that command with its hold."""

    row: dict
    ident: str
    words: str
    how: str
    command: Optional[str] = None
    hold: Optional[dict] = None


def check_handles(tree: claims.Tree) -> dict:
    """A short handle for each check of a step's row, read in the work or a command, as `amend` takes it, never a path
    rule nor a contract. It is made as a step's handle is, from the check's own id: its place, words and plan, and for a
    command its step and that command too. So it is bound to that plan and that check alone, and to a command as it
    stands. The fewest hex digits, at least six, no other row's or check's id begins with."""
    root = tree.frames.get("") or {"claims": [], "holds": []}
    checks = {}
    for row in root["claims"]:
        for part in (row.get("ledger") or {}).get("parts") or []:
            how = (part.get("check") or {}).get("how")
            if how in ledger.READ:
                cid = claims.claim_id("", part["words"], claims.plan_of(row))
                checks[cid] = Check(row, part["id"], part["words"], how)
    steps_ = {(claims.plan_of(row), row["words"]): row for row in root["claims"] if row["narrows"] is None}
    for hold in root["holds"]:
        row = steps_.get((claims.plan_of(hold), hold.get("piece")))
        if row is not None and "command" in hold and "id" in (hold.get("ledger") or {}):
            cid = claims.digest("check", claims.plan_of(hold), hold["piece"], hold["words"], hold["command"])
            checks[cid] = Check(row, hold["ledger"]["id"], hold["words"], "command", hold["command"], hold)
    rows = {claims.row_id(place, each) for place, frame in tree.frames.items() for each in frame["claims"]}
    short = _shortest(rows | checks.keys())
    return {short[cid]: check for cid, check in checks.items()}


def _shortest(ids: set) -> dict:
    """Each id by its fewest hex digits, at least six, that no other id begins with: an id's longest prefix any other
    shares is one its neighbours in order share."""
    order, shared = sorted(ids), {}
    for left, right in zip(order, order[1:]):
        common = len(os.path.commonprefix([left, right]))
        shared[left], shared[right] = max(shared.get(left, 0), common), max(shared.get(right, 0), common)
    return {cid: cid[: max(6, shared.get(cid, 0) + 1)] for cid in order}


def start(project: Path, where: Path, tree: claims.Tree, ticks: set, commit: str) -> list:
    """Each of the person's claims its work owns that has no start yet starts at this commit of the chain, where the
    hooks first find it ticked; kept as the hooks' own write, with the steps whose place those took (`wider.given`).
    Gives the ids of the claims started, so the prompt that first finds a piece ticked tells its handle."""
    held = machine.starts(where)
    new = {
        claims.row_id(place, each): commit
        for place, frame in tree.frames.items()
        for each in frame["claims"]
        if each["owner"] == "work"
        and claims.row_id(place, each) not in held
        and approval.claim_is_persons(ticks, place, frame, each)
    }
    if not commit:  # with no history yet, they start at its first snapshot
        return []
    given = wider.given(project, where, tree, held, new)
    wrote = {**({machine.STARTS: {**held, **new}} if new else {}), **({machine.REPLACED: given} if given else {})}
    if wrote:
        watch.kept(where, tuple(wrote), lambda: [machine.keep_json(where / name, each) for name, each in wrote.items()])
    return sorted(new)


def untold(project: Path, where: Path, rows: list, session: str, commit: Optional[str]) -> list:
    """The ids of the claims this session was told no handle of, at its prompt that `commit` keeps: each first found
    ticked, by whichever session's prompt, since its own prompt before and its last start, which told what stood then.
    With neither kept, it was told of none."""
    snaps = work.chain(project, where).snaps
    at = {snap.commit: n for n, snap in enumerate(snaps)}
    told = [at[snap.commit] for snap in snaps if (snap.kind, snap.session) == ("prompt", session)]
    told = [n for n in told if snaps[n].commit != commit]
    begun = watch.started(where, session)
    if begun is not None:  # each prompt and turn's end kept by then, of any session
        told += [at[row["commit"]] for row in rows if row.get("commit") in at and not watch.after(row, begun)]
    return sorted(cid for cid, found in machine.starts(where).items() if at.get(found, -1) > max(told, default=-1))


def approved_since(where: Path, rows: list, session: str) -> bool:
    """Whether the person approved anything since this session's last prompt that kept the work, which told it the
    handles, and since its last start."""
    boundary = watch.request_boundary(where)
    if boundary is None or (watch.started(where, session) or 0) > boundary:
        return False
    heard = (row for row in rows if (row.get("event"), row.get("session")) == ("prompt", session) and row.get("commit"))
    return not any(watch.after(row, boundary) for row in heard)


def declared(rows: list, session: str, event: str = "carries") -> dict:
    """What this session declared its work in this turn carries, or with "done" the pieces it declared done: the
    claims named since its last turn's end, by (place, claim id), with their words. A declaration is the session's
    and the turn's: no other session's turn takes it."""
    last = machine.turn_start(rows, session)
    return {
        (row.get("place"), row.get("claim")): row.get("words")
        for row in rows[last + 1 :]
        if row.get("event") == event and row.get("session") == session
    }


def idles(held: work.Chain, carried: dict) -> list[tuple]:
    """The line of each step a turn carried and that took no work in it, by its place, for a place the turn left as it
    was: work set aside and landed again reads as before, and is that step's now."""
    said = sorted((key, each) for key, each in carried.items() if isinstance(each, str))
    return [(place, words.carries_idle(each)) for (place, cid), each in said if not piece.took(held, cid)]


def part_claims(row: dict, meanings: Optional[dict] = None) -> list[dict]:
    """The rows of a step its review answers for, each a claim of its own by the words the person reads. Its step's
    lines are its check's words and each meaning the person settled that it rests on, by `meanings`
    (`ledger.settled`), as every release made them: a reading an older one kept is known by their digest."""
    found = []
    for part in (row.get("ledger") or {}).get("parts") or []:
        check = part.get("check") or {}
        if check.get("how") not in ledger.READ:
            continue
        said = check["words"] if check["how"] == "seen" else part["words"]
        found.append(
            {
                "words": part["words"],
                "of": row["of"],
                "narrows": None,
                "owner": "work",
                "step": ledger.made_step(said, [said, *(meanings or {}).get(part.get("id"), [])]),
                "predicts": "fulfilled",
                "state": "open",
                "plan": claims.plan_of(row),
            }
        )
    return found


class Said(NamedTuple):
    """What stands for a row of a step at its address: rests, gap, large, unreviewed or skipped, and why, a no's own
    sentence; none of either where nothing was answered there."""

    outcome: Optional[str] = None
    why: Optional[str] = None


SKIPPED = Said("skipped", words.SCOPE_OFF)  # a row no review was asked about, as the person's lenses go alone
TO_COME = Said("unread", words.BLOCK_TO_RUN)  # one that passed on code another step changed or replaced since
WORST = (None, "unread", "gap", "large", "unreviewed", "skipped")


def worst(found: list) -> Said:
    """A step's answer from its rows': the first of WORST that any of them has; else it rests."""
    for outcome in WORST:
        for each in found:
            if each.outcome == outcome:
                return each
    return Said("rests")


def answered(
    where: Path,
    kept: list,
    place: str,
    claim: dict,
    parts: list,
    address: Optional[str],
    there: Optional[dict] = None,
    gone: Optional[dict] = None,
) -> dict:
    """What stands for each row of a step at its address, by the row's words: the pass an older release's check gave
    it there, among the readings `kept`, or what the step's review said, with what the plan's other steps showed of it
    where `there` gives how those stand (`wider.there`); nothing where no address is asked of, nor of a row skipped
    with Scope off where the person has ticked it since. `gone` gives the steps of a plan whose code later ones replaced
    (`wider.gone`): a pass that rests on one waits to be looked at once more, and with Scope off is skipped."""
    if address is None:
        return {part["words"]: Said() for part in parts}
    plan = claims.plan_of(claim)
    held, out = review.kept(where, plan, address), (gone or {}).get(plan, {})
    near = None if there is None else set(there.get(plan, {}).values()).difference(out)
    if address in out:
        passed = out[address].passed
    else:
        passed = {part["words"] for part in parts if _passed_before(kept, place, part, address)}
    found = {
        part["words"]: Said(*review.said(held, part["words"], near, address in out, part["words"] in passed))
        for part in parts
    }
    skipped = [row for row, each in found.items() if each == SKIPPED]
    waits = [row for row, each in found.items() if out and each == TO_COME]
    if not (skipped or waits):
        return found
    on = lens.SCOPE in lens.ticked(machine.lenses(where), plan)
    return {**found, **(dict.fromkeys(skipped, Said()) if on else dict.fromkeys(waits, SKIPPED))}


def _passed_before(kept: list, place: str, part: dict, address: str) -> bool:
    """Whether the newest reading an older release kept of this row, at this address and against this step, passed."""
    own, step = claims.row_id(place, part), claims.step_digest(part)
    here = [
        row["outcome"]
        for row in kept
        if row["claim"] == own
        and row["sides"] == {"piece": address}
        and (row["step"], row["predicts"]) == (step, part["predicts"])
    ]
    return here[-1:] == ["rests"]


def _passes(where: Path, tree: claims.Tree, kept: list, pieced: dict):
    """The rows of a step that passed at an address by its own change, as its review there or an older release's check
    answered, as a function of (its place and claim id, that address)."""
    meanings = ledger.settled(tree.frames[""])

    def passed(key: tuple, address: str) -> frozenset:
        record = review.kept(where, _plan(pieced[key]), address)
        parts = [part for claim in pieced[key]["rows"] for part in part_claims(claim, meanings)]
        return frozenset(
            part["words"]
            for part in parts
            if review.said(record, part["words"], passed=_passed_before(kept, key[0], part, address))[0] == "rests"
        )

    return passed


def closed_alone(tree: claims.Tree, ticks: frozenset) -> dict:
    """Where no snapshot is made, as with the check off and nothing kept: each row of a piece with no command whose
    every part the person closed, as `pieces_now` gives it, which stands closed by them however the work stands."""
    found = {}
    for (place, _), each in piece.of(tree).items():
        if each["holds"]:  # a command still holds it: its standing needs the work
            continue
        for claim in each["rows"]:
            rows_of = [part["words"] for part in (claim.get("ledger") or {}).get("parts") or []]
            shut = tuple(said for said in rows_of if claims.part_tick(place, claim, said) in ticks)
            if rows_of and len(shut) == len(rows_of):
                found[(place, claims.row_id(place, claim))] = recoil.Piece(False, False, True, False, None, closed=shut)
    return found


def pieces_now(
    project: Path,
    where: Path,
    tree: claims.Tree,
    now: str,
    kept: list,
    failing: set,
    on: bool = True,
    across: set = frozenset(),
    ticks: frozenset = frozenset(),
) -> dict:
    """By (place, row claim id), how each row of each step stands now, for recoil: its last done in the chain, its
    address now at the snapshot `now` against that done's, its commands held there, `failing` naming the steps a
    command of which did not hold at its last run, and with the check `on` what was answered for its rows at that
    address, `kept` the readings an older release left. A step done and not moved whose own work is documents alone is
    told so, and one of a finished plan stands as it did when that finished."""
    found, pieced = {}, piece.of(tree)
    if not pieced:
        return found
    held = work.chain(project, where)
    passed, meanings = piece.kept(held), ledger.settled(tree.frames[""])
    stood = piece.stands(project, where, held, now, piece.unfinished(tree))
    over = {key: tree.over[plan] for key, each in pieced.items() for plan in [_plan(each)] if plan in tree.over}
    for key, then in over.items():  # as its last done left it, whatever its lines are now
        at = then["steps"].get(key[1])
        stood[key] = [], at, None if at is None else (0, at)
    there = wider.there(tree, pieced, stood, ticks)
    with watch.event():  # the watch read once for every record
        there, _ = wider.handed(project, where, tree, held, now, pieced, there)
        passes = _passes(where, tree, kept, pieced)
        there, gone = wider.gone(project, where, tree, held, now, pieced, there, passes) if on else (there, {})
        for (place, cid), each in sorted(pieced.items()):
            prints, address, done = stood[(place, cid)]
            then = over.get((place, cid))
            stays = done is not None and done[1] == address
            documents = (
                stays and piece.documents(project, where, held, cid, each, prints)
                if then is None
                else (then["rows"].get(cid) == "documents")
            )
            shut = tuple(review.unread(project, where, held, cid, now)) if stays and on and then is None else ()
            wanted = [piece.checked_at(place, hold, address) for hold in each["holds"]]
            passed |= set(wanted) if then is not None else set()  # each held as it finished
            for claim in each["rows"]:
                every = part_claims(claim, meanings)
                rows_of = [part["words"] for part in (claim.get("ledger") or {}).get("parts") or []]
                # each row the person closed, one that needs opening too, as none of those is asked about
                closed = tuple(said for said in rows_of if claims.part_tick(place, claim, said) in ticks)
                parts = [part for part in every if part["words"] not in closed]
                said = answered(where, kept, place, claim, parts, address if on else None, there, gone)
                said = _none_passes(said) if shut else said
                whole = worst(list(said.values()))
                found[(place, claims.row_id(place, claim))] = recoil.Piece(
                    done is not None,
                    done is not None and done[1] != address,
                    all(at in passed for at in wanted),
                    (place, cid) in failing,
                    whole._asdict() if every and whole.outcome is not None else None,  # all closed: it rests
                    tuple((row, *stands) for row, stands in said.items()),
                    tuple((hold["words"], at in passed) for hold, at in zip(each["holds"], wanted)),
                    (place, cid) in across,
                    closed,
                    documents,
                    shut,
                    address,
                )
    return found


def _plan(each: dict) -> str:
    return claims.plan_of(each["rows"][0])


def passed_at(project: Path, where: Path, tree: claims.Tree, held: work.Chain, ticks: frozenset):
    """Whether a piece had passed at the address a done of it kept, as a function of (its place, the piece, that
    address): every command held there, and each row a review answers for, less those the person closed, was answered
    yes there, whatever the switch says now, by the plan's other steps as each was last done too; never one with a step
    and no row of it a review could answer for. What an older release kept is read once, where one is first asked of."""
    read: dict = {}

    def passed(place: str, each: dict, address: str) -> bool:
        if not read:
            plans = {plan for frame in tree.frames.values() for plan in claims.plans(frame)}
            read.update(kept=machine.readings(where, plans), meanings=ledger.settled(tree.frames[""]), there={})
            for (_, cid), one in piece.of(tree).items():
                done = piece.last_done(held, cid)
                read["there"].setdefault(claims.plan_of(one["rows"][0]), {}).update({cid: done[1]} if done else {})
            now = held.snaps[-1].tree
            read["there"], _ = wider.handed(project, where, tree, held, now, piece.of(tree), read["there"])
        if any(piece.checked_at(place, hold, address) not in piece.kept(held) for hold in each["holds"]):
            return False
        if any(claim["step"] is not None and not part_claims(claim) for claim in each["rows"]):
            return False
        asked = [(claim, _parts(ticks, place, claim, read["meanings"])) for claim in each["rows"]]
        said = [answered(where, read["kept"], place, claim, parts, address, read["there"]) for claim, parts in asked]
        return all(one.outcome == "rests" for rows in said for one in rows.values())

    return passed


def _none_passes(said: dict) -> dict:
    """What stands for each row of a step while nobody can read a file of its own: a no as it was, and no pass."""
    return {row: each if each.outcome in MISSED else Said("unread", words.SHUT_WHY) for row, each in said.items()}


def owed_of(rows: list) -> set:
    """The claims the last turn's end, of any session, could not read and so owes, as its row keeps them; and those a
    turn's end was about to read as its process died with its session, before its own row was written, until a turn
    's end that took them, or its own session's, ends."""
    found = set()
    for row in reversed(rows):
        if row.get("event") == "turn":
            found = _keys(row.get("owed"))
            break
    for _, owed in cut(rows):
        found |= owed
    return found


def owed_to(rows: list, session: str) -> set:
    """What `owed_of` gives that is this session's own: what the last turn's end owes where it was this session's,
    and what a turn's end of this session was about to read as its process died."""
    last = next((row for row in reversed(rows) if row.get("event") == "turn"), {})
    found = _keys(last.get("owed")) if last.get("session") == session else set()
    for cut_session, owed in cut(rows):
        if cut_session == session:
            found |= owed
    return found


class ToRun:
    """The rows of each piece declared done whose turn's end has not judged it yet, by (place, claim id), worked out
    where one is first asked for: its turn still runs, or its turn's end still runs its commands or reviews it. None of
    a session that ended with its turn unfinished, unless that turn's end is still owed, and none this very process is
    about to review, as its own turn's end tells what became of it. And each a command of which gave way to the person
    (`piece.to_come`), as `gave_way` gives them."""

    def __init__(self, where: Path, tree: claims.Tree, rows, gave_way=set):
        self.where, self.tree, self.rows, self.found = where, tree, rows, None  # `rows()`: the log's, read once
        self.gave_way = gave_way

    def __contains__(self, key: tuple) -> bool:
        if self.found is None:
            at_work = watch.still_open(self.where) | set(machine.left_behind(self.where, machine.BEHIND, ""))
            self.found = to_run(self.rows(), self.tree, at_work) | self.gave_way()
        return key in self.found


def to_run(rows: list, tree: claims.Tree, at_work: set) -> set:
    """What `ToRun` holds, by the log's `rows` and the sessions `at_work`."""
    done, pieces = {}, piece.of(tree)
    for session in {row.get("session") for row in rows if row.get("event") == "done"} & at_work:
        for row in rows[machine.turn_start(rows, session) + 1 :]:  # the last marker that names a piece decides
            if row.get("session") == session and row.get("event") in ("carries", "done"):
                done[(row.get("place"), row.get("claim"))] = row["event"] == "done"
    found = {
        (key[0], claims.row_id(key[0], each))
        for key, named in done.items()
        if named and key in pieces
        for each in pieces[key]["rows"]
    }
    for n, row in enumerate(rows):  # a turn's end that reviews them now
        if row.get("event") == "ended" and row.get("owed") and _runs_on(rows, n):
            found |= _keys(row["owed"])
    return found


def _over(rows: list, n: int) -> bool:
    """Whether the turn's end that began at the row `n` has told what it found, or one of its session that began later
    has, which took what it left. One that began before it told its own alone, however late."""
    session, commit = rows[n].get("session"), rows[n].get("commit")
    for row in rows[n + 1 :]:
        if (row.get("event"), row.get("session")) != ("turn", session):
            continue
        its = row.get("ended")  # where that one began, and True as an earlier release logged it
        if its == commit or not isinstance(its, str):
            return True
        if not any(each.get("event") == "ended" and each.get("commit") == its for each in rows[:n]):
            return True
    return False


def died(rows: list) -> list:
    """The row of each turn's end whose process died after its turn was saved and before it told what it found."""
    found = []
    for n, row in enumerate(rows):
        pid = row.get("pid")
        if row.get("event") == "ended" and type(pid) is int and pid > 0 and not lives(row) and not _over(rows, n):
            found.append(row)
    return found


def checks_before(rows: list, session: str) -> list:
    """The row of each check of the session's turns before the one this process checks, whose process is known by when
    it began, so one whose number was given to another holds up nothing."""
    found = [row for row in rows if (row.get("event"), row.get("session")) == ("ended", session)]
    mine = next((n for n, row in enumerate(found) if row.get("pid") == os.getpid() and lives(row)), len(found))
    return [row for row in found[:mine] if row.get("began")]


def lives(row: dict) -> bool:
    """Whether the process a turn's end's row names lives still, and is no other its number was given to since."""
    return host.alive(row["pid"]) and row.get("began") in (None, host.began(row["pid"]))


def _runs_on(rows: list, n: int) -> bool:
    """Whether another process still works on the turn's end that began at the row `n`."""
    pid = rows[n].get("pid")
    return type(pid) is int and pid > 0 and pid != os.getpid() and lives(rows[n]) and not _over(rows, n)


def reviewing(rows: list, session: str, commit: Optional[str] = None) -> bool:
    """Whether another check of the session still runs, its turn saved and what it found not told: one of a turn before
    the one saved at `commit`, or, with none given, any."""
    mine = next((n for n, row in enumerate(rows) if row.get("event") == "ended" and row.get("commit") == commit), None)
    return any(
        row.get("event") == "ended" and row.get("session") == session and _runs_on(rows, n)
        for n, row in enumerate(rows[:mine])
    )


def cut(rows: list) -> list[tuple]:
    """Each turn's end about to read whose process died before its own row was written, as (its session, the rows
    it was about to read): none a later turn's end of that session ended, or a later one named as taken."""
    found = []
    for row in (row for row in died(rows) if row.get("owed")):
        session, later = row.get("session"), rows[rows.index(row) + 1 :]
        if not any(each.get("event") == "ended" and session in (each.get("took") or ()) for each in later):
            found.append((session, _keys(row.get("owed"))))
    return found


def _keys(held) -> set:
    """The (place, claim id) pairs a row keeps, any other value left out."""
    if not isinstance(held, list):
        return set()
    return {
        (each[0], each[1])
        for each in held
        if isinstance(each, list) and len(each) == 2 and all(isinstance(part, str) for part in each)
    }


def persons(tree: claims.Tree, ticks: set, asked: set) -> list:
    """Each claim asked that a turn's end reads: the person's own, open, owned by its work, at a place there now."""
    found = []
    for place, cid in sorted(asked):
        frame = tree.frames.get(place)
        claim = next((each for each in frame["claims"] if claims.row_id(place, each) == cid), None) if frame else None
        if (
            claim is not None
            and claim["owner"] == "work"
            and claim["state"] == "open"
            and approval.claim_is_persons(ticks, place, frame, claim)
        ):
            found.append((place, cid, claim))
    return found


def turn(
    project: Path,
    where: Path,
    tree: claims.Tree,
    ticks: set,
    held: work.Chain,
    event: dict,
    session: str,
    deadline: float,
    rows: list,
    judge: dict,
    papers: dict,
) -> tuple[list, dict, dict]:
    """The reviews at a turn's end, under a lock of their own, so two turn ends at once review a step once: the second
    finds what the first kept. Gives the lines for the session; by (place, claim id) each row not read, with its line
    and why; and what the person's block is made of: each step's row as (words, outcome, why) under `rows`, its own rows
    the same by its words under `parts`, what each review took under `shares`, under `by` who gave them, where the
    person is told, what each lens asked now said under `lenses`, and under `back` the files held back from what was
    reviewed. A step whose review could not be asked at the last
    turn's end is owed, and reviewed now where it is still as it was done; one this turn's end cannot ask either, as
    when another holds the lock, stays owed with why. `papers` are the steps done whose work is documents alone, which
    no row is asked about: only the lenses read them, where the person ticked that."""
    owed = owed_of(rows) | given_again(where, tree)
    try:
        with machine.waited(where, machine.READING_LOCK, deadline - review.SPARE_SECONDS, running.waiting):
            running.resumed()  # what the run does, as it began, where it waited for the lock
            with watch.event():
                return _turn(project, where, tree, ticks, held, event, session, deadline, rows, owed, judge, papers)
    except machine.Locked:
        asked = set(owed) | {(place, claims.row_id(place, each)) for place, each, *_ in _to_judge(tree, ticks, judge)}
        return none_read(tree, ticks, asked, words.READING_LOCKED)


def due(project: Path, where: Path, tree: claims.Tree, held: work.Chain, owed: set, judge: dict) -> dict:
    """The steps a turn's end reviews, by (place, claim id) with their addresses: each done in the turn whose commands
    held, and each owed one still as it was done; none of documents alone, as no model reads a document."""
    return piece.to_read(project, where, tree, held, {**piece.owed(project, where, tree, held, owed), **judge})


def _turn(
    project: Path,
    where: Path,
    tree: claims.Tree,
    ticks: set,
    held: work.Chain,
    event: dict,
    session: str,
    deadline: float,
    rows: list,
    owed: set,
    judge: dict,
    papers: dict,
) -> tuple[list, dict, dict]:
    began = held.index(held.snaps[-1].began) if held.snaps else None
    in_turn = {place for place in tree.frames if began is not None and work.changes(project, where, held, began, place)}
    steps: dict = {}
    ready = due(project, where, tree, held, owed, judge)
    if owed:  # one more attempt the person gave at a step of documents alone, which no row is asked about
        still = piece.owed(project, where, tree, held, owed)
        papers = {**papers, **{key: at for key, at in still.items() if key not in ready}}
    alone = _open(tree, ticks, {key: at for key, at in papers.items() if _papered(where, piece.of(tree)[key])})
    looks = [*_to_look(where, tree, ticks, ready), *_unread(where, alone)]
    for place, claim, address, cid in [*_to_judge(tree, ticks, ready), *looks]:
        steps.setdefault((place, cid, address), []).append(claim)
    lines, unread, block, parted, shares, looked, back = [], {}, [], {}, {}, [], set()
    pieced, now, judged = piece.of(tree), held.snaps[-1].tree if held.snaps else "", {}
    stood = piece.stands(project, where, held, now, pieced)
    there, _ = wider.handed(project, where, tree, held, now, pieced, wider.there(tree, pieced, stood, frozenset(ticks)))
    until = deadline - review.SPARE_SECONDS
    for n, ((place, cid, address), mine) in enumerate(steps.items(), 1):
        running.doing(words.now_review(n, len(steps)))
        ask = _looks_alone if (place, cid) in papers else _reviewed
        judged[(place, cid, address)] = ask(
            project, where, tree, ticks, held, place, cid, address, mine, event, until, there
        )
    more, spent = _widened(project, where, tree, ticks, held, pieced, stood, there, event, until)
    by = [who for _, who in spent.values() if who]
    for key, said in more.items():  # what the plan's other steps show of a row its own step's change does not
        steps.setdefault(key, [claim for _, claim, _, _ in _open(tree, ticks, {key[:2]: key[2]})])
        judged[key] = (said, *judged[key][1:]) if key in judged else (said, (0, 0), None, [], [])
    for (place, cid, address), mine in steps.items():
        step, only = pieced[(place, cid)]["words"], (place, cid) in papers
        said, took, who, seen, out = _once_a_step(
            project, where, tree, ticks, held, place, cid, address, mine, event, until, judged[(place, cid, address)]
        )
        looked += [(step, *each) for each in seen]
        back |= set(out)
        shares[step] = tuple(map(sum, zip(took, spent.get(step, ((0, 0), None))[0])))
        by += [who] if who and who not in by else []
        for claim in () if only else mine:
            if not part_claims(claim):  # each row of it needs opening first: nothing of it was asked about, nor passed
                continue
            parts = [(row, *stands) for row, stands in said[claim["words"]].items()]
            whole = worst([Said(*each[1:]) for each in parts]) if parts else Said("rests")  # each row closed: it rests
            no = whole.outcome == "gap"  # the sentence is its row's, told once, there
            line = words.read_line(claim["words"], whole.outcome, recoil.PLANNED, None if no else whole.why)
            lines += [line, *(words.read_line(w, got, "fulfilled", why) for w, got, why in parts if got == "gap")]
            block.append((claim["words"], *whole))
            parted[claim["words"]] = parts
            if whole.outcome == "unread":  # it could not be asked: owed, reviewed at the next turn's end
                unread[(place, claims.row_id(place, claim))] = (line, whole.why)
    idle = [
        each for place, each in idles(held, declared(rows, session)) if place in tree.frames and place not in in_turn
    ]
    shares = [(step, *took) for step, took in shares.items() if took[0]]
    told = {"rows": block, "parts": parted, "shares": shares, "by": by, "lenses": looked, "back": sorted(back)}
    return [*lines, *idle], unread, told


def _widened(project, where, tree, ticks, held, pieced, stood, there, event, deadline) -> tuple[dict, dict]:
    """What the finished steps of a plan show of the rows that others of it lack, each looked for beside the changes of
    them all in one call for the plan (`wider.ask`): by (place, claim id, address) each step asked about, with what
    stands for its rows since; and by the words of the first step each call was about, what it took and who answered,
    where the person is told."""
    looks, found, spent = {}, {}, {}
    now = held.snaps[-1].tree if held.snaps else ""
    there, before = wider.handed(project, where, tree, held, now, pieced, there)  # as the reviews made now left it
    kept = machine.readings(where, {_plan(each) for each in pieced.values()})
    there, gone = wider.gone(project, where, tree, held, now, pieced, there, _passes(where, tree, kept, pieced))
    for look in _lacking(project, where, tree, ticks, held, pieced, stood, there, before, gone):
        looks.setdefault(look.plan, []).append(look)
    for n, (plan, mine) in enumerate(looks.items(), 1):
        running.doing(words.now_review(n, len(looks)))
        named = machine.arranged(where)[0][router.ROLE]  # read as each review is asked
        asked = [left for look in mine if (left := wider.repeated(where, held, look)).rows]
        if asked:
            took, record = wider.ask(project, where, held, asked, review.reviewer(event), deadline, named)
            spent[asked[0].words] = took, words.reviewed_by(record, named)
        now_asked = {(look.cid, row) for look in asked for row in look.rows}
        for look in mine:
            said = _stands(where, tree, ticks, (look.place, look.cid), look.address, there, gone)
            found[(look.place, look.cid, look.address)] = said
            given = {row: each.outcome for rows in said.values() for row, each in rows.items()}
            tells = ("rests",) if look.last is None else ("rests", "gap")  # a no of any other look is its own review's
            given = {row: got for row, got in given.items() if got in tells and (look.cid, row) in now_asked}
            if given:
                history.remember(where, plan, given, review.digest(where, review.Step(plan, "", look.address, ())))
    return found, spent


def _stands(
    where: Path,
    tree: claims.Tree,
    ticks: set,
    key: tuple,
    address: str,
    there: Optional[dict],
    gone: Optional[dict] = None,
) -> dict:
    """What stands for the open rows of a step at its address, as `answered` gives it, by each of its claims' words."""
    plans = {plan for frame in tree.frames.values() for plan in claims.plans(frame)}
    kept, meanings = machine.readings(where, plans), ledger.settled(tree.frames[""])
    return {
        claim["words"]: answered(
            where, kept, key[0], claim, _parts(ticks, key[0], claim, meanings), address, there, gone
        )
        for _, claim, _, _ in _open(tree, ticks, {key: address})
        if claim["step"] is not None
    }


def _lacking(project, where, tree, ticks, held, pieced, stood, there, before, gone) -> list:
    """Each step done, its commands held, with rows its own change does not show, as a `wider.Look`: where another step
    of its plan was done since they were last looked for, or where one they passed by changed and no step of the plan is
    left to come; none of a finished plan. `before` gives by its id the steps whose place each took (`wider.handed`).
    With them is each whose rows passed on code that later steps replaced (`gone`, as `wider.gone` gives it), once
    nothing else of its plan is left to do."""
    found, commands, ticked, now = (
        [],
        piece.kept(held),
        machine.lenses(where),
        held.snaps[-1].tree if held.snaps else "",
    )

    def ran(key: tuple, address: str) -> bool:
        return all(piece.checked_at(key[0], hold, address) in commands for hold in pieced[key]["holds"])

    def rows_of(key: tuple, address: str) -> dict:
        shown = _stands(where, tree, ticks, key, address, there, gone)
        return {row: at for rows in shown.values() for row, at in rows.items()}

    def left(plan: str) -> bool:
        """Whether something else keeps the plan open: a command that did not hold, or a row neither answered yes nor
        settled that is not asked about now."""
        asked = {(look.cid, row) for look in found for row in look.rows}
        for key, each in pieced.items():
            if _plan(each) != plan or piece.closed(tree, key[0], each):
                continue
            address = there[plan][key[1]]
            if not ran(key, address):
                return True
            open_ = [
                row for row, at in rows_of(key, address).items() if at.outcome not in ("rests", *recoil.UNANSWERED)
            ]
            if set((key[1], row) for row in open_) - asked and not piece.documents(project, where, held, key[1], each):
                return True
        return False

    for key, each in pieced.items():
        plan, address = _plan(each), stood[key][1]
        near, out = there.get(plan, {}), gone.get(plan, {})
        record = review.kept(where, plan, address) if near.get(key[1]) == address else None
        record = wider.unkept(each["words"], address) if record is None and address in out else record
        if plan in tree.over or record is None or not ran(key, address) or lens.SCOPE not in lens.ticked(ticked, plan):
            continue
        if piece.closed(tree, key[0], each) or review.unread(project, where, held, key[1], now):
            continue
        said = rows_of(key, address)
        lack = tuple(row for row, at in said.items() if wider.lacks(record, *at))
        mine = [one for one, that in pieced.items() if _plan(that) == plan and one != key]
        others = {one[1]: near[one[1]] for one in mine if one[1] in near and ran(one, near[one[1]])}
        others.update(before.get(key[1], {}))
        last = wider.last(record, address, lack, out)
        if not (last or frozenset()) <= near.keys():  # a step of another plan stands in its place, still worked on
            continue
        others.update({cid: near[cid] for cid in last or ()})
        lost = any(said[row].outcome == "unread" for row in lack) and all(one[1] in near for one in mine)
        if lack and (lost or set(others.values()) - wider.looked(record)):
            handed = frozenset(before.get(key[1], ()))
            over = sorted(that["words"] for (_, cid), that in pieced.items() if cid in (last or ()))
            gone_too = last is not None and address in out
            found.append(
                wider.Look(*key, each["words"], plan, address, lack, others, record, handed, last, over, gone_too)
            )
    return [look for look in found if look.last is None or not left(look.plan)]


def _once_a_step(
    project: Path, where: Path, tree, ticks: set, held: work.Chain, place, cid, address, mine, event, deadline, judged
):
    """One finished step as its review and the plan's other steps left it, `judged` as `_reviewed` gives it, and then,
    where all its rows passed, each lens's own reviewer that is asked once a step and has not been at this one. A step
    its commands alone show has no row to wait for, nor has one with Scope off, nor one of documents alone, of which no
    row is asked about. One that waits is told so with why, and one that saw another version of the step is told so
    too."""
    said, took, by, seen, back = judged
    stands = [each.outcome for rows_ in said.values() for each in rows_.values()]
    looks = _lenses(where, mine[0], address, cid)
    seen = [*seen, *_seen_once(looks.had, address)]
    if not _passed(stands):
        return said, took, by, [*seen, *_waits(looks.once, words.ONCE["rows"])], back
    for own, names in looks.once:
        if review.unread(project, where, held, cid, held.snaps[-1].tree):
            seen = [*seen, *((name, {"why": words.SHUT_WHY}) for name in names)]
            continue
        step = _step(tree, ticks, place, cid, address, mine, names, looks.documents)
        more, spent, out = review.at_once(project, where, held, cid, step, own, review.reviewer(event), deadline)
        if not any(said.get("why") in review.LATER for _, said in more):  # else it is still to be tried
            once.tried(where, looks.plan, cid, _who(own), names)
        seen, took, back = [*seen, *more], (took[0] + spent[0], took[1] + spent[1]), [*back, *out]
    return said, took, by, seen, back


def _passed(stands: list) -> bool:
    """Whether the rows of a step stand so that a reviewer asked once may see it: each answered yes, or none asked about
    with Scope off."""
    return all(outcome in ("rests", "skipped") for outcome in stands)


def _waits(groups, why: str) -> list[tuple]:
    """Each lens asked once a step that has not been yet, with why, as `_looked` gives a lens."""
    return [(name, {"waits": why, "by": _by(own.who)}) for own, names in groups for name in names]


def _seen_once(had: tuple, address: str) -> list[tuple]:
    """What is told, as `_looked` gives it, of each lens whose reviewer had its one attempt at a step that is judged now
    at this address: that it saw an earlier version only, with what it found where no turn's end has told that yet, or
    that it gave no answer. Nothing of one already told of this very version."""
    found: list = []
    for attempt, names, _ in had:
        moved, new = attempt["address"] != address, not attempt.get("told")
        by = {"by": {name: attempt.get(name) for name in ("model", "effort")}}
        mark = {**by, **({"attempt": attempt["id"]} if new else {}), **({"saw": words.ONCE["saw"]} if moved else {})}
        for name in names if moved or new else ():
            said = once.said(attempt, name)
            if not new and "unasked" not in said:  # its answer was told: which version it saw is all that is left
                said = {"why": words.ONCE["lost"]} if "why" in said else {}
            found.append((name, {**said, **mark}))
    return found


def _by(who: Optional[router.Named]) -> dict:
    return {"model": who and who.model, "effort": who and who.effort}


def waiting(where: Path, tree: claims.Tree, addresses: dict) -> list[tuple]:
    """Each lens asked once a step that waits, as `_looked` gives it, under the words of its step: those declared done,
    by (place, claim id) with their address, whose commands did not all hold, so nothing of them was reviewed."""
    pieced = piece.of(tree)
    return [
        (pieced[key]["words"], *each)
        for key, address in sorted(addresses.items())
        for each in _waits(_lenses(where, pieced[key]["rows"][0], address, key[1]).once, words.ONCE["commands"])
    ]


def _parts(ticks: set, place: str, claim: dict, meanings: dict) -> list[dict]:
    """The rows of a step a review is asked about, as `part_claims` gives them, but each the person closed."""
    return [p for p in part_claims(claim, meanings) if claims.part_tick(place, claim, p["words"]) not in ticks]


def _step(tree, ticks: set, place: str, cid: str, address: str, mine: list, names: tuple, papers: bool) -> review.Step:
    """A step as lenses alone are asked about it: what it was meant to do is each of its rows, or for one its commands
    alone show what those say."""
    found, meanings = piece.of(tree)[(place, cid)], ledger.settled(tree.frames[""])
    every = tuple(part["words"] for claim in mine for part in _parts(ticks, place, claim, meanings))
    shown = every or tuple(hold["words"] for hold in found["holds"])
    called = {key[1]: each["words"] for key, each in piece.of(tree).items() if key[0] == place}
    plan = claims.plan_of(found["rows"][0])
    return review.Step(plan, found["words"], address, (), called, names, False, shown, (), papers, _open_plans(tree))


def _open_plans(tree: claims.Tree) -> tuple:
    """The plans of the frame now, whose calls written down are never let go."""
    return tuple({plan for each in tree.frames.values() for plan in claims.plans(each)})


def _looks_alone(project, where, tree, ticks, held, place, cid, address, mine, event, deadline, _there) -> tuple:
    """A step of documents alone, as `_reviewed` gives one, read by the lenses ticked and by nothing else: no row of it
    is asked about, so nothing is said of any."""
    looks, (who, asked) = _lenses(where, mine[0], address, cid), machine.arranged(where)
    if not looks.unanswered:
        return {}, (0, 0), None, [], []
    apart = lens.apart(looks.unanswered, who, asked)
    beside = tuple(name for name in looks.unanswered if not any(name in names for _, names in apart))
    step = _step(tree, ticks, place, cid, address, mine, beside, True)._replace(apart=apart)
    named = who[router.ROLE]
    record, why, took = review.step(project, where, held, cid, step, review.reviewer(event), deadline, named)
    by = words.reviewed_by(record, named) if beside else None
    return {}, took, by, _looked(record, why, looks.unanswered), review.held_back(record)


def _reviewed(
    project: Path,
    where: Path,
    tree: claims.Tree,
    ticks: set,
    held: work.Chain,
    place: str,
    cid: str,
    address: str,
    mine: list,
    event: dict,
    deadline: float,
    there: dict,
) -> tuple[dict, tuple, Optional[str], list, list]:
    """One finished step judged by its own change: by each of its claims' words, what stands for each row of it at the
    step's address, by the plan's other steps too, as `there` has them; what asking took, as (model calls, tokens); who
    answered, where the person is told (words.reviewed_by); what each lens asked said (`_looked`); and the files held
    back from what was reviewed now (`review.held_back`). Only the rows with no yes or no there are asked about, all in
    one review, and none where none lacks one, nor where the step's change was past what a review reads: as it stands it
    would be again. The lenses the person ticked for its plan go with the rows, each with no answer there yet; with
    Scope off, or for a step its commands alone show, they go alone, and no row is asked about. So does one that was
    asked there and gave no answer, where every row has one. A lens with a reviewer of its own goes to that one, beside
    whatever is asked."""
    said = _stands(where, tree, ticks, (place, cid), address, there)
    own = _stands(where, tree, ticks, (place, cid), address, None)  # by its own change: what decides if it is asked now
    plan, ticked, looks, missed, *_, papers = _lenses(where, mine[0], address, cid)
    scope = ticked and mine[0]["step"] is not None
    if review.unread(project, where, held, cid, held.snaps[-1].tree):
        shut = [(name, {"why": words.SHUT_WHY}) for name in looks]
        return {key: _none_passes(rows_) for key, rows_ in said.items()}, (0, 0), None, shut, []
    stands = [(row, each.outcome) for rows_ in own.values() for row, each in rows_.items()]
    wanted = [row for row, outcome in stands if outcome not in ("rests", *MISSED)]
    if scope and not wanted:  # every row is answered: only a lens that was asked and gave no answer is asked again
        scope, looks = False, missed if all(outcome != "large" for _, outcome in stands) else ()
    # with Scope off its rows are kept as skipped, though a reviewer asked once is all that is left to ask
    off = (
        not ticked
        and mine[0]["step"] is not None
        and any(outcome != "skipped" for outcome in map(dict(stands).get, wanted))
    )
    if not (scope or looks or off):
        return said, (0, 0), None, [], []
    names = {key[1]: each["words"] for key, each in piece.of(tree).items() if key[0] == place}
    every = [row for rows_ in said.values() for row in rows_]
    shown = tuple(every or (hold["words"] for hold in piece.of(tree)[(place, cid)]["holds"]))
    who, asked = machine.arranged(where)  # read as each review is asked: what they choose counts from the next
    named, apart = who[router.ROLE], lens.apart(looks, who, asked)
    beside = tuple(name for name in looks if not any(name in names_ for _, names_ in apart))
    rows = tuple(wanted if scope else every)
    step = review.Step(plan, names[cid], address, rows, names, beside, scope, shown, apart, papers, _open_plans(tree))
    record, why, took = review.step(project, where, held, cid, step, review.reviewer(event), deadline, named)
    near = there.get(plan, {}).values()
    found = {row: Said(*review.said(record, row, near)) if record else Said("unread", why) for row in wanted}
    given = {row: each.outcome for row, each in found.items() if each.outcome in ("rests", "gap")}
    if given:
        history.remember(where, step.plan, given, review.digest(where, step))
    said = {key: {row: found.get(row, each) for row, each in rows_.items()} for key, rows_ in said.items()}
    by = words.reviewed_by(record, named) if scope or beside else None  # with each lens apart, theirs was asked nothing
    return said, took, by, _looked(record, why, looks), review.held_back(record)


def _looked(record: Optional[dict], why: Optional[str], names: tuple) -> list[tuple]:
    """What each lens asked now came to, as (its name, its answer as the record keeps it): why it has none, where the
    review could not be asked."""
    kept = dict(review.lenses(record or {}))
    return [(name, kept.get(name, {"why": why or (record or {}).get("why")})) for name in names]


def _papered(where: Path, step: dict) -> bool:
    """Whether the person ticked that the lenses read documents too, for the plan of a step."""
    return lens.documents(machine.lenses(where), claims.plan_of(step["rows"][0]))


def unlooked(where: Path, tree: claims.Tree, keys) -> list[tuple]:
    """What each lens ticked says of each step done whose work is documents alone, where none is sent any, as `_looked`
    gives it, under the step's words."""
    found, ticks = piece.of(tree), machine.lenses(where)
    return [
        (found[key]["words"], each["id"], {"why": words.REVIEW_NO_CODE})
        for key in sorted(keys)
        if not _papered(where, found[key])
        for each in lens.asked(lens.ticked(ticks, claims.plan_of(found[key]["rows"][0])))
    ]


class Looks(NamedTuple):
    """What the person ticked for a row's plan: the plan, whether Scope is on, the other lenses with no answer kept at
    the step's address, those of them that were asked there and gave none, and of the reviewers asked once a step, each
    that has not been at this one, whatever address it stands at, as (lens.Own, the lenses), and each that has, as (its
    attempt, the lenses); and whether they read what a step changed in documents too."""

    plan: str
    scope: bool
    unanswered: tuple
    missed: tuple
    once: tuple
    had: tuple
    documents: bool


def _lenses(where: Path, claim: dict, address: str, cid: str) -> Looks:
    """What the person ticked for a row's plan, read as each review is asked."""
    plan = claims.plan_of(claim)
    ticks = machine.lenses(where)
    ticked, papers = lens.ticked(ticks, plan), lens.documents(ticks, plan)
    groups = [each for each in lens.apart(ticked, *machine.arranged(where)) if each[0].terms.once]
    ever = tuple(name for name in ticked if not any(name in names for _, names in groups))
    held = (review.kept(where, plan, address) or {}).get("lenses", {})
    left = lens.unanswered(held, ever, papers)
    missed = tuple(name for name in left if name in held)
    return Looks(plan, lens.SCOPE in ticked, left, missed, *_attempts(where, plan, cid, groups), papers)


def _attempts(where: Path, plan: str, cid: str, groups: list) -> tuple[tuple, tuple]:
    """The lenses asked once a step that nobody looked for at this one, by the reviewer asked, and those that had their
    look, by the attempt it was, each with who would be asked again; every one of the first where the record of that
    cannot be trusted, so the call that is then not made says why."""
    try:
        held = once.kept(where) if groups else []
    except once.Unsure:
        held = []
    left, had = [], {}
    for own, names in groups:
        looked = {name: once.spent(held, plan, cid, _who(own), name) for name in names}
        left += [(own, mine)] if (mine := tuple(name for name in names if looked[name] is None)) else []
        for name, attempt in looked.items():
            if attempt is not None:
                had.setdefault((attempt["id"], own), (attempt, [], own))[1].append(name)
    return tuple(left), tuple((attempt, tuple(names), own) for attempt, names, own in had.values())


def look_left(where: Path, plan: str, cid: str) -> bool:
    """Whether a reviewer the person has asked once a step, of any lens, has a look at this one still to come."""
    own = lens.apart(lens.OFFERED, *machine.arranged(where))
    return bool(_attempts(where, plan, cid, [each for each in own if each[0].terms.once])[0])


def _who(own: lens.Own) -> tuple:
    """A lens's own reviewer as an attempt keeps them: the model and its effort, None for the session's own."""
    return own.who and own.who.model, own.who and own.who.effort


def given_again(where: Path, tree: claims.Tree) -> set:
    """The rows, by (place, row id), of each step at which the person gave a lens's own reviewer one more attempt that
    no turn's end has tried to make yet: they are looked at again at the next, where nothing but it is asked."""
    try:
        cids = {each["step"] for each in once.given(once.kept(where))}
    except once.Unsure:
        return set()
    found = piece.of(tree) if cids else {}
    return {(at, claims.row_id(at, row)) for (at, cid), each in found.items() if cid in cids for row in each["rows"]}


def again(project: Path, where: Path, tree: claims.Tree, ticks: set, held: work.Chain) -> list[tuple]:
    """Each attempt a lens's own reviewer had at an open step of the person's, for them to give one more, as (its
    record, the step's words, the lenses it would be asked about, who, and what one more would take as the step
    stands)."""
    found = []
    for (place, cid), each in sorted(piece.of(tree).items()):
        mine = [claim for _, claim, _, _ in _open(tree, ticks, {(place, cid): ""})]
        looks = _lenses(where, mine[0], "", cid) if mine else None
        for attempt, names, own in looks.had if looks else ():
            step = _step(tree, ticks, place, cid, "", mine, names, looks.documents)
            takes = review.forecast(project, where, held, cid, step, own)
            found.append((attempt, each["words"], names, own.who, takes))
    return found


def none_read(tree: claims.Tree, ticks: set, asked: set, why: str) -> tuple[list, dict, dict]:
    """What `turn` gives where no review is asked for one reason: each of the person's rows `asked`, not read."""
    unread, block = _none_read(persons(tree, ticks, asked), why)
    return [], unread, {"rows": block}


def _none_read(found: list, why: str) -> tuple[dict, list]:
    """Each claim found, none of them read for one reason: by (place, claim id) its line and why, and its rows for
    the person's block."""
    unread = {
        (place, cid): (words.read_line(claim["words"], "unread", recoil.PLANNED, why), why)
        for place, cid, claim in found
    }
    return unread, [(claim["words"], "unread", why) for _, _, claim in found]


def _to_judge(tree: claims.Tree, ticks: set, judge: dict) -> list:
    """Each open row of the person's of each piece to judge now, its own row first, as (place, row, the piece's
    address, the piece's claim id): none of a piece its commands alone show."""
    return [each for each in _open(tree, ticks, judge) if each[1]["step"] is not None]


def _to_look(where: Path, tree: claims.Tree, ticks: set, judge: dict) -> list:
    """As `_to_judge` gives them, the pieces their commands alone show that a lens ticked has not read: no row of
    theirs is asked about, but their change is code all the same."""
    return _unread(where, [each for each in _open(tree, ticks, judge) if each[1]["step"] is None])


def _unread(where: Path, alone: list) -> list:
    """Of the pieces no row of which is asked about, as `_open` gives them, those a lens ticked has something to say of:
    one that has not read it, or that is told to have seen another version."""
    looks = [(each, _lenses(where, *each[1:])) for each in alone]
    return [each for each, found in looks if found.unanswered or found.once or _seen_once(found.had, each[2])]


def _open(tree: claims.Tree, ticks: set, judge: dict) -> list:
    """Each open row of the person's of the pieces in `judge`, as `_to_judge` gives them."""
    found, held = [], piece.of(tree)
    for (place, cid), address in sorted(judge.items()):
        for claim in held[(place, cid)]["rows"] if (place, cid) in held else []:
            mine = approval.claim_is_persons(ticks, place, tree.frames[place], claim)
            if claim["state"] == "open" and mine:
                found.append((place, claim, address, cid))
    return found


def _named(tree: claims.Tree, name: str) -> tuple[list, dict]:
    """What a declaration names: the claims its work owns by handle, or by enough of their words, case aside, that
    they are in no other claim's, each taken as the piece it is read with in a frame of pieces; and the words of each
    such claim by (place, claim id). A name is read as it is meant: out of its quotes, after the word `handle`, in
    either case, and a handle with its words after it by the handle, with each other handle among them. A step of a
    finished plan is named by nothing."""
    name = re.sub(r"^handle:?\s+", "", name.strip(QUOTES), flags=re.I).strip(QUOTES).casefold()
    named = {each: key for key, each in handles(tree).items()}
    owned, pieces, said_of = {}, {}, []
    for place, frame in tree.frames.items():
        for each in frame["claims"]:
            if each["owner"] == "work" and claims.plan_of(each) not in tree.over:
                key = (place, claims.row_id(place, each))
                owned[key] = each["words"]
                piece_words = claims.piece_of(frame, each) or each["words"]
                pieces[key] = (place, claims.claim_id(place, piece_words, claims.plan_of(each)))
                said_of += [(each["words"], key)]
                said_of += [(part["words"], key) for part in (each.get("ledger") or {}).get("parts", [])]
    found = [named[name]] if name in named else [key for said, key in said_of if name and name in said.casefold()]
    if not found:  # a handle begins it: that step's, and of each other handle there
        words_ = [each.strip(",") for each in name.split()]
        found = [named[each] for each in words_ if each in named] if words_ and words_[0] in named else []
    return sorted({pieces[key] for key in found}), owned


def _take_up(project: Path, where: Path, name: str) -> tuple:
    """The one step a marker takes up, as its place, its id and its words, or why it takes none."""
    tree = finish.taken(where, claims.load(project), machine.switch_read(where)[0])
    found, owned = _named(tree, name)
    if len(found) > 1:
        return None, words.carries_ambiguous(name, sorted(owned[key] for key in found))
    if found:
        return (*found[0], owned[found[0]]), None
    if tree.over and _named(claims.Tree(tree.frames), name)[0]:
        return None, words.carries_finished(name)
    return None, words.carries_unknown(name, project.name, known_handles(tree))


def declare(project: Path, where: Path, session: str, name: str) -> str:
    """The session's word that its work in this turn carries a claim its work owns, named by its handle, or by enough
    of its words, case aside, that they are in no other claim's: kept for the turn's end. A row of a piece declares
    its piece."""
    step, refused = _take_up(project, where, name)
    if step is None:
        return refused
    place, cid, said = step
    watch.kept(where, (), rows=({"event": "carries", "session": session, "place": place, "claim": cid, "words": said},))
    return words.carries_noted(said)


def done(project: Path, where: Path, session: str, name: str) -> str:
    """The session's word that a piece's work is done, the piece named as a declaration names it: kept for the
    turn's end, which commits it with the turn into the chain. Only a piece is done."""
    step, refused = _take_up(project, where, name)
    if step is None:
        return refused
    place, cid, said = step
    watch.kept(where, (), rows=({"event": "done", "session": session, "place": place, "claim": cid, "words": said},))
    return words.done_noted(said)
