"""A plan approved elsewhere: one whose rows no approval in this machine folder holds, as another harness's writer
leaves it in the same project's frame. It waits apart from the plans approved here, told once, until it is taken on."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import unittest

from scene import Scene, claim, frame
from test_plans import PA, PB, F, approve, command_plan, finished_frame

from frameloop import claims, hooks, recoil, words
from frameloop import piece as pieces

ELSEWHERE = "Notes can be exported."  # the task of the plan another harness approved
THEIRS = "B"  # its plan, as that harness's writer named it


def elsewhere_task(said=ELSEWHERE, state="open"):
    """A task as another harness's writer leaves it: open, or closed by the person there."""
    if state == "open":
        return claim(said, owner="parts", step=None, plan=THEIRS)
    return claim(said, owner="parts", state="rest", step=None, plan=THEIRS, ground=words.RISK_TAKEN, whose="person")


def approved_elsewhere(scene, *rows):
    """Rows another harness approved through its own machine folder, written into this project's frame as its
    writer would: no approval here holds them."""
    path = scene.project / claims.file_of("")
    held = json.loads(path.read_text("utf-8")) if path.exists() else frame("", [])
    held["claims"] = [*held["claims"], *rows]
    path.write_text(json.dumps(held, ensure_ascii=False, indent=1) + "\n", "utf-8")


def ordered(scene):
    """A scene with a plan approved here: one command-only piece, open."""
    scene = Scene(scene) if isinstance(scene, unittest.TestCase) else scene
    approve(scene, command_plan("Order", PA, "Y1", "The order command passes."))
    return scene


class WaitingTests(unittest.TestCase):
    def test_tasks_of_a_plan_approved_elsewhere_are_left_out_of_the_count(self):
        scene = ordered(self)
        approved_elsewhere(scene, elsewhere_task())
        numbered, _ = pieces.numbered(hooks.see(scene.project).tree)
        said = [each for _, _, each in numbered]
        self.assertIn(PA, said)
        self.assertNotIn(ELSEWHERE, said)
        self.assertIn(ELSEWHERE, [each["words"] for each in scene.framed()["claims"]])  # still in the file

    def test_a_plan_approved_here_later_leaves_a_plan_approved_elsewhere_waiting(self):
        scene = ordered(self)
        approved_elsewhere(scene, elsewhere_task())
        approve(scene, command_plan("Export", PB, "B1", F))  # its set names this plan's rows, never the other's
        seen = hooks.see(scene.project)
        self.assertEqual(seen.apart, (THEIRS,))
        self.assertNotIn(ELSEWHERE, [each for _, _, each in pieces.numbered(seen.tree)[0]])

    def test_a_plan_approved_elsewhere_no_longer_keeps_the_frame_from_ready(self):
        scene = Scene(self)
        scene.frame(finished_frame("Notes are listed in the order they came.", plan="A"))
        scene.approve("")
        seen = hooks.see(scene.project)
        self.assertTrue(recoil.ready(seen.tree, seen.ticks, seen.shown, seen.sets, seen.failing))
        approved_elsewhere(scene, elsewhere_task())
        seen = hooks.see(scene.project)
        self.assertTrue(recoil.ready(seen.tree, seen.ticks, seen.shown, seen.sets, seen.failing))

    def test_approving_a_plan_here_leaves_a_finished_plan_approved_elsewhere_in_place(self):
        scene = ordered(self)
        approved_elsewhere(scene, elsewhere_task(state="rest"))  # finished there, by the person's close
        _, answer = approve(scene, command_plan("Export", PB, "B1", F))
        self.assertIsNone(answer.get("retired"), answer)
        self.assertIn(ELSEWHERE, [each["words"] for each in scene.framed()["claims"]])


class ToldOnceTests(unittest.TestCase):
    def test_a_plan_approved_elsewhere_is_told_once_and_never_as_not_approved(self):
        scene = ordered(self)
        approved_elsewhere(scene, elsewhere_task())
        told = words.approved_apart(claims.file_of(""), 1).removeprefix("frame-loop: ")  # under the head, unnamed
        first = scene.person(lambda: None)
        self.assertIn(told, first)
        self.assertNotIn("not as approved", first)
        self.assertNotIn(told, scene.person(lambda: None))  # it stands on the band, and is told no more

    def test_two_plans_approved_elsewhere_are_counted_in_one_line(self):
        scene = ordered(self)
        approved_elsewhere(scene, elsewhere_task(), claim("Notes can be shared.", owner="parts", step=None, plan="C"))
        told = words.approved_apart(claims.file_of(""), 2).removeprefix("frame-loop: ")
        self.assertIn(told, scene.person(lambda: None))


if __name__ == "__main__":
    unittest.main()
