"""What a plan's work added beyond what the person approved of that plan, apart from whether each of its tasks is
done: once every step of it stands, one call of its own asks a reviewer for it, beside the plan's approved words. It
goes by what the person said yes to there and by nothing else. What it finds is told beside the tasks for as long as it
holds. No task and no step changes by it, but a plan whose tasks passed stays open while one is left that the person
did not agree to."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import NamedTuple, Optional

from frameloop import (
    approval,
    claims,
    finish,
    hooks,
    intent,
    lens,
    machine,
    now,
    piece,
    review,
    router,
    screen,
    settle,
    steps,
    watch,
    whole,
    words,
    work,
)

MOST = 5  # the additions one answer may name
UNSENT = (intent.TEST, intent.DOC)  # why a file is left out of every review
FINDING = {
    "type": "object",
    "additionalProperties": False,
    "required": ["lines", "sentence"],
    "properties": {"lines": {"type": "array", "items": {"type": "integer"}}, "sentence": {"type": "string"}},
}
ANSWER = {
    "type": "object",
    "additionalProperties": False,
    "required": ["added"],
    "properties": {"added": {"type": "array", "maxItems": MOST, "items": FINDING}},
}


# What the person said yes to.


class Row(NamedTuple):
    """One thing of a plan the person said yes to: its words, the step it belongs to by its claim id, None for a task,
    and the command that shows it, None where none does."""

    words: str
    step: Optional[str]
    command: Optional[str] = None


def approved(seen: hooks.Seen, plan: str) -> list[Row]:
    """What the person approved of one plan, as it stands now: each task, step and row of it, an agreed extra and a
    row a command checks as much as any other, and one they closed as it stands. Only what allows something counts. A
    risk they took says that they know of it and what was found says what is, so neither asks for any of it, nor does
    a path rule, which keeps things as they are. What was left for later stands among what was found. A row taken out
    of the plan is in the frame no more, a row another hand wrote or changed there bears no tick of theirs, and
    another plan's rows are none of this one's."""
    frame, found = seen.tree.frames[""], []
    mine = [row for row in frame["claims"] if claims.plan_of(row) == plan]
    named = {row["words"]: claims.row_id("", row) for row in mine if claims.piece_of(frame, row) == row["words"]}
    for row in mine:
        if row.get("ground") == words.RISK_TAKEN or not approval.claim_is_persons(seen.ticks, "", frame, row):
            continue
        step = named.get(claims.piece_of(frame, row))
        parts = (row.get("ledger") or {}).get("parts") or []
        found += [Row(row["words"], step), *(Row(part["words"], step) for part in parts if not _risk(part))]
    for hold in frame["holds"]:
        if claims.plan_of(hold) == plan and "command" in hold and approval.hold_is_persons(seen.ticks, "", hold):
            step = hold["piece"] if "piece" in hold else hold["contract"]["provider"]
            found.append(Row(hold["words"], named.get(step), hold["command"]))
    return found


def _risk(part: dict) -> bool:
    return part.get("role") == "unknown" and part.get("check") is None


class Told(NamedTuple):
    """The approved words as the reviewer gets them: those that are `sent`, and the step of each that is not, by a name
    that holds nothing of it."""

    sent: tuple
    kept: tuple


def _told(seen: hooks.Seen, rows: list) -> Told:
    """The approved descriptions, each once. One that holds a secret, or a command of the plan as it is run, is kept
    back whole, as neither may reach a reviewer."""
    runs = {row.command for row in rows if row.command is not None}
    back = [row for row in rows if _private(row.words, runs)]
    sent = dict.fromkeys(row.words for row in rows if not _private(row.words, runs))
    return Told(tuple(sent), tuple(dict.fromkeys(_named(seen, row.step, runs) for row in back)))


def _private(said: str, runs: set) -> bool:
    plain = " ".join(said.split())
    quoted = (re.escape(" ".join(run.split())) for run in runs)
    return screen.secret_in(said) is not None or any(re.search(rf"(?<!\w){run}(?!\w)", plain) for run in quoted)


def _named(seen: hooks.Seen, step: Optional[str], runs: set) -> str:
    """A step as a record may name it: by its words, or by its id's beginning where those may not be told."""
    if step is None:
        return words.ADDED["task"]
    rows = [*seen.tree.frames[""]["claims"], *claims.dropped_rows(seen.project, seen.tree.frames[""]).values()]
    said = next((row["words"] for row in rows if claims.row_id("", row) == step), "")
    return said if said and not _private(said, runs) else step[:6]


