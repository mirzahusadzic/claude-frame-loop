"""A file changed while no step was carried is told as not linked until a step takes it, and no longer: also in a turn
that changed no file itself, where the step was only carried and finished."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

from desk import FIRST, WAITS, Desk
from reviewed import FINDS, KEEPS

from frameloop import machine, words

KEPT = "def add(notes, one):\n    notes.append(one)\n"


def unlinked(n) -> str:
    """The line of so many files, as a line of its own in the person's block."""
    return "\n" + words.not_linked(n).removeprefix(words.BLOCK_NAME + words.SEP)


class LateLinkTests(unittest.TestCase):
    def setUp(self):
        self.desk = Desk(self, sessions=(FIRST,))

    def ended(self) -> str:
        """What the person reads of a turn's end, and the next prompt of the session."""
        said = self.desk.ends(FIRST)
        self.desk.prompt(FIRST)
        return said

    def outside(self) -> list:
        """The files the newest turn's end keeps as outside the plan."""
        turns = [row for row in machine.logged(self.desk.scene.where) if row.get("event") == "turn"]
        kept = turns[-1].get("outside") or {}
        return [kept.get("paths", []), kept.get("unlinked", [])]

    def finished(self, *steps) -> str:
        for step in steps:
            self.desk.carry(FIRST, step)
            self.desk.done(FIRST, step)
        return self.ended()

    def test_a_step_carried_and_finished_a_turn_after_its_edits_leaves_no_file_not_linked(self):
        self.desk.write(FIRST, "keep.py", KEPT)
        self.assertIn(unlinked(1), self.ended())
        said = self.finished(KEEPS)
        self.assertIn(WAITS, said)  # its step passed, the plan goes on
        self.assertNotIn("linked", said)
        self.assertEqual(self.outside(), [[], []])

    def test_a_file_no_step_took_is_still_told_beside_the_one_a_step_took(self):
        self.desk.write(FIRST, "loose.py", "loose = 1\n")
        self.ended()
        self.finished(KEEPS)  # takes in loose.py, which its own edits came before
        self.desk.scene.write("mine.py", "mine = 1\n")  # by the person's hand, so no step takes it in
        self.assertIn(unlinked(1), self.ended())
        self.desk.write(FIRST, "find.py", "def find(notes, word):\n    return [n for n in notes if word in n]\n")
        self.assertIn(unlinked(2), self.ended())
        self.assertIn(unlinked(1), self.finished(FINDS))
        self.assertEqual(self.outside(), [["mine.py"], ["mine.py"]])


if __name__ == "__main__":
    unittest.main()
