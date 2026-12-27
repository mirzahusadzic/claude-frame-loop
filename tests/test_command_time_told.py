"""The time a session is told a plan's command may take: enough for the real tests of the work, and no more than a
turn's end can give every command of a plan and still review its steps."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import re
import unittest

from test_propose_text import FIELDS, FRONT

from frameloop import hold, hooks, review, words

EACH, ALL = (int(n) for n in re.findall(r"within (\d+)", FIELDS["command"]))


class CommandTimeTests(unittest.TestCase):
    def test_a_real_test_suite_fits(self):
        self.assertEqual((EACH, ALL), (30, 60))
        self.assertIn("time for the real tests of the work", FIELDS["command"])

    def test_a_turns_end_gives_each_command_that_time_and_time_is_left_to_review(self):
        self.assertLess(ALL + review.CALL_SECONDS, hooks.STOP_SECONDS)
        left = hooks.STOP_SECONDS
        for after in range(ALL // EACH - 1, -1, -1):  # each command as long as it may be, one after another
            self.assertGreaterEqual(hold.share(left, after), EACH)
            left -= EACH

    def test_it_says_when_the_command_runs_and_what_becomes_of_a_slower_one(self):
        self.assertIn("as the turn that finished its step ends", FIELDS["command"])
        self.assertIn("you run yourself before the step is done, and tell the person its result", FIELDS["command"])

    def test_no_other_text_tells_another_time(self):
        for text in (
            FRONT,
            words.LAY_ANSWER,
            words.PROPOSE,
            *(said for name, said in FIELDS.items() if name != "command"),
        ):
            self.assertEqual(re.findall(r"\d+ (?:seconds|minutes?)", text), [])


if __name__ == "__main__":
    unittest.main()
