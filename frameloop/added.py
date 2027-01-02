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
    earlier,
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
VERDICT = {  # on one found before, yes where it is an addition still
    "type": "object",
    "additionalProperties": False,
    "required": ["id", "lines", "sentence", "verdict", "item"],
    "properties": {
        "id": {"type": "string"},
        **FINDING["properties"],
        "verdict": {"type": "string", "enum": ["yes", "no"]},
        "item": {"type": "string"},
    },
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


def agreement(seen: hooks.Seen, plan: str) -> str:
    """What the person approved of one plan, each of its descriptions by a short digest."""
    return " ".join(sorted({_short(row.words) for row in approved(seen, plan)}))


def since(seen: hooks.Seen, plan: str, agreed: str) -> tuple:
    """The descriptions of one plan the person approved after this `agreement` with it."""
    known = agreed.split()
    return tuple(dict.fromkeys(row.words for row in approved(seen, plan) if _short(row.words) not in known))


def _short(said: str) -> str:
    return claims.digest("agreed", said)[:16]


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
    return [look for look in looks if _open(seen, look.plan, review.kept(seen.where, look.plan, look.address))]


def _open(seen: hooks.Seen, plan: str, record: Optional[dict]) -> bool:
    """Whether something is still to be asked of a plan beside the work of its record: all of it, or what the agent
    said of an addition since."""
    return not _settled(record) or bool(earlier.unread(seen, plan, record))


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
    kept, and the next turn's end asks while the plan is in the frame. Before the first call beside some work its
    record says that none answered yet, so a turn's end cut short leaves the plan waiting for it. A call that breaks is
    kept with what broke, as it is not worth that end."""
    spent = []
    try:
        with (
            machine.waited(seen.where, machine.READING_LOCK, deadline - review.SPARE_SECONDS, now.waiting),
            watch.event(),
        ):
            due = _todo(seen, going, stays)
            for n, look in enumerate(due, 1):
                now.doing(words.now_review(n, len(due)))
                record, known = review.kept(seen.where, look.plan, look.address), earlier.still(seen, look.plan)
                if not _settled(record):
                    record = None
                    _keep(seen, look, {"added": _stood(known), "why": words.NO_TIME})
                try:
                    found, took = _ask(seen, look, record, known, event, deadline)
                except Exception as broke:
                    why = words.REVIEW_BROKEN.format(error=type(broke).__name__)
                    found, took = _unanswered(seen, look.plan, record, known, why), None
                spent += [took] if took is not None else []
                _keep(seen, look, found)
    except (machine.Locked, machine.Linked):
        pass
    return spent


def request(rows: tuple, text: str, before: tuple = (), alone: bool = False, agreed: tuple = ()) -> dict:
    """What the reviewer is asked: the approved words, each under an id, and the numbered change, with no word of the
    session's, of a command or of anything the person did not approve. An addition they `agreed` to is an item too,
    with the lines it allows. Beside them each addition found `before` whose code still stands, as `_entry` has it, for
    a verdict of its own; with `alone`, that is all that is asked."""
    items = [*({"item": said} for said in rows), *agreed]
    data = {"approved": [{"id": f"A{n}", **each} for n, each in enumerate(items, 1)], "patch": text}
    asks, some = words.ADDED_ASK, ANSWER["properties"]
    if before:
        data["earlier"] = [{"id": f"E{n}", **each} for n, each in enumerate(before, 1)]
        asks = words.ADDED_AGAIN if alone else f"{asks} {words.ADDED_EARLIER}"
        asks = f"{asks} {words.ADDED_BEFORE}"
        asks = f"{asks} {words.ADDED_REFUSED}" if any("refused" in each for each in before) else asks
        some = {**({} if alone else some), "earlier": {"type": "array", "items": VERDICT}}
    asks = f"{asks} {words.ADDED_AGREED}" if agreed else asks
    return {
        "instructions": asks,
        "prompt": json.dumps(data, ensure_ascii=False, separators=(",", ":"), sort_keys=True),
        "schema": {
            "type": "object",
            "additionalProperties": False,
            "required": ["lenses"],
            "properties": {"lenses": {**ANSWER, "required": [*some], "properties": some}},
        },
        "max_output_tokens": 1000 + lens.MORE_TOKENS * (MOST + len(before)),
    }


def _ask(
    seen: hooks.Seen, look: Look, record: Optional[dict], known: list, event: dict, deadline: float
) -> tuple[dict, Optional[tuple]]:
    """One plan asked about: what its record keeps, with why it says nothing where it does, and what the call took with
    who answered, None where none was made. The very same words beside the very same lines keep the answer they had, as
    the `record` there does, and then only what the agent said of an addition since is asked about. Each of those
    `known` from before stands as it was found wherever nobody can judge it."""
    where, theirs = seen.where, _theirs(seen)
    runs = {row.command for row in approved(seen, look.plan) if row.command is not None}
    kept = {"unread": sorted(_named(seen, cid, runs) for cid in look.alone & theirs.coded), "left": {}}
    kept["kept"] = list(look.told.kept)
    stood = {"added": _stood(known)}
    if not look.work.order:
        return {**kept, **stood, "why": words.ADDED_ALONE if kept["unread"] else words.REVIEW_NO_CODE}, None
    text, _, why, kept["left"] = whole._shown(seen, look.work, look.alone)
    if why is not None:
        return {**kept, **stood, "why": why}, None
    text = _less(text, theirs)
    kept["patch"] = hashlib.sha256(text.encode("utf-8")).hexdigest()
    kept["asked"] = claims.digest(sorted(look.told.sent), sorted(look.told.kept), kept["patch"])
    before = (each for each in _records(where, look.plan) if each.get("asked") == kept["asked"] and _settled(each))
    had = record or next(before, None)
    if had is not None:
        had = {**had, **kept, **_as_now(look.plan, had, known)}
        return _ask_again(seen, look, had, known, text, event, deadline)
    called = _call(seen, look, known, text, False, event, deadline)
    if called.why is not None:
        asked = {"cause": review.ASKED} if called.took is not None and called.why not in review.LATER else {}
        return {**called.spent, **kept, **stood, **asked, "why": called.why}, called.took
    return {**called.spent, **kept, **_judged(seen, look, known, called, text)}, called.took


def _as_now(plan: str, record: dict, known: list) -> dict:
    """The additions of a record, each by its id where it stands now, as those `known` from before tell. One that the
    person said no to since is needed by nothing."""
    at, held = {each["id"]: each["at"] for each in known}, {each["id"] for each in known if each["held"]}
    both = {"added": [], "needed": []}
    for name in both:
        for each in record.get(name) or ():
            id_ = ident(plan, record, each)
            both["added" if id_ in held else name].append({**each, "id": id_, "at": at.get(id_, each["at"])})
    return {name: some for name, some in both.items() if some}


def _judged(seen: hooks.Seen, look: Look, known: list, called: Called, text: str) -> dict:
    """What a whole answer comes to. Each addition `known` from before is needed or stands by its own verdict, and as it
    was where nobody was shown it, as one the person approved; one they said no to stands whatever the verdict. One the
    answer names as new in the same words at the same place is that very one, and then it stands whatever else was said
    of it. Each other one it names is new, with an id of its own."""
    certain = not look.told.kept
    found, formed = _found(called, text, certain)
    again = {each["id"] for each in called.some if _as_found(each) in map(_as_found, found)}
    shown, allowed, left, needed = {each["id"] for each in called.some}, _allowed(look, called) - again, [], []
    for each in known:
        asked_of = each["id"] in shown
        fine = not each["held"] and (each["id"] in allowed if asked_of else each["needed"])
        (needed if fine else left).append({**_bare(each), "certain": certain if asked_of else each["certain"]})
    new = [each for each in found if _as_found(each) not in map(_as_found, known)]
    new = [{"id": ident(look.plan, {"address": look.address}, each), **each} for each in new]
    unnamed = {} if formed else {"why": words.ADDED_UNNAMED, "cause": review.ASKED}
    return {"added": [*left, *new], "needed": needed, "answered": _answers(seen, called.some), **unnamed}


def _ask_again(
    seen: hooks.Seen, look: Look, had: dict, known: list, text: str, event: dict, deadline: float
) -> tuple[dict, Optional[tuple]]:
    """What the agent said of additions since they were found, asked about beside the very work they were found in: each
    once, whatever comes of it, but for want of time or a stop."""
    unread = earlier.unread(seen, look.plan, had)
    some = [each for each in known if each["id"] in unread]
    if not some:
        return had, None
    called = _call(seen, look, some, text, True, event, deadline)
    if called.why in review.LATER:
        return had, called.took
    if called.why is not None:
        return _unanswered(seen, look.plan, had, some, called.why), called.took
    allowed = _allowed(look, called)
    needed = [*(had.get("needed") or ()), *(each for each in had["added"] if each["id"] in allowed)]
    answered = {**(had.get("answered") or {}), **_answers(seen, called.some)}
    left = [each for each in had["added"] if each["id"] not in allowed]
    return {**had, "added": left, "needed": needed, "answered": answered}, called.took


class Called(NamedTuple):
    """One call and what came of it: the earlier additions it was asked about, its answer or `why` there is none, what
    the record keeps of its cost, what it took for the report, None where no call was made, and where each numbered line
    of the change stands now (`earlier.placed`)."""

    some: list
    said: object
    why: Optional[str]
    spent: dict
    took: Optional[tuple]
    at: tuple = ()


def _call(seen: hooks.Seen, look: Look, known: list, text: str, alone: bool, event: dict, deadline: float) -> Called:
    """The reviewer asked about a plan's change, and about each earlier addition a line of which is shown there, but one
    the person approved, which is told as an item that allows its own lines."""
    at = tuple(earlier.placed(seen, text))
    put = {place: n for n, (place, line) in enumerate(zip(at, _lines(text)), 1) if line[1] == "+"}
    shown = [each for each in known if any(place in put for place in each["at"])]
    some = [each for each in shown if not each["agreed"]]
    agreed = [
        (each["sentence"], [put[place] for place in each["at"] if place in put]) for each in shown if each["agreed"]
    ]
    agreed = tuple({"item": said, "lines": lines} for said, lines in agreed)
    sent = request(look.told.sent, text, tuple(_entry(seen, look, each, put) for each in some), alone, agreed)
    secret = review._secret(sent)
    if secret or (alone and not some):
        return Called(some, None, words.secret(secret) if secret else words.GIT_UNSHOWN, {}, None)
    named = machine.arranged(seen.where)[0][router.ROLE]  # read as each review is asked
    spent, late = review._asked(seen.where, sent, review.reviewer(event), deadline, named)
    said, why = spent.pop("found", None), late or spent.pop("why", None)
    took = whole.took(spent, words.reviewed_by({**spent, "why": why}, named))
    spent = {name: each for name, each in spent.items() if name not in ("answers", "instead")}
    return Called(some, said, why, spent, took, at)


def _entry(seen: hooks.Seen, look: Look, each: dict, at: dict) -> dict:
    """An earlier addition as the reviewer gets it: its first words and the numbers of its lines now. Where the person
    did not want it, the ids of what they approved since stand beside it; else what the agent says needs it, by the
    approved step's id, where its words are sent, and the numbers of the lines named."""
    entry = {"finding": each["sentence"], "lines": [at[place] for place in each["at"] if place in at]}
    if each["refused"]:
        return {**entry, "refused": _since(look, each)}
    if each["claim"] is None:
        return entry
    rows = {claims.row_id("", row): row["words"] for row in seen.tree.frames[""]["claims"]}
    said, lines = rows.get(each["claim"].step), earlier.moved(seen, each["claim"].tree, each["claim"].at)
    item = {"item": f"A{look.told.sent.index(said) + 1}"} if said in look.told.sent else {}
    return {**entry, "needed_by": {**item, "lines": [at[place] for place in lines if place in at]}}


def _since(look: Look, each: dict) -> list[str]:
    """The ids of what the person approved after they said no to an addition, as the reviewer is given them."""
    return [f"A{look.told.sent.index(said) + 1}" for said in each["since"] if said in look.told.sent]


def _allowed(look: Look, called: Called) -> set:
    """The ids of the earlier additions the answer calls none any more, each by a numbered line that shows so, and one
    the person said no to by something they approved since as well. One it leaves out, or says so of with none of
    that, stands."""
    held, found = called.said.get("earlier") if isinstance(called.said, dict) else None, set()
    some = {f"E{n}": each for n, each in enumerate(called.some, 1)}
    for each in held if isinstance(held, list) else ():
        each = each if isinstance(each, dict) else {}
        cited = [n for n in each.get("lines") or () if type(n) is int and 0 < n <= len(called.at)]
        one = some.get(each.get("id"))
        if one is not None and each.get("verdict") == "no" and cited:
            found |= {one["id"]} if not one["refused"] or each.get("item") in _since(look, one) else set()
    return found


def _bare(each: dict) -> dict:
    """An addition as a record holds it."""
    return {name: each[name] for name in ("id", "sentence", "at", "certain")}


def _stood(known: list) -> Optional[list]:
    """The additions found before that stand where nobody judged them now; None for none, as nothing says so."""
    return [_bare(each) for each in known if not each["needed"]] or None


def _as_found(each: dict) -> tuple:
    return each["sentence"], tuple(each["at"])


def _answers(seen: hooks.Seen, some: list, why: Optional[str] = None) -> dict:
    """By its addition's id, each thing the agent said that was read now, as the next look takes it along; with `why`,
    that no answer came."""
    told = {each["id"]: each["claim"] for each in some if each["claim"] is not None}
    return {key: {**claim._asdict(), **({} if why is None else {"why": why})} for key, claim in told.items()}


def _unanswered(seen: hooks.Seen, plan: str, record: Optional[dict], known: list, why: str) -> dict:
    """What a record keeps where no answer came: beside the answer it has, that what the agent said since was read by
    nobody, and else that nobody looked, with each addition that stands from before."""
    if record is None:
        return {"added": _stood(known), "why": why, "cause": review.ASKED}
    unread = earlier.unread(seen, plan, record)
    answered = _answers(seen, [each for each in known if each["id"] in unread], why)
    return {**record, "answered": {**(record.get("answered") or {}), **answered}}


def _found(called: Called, text: str, certain: bool) -> tuple[list, bool]:
    """The additions an answer names, each with its sentence, the lines the plan put in that it cites and where they
    are now, `certain` or not; and whether each one it names cites such a line."""
    held = called.said.get("added") if isinstance(called.said, dict) else None
    numbered, found, formed = _lines(text), [], True
    for each in held if isinstance(held, list) else [None]:
        each = each if isinstance(each, dict) else {}
        cited = [n for n in each.get("lines") or () if type(n) is int and 0 < n <= len(numbered)]
        put = [n for n in dict.fromkeys(cited) if numbered[n - 1][1] == "+"]
        sentence = " ".join(str(each.get("sentence") or "").split())
        one = {"sentence": sentence, "lines": put, "at": [called.at[n - 1] for n in put], "certain": certain}
        if not put or not sentence:
            formed = False
        elif one not in found:
            found.append(one)
    return found, formed


# What keeps a plan open.


class Left(NamedTuple):
    """An addition that keeps its plan open: the plan, the address of the work it was found in, its `id`, which no other
    has though it reads the same, the addition as its record holds it, and whether the person wants it taken `out`."""

    plan: str
    address: str
    id: str
    one: dict
    out: bool = False

    def key(self) -> str:
        """What tells whether the agent was sent back for it: once more after the person said no to it."""
        return f"{self.plan}/{self.id}{'/out' if self.out else ''}"


def _looked(seen: hooks.Seen) -> list[tuple]:
    """Each plan nothing else keeps from passing, but the person's word on a row nothing here can check, with the record
    of the look at its work as it stands. None beside work that is still to be mended, or that stays failed, and none
    while the look at that work is still to come."""
    ending = set(_ending(seen)) if seen.tree.frames.get("") is not None else set()
    found = [(plan, _now(seen, plan)) for plan in sorted(_over(seen) & ending if ending else ())]
    return [(plan, record) for plan, record in found if _settled(record)]


def left(seen: hooks.Seen) -> list[Left]:
    """Each addition the reviewer is certain of, and the person did not approve, in such a plan; none the agent said
    something of that the reviewer has still to read."""
    found = []
    for plan, record in _looked(seen):
        unread = earlier.unread(seen, plan, record)
        found += [each for each in _certain(seen, plan, record) if each.id not in unread]
    return found


def missed(seen: hooks.Seen) -> list[tuple]:
    """Each such plan the look at which gave no answer, or named something out of form, with its record, unless the
    person does without it beside this work."""
    return [(plan, record) for plan, record in _looked(seen) if _missed(seen, record)]


def _missed(seen: hooks.Seen, record: dict) -> bool:
    return record.get("cause") == review.ASKED and claims.addition_tick(without(record["address"])) not in seen.ticks


def without(address: str) -> str:
    """What a look that gave no answer is known by, where the person is asked to do without it: the work and the
    approval it was of, so their yes is none to an addition, and none to any other work."""
    return claims.digest("unlooked", address)


def ways(seen: hooks.Seen, keys: set) -> dict:
    """By its id, each addition left that the agent is sent back for, by its key: the handle it is named by, and that
    of each step that made a line of it, as its work has them now."""
    some = [each for each in left(seen) if each.key() in keys]
    short, named = steps.shortest({each.id for each in some}), steps.handles(seen.tree)
    owners = piece.owners_at(seen.project, seen.where, seen.snap) if some else None
    return {each.id: (short[each.id], _of(owners or {}, named, _at(seen, each))) for each in some}


def _at(seen: hooks.Seen, each: Left) -> list[str]:
    """Where an addition left stands now, whatever else its file became since it was found."""
    return earlier.moved(seen, review.kept(seen.where, each.plan, each.address)["tree"], each.one["at"])


def made(seen: hooks.Seen, some: list) -> list[tuple]:
    """Of each addition left, where its lines stand now and the ids of the steps that made them, each once."""
    owners = piece.owners_at(seen.project, seen.where, seen.snap) if some else None
    named = {key: key[1] for key in seen.shown}
    found = [_at(seen, each) for each in some]
    return [(at, _of(owners or {}, named, at)) for at in found]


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
    gave no answer, or an addition is left. One in which the person closed something and no step passed waits for no
    first look, as they took its work as it stands; once one had begun, a change of that work waits for the next, as no
    other knows what became of what was found, or of an answer that never came."""
    return {plan for plan in plans.intersection(_ending(seen)) if _waits(seen, plan)}


def _waits(seen: hooks.Seen, plan: str) -> bool:
    look = _look(seen, plan)  # there is one, as each plan in `_ending` has a step that did some work
    record = review.kept(seen.where, plan, look.address)
    if record is None:
        return not _closed(seen, plan) or _passed(seen, plan) or bool(_records(seen.where, plan))
    return not _settled(record) or _missed(seen, record) or bool(_certain(seen, plan, record))


def _passed(seen: hooks.Seen, plan: str) -> bool:
    """Whether a step of a plan passed that the person did not close, by itself or with what it serves."""
    mine = [row for row in seen.tree.frames[""]["claims"] if claims.plan_of(row) == plan and row["narrows"] is None]
    steps_ = [claims.row_id("", row) for row in mine if row["owner"] == "work"]
    return any(seen.shown[("", cid)].tension == "fulfilled" for cid in steps_)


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


def _certain(seen: hooks.Seen, plan: str, record: dict) -> list[Left]:
    some = [each for each in record["added"] or () if each["certain"]]
    noes = settle.refused(seen.where, plan) if some else {}
    found = [(ident(plan, record, each), each) for each in some]
    found = [(id_, each) for id_, each in found if claims.addition_tick(id_) not in seen.ticks]
    return [Left(plan, record["address"], id_, each, id_ in noes) for id_, each in found]


def ident(plan: str, record: dict, one: dict) -> str:
    """What an addition is known by, made as it is first found: of its plan, the work it was found in, its words and
    where it stands. So of two that read the same each has its own."""
    return one.get("id") or claims.digest("addition", plan, record["address"], one["sentence"], *one["at"])


# What is told of it.


class Standing(NamedTuple):
    """What the records say the work of one plan at its end added: its `record`, None while the answer is still to
    come; by path, why each file is `left` out of it, but tests and documents, which no review is ever sent; the paths
    that changed since it was asked, `moved`; the plan's name where the frame holds another, `named`; the `ids` of its
    additions in their order; which of them the person approved, `agreed`, and which they said no to, `refused`; and
    whether they do without an answer that never came, `accepted`."""

    plan: str
    record: Optional[dict]
    left: dict
    moved: frozenset
    named: Optional[str]
    ids: tuple = ()
    agreed: frozenset = frozenset()
    refused: frozenset = frozenset()
    accepted: bool = False

    def each(self) -> list[tuple]:
        """Each addition of its record by its id."""
        return list(zip(self.ids, (self.record or {}).get("added") or ()))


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
        answers = _answered(seen, plan, record, ids) if record is not None else ()
        found.append(Standing(plan, record, left, _moved(seen, record), named, ids, *answers))
    return found


def _answered(seen: hooks.Seen, plan: str, record: dict, ids: tuple) -> tuple:
    """What the person answered of a record: the additions they approved, those they said no to, and whether they do
    without an answer that never came."""
    agreed = frozenset(id_ for id_ in ids if claims.addition_tick(id_) in seen.ticks)
    refused = frozenset(ids) & frozenset(settle.refused(seen.where, plan))
    return agreed, refused - agreed, record.get("cause") == review.ASKED and not _missed(seen, record)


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