# What it is asked beside.


class Look(NamedTuple):
    """One plan's work to be asked about: the address of the plan's approved words and its steps' work, the approved
    words as the reviewer gets them, its steps a review reads as `whole.Look` has them, and those its commands alone
    check, whose code goes to nobody."""

    plan: str
    address: str
    told: Told
    work: whole.Look
    alone: frozenset

    def name(self) -> str:
        return review.name_of(review.Step(self.plan, "", self.address, ()))


def near(seen: hooks.Seen) -> bool:
    """Whether some plan may be at its end with nothing kept of what its work added, at a look that reads no more work:
    only then is the frame looked at whole once more."""
    return bool(_ending(seen))


def _ending(seen: hooks.Seen) -> list[str]:
    """The plans with work each step of which was declared done or needs no done, where the check and Scope are on: one
    with extras alone too, and one that finished since with nothing kept of it, as where the person's own answer ended
    it. None that a release that asked nothing of the kind ended."""
    frame = seen.tree.frames.get("")
    if not seen.on or seen.snap is None or frame is None or not seen.pieces:
        return []
    ticks, held, found = machine.lenses(seen.where), work.chain(seen.project, seen.where), []
    for plan in sorted(claims.plans(frame)):
        rows = [row for row in whole._steps(frame, plan) if row["narrows"] is None]
        if lens.SCOPE not in lens.ticked(ticks, plan) or not any(_turns(held, row) for row in rows):
            continue
        if not all(row["state"] != "open" or whole._ended(seen, held, row) for row in rows):
            continue
        over = seen.tree.over.get(plan)  # asked about once, whatever its files became since
        if not whole._older(seen, held, plan) and not (over and ("added" in over or _any(seen.where, plan))):
            found.append(plan)
    return found


def _turns(held: work.Chain, row: dict) -> list:
    return piece.turns(held, claims.row_id("", row))


def _records(where: Path, plan: str) -> list[dict]:
    """What was kept of a plan's additions, whichever work it was about."""
    held = (review.kept(where, plan, path.stem) for path in sorted(review._kept_in(where, plan).glob("*.json")))
    return [record for record in held if record is not None and "added" in record]


def _any(where: Path, plan: str) -> bool:
    return any(_settled(record) for record in _records(where, plan))


def _settled(record: Optional[dict]) -> bool:
    """Whether nothing more is to be asked: an answer is kept, or why there is none, but for want of time or a stop."""
    return record is not None and "added" in record and record["why"] not in review.LATER


def _todo(seen: hooks.Seen, going: set, stays: frozenset) -> list[Look]:
    """What is still to be asked of the plans the agent is done with: none of `going`, something of which goes back to
    it, and in the others a step of `stays`, which did not pass and goes back no more, is left as it is."""
    frame = seen.tree.frames.get("")
    over = [plan for plan in _ending(seen) if plan not in going and whole.due(seen, frame, plan, stays)]
    looks = [look for plan in over if (look := _look(seen, plan)) is not None]
    return [look for look in looks if not _settled(review.kept(seen.where, look.plan, look.address))]


def _look(seen: hooks.Seen, plan: str) -> Optional[Look]:
    """What a plan's work and approval are to be asked about as they stand; None where no step of it changed any."""
    frame, held = seen.tree.frames[""], work.chain(seen.project, seen.where)
    stood = whole.stood(seen, frame, held, plan, {})
    if not stood.order:
        return None
    alone = _alone(seen, held, plan)
    order = {cid: at for cid, at in stood.order.items() if cid not in alone}
    told = _told(seen, approved(seen, plan))
    address = claims.digest("added", plan, sorted(order.items()), sorted(told.sent), sorted(told.kept))
    return Look(plan, address, told, stood._replace(order=order), alone)


