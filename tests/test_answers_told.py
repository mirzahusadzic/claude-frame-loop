"""What became of the person's answer in the picker is told so that it can be used: a step that changed after they
were asked says that the answer was not used and what follows, and a close they approved is told as an answer too."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

from reviewed import FINDS, HITS, KEEPS, ONE, TWO, answers, ends, planned, work
from scene import lay
from test_elsewhere import approve_all
from test_settled_by_you import answered, asks, silent

from frameloop import claims, words

UNUSED = "changed after the question · answer not used · asked again while open"


def open_rows(scene) -> set:
    """The words of each row the frame holds open."""
    return {row["words"] for row in claims.load(scene.project).frames[""]["claims"] if row["state"] == "open"}


def closed(test, *about):
    """A plan of two tasks with a close of what is named approved: what the approval answers."""
    reason = {"words": "It is kept by hand.", "about": list(about)}
    scene = planned(test)
    return scene, approve_all(scene, lay([], [], title="Close it", reason=reason))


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


class CloseTests(unittest.TestCase):
    def test_a_task_closed_is_told_as_an_answer_with_what_became_of_it(self):
        scene, answer = closed(self, ONE)
        self.assertEqual(answer["said"], f"I answered in the picker:\n  1  {ONE} · closed")
        self.assertEqual(answer["counted"], "1 task")  # for the band's closing line
        self.assertNotIn(ONE, open_rows(scene))

    def test_a_task_and_a_row_of_a_step_are_told_each_by_its_number(self):
        _, answer = closed(self, TWO, HITS)
        self.assertEqual(answer["said"], f"I answered in the picker:\n  1  {TWO} · closed\n  2  {HITS} · closed")
        self.assertEqual(answer["counted"], "1 task and 1 row")


if __name__ == "__main__":
    unittest.main()
