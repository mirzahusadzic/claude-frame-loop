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
OFFERED = ("security", "concurrency", "failures")  # those the person may tick, each having passed its test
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


class Ticks(NamedTuple):
    """The person's ticks: as they left them at their newest approval, where the next plan starts, and by plan."""

    last: tuple = START
    plans: dict = {}


def chosen(names) -> Optional[tuple]:
    """Ticks in their form, in the lenses' own order: one lens or more, each a known name. None for any other."""
    known = (SCOPE, *NAMES)
    if not isinstance(names, (list, tuple)) or not names or any(name not in known for name in names):
        return None
    return tuple(name for name in known if name in names)


def written(ticks: Ticks) -> str:
    """The text the person's ticks are kept as."""
    return json.dumps(ticks._asdict(), sort_keys=True) + "\n"


def read(raw: bytes) -> Ticks:
    """The ticks a kept text holds; what of it is in no form ticks nothing."""
    try:
        held = json.loads(raw)
    except ValueError:
        held = None
    plans = held.get("plans") if isinstance(held, dict) else None
    found = {plan: chosen(names) for plan, names in plans.items()} if isinstance(plans, dict) else {}
    last = chosen(held.get("last")) if isinstance(held, dict) else None
    return Ticks(last or START, {plan: names for plan, names in found.items() if names})


def ticked(ticks: Ticks, plan: str) -> tuple:
    """The lenses ticked for a plan, of those offered: Scope alone where the person ticked none for it."""
    return _offered(ticks.plans.get(plan, START)) or START


def starts(ticks: Ticks, plan: Optional[str]) -> tuple:
    """What the picker opens with: a plan laid out again with its own ticks, and a new one with Scope and the others
    as the person left them last."""
    return ticked(ticks, plan) if plan in ticks.plans else (SCOPE, *(n for n in _offered(ticks.last) if n != SCOPE))


def _offered(names) -> tuple:
    return tuple(name for name in names if name in (SCOPE, *OFFERED))


def asked(names) -> list[dict]:
    """The lenses ticked as a review is asked them, in their own order."""
    return [{"id": name, "question": words.LENSES[name]} for name in NAMES if name in names]


def own(choices: dict) -> dict:
    """The lenses with a reviewer of their own, of who reviews each check: none given the one that reviews the rows,
    since it goes with them."""
    return {name: named for name, named in choices.items() if name in NAMES and named != choices[router.ROLE]}


def apart(names, choices: dict) -> tuple:
    """The lenses asked, each with a reviewer of its own in a call of that reviewer's, as (who, the lenses), so those
    with one reviewer share it."""
    theirs = own(choices)
    held = [(name, theirs[name]) for name in names if name in theirs]
    return tuple((who, tuple(name for name, each in held if each == who)) for who in dict.fromkeys(e for _, e in held))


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


def answers(said, names, patch: str) -> dict:
    """What each lens asked came to, by its name: its finding with where it stands, none where it found none, or why it
    says neither, its answer being out of form or resting on no line of the change."""
    where, held = places(patch), said if isinstance(said, dict) else {}
    return {each["id"]: _answer(held.get(each["id"]), where) for each in asked(names)}


def unanswered(held: dict, names) -> tuple:
    """Of the lenses ticked, those with no answer kept to the question as it is asked now."""
    said = {name: each for name, each in held.items() if "why" not in each and each.get("question") == digest(name)}
    return tuple(each["id"] for each in asked(names) if each["id"] not in said)


def digest(name: str) -> str:
    """The digest a lens's question is kept by beside its answer, so one asked in other words is asked anew."""
    return hashlib.sha256(words.LENSES[name].encode("utf-8")).hexdigest()[:16]


def _answer(said, where: list) -> dict:
    lines, sentence = (said["lines"], said["sentence"]) if isinstance(said, dict) and _formed(said) else ([], None)
    if sentence is None or bool(lines) != bool(sentence.strip()) or any(not 1 <= n <= len(where) for n in lines):
        return {"why": words.REVIEW_UNANSWERED}
    if not lines:
        return {}
    return {"lines": lines, "sentence": sentence, "at": list(dict.fromkeys(where[n - 1] for n in sorted(lines)))}


def _formed(said: dict) -> bool:
    lines = said.get("lines")
    whole = isinstance(lines, list) and all(type(line) is int for line in lines)
    return set(said) == set(ENTRY["required"]) and whole and isinstance(said["sentence"], str)
