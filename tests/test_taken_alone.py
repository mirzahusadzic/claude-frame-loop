"""What a step deleted is its work: one that only deletes is reviewed, and takes over the step it deleted code of."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

from desk import WAITS
from reviewed import FINDS, KEEPS, answers, states, told
from test_taken_lines import LESS, OLD, begun, sent, turn

from frameloop import words


class AloneTests(unittest.TestCase):
    def test_a_step_that_only_deletes_code_is_reviewed(self):
        scene = begun(self)
        whole, lines = lambda: (scene.project / "old.py").unlink(), lambda: scene.write("app.py", LESS)
        self.assertIn("2 of 2 tasks passed", turn(scene, (KEEPS, whole), (FINDS, lines)))
        self.assertIn("] -def old", sent(scene, KEEPS))
        self.assertIn("] -def f7", sent(scene, FINDS))

    def test_a_step_whose_code_another_deleted_is_told_taken_over(self):
        scene = begun(self)
        turn(scene, (KEEPS, lambda: scene.write("keep.py", "kept = 1\n")))
        turn(scene, (FINDS, lambda: (scene.project / "keep.py").unlink()))
        answers(scene, "no")  # nor does the other's change show it
        self.assertIn(words.taken_over([FINDS]), turn(scene, (KEEPS, lambda: None)))


class MoreTests(unittest.TestCase):
    def test_a_change_elsewhere_in_the_file_leaves_the_step_that_deleted_there_passed(self):
        scene = begun(self)
        turn(scene, (KEEPS, lambda: scene.write("app.py", LESS)))
        turn(scene, (FINDS, lambda: scene.write("app.py", LESS.replace("return 1", "return 11"))))
        self.assertEqual(states(scene)[KEEPS], "fulfilled")

    def test_a_step_that_only_deletes_is_reviewed_again_for_more_and_fails_again_for_code_put_back(self):
        scene = begun(self)
        answers(scene, told(("yes", "It is kept."), ("no", "f7 is still there.")), "yes")
        self.assertIn("f7 is still there.", turn(scene, (KEEPS, lambda: (scene.project / "old.py").unlink())))
        block = turn(scene, (KEEPS, lambda: scene.write("app.py", LESS)))
        self.assertIn(WAITS, " ".join(block.split()))
        self.assertIn("f7 is still there.", turn(scene, (FINDS, lambda: scene.write("app.py", OLD))))
        self.assertEqual(states(scene)[KEEPS], "open")  # as its review said of that very version


if __name__ == "__main__":
    unittest.main()
