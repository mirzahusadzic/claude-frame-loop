"""Two sessions at work in one project, their turns overlapping: what each step did stays that step's, whichever
session ends its turn last."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

from desk import FIRST, PASSED, SECOND, Desk
from reviewed import FINDS, KEEPS


class TwoSessionsTests(unittest.TestCase):
    def test_a_step_finished_meanwhile_stays_finished_as_the_other_turn_ends(self):
        desk = Desk(self)
        desk.carry(FIRST, KEEPS)
        desk.write(FIRST, "keep.py", "kept = 1\n")
        desk.done(FIRST, KEEPS)
        desk.ends(FIRST)
        desk.carry(SECOND, FINDS)
        desk.write(SECOND, "find.py", "found = 1\n")
        desk.done(SECOND, FINDS)
        block = desk.ends(SECOND)
        self.assertEqual(desk.stand(), (PASSED, PASSED), block)
        self.assertNotIn("open again", block)
        self.assertEqual(desk.sent("kept", "found"), [["kept"], ["found"]])

    def test_each_file_goes_to_the_step_of_the_session_whose_call_wrote_it(self):
        desk = Desk(self)
        desk.carry(FIRST, KEEPS)
        desk.carry(SECOND, FINDS)
        desk.write(FIRST, "keep.py", "kept = 1\n")
        desk.write(SECOND, "find.py", "found = 1\n")
        desk.done(FIRST, KEEPS)
        first = desk.ends(FIRST)
        desk.done(SECOND, FINDS)
        second = desk.ends(SECOND)
        self.assertEqual(desk.sent("kept", "found"), [["kept"], ["found"]])
        self.assertEqual(desk.stand(), (PASSED, PASSED), second)
        self.assertNotIn("linked", first + second)  # what the other works on is no loose file here


if __name__ == "__main__":
    unittest.main()
