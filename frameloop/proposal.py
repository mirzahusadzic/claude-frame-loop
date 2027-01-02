"""Proposals: the agent's restatement, kept on this machine for the person to pick from, and the writer of the frame
files and ticks for what the person picked.

A proposal is a plan of pieces at the root. It is built by code from the session's ledger (ledger.build), never
written by the session: its proposal keeps the ledger whole, and is in its form only where it is what that ledger
builds. Each row keeps its item's labels under `ledger`, and the items found go beside the rows under `found`.
`propose` checks its form and keeps it as proposals/<id>.json, ids counting up. Only the person's own hand runs `tick`,
and it writes nothing where the frame file it would make, or the one it would change, would be left out. A plan is
ticked whole, or not at all.
"""

from __future__ import annotations

import hashlib
import itertools
import json
import re
import time
from pathlib import Path
from typing import Callable, Iterator, NamedTuple, Optional

from frameloop import approval, claims, host, ledger, machine, words

CLOSE = "close"  # a proposal built from the frame's tasks, to close them as they stand
TAKE = "take"  # a proposal built from a plan approved elsewhere, to take it on here as it stands
SETTLE = "settle"  # what the picker asks by itself of steps nobody but the person can settle, each by itself
KINDS = ("piece", CLOSE, TAKE, SETTLE)
ASKS = "asks"  # beside such a proposal's items, one for each: how its step stood as it was asked about
ASKED_KEYS = ("plan", "step", "state", "why", "address", "told")
ADDITION = "addition"  # of an ask about what a plan's work added: the id an answer is kept by, as two may read the same
AGREED = "agreed"  # beside it, what was approved of that plan as it was asked about (`added.agreement`)
# an addition as a row of an ask has it, which no ledger laid out
ADDITION_LABELS = {
    "id": "added",
    "layer": "consequence",
    "role": "consequence",
    "provenance": "source_supported",
    "status": "observed",
    "rests": [],
}
BASE = "base"  # what a take-on's plan stood as when it was built: another hand's change to it since is approved by none
KEYS = ("kind", "place", "title", "items", "holds", "reason")
ITEM_KEYS = ("words", "of", "narrows", "owner", "step", "predicts")
ASK = "ask"  # an item's optional question of the session's own, where it says more, less or other than the person
AGAIN = 3  # how many times an approval reads a frame another hand keeps changing before it writes nothing
OK_SECONDS = 60  # how long the picker gives an OK to be written, OK_MS of band.tsx
LEDGER = "ledger"  # an item's labels from the ledger it was built from, in a proposal of pieces
PIECE_KEYS = ("found", "ledger")  # a proposal of pieces keeps the items found and the ledger it was built from
NAMED = re.compile(r"(\d+)\.json")  # a proposal's own name
PROPOSAL_BYTES = 1 << 20  # a proposal is read up to this, and none past it
AMEND = "amend"  # what an amend keeps beside the plan it rebuilds: what it rests on, and each check it changes
CHANGES = "changes"
# Of each change: the check it names by its handle and by its id, the new command's id, the words of the step both stand
# under, how the row was checked and by which command, if any, what that check and those before it gave, as the person
# reads it now and as it is told from then on, why it changes, as the session gave it and as they read it, and its
# question.
CHANGE_KEYS = ("target", "replaces", "by", "piece", "how", "now", "was", "before", "reason", "why", "ask")
AMEND_KEYS = ("target", "replaces", "by", "piece", "base")  # as a release before kept its one change
SPLIT = "split"  # a plan laid out again to split one step too large to review: that step's words, and it alone leaves


class Refused(Exception):
    """The writer wrote nothing; its argument is the sentence that says why."""


class _Moved(Exception):
    """A record the finished plans were worked out from is another now, so they are worked out again; its argument is
    whether the frame itself is."""


class Stale(Refused):
    """The rows of a close, an amend or a take-on are not as it was built from, or another plan holds an id of this
    one, so it is built again on the frame as it stands and shown again."""


def faults(proposal) -> list[str]:
    """What is not in a proposal's form, as sentences; none when it is in its form."""
    try:
        _form(proposal)
    except claims.Unformed as unformed:
        return [words.unformed(unformed)]
    return []


def abouts(reason: Optional[dict]) -> list[str]:
    """The tasks a reason names, as words: one, or a list of several; none where it names no valid list of them."""
    about = reason.get("about") if isinstance(reason, dict) else None
    if isinstance(about, str):
        return [about]
    return list(about) if isinstance(about, list) and all(isinstance(each, str) for each in about) else []


def keep(where: Path, proposal: dict) -> tuple[str, Path]:
    """Keeps a proposal under the next id, made whole beside it first, so no reader meets half of one, and recorded
    in the watch as the tool's own write, so that only a change by another hand is told. A proposal past
    `PROPOSAL_BYTES` once written is refused, since no reader would take it back."""
    from frameloop import watch  # it reads the machine's files, so it is reached only when asked

    folder = machine.folders(where / machine.PROPOSALS)
    taken = [int(match.group(1)) for match in map(NAMED.fullmatch, machine.names(folder)) if match]
    number = max(taken, default=0) + 1

    while True:
        text = json.dumps({**proposal, "id": str(number)}, ensure_ascii=False, indent=1) + "\n"
        if len(text.encode("utf-8")) > PROPOSAL_BYTES:
            raise claims.TooLarge()

        def link(ident: int = number, kept: str = text) -> None:
            # a name no other writer has, so one a dead process left is never taken for a proposal that took the id
            machine.write_new(folder / f"{ident}.json", kept)  # fails where another propose took the id first

        try:
            watch.kept(where, (f"{machine.PROPOSALS}/{number}.json",), link)
        except FileExistsError:
            number += 1
            continue
        return str(number), folder / f"{number}.json"


def read(where: Path, ref: str) -> Optional[tuple[dict, bytes]]:
    """A kept proposal by its id, or by its path in this project's proposals, read as a bounded plain file of the
    machine folder, with the bytes it was read from, whose digest the picker shows it by; none where it is not in its
    form. The writer finds a proposal so."""
    if not ref.isdigit():
        path = Path(ref).resolve()
        if not host.same(path.parent, (where / machine.PROPOSALS).resolve()) or not re.fullmatch(
            r"\d+\.json", path.name
        ):
            return None
        ref = path.name[: -len(".json")]
    try:
        raw = machine.mine(where, f"{machine.PROPOSALS}/{ref}.json", PROPOSAL_BYTES)
        held = claims.strict(raw.decode("utf-8"))
    except (OSError, ValueError, RecursionError, claims.NotPlain, claims.TooLarge):
        return None
    return (held, raw) if not faults(held) and held.get("id") == ref else None


def changes_of(held: dict) -> list[dict]:
    """The checks an amend changes, each as `CHANGE_KEYS`; the one a release before kept with its plan's own reason,
    and no word of how its check stood. None where the proposal is no amend."""
    mark = held.get(AMEND) or {CHANGES: []}
    if CHANGES in mark:
        return mark[CHANGES]
    kept = {key: mark[key] for key in ("target", "replaces", "by", "piece")}
    none = {"how": "seen", "now": None, "was": [], "before": []}
    return [{**kept, **none, "reason": held["reason"]["words"], "why": "", ASK: ""}]


def changed(where: Path, plan: str) -> list[tuple[dict, str]]:
    """Each change of a check of a plan that a kept amend holds, the newest amend first, with the command it gives."""
    found = [read(where, str(number)) for number in _numbers(where)]
    amends = [held for held, _ in filter(None, found) if AMEND in held and held["plan"] == plan]
    commands = [{each["id"]: (each["check"] or {}).get("command") for each in held[LEDGER]["items"]} for held in amends]
    return [(change, given[change["by"]]) for held, given in zip(amends, commands) for change in changes_of(held)]


def amend_base(root: Optional[dict], plan: str, ticks) -> str:
    """What an amend rests on: its plan's own rows, checks and items found as the frame holds them, and the person's
    ticks of them and of their checks closed, so a change to that plan alone stales it, never another's approval."""
    mine = claims.only(root or claims.empty_pieces(""), plan)
    own = set(claims.ticks("", mine))
    own |= {
        claims.part_tick("", row, part["words"])
        for row in mine["claims"]
        for part in (row.get(LEDGER) or {}).get("parts") or []
    }
    return claims.digest(AMEND, mine["claims"], mine["holds"], mine.get(claims.FOUND, []), sorted(own & set(ticks)))


def approved_of(where: Path, root: dict, plan: str, ident: str) -> Optional[dict]:
    """The proposal that last laid out one item of a plan as the frame holds it, its ledger that of the whole plan. A
    plan laid out again in part stands in several proposals, so each item is taken from the newest that holds it as
    the frame does, in the frame's own steps, under the requests of them all. None where an item is in none kept."""
    mine = claims.only(root, plan)
    held = ledger.held_as(
        {key: [_bare_of(each) for each in mine.get(key) or []] for key in ("claims", "holds", claims.FOUND)}
    )
    items, asked, last = {}, [], None
    for number in _numbers(where):
        found = read(where, str(number))
        if found is None or found[0].get("kind") != "piece" or found[0].get("plan", shown(found[1])[:16]) != plan:
            continue
        each, led = found[0], found[0][LEDGER]
        laid = ledger.held_as({"claims": each["items"], "holds": each["holds"], claims.FOUND: each["found"]})
        given = {item["id"]: item for item in led["items"]}
        took = {key: given[key] for key in held.keys() - items.keys() if laid.get(key) == held[key]}
        items.update(took)
        asked += [led["asked"]] if took else []
        last = each if ident in took else last
    if items.keys() != held.keys() or last is None or any(LEDGER not in row for row in mine["claims"]):
        return None
    request = "\n".join(dict.fromkeys(reversed(asked)))  # the oldest first, each once
    order = [
        {"words": row["words"], "carries": [part["id"] for part in row[LEDGER]["parts"]] + _run_for(mine, row["words"])}
        for row in mine["claims"]
        if "parts" in row[LEDGER]
    ]
    whole = {"asked": request, "laid": ledger.laid_of(request), "items": [items[key] for key in held], "order": order}
    return {**last, LEDGER: whole}


def _run_for(frame: dict, piece: str) -> list[str]:
    """The id of each command that holds a piece of a plan, by the piece's words."""
    return [hold[LEDGER]["id"] for hold in frame["holds"] if hold.get("piece") == piece]


def adrift(where: Path, tree: claims.Tree, sets: dict, ticks: set) -> dict:
    """By place, the plans whose rows or checks there are not the set the person ticked. A plan gone from the file
    whole, as another branch leaves it, is no other plan's drift: a row gone is of the plan it was ticked in
    (`_laid_in`), and of every plan where none shows it."""
    found = {}
    for place, frame in tree.frames.items():
        ticked = sets.get(place)
        drift = {(how, said) for how, said in claims.drift(frame, ticked, ticks, place)}
        if not drift:
            continue
        here = claims.plans(frame)
        odd = {
            claims.plan_of(each)
            for key in ("claims", "holds")
            for each in frame[key]
            if ("came", each["words"]) in drift
        }
        odd |= {claims.plan_of(each) for each in ticked["holds"] if each not in frame["holds"]}
        went = set(ticked["claims"]) - {claim["words"] for claim in frame["claims"]}
        laid = _laid_in(where, place, went, ticks) if went else {}
        found[place] = odd.union(*(laid.get(each, here) for each in went))
    return found


def _laid_in(where: Path, place: str, said: set, ticks: set) -> dict:
    """The plan each of these rows was ticked in, by the row as its kept proposal wrote it. A draft that lays out the
    same words and was never approved holds no tick, and so takes no row on itself; a row no proposal kept shows as
    ticked is of no plan here."""
    found: dict = {}
    for plan, row, wrote in _wrote(where, place, lambda _, row: row in said):
        if wrote & ticks:
            found.setdefault(row, set()).add(plan)
    return found


