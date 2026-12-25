"""A file the person changes by hand between turns, with nobody at work then: the first turn to end after it tells it,
once, whichever of the sessions prompted since that is; what a session at work changed itself stays its own to tell."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

from desk import FIRST, SECOND, Desk

THIRD = "s1-third"
TOLD = "1 file’s changes weren’t linked to a task"


class HandBetweenTests(unittest.TestCase):
    def between(self, *prompted):
        """A turn ended, the person's change of a file by hand, and then the prompt of each session."""
        desk = Desk(self, sessions=(FIRST,))
        desk.ends(FIRST)
        desk.scene.write("aside.py", "HAND = 1\n")
        for session in prompted:
            desk.prompt(session)
        return desk

    def test_whichever_session_ends_first_tells_it_and_no_other(self):
        for order in ((FIRST,), (FIRST, SECOND), (SECOND, FIRST), (SECOND, THIRD, FIRST), (THIRD, FIRST, SECOND)):
            with self.subTest(order=order):
                desk = self.between(*sorted(order))
                self.assertEqual([TOLD in desk.ends(session) for session in order], [True, False, False][: len(order)])

    def test_a_file_a_session_at_work_changed_is_told_by_that_session_alone(self):
        desk = self.between(FIRST)
        desk.write(FIRST, "early.py", "early = 1\n")
        desk.prompt(SECOND)
        self.assertIn(TOLD, desk.ends(SECOND))  # one file, the person's: the other's is its own to tell
        self.assertIn("2 files’ changes weren’t linked", desk.ends(FIRST))  # its own, and the one that still stands

    def test_a_change_made_while_a_turn_from_before_the_last_end_goes_on_is_left_to_it(self):
        desk = Desk(self, sessions=(FIRST, SECOND))
        desk.ends(SECOND)
        desk.write(FIRST, "early.py", "early = 1\n")
        desk.prompt(SECOND)
        self.assertNotIn("linked", desk.ends(SECOND))
        self.assertIn(TOLD, desk.ends(FIRST))


if __name__ == "__main__":
    unittest.main()
