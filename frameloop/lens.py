"""The lenses: what the person may have a review look for beside the rows of their plan, each a question of its own to
the model that reviews. A lens answers with the one finding that matters most and the changed lines it rests on, or with
none. It never answers a row, and a finding fails nothing.

The questions stand beside the rows in one call, in the form they were measured in, or by themselves where no row is
asked (`review.request`). A lens out of its form reads not reviewed, and takes nothing from the rows."""

from __future__ import annotations

import re

from frameloop import words

NAMES = tuple(words.LENSES)  # every lens but Scope, in the order they are asked and told
SCOPE = "scope"  # the review of the plan's own rows, a tick like the others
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


def asked(names) -> list[dict]:
    """The lenses ticked as a review is asked them, in their own order."""
    return [{"id": name, "question": words.LENSES[name]} for name in NAMES if name in names]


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
    """What each lens asked came to, by its name: its finding with where it stands, nothing where it found none, or why
    it says neither, its answer being out of form or resting on no line of the change."""
    where, held = places(patch), said if isinstance(said, dict) else {}
    return {each["id"]: _answer(held.get(each["id"]), where) for each in asked(names)}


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
