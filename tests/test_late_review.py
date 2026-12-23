"""A review made late reads the step as it was done: one cut short stays owed through a turn that ends with the check
off, what a program made is told by the snapshot the step left, and a file the person's own Git rules hide is left out
whatever another hand did to the list kept of them."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import os
import unittest
from unittest import mock

from reviewed import FILES, KEEPS, planned
from test_cut_check import later_turn, standing, worked
from test_footprint import handle_for
from test_judged import tasked
from test_passage import edit, mark, prompted

from frameloop import machine, steps, work


class LateReviewTests(unittest.TestCase):
    def test_a_cut_review_stays_owed_through_a_turn_that_ends_with_the_check_off(self):
        scene, handle = tasked(self)
        worked(scene, handle)
        work.forget()
        child = os.fork()
        if not child:  # the session closed while it reviewed: its process is gone, with no row of its own written
            with mock.patch.object(steps, "turn", side_effect=lambda *_: os._exit(0)):
                scene.hook("Stop", stop_hook_active=False)
            os._exit(1)
        self.assertEqual(os.waitpid(child, 0)[1], 0)
        owed = steps.owed_of(machine.logged(scene.where))
        self.assertTrue(owed)
        machine.set_switch(scene.where, False)
        later_turn(scene)
        self.assertEqual(steps.owed_of(machine.logged(scene.where)), owed)
        machine.set_switch(scene.where, True)
        later_turn(scene)
        self.assertEqual((standing(scene), steps.owed_of(machine.logged(scene.where))), ("fulfilled", set()))

    def owing(self, before=lambda scene: None, more=()):
        """A scene whose step KEEPS was done with the check off, so its review comes later: `more` files its own too."""
        scene = planned(self, on=False)
        scene.ended()
        before(scene)
        prompted(scene)
        mark(scene, f"carries {handle_for(scene, KEEPS)}")
        edit(scene, FILES[KEEPS], "KEPT = 1\n")
        for path in more:
            scene.write(path, "MORE = 1\n")
        mark(scene, f"done {handle_for(scene, KEEPS)}")
        scene.ended()
        return scene

    def reviewed(self, scene, meanwhile=lambda: None) -> str:
        """The change the review is sent, made at the next turn's end once the check is on."""
        machine.set_switch(scene.where, True)
        prompted(scene)
        meanwhile()
        scene.ended()
        return json.loads(scene.calls()[0]["stdin"])["patch"]

    def test_what_a_program_made_is_told_by_the_work_the_step_left(self):
        for marked, sent in ((False, True), (True, False)):  # as the step was done; the other way round since
            with self.subTest(marked=marked):

                def rule(scene, on):
                    scene.write(".gitattributes", "more.py linguist-generated\n" if on else "# none\n")

                scene = self.owing(lambda scene, marked=marked: rule(scene, marked), ["more.py"])
                rule(scene, not marked)
                patch = self.reviewed(scene)
                self.assertEqual(("KEPT = 1" in patch, "MORE = 1" in patch), (True, sent))

    def test_a_file_the_persons_own_rules_hide_is_left_out_with_its_list_gone(self):
        def hide(scene):
            (scene.project / ".git" / "info" / "exclude").write_text("secret*.py\n!secret_not.py\n", "utf-8")
            scene.write("local/.gitignore", "*.py\n")

        scene = self.owing(hide, ["secret.py", "secret_not.py", "local/mine.py"])

        def emptied():  # by another hand, and no change the watch tells; the work moved on, so no snapshot mends it
            scene.write("later.py", "LATER = 1\n")
            for record in (scene.where / work.HIDDEN).glob("*.json"):
                record.write_text("[]\n", "utf-8")

        patch = self.reviewed(scene, emptied)
        self.assertEqual([path in patch for path in ("secret.py", "local/mine.py")], [False, False])
        self.assertEqual([path in patch for path in (FILES[KEEPS], "secret_not.py")], [True, True])

    def test_only_the_persons_own_rules_hide_a_file(self):
        scene = planned(self, on=False)
        (scene.project / ".git" / "info" / "exclude").write_text("mine.py\ntracked.py\n", "utf-8")
        scene.write(".gitignore", "built.py\n")
        scene.write("tracked.py", "x = 1\n")
        work.git(scene.project, "add", "-f", ".gitignore", "tracked.py")
        (scene.project / "linked").symlink_to(scene.outside, target_is_directory=True)
        paths = ["built.py", "linked/a.py", "mine.py", "other.py", "tracked.py"]  # past a link git answers for none
        self.assertEqual(work.hides(scene.project, paths), {"mine.py"})
        self.assertEqual(work.hides(scene.project, []), set())


if __name__ == "__main__":
    unittest.main()