def _alone(seen: hooks.Seen, held: work.Chain, plan: Optional[str] = None) -> frozenset:
    """The steps that commands alone check and that changed any work, by claim id: of one plan, those it was laid out
    without since too, or of every plan of the frame."""
    frame = seen.tree.frames[""]
    rows = {claims.row_id("", row): row for row in frame["claims"] if claims.piece_of(frame, row) == row["words"]}
    rows.update(claims.dropped_rows(seen.project, frame))
    mine = [cid for cid, row in rows.items() if plan in (None, claims.plan_of(row)) and not steps.part_claims(row)]
    return frozenset(cid for cid in mine if piece.turns(held, cid))


class Theirs(NamedTuple):
    """The code of the steps that commands alone check: by path the lines each put in, None for a file any line of
    which may be theirs, and `every` where that is so of all; and those of them that changed code."""

    lines: dict
    every: bool
    coded: frozenset

    def holds(self, path: str, line: str) -> bool:
        """Whether a line may be code of theirs; one of signs alone, as a bracket, tells nothing."""
        held = self.lines.get(path, ())
        return re.search(r"\w", line) is not None and (self.every or held is None or line.strip() in held)


def _theirs(seen: hooks.Seen) -> Theirs:
    """The code no review reads, of every plan of the frame, as it is to stand in no line around a change either. What
    cannot be shown whole, as a change too large or with a secret in it, is taken as anywhere it may be."""
    project, where = seen.project, seen.where
    held, lines, every, coded = work.chain(project, where), {}, False, set()
    for cid in _alone(seen, held):
        try:
            text, left = review.change(project, where, review.spans(project, where, held, cid))
        except (review.Large, work.GitFailed):
            every, coded = True, coded | {cid}
            continue
        for path, sign, line in _lines(review.numbered(text)[0]):
            if sign == "+" and lines.setdefault(path, set()) is not None:
                lines[path].add(line.strip())
        lines.update({path: None for path, why in left.items() if why == "secret"})
        if text or any(why not in UNSENT for why in left.values()):
            coded.add(cid)
    return Theirs(lines, every, frozenset(coded))


def _lines(text: str) -> list[tuple]:
    """Each numbered line of a change in its order, as (its path, whether it was put in or taken out, its text)."""
    marked = [(lens.NUMBERED.match(line), line) for line in text.split("\n")]
    marked = [(mark[1], line[mark.end() :]) for mark, line in marked if mark]
    return [(at.rpartition(":")[0], *each) for at, each in zip(lens.places(text), marked)]


def _less(text: str, theirs: Theirs) -> str:
    """The change with each line around it, and each one it took out, that is code of theirs hidden in its place."""
    found, path = [], ""
    for line in text.split("\n"):
        mark, named = lens.NUMBERED.match(line), lens.NAMED.fullmatch(line)
        if mark or line.startswith(" "):
            lead = line[: mark.end()] if mark else " "
            if (mark is None or mark[1] == "-") and theirs.holds(path, line[len(lead) :]):
                line = lead + words.ADDED_HIDDEN
        elif named:
            path = named[1]
        found.append(line)
    return "\n".join(found)


# The call.


def ask(seen: hooks.Seen, going: set, stays: frozenset, event: dict, deadline: float) -> list[tuple]:
    """Each plan the agent is done with asked about once (`_todo`), under the reviews' own lock, and what came of it
    kept: for each call what it took and who answered (`whole.took`). Where the lock cannot be had in time nothing is
    kept, and the next turn's end asks while the plan is in the frame. Before each call its record says that none
    answered yet, so a turn's end cut short leaves the plan waiting for it. A call that breaks is kept with what broke,
    as it is not worth that end."""
    spent = []
    try:
        with (
            machine.waited(seen.where, machine.READING_LOCK, deadline - review.SPARE_SECONDS, now.waiting),
            watch.event(),
        ):
            due = _todo(seen, going, stays)
            for n, look in enumerate(due, 1):
                now.doing(words.now_review(n, len(due)))
                _keep(seen, look, {"why": words.NO_TIME})
                try:
                    found, took = _ask(seen, look, event, deadline)
                except Exception as broke:
                    why = words.REVIEW_BROKEN.format(error=type(broke).__name__)
                    found, took = {"why": why, "cause": review.ASKED}, None
                spent += [took] if took is not None else []
                _keep(seen, look, found)
    except (machine.Locked, machine.Linked):
        pass
    return spent


