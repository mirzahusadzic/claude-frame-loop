"""At most two plans stay open in a frame: a third is refused when it is proposed and when it is approved, until one
is finished or closed; a finished plan retiring at that approval makes room, and a frame that held more before may
still close or lay out again what it holds, but never grows."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

from scene import Scene, claim, frame
from test_plans import PA, PB, A, B, D, F, approve, command_plan, finished_frame

from frameloop import claims, proposal, words

THIRD = "Notes can be found by a word."


class PlanLimitTests(unittest.TestCase):
    def test_a_third_open_plan_is_refused_at_approval(self):
        scene = Scene(self)
        approve(scene, command_plan("Count", PA, "A1", "The command passes."))
        second = scene.propose(command_plan("Export", PB, "B1", F))
        third = scene.propose(command_plan("Search", THIRD, "C1", D))  # kept while one plan is open
        self.assertIsNotNone(third["id"], third)
        code, said = scene.approving(second["id"], "--ticked", "0")
        self.assertEqual(code, 0, said)
        before = (scene.project / claims.file_of("")).read_bytes()
        code, said = scene.approving(third["id"], "--ticked", "0")
        self.assertEqual(code, 1, said)
        self.assertEqual(said["said"], words.frame_full(2))
        self.assertEqual((scene.project / claims.file_of("")).read_bytes(), before)  # nothing written

    def test_a_third_open_plan_is_refused_when_proposed(self):
        scene = Scene(self)
        approve(scene, command_plan("Count", PA, "A1", "The command passes."))
        approve(scene, command_plan("Export", PB, "B1", F))
        third = scene.propose(command_plan("Search", THIRD, "C1", D))
        self.assertIsNone(third["id"], third)  # never put in the picker
        self.assertIn(words.ledger_left_out(words.plans_full(2)), third["faults"])

    def test_a_finished_plan_retiring_frees_its_place(self):
        scene = Scene(self)
        scene.frame(finished_frame(A))  # plan A, every task closed: finished
        scene.write("README.md")
        scene.commit()
        scene.approve("")
        approve(scene, command_plan("Export", PB, "B1", F))
        third = scene.propose(command_plan("Search", THIRD, "C1", D))
        self.assertIsNotNone(third["id"], third)  # A leaves at the approval, so the third fits
        code, said = scene.approving(third["id"], "--ticked", "0")
        self.assertEqual(code, 0, said)
        self.assertEqual(len(claims.plans(scene.framed())), 2)
        self.assertNotIn("A", claims.plans(scene.framed()))

    def test_a_frame_past_the_limit_closes_but_never_grows(self):
        older = frame(
            "", [claim(said, owner="parts", step=None, plan=plan) for said, plan in ((A, "A"), (B, "B"), (F, "C"))]
        )
        tree = claims.Tree(frames={"": older}, faults={})
        self.assertIsNone(proposal._full(tree, "", older))  # laid out again as it stands: three, as before
        closed = frame("", [claim(A, owner="parts", step=None, plan="A"), claim(B, owner="parts", step=None, plan="B")])
        self.assertIsNone(proposal._full(tree, "", closed))  # one plan closed: fewer, never refused
        grown = frame("", [*older["claims"], claim(D, owner="parts", step=None, plan="D")])
        self.assertEqual(proposal._full(tree, "", grown), 3)  # a new plan beside three: refused
        scene = Scene(self)
        scene.frame(older)
        scene.write("README.md")
        scene.commit()
        scene.approve("")
        fourth = scene.propose(command_plan("Search", THIRD, "C1", D))
        self.assertIsNone(fourth["id"], fourth)
        self.assertIn(words.ledger_left_out(words.plans_full(3)), fourth["faults"])


if __name__ == "__main__":
    unittest.main()
