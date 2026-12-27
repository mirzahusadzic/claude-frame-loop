"""What sent a whole plan back for its form: a row a few characters past what the picker shows best."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

from scene import Scene
from test_ledger import declared, entry, lay

from frameloop import words

TASK = "Notes stay in order."
ON_TASK = [{"kind": "item", "id": "T1"}]


def sized(n):
    """A plain row of exactly n characters."""
    said = "The list keeps every note in the order it came and shows beside each one the day it was " + "added " * 9
    return said[: n - 1].rstrip().ljust(n - 1, "s") + "."


class LengthTests(unittest.TestCase):
    def test_a_row_of_up_to_a_hundred_characters_is_taken_as_it_comes(self):
        for n in (81, 92, 100):
            with self.subTest(n=n):
                row, step = sized(n), sized(n)[:-2] + "x."
                self.assertEqual((len(row), len(step)), (n, n))
                draft = lay([declared("T1", TASK), entry("R1", row, rests=ON_TASK)], [(step, ["R1"])])
                kept = Scene(self).propose(draft)
                self.assertEqual((kept["faults"], kept["said"]), ([], words.PROPOSED.format(id=kept["id"])))

    def test_so_is_a_question_of_that_length(self):
        asks = entry("Q1", "The order is by day.", {"how": "person", "words": sized(100)[:-1] + "?"}, ON_TASK)
        kept = Scene(self).propose(lay([declared("T1", TASK), asks], [("Notes keep one order.", ["Q1"])]))
        self.assertEqual(kept["faults"], [])


if __name__ == "__main__":
    unittest.main()
