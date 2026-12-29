"""Each line a step added is in the review of at least one step, whatever a later step did around it in the same file:
moved another line past it, or changed two lines far apart in a file with parts that repeat. A step that takes out
another's new line and puts it back is given it, however the two texts were compared, and a line no step wrote is
never given as a step's new one."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import collections
import json
import random
import unittest
from unittest import mock

from reviewed import FINDS, KEEPS, ONE, TWO, ends, planned, states
from test_large_file import rows, step

from frameloop import compare, piece


def changed(scene, row):
    """The lines the newest review of a row was given as added and as taken out, each without what follows its name."""
    sent = [json.loads(call["stdin"]) for call in scene.calls()]
    patch = next(each["patch"] for each in reversed(sent) if row in str(each["items"]))
    return [line.split("] ", 1)[1].split(" ")[0] for line in patch.split("\n") if "] +" in line or "] -" in line]


class EveryLineReadTests(unittest.TestCase):
    def both(self, text, first, second):
        """What each step's review was given, of a file that one step and then another changed in one turn."""
        scene = planned(self, files={"book.py": text})
        step(scene, KEEPS, "book.py", first)
        step(scene, FINDS, "book.py", second)
        said = ends(scene)[1]
        self.assertEqual({states(scene)[task] for task in (ONE, TWO)}, {"fulfilled"}, said)
        return changed(scene, "listed once"), changed(scene, "A word gives")

    def test_a_line_that_a_later_step_moved_another_past_is_read(self):
        text = "x = 1\ny = 1\nz = 1\n"
        first, second = self.both(
            f"{text}last = 1\n",
            f"{text}last = 1\nalpha = 1\nmore = 1\n",
            f"{text}alpha = 1\nlast = 1\nbeta = 1\nmore = 1\n",
        )
        self.assertEqual((first, second), (["+more"], ["+alpha", "+beta"]))

    def test_a_line_of_the_projects_own_is_shown_as_moved_and_one_taken_out_as_taken_out(self):
        text = "x = 1\ny = 1\nz = 1\n"
        first, second = self.both(
            f"{text}last = 1\n", f"last = 1\n{text}alpha = 1\nmore = 1\n", f"last = 1\n{text}more = 1\nbeta = 1\n"
        )
        self.assertEqual((sorted(first), second), (["+last", "+more", "-last"], ["-alpha", "+beta"]))

    def test_the_lines_between_two_edits_far_apart_stay_their_own_steps(self):
        lines = (rows("old", 4000) * 2).splitlines(True)
        for end in (4249, 4250):  # the lines between them, squared: just within what is compared at once, and past it
            with self.subTest(end=end):
                made = list(lines)
                made[4000] = made[4001] = "alpha = 1\n"
                later = list(made)
                later[3750], later[end] = "beta = 1\n", "beta = 2\n"
                first, second = self.both(*("".join(each) for each in (lines, made, later)))
                self.assertEqual(sorted(first), ["+alpha", "+alpha", "-old_0", "-old_1"])
                self.assertEqual(sorted(second), ["+beta", "+beta", f"-old_{end - 4000}", "-old_3750"])

    def test_where_nothing_between_them_stands_once_each_line_is_still_read(self):
        lines = [*rows("old", 6000).splitlines(True), *["same = 0\n"] * 1400]
        made = list(lines)
        made[6700] = made[6701] = "alpha = 1\n"
        later = list(made)
        later[6100], later[7300] = "beta = 1\n", "beta = 1\n"
        first, second = self.both(*("".join(each) for each in (lines, made, later)))
        for name in ("+alpha", "+beta"):
            self.assertGreaterEqual((first + second).count(name), 2, (first, second))


class EveryEditReadTests(unittest.TestCase):
    """A step's side of a change alone, over edits at random: what stands after and not before is given as added by
    any diff, so counts say it with none made."""

    def woven(self, *windows):
        return piece._woven(["x"], [None], list(windows), frozenset("B"))

    def test_a_line_like_anothers_is_new_once_and_one_made_again_and_then_taken_out_is_taken_out(self):
        self.assertEqual(self.woven(("A", ["same", "x"]), ("B", ["same", "x", "same"])), ["same", "x"])
        again = [("A", ["x", "a"]), ("B", ["x"]), ("A", ["x", "c"]), ("B", ["x", "c", "a"])]
        self.assertEqual(self.woven(*again), ["x", "c"])
        self.assertEqual(self.woven(*again, ("A", ["d", "x", "c", "a"]), ("B", ["d", "x", "c"])), ["d", "x", "a", "c"])

    def edited(self, chance, text, name):
        found = list(text)
        for _ in range(chance.randrange(1, 4)):
            at, size = chance.randrange(len(found) + 1), chance.randrange(1, 4)
            kind = chance.choice(("add", "replace", "take", "move"))
            part = found[at : at + size]
            if kind != "add":
                del found[at : at + size]
            if kind == "move":
                at = chance.randrange(len(found) + 1)
                found[at:at] = part
            elif kind != "take":
                found[at:at] = [f"{name}{chance.randrange(3)}\n" for _ in range(size)]
        return found

    def assertRead(self, old, windows):
        after = collections.Counter(windows[-1][1])
        before = [
            collections.Counter(piece._woven(list(old), [None] * len(old), windows, frozenset({name}))) for name in "AB"
        ]
        alone = all(by in "AB" for by, _ in windows)  # one that a hand moved is told as changed outside the plan
        for line, count in after.items():
            if line[0] in "ab" and alone:
                given = sum(max(0, count - each[line]) for each in before)
                self.assertGreaterEqual(given, count, (line, old, windows))
            elif line[0] == "h":
                self.assertGreaterEqual(min(each[line] for each in before), count, (line, old, windows))

    def test_no_line_a_step_added_is_missed_and_none_of_another_hands_is_given(self):
        chance = random.Random(4)
        for limits in ({"DEEP": compare.DEEP}, {"FINE": -1, "GAP": 4}, {"FINE": -1, "GAP": 0, "DEEP": 0}):
            with self.subTest(limits=limits), mock.patch.multiple(compare, **limits):
                for _ in range(1500):
                    old = [chance.choice("xyz") + "\n" if n % 2 else f"o{n}\n" for n in range(chance.randrange(3, 14))]
                    windows, text = [], old
                    for name in chance.choice(("AB", "ABAB", "AhB", "ABhA")):
                        text = self.edited(chance, text, name.lower())
                        windows.append((piece.UNSAID if name == "h" else name, text))
                    self.assertRead(old, windows)


if __name__ == "__main__":
    unittest.main()
