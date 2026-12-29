"""A step too large to review, declared done once more in the very turn in which its split is approved. That turn's end
finds the step gone from the plan and judges nothing of it, so the refusal before it stands: its code is held until a
review was given it, and the task passes once one was."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

from reviewed import KEEPS, ONE, answers, ends, states, told
from splits import HALVES, Split
from test_unreviewed import NORTH, SOUTH, split_plan, table

OLD = "first = 1\n" + table("old", 6) + "last = 1\n"
LESS = "first = 1\nlast = 1\n"
TINY = {name: text + "tiny = 1\n" for name, text in HALVES.items()}


class DoneAgainTests(Split):
    def refused(self, **made):
        """The large step refused at a turn's end, then done once more, with the files it writes over, before the split
        is approved in that same turn."""

        def plan():
            self.step(KEEPS, **made)
            return split_plan()

        self.split(HALVES, {"old.py": OLD}, plan=plan)

    def test_a_tiny_edit_under_each_smaller_step_leaves_the_task_open_until_the_code_is_made_again(self):
        self.refused()
        self.step(NORTH, **{"north.py": TINY["north.py"]})
        self.step(SOUTH, **{"south.py": TINY["south.py"]})
        self.assertHeld(self.ended(), {"north.py": (90, 0), "south.py": (90, 0)})
        self.again()
        self.away(*HALVES)
        self.step(NORTH, **{"north.py": TINY["north.py"]})
        self.step(SOUTH, **{"south.py": TINY["south.py"]})
        self.assertRead(self.ended())

    def test_what_the_last_done_took_out_is_held_until_a_smaller_step_takes_it_out_again(self):
        self.refused(**{"old.py": LESS})
        self.step(NORTH, *HALVES, **{"north.py": HALVES["north.py"]})
        self.step(SOUTH, **{"south.py": HALVES["south.py"]})
        self.assertHeld(self.ended(), {"old.py": (0, 6)})
        self.again()
        self.step(NORTH, **{"old.py": [OLD, LESS]})
        self.assertRead(self.ended())

    def test_a_split_whose_every_line_is_made_again_in_that_turn_passes_there(self):
        self.refused()
        self.step(NORTH, *HALVES, **{"north.py": HALVES["north.py"]})
        self.step(SOUTH, **{"south.py": HALVES["south.py"]})
        self.assertRead(self.ended())

    def test_a_step_a_review_read_since_its_refusal_is_no_split_one(self):
        def plan():
            self.away(*HALVES)
            self.step(KEEPS, **{"old.py": LESS})
            answers(self.scene, told(("no", "The order is lost."), ("yes", "So.")))
            self.assertNotIn("KB of code, limit", ends(self.scene)[1])  # small by now, and read
            self.again()
            answers(self.scene, "yes")
            self.step(KEEPS)
            return split_plan()

        self.split(HALVES, {"old.py": OLD}, plan=plan)
        self.step(NORTH, **{"north.py": "north = 1\n"})
        self.step(SOUTH, **{"south.py": "south = 1\n"})
        self.assertNotIn("of a split step", self.ended())
        self.assertEqual(states(self.scene)[ONE], "fulfilled")  # its six lines were read, though not by these two


if __name__ == "__main__":
    unittest.main()
