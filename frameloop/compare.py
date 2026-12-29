"""What changed between two texts, line by line, as difflib's opcodes: one of an ordinary size as difflib gives it, and
a large one matched first by the lines that stand once in each, so that its time grows with its lines and never with
their square."""

from __future__ import annotations

import bisect
import collections
import difflib

FINE = 262144  # texts of so many characters go to difflib whole, as every release before followed them
GAP = 250_000  # between two matched lines, so many pairs of lines are looked at; past them it is taken by itself again
DEEP = 20  # and so often at most, after which it is replaced whole: the time stays bounded where each time finds little


def opcodes(old: list, new: list) -> list:
    """The change from the lines `old` to the lines `new`."""
    if max(sum(len(line or "") for line in side) for side in (old, new)) <= FINE:  # a line known as another's is None
        return _fine(old, new)
    return _between(old, new, DEEP)


def _between(old: list, new: list, deep: int) -> list:
    """The change between two long stretches, by the lines that stand once in each. What is left between two of those
    and is still long is taken by itself again, since a line that stands twice in the file may stand once there: called
    replaced whole, two edits far apart would take over each line between them."""
    found: list = []
    i = j = 0
    for at, there in [*_anchors(old, new), (len(old), len(new))]:
        while i < at and j < there and old[i] == new[j]:
            i, j = _put(found, "equal", i, i + 1, j, j + 1)
        back = 0
        while at - back > i and there - back > j and old[at - back - 1] == new[there - back - 1]:
            back += 1
        was, now = old[i : at - back], new[j : there - back]
        if len(was) * len(now) <= GAP:
            change = _fine(was, now)
        elif deep and len(was) + len(now) < len(old) + len(new):
            change = _between(was, now, deep - 1)
        else:
            change = [("replace", 0, len(was), 0, len(now))]
        for kind, i1, i2, j1, j2 in change:
            _put(found, kind, i + i1, i + i2, j + j1, j + j2)
        i, j = _put(found, "equal", at - back, min(at + 1, len(old)), there - back, min(there + 1, len(new)))
    return found


def _fine(old: list, new: list) -> list:
    return difflib.SequenceMatcher(None, old, new, autojunk=False).get_opcodes()


def _put(found: list, kind: str, i1: int, i2: int, j1: int, j2: int) -> tuple[int, int]:
    """One more opcode, joined to the one before where both say equal, and none where it is empty; and where it ends."""
    if kind == "equal" and found and found[-1][0] == kind:
        found[-1] = (kind, found[-1][1], i2, found[-1][3], j2)
    elif i1 < i2 or j1 < j2:
        found.append((kind, i1, i2, j1, j2))
    return i2, j2


def _anchors(old: list, new: list) -> list:
    """The lines that stand once on each side, by their places, in the longest run that keeps their order."""
    was, now = collections.Counter(old), collections.Counter(new)
    there = {line: j for j, line in enumerate(new) if now[line] == was[line] == 1}
    ends: list = []  # the last pair of the best run of each length, as its place in `new`, its place in `old`
    before: dict = {}
    for i, line in enumerate(old):
        if (j := there.get(line)) is not None:
            k = bisect.bisect_left(ends, (j, i))
            before[i] = ends[k - 1][1] if k else None
            ends[k : k + 1] = [(j, i)]
    found, at = [], ends[-1][1] if ends else None
    while at is not None:
        found.append((at, there[old[at]]))
        at = before[at]
    return found[::-1]
