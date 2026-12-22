"""What the picker asks where a plan was once sent back: whether to add a third open plan. It is the person's own
answer, and a no writes nothing."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

from scene import Scene
from test_plans import PA, PB, A, B, D, F, approve, command_plan, finished_frame

from frameloop import claims, words

THIRD = "Notes can be found by a word."
FOURTH = "Notes can be printed."


class ThirdPlanTests(unittest.TestCase):
    """A plan past the two open ones is asked, and written at the person's yes, given as how many stand open beside."""

    def two_open(self) -> Scene:
        scene = Scene(self)
        approve(scene, command_plan("Count", PA, "A1", "The command passes."))
        approve(scene, command_plan("Export", PB, "B1", F))
        return scene

    def beside(self, scene: Scene, ident: str) -> list:
        code, said = scene.by_hand("show", ident)
        self.assertEqual(code, 0, said)
        self.assertNotIn("closes", said["proposal"])  # none is offered to close
        return said["beside"]

    def test_a_third_plan_is_written_beside_the_two_at_a_yes(self):
        scene = self.two_open()
        third = scene.propose(command_plan("Search", THIRD, "C1", D))
        self.assertEqual(self.beside(scene, third["id"]), [PA, PB])  # each open plan by its first task
        before = (scene.project / claims.file_of("")).read_bytes()
        code, said = scene.approving(third["id"], "--ticked", "0")
        self.assertEqual((code, said["said"]), (1, words.frame_full(2)))  # never asked: no yes
        self.assertEqual((scene.project / claims.file_of("")).read_bytes(), before)
        code, said = scene.approving(third["id"], "--ticked", "0", "--beside", "2")
        self.assertEqual(code, 0, said)
        self.assertEqual(len(claims.plans(scene.framed())), 3)
        reason = {"words": "The search misses a word.", "about": THIRD}  # laid out again, it is no plan more
        again = scene.propose({**command_plan("Search", THIRD, "C2", B), "reason": reason})
        self.assertEqual(self.beside(scene, again["id"]), [])

    def test_a_plan_that_lost_its_room_since_is_asked_again(self):
        scene = Scene(self)
        approve(scene, command_plan("Count", PA, "A1", "The command passes."))
        second = scene.propose(command_plan("Export", PB, "B1", F))
        third = scene.propose(command_plan("Search", THIRD, "C1", D))
        self.assertEqual(self.beside(scene, third["id"]), [])  # one plan is open: nothing to ask
        self.assertEqual(scene.approving(second["id"], "--ticked", "0")[0], 0)
        code, said = scene.approving(third["id"], "--ticked", "0")
        self.assertEqual((code, said["said"]), (1, words.frame_full(2)))
        self.assertEqual(self.beside(scene, third["id"]), [PA, PB])  # and now it is asked
        fourth = scene.propose(command_plan("Print", FOURTH, "E1", "The print passes."))
        self.assertEqual(scene.approving(third["id"], "--ticked", "0", "--beside", "2")[0], 0)
        code, said = scene.approving(fourth["id"], "--ticked", "0", "--beside", "2")  # three are open now, not two
        self.assertEqual((code, said["said"]), (1, words.frame_full(3)))
        self.assertEqual(self.beside(scene, fourth["id"]), [PA, PB, THIRD])

    def test_a_plan_brought_back_after_it_left_asks_as_a_new_one(self):
        scene = self.two_open()
        reason = {"words": "Count them twice.", "about": PA}
        again = scene.propose({**command_plan("Count", PA, "A2", "The count passes twice."), "reason": reason})
        self.assertEqual(self.beside(scene, again["id"]), [])  # its plan stands: it is no plan more
        close = scene.propose({"title": "Close", "reason": {"words": "No longer wanted.", "about": PA}})
        self.assertEqual(scene.approving(close["id"], "--ticked", "0")[0], 0)
        third = scene.propose(command_plan("Search", THIRD, "C1", D))
        self.assertEqual(scene.approving(third["id"], "--ticked", "0")[0], 0)  # and the closed one leaves
        self.assertEqual(self.beside(scene, again["id"]), [PB, THIRD])
        self.assertEqual(scene.approving(again["id"], "--ticked", "0", "--beside", "2")[0], 0)
        self.assertEqual(len(claims.plans(scene.framed())), 3)

    def test_a_plan_finished_since_takes_the_question_away(self):
        scene = Scene(self)
        scene.frame(finished_frame(A))  # finished: it leaves at the next approval, and counts toward nothing
        scene.write("README.md")
        scene.commit()
        scene.approve("")
        approve(scene, command_plan("Export", PB, "B1", F))
        third = scene.propose(command_plan("Search", THIRD, "C1", D))
        self.assertEqual(self.beside(scene, third["id"]), [])
        self.assertEqual(scene.approving(third["id"], "--ticked", "0")[0], 0)


SORTS, TAGGED, SHOWN = (
    "The list sorts notes by date.",
    "Every note is stored with its tags.",
    "The list shows each tag.",
)
SORTED, KEPT = "Notes are sorted.", "Tags are kept."  # the steps


if __name__ == "__main__":
    unittest.main()