def outdated(where: Path, place: str, frame: dict, order: tuple) -> bool:
    """Whether a row here stands as the person approved it once, where a later approval of the same plan wrote it
    otherwise, as on a branch their newer plan never reached. It is theirs all the same, and only told. `order` holds
    their ticks as they came (`approval.Ticked`), so a draft they never approved is no later version."""
    at = {tick: n for n, tick in enumerate(order)}
    here = {
        (claims.plan_of(row), row["words"]): at.get(claims.claim_tick(place, frame, row), -1) for row in frame["claims"]
    }
    wrote = _wrote(where, place, lambda plan, row: (plan, row) in here)
    return any(at.get(tick, -1) > here[plan, row] for plan, row, ticks in wrote for tick in ticks)


def _wrote(where: Path, place: str, sought) -> Iterator[tuple[str, str, set]]:
    """Each row of the proposals kept whose plan and words are `sought`, with both, and every tick an approval may have
    given it, open or closed on a ground the person gave."""
    kept = _kept(where)
    reasons = [words.unseparated(held["reason"]["words"]) for held, _ in kept if held.get("reason")]
    closed = [ground.format(words=why) for why in reasons for ground in (words.ACCEPTED, words.RECOIL_DISMISSED)]
    settled: dict = {}  # and on what each step the picker asked about by itself was closed
    for held, _ in kept:
        for item, ask in zip(held["items"], held.get(ASKS, ())):
            settled.setdefault((ask["plan"], item["words"]), []).append(_settled_on(item, ask))
    for held, plan in kept:
        for item in held["items"] if held["kind"] in ("piece", TAKE) else ():
            if sought(plan, item["words"]):
                grounds = (None, words.RISK_TAKEN, *closed, *settled.get((plan, item["words"]), ()))
                written = (_claim(item, plan, ground) for ground in grounds)
                ticks = {claims.claim_tick(place, {"version": claims.PIECES}, each) for each in written}
                yield plan, item["words"], ticks


def _kept(where: Path) -> list[tuple[dict, str]]:
    """Every proposal kept that can be read, the newest first, with the plan each is of."""
    found = [held for held in (read(where, str(number)) for number in _numbers(where)) if held is not None]
    return [(held, held.get("plan", shown(raw)[:16])) for held, raw in found]


def _numbers(where: Path) -> list[int]:
    """The number of each proposal kept, the newest first."""
    folder = where / machine.PROPOSALS
    kept = machine.names(folder) if folder.is_dir() else []
    return sorted((int(match.group(1)) for match in map(NAMED.fullmatch, kept) if match), reverse=True)


def request_of(where: Path, plan: str) -> Optional[str]:
    """The request a plan was first approved under, from the proposal whose very bytes gave the plan its id. None where
    that proposal is no longer kept, as for a plan approved elsewhere."""
    for number in _numbers(where):
        found = read(where, str(number))
        if found is not None and shown(found[1])[:16] == plan:
            asked = (found[0].get(LEDGER) or {}).get("asked")
            return asked if isinstance(asked, str) else None
    return None


OFFERED = 8  # the newest proposals of pieces a reason may name a row of, as the person's no in the picker names one


def offered_words(where: Path) -> set:
    """The words of every row and step of the newest proposals of pieces kept, `OFFERED` of them, approved or not: what
    the picker may have shown the person, and they said no to."""
    found: set = set()
    kept = (read(where, str(number)) for number in _numbers(where))
    pieces = (held[0] for held in kept if held is not None and held[0]["kind"] == "piece")
    for held in itertools.islice(pieces, OFFERED):
        laid = held.get(LEDGER) or {}
        found |= {each.get("words") for each in [*(laid.get("items") or []), *(laid.get("order") or [])]}
    return {said for said in found if isinstance(said, str)}


def _bare_of(thing: dict) -> dict:
    """A row, check or item found as its proposal holds it: without the plan the frame marks it with."""
    return {key: value for key, value in thing.items() if key != "plan"}


def shown(raw: bytes) -> str:
    """What the picker shows a proposal by: the digest of its bytes. The writer writes only where the file holds what
    it names."""
    return hashlib.sha256(raw).hexdigest()


def settled(project: Path, where: Path, held: dict) -> list[list[str]]:
    """Each question the person already said yes to in the plan they approved at the proposal's place, as its part's
    words and the question: a part asked of them in a piece row they ticked, as the copy of their ticks holds it, or
    an unknown they took as a risk, whatever else its piece holds. The picker shows the same question about the same
    words as answered, so a plan laid out again asks nothing twice; each part the plan's reason names, alone or in a
    list, is asked again. Display alone: the writer reads none."""
    if held.get("kind") in (CLOSE, TAKE) or held.get("reason") is None:
        return []
    place = held["place"]
    frame = claims.load(project).frames.get(place)
    if frame is None:
        return []
    frame = claims.only(frame, held.get("plan", ""))
    ticks, about = approval.approved(where), abouts(held.get("reason"))  # one row, or each of a list
    pairs = []
    for claim in frame["claims"]:
        if not approval.claim_is_persons(ticks, place, frame, claim):
            continue
        for part in (claim.get("ledger") or {}).get("parts") or []:
            check = part.get("check") or {}
            asked = check.get("words")
            asked = asked if check.get("how") == "person" or asked == words.READ_ASK else None
            if asked is None and part.get("role") == "unknown" and part["words"] not in ledger.marked(claim):
                asked = ledger.RISK  # a risk they took
            pair = [part["words"], asked]
            if asked is not None and part["words"] not in about and pair not in pairs:
                pairs.append(pair)
    return pairs


class Ticked(NamedTuple):
    """What the writer wrote and ticked: the files, and how many things were newly ticked."""

    written: list
    count: int
    aside: Optional[str] = None  # where a frame of a release before 0.3 is kept, from the project, where one was
    unlike: tuple = ()  # what another hand changed in the frame since the person last ticked it, as claims.drift has it
    retired: int = 0  # how many finished plans this approval retired beside the frame
    unticked: tuple = ()  # the person's ticks of what left the frame, out of approved.json
    plan: str = ""  # the plan this approval wrote or laid out again
    kind: str = "piece"  # the kind of proposal this approval wrote
    tasks: tuple = ()  # for a close, each task as `_closes` gives it


def tick(
    project: Path,
    where: Path,
    ref: str,
    ticked: list[int],
    seen: str,
    strict: bool = False,
    finished=frozenset(),
    finished_from: Optional[dict] = None,
    finished_now=None,
) -> Ticked:
    """Writes what the person picked of a proposal into the frame file, with the proposal's holds, and ticks it all
    as theirs, all of it under the watch's lock, so that nothing is read here that another hand changes before it is
    written. It writes only where the proposal is the bytes `seen` names, the digest the picker showed it by. A hold
    already ticked at that place is neither written twice nor counted as new, and one proposed under the words of a
    hold already there takes its place. Which plans are finished `finished_now` works out before the lock is taken, as
    that reads the whole history and a check beside it needs the lock meanwhile; it raises Refused for a plan that
    would be one more than a root holds open. Under the lock its records must stand as they did, or it is asked again,
    up to AGAIN times. Where the frame still moved, another hand changes a plan in it, and that is the reason; else a
    check writes on. Raises Refused, or machine.Locked before anything is written."""
    from frameloop import watch  # it reads the machine's files, so it is reached only when asked

    def write() -> watch.Wrote:
        proposal, raw = _as_shown(where, ref, seen)
        if stood is not None and (now := _finished_by(where, project)) != stood:
            raise _Moved(now.get(claims.file_of("")) != stood.get(claims.file_of("")))
        if AMEND in proposal:  # its plan as the amend found it, or nothing: another plan's approval leaves it standing
            base = amend_base(claims.load(project).frames.get(""), proposal["plan"], approval.read(where).ticks)
            if base != proposal[AMEND]["base"]:
                raise Stale(words.AMEND_STALE)
        plan = proposal["plan"] if "plan" in proposal else shown(raw)[:16]
        done, digests, sets = _written(project, where, proposal, ticked, plan, set(current), current_from, seen)
        wrote = [path.relative_to(project).as_posix() for path in done.written] + [approval.FILE]
        return watch.Wrote(done, wrote, digests, sets, unticked=list(done.unticked))

    current, current_from, stood = finished, finished_from, None
    if finished_now is None:
        return watch.hand(where, write, project, strict, journal=True)
    for _ in range(AGAIN):
        _as_shown(where, ref, seen)  # refused at once, with nothing worked out for it
        stood = _finished_by(where, project)
        current, current_from = finished_now()
        try:
            return watch.hand(where, write, project, strict, journal=True)
        except _Moved as moved:
            frame_moved = moved.args[0]
    if frame_moved:
        raise Refused(words.FRAME_MOVED)
    raise machine.Locked()  # a check beside it writes on: the person's OK waits, as it does while the lock is held


def _as_shown(where: Path, ref: str, seen: str) -> tuple:
    """A kept proposal with its bytes, where they are those the picker showed it by; Refused otherwise."""
    held = read(where, ref)
    if held is None:
        raise Refused(words.no_proposal(ref))
    if seen != shown(held[1]):
        raise Refused(words.changed_since_shown(held[0]["id"]))
    return held


def _finished_by(where: Path, project: Path) -> dict:
    """The state of each record that says which plans are finished: the frame, the person's ticks and switch, what the
    commands last gave, the history's newest snapshot, and the reviews. Each is read from its entry alone."""
    from frameloop import watch

    own = (approval.FILE, machine.SWITCH, machine.LAST, machine.SNAPSHOTS)
    frames = {path.relative_to(project).as_posix() for path in claims.frame_files(project)}
    return {
        name: state
        for name, state in watch.files(where, project).items()
        if name in own or name in frames or name.startswith(f"{machine.REVIEWS}/")
    }


