"""Git asked once for each answer an event needs: the work, the pieces and what the person reads stay byte for byte
as the code before made them from the records of tests/records, held to the golden files of tests/git-once, made
with `python3 tests/test_git_once.py --write`."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import re
import sys
import unittest
from pathlib import Path

from test_records import Installed

from frameloop import claims, hooks, piece, words, work

HERE = Path(__file__).resolve().parent
GOLDEN = HERE / "git-once"
RECORDS = ("main-left", "now", "made-by-main")


def _plain(value):
    """A value as JSON holds it: tuples as lists, a key that is a tuple as its parts joined, sets sorted."""
    if isinstance(value, dict):
        return {(" ".join(key) if isinstance(key, tuple) else str(key)): _plain(each) for key, each in value.items()}
    if isinstance(value, (set, frozenset)):
        return sorted(_plain(each) for each in value)
    if isinstance(value, (list, tuple)):
        return [_plain(each) for each in value]
    return value


def timeless(block: str) -> str:
    """A block with how long its check took, in its head, said as 0 s: the clock's, not the work's."""
    head, *rest = block.split("\n")
    took = re.compile(r"\d+ m \d+ s|\d+ m|\d+ s")
    head = words.SEP.join("0 s" if took.fullmatch(each) else each for each in head.split(words.SEP))
    return "\n".join([head, *rest])


def runs(owners):
    """Owners by path as runs of (owner, count), or as they are where a path is not followed: one line each."""
    if owners is None:
        return None
    found = {}
    for path, tags in sorted(owners.items()):
        if not isinstance(tags, list):
            found[path] = tags
            continue
        found[path] = []
        for tag in tags:
            if found[path] and found[path][-1][0] == tag:
                found[path][-1][1] += 1
            else:
                found[path].append([tag, 1])
    return found


def gathered(test, name: str) -> dict:
    """Everything the chain and the pieces give of one record, as public functions give it, then what the person
    reads: the status, the band's line, and the block a turn's end with nothing changed tells."""
    record = Installed(test, name)
    project, where = record.project, record.where
    held = work.chain(project, where)
    tree = claims.load(project)
    found: dict = {
        "chain": [[snap.commit, snap.tree, snap.kind, list(snap.done), _plain(snap.addresses)] for snap in held.snaps],
        "owners": [runs(piece.owners_of(project, where, held, n)) for n in range(len(held.snaps))],
        "owners now": runs(piece.owners_at(project, where, held.snaps[-1].tree)) if held.snaps else None,
        "pieces": {},
    }

    def turn_paths(n: int) -> list:
        return piece.turn_paths(project, where, held, held.snaps[n].began, held.snaps[n].tree, n)

    def step(at: int, n: int, own) -> list:
        try:
            return list(piece.own_step(project, where, held, at, n, own))
        except work.GitFailed:  # as the code before failed it, so the mended code fails it too
            return ["GitFailed"]

    if held.snaps:
        head = held.snaps[-1].tree
        every = work.paths(project, where, head)
        found["work"] = {
            "paths": every,
            "blank": sorted(work.blank(project, where, head, every)),
            "changes": {place: work.changes(project, where, held, 0, place) for place in sorted(tree.frames)},
            "entries": work.entries(project, where, head, every),
            "trees": work.trees(project, where, head, ["", *sorted(tree.frames), *every]),
        }
    for (place, cid), each in sorted(piece.of(tree).items()):
        prints = piece.footprint(project, where, held, cid)
        dones = []
        for n in (n for n, snap in enumerate(held.snaps) if cid in snap.done):
            snap, owners = held.snaps[n], piece.owners_of(project, where, held, n)
            upto = sorted({path for turn in piece.turns(held, cid) if turn <= n for path in turn_paths(turn)})
            dones.append(
                {
                    "at": n,
                    "kept": dict(snap.addresses).get(cid),
                    "paths": upto,
                    "address": piece.address(project, where, snap.tree, place, each, upto, owners),
                    "earlier": piece.legacy_address(project, where, snap.tree, place, each, upto, owners),
                    "whole": piece.address(project, where, snap.tree, place, each, prints, owners),
                    "whole earlier": piece.legacy_address(project, where, snap.tree, place, each, prints, owners),
                }
            )
        own = piece.own_paths(project, where, held, cid, held.snaps[-1].tree) if held.snaps else None
        steps = [
            [n, *step(at, n, own)]
            for n in piece.turns(held, cid)
            for at in [piece.adopted_base(held, cid, n)]
            if at is not None and own is not None
        ]
        found["pieces"][f"{place} {cid}"] = {
            "words": each["words"],
            "footprint": prints,
            "own": _plain(own),
            "steps": steps,
            "now": piece.address_now(project, where, held, held.snaps[-1].tree, place, each, prints)
            if held.snaps
            else None,
            "dones": dones,
        }
    seen = hooks.see(project)
    found["standing"] = {f"{place} {key}": _plain(each) for (place, key), each in sorted(seen.shown.items())}
    found["rows"] = {f"{place} {key}": _plain(each) for (place, key), each in sorted(seen.pieces.items())}
    found["status"] = record.status()
    found["line"] = record.line()
    record.prompt("Nothing more.")
    found["block"] = timeless(record.turn())
    return json.loads(json.dumps(found, ensure_ascii=False, sort_keys=True).replace(str(record.outside), "<outside>"))


def golden(name: str) -> Path:
    return GOLDEN / f"{name}.json"


class GoldenTests(unittest.TestCase):
    """Each record read with the code as it stands gives what the code before the mend gave, byte for byte."""

    def test_each_record_gives_what_the_code_before_gave(self):
        for name in RECORDS:
            with self.subTest(name):
                said = json.dumps(gathered(self, name), ensure_ascii=False, sort_keys=True, indent=1) + "\n"
                self.assertEqual(said, golden(name).read_text("utf-8"))


def write() -> None:
    class Writer(unittest.TestCase):
        def runTest(self):
            for name in RECORDS:
                said = json.dumps(gathered(self, name), ensure_ascii=False, sort_keys=True, indent=1) + "\n"
                golden(name).write_text(said, "utf-8")

    result = unittest.TextTestRunner().run(Writer())
    sys.exit(0 if result.wasSuccessful() else 1)


if __name__ == "__main__":
    if sys.argv[1:] == ["--write"]:
        write()
    else:
        unittest.main()
