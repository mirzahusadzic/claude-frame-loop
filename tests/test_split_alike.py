"""Lines of a split step that read the same as others, as one brace of two: each that comes back, or is made again, is
so for one alone, so none passes unread and none is held once it was read. A hand's line beside them is no step's."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

from splits import HALVES, Split
from test_unreviewed import NORTH, SOUTH

PARTS = {"A": "def a():\n", "X": "x = 'by hand'\n", "}": "    }\n", "B": "end = 1\n"}


def as_text(said: str) -> str:
    """A file of a few lines, each by its letter."""
    return "".join(PARTS[each] for each in said.split())


class AlikeTests(Split):
    def braces(self, by_hand, *made):
        """The large step takes one brace of two, a hand puts X in, and the first smaller step writes each text of
        `made` in turn, the last without a brace."""
        self.split({"r.py": as_text("A } B"), **HALVES}, {"r.py": as_text("A } } B")})
        self.by_hand("r.py", as_text(by_hand), as_text("X"))
        self.away(*HALVES)
        self.step(NORTH, **{"north.py": HALVES["north.py"], "r.py": [as_text(each) for each in made]})
        self.step(SOUTH, **{"south.py": HALVES["south.py"]})
        return self.ended()

    def test_the_brace_nobody_read_is_held_and_one_put_back_and_taken_out_again_is_read(self):
        self.assertHeld(self.braces("A X } B", "A X B"), {"r.py": (0, 1)})
        self.again()
        self.step(NORTH, **{"r.py": [as_text("A } X B"), as_text("A X B")]})  # on the other side of the hand's line
        self.assertRead(self.ended())
        self.assertNotIn(PARTS["X"].strip(), str(self.given))

    def test_braces_a_hand_put_back_as_it_put_a_line_in_are_read_once_a_step_takes_them_out(self):
        self.assertRead(self.braces("A X } } B", "A X B"))

    def test_lines_that_all_read_the_same_are_each_read_whatever_a_smaller_step_had_put_beside_them(self):
        line = "x_0 = 'a made-up note of the notes'\n"
        self.split({"north.py": line * 180})
        self.by_hand("north.py", line * 184, line * 4)
        self.step(NORTH, **{"north.py": line * 186})
        self.step(SOUTH, **{"north.py": line * 189})
        self.assertHeld(self.ended(), {"north.py": (180, 0)})
        self.again()
        self.step(NORTH, "north.py", **{"north.py": line * 94})
        self.step(SOUTH, **{"north.py": line * 184})
        self.assertRead(self.ended())


if __name__ == "__main__":
    unittest.main()
