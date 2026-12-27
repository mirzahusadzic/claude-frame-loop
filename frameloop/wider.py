"""What a step's own change does not show, looked for in the other finished steps of its plan.

Work is often written under another step than the one whose row it makes so. So a row that a step's own review answered
no, or a step with no code of its own to read, is asked about once more, beside the change of every step of the plan
that is done: one call for all such rows of a plan, in the same measured form. That answer never fails a row. It
passes one only where it is a yes that rests on a line of another step, and only while that step's work stays as it
was read."""

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import NamedTuple, Optional

from frameloop import claims, machine, piece, review, watch, words, work

ALONE = (review.TAKEN, review.NOTHING)  # why a step has no change of its own to read, where another's may show its rows


class Look(NamedTuple):
    """A step with rows its own change does not show: where it is, its words, its plan, its address now, those rows, and
    by claim id the address of each other step they may be looked for in, and what is kept of its own review."""

    place: str
    cid: str
    words: str
    plan: str
    address: str
    rows: tuple
    others: dict
    record: dict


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


def lacks(record: dict, outcome: Optional[str], why: Optional[str]) -> bool:
    """Whether a row, as it stands by its step's record, is one to look for in the other steps: a no, one with no change
    of its own step's to read, or one that passed so and whose ground changed since."""
    bare = record.get("cause") in ALONE or record["why"] == words.REVIEW_NO_CODE
    return outcome == "gap" or (outcome == "unreviewed" and bare) or (outcome, why) == ("unread", words.BLOCK_TO_RUN)


def looked(record: dict) -> set:
    """The addresses of the steps a step's rows were looked for in already."""
    return set((record.get("wider") or {}).get("among", ()))


def ask(project: Path, where: Path, held: work.Chain, looks: list, who: tuple, deadline: float, named) -> tuple:
    """The rows of `looks`, all of one plan, asked about in one call, beside the change of every step they may be looked
    for in, and what it said kept with each step's own review. Gives what it took, as (model calls, tokens), and its
    record, for who answered; nothing is kept where it could not be asked now, so the next turn's end asks it."""
    order = {cid: at for look in looks for cid, at in ((look.cid, look.address), *look.others.items())}
    text, spans = _changes(project, where, held, order, {look.cid for look in looks})
    asked = [(look, row) for look in looks for row in look.rows]
    found, late = review._spent(None, None), None
    if any(at in spans for look in looks for at in look.others.values()):
        said = "\n".join(look.words for look in looks)
        step = review.Step(looks[0].plan, said, "", tuple(row for _, row in asked))
        found, late = review._once(where, step, review.Sent(text, "", {}), (), True, who, deadline, named)
    if late is not None:
        return (found["tries"], sum(found["tokens"].values())), None
    answers = found.pop("answers", None) or [None] * len(asked)
    instead = found.pop("instead", None)
    patch = hashlib.sha256(text.encode("utf-8")).hexdigest()
    found = {"why": None, **found}
    failed = found["tries"] and found["why"] is not None  # asked, with no answer: the next turn's end asks once more
    for look in looks:
        rows = [
            {"words": row, **answer, "on": _on(look, answer, spans)}
            for (mine, row), answer in zip(asked, answers)
            if mine is look and answer is not None
        ]
        among = [] if failed else sorted(look.others.values())
        _keep(where, look, {**found, "among": among, "patch": patch, "rows": rows})
    return (found["tries"], sum(found["tokens"].values())), {**found, **({"instead": instead} if instead else {})}


def _changes(project: Path, where: Path, held: work.Chain, order: dict, first: set) -> tuple[str, dict]:
    """The change of each step in `order`, by claim id, one after another as they were done, its lines numbered on
    through all of them, and by its address the numbers it has there. The steps in `first` are taken before the others,
    and one that would take the whole past what a review reads is left out."""
    texts, size = {}, 0
    for cid in sorted(order, key=lambda each: each not in first):
        try:
            text, _ = review.change(project, where, review.spans(project, where, held, cid))
        except (review.Large, work.GitFailed):
            continue
        more = len(text.encode("utf-8"))
        if text and size + more <= review.LIMIT_BYTES:
            texts[cid], size = text, size + more
    parts, spans, count = [], {}, 0
    for cid in sorted(texts, key=lambda each: piece.last_done(held, each)[0]):
        text, last = review.numbered(texts[cid], count)
        parts.append(text)
        spans[order[cid]], count = range(count + 1, last + 1), last
    return "".join(parts), spans


def _on(look: Look, answer: dict, spans: dict) -> list[str]:
    """The addresses of the other steps a yes rests on, by the lines it names; every one it was asked beside where it
    names none and its own step has no code there. None of a no, nor of a yes that rests on its own step's lines alone:
    those were read before, and answered no."""
    if answer["verdict"] != "yes":
        return []
    named = {at for at, lines in spans.items() if at != look.address and set(lines) & set(answer["lines"])}
    if not named and not answer["lines"] and look.address not in spans:
        named = set(look.others.values()) & set(spans)
    return sorted(named)


def _keep(where: Path, look: Look, found: dict) -> None:
    """What the other steps showed of a step's rows, kept in its own review's record, beside each row that passed so
    before and was not asked about now."""
    before = (look.record.get("wider") or {}).get("rows", [])
    rows = [*(each for each in before if each["words"] not in look.rows), *found["rows"]]
    name = review.name_of(review.Step(look.plan, look.words, look.address, ()))
    record = {**look.record, "wider": {**found, "rows": rows}}
    watch.kept(where, (name,), lambda: machine.keep_json(where / name, record), optional=True)
