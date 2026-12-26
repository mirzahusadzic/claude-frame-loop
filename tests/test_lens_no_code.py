"""A turn that ends with one step of code and one with none: a lens tells what it read, and says that it had no code to
read only where it has nothing else to say in the whole turn."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

from reviewed import FINDS, KEEPS, answers, ends, session_told, work
from test_lens_told import FIRST, FOUND, NONE, NOTHING, SCOPE, SECOND, SENTENCE, YES, answer, lines, ticked

from frameloop import words

NO_CODE = words.REVIEW_NO_CODE


def turn(test, *said, **event):
    """The block of a turn that did a step of code and one of a document, each lens ticked having answered `said` of
    the code, and the scene."""
    scene = ticked(test, SCOPE, FIRST, SECOND)
    answers(scene, answer(YES, **dict(zip((FIRST, SECOND), said))))
    work(scene, KEEPS, "notes = []\n")
    scene.declare("", FINDS)
    scene.write("find.md", "Notes are found by a word.\n")
    scene.done(FINDS)
    return ends(scene, **event)[1], scene


class NoCodeTests(unittest.TestCase):
    def test_a_lens_that_found_something_says_nothing_of_the_step_with_no_code(self):
        block, _ = turn(self, FOUND, FOUND)
        self.assertEqual(lines(block), [f"◦ {name} «{SENTENCE}» · keep.py:1" for name in (FIRST, SECOND)])

    def test_a_lens_that_read_code_and_found_nothing_says_so_and_never_no_code(self):
        block, _ = turn(self, FOUND, NOTHING)
        self.assertEqual(lines(block), [f"◦ {FIRST} «{SENTENCE}» · keep.py:1", f"◦ {SECOND} {NONE}"])

    def test_a_lens_not_reviewed_says_why_and_never_no_code(self):
        block, _ = turn(self, NOTHING, {"lines": [99], "sentence": SENTENCE})  # a line the change has not
        unread = f"◦ {SECOND} {words.STATE_NOT_REVIEWED} · {words.REVIEW_UNANSWERED}"
        self.assertEqual(lines(block), [unread, f"◦ {FIRST} {NONE}"])

    def test_the_agent_is_told_the_same(self):
        _, scene = turn(self, NOTHING, NOTHING)
        said = session_told(scene)
        self.assertIn(f"frame-loop · {FIRST}, {SECOND} · {NONE}", said.split("\n"))
        self.assertNotIn(NO_CODE, said)

    def test_a_lens_that_read_nothing_in_the_turn_says_no_code_once(self):
        scene = ticked(self, SCOPE, FIRST, SECOND)
        for said, path in ((KEEPS, "keep.md"), (FINDS, "find.md")):
            scene.declare("", said)
            scene.write(path, "Notes.\n")
            scene.done(said)
        self.assertEqual(lines(ends(scene)[1]), [f"◦ {name} {NO_CODE}" for name in (FIRST, SECOND)])


class LinesTests(unittest.TestCase):
    def test_in_whichever_order_the_steps_come_what_was_read_is_told(self):
        none = ("a", {"why": NO_CODE})
        for said, told in (
            ({"sentence": "It fails.", "at": []}, "«It fails.»"),
            ({"why": "timed out"}, words.STATE_NOT_REVIEWED),
            ({"saw": "saw an earlier version only"}, "saw an earlier version only"),
            ({}, words.LENS_NONE),
        ):
            for looked in ([none, ("a", said)], [("a", said), none]):
                with self.subTest(looked=looked):
                    self.assertEqual([each[1] for each in words.lens_lines(looked)], [told])

    def test_another_lens_that_read_nothing_still_says_no_code_after_them(self):
        looked = [("a", {"why": NO_CODE}), ("b", {}), ("b", {"why": NO_CODE})]
        self.assertEqual([each[:2] for each in words.lens_lines(looked)], [("b", words.LENS_NONE), ("a", NO_CODE)])


if __name__ == "__main__":
    unittest.main()
