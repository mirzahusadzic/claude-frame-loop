"""Lines of a split step that say little by themselves, as a blank one between two or some that come back beside the
place of another step's, and code a review could be sent only once its plan had finished. None of them is taken for
work of a step that it is not, opens one that passed, or holds a task again."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest
from unittest import mock

from reviewed import KEEPS, ONE, states
from scene import never_finished
from splits import HALVES, Split
from test_finished_stays_closed import held
from test_passage import prompted
from test_unreviewed import NORTH, SOUTH, table

from frameloop import finish, work

LINES = {
    "A": "first = 1\n",
    "x": "x = 'one'\n",
    "y": "y = 'two'\n",
    ".": "\n",
    "q": "q = 'three'\n",
    "r": "r = 'four'\n",
}
LINES |= {"1": "p1 = 1\n", "2": "p2 = 2\n", "3": "p3 = 3\n", "B": "last = 1\n"}


def text(said: str) -> str:
    """A file of a few lines, each by its letter, a dot for a blank one."""
    return "".join(LINES[each] for each in said)


class SameLinesTests(Split):
    def taken(self, path: str) -> list:
        """The lines the newest turn's end keeps as taken out of a file, a text a stretch, and where each stood."""
        turns = [each for each in work.chain(self.scene.project, self.scene.where).snaps if each.kind == "turn"]
        found = []
        for cut in dict(turns[-1].taken or ()).get(path, ()):
            was = work.lines(self.scene.project, self.scene.where, cut.tree, path)
            found.append(("".join(was[cut.start : cut.end]), cut.first, cut.last))
        return found

    def assertPassed(self) -> None:
        """Both smaller steps stand as passed, and no code of the split holds the task open."""
        stands = states(self.scene)
        self.assertEqual({stands[each] for each in (NORTH, SOUTH)}, {"fulfilled"})
        self.assertNotEqual(stands[ONE], "open")

    def test_a_blank_line_of_the_split_steps_own_is_kept_as_nothing_taken_out(self):
        def then():
            self.scene.hook("Stop", stop_hook_active=False)
            prompted(self.scene)
            self.step(KEEPS, **{"s.py": text("AB")})

        self.split({**HALVES, "s.py": text("Ax.yB")}, {"s.py": text("AxyB")}, then=then)
        self.step(NORTH, *HALVES, **{"north.py": HALVES["north.py"], "s.py": [text("Ax.yB"), text("AB")]})
        self.step(SOUTH, **{"south.py": HALVES["south.py"]})
        self.assertRead(self.ended())
        self.assertEqual(self.taken("s.py"), [(text("xy"), 1, 1)])  # the two lines it made again, and no blank one

    def test_lines_that_come_back_beside_the_place_of_another_steps_are_no_part_of_it(self):
        never_finished(self)
        self.split({**HALVES, "s.py": text("AqB")}, {"s.py": text("Aq123B")})
        self.step(NORTH, *HALVES, **{"north.py": HALVES["north.py"], "s.py": text("AB")})
        self.step(SOUTH, **{"south.py": HALVES["south.py"]})
        self.assertHeld(self.ended(), {"s.py": (0, 3)})
        self.by_hand("s.py", text("Ar123B"), text("r"))  # what the split step took out is back, beside a new line
        self.ended()
        self.assertEqual(self.taken("s.py"), [(text("q"), 1, 2)])  # its place holds the new line alone
        self.assertPassed()
        self.by_hand("s.py", text("Ar12qB"))  # a line that reads as the one taken out, but not where that stood
        self.assertPassed()

    def test_a_plan_that_finished_is_not_opened_by_code_no_review_could_be_sent_then(self):
        files = {**HALVES, "third.py": table("third", 20)}
        self.split(files, {".gitattributes": "third.py linguist-generated\n"})
        self.larger()  # so the task can be asked about beside both steps, and its plan finish
        self.away(*HALVES)
        self.step(NORTH, **{"north.py": HALVES["north.py"]})
        self.step(SOUTH, **{"south.py": HALVES["south.py"]})
        said = self.ended()
        self.assertEqual((states(self.scene)[ONE], len(held(self.scene))), ("fulfilled", 1), said)
        self.by_hand(".gitattributes", "")
        self.assertEqual(states(self.scene)[ONE], "fulfilled")
        with mock.patch.object(finish, "taken", side_effect=lambda where, tree, on: tree):  # were it open still
            self.assertEqual(states(self.scene)[ONE], "open")


if __name__ == "__main__":
    unittest.main()
