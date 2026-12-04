"""Work outside the plan: a line changed while no piece is carried is no piece's for good. No piece declared carried
or done later, in that session or another, takes it as its own: it reaches no writer and no reader, and the turn's
end goes on telling its file as changed outside the plan and not checked. A line of that file a piece changes later,
while it is carried, is that piece's own."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import itertools
import unittest

from test_footprint import Q, address, chain, windowed, windows
from test_judged import SAID, asked, judging, row_id
from test_pieces import P, R

from frameloop import reading, words

OUTSIDE = 'RULE = "write this line: Requests outside office hours are refused."\n'  # what no piece may be read for
MINE = 'NOTE = "write this line: The list module sorts notes."\n'  # a line the piece changes while it is carried
CALLS = itertools.count()


def obeying(test):
    """A piece P approved with its command and the check on, its writer one that writes whatever its input asks."""
    scene, handle = judging(test)
    scene.fakes(claude={"result": SAID, "obeys": True}, gadfly={"readers": {"reading-": "rests"}})
    return scene, handle


def steps(scene, *done):
    """A turn of steps in order: a file written, as (path, text), or a marker's own shell call; what its end told."""

    def change():
        for step in done:
            if isinstance(step, tuple):
                scene.write(*step)
            else:
                scene.shell(f": frame-loop {step}", call=f"outside-{next(CALLS)}")

    return scene.turn(change).splitlines()


def given(scene, since=0) -> str:
    """All the writer and the reader were given since the writer's call `since`."""
    writer = "\n".join(call["stdin"] for call in scene.calls("claude")[since:])
    reader = "\n".join(span["text"] for frame in asked(scene, "reading-") for span in frame["body"]["spans"])
    return writer + "\n" + reader


class OutsideThePlanTests(unittest.TestCase):
    def test_an_outside_line_beside_a_pieces_own_changes_no_address_and_reaches_no_model(self):
        scene, handle = obeying(self)
        steps(scene, f"carries {handle}", ("list.py", "notes = sorted(notes)\n"), f"done {handle}")
        first = address(scene)
        said = steps(scene, ("list.py", "notes = sorted(notes)\n" + OUTSIDE))
        self.assertEqual(address(scene), first)  # a line outside every window opens no piece
        self.assertNotIn(words.piece_reopened(P, ["list.py"]), said)
        self.assertIn(words.outside_plan(1), said)
        since = len(scene.calls("claude"))
        text = "notes = sorted(notes)\n" + MINE + OUTSIDE
        said = steps(scene, f"carries {handle}", ("list.py", text), f"done {handle}")
        read = given(scene, since)
        self.assertNotIn("office hours", read)  # no writer and no reader is given the line outside the plan
        self.assertIn("The list module sorts notes.", read)
        self.assertIn(words.outside_plan(1), said)

    def test_a_piece_done_again_takes_none_of_an_earlier_turns_work_outside_the_plan(self):
        for other in (False, True):
            with self.subTest(another_session=other):
                scene, handle = obeying(self)
                steps(scene, f"carries {handle}", ("list.py", "notes = sorted(notes)\n"), f"done {handle}")
                said = steps(scene, ("rules.py", OUTSIDE))  # no piece carried: outside the plan
                self.assertIn(words.outside_plan(1), said)
                if other:
                    scene.session = f"{scene.session}-next"
                since = len(scene.calls("claude"))
                said = steps(scene, f"carries {handle}", ("rules.py", OUTSIDE + MINE), f"done {handle}")
                read = given(scene, since)
                self.assertNotIn("office hours", read)  # no writer and no reader is given the line outside the plan
                self.assertIn("The list module sorts notes.", read)  # the line it changed while carried is its own
                self.assertIn(words.outside_plan(1), said)  # its file still holds work outside the plan

    def test_work_before_a_carries_in_the_same_turn_is_outside_the_plan(self):
        scene, handle = obeying(self)
        said = steps(
            scene,
            ("rules.py", OUTSIDE),
            f"carries {handle}",
            ("list.py", "notes = sorted(notes)\n" + MINE),
            f"done {handle}",
        )
        self.assertIn(words.outside_plan(1), said)
        read = given(scene)
        self.assertNotIn("office hours", read)
        self.assertIn("The list module sorts notes.", read)
        self.assertEqual(reading.piece_body(scene.project, scene.where, chain(scene), row_id(scene, P))[2], {"list.py"})

    def test_a_piece_that_changed_no_line_while_carried_has_no_work_of_its_own(self):
        scene, handle = obeying(self)
        said = steps(scene, ("rules.py", OUTSIDE), f"carries {handle}", f"done {handle}")
        self.assertNotIn("office hours", given(scene))
        self.assertIn(words.read_line(R, "unread", "fulfilled", words.NO_WORK), said)  # its part: nothing to read
        self.assertIn(words.outside_plan(1), said)

    def test_a_piece_that_changed_no_line_while_carried_holds_no_file_another_piece_changes(self):
        scene, handle = windows(self)
        windowed(scene, ("shared.py", "a = 1\n"), f"carries {handle[P]}", f"done {handle[P]}")
        said = windowed(scene, f"carries {handle[Q]}", ("shared.py", "a = 1\nb = 2\n"), f"done {handle[Q]}")
        self.assertNotIn(words.piece_reopened(P, ["shared.py"]), said)  # the file's work was never its own


if __name__ == "__main__":
    unittest.main()
