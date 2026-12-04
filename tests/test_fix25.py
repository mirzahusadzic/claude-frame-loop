"""A plan laid out again keeps its own words but takes none another plan holds, and a reason in words two plans
hold binds neither."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import shlex
import unittest

from scene import Scene, by_command, declared, entry, lay, on_item
from test_pieces import ROOT, P

from frameloop import claims, words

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

    def test_a_plan_laid_out_again_takes_no_words_another_plan_holds(self):
        mine = self.two_plans()
        before = (self.scene.project / ROOT).read_bytes()
        again = [*mine, entry("S2", ORDER, rests=[on_item("UP1")])]
        why = {"words": "The order needs a row of its own.", "about": LISTED}
        said = self.scene.propose(lay(again, [(P, ["S1", "S2", "C"])], reason=why))
        self.assertIsNone(said["id"], said)
        self.assertEqual(said["faults"], [words.unformed(claims.Unformed("items[S2].words", "unique", ORDER))])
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


if __name__ == "__main__":
    unittest.main()
