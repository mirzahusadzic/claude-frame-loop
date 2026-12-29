"""What became of the person's answer in the picker is told so that it can be used: a step that changed after they
were asked says that the answer was not used and what follows."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

from reviewed import FINDS, KEEPS, answers, ends, work
from test_settled_by_you import answered, asks, silent

from frameloop import claims, words

UNUSED = "changed after the question · answer not used · asked again while open"


def open_rows(scene) -> set:
    """The words of each row the frame holds open."""
    return {row["words"] for row in claims.load(scene.project).frames[""]["claims"] if row["state"] == "open"}


class ChangedSinceTests(unittest.TestCase):
    def test_an_answer_about_a_step_that_changed_says_it_was_not_used_and_what_follows(self):
        for yes in ((0,), ()):  # a no of theirs is told so too
            with self.subTest(yes=yes):
                scene, *_ = silent(self)
                scene.write("keep.py", "notes = list()\n")
                self.assertEqual(answered(scene, *yes), f"I answered in the picker:\n  1  {KEEPS} · {UNUSED}")
                self.assertIn(KEEPS, open_rows(scene))

    def test_only_the_step_that_changed_is_told_so(self):
        scene, *_ = silent(self)
        work(scene, FINDS, "found = []\n")
        ends(scene)
        scene.write("keep.py", "notes = list()\n")
        self.assertEqual(
            answered(scene, 0, 1),
            f"I answered in the picker:\n  1  {KEEPS} · {UNUSED}\n  2  {FINDS} · accepted without a review",
        )

    def test_it_is_asked_again_once_it_stays_open_as_it_stands_now(self):
        scene, *_ = silent(self)
        first = scene.by_hand("line", scene.session)[1]["asks"]
        work(scene, KEEPS, "notes = list()\n")
        self.assertIn(UNUSED, answered(scene, 0))
        answers(scene, {"structured_output": {}})
        ends(scene)
        self.assertNotEqual(scene.by_hand("line", scene.session)[1]["asks"], first)
        self.assertEqual([said for said, *_ in asks(scene)], [KEEPS])

    def test_one_that_changed_as_the_yes_is_written_says_so_in_the_refusal(self):
        self.assertEqual(words.CLOSE_STALE, "frame-loop: approve · nothing written · a step changed after the question")


if __name__ == "__main__":
    unittest.main()