def request(rows: tuple, text: str) -> dict:
    """What the reviewer is asked: the approved words, each under an id, and the numbered change, with no word of the
    session's, of a command or of anything the person did not approve."""
    data = {"approved": [{"id": f"A{n}", "item": said} for n, said in enumerate(rows, 1)], "patch": text}
    return {
        "instructions": words.ADDED_ASK,
        "prompt": json.dumps(data, ensure_ascii=False, separators=(",", ":"), sort_keys=True),
        "schema": {
            "type": "object",
            "additionalProperties": False,
            "required": ["lenses"],
            "properties": {"lenses": ANSWER},
        },
        "max_output_tokens": 1000 + lens.MORE_TOKENS * MOST,
    }


def _ask(seen: hooks.Seen, look: Look, event: dict, deadline: float) -> tuple[dict, Optional[tuple]]:
    """One plan asked about: what its record keeps, with why it says nothing where it does, and what the call took with
    who answered, None where none was made. The very same words beside the very same lines keep the answer they had."""
    where, theirs = seen.where, _theirs(seen)
    runs = {row.command for row in approved(seen, look.plan) if row.command is not None}
    kept = {"unread": sorted(_named(seen, cid, runs) for cid in look.alone & theirs.coded), "left": {}}
    kept["kept"] = list(look.told.kept)
    if not look.work.order:
        return {**kept, "why": words.ADDED_ALONE if kept["unread"] else words.REVIEW_NO_CODE}, None
    text, _, why, kept["left"] = whole._shown(seen, look.work, look.alone)
    if why is not None:
        return {**kept, "why": why}, None
    text = _less(text, theirs)
    kept["patch"] = hashlib.sha256(text.encode("utf-8")).hexdigest()
    kept["asked"] = claims.digest(sorted(look.told.sent), sorted(look.told.kept), kept["patch"])
    before = (each for each in _records(where, look.plan) if each.get("asked") == kept["asked"] and _settled(each))
    had = next(before, None)
    if had is not None:
        return {**had, **kept}, None
    sent = request(look.told.sent, text)
    secret = review._secret(sent)
    if secret:
        return {**kept, "why": words.secret(secret)}, None
    named = machine.arranged(where)[0][router.ROLE]  # read as each review is asked
    spent, late = review._asked(where, sent, review.reviewer(event), deadline, named)
    said, why = spent.pop("found", None), late or spent.pop("why", None)
    took = whole.took(spent, words.reviewed_by({**spent, "why": why}, named))
    spent = {name: each for name, each in spent.items() if name not in ("answers", "instead")}
    if why is not None:
        return {**spent, **kept, "why": why, "cause": review.ASKED}, took
    found, formed = _found(said, text, not look.told.kept)
    unnamed = {} if formed else {"why": words.ADDED_UNNAMED, "cause": review.ASKED}
    return {**spent, **kept, "added": found, **unnamed}, took


def _found(said, text: str, certain: bool) -> tuple[list, bool]:
    """The additions an answer names, each with its sentence, the lines the plan put in that it cites and where they
    are, `certain` or not; and whether each one it names cites such a line."""
    held, numbered, found, formed = said.get("added") if isinstance(said, dict) else None, _lines(text), [], True
    at = lens.places(text)
    for each in held if isinstance(held, list) else [None]:
        each = each if isinstance(each, dict) else {}
        cited = [n for n in each.get("lines") or () if type(n) is int and 0 < n <= len(numbered)]
        put = [n for n in dict.fromkeys(cited) if numbered[n - 1][1] == "+"]
        sentence = " ".join(str(each.get("sentence") or "").split())
        one = {"sentence": sentence, "lines": put, "at": [at[n - 1] for n in put], "certain": certain}
        if not put or not sentence:
            formed = False
        elif one not in found:
            found.append(one)
    return found, formed


# What keeps a plan open.


class Left(NamedTuple):
    """An addition that keeps its plan open: the plan, the address of the work it was found in, its `id`, which no other
    has though it reads the same, and the addition as its record holds it."""

    plan: str
    address: str
    id: str
    one: dict

    def key(self) -> str:
        return f"{self.plan}/{self.id}"


