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

from frameloop import machine, review, steps, work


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
        paths = ["built.py", "mine.py", "other.py", "tracked.py"]
        self.assertEqual(work.hides(scene.project, paths, self.bare(scene)), {"mine.py"})
        self.assertEqual(work.hides(scene.project, [], self.bare(scene)), set())

    def bare(self, scene):
        return machine.folders(scene.where / review.RUNS_IN)

    def test_a_file_past_a_link_is_held_to_the_same_rules_in_one_question_more(self):
        scene = planned(self, on=False)
        many = [f"vendor/inner/f{n}.py" for n in range(40)]
        for path in (*many, "vendor/mine_kept.py"):
            scene.write(path, "x = 1\n")
        scene.git("add", ".")
        (scene.project / ".git" / "info" / "exclude").write_text("mine*.py\n", "utf-8")
        (scene.project / "vendor").rename(scene.outside / "vendor")
        (scene.project / "vendor").symlink_to(scene.outside / "vendor", target_is_directory=True)
        asked, ran = [], work._ran_git
        with mock.patch.object(work, "_ran_git", lambda args, *more: asked.append(args[0]) or ran(args, *more)):
            paths = [*many, "vendor/mine_kept.py", "vendor/mine.py", "vendor/inner/mine.py", "mine.py", "other.py"]
            hidden = work.hides(scene.project, paths, self.bare(scene))
        self.assertEqual(hidden, {"vendor/mine.py", "vendor/inner/mine.py", "mine.py"})  # git tracks the kept one
        self.assertEqual(asked.count("check-ignore"), 2)

    def test_a_step_that_made_a_folder_another_repository_is_reviewed(self):
        scene = planned(self)
        for name in ("one.py", "mine.py"):
            scene.write(f"vendor/{name}", "x = 1\n")
        scene.commit()
        scene.ended()
        prompted(scene)
        mark(scene, f"carries {handle_for(scene, KEEPS)}")
        edit(scene, FILES[KEEPS], "KEPT = 1\n")

        def replaced():  # by a repository of its own, which the project's index holds as a submodule
            scene.git("rm", "-rq", "vendor")
            (scene.project / "vendor").mkdir()
            for args in (("init", "-q"), ("commit", "-q", "--allow-empty", "-m", "Theirs")):
                scene.git(*args, cwd=scene.project / "vendor")
            scene.git("add", "vendor")

        scene.call(replaced)
        mark(scene, f"done {handle_for(scene, KEEPS)}")
        scene.ended()
        self.assertEqual(scene.standing("", KEEPS).tension, "fulfilled")
        (scene.project / ".git" / "info" / "exclude").write_text("mine.py\n", "utf-8")
        paths = ["vendor/one.py", "vendor/mine.py", "a.py"]
        self.assertEqual(work.hides(scene.project, paths, self.bare(scene)), {"vendor/mine.py"})

    def test_a_file_named_with_gits_own_signs_is_asked_about_by_its_name(self):
        scene = planned(self, on=False)
        (scene.project / ".git" / "info" / "exclude").write_text("*z.py\n", "utf-8")
        paths = [":!z.py", ":(glob)y.py", ":(top)z.py", "-x.py", "a.py"]
        self.assertEqual(work.hides(scene.project, paths, self.bare(scene)), {":!z.py", ":(top)z.py"})

    def test_where_git_cannot_say_what_is_hidden_no_answer_is_made_up(self):
        scene = planned(self, on=False)
        with self.assertRaises(work.GitFailed):
            work.hides(scene.project, ["../outside.py", "a.py"], self.bare(scene))


if __name__ == "__main__":
    unittest.main()
