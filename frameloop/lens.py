"""The lenses: what the person may have a review look for beside the rows of their plan, each a question of its own to
the model that reviews. A lens answers with the one finding that matters most and the changed lines it rests on, or with
none. It never answers a row, and a finding fails nothing.

The questions stand beside the rows in one call, in the form they were measured in, or by themselves where no row is
asked (`review.request`). A lens out of its form reads not reviewed, and takes nothing from the rows."""

from __future__ import annotations

import hashlib
import json
import re
from typing import NamedTuple, Optional

from frameloop import router, words

SCOPE = "scope"  # the review of the plan's own rows, a tick like the others
NAMES = tuple(words.LENSES)  # every other lens, in the order they are asked and told
OFFERED = ("security", "concurrency", "failures")  # those the person may tick
ONCE = "once"  # said after a lens's own reviewer: asked once a step
# And what it may use, each said after its name: tokens it reads, tokens it writes, and dollars for the plan.
LIMITS = {"reads": (1_000, 1_000_000), "writes": (4_000, 128_000), "usd": (0.01, 1_000)}
DOCUMENTS = "documents"  # ticked beside the lenses, for one plan: they read what its steps change in documents too
START = (SCOPE,)  # what is ticked until the person says otherwise
MORE_TOKENS = 300  # what an answer may be longer for each lens
ENTRY = {
    "type": "object",
    "additionalProperties": False,
    "required": ["lines", "sentence"],
    "properties": {"lines": {"type": "array", "items": {"type": "integer"}}, "sentence": {"type": "string"}},
}
HUNK = re.compile(r"@@\x20-(\d+)\S*\x20\+(\d+)\S*\x20@@")  # where a hunk starts, before and after
NUMBERED = re.compile(r"\[\d+\]\x20([+-])")  # a line the change adds or takes out, as a review numbers it
NAMED = re.compile(r'(?:---|\+\+\+)\x20"?[ab]/(.*?)"?')  # a side of a file's change that is there, by its path


class Terms(NamedTuple):
    """How a lens's own reviewer is asked: at every version of a step, or `once` a step; and what it may use, None for
    no limit of the person's: the tokens it `reads` in one request, those it `writes` in one answer, and the dollars
    (`usd`) its calls may cost for one plan."""

    once: bool = False
    reads: Optional[int] = None
    writes: Optional[int] = None
    usd: Optional[float] = None

    def kept(self) -> dict:
        """What of it a choice is kept with: nothing where all is as it was before there was a choice."""
        return {name: said for name, said in self._asdict().items() if said}


AS_EVER = Terms()  # as every lens is asked until the person says otherwise


class Own(NamedTuple):
    """A reviewer of a lens's own: who (router.Named), None for the session's own model, and how it is asked."""

    who: Optional[router.Named]
    terms: Terms = AS_EVER


class Ticks(NamedTuple):
    """The person's ticks: as they left them at their newest approval, where the next plan starts, and by plan; and
    whether each new plan starts with the documents ticked, as they set it."""

    last: tuple = START
    plans: dict = {}
    documents: bool = False


def chosen(names) -> Optional[tuple]:
    """Ticks in their form, in the lenses' own order: one lens or more, each a known name, and the documents with them
    or not. None for any other."""
    known = (SCOPE, *NAMES, DOCUMENTS)
    if not isinstance(names, (list, tuple)) or any(name not in known for name in names) or not {*names} - {DOCUMENTS}:
        return None
    return tuple(name for name in known if name in names)


def written(ticks: Ticks) -> str:
    """The text the person's ticks are kept as, with no word of the documents where new plans start without them."""
    held = {name: said for name, said in ticks._asdict().items() if name != DOCUMENTS or said}
    return json.dumps(held, sort_keys=True) + "\n"


def read(raw: bytes) -> Ticks:
    """The ticks a kept text holds; what of it is in no form ticks nothing."""
    try:
        held = json.loads(raw)
    except ValueError:
        held = None
    plans = held.get("plans") if isinstance(held, dict) else None
    found = {plan: chosen(names) for plan, names in plans.items()} if isinstance(plans, dict) else {}
    last = chosen(held.get("last")) if isinstance(held, dict) else None
    papers = isinstance(held, dict) and held.get(DOCUMENTS) is True
    return Ticks(last or START, {plan: names for plan, names in found.items() if names}, papers)


def ticked(ticks: Ticks, plan: str) -> tuple:
    """The lenses ticked for a plan, of those offered: Scope alone where the person ticked none for it."""
    return _offered(ticks.plans.get(plan, START)) or START


def documents(ticks: Ticks, plan: str) -> bool:
    """Whether the lenses ticked for a plan read documents too: only where the person ticked that for this very one."""
    return DOCUMENTS in ticks.plans.get(plan, START)


def starts(ticks: Ticks, plan: Optional[str], stands: bool = False, taken: bool = False) -> tuple:
    """What the picker opens with: a plan laid out again with its own ticks, Scope alone where it `stands` in the frame
    with none kept, as nothing is written for one approved so; and a new one with Scope and the others as the person
    left them last, and the documents where they set that. One `taken` on starts as a new one, without the documents,
    as nobody here ticked them for it."""
    if plan in ticks.plans or (stands and not taken):
        return (*ticked(ticks, plan), *([DOCUMENTS] if documents(ticks, plan) else []))
    papers = ticks.documents and not taken
    return (SCOPE, *(n for n in _offered(ticks.last) if n != SCOPE), *([DOCUMENTS] if papers else []))


def _offered(names) -> tuple:
    return tuple(name for name in names if name in (SCOPE, *OFFERED))


def asked(names) -> list[dict]:
    """The lenses ticked as a review is asked them, in their own order."""
    return [{"id": name, "question": words.LENSES[name]} for name in NAMES if name in names]