def left(seen: hooks.Seen) -> list[Left]:
    """Each addition the reviewer is certain of in a plan nothing else keeps from passing, but the person's word on a
    row nothing here can check. None beside work that is still to be mended, or that stays failed."""
    found, ending = [], set(_ending(seen)) if seen.tree.frames.get("") is not None else set()
    for plan in sorted(_over(seen) & ending if ending else ()):
        found += _certain(plan, _now(seen, plan))
    return found


def ways(seen: hooks.Seen, keys: set) -> dict:
    """By its id, each addition left that the agent is sent back for, by its key: the handle it is named by, and that
    of each step that made a line of it, as its work has them now."""
    some = [each for each in left(seen) if each.key() in keys]
    short, named = steps.shortest({each.id for each in some}), steps.handles(seen.tree)
    owners = piece.owners_at(seen.project, seen.where, seen.snap) if some else None
    return {each.id: (short[each.id], _of(owners or {}, named, each.one["at"])) for each in some}


def _of(owners: dict, named: dict, at: list) -> list[str]:
    """The handles of the steps that made the lines at these places, each once, in their order."""
    found = []
    for path, _, line in (each.rpartition(":") for each in at):
        tags = owners.get(path)
        whole_ = isinstance(tags, work.Whole)
        found.append(named.get(("", tags.by if whole_ else dict(enumerate(tags or (), 1)).get(int(line)))))
    return list(dict.fromkeys(filter(None, found)))


def holding(seen: hooks.Seen, plans: set) -> set:
    """Those of the plans, each of whose work is over, that wait for what it added: while the look for it is to come or
    gave no answer, or an addition is left. One the person ended by closing what was open waits for no look that had
    not begun, as they took its work as it stands."""
    return {plan for plan in plans.intersection(_ending(seen)) if _waits(seen, plan)}


def _waits(seen: hooks.Seen, plan: str) -> bool:
    look = _look(seen, plan)
    if look is None:
        return False
    record = review.kept(seen.where, plan, look.address)
    if record is None:
        return not _closed(seen, plan)
    return not _settled(record) or record.get("cause") == review.ASKED or bool(_certain(plan, record))


def _closed(seen: hooks.Seen, plan: str) -> bool:
    """Whether the person closed a task, a step or a row of a plan as it stands; a risk they took is none."""
    mine = [row for row in seen.tree.frames[""]["claims"] if claims.plan_of(row) == plan]
    parts = (seen.pieces.get(("", claims.row_id("", row))) for row in mine)
    settled = [row for row in mine if row["state"] == "rest"]
    return any(row["owner"] == "parts" or row.get("ground") != words.RISK_TAKEN for row in settled) or any(
        now.closed for now in parts if now is not None
    )


def _over(seen: hooks.Seen) -> set:
    """The plans whose work is over in the frame, but those that finished, and each that only a row asked at the end
    keeps from it."""
    return (hooks.over(seen) | {claims.plan_of(row) for row, *_ in settle.rows(seen)}) - set(seen.tree.over)


def _now(seen: hooks.Seen, plan: str) -> Optional[dict]:
    """What was kept of a plan for its work and approval as they stand now."""
    at = _address(seen, plan)
    return review.kept(seen.where, plan, at) if at is not None else None


def _certain(plan: str, record: Optional[dict]) -> list[Left]:
    return [
        Left(plan, record["address"], ident(plan, record, each), each)
        for each in (record or {}).get("added") or ()
        if each["certain"]
    ]


def ident(plan: str, record: dict, one: dict) -> str:
    """What an addition is known by, made as it is first found: of its plan, the work it was found in, its words and
    where it stands. So of two that read the same each has its own."""
    return one.get("id") or claims.digest("addition", plan, record["address"], one["sentence"], *one["at"])


# What is told of it.


class Standing(NamedTuple):
    """What the records say the work of one plan at its end added: its `record`, None while the answer is still to
    come; by path, why each file is `left` out of it, but tests and documents, which no review is ever sent; the paths
    that changed since it was asked, `moved`; the plan's name where the frame holds another, `named`; and the `ids` of
    its additions in their order."""

    plan: str
    record: Optional[dict]
    left: dict
    moved: frozenset
    named: Optional[str]
    ids: tuple = ()


