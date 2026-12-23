"""Edits a step split off left are the smaller step's that makes them again: set aside before its carry or under it,
they are reviewed as its change, and no line of a step still in the plan goes with them."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest
from unittest import mock

from reviewed import FINDS, KEEPS, answers, ends, planned, states
from test_footprint import handle_for
from test_passage import begun, edit, mark, over, prompted, sent
from test_unreviewed import NORTH, SOUTH, approved, offered, split_plan, table

from frameloop import claims, review

LINES = 90
FIND = "def find(word):\n    return word\n"


class AfterSplitTests(unittest.TestCase):
    def split(self):
        """A plan whose step FINDS passed, and whose step KEEPS was too large to review and is split in two, its two
        tables still in the work, find() among them in the first one's file."""
        limit = mock.patch.object(review, "LIMIT_BYTES", 5000)
        limit.start()
        self.addCleanup(limit.stop)
        scene = planned(self)
        answers(scene, "yes")
        scene.ended()
        prompted(scene)
        mark(scene, f"carries {handle_for(scene, FINDS)}")
        edit(scene, "north.py", FIND)
        mark(scene, f"done {handle_for(scene, FINDS)}")
        mark(scene, f"carries {handle_for(scene, KEEPS)}")
        edit(scene, "north.py", FIND + table("north", LINES))
        edit(scene, "south.py", table("south", LINES))
        mark(scene, f"done {handle_for(scene, KEEPS)}")
        ends(scene)
        self.assertEqual((states(scene)[FINDS], len(scene.calls())), ("fulfilled", 1))
        prompted(scene)
        approved(scene, *offered(scene, split_plan()))
        return scene

    def aside(self, scene):
        """Both files put away at once, find() with them, by a call of the session's."""
        begun(scene, "aside")
        for name in ("north", "south"):
            (scene.project / f"{name}.py").unlink()
        over(scene, "aside")

    def made_again(self, scene, first=lambda: None):
        """Each table made again under its own step's carry, `first` right after the first carry."""
        north, south = handle_for(scene, NORTH), handle_for(scene, SOUTH)
        mark(scene, f"carries {north}")
        first()
        edit(scene, "north.py", FIND + table("north", LINES))
        mark(scene, f"done {north}")
        mark(scene, f"carries {south}")
        edit(scene, "south.py", table("south", LINES))
        mark(scene, f"done {south}")
        return ends(scene)[1]

    def reviewed(self, scene):
        """Both smaller steps passed on their own table alone, added whole, and find() is still the first step's."""
        found = states(scene)
        self.assertEqual([found[said] for said in (NORTH, SOUTH, FINDS)], ["fulfilled"] * 3)
        self.assertEqual(len(scene.calls()), 3)
        given = sent(scene, 1).split("\n")
        self.assertEqual(sum("] +north_" in line for line in given), LINES)
        self.assertEqual(sum("] +south_" in line for line in given), LINES)
        self.assertEqual(len(given), 2 * LINES)

    def test_edits_set_aside_before_the_carry_are_the_smaller_steps_once_made_again(self):
        scene = self.split()
        self.aside(scene)
        self.made_again(scene)
        self.reviewed(scene)

    def test_edits_set_aside_under_the_carry_are_the_smaller_steps_once_made_again(self):
        scene = self.split()
        self.made_again(scene, lambda: self.aside(scene))
        self.reviewed(scene)

    def test_edits_never_set_aside_are_not_the_smaller_steps(self):
        scene = self.split()
        mark(scene, f"carries {handle_for(scene, NORTH)}")
        mark(scene, f"done {handle_for(scene, NORTH)}")
        self.assertIn("work not carried", ends(scene)[1])
        self.assertEqual(len(scene.calls()), 1)
        # and a step of a plan that stands no more leaves none to be made again
        frame = scene.framed()
        old = claims.row_id("", {**scene.row("", NORTH), "words": KEEPS})
        self.assertEqual(claims.dropped_steps(scene.project, frame), {old})
        for each in (*frame["claims"], *frame["holds"], *frame.get("found", ())):
            each["plan"] = "another"
        self.assertEqual(claims.dropped_steps(scene.project, frame), set())


if __name__ == "__main__":
    unittest.main()
