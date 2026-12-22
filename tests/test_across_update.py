"""An update that lands in the middle of a turn loses no check: the step declared done before it is reviewed at that
turn's end, by its own change alone, and what the release before passed still stands."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

from midturn import MISSED, OPEN, OPEN_ROW, PASSED, mid_turn
from reviewed import asked, ends, states


class AcrossUpdateTests(unittest.TestCase):
    def test_a_step_done_before_an_update_is_reviewed_at_its_turns_end_after_it(self):
        scene = mid_turn(self)
        out, block = ends(scene)
        self.assertEqual(asked(scene), [[OPEN_ROW]])  # its row alone, once
        self.assertNotIn("decision", out)
        self.assertIn("Notes can be named.", block)
        stands = states(scene)
        self.assertEqual((stands[OPEN], stands[PASSED], stands[MISSED]), ("fulfilled", "fulfilled", "unread"))
        sent = scene.calls()[0]["stdin"]
        self.assertIn("named = {name: new}", sent)  # the change made before the update, whole
        self.assertNotIn("found = [", sent)  # and no other step's

    def test_a_no_after_an_update_holds_the_turn_open(self):
        scene = mid_turn(self, "no")
        out, _ = ends(scene)
        self.assertEqual(out.get("decision"), "block")
        self.assertEqual(states(scene)[OPEN], "open")


if __name__ == "__main__":
    unittest.main()
