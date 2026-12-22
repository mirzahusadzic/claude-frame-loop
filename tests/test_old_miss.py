"""A step an earlier release's check failed is no longer read from that answer: the status says no review is kept for
it, the next acts say to declare it done again, and its next done brings one review, never a turn's end before it."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

from midturn import MISSED, MISSED_ROW, OPEN, PASSED, mid_turn
from reviewed import asked, ends, states

from frameloop import words

NONE_KEPT = "no review kept"


def told_of(scene, said) -> str:
    """The status's own line for a row."""
    lines = scene.by_hand("status")[1].splitlines()
    return next(line for line in lines if line.endswith(said) or f"{said}{words.SEP}" in line)


class OldMissTests(unittest.TestCase):
    def test_the_status_says_no_review_is_kept_for_an_earlier_miss(self):
        scene = mid_turn(self)
        unread = words.claim("unread", MISSED, "fulfilled", False, {})
        self.assertEqual(told_of(scene, MISSED), words.SEP.join([unread, NONE_KEPT]))
        self.assertNotIn(NONE_KEPT, told_of(scene, PASSED))  # an earlier pass still stands
        ends(scene)
        self.assertEqual(told_of(scene, MISSED), words.SEP.join([unread, NONE_KEPT]))  # owed by no turn's end
        self.assertNotIn(NONE_KEPT, told_of(scene, OPEN))

    def test_the_next_acts_say_to_declare_it_done_again(self):
        self.assertEqual(dict(words.NEXT_ACTS)[f"not read, {NONE_KEPT}"], "declare the piece done again")
        self.assertIn(f"  not read, {NONE_KEPT} → declare the piece done again", words.briefing())

    def test_the_line_for_work_with_no_piece_is_found_by_its_state(self):
        self.assertIn("no piece carried → carry the piece before the edit", words.UNDECLARED_HOW)
        self.assertIn("no piece carried", words.strayed(["keep.py"]))

    def test_its_next_done_brings_one_review_and_no_turns_end_before_it(self):
        scene = mid_turn(self)
        ends(scene)  # the turn's own step alone
        scene.hook("UserPromptSubmit", prompt="Go on.")
        ends(scene)
        self.assertNotIn([MISSED_ROW], asked(scene))
        before = len(scene.calls())
        scene.hook("UserPromptSubmit", prompt="Go on.")
        scene.done(MISSED)
        ends(scene)
        self.assertEqual(asked(scene)[before:], [[MISSED_ROW]])
        self.assertEqual(states(scene)[MISSED], "fulfilled")


if __name__ == "__main__":
    unittest.main()
