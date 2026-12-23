"""A plan laid out again keeps its own words but takes none another plan holds, and a reason in words two plans
hold binds neither. The walk to the declared commitments reads each item's rests a bounded number of times, and
finds what the walk from every item afresh found."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import shlex
import unittest

from scene import Scene, by_command, declared, entry, lay, on_item
from test_pieces import ROOT, P

from frameloop import claims, ledger, words

TASK = "Notes keep the order they came in."
LISTED = "The list shows notes in order."
VIEWED = "Saved notes load in the viewer."
VIEWER = "The viewer shows the saved notes."
ORDER = "Saved notes use one order."


def frame(scene) -> dict:
    return json.loads((scene.project / ROOT).read_text("utf-8"))


class OtherPlansWordsTests(unittest.TestCase):
    def setUp(self):
        self.scene = Scene(self)
        self.ok = shlex.quote(str(self.scene.outside / "pass"))
        (self.scene.outside / "pass").write_text("yes\n", "utf-8")

    def command(self, ident, said, rests, run="Run them."):
        return entry(ident, said, by_command(run, f"test -f {self.ok}"), [on_item(each) for each in rests])

    def approved(self, draft) -> None:
        said = self.scene.propose(draft)
        self.assertIsNotNone(said["id"], said)
        items = json.loads((self.scene.where / "proposals" / f"{said['id']}.json").read_text("utf-8"))["items"]
        code, answer = self.scene.approving(said["id"], "--ticked", ",".join(map(str, range(len(items)))))
        self.assertEqual(code, 0, answer)

    def two_plans(self) -> list:
        """Two plans approved, the second holding a part in the words ORDER; the first plan's items."""
        mine = [
            declared("UP1", TASK),
            entry("S1", LISTED, rests=[on_item("UP1")]),
            self.command("C", "The list tests pass.", ["UP1"]),
        ]
        self.approved(lay(mine, [(P, ["S1", "C"])]))
        theirs = [
            declared("VW1", VIEWED),
            entry("VW-S1", ORDER, rests=[on_item("VW1")]),
            self.command("VW-C", "The viewer tests pass.", ["VW1"], "Run those."),
        ]
        self.approved(lay(theirs, [(VIEWER, ["VW-S1", "VW-C"])]))
        return mine

    def plan_of(self, said: str) -> set:
        """The plans of the rows and parts of the frame in these words."""
        found = set()
        for claim in frame(self.scene)["claims"]:
            parts = (claim.get("ledger") or {}).get("parts") or []
            if claim["words"] == said or any(part["words"] == said for part in parts):
                found.add(claims.plan_of(claim))
        return found

    def test_a_plan_laid_out_again_takes_no_task_another_plan_holds_and_may_repeat_a_row(self):
        mine = self.two_plans()
        before = (self.scene.project / ROOT).read_bytes()
        row = entry("S2", ORDER, rests=[on_item("UP1")])  # a row under a step, in the words of the other plan's
        why = {"words": "The order needs a row of its own.", "about": LISTED}
        self.assertEqual(self.scene.propose(lay([*mine, row], [(P, ["S1", "S2", "C"])], reason=why))["faults"], [])
        again = [*mine, declared("UP2", VIEWED), {**row, "rests": [on_item("UP2")]}]
        said = self.scene.propose(lay(again, [(P, ["S1", "S2", "C"])], reason=why))
        self.assertIsNone(said["id"], said)
        self.assertEqual(said["faults"], [words.unformed(claims.Unformed("items[UP2].words", "unshared", VIEWED))])
        self.assertEqual((self.scene.project / ROOT).read_bytes(), before)
        self.assertEqual(len(self.plan_of(ORDER)), 1)

    def test_a_plan_laid_out_again_keeps_its_own_words_and_may_repeat_a_command(self):
        mine = self.two_plans()
        again = [*mine, self.command("C2", "The order tests pass.", ["UP1"], "Run those.")]  # the other's command
        why = {"words": "The order needs a check of its own.", "about": LISTED}
        said = self.scene.propose(lay(again, [(P, ["S1", "C", "C2"])], reason=why))
        self.assertEqual(said["faults"], [])
        self.assertIsNotNone(said["id"], said)

    def test_a_reason_in_words_two_plans_hold_binds_neither(self):
        self.two_plans()
        held = frame(self.scene)  # a frame that holds the words twice, as one made before could
        piece = next(claim for claim in held["claims"] if claim["words"] == P)
        piece["ledger"]["parts"][0]["words"] = ORDER
        (self.scene.project / ROOT).write_text(json.dumps(held, indent=2), "utf-8")
        self.assertEqual(claims.load(self.scene.project).faults, {})
        self.assertEqual(len(self.plan_of(ORDER)), 2)
        mine = [
            declared("UP1", TASK),
            entry("S1", ORDER, rests=[on_item("UP1")]),
            self.command("C", "The list tests pass.", ["UP1"]),
            entry("S3", "A new note appears last in the list.", rests=[on_item("UP1")]),
        ]
        why = {"words": "The list needs a row for new notes.", "about": ORDER}
        said = self.scene.propose(lay(mine, [(P, ["S1", "S3", "C"])], reason=why))
        self.assertIsNone(said["id"], said)
        self.assertEqual(said["faults"], [words.unformed(claims.Unformed("reason.about", "unique", ORDER))])

    def test_a_reason_in_one_plans_words_binds_that_plan(self):
        self.two_plans()
        theirs = [
            declared("VW1", VIEWED),
            entry("VW-S1", ORDER, rests=[on_item("VW1")]),
            entry("VW-S2", "The viewer opens the newest note first.", rests=[on_item("VW1")]),
            self.command("VW-C", "The viewer tests pass.", ["VW1"], "Run those."),
        ]
        why = {"words": "The viewer needs a row for the newest note.", "about": ORDER}
        said = self.scene.propose(lay(theirs, [(VIEWER, ["VW-S1", "VW-S2", "VW-C"])], reason=why))
        self.assertEqual(said["faults"], [])
        (plan,) = self.plan_of(ORDER)
        kept = json.loads((self.scene.where / "proposals" / f"{said['id']}.json").read_text("utf-8"))
        self.assertEqual(kept.get("plan"), plan)


