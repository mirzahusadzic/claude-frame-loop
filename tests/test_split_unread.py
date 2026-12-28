"""Code of a step that was split keeps its task open while no review read it, line by line, and until a smaller step
makes it again: else one small edit under each smaller step had the task pass with the large change read by nobody."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

from splits import HALVES, Split
from test_unreviewed import NORTH, SOUTH, table


class UnreadTests(Split):
    def test_a_small_edit_under_each_smaller_step_leaves_the_task_open_until_the_code_is_made_again(self):
        self.split(HALVES)
        more = {name: text + "more = 1\n" for name, text in HALVES.items()}
        self.step(NORTH, **{"north.py": more["north.py"]})
        self.step(SOUTH, **{"south.py": more["south.py"]})
        said = self.ended()
        self.assertHeld(said, {"north.py": (90, 0), "south.py": (90, 0)})
        self.assertIn(
            "Notes stay in order. · 180 lines of a split step, read by no review · north.py:1-90, south.py:1-90", said
        )
        self.again()
        self.away(*HALVES)
        self.step(NORTH, **{"north.py": more["north.py"]})
        self.step(SOUTH, **{"south.py": more["south.py"]})
        self.assertRead(self.ended())

    def test_a_file_no_smaller_step_made_again_is_named_and_a_step_done_again_at_the_same_work_is_reviewed(self):
        third = table("third", 20)
        self.split({**HALVES, "third.py": third})
        self.away(*HALVES)
        self.step(NORTH, **{"north.py": HALVES["north.py"]})
        self.step(SOUTH, **{"south.py": HALVES["south.py"]})
        said = self.ended()
        self.assertHeld(said, {"third.py": (20, 0)})
        self.assertIn("20 lines of a split step, read by no review · third.py:1-20", said)
        self.again()
        self.step(SOUTH, "third.py", **{"third.py": third})  # the work is as it was, and so is the step's own done
        self.assertRead(self.ended())

    def test_code_a_split_step_took_out_is_held_until_a_smaller_step_takes_it_out_again(self):
        big = HALVES["north.py"] + HALVES["south.py"]
        self.split({"new.py": "new = 1\n"}, {"big.py": big}, gone=["big.py"])
        self.step(NORTH, **{"new.py": "new = 2\n"})
        self.step(SOUTH, **{"newer.py": "newer = 1\n"})
        said = self.ended()
        self.assertHeld(said, {"big.py": (0, 180)})
        self.assertIn("180 taken out of a split step, read by no review · big.py", said)
        self.again()
        self.step(NORTH, **{"big.py": [big, HALVES["south.py"]]})
        self.step(SOUTH, "big.py")
        self.assertRead(self.ended())

    def test_one_file_made_again_in_halves_passes_and_each_review_reads_its_own(self):
        both = HALVES["north.py"] + HALVES["south.py"]
        self.split({"both.py": both})
        self.step(NORTH, "both.py", **{"both.py": HALVES["north.py"]})
        self.step(SOUTH, **{"both.py": both})
        self.assertRead(self.ended())
        self.assertEqual([sum(signs[("both.py", "+")].values()) for signs in self.given.values()], [90, 90])


if __name__ == "__main__":
    unittest.main()
