"""A step's answer stands on what it deleted: deleting more has it asked again, and code put back opens it."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

from desk import WAITS
from reviewed import FINDS, KEEPS, answers, states, told
from test_plan_waits import reviews
from test_taken_lines import LESS, OLD, begun, turn

from frameloop import work


def changed(text):
    """A text of the file with one line of it a step's own."""
    return text.replace("return 3", "return 33")


class AgainTests(unittest.TestCase):
    def test_after_a_no_deleting_more_code_has_the_step_reviewed_again(self):
        scene = begun(self)
        answers(scene, told(("yes", "It is kept."), ("no", "f7 is still there.")), "yes")
        self.assertIn("f7 is still there.", turn(scene, (KEEPS, lambda: scene.write("app.py", changed(OLD)))))
        block = turn(scene, (KEEPS, lambda: scene.write("app.py", changed(LESS))))
        self.assertIn(WAITS, " ".join(block.split()))
        self.assertEqual(len(scene.calls()), 2)

    def test_the_step_that_deleted_code_is_read_again_where_it_comes_back(self):
        scene = begun(self)
        turn(scene, (KEEPS, lambda: scene.write("app.py", changed(LESS))))
        self.assertEqual(states(scene)[KEEPS], "fulfilled")
        turn(scene, (FINDS, lambda: scene.write("app.py", changed(OLD))))
        self.assertEqual(reviews(scene, KEEPS), 2)

    def test_what_is_kept_as_taken_out_is_read_only_in_its_form(self):
        cut = [3, 4, "x", True, "tree", 9, 11, "said"]
        self.assertEqual(work._taken({"a.py": [cut]}), (("a.py", (work.Cut(*cut),)),))
        for bad in (None, [], {"a.py": 1}, {"a.py": [cut[:3]]}, {"a.py": [["3", *cut[1:]]]}):
            with self.subTest(bad=bad):
                self.assertEqual(work._taken(bad), ())


if __name__ == "__main__":
    unittest.main()
