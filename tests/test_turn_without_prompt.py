"""A turn with no prompt kept, as where its prompt's hook failed, or another plugin's Stop hook sent the session on. It
begins after the turns that ended before its first call, so what another session finished then stays finished."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

from desk import FIRST, PASSED, Desk
from reviewed import FINDS, KEEPS

from frameloop import piece, work

KEPT = "def kept(notes):\n    return notes\n"
FOUND = "def found(notes, word):\n    return [note for note in notes if word in note]\n"


def row(event, session, at=None, **more):
    """A row of the log, with the number of the watch's entry it was logged after."""
    return {"event": event, "session": session, "tree": "t", "watch": {"n": at}, **more}


class BesideAFinishedStepTests(unittest.TestCase):
    def test_one_with_a_step_of_its_own_passes_that_and_leaves_the_other_passed(self):
        desk = Desk(self)
        desk.made(FIRST, KEEPS, "keep.py", KEPT)
        desk.ends(FIRST)
        self.assertEqual(desk.stand()[0], PASSED)
        desk.made("third", FINDS, "find.py", FOUND)
        self.assertNotIn("linked to a task", desk.ends("third"))
        self.assertEqual(desk.stand(), (PASSED, PASSED))
        self.assertEqual(desk.sent("kept", "found"), [["kept"], ["found"]])


class WhereItBeganTests(unittest.TestCase):
    """The snapshot a turn of the session «me» began at, by the log's rows, `c0` the first of the chain's four."""

    held = work.Chain([work.Snap(f"c{n}", "t", "turn", "other", None, ()) for n in range(4)], False, False)

    def began(self, *rows, asked=None):
        return piece.began(self.held, list(rows), "me", asked)

    def test_at_its_first_prompt_where_that_was_kept(self):
        rows = row("ended", "other", 1, commit="c0"), row("prompt", "me", 2, commit="c1")
        self.assertEqual(self.began(*rows, row("marker", "me", 3), asked="c1"), "c1")

    def test_after_the_turns_that_ended_before_its_first_call(self):
        ended = [row("ended", "other", n, commit=f"c{n}") for n in range(3)]
        self.assertEqual(self.began(*ended[:2], row("marker", "me", 1), ended[2]), "c1")
        self.assertEqual(self.began(*ended), "c2")  # it made none

    def test_after_those_that_ended_before_that_call_began_where_one_ended_as_it_ran(self):
        rows = row("ended", "other", 1, commit="c0"), row("ended", "other", 5, commit="c1")
        self.assertEqual(self.began(*rows, row("stray", "me", 6, begun=3)), "c0")

    def test_before_a_prompt_that_came_in_mid_work(self):
        rows = row("ended", "other", 1, commit="c0"), row("marker", "me", 2), row("prompt", "me", 3, commit="c1")
        self.assertEqual(self.began(*rows, asked="c1"), "c0")

    def test_at_its_own_last_turns_end_and_never_before_it(self):
        rows = row("ended", "other", 1, commit="c0"), row("ended", "me", 2, commit="c1")
        self.assertEqual(self.began(*rows, row("marker", "me", 3)), "c1")

    def test_nowhere_known_where_no_row_before_it_names_a_snapshot(self):
        self.assertIsNone(self.began())
        self.assertIsNone(self.began(row("ended", "me", 1), row("marker", "me", 2)))  # as an older release logged it


if __name__ == "__main__":
    unittest.main()