def reach_before(frame: dict) -> dict:
    """The walk as it stood, from every item afresh: what the walk must still find."""
    by_id = ledger._items(frame)
    found = {}
    for ident in by_id:
        roots, seen, queue = set(), set(), [ident]
        while queue:
            at = queue.pop(0)
            if at in seen or at not in by_id:
                continue
            seen.add(at)
            if ledger.declared(by_id[at]):
                roots.add(at)
            queue += [ref["id"] for ref in by_id[at].get("rests") or [] if ref.get("kind") == "item"]
        found[ident] = roots
    return found


class Counted(dict):
    """An item's labels that count each read of its rests."""

    reads = 0

    def get(self, key, default=None):
        Counted.reads += key == "rests"
        return super().get(key, default)

    def __getitem__(self, key):
        Counted.reads += key == "rests"
        return super().__getitem__(key)


def item(ident: str, rests=(), commitment=False) -> Counted:
    labels = entry(ident, f"Item {ident} holds.", rests=[on_item(each) for each in rests])
    if commitment:
        labels = declared(ident, f"Item {ident} holds.", [on_item(each) for each in rests])
    return Counted(labels)


def framed(*rows, parts=(), holds=(), found=()) -> dict:
    """A frame of the items given: rows above, parts of one piece, commands and items found."""
    claims_ = [{"words": each["words"], "ledger": each} for each in rows]
    claims_.append({"words": "The piece.", "ledger": {"parts": list(parts)}})
    return {"claims": claims_, "holds": [{"ledger": each} for each in holds], "found": list(found)}


def chain(n: int) -> dict:
    """n items, each resting on the next, the last a declared commitment, every kind of item among them."""
    items = [item(f"I{k}", [f"I{k + 1}"] if k + 1 < n else [], commitment=k + 1 == n) for k in range(n)]
    third = n // 3
    return framed(*items[:third], parts=items[third : 2 * third], holds=items[2 * third : -1], found=items[-1:])


class ReachTests(unittest.TestCase):
    def same(self, frame: dict) -> None:
        got, want = ledger.reach(frame), reach_before(frame)
        self.assertEqual(got, want)
        self.assertEqual(list(got), list(want))

    def test_the_walk_finds_what_the_walk_from_every_item_found(self):
        self.same(chain(1))
        self.same(chain(30))
        tree = [item("T", commitment=True), item("A", ["T"]), item("B", ["T"]), item("A1", ["A"]), item("B1", ["B"])]
        self.same(framed(*tree[:2], parts=tree[2:4], holds=tree[4:]))
        diamond = [
            item("U1", commitment=True),
            item("U2", ["U1"], commitment=True),
            item("L", ["U1"]),
            item("R", ["U2", "U1"]),
            item("D", ["L", "R", "D"]),
        ]
        self.same(framed(*diamond[:2], parts=diamond[2:], found=[item("F", ["D", "NOWHERE"])]))
        unknown = [item("X", ["GONE", "ALSO-GONE"]), item("Y", ["X", "GONE"], commitment=True)]
        self.same(framed(*unknown))
        self.same(framed(item("Z", ["Z"])))
        self.same(framed(parts=[item("Q", [], commitment=True)]))

    def test_the_walk_ends_on_a_loop_a_frame_made_by_hand_may_hold(self):
        loop = [
            item("A", ["B"], commitment=True),
            item("B", ["C"]),
            item("C", ["A", "D"]),
            item("D", ["E"]),
            item("E", ["D", "UP"]),
            item("UP", [], commitment=True),
            item("IN", ["B"]),
            item("OUT", ["E", "C"], commitment=True),
        ]
        for turned in range(len(loop)):  # every item first, so the walk meets the loops from every side
            order = loop[turned:] + loop[:turned]
            self.same(framed(*order[:3], parts=order[3:5], holds=order[5:7], found=order[7:]))
        self.assertEqual(ledger.reach(framed(*loop))["IN"], {"A", "UP"})

    def test_the_walk_reads_each_items_rests_a_bounded_number_of_times(self):
        reads = {}
        for n in (100, 200, 400):
            frame = chain(n)
            Counted.reads = 0
            ledger.reach(frame)
            reads[n] = Counted.reads
        for n, count in reads.items():
            self.assertLessEqual(count, 2 * n, reads)


if __name__ == "__main__":
    unittest.main()