def terms(raw: bytes) -> dict:
    """How each lens's own reviewer is asked by a kept text of the choices, by lens: those alone it says more of."""
    held = {name: said for name, said in router.object_of(raw).items() if name in NAMES and isinstance(said, dict)}
    found = {
        name: Terms(said.get(ONCE) is True, *(_limit(n, said.get(n)) for n in LIMITS)) for name, said in held.items()
    }
    return {name: each for name, each in found.items() if each != AS_EVER}


def said_terms(said: list) -> Optional[Terms]:
    """How a lens's own reviewer is asked as the verb takes it, by the words after that reviewer: `once`, and each limit
    after its name. None where one is no word it takes, or said twice."""
    left = said[1:] if said[:1] == [ONCE] else said
    pairs = list(zip(left[::2], left[1::2]))
    held = {name: _limit(name, _number(value)) for name, value in pairs if name in LIMITS}
    if len(held) * 2 != len(left) or None in held.values():
        return None
    return Terms(once=left is not said, **held)


def _limit(name: str, value) -> Optional[float]:
    """A limit in its form, None for any other: a whole number of tokens, or dollars and cents, within its bounds."""
    least, most = LIMITS[name]
    if type(value) not in ((int, float) if name == "usd" else (int,)) or not least <= value <= most:
        return None
    return round(value, 2) if name == "usd" else value


def _number(said: str):
    """The number some words hold, None where they hold none."""
    try:
        return int(said) if said.isdecimal() else float(said)
    except ValueError:
        return None


def own(choices: dict, asked: Optional[dict] = None) -> dict:
    """The lenses with a reviewer of their own (Own), of who reviews each check and how each lens is asked: none that
    goes with the rows, as one given the reviewer of the rows does, asked at every version as they are."""
    held = {name: Own(who, (asked or {}).get(name, AS_EVER)) for name, who in choices.items() if name in NAMES}
    return {name: each for name, each in held.items() if each != Own(choices[router.ROLE])}


def apart(names, choices: dict, asked: Optional[dict] = None) -> tuple:
    """The lenses asked, each with a reviewer of its own in a call of that reviewer's, as (Own, the lenses): those with
    one reviewer, asked as often, share it, under the lowest of each limit any of them has."""
    theirs, held = own(choices, asked), {}
    for name in names:
        if name in theirs:
            held.setdefault((theirs[name].who, theirs[name].terms.once), []).append(name)
    return tuple(
        (Own(who, Terms(often, *map(_lowest, *(theirs[name].terms[1:] for name in mine)))), tuple(mine))
        for (who, often), mine in held.items()
    )


def _lowest(*limits) -> Optional[float]:
    return min((limit for limit in limits if limit is not None), default=None)


def form(names) -> dict:
    """The form their answers are held to, so none is left out or given twice."""
    said = [each["id"] for each in asked(names)]
    return {
        "type": "object",
        "additionalProperties": False,
        "required": said,
        "properties": {name: ENTRY for name in said},
    }


def places(patch: str) -> list[str]:
    """Where each numbered line of a change stands, as path:line: in the file as it is now, or for one taken out in the
    file as it was."""
    found, path, old, new = [], "", 0, 0
    for line in patch.split("\n"):
        hunk, mark = HUNK.match(line), NUMBERED.match(line)
        if hunk:
            old, new = int(hunk[1]), int(hunk[2])
        elif mark:
            found.append(f"{path}:{new if mark[1] == '+' else old}")
            old, new = old + (mark[1] == "-"), new + (mark[1] == "+")
        elif line.startswith(" "):
            old, new = old + 1, new + 1
        else:
            named = NAMED.fullmatch(line)
            path = named[1] if named else path
    return found


def answers(said, names, patch: str, papers: str = "") -> dict:
    """What each lens asked came to, by its name: its finding with where it stands, and `design` where each line of it
    is one of `papers`, what the step changed in documents; none where it found none; or why it says neither, its
    answer being out of form or resting on no line of the change."""
    code, held = places(patch), said if isinstance(said, dict) else {}
    where = [*code, *places(papers)]
    return {each["id"]: _answer(held.get(each["id"]), where, len(code)) for each in asked(names)}


def unanswered(held: dict, names, papers: bool = False) -> tuple:
    """Of the lenses ticked, those with no answer kept to the question as it is asked now, of documents too or not."""
    kept = {name: each for name, each in held.items() if "why" not in each}
    said = [name for name, each in kept.items() if each.get("question") == digest(name, papers)]
    return tuple(each["id"] for each in asked(names) if each["id"] not in said)


def digest(name: str, papers: bool = False) -> str:
    """The digest a lens's question is kept by beside its answer, so one asked in other words is asked anew, and one
    that may read documents now apart from one that did not."""
    question = words.LENSES[name] + (words.LENS_DOCUMENTS if papers else "")
    return hashlib.sha256(question.encode("utf-8")).hexdigest()[:16]


def _answer(said, where: list, code: int) -> dict:
    lines, sentence = (said["lines"], said["sentence"]) if isinstance(said, dict) and _formed(said) else ([], None)
    if sentence is None or bool(lines) != bool(sentence.strip()) or any(not 1 <= n <= len(where) for n in lines):
        return {"why": words.REVIEW_UNANSWERED}
    if not lines:
        return {}
    at = list(dict.fromkeys(where[n - 1] for n in sorted(lines)))
    return {"lines": lines, "sentence": sentence, "at": at, **({"design": True} if min(lines) > code else {})}


def _formed(said: dict) -> bool:
    lines = said.get("lines")
    whole = isinstance(lines, list) and all(type(line) is int for line in lines)
    return set(said) == set(ENTRY["required"]) and whole and isinstance(said["sentence"], str)
