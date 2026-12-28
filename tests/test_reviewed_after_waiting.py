"""A step whose command gave way to a message of the person's: the turn's end that runs the command reviews the step as
well, whatever else brings that command up again there, as the last step of the plan done or a change beside it."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import os
import unittest
from unittest import mock

from desk import FIRST, PASSED, Desk
from reviewed import FINDS, KEEPS

from frameloop import hooks, machine

KEPT = "def kept(notes, one):\n    notes.append(one)\n"
FOUND = "def found(notes, word):\n    return [note for note in notes if word in note]\n"


class WaitedTests(unittest.TestCase):
    def waited(self, **more):
        """A desk whose first step is done, its command stopped before it ran, as a message of the person's asked."""
        desk = Desk(self, (FIRST,), **more)
        desk.made(FIRST, KEEPS, "keep.py", KEPT)
        commanding = hooks._commanding

        def given_way(*given):
            machine.mark(desk.scene.where, machine.GIVE_WAY, str(os.getpid()), os.getpid())
            return commanding(*given)

        with mock.patch.object(hooks, "_commanding", given_way):
            desk.ends(FIRST)
        self.assertEqual((desk.stand(), desk.sent("kept", "found")), (("unread", "unread"), []))
        desk.prompt(FIRST)
        return desk

    def test_it_is_reviewed_where_the_next_turn_does_the_last_step_of_the_plan(self):
        desk = self.waited()
        desk.made(FIRST, FINDS, "find.py", FOUND)
        self.assertNotIn("not read", desk.ends(FIRST))
        self.assertEqual(desk.sent("kept", "found"), [["kept"], ["found"]])
        self.assertEqual(desk.stand(), (PASSED, PASSED))

    def test_it_is_reviewed_where_the_next_turn_changes_a_line_beside_it(self):
        desk = self.waited()
        desk.carry(FIRST, FINDS)
        desk.write(FIRST, "keep.py", f"{KEPT}\n\n{FOUND}")
        desk.ends(FIRST)
        self.assertEqual(desk.sent("kept", "found"), [["kept"]])
        self.assertEqual(desk.stand(), (PASSED, "unread"))

    def test_it_is_reviewed_once(self):
        desk = self.waited()
        desk.write(FIRST, "other.py", "one = 1\n")
        desk.ends(FIRST)
        self.assertEqual(desk.sent("kept", "found"), [["kept"]])
        desk.prompt(FIRST)
        desk.made(FIRST, FINDS, "find.py", FOUND)
        desk.ends(FIRST)
        self.assertEqual(desk.sent("kept", "found"), [["kept"], ["found"]])
        self.assertEqual(desk.stand(), (PASSED, PASSED))

    def test_none_is_asked_for_where_its_command_does_not_hold(self):
        desk = self.waited(command="test -f kept.txt")
        desk.made(FIRST, FINDS, "find.py", FOUND)
        self.assertIn("failed", desk.ends(FIRST))
        self.assertNotIn(["kept"], desk.sent("kept", "found"))


if __name__ == "__main__":
    unittest.main()