def _written(
    project: Path,
    where: Path,
    proposal: dict,
    ticked: list[int],
    plan: str,
    finished: set,
    finished_from: Optional[dict] = None,
    journal_id: str = "",
) -> tuple:
    """The approval written, or Refused with nothing written."""
    from frameloop import watch

    place, tree = proposal["place"], claims.load(project)
    earlier = place == "" and claims.earlier(tree) is not None  # kept beside the plan, never written over
    items = _picked(proposal, ticked)
    for _ in range(AGAIN):  # a frame another hand changed while this was built is read again, and the plan set anew
        if place in tree.faults and not earlier:
            raise Refused(words.not_taken(tree.faults[place]))
        if not _finished_still(tree, place, finished, finished_from):
            raise Refused(words.FRAME_MOVED)
        frames, after, leaving = _framed(project, tree, proposal, items, plan, set(finished))
        now = claims.load(project)
        if (now.frames.get(place), now.faults.get(place)) == (tree.frames.get(place), tree.faults.get(place)):
            break
        if place in now.faults and not earlier:  # left out by another hand meanwhile: never written over
            raise Refused(words.not_taken(now.faults[place]))
        tree = now
    else:  # changed each time it was read: nothing written
        raise Refused(words.FRAME_MOVED)
    before = approval.read(where)
    # drift as the turn's end tells it: a plan either tool retired gone from the sets, and each plan that waits apart,
    # as approved elsewhere, left out of the frame, the one this approval takes on among them
    filed = approval.less_retired(project, tree, before.sets)
    whole = place == "" and before.fault is None
    waiting = approval.unnamed(tree.frames.get(""), before.ticks, before.sets) if whole else set()
    shown = claims.without(tree.frames[place], waiting) if waiting else tree.frames.get(place)
    unlike = tuple(claims.drift(shown, filed.get(place), before.ticks, place))
    digests = _ticks(tree, after, frames, place, items, proposal, plan)
    written = [project / claims.file_of(each) for each in sorted(frames)]
    left = _left_texts(leaving)
    retired_writes = []
    gone = _retired_ticks(where, leaving, left, before.ticks, retired_writes, again=plan)
    # a plan the record names nowhere waits apart, so its rows never enter the set this approval keeps
    apart = approval.unnamed(frames.get(""), before.ticks, before.sets) - {plan} if before.fault is None else set()
    sets = {
        each: approval.set_of(claims.without(frames[each], apart) if each == "" else frames[each]) for each in frames
    }
    kept_word = approval.text_of(approval.ordered(before, gone, digests), {**before.sets, **sets})
    frame_text = {each: claims.canonical(frames[each]) for each in frames}
    left_paths = [project / claims.FRAME / claims.RETIRED / name for _, name, _ in left]
    wrote = [path.relative_to(project).as_posix() for path in [*written, *left_paths]] + [approval.FILE]
    files = [
        _journal_entry(where, project, path, "project", "new", text) for path, (_, _, text) in zip(left_paths, left)
    ]
    files += [_journal_entry(where, project, path, "machine", "whole", text) for path, text in retired_writes]
    files += [
        _journal_entry(where, project, where / approval.FILE, "machine", "whole", kept_word),
        *(
            _journal_entry(where, project, path, "project", "whole", frame_text[each])
            for each, path in zip(sorted(frames), written)
        ),
    ]
    frame_name, frame_before = written[0].relative_to(project).as_posix(), files[-1]["before"]
    attempt = watch.attempt() or claims.digest("approval", journal_id, time.time_ns())
    at = time.time()
    record = {
        "version": 1,
        "id": attempt,
        "at": at,
        "files": files,
        "aside": {"path": frame_name, "name": claims.EARLIER_ASIDE, "before": frame_before} if earlier else None,
        "wrote": wrote,
        "ticked": sorted(digests),
        "sets": sets,
        "unticked": sorted(before.ticks & gone),
    }
    machine.write_whole(where / machine.JOURNAL, json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n")
    try:
        _seal_journal(where, attempt, at)
        for path in [*(project / claims.FRAME / claims.RETIRED / name for _, name, _ in left), *written]:
            # every folder first, so a link under the frame leaves nothing half-written
            machine.folders(path.parent, project)
        machine.folders(where)
        aside = None
        if earlier:  # kept once, where an approval called off kept it before
            aside = _aside_taken(project, record["aside"], frame_before)
            aside = aside or machine.keep_aside(written[0], claims.EARLIER_ASIDE, project)
        for _, name, text in left:  # beside the frame, and never over a file already there
            if not _kept_already(project / claims.FRAME / claims.RETIRED / name, text):  # one called off, repeated
                machine.write_new(project / claims.FRAME / claims.RETIRED / name, text, project)
        for path, text in retired_writes:  # the person's ticks of what left, kept apart from the frame
            machine.write_whole(path, text)
        # the frame's text is on disk before the word is written and in its place after it, so one that has no room or
        # may not be written leaves the word as it was
        with machine.write_after(written[0], frame_text[place], project):
            machine.write_whole(where / approval.FILE, kept_word)
    except Exception:
        # called off, as the person is told nothing was written: no later event may finish it. A process that ended
        # midway never comes here, and the next event finishes what its journal names
        drop_journal(where)
        raise
    kept = aside.relative_to(project).as_posix() if aside is not None else None
    retired = sum(1 for each, _, _ in left if each != plan)  # a plan laid out again leaves rows, and retires not
    gave = tuple(sorted(before.ticks & gone))
    done = Ticked(
        [*written, *left_paths],
        len(set(digests) - before.ticks),
        kept,
        unlike,
        retired,
        plan=plan,
        unticked=gave,
        kind=proposal["kind"],
        tasks=_closes(proposal, tree.frames.get(place)),
    )
    return done, digests, sets


def _closes(proposal: dict, frame: Optional[dict]) -> tuple:
    """What a close closes: each task, piece or extra it asks of, an extra said so, and what became of it.
    None for any other plan."""
    kept_alone = _tasks(frame or {"claims": []})  # a piece of a task is no extra of its own
    return tuple(
        (
            n,
            item["owner"] != "parts" and item["narrows"] is None and item["words"] in kept_alone,
            item["words"],
            item["narrows"] is not None,
            words.ACCEPTED_WHY if item[ASK] == words.ACCEPT_ASK else words.ANSWERS["closed"],
        )
        for n, item in enumerate(proposal["items"], 1)
        if proposal["kind"] == CLOSE and ASK in item
    )


class Approved(NamedTuple):
    """An approval found saved: what it wrote, and the entry of the person's hand it left."""

    done: Ticked
    entry: dict


def approved(project: Path, where: Path, ref: str, seen: str, tried) -> Optional[Approved]:
    """What was saved of an approval that gave no answer in its time, once that is `over`, by the entry its attempt
    left; None where nothing was. Raises machine.Locked where nothing tells (`entry_of`)."""
    entry = entry_of(where, tried, project, approval.FILE)
    if entry is None:
        return None
    found = read(where, ref)
    proposal = found[0] if found is not None and shown(found[1]) == seen else {"kind": "piece", "items": []}
    plan, retired = proposal.get("plan", seen[:16]), 0
    for name in entry["wrote"]:
        if name.startswith(f"{claims.FRAME}/{claims.RETIRED}/"):
            retired += _plan_in(project, project / name) != plan  # a plan laid out again leaves rows, and retires not
    paths = [project / name for name in entry["wrote"] if not machine.watched(name)]
    tasks = _closes(proposal, claims.load(project).frames.get(""))
    done = Ticked(paths, len(entry["ticked"]), retired=retired, plan=plan, kind=proposal["kind"], tasks=tasks)
    return Approved(done, entry)


def over(project: Path, where: Path, tried) -> None:
    """Has the watch's lock once past the time of one attempt of the person's hand (watch.Try): whatever it began is
    written by then, an approval cut short finished or called off, and it begins nothing after. Raises machine.Locked
    where the lock is not had, or that time is not over."""
    from frameloop import watch

    if time.time() < tried.until:
        raise machine.Locked()
    watch.hand(where, None, project)


def entry_of(where: Path, tried, project: Path, name: str) -> Optional[dict]:
    """The entry by which an attempt that is `over` wrote a file, None where it wrote it not. A chain begun since tells
    nothing: then only files last written before the attempt show that it wrote none, as rows that stand, or are gone,
    may be another's doing. Raises machine.Locked where nothing tells."""
    from frameloop import watch

    began = tried.until - OK_SECONDS
    entry, whole = watch.entry_of(where, tried.ident, name, began)
    if entry is None and not whole and not _older(began, where / name, project / claims.file_of("")):
        raise machine.Locked()
    return entry


def _older(than: float, *paths: Path) -> bool:
    """Whether each file is there and was last written before a time: an approval writes both of its own anew."""
    try:
        return all(path.lstat().st_mtime < than for path in paths)
    except OSError:
        return False


def settled_now(project: Path, where: Path, held: dict) -> set[int]:
    """The place of each step, or row of one, the picker asked about that the person has closed by now."""
    frame, ticks = claims.load(project).frames.get(""), approval.read(where).ticks
    rows = {claims.row_id("", row): row for row in (frame or {"claims": []})["claims"]}
    return {
        n
        for n, (item, ask) in enumerate(zip(held["items"], held[ASKS]))
        if ask["step"] in rows
        and (
            claims.addition_tick(ask[ADDITION]) in ticks
            if ADDITION in ask
            else rows[ask["step"]]["state"] == "rest"
            if item["narrows"] is None
            else claims.part_tick("", rows[ask["step"]], item["words"]) in ticks
        )
    }


def _plan_in(project: Path, path: Path) -> Optional[str]:
    """The plan a file beside the frame holds; None where it cannot be read."""
    try:
        held = claims.strict(claims.plain_bytes(project, path, claims.FRAME_BYTES).decode("utf-8"))
    except (OSError, ValueError, RecursionError, claims.NotPlain, claims.TooLarge):
        return None
    return held.get("plan") if isinstance(held, dict) else None


def _finished_still(tree: claims.Tree, place: str, finished: set, before: Optional[dict]) -> bool:
    """Whether every plan the approval read as finished has the same frame as it had then."""
    if before is None:
        return True
    now = tree.frames.get(place) or claims.empty_pieces(place)
    return all(claims.only(now, plan) == claims.only(before, plan) for plan in finished)


def _retired_ticks(
    where: Path, leaving: dict, left: list, ticked: set, writes: Optional[list] = None, again: str = ""
) -> set:
    """The person's ticks of each plan or row that left the frame, kept on the machine under the name of the file it
    left as, where the check never reads them; given back, to take out of approved.json. A plan that leaves whole, as
    any but the one laid out `again`, takes those of each version of it approved before, so none of its older files
    counts once it is done with. With `writes`, the texts are given back to be written with the journal instead."""
    gone = set()
    for plan, name, _ in left:
        held = leaving[plan]
        own = {claims.hold_tick(held["place"], hold) for hold in held["holds"]}
        own |= {claims.claim_tick(held["place"], {"version": claims.PIECES}, claim) for claim in held["claims"]}
        own |= _versions(where, held["place"], plan) if plan != again else set()
        if own & ticked:
            text = json.dumps({"plan": plan, "ticks": sorted(own & ticked)}, ensure_ascii=False, indent=1) + "\n"
            path = machine.folders(where / machine.RETIRED) / name if writes is None else where / machine.RETIRED / name
            if writes is None:
                machine.write_whole(path, text)
            else:
                writes.append((path, text))
        gone |= own
    return gone


def _versions(where: Path, place: str, plan: str) -> set:
    """Every tick an approval may have given a row or a check of any version of a plan kept."""
    holds = (hold for held, of in _kept(where) if of == plan for hold in held["holds"])
    found = {claims.hold_tick(place, {**hold, **({"plan": plan} if plan else {})}) for hold in holds}
    return found.union(*(wrote for _, _, wrote in _wrote(where, place, lambda of, _: of == plan)))


def _journal_entry(where: Path, project: Path, path: Path, scope: str, mode: str, after: str) -> dict:
    """A file an approval writes, with its state before and its text after, as the journal keeps them."""
    top, root = (project, project) if scope == "project" else (machine.home(), where)
    try:
        before = hashlib.sha256(claims.plain_bytes(top, path, machine.RECORD_BYTES)).hexdigest()
    except FileNotFoundError:
        before = None
    except (OSError, claims.NotPlain, claims.TooLarge) as error:
        raise OSError(str(path)) from error
    return {"scope": scope, "name": path.relative_to(root).as_posix(), "mode": mode, "before": before, "after": after}


def _journal_digest(where: Path) -> str:
    return hashlib.sha256(machine.mine(where, machine.JOURNAL, machine.RECORD_BYTES)).hexdigest()


def _seal_journal(where: Path, ident: str, at: float) -> None:
    """Records the journal's bytes in the watch before any file it names is written."""
    from frameloop import watch

    digest = _journal_digest(where)
    held, how = watch._read(where)
    if how == "absent":
        held = watch._empty()
    elif how != "ok":
        raise machine.Locked()
    watch._append(
        held,
        {
            "by": "hook",
            "event": watch.KEPT,
            "session": "",
            "call": "",
            "at": at,
            "journal": ident,
            "journal-digest": digest,
        },
    )
    watch._write(where, held)


def _safe_name(name: str) -> bool:
    path = Path(name)
    return bool(name) and not path.is_absolute() and all(part not in ("", ".", "..") for part in path.parts)


def _allowed_file(scope: str, name: str, mode: str) -> bool:
    retired = re.escape(f"{claims.FRAME}/{claims.RETIRED}/")
    if scope == "project":
        return _safe_name(name) and (
            mode == "whole"
            and name == claims.file_of("")
            or mode == "new"
            and re.fullmatch(rf"{retired}[^/]+\.json", name) is not None
        )
    return mode == "whole" and (
        name == approval.FILE or re.fullmatch(rf"{machine.RETIRED}/[^/]+\.json", name) is not None
    )


def journal(where: Path) -> tuple[Optional[dict], Optional[str]]:
    """The approval cut short and its journal's digest, (None, None) where there is none, and ({}, digest) where it is
    not in its form."""
    try:
        raw = machine.mine(where, machine.JOURNAL, machine.RECORD_BYTES)
    except FileNotFoundError:
        return None, None
    except (OSError, ValueError, claims.NotPlain, claims.TooLarge):
        return {}, ""
    digest = hashlib.sha256(raw).hexdigest()
    try:
        held = claims.strict(raw.decode("utf-8"))
    except (ValueError, RecursionError):
        return {}, digest
    if (
        not isinstance(held, dict)
        or set(held) != {"version", "id", "at", "files", "aside", "wrote", "ticked", "sets", "unticked"}
        or held.get("version") != 1
        or not isinstance(held.get("id"), str)
        or re.fullmatch(r"[0-9a-f]{16,64}", held["id"]) is None
        or not isinstance(held.get("at"), (int, float))
        or not isinstance(held.get("files"), list)
        or not held["files"]
        or not isinstance(held.get("wrote"), list)
        or not isinstance(held.get("ticked"), list)
        or not all(isinstance(each, str) for each in held["ticked"])
        or not isinstance(held.get("sets"), dict)
        or not isinstance(held.get("unticked"), list)
        or not all(isinstance(each, str) for each in held["unticked"])
    ):
        return {}, digest
    for file in held["files"]:
        if (
            not isinstance(file, dict)
            or set(file) != {"scope", "name", "mode", "before", "after"}
            or file.get("scope") not in ("project", "machine")
            or file.get("mode") not in ("new", "whole")
            or not isinstance(file.get("name"), str)
            or file.get("before") is not None
            and not isinstance(file.get("before"), str)
            or not isinstance(file.get("after"), str)
            or not _allowed_file(file["scope"], file["name"], file["mode"])
        ):
            return {}, digest
    frame = claims.file_of("")
    if not any(file["scope"] == "machine" and file["name"] == approval.FILE for file in held["files"]):
        return {}, digest
    if not any(file["scope"] == "project" and file["name"] == frame for file in held["files"]):
        return {}, digest
    wrote = {approval.FILE, frame}
    wrote |= {file["name"] for file in held["files"] if file["scope"] == "project" and file["mode"] == "new"}
    if not all(isinstance(each, str) and _safe_name(each) and each in wrote for each in held["wrote"]):
        return {}, digest
    if approval.parse(approval.text_of(held["ticked"], held["sets"])).fault is not None:
        return {}, digest
    aside = held.get("aside")
    if aside is not None and not (
        isinstance(aside, dict)
        and set(aside) == {"path", "name", "before"}
        and aside.get("path") == frame
        and isinstance(aside.get("name"), str)
        and _safe_name(aside["name"])
        and Path(aside["name"]).name == aside["name"]
        and (aside.get("before") is None or isinstance(aside.get("before"), str))
    ):
        return {}, digest
    return held, digest


def finish_journal(where: Path, project: Path, held: dict) -> bool:
    """Writes every file a cut approval named, where none was changed by another hand; False where one was."""
    current = []
    for file in held["files"]:
        try:
            if file["scope"] == "project":
                raw = claims.plain_bytes(project, project / file["name"], machine.RECORD_BYTES)
            else:
                raw = machine.mine(where, file["name"], machine.RECORD_BYTES)
        except FileNotFoundError:
            found = None
        except (OSError, ValueError, claims.NotPlain, claims.TooLarge):
            return False
        else:
            found = hashlib.sha256(raw).hexdigest()
        allowed = {file["before"], hashlib.sha256(file["after"].encode("utf-8")).hexdigest()}
        if file["scope"] == "machine" and file["name"] == approval.FILE and file["before"] is None:
            allowed.add(hashlib.sha256(approval.text_of((), {}).encode("utf-8")).hexdigest())
        if found not in allowed:
            return False
        current.append(found)
    aside = held.get("aside")
    if aside is not None:
        frame = claims.file_of("")
        at = next(n for n, file in enumerate(held["files"]) if file["scope"] == "project" and file["name"] == frame)
        if not _aside_taken(project, aside, held["files"][at]["before"]) and current[at] == held["files"][at]["before"]:
            machine.keep_aside(project / aside["path"], aside["name"], project)
    for file in held["files"]:
        top = project if file["scope"] == "project" else machine.home()
        path = top / file["name"] if file["scope"] == "project" else where / file["name"]
        if file["mode"] == "new" and _kept_already(path, file["after"]):
            continue
        if file["mode"] == "new":
            machine.write_new(path, file["after"], top)
        else:
            machine.write_whole(path, file["after"], top)
    return True


def _aside_taken(project: Path, aside: dict, before: Optional[str]) -> Optional[Path]:
    """The file beside the frame that already keeps the earlier frame's bytes; None where none does."""
    if before is None:
        return None
    stem, dot, ending = aside["name"].rpartition(".")
    pattern = re.compile(rf"{re.escape(stem)}(?:-\d+)?{re.escape(dot + ending)}")
    folder = (project / aside["path"]).parent
    try:
        names = machine.names(folder, project)
    except OSError:
        return None
    for name in names:
        if pattern.fullmatch(name) is None:
            continue
        try:
            digest = hashlib.sha256(claims.plain_bytes(project, folder / name, machine.RECORD_BYTES)).hexdigest()
        except (OSError, claims.NotPlain, claims.TooLarge):
            continue
        if digest == before:
            return folder / name
    return None


def drop_journal(where: Path) -> None:
    """Removes the one file an approval may delete: its journal, once the watch holds the approval or refuses it, or its
    writing failed."""
    try:
        machine.remove(where / machine.JOURNAL)
    except OSError:
        pass


OPEN_PLANS = 2  # the most plans a root holds open: one more is neither kept as a proposal nor approved


def _framed(
    project: Path,
    tree: claims.Tree,
    proposal: dict,
    items: list,
    plan: str,
    finished: set,
) -> tuple[dict, claims.Tree, dict]:
    """The frame files an approval of `items` writes, built and not written, and the tree they make. Where the file
    it writes would be left out for the plan's own sake, Refused: why, and that the plan is to be asked for again."""
    place = proposal["place"]
    frames, leaving = _composed(tree, proposal, items, plan, finished)
    after = claims.load(project, instead=frames)
    if place not in after.frames:  # a frame of pieces stands at the root alone: no other file hangs on it
        others = claims.plans(frames[place]) - {plan}
        if others and claims._past_bound(frames[place]):  # full of open plans: one is to be finished or closed
            raise Refused(words.frame_full(len(others)))
        if freed(project, proposal, finished) is not None:  # another plan took an id of it since it was kept
            raise Stale(words.FRAME_MOVED)
        why = claims.broken(frames[place]) or after.faults[place]
        raise Refused(words.plan_left_out(claims.file_of(place), why))
    why = claims.contract_fault(claims.canonical(frames[place]).encode("utf-8", "surrogatepass"))
    if why is not None:  # the very bytes it writes, held to the shared check every client reads a frame by
        raise Refused(words.plan_left_out(claims.file_of(place), why))
    return frames, after, leaving


def _composed(tree: claims.Tree, proposal: dict, items: list, plan: str, finished) -> tuple[dict, dict]:
    """The frame of the proposal's place with `items` set down in it, as the writer would set them."""
    place = proposal["place"]
    before = tree.frames.get(place) or claims.empty_pieces(place)
    if proposal["kind"] == CLOSE:  # a close leaves every other row where it stands, and each finished plan goes
        frame, named = _closed_frame(before, proposal), {item["words"] for item in proposal["items"]}
        gone = {each for each in finished if not named & {c["words"] for c in claims.only(before, each)["claims"]}}
        return {place: claims.without(frame, gone)}, _whole(before, gone)
    if proposal["kind"] == TAKE:  # a take-on writes nothing new: the frame stands as the other writer left it
        if proposal.get(BASE) != amend_base(before, plan, ()):  # and as the picker showed it, or nothing is approved
            raise Stale(words.AMEND_STALE)
        return {place: before}, {}
    if proposal["kind"] == SETTLE:  # as a close: each step they said yes to, and nothing else
        return {place: _settled_frame(before, proposal, items)}, {}
    gone = set(finished) - {plan}
    frame = claims.without(before, gone)
    leaving = _whole(before, gone)
    closed = {}  # the rows the person closed, kept closed where the plan lays them out again in the same words
    shared: set = set()
    if proposal["reason"] is not None:  # a reframe: it takes the place of what it re-lays
        rows = claims.only(frame, plan)["claims"]
        # a risk taken stays closed only where the plan still lays it out as one (`_risks`), never on its old ground
        closed = {
            c["words"]: c["ground"]
            for c in rows
            if c["state"] == "rest" and c.get("whose") == "person" and c.get("ground") != words.RISK_TAKEN
        }
        split = proposal.get(SPLIT)
        shared = _shared(frame, proposal, plan) if split is None else set()
        omitted = _omitted(frame, proposal, plan) if split is None else split_off(frame, split, plan)
        if claims.plans(omitted):
            leaving[plan] = _joined(leaving.get(plan), omitted)
        _displace(frame, proposal, plan)
        moved = _moved(frame, proposal, plan)
        if moved is not None:
            leaving[plan] = _joined(leaving.get(plan), moved)
    closing = closed | {said: words.RISK_TAKEN for said in _risks(proposal)} | _dismissed(proposal)
    for item in items:
        _put(frame, item, plan, closing.get(item["words"]), item["words"] in shared)
    _put_holds(frame, proposal["holds"], plan)
    _put_found(frame, proposal, plan)
    apart = _unjoined(frame, plan)
    if apart is not None:
        leaving[plan] = _joined(leaving.get(plan), apart)
    return {place: frame}, leaving


def _whole(frame: dict, plans: set) -> dict:
    """What leaves the frame with each of those plans, by plan: all it holds of it."""
    return {each: held for each in plans for held in [claims.only(frame, each)] if claims.plans(held)}


def unserved(project: Path, proposal: dict, finished=frozenset()) -> list[tuple[str, str]]:
    """Each task, by its id and words, that approving the plan would leave open in it with no work under it, one the
    plan lays out or one of its own whose work it moves elsewhere: nothing could ever pass it."""
    tree, plan = claims.load(project), proposal.get("plan", "0" * 16)
    if proposal["place"] in tree.faults:
        return []
    frames, _ = _composed(tree, proposal, list(proposal["items"]), plan, set(finished))
    frame = claims.only(frames[proposal["place"]], plan)
    return [
        (task[LEDGER]["id"], said)
        for said, task in _tasks(frame, extras=False).items()
        if task["state"] == "open" and "id" in (task.get(LEDGER) or {}) and not ledger.above_parts(frame, task)
    ]


def left_out(project: Path, proposal: dict, finished=frozenset()) -> list[str]:
    """Where approving the whole plan would leave the frame file it writes out, the fault of its form that says why,
    so the picker never offers what the writer would refuse; else none. A frame left out as it stands is told so too,
    as the writer would refuse to write over it, but a frame of a release before 0.3, which the first approval keeps
    beside the plan (`_written`)."""
    tree, place = claims.load(project), proposal["place"]
    if place in tree.faults:
        return [] if place == "" and claims.earlier(tree) is not None else [words.ledger_left_out(tree.faults[place])]
    plan = proposal["plan"] if "plan" in proposal else "0" * 16  # a new plan's id is made from the bytes shown
    frames, _ = _composed(tree, proposal, list(proposal["items"]), plan, set(finished))  # retired, as approval does
    after = claims.load(project, instead=frames)
    if place in after.frames:
        return []
    return [words.ledger_left_out(claims.broken(frames[place]) or after.faults[place])]


def freed(project: Path, kept: dict, finished=frozenset()) -> Optional[dict]:
    """A kept plan with free ids (`ledger.freed`), where a plan approved since holds one of them and the frame would
    take it so, the finished plans retired; None where no id is another's, or something else keeps it out too."""
    root = claims.load(project).frames.get("")
    if root is None or kept["kind"] != "piece" or AMEND in kept:
        return None
    again = ledger.freed(kept, claims.without(root, set(finished) - {kept.get("plan")}))
    return again if again is not None and not left_out(project, again, finished) else None


def leaving(project: Path, proposal: dict) -> list[str]:
    """The words of each row and check a plan laid out again would leave, in the frame's order: its rows, then those a
    step that stays no longer has, then its checks, each words once. What stays is known by its words alone: an id may
    be another row's now, so a row given new words leaves. A check left in words the plan still holds is told by what
    it runs too, as its words alone would read as if that task or row left; one the plan holds the same under another
    of its steps stays. A new plan leaves none."""
    rows, checks = left_by(project, proposal)
    return list(dict.fromkeys([*rows, *checks]))


def standing(project: Path, proposal: dict) -> list[dict]:
    """The steps of its plan that a plan laid out again leaves as they stand, listing none of them: none for a new plan
    or an amend, a close or a take-on, which lay none out again."""
    lays = proposal.get("kind") not in (CLOSE, TAKE) and proposal.get(AMEND) is None
    place, plan, tree = proposal["place"], proposal.get("plan"), claims.load(project)
    if not lays or plan is None or proposal.get("reason") is None or place not in tree.frames:
        return []
    frames, _ = _composed(tree, proposal, list(proposal["items"]), plan, set())
    listed = {each["words"] for each in proposal["items"]}
    held = claims.only(frames[place], plan)["claims"]
    return [c for c in held if c["owner"] == "work" and c["narrows"] is None and c["words"] not in listed]


def left_by(project: Path, proposal: dict) -> tuple[list[str], list[str]]:
    """What a plan laid out again would leave (`leaving`): its rows, and its commands and path rules."""
    from frameloop import mends  # it reads the steps, so it is reached only when asked

    if proposal.get("kind") in (CLOSE, TAKE) or proposal.get("reason") is None or proposal.get("plan") is None:
        return [], []
    place, plan = proposal["place"], proposal["plan"]
    tree = claims.load(project)
    if place not in tree.frames:
        return [], []
    frames, left = _composed(tree, proposal, list(proposal["items"]), plan, set())
    frame, after = left.get(plan) or {"claims": [], "holds": []}, claims.only(frames[place], plan)
    rows, checks = _parts(after), {each["words"] for each in after["holds"]}
    stays = {*rows, *checks, *(each["words"] for each in after["claims"]), *ledger.put_off(proposal).values()}

    def told(hold: dict) -> str:
        runs = hold.get("command") or ", ".join(hold.get("untouched") or [])
        return words.SEP.join([hold["words"], runs]) if hold["words"] in stays else hold["words"]

    if SPLIT in proposal:  # the split itself is asked as one row: its step's rows and commands no new step holds
        gone = [each for each in _parts(frame) if each not in rows]
        return gone, [told(each) for each in frame["holds"] if each["words"] not in checks]
    before, kept = claims.only(tree.frames[place], plan), {mends.near(said) for said in stays}

    def lost(each: dict) -> bool:
        return mends.near(each["words"]) not in kept

    def bare(hold: dict) -> tuple:
        return hold["words"], hold.get("command"), tuple(hold.get("untouched") or ())

    asked = {bare(each) for each in after["holds"]}  # under whichever of its steps

    gone = [each["words"] for each in before["claims"] if lost(each)]
    for claim in before["claims"]:  # each row gone from a step the plan still has, whole or by another of its rows
        parts = (claim.get(LEDGER) or {}).get("parts") or []
        if not lost(claim) or not all(lost(part) for part in parts):
            gone += [part["words"] for part in parts if lost(part)]
    checks_gone = [each for each in before["holds"] if each in frame["holds"] or lost(each)]
    return gone, [told(each) for each in checks_gone if bare(each) not in asked]


def splits(frame: Optional[dict], draft: dict, large: set) -> Optional[str]:
    """The step a draft splits, by its words: the one row its reason is about, held as its change is past what a review
    reads, where the draft lays out new steps and not that one, each task of the frame it names in the words it has.
    None for any other draft, which is laid out as before."""
    about = abouts(draft["reason"])
    if frame is None or len(about) != 1 or about[0] not in large:
        return None
    tasks = {(each.get(LEDGER) or {}).get("id"): each["words"] for each in _tasks(frame, extras=False).values()}
    reworded = any(tasks.get(item["id"], item["words"]) != item["words"] for item in draft["items"])
    again = any(step["words"] == about[0] for step in draft["order"])
    return None if reworded or again else about[0]


def revision(project: Path, proposal: dict) -> Optional[dict]:
    """What a plan laid out again changes, as the picker marks its checks and counts in its title: `before`, each check
    of the plan as the frame holds it now; and `counts`, the tasks and commands it adds, revises and carries, each as
    [tasks, commands] under `new`, `revised` and `carried`. A task, or an extra, is compared by its words with every
    step that serves it, those steps' rows and their commands; a command by its words. And `stands`, what of it the
    plan holds already (`_stands`). None for a new plan, a close, a take-on or an amend, which lays out no plan again.
    Display alone: the writer reads none."""
    if proposal.get("kind") in (CLOSE, TAKE) or proposal.get("reason") is None or proposal.get("plan") is None:
        return None
    place, plan = proposal["place"], proposal["plan"]
    tree = claims.load(project)
    if proposal.get(AMEND) is not None or place not in tree.frames:
        return None
    base = claims.only(tree.frames[place], plan)
    frames, _ = _composed(tree, proposal, list(proposal["items"]), plan, set())
    after = claims.only(frames[place], plan)
    counts = {"new": [0, 0], "revised": [0, 0], "carried": [0, 0]}
    old = _scopes(base)
    for said, scope in _scopes(after).items():
        counts["new" if said not in old else "carried" if old[said] == scope else "revised"][0] += 1
    held, now = ([each for each in frame["holds"] if "command" in each] for frame in (base, after))
    for each, prior in zip(now, _prior(held, now, ("words",))):
        counts["new" if prior is None else "carried" if prior == each else "revised"][1] += 1
    return {
        "before": [_bare_of(each) for each in base["holds"]],
        "counts": counts,
        "stands": _stands(base, after, proposal),
    }


def _serving(frame: dict) -> Callable:
    """Of one plan's frame, for the id of a row, part or check, the words of each task it serves at any depth."""
    reached = ledger.reach(frame)
    tasks = [each for each in frame["claims"] if each["owner"] == "parts" and each["narrows"] is None]
    named = {(each.get(LEDGER) or {}).get("id"): each["words"] for each in tasks}
    return lambda ident: {named[at] for at in reached.get(ident, ()) if at in named}


def _stands(base: dict, after: dict, proposal: dict) -> dict:
    """What of a plan laid out again the plan's frame holds already, each by its place in the proposal: under `items`
    the tasks and steps, under `parts` each as its step and its place in that, under `holds` the checks. A part or a
    check stands only in the same step, for the same tasks and by the same check, so one that was moved does not. By it
    the picker knows whether the person's noes leave anything new, and lets go of no change they never answered."""

    def parts(step: dict, serves: Callable) -> list:
        held = (step.get(LEDGER) or {}).get("parts") or []
        return [(step["words"], each["words"], each.get("check"), serves(each["id"])) for each in held]

    def check(hold: dict, serves: Callable) -> tuple:
        runs = [hold.get(key) for key in ("words", "piece", "command", "untouched", "contract")]
        return (*runs, serves((hold.get(LEDGER) or {}).get("id")))

    was, now = _serving(base), _serving(after)
    steps = [each for each in base["claims"] if each["narrows"] is None]
    rows = [(each["owner"], each["words"]) for each in steps]
    held = [part for each in steps for part in parts(each, was)]
    checks = [check(each, was) for each in base["holds"]]
    items = list(enumerate(proposal["items"]))
    return {
        "items": [n for n, each in items if (each["owner"], each["words"]) in rows],
        "parts": [[n, j] for n, each in items for j, part in enumerate(parts(each, now)) if part in held],
        "holds": [n for n, each in enumerate(proposal["holds"]) if check(each, now) in checks],
    }


def _scopes(frame: dict) -> dict:
    """Each task and extra of one plan's frame by its words, with all that serves it, as a revision is counted by: its
    own row, then of each step the rows and commands that reach it, in no order. A step that serves two tasks stands in
    both by its words, each with its own."""
    serves = _serving(frame)
    tasks = [each for each in frame["claims"] if each["owner"] == "parts" and each["narrows"] is None]
    scopes = {each["words"]: [_bare_of(each)] for each in tasks}
    for claim in frame["claims"]:
        if claim["narrows"] is not None or claim["owner"] != "work":
            continue
        rows = [(serves(part.get("id")), part) for part in (claim.get(LEDGER) or {}).get("parts") or []]
        commands = [each for each in frame["holds"] if each.get("piece") == claim["words"]]
        rows += [(serves((each.get(LEDGER) or {}).get("id")), _bare_of(each)) for each in commands]
        bare = {key: claim[key] for key in ("words", "state", "predicts")}
        for said in sorted(set().union(*(served for served, _ in rows))) or [claim["words"]]:  # an extra: itself
            scopes.setdefault(said, []).extend([bare, *(each for served, each in rows if said in served or not served)])
    return {said: sorted(json.dumps(each, sort_keys=True) for each in rows) for said, rows in scopes.items()}


def _kept_already(path: Path, text: str) -> bool:
    """Whether a retired plan's copy stands already as this text, as an approval cut short before it wrote the frame
    left it: the same name holds the same text, so the approval goes on over it."""
    try:
        return path.is_file() and not path.is_symlink() and path.read_text("utf-8") == text
    except (OSError, UnicodeDecodeError):
        return False


def _left_texts(leaving: dict) -> list[tuple[str, str, str]]:
    """Each leaving plan as the file kept beside the frame, with its plan and its name, the first 16 hex of its
    text's digest."""
    found = []
    for plan, held in sorted(leaving.items()):
        if not claims.plans(held):
            continue
        frame = {
            "version": claims.PIECES,
            "place": held["place"],
            "plan": plan,
            "claims": held["claims"],
            "holds": held["holds"],
            "found": held.get(claims.FOUND, []),
        }
        text = claims.canonical(frame)
        found.append((plan, f"{hashlib.sha256(text.encode('utf-8')).hexdigest()[:16]}.json", text))
    return found


def _joined(left: Optional[dict], more: dict) -> dict:
    """Two parts of one plan's things, as one file of those that leave."""
    if left is None:
        return more
    return {
        **left,
        "claims": [*left["claims"], *more["claims"]],
        "holds": [*left["holds"], *more["holds"]],
        claims.FOUND: [*left.get(claims.FOUND, []), *more.get(claims.FOUND, [])],
    }


def _put_found(frame: dict, proposal: dict, plan: str) -> None:
    """The items a ledger found, put beside the rows of a frame of pieces: one already there by its id gives way, and
    so does a task left for later once the plan lays it out as a task again."""
    ids = {each["id"] for each in proposal["found"]}
    tasks = set(_tasks(claims.only(frame, plan), extras=False))
    held = [
        each
        for each in frame.get(claims.FOUND, [])
        if claims.plan_of(each) != plan
        or each["id"] not in ids
        and not (each["provenance"] == "declared" and each["words"] in tasks)
    ]
    found = [{**each, **({"plan": plan} if plan else {})} for each in proposal["found"]]
    frame[claims.FOUND] = held + found


def _picked(proposal: dict, ticked: list[int]) -> list[dict]:
    """The items the person picked: every one, since a piece is worked, checked and judged as one, and so is ticked
    whole; but of steps asked about each by itself, those they said yes to."""
    items = proposal["items"]
    if proposal["kind"] == SETTLE and ticked and set(ticked) <= set(range(len(items))):
        return [items[n] for n in sorted(set(ticked))]
    if sorted(ticked) != list(range(len(items))):  # each item once: a list that names one twice is no whole
        raise Refused(words.PIECE_WHOLE)
    return list(items)


def _put_holds(frame: dict, holds: list, plan: str = "") -> None:
    """A proposal's holds put into a frame file. Those already there under the same words, and of the same piece, give
    way to them, where the first of them stood: a command approved anew takes the old one's place, so the file holds
    the rows the picker showed and no second copy of them, and each piece keeps its own command. No hold gives way to
    another of the same proposal, so two that run different things in the same words both stand."""

    def named(each: dict) -> tuple:
        return each["words"], each.get("piece")

    mine, held, put = [{**hold, **({"plan": plan} if plan else {})} for hold in holds], [], set()
    for each in frame["holds"]:
        anew = [hold for hold in mine if named(hold) == named(each)] if claims.plan_of(each) == plan else []
        if not anew:
            held.append(each)
        elif named(each) not in put:
            held += anew
            put.add(named(each))
    frame["holds"] = held + [hold for hold in mine if named(hold) not in put]


def _prior(old: list, new: list, by: tuple) -> list:
    """For each check of `new`, the one of `old` it takes the place of, named alike in each key of `by`: the one that
    runs the same thing, its own piece's first; else the next that no check of `new` runs. None where none is left."""

    def named(each: dict) -> list:
        return [each.get(key) for key in by]

    def runs(each: dict) -> list:
        return [each.get(key) for key in ("command", "untouched", "contract")]

    found: list = []
    for hold in new:
        like = [each for each in old if named(each) == named(hold)]
        like.sort(key=lambda each: each.get("piece") != hold.get("piece"))
        still = [runs(each) for each in new if named(each) == named(hold)]
        same = [each for each in like if runs(each) == runs(hold)]
        found.append(next(iter(same or [each for each in like if runs(each) not in still and each not in found]), None))
    return found


def _put(frame: dict, item: dict, plan: str, ground: Optional[str] = None, shared: bool = False) -> None:
    """Sets an item down as an open claim, or with a `ground` as one the person closes on it as they approve it, in
    the place of one of the same words; a step `shared` with a task the plan leaves alone keeps the rows it has."""
    claim = _claim(item, plan, ground)
    held = frame["claims"]
    at = next(
        (n for n, each in enumerate(held) if claims.plan_of(each) == plan and each["words"] == claim["words"]),
        None,
    )
    if at is None:
        held.append(claim)
    else:
        held[at] = ledger.step_with(held[at], claim) if shared else claim


def _ticks(
    tree: claims.Tree, after: claims.Tree, frames: dict, place: str, items: list, proposal: dict, plan: str
) -> list:
    """What the person ticks: each claim they picked, the proposal's holds, and whatever else the writing changed."""
    frame = after.frames[place]
    if proposal["kind"] == TAKE:  # every row and check the picker showed, the plan held to its base (`_composed`)
        mine = claims.only(frame, plan)
        return sorted(
            {*(claims.claim_tick(place, frame, claim) for claim in mine["claims"])}
            | {claims.hold_tick(place, hold) for hold in mine["holds"]}
        )
    if proposal["kind"] == CLOSE:
        named, parts = set(abouts(proposal["reason"])), _parts(frame)
        rows = [claim for claim in frame["claims"] if claim["words"] in named]  # by its words, a row before a part
        alone = [said for said in named - {claim["words"] for claim in rows} if said in parts]
        return sorted(
            {claims.claim_tick(place, frame, claim) for claim in rows}
            | {claims.part_tick(place, parts[said][0], said) for said in alone}
        )
    if proposal["kind"] == SETTLE:
        rows = {claims.row_id(place, claim): claim for claim in frame["claims"]}
        return sorted(
            {
                claims.addition_tick(ask[ADDITION])
                if ADDITION in ask
                else claims.claim_tick(place, frame, rows[ask["step"]])
                if item["narrows"] is None
                else claims.part_tick(place, rows[ask["step"]], item["words"])
                for item, ask in _answered(proposal, items)
            }
        )
    found = {
        claims.claim_tick(place, frame, claim)
        for claim in frame["claims"]
        if claim["words"] in {item["words"] for item in items}
    }
    found |= {claims.hold_tick(place, {**hold, **({"plan": plan} if plan else {})}) for hold in proposal["holds"]}
    for each in frames:
        before = set(claims.ticks(each, tree.frames[each])) if each in tree.frames else set()
        found |= set(claims.ticks(each, after.frames[each])) - before
    return sorted(found)


def _claim(item: dict, plan: str = "", ground: Optional[str] = None) -> dict:
    """An item as the claim it is written as: its fields and its labels from the ledger, a piece's parts with them
    less the questions they put to the person, which are the picker's alone. Open, or with a `ground` closed by the
    person on it: a risk they took, or a mismatch they dismissed."""
    claim = {**{key: item[key] for key in ITEM_KEYS}, "state": "open"}
    if ground is not None:
        claim = {**claim, "state": "rest", "ground": ground, "whose": "person"}
    held = item[LEDGER]
    if "parts" in held:
        held = {**held, "parts": [{key: value for key, value in part.items() if key != ASK} for part in held["parts"]]}
    return {**claim, LEDGER: held, **({"plan": plan} if plan else {})}


def _shared(frame: dict, proposal: dict, plan: str) -> set:
    """The steps of a plan laid out again that serve a task it leaves alone, by their words: the rows and commands
    that serve such a task alone stay in the step, as approved, whatever the plan does with the others. One that serves
    a task laid out again too loses here what serves that one; what the plan lays out in the step's words goes beside
    what stays (`_put`). None in the joined plan of a frame an earlier release wrote, which loses only what the new
    plan names by its ids (`_displace`)."""
    if plan == "":
        return set()
    own, stays = claims.only(frame, plan), {}
    gone = ledger.replaced(own, proposal)
    for claim in own["claims"]:
        if claim["owner"] != "work" or "parts" not in (claim.get(LEDGER) or {}):
            continue
        held = {part["id"] for part in claim[LEDGER]["parts"]} | set(_run_for(own, claim["words"]))
        if held - gone:
            stays[claim["words"]] = ledger.step_less(own, claim, gone) if held & gone else claim
    frame["claims"] = [
        stays.get(each["words"], each) if claims.plan_of(each) == plan and each["owner"] == "work" else each
        for each in frame["claims"]
    ]
    return set(stays)


def _omitted(frame: dict, proposal: dict, plan: str) -> dict:
    """Take out the rows, checks and found items of a plan laid out again that the new plan no longer holds under a
    task it lays out again, and give them as the file kept beside the frame. A task it does not lay out stays whole,
    a row it holds as a part stays, and nothing of another plan is touched; the joined plan of a frame an earlier
    release wrote loses only what the new plan names by its ids (`_displace`)."""
    old = claims.only(frame, plan)
    if plan == "":
        return {**old, "claims": [], "holds": [], claims.FOUND: []}
    parts = [part for item in proposal["items"] for part in (item.get(LEDGER) or {}).get("parts") or []]
    kept_words = {item["words"] for item in proposal["items"]} | {part["words"] for part in parts}
    kept_holds = {(hold["words"], hold.get("piece")) for hold in proposal["holds"]}
    taken = _prior(old["holds"], proposal["holds"], ("words", "piece"))  # an old check whose place none takes leaves
    kept_found = {each["id"] for each in proposal["found"]}
    laid = [item for item in proposal["items"] if item["owner"] == "parts" and item["narrows"] is None]
    ids = {(item.get(LEDGER) or {}).get("id") for item in laid} - {None}
    tasks = {item["words"] for item in laid} | {  # a task laid out again, in its words or reworded under its id
        each["words"] for each in old["claims"] if (each.get(LEDGER) or {}).get("id") in ids
    }
    under = _resting(old, ledger.reach(frame), tasks)
    stays = {
        key: [each for each in old[key] if each["words"] not in kept_words and not under(each)]
        for key in ("claims", "holds")
    }
    by_id = ledger._items(old)  # what was found stays while work that stays rests on it, or that work names nothing
    kept_found |= {ref for ident in ledger.ids(stays) for ref in ledger.rested_on(by_id, ident)}
    left = {
        **old,
        "claims": [each for each in old["claims"] if each["words"] not in kept_words and under(each)],
        "holds": [
            each
            for each in old["holds"]
            if each not in taken and ((each["words"], each.get("piece")) in kept_holds or under(each))
        ],
        claims.FOUND: [each for each in old.get(claims.FOUND, []) if each["id"] not in kept_found and under(each)],
    }
    gone_words = {each["words"] for each in left["claims"]}
    gone_found = {each["id"] for each in left[claims.FOUND]}
    frame["claims"] = [
        each for each in frame["claims"] if not (claims.plan_of(each) == plan and each["words"] in gone_words)
    ]
    frame["holds"] = [each for each in frame["holds"] if each not in left["holds"]]
    frame[claims.FOUND] = [
        each for each in frame.get(claims.FOUND, []) if not (claims.plan_of(each) == plan and each["id"] in gone_found)
    ]
    return left


def split_off(frame: dict, said: str, plan: str) -> dict:
    """Take out the one step a plan splits, its row and its commands, and give them as the file kept beside the frame:
    every other step, of the same task too, stays as it stands."""
    old = claims.only(frame, plan)

    def its_own(thing: dict) -> bool:
        return claims.plan_of(thing) == plan and said in (thing.get("piece"), thing["words"])

    left = {key: [each for each in old[key] if its_own(each)] for key in ("claims", "holds")}
    frame["claims"] = [each for each in frame["claims"] if not its_own(each)]
    frame["holds"] = [each for each in frame["holds"] if not its_own(each)]
    return {**old, **left, claims.FOUND: []}


def _unjoined(frame: dict, plan: str) -> Optional[dict]:
    """Take out each contract of the plan that names a step no longer in it, split or laid out again without the others
    it joins, and give them as the file kept beside the frame, or none: it leaves with that step, as nothing is left
    for it to join, and the picker asks so."""
    own = claims.only(frame, plan)
    steps_ = {each["words"] for each in own["claims"]}
    apart = [
        each
        for each in own["holds"]
        if "contract" in each and not steps_ >= {each["contract"]["provider"], *each["contract"]["dependents"]}
    ]
    if not apart:
        return None
    frame["holds"] = [each for each in frame["holds"] if each not in apart]
    return {**own, "claims": [], "holds": apart, claims.FOUND: []}


def _resting(frame: dict, reached: dict, again: set, linked: bool = False):
    """Whether a row, check or item found of a plan rests on a task laid out again, `again` by their words: by the
    tasks each of its items reaches (`ledger.reach`), a piece by its parts and what it rests on, a check of a piece by
    that piece, and a row by the task its `of` names. A row the frame keeps no such link for, as a frame made by hand,
    rests on each task of its plan, but with `linked`, as a close reads it, on none, so an extra is no part of a close;
    a task on itself alone, so it leaves only where it is laid out again reworded."""
    tasks = [each for each in frame["claims"] if each["owner"] == "parts" and each["narrows"] is None]
    named = {(each.get(LEDGER) or {}).get("id"): each["words"] for each in tasks}

    def roots(thing: dict) -> set:
        labels = thing.get(LEDGER) or {}
        found = set(reached.get(labels.get("id"), ())) | set(reached.get(thing.get("id"), ()))
        found |= {ref.get("id") for ref in labels.get("rests") or [] if isinstance(ref, dict)}
        for part in labels.get("parts") or []:
            found |= set(reached.get(part.get("id"), ()))
        said = {named[ident] for ident in found if ident in named}
        return said | ({thing["of"]} if thing.get("of") in named.values() else set())

    pieces = {each["words"]: roots(each) for each in frame["claims"] if each["narrows"] is None}

    def under(thing: dict) -> bool:
        if thing in tasks:  # a task leaves only reworded under its id; one the new plan does not lay out stays
            return thing["words"] in again
        found = pieces.get(thing.get("piece"), set()) | roots(thing)
        return bool(found & again) if found else not linked and bool(again & set(named.values()))

    return under


def close_faults(draft: dict, frame: Optional[dict]) -> list[str]:
    """What keeps a reason-only draft from closing the tasks it names: its title, reason, and tasks as the frame holds
    them. The draft carries no items or order, or only the named tasks, since the frame already holds every row."""
    try:
        claims.keys_of(draft, "close", ("title", "reason", "asked", "laid"), ("items", "order"))
        items = draft.get("items")
        claims.need(items in (None, []) or isinstance(items, list), "items", "list", items)
        claims.need(draft.get("order") in (None, []), "order", "order", draft.get("order"))
        claims.one_line(draft["title"], "title")
        reason = draft["reason"]
        claims.keys_of(reason, "reason", ("words", "about"), ("kept",))
        claims.reason_line(reason["words"], "reason.words")
        about = abouts(reason)
        claims.need(len(about) > 0, "reason.about", "lines", reason.get("about"))
        for each in about:
            claims.one_line(each, "reason.about")
        if items:
            item_words = [item.get("words") for item in items if isinstance(item, dict)]
            claims.need(
                all(isinstance(item, dict) for item in items)
                and len(item_words) == len(about)
                and len(set(item_words)) == len(item_words)
                and set(item_words) == set(about),
                "items",
                "claims",
                items,
            )
    except claims.Unformed as unformed:
        return [words.unformed(unformed)]
    held = frame or {"claims": []}
    rows, parts = {**_tasks(held), **_pieces(held)}, _parts(held)
    twice = [each for each in about if each not in rows and len(ledger.holders(held, each)) > 1]  # a row of two plans
    return [words.unformed(claims.Unformed("reason.about", "unique", each)) for each in twice] + [
        words.reason_unknown(each, "") for each in about if each not in rows and each not in parts
    ]


def closing(frame: dict, title: str, reason: dict, large=frozenset()) -> dict:
    """A proposal built from the frame as it stands: each task the reason names, every row and found item resting on
    it, and its checks. Each task asks the person one closing question, a step of `large`, held as its change is past
    what a review reads, whether to accept it without one; approving changes nothing but those tasks."""
    named = list(dict.fromkeys(abouts(reason)))
    tasks, parts, pieces = _tasks(frame), _parts(frame), _pieces(frame)
    under = _resting(frame, ledger.reach(frame), set(named), linked=True)  # an extra rests on no task it closes

    def asked(each: str) -> dict:  # a task or a piece as it stands; a part of a piece's row as a row of its own
        if each in tasks or each in pieces:
            return _bare(tasks.get(each) or pieces[each])
        return _part_row(*parts[each])

    def its_own(hold: dict) -> bool:  # a command of a piece the close names: it runs no more once that piece closes
        row = pieces.get(hold.get("piece"))
        return row is not None and row["words"] in named and claims.plan_of(row) == claims.plan_of(hold)

    ask = {each: words.ACCEPT_ASK if each in pieces and each in large else words.CLOSE_ASK for each in named}
    items = [{**asked(each), ASK: ask[each]} for each in named]  # the reason stands once, above
    items += [
        _bare(each)
        for each in frame["claims"]
        if each not in tasks.values() and each["words"] not in named and under(each)
    ]
    return {
        "kind": CLOSE,
        "place": "",
        "title": title,
        "items": items,
        "holds": [each for each in frame["holds"] if under(each) or its_own(each)],
        "found": [each for each in frame.get(claims.FOUND, []) if under(each)],
        "reason": {**reason, "about": named, "kept": True},
    }


def taking(frame: dict, title: str, reason: dict, plan: str) -> dict:
    """A proposal built from the frame as it stands: every row, check and item found of a plan no approval here
    names, to take it on whole with one press. Nothing is asked of a row, and approving it writes nothing new to
    the frame: it ticks the plan as the person's here."""
    mine = claims.only(frame, plan)
    return {
        "kind": TAKE,
        "place": "",
        "title": title,
        "items": [_bare(each) for each in mine["claims"]],
        "holds": [{key: value for key, value in each.items() if key != "plan"} for each in mine["holds"]],
        "found": [{key: value for key, value in each.items() if key != "plan"} for each in mine.get(claims.FOUND, [])],
        "reason": {**reason, "about": list(dict.fromkeys(abouts(reason))), "kept": True},
        "plan": plan,
        BASE: amend_base(frame, plan, ()),
    }


def _parts(frame: dict) -> dict[str, tuple]:
    """Each part of a piece's row a close may name, by its words, as (its row, the part): closed, it is no longer read,
    and its piece stands by its other parts."""
    rows = [claim for claim in frame.get("claims", []) if claim.get("narrows") is None and claim.get("owner") == "work"]
    return {part["words"]: (row, part) for row in rows for part in (row.get("ledger") or {}).get("parts") or []}


def _part_of(row: dict, said: str) -> Optional[dict]:
    """The part of a piece's row in these words; None where it has none."""
    return next((part for part in (row.get("ledger") or {}).get("parts") or [] if part["words"] == said), None)


def _pieces(frame: dict) -> dict[str, dict]:
    """Each piece's own row a close may name, by its words, whatever checks it: closed, it stands closed by the
    person, its commands run and count no more, and the task above no longer waits for it. So a plan whose pieces
    wait on commands, paused or never to be run, can still be closed and retire."""
    return {
        claim["words"]: claim
        for claim in frame.get("claims", [])
        if claim.get("narrows") is None and claim.get("owner") == "work"
    }


def _part_row(row: dict, part: dict) -> dict:
    """A part of a piece's row as the close shows it: a row of its own words that narrows its piece, its labels the
    part's."""
    return {
        "words": part["words"],
        "of": row["of"],
        "narrows": {"place": "", "words": row["words"]},
        "owner": "work",
        "step": None,
        "predicts": "fulfilled",
        LEDGER: {key: value for key, value in part.items() if key in ledger.LABELS},
    }


def _tasks(frame: dict, extras: bool = True) -> dict[str, dict]:
    """Each row of a frame a close may name, by its words: each task, and, with `extras`, each extra, a piece the
    person kept that rests on no task, as the picker numbers them both."""
    rows = [claim for claim in frame.get("claims", []) if claim.get("narrows") is None]
    tasks = [claim for claim in rows if claim.get("owner") == "parts"]
    under = {said for task in tasks for said in ledger.above_parts(frame, task)}
    kept = [claim for claim in rows if extras and claim.get("owner") == "work" and claim["words"] not in under]
    return {claim["words"]: claim for claim in [*tasks, *kept]}


def _bare(row: dict) -> dict:
    """A frame row as a proposal item: everything but the state the writer adds at approval."""
    return {key: value for key, value in row.items() if key not in ("state", "ground", "whose", "plan")}


def _closed_frame(frame: dict, proposal: dict) -> dict:
    """The frame with only the named task rows closed, after holding every row and check shown to the live frame."""
    if not close_stands(frame, proposal):
        raise Stale(words.AMEND_STALE)

    def ground(said: str) -> str:
        return (words.ACCEPTED if said in taken else words.RECOIL_DISMISSED).format(words=why)

    why = words.unseparated(proposal["reason"]["words"])
    named = set(abouts(proposal["reason"]))
    taken = {item["words"] for item in proposal["items"] if item.get(ASK) == words.ACCEPT_ASK}  # without a review
    return {
        **frame,
        "claims": [
            {**claim, "state": "rest", "ground": ground(claim["words"]), "whose": "person"}
            if claim["words"] in named
            else claim
            for claim in frame["claims"]
        ],
    }


def close_stands(frame: dict, proposal: dict) -> bool:
    """Whether every row, check and item found a close shows is in the frame just as it shows it."""
    held, parts = {each["words"]: each for each in frame["claims"]}, _parts(frame)

    def stands(item: dict) -> bool:  # as the live frame holds it: a row by its words, a part under its row
        shown = {k: v for k, v in item.items() if k != ASK}
        if item["words"] in held:
            return _bare(held[item["words"]]) == shown
        return item["words"] in parts and _part_row(*parts[item["words"]]) == shown

    return (
        all(stands(item) for item in proposal["items"])
        and all(each in frame["holds"] for each in proposal["holds"])
        and all(each in frame.get(claims.FOUND, []) for each in proposal.get("found", []))
    )


def closable(frame: dict, named: list) -> list[str]:
    """Those of the rows a close names that the frame still holds open, as another plan may have taken one out, or
    the person closed it, since the close was kept."""
    rows, parts = {**_tasks(frame), **_pieces(frame)}, _parts(frame)
    held = {**{said: row for said, (row, _) in parts.items()}, **rows}
    return [said for said in named if said in held and held[said]["state"] == "open"]


def settling(frame: dict, steps: list) -> dict:
    """A proposal built from the frame as it stands: each step nobody but the person can settle, as (its row, none, how
    it stands), with its own commands, and each row of a step nothing here can check, its words in the place of none.
    Each asks them one question, to accept a step no review could answer for or read without one, and any other to keep
    it closed as it stands; a yes to one closes that step, or that row alone, and moves nothing else. So does an
    addition of the plan's work, as a row of the step that made it: to keep it approved, or to do without a look for
    them that gave no answer."""
    items = [
        {**_bare(row), ASK: words.ACCEPT_ASK if how["state"] in ("unreviewed", "large", "unread") else words.CLOSE_ASK}
        if said is None
        else _added_row(row, said, how)
        if ADDITION in how
        else {**_part_row(row, _part_of(row, said)), ASK: words.CLOSE_ASK}
        for row, said, how in steps
    ]
    mine = {(how["plan"], row["words"]) for row, said, how in steps if said is None}
    return {
        "kind": SETTLE,
        "place": "",
        "title": SETTLE,
        "items": items,
        "holds": [_bare(each) for each in frame["holds"] if (claims.plan_of(each), each.get("piece")) in mine],
        "reason": None,
        ASKS: [how for _, _, how in steps],
    }


def _added_row(row: dict, said: str, how: dict) -> dict:
    asks = words.ACCEPT_ASK if how["state"] == "unreviewed" else words.ADDED_KEEP
    return {**_part_row(row, {"words": said, **ADDITION_LABELS}), ASK: asks}


def _answered(proposal: dict, items: list) -> list[tuple]:
    """Each item of an ask among those picked, with how it stood: the very ones, as two may read the same."""
    picked = {id(item) for item in items}
    return [(item, ask) for item, ask in zip(proposal["items"], proposal[ASKS]) if id(item) in picked]


def _settled_on(item: dict, ask: dict) -> str:
    """The ground a step the picker asked about is closed on at the person's yes: with no review where that is what
    they were asked, so it is never told as passed or closed; else as it stood."""
    ground = words.ACCEPTED if item[ASK] == words.ACCEPT_ASK else words.RECOIL_DISMISSED
    return ground.format(words=words.unseparated(ask["why"] or ask["told"][0]))


def _settled_frame(frame: dict, proposal: dict, items: list) -> dict:
    """The frame with each step of `items` closed by the person, one they closed since left as it is; refused where a
    step is not the one they were shown. A row of a step closes by its tick alone, the frame as it was, and so is an
    addition of its work approved."""
    held, asked = {claims.row_id("", row): row for row in frame["claims"]}, {}
    for item, ask in _answered(proposal, items):
        if ADDITION in ask:
            continue
        row, part = held.get(ask["step"]), None
        if row is not None and item["narrows"] is not None:
            part = _part_of(row, item["words"])
        now = None if row is None else _bare(row) if item["narrows"] is None else part and _part_row(row, part)
        if now != {key: said for key, said in item.items() if key != ASK}:
            raise Refused(words.CLOSE_STALE)
        if item["narrows"] is None:
            asked[ask["step"]] = item, ask

    def closed(row: dict) -> dict:
        found = asked.get(claims.row_id("", row))
        if found is None or row["state"] != "open":
            return row
        return {**row, "state": "rest", "ground": _settled_on(*found), "whose": "person"}

    return {**frame, "claims": [closed(row) for row in frame["claims"]]}


def _displace(frame: dict, proposal: dict, plan: str) -> None:
    """A plan proposed again with a reason, a reframe, set down into its root: each row, piece, check and item found
    there whose id the plan names again gives way to it, a piece by any part of it, with the rows put with it and its
    checks. So the reframed plan takes the place of what it lays out again, and the rest of the root stays: what it
    keeps as approved (`ledger.kept_by`) gives way to nothing, as no id of it is the plan's to name again."""
    ids = ledger.ids({"claims": proposal["items"], "holds": proposal["holds"], "found": proposal["found"]})
    own = claims.only(frame, plan)
    ids -= ledger.kept_by(own, proposal)

    def named(claim: dict) -> bool:
        labels = claim.get("ledger") or {}
        return labels.get("id") in ids or any(part["id"] in ids for part in labels.get("parts") or [])

    gone = {claim["words"] for claim in frame["claims"] if claims.plan_of(claim) == plan and named(claim)}
    frame["claims"] = [
        each
        for each in frame["claims"]
        if claims.plan_of(each) != plan
        or each["words"] not in gone
        and (each["narrows"] or {}).get("words") not in gone
    ]
    frame["holds"] = [
        each
        for each in frame["holds"]
        if claims.plan_of(each) != plan
        or (each.get("ledger") or {}).get("id") not in ids
        and each.get("piece") not in gone
    ]
    frame[claims.FOUND] = [
        each for each in frame.get(claims.FOUND) or [] if claims.plan_of(each) != plan or each["id"] not in ids
    ]


def _moved(frame: dict, proposal: dict, plan: str) -> Optional[dict]:
    """A row the plan laid out again lays out in the words of a row of work it keeps (`ledger.kept_by`) is that row:
    it stands once, under the plan's task, so the step it came from loses it and keeps every other row and command,
    its step's lines less the words gone. A step left with no row and no command leaves, given as the file kept beside
    the frame, so the picker asks to leave it out; none where nothing moved. The joined plan of a frame an earlier
    release wrote loses only what the new plan names by its ids (`_displace`)."""
    if plan == "":
        return None
    own = claims.only(frame, plan)
    kept = ledger.kept_by(own, proposal)
    said = {part["words"] for item in proposal["items"] for part in (item.get(LEDGER) or {}).get("parts") or []}
    commanded = {hold.get("piece") for hold in own["holds"]}
    rows, gone = [], []
    for claim in frame["claims"]:
        parts = (claim.get(LEDGER) or {}).get("parts") or []
        stays = [part for part in parts if part["words"] not in said]
        if claims.plan_of(claim) != plan or len(stays) == len(parts) or not any(p.get("id") in kept for p in parts):
            rows.append(claim)
        elif not stays and claim["words"] not in commanded:
            gone.append(claim)
        else:
            lines = [line for line in (claim["step"] or {}).get("lines") or [] if line not in said]
            step = ledger.made_step(claim["words"], lines) if lines else None
            rows.append({**claim, "step": step, LEDGER: {**claim[LEDGER], "parts": stays}})
    if len(rows) == len(frame["claims"]) and rows == frame["claims"]:
        return None
    frame["claims"] = rows
    return {**own, "claims": gone, "holds": [], claims.FOUND: []} if gone else None


def _dismissed(proposal: dict) -> dict:
    """The task a plan proposed again is about, kept as it stands, by its words with the ground it is closed on: the
    picker asked the person whether to dismiss the mismatch, and is approved only once they said yes."""
    reason = proposal["reason"]
    if reason is None or not reason.get("kept"):
        return {}
    kept = [item for item in proposal["items"] if item["owner"] == "parts" and item["words"] in abouts(reason)]
    return {each["words"]: words.RECOIL_DISMISSED.format(words=words.unseparated(reason["words"])) for each in kept}


def _risks(proposal: dict) -> set:
    """The pieces the person closes as they approve a proposal of pieces, by their words: each whose parts are all
    unknowns that need no opening, with no command of its own. The picker asked them to take each part as a risk,
    and is approved only once they said yes to every one."""
    known = {each["id"]: each for each in proposal[LEDGER]["items"]}
    commanded = {hold.get("piece") for hold in proposal["holds"]}
    found = set()
    for item in proposal["items"]:
        parts = (item.get(LEDGER) or {}).get("parts") or []
        unknowns = [known.get(part["id"]) or {} for part in parts]
        if (
            parts
            and item["words"] not in commanded
            and all(each.get("role") == "unknown" and not each.get("opening") for each in unknowns)
        ):
            found.add(item["words"])
    return found


def _form(proposal) -> None:
    built = isinstance(proposal, dict) and proposal.get("kind") == "piece"
    closing = isinstance(proposal, dict) and proposal.get("kind") == CLOSE
    taking = isinstance(proposal, dict) and proposal.get("kind") == TAKE
    settling = isinstance(proposal, dict) and proposal.get("kind") == SETTLE
    more = PIECE_KEYS if built else (ASKS,) if settling else (claims.FOUND,) if closing or taking else ()
    maybe = (AMEND, SPLIT) if built else (BASE,) if taking else ()  # a take-on an earlier build kept has no base
    claims.keys_of(proposal, words.PROPOSAL_ITSELF, KEYS + more, ("id", "plan", *maybe))
    claims.need(proposal["kind"] in KINDS, "kind", "kind", proposal["kind"])
    claims.need(claims.is_place(proposal["place"]), "place", "place", proposal["place"])
    claims.need(proposal["place"] == "", "place", "piece-root", proposal["place"])  # flat work: a piece at the root
    if "plan" in proposal and proposal["plan"] != "":  # the joined plan, of a frame an earlier release wrote, is ""
        claims.one_line(proposal["plan"], "plan")
    claims.one_line(proposal["title"], "title")
    claims.need(
        isinstance(proposal["items"], list) and len(proposal["items"]) > 0, "items", "claims", proposal["items"]
    )
    _items(proposal["items"], "items", proposal["place"])
    _holds(proposal["holds"], "holds")
    if settling:
        _settle_form(proposal)
    if proposal["reason"] is not None:  # held to its form before the build reads it
        claims.keys_of(proposal["reason"], "reason", ("words", "about"), ("kept",))
        claims.need(
            proposal["reason"].get("kept", True) is True, "reason.kept", "kept-true", proposal["reason"].get("kept")
        )
        claims.reason_line(proposal["reason"]["words"], "reason.words")
        if closing or taking:
            claims.need(len(abouts(proposal["reason"])) > 0, "reason.about", "lines", proposal["reason"]["about"])
            for each in abouts(proposal["reason"]):
                claims.one_line(each, "reason.about")
        else:  # a plan laid out again names one row, or several of one plan
            for each in abouts(proposal["reason"]) or [proposal["reason"]["about"]]:
                claims.one_line(each, "reason.about")
        if closing:
            _close_form(proposal)
        if taking:
            _take_form(proposal)
    elif closing or taking:
        raise claims.Unformed("reason", "keys", proposal["reason"], (("words", "about"), ("kept",)))
    if built:
        _piece(proposal)
    if AMEND in proposal:  # an amend: the checks it changes, the plan it is laid out again under, and that plan's base
        _amend_form(proposal[AMEND])
        claims.need("plan" in proposal, "plan", "line", proposal.get("plan"))
    if SPLIT in proposal:  # the one step its reason is about, which its new steps take the place of
        claims.one_line(proposal[SPLIT], SPLIT)
        claims.need(
            "plan" in proposal and abouts(proposal["reason"]) == [proposal[SPLIT]], SPLIT, "line", proposal[SPLIT]
        )


def _amend_form(mark) -> None:
    """What an amend keeps, in this release's form or, of its one change, in that of the release before."""
    if isinstance(mark, dict) and CHANGES not in mark:
        claims.keys_of(mark, AMEND, AMEND_KEYS)
        for key in AMEND_KEYS:
            claims.one_line(mark[key], f"{AMEND}.{key}")
        return
    claims.keys_of(mark, AMEND, ("base", CHANGES))
    claims.one_line(mark["base"], f"{AMEND}.base")
    held = mark[CHANGES]
    claims.need(isinstance(held, list) and len(held) > 0, f"{AMEND}.{CHANGES}", "claims", held)
    for n, change in enumerate(mark[CHANGES]):
        at = f"{AMEND}.{CHANGES}[{n}]"
        claims.keys_of(change, at, CHANGE_KEYS)
        for key in ("target", "replaces", "by", "piece", "how", ASK):
            claims.one_line(change[key], f"{at}.{key}")
        claims.need(change["now"] is None or claims.is_text(change["now"]), f"{at}.now", "line", change["now"])
        for key in ("reason", "why"):
            claims.reason_line(change[key], f"{at}.{key}")
        for key in ("was", "before"):
            claims.need(isinstance(change[key], list), f"{at}.{key}", "list", change[key])
            for said in change[key]:
                claims.reason_line(said, f"{at}.{key}")


def _close_form(proposal: dict) -> None:
    """A closing proposal asks one question on each task or extra it names, and carries every other row as it
    stands: no other task, and no question elsewhere."""
    named = abouts(proposal["reason"])
    tasks = [
        item for item in proposal["items"] if ASK in item or (item["owner"] == "parts" and item["narrows"] is None)
    ]
    claims.need([item["words"] for item in tasks] == named, "items", "claims", [item["words"] for item in tasks])
    for item in tasks:
        claims.need(
            item.get(ASK) in (words.CLOSE_ASK, words.ACCEPT_ASK), f"items.{item['words']}.{ASK}", "line", item.get(ASK)
        )
    _found_form(proposal)


def _take_form(proposal: dict) -> None:
    """A take-on carries its plan's rows as they stand and asks nothing of them, so one press takes it on."""
    claims.need("plan" in proposal, "plan", "line", proposal.get("plan"))
    for item in proposal["items"]:
        claims.need(ASK not in item, f"items.{item['words']}.{ASK}", "line", item.get(ASK))
    _found_form(proposal)


def _settle_form(proposal: dict) -> None:
    """What the picker asks by itself: a question on each step, how that step stood beside it, and no reason, as it
    stands with each."""
    claims.need(proposal["reason"] is None, "reason", "line", proposal["reason"])
    asks = proposal[ASKS]
    claims.need(isinstance(asks, list) and len(asks) == len(proposal["items"]), ASKS, "list", asks)
    for n, (item, ask) in enumerate(zip(proposal["items"], asks)):
        at = f"{ASKS}[{n}]"
        asked = (words.CLOSE_ASK, words.ACCEPT_ASK, words.ADDED_KEEP)
        claims.need(item.get(ASK) in asked, f"items[{n}].{ASK}", "line", item.get(ASK))
        claims.keys_of(ask, at, ASKED_KEYS, (ADDITION, AGREED))
        for key in (ADDITION, AGREED):
            claims.need((key in ask) == (ADDITION in ask), f"{at}.{key}", "line", ask.get(key))
            claims.one_line(ask.get(key, "none"), f"{at}.{key}")
        for key in ("step", "state", *(key for key in ("why", "address") if ask[key] is not None)):
            claims.reason_line(ask[key], f"{at}.{key}")  # the tool's own words, whose separator stands in them
        claims.need(isinstance(ask["plan"], str), f"{at}.plan", "line", ask["plan"])
        claims.need(isinstance(ask["told"], list) and len(ask["told"]) > 0, f"{at}.told", "lines", ask["told"])
        for each in ask["told"]:
            claims.reason_line(each, f"{at}.told")


def _found_form(proposal: dict) -> None:
    """The items found a proposal built from the frame carries, each in a ledger's form."""
    found = proposal.get(claims.FOUND, [])
    claims.need(isinstance(found, list), claims.FOUND, "list", found)
    for n, each in enumerate(found):
        claims.keys_of(each, f"{claims.FOUND}[{n}]", ledger.FOUND_KEYS, ledger.FOUND_MAYBE)
        ledger.labels(each, f"{claims.FOUND}[{n}]")


def _items(items: list, where: str, place: str) -> None:
    for n, item in enumerate(items):
        claims.keys_of(item, f"{where}[{n}]", ITEM_KEYS + (LEDGER,), (ASK,))  # every row keeps its labels
        claims.check_claim(_claim(item), f"{where}[{n}]", place)
        if item.get(ASK) is not None:  # the session's own question to the person, shown under the row
            claims.one_line(item[ASK], f"{where}[{n}].{ASK}")


def _holds(holds, where: str) -> None:
    claims.need(isinstance(holds, list), where, "list", holds)
    for n, hold in enumerate(holds):
        claims.check_hold(hold, f"{where}[{n}]")


def _piece(proposal: dict) -> None:
    """A proposal of pieces is what its ledger builds, every row, check and item found, and nothing else; so no
    session writes one, and none is kept that a ledger in its form did not make. The pairs of facts a release before
    saved with its parts are no part of the comparison."""
    ledger.form(proposal["ledger"])
    later = ledger.left(proposal["found"])
    built = ledger.build(proposal["ledger"], proposal["title"], proposal["reason"], later)
    claims.need(
        [ledger.unpaired(item) for item in proposal["items"]] == built["items"], "items", "built", proposal["items"]
    )
    for key in ("holds", "found"):
        claims.need(proposal[key] == built[key], key, "built", proposal[key])