def due(seen: hooks.Seen, going: set, stays: frozenset) -> set:
    """The plans whose work is still to be asked about as it stands now (`_todo`)."""
    return {look.plan for look in _todo(seen, going, stays)}


def asked(seen: hooks.Seen, plan: str) -> Optional[str]:
    """The address an answer about a plan is kept at for its work and approval as they stand now, None where none is:
    a finished plan is told by it from then on, whatever its files become."""
    at = _address(seen, plan)
    return at if at is not None and _settled(review.kept(seen.where, plan, at)) else None


def _address(seen: hooks.Seen, plan: str) -> Optional[str]:
    look = _look(seen, plan) if seen.snap is not None and seen.pieces else None
    return look.address if look is not None else None


def standing(seen: hooks.Seen) -> list[Standing]:
    """What stands of each plan at its end. Of a finished one, what was found as it ended, until an approval takes it
    out of the frame; of any other, only what was asked of the very work and approval that stand now: so nothing of
    what was found before a repair, or before the person changed what they approved."""
    frame, over, found = seen.tree.frames.get(""), seen.tree.over, []
    ending = _ending(seen) if frame is not None else []
    for plan in sorted(claims.plans(frame)) if frame is not None else ():
        at = over.get(plan, {}).get("added")
        # one asked just now is noted with it only after its report, and with the check off what was found still stands
        if at is None and (plan in ending or plan in over or not seen.on):
            at = _address(seen, plan)
        record = review.kept(seen.where, plan, at) if at is not None else None
        if at is None or (record is None and not (plan in ending and _awaited(seen, frame, plan))):
            continue  # nothing was asked and none is to come now, or another hand took it out
        left = {path: why for path, why in (record or {"left": {}})["left"].items() if why not in UNSENT}
        named = _first(frame, plan) if len(claims.plans(frame)) > 1 else None
        ids = tuple(ident(plan, record, each) for each in (record or {}).get("added") or ())
        found.append(Standing(plan, record, left, _moved(seen, record), named, ids))
    return found


def _awaited(seen: hooks.Seen, frame: dict, plan: str) -> bool:
    """Whether the next turn's end asks about a plan nothing is kept of: never while a session still open was sent back
    for something of it, as it is asked about once that is over."""
    rows = hooks._recorded(seen.where)
    sent = [each for one in watch.still_open(seen.where) for each in finish._last(rows, one).get("sent") or ()]
    return whole.due(seen, frame, plan) and plan not in hooks._plans_named(seen, sent)


def _first(frame: dict, plan: str) -> str:
    """What a plan is known by: its first task, or its first step where it has extras alone."""
    mine = [row for row in frame["claims"] if claims.plan_of(row) == plan and row["narrows"] is None]
    return min(mine, key=lambda row: row["owner"] != "parts")["words"]


def _moved(seen: hooks.Seen, record: Optional[dict]) -> frozenset:
    """The files of the additions found that changed since; none where git cannot say."""
    paths = {at.rpartition(":")[0] for each in (record or {}).get("added") or () for at in each["at"]}
    if not paths or seen.snap is None:
        return frozenset()
    try:
        return paths & frozenset(work.changed(seen.project, seen.where, record["tree"], seen.snap))
    except work.GitFailed:
        return frozenset()


# The record.


def _keep(seen: hooks.Seen, look: Look, found: dict) -> None:
    """What came of it, kept beside the plan's reviews as a hook's own: the additions, None where nothing says what
    there is, with `why`, and with the `cause` of a review the person may do without where a call gave no answer; each
    step whose code went to nobody, `unread`; each file no reviewer was sent, with why; the steps an approved
    description of which was not sent, `kept`, never the description; and the snapshot asked about."""
    record = {"version": review.VERSION, "added": None, "why": None, "step": words.ADDED["step"], "rows": []}
    record.update({"unread": [], "left": {}, "kept": list(look.told.kept), **review._spent(None, None)})
    record.update({**found, "address": look.address, "tree": seen.snap})
    name = look.name()
    watch.kept(seen.where, (name,), lambda: machine.keep_json(seen.where / name, record), optional=True)
