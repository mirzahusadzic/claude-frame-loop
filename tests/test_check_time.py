"""A check's own time at a turn's end: each command may take what is left less a reserve for each one still to come,
so one slow check fails as late alone, and the checks after it still run."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import time
import unittest
from unittest import mock

from scene import C, Scene, shop, told_pieces

from frameloop import hold, hooks, words


class ShareTests(unittest.TestCase):
    def test_a_slow_check_fails_as_late_alone_and_the_checks_after_it_still_run(self):
        scene = Scene(self)
        holds = [
            {"words": "The whole suite passes.", "command": "sleep 30", "piece": C},
            {"words": "The page builds.", "command": "true", "piece": C},
            {"words": "The lint is clean.", "command": "true", "piece": C},
        ]
        shop(scene, holds=holds, on=False)
        began = time.monotonic()
        with mock.patch.object(hooks, "STOP_SECONDS", 8), mock.patch.object(hold, "RESERVE", 2):
            pieces = told_pieces(
                scene.turn(lambda: (scene.declare("", C), scene.write("web/page.py", "changed\n"), scene.done(C)))
            )
        self.assertLess(time.monotonic() - began, 8)
        late = words.CHECK_RESULT.format(words="The whole suite passes.", result=words.result_said("late"))
        self.assertIn(late, pieces)  # a line of its own, after the turn's line
        self.assertIn(words.HELD.format(n=2), pieces)  # the two after it ran, and held

    def test_many_checks_each_keep_an_even_share_rather_than_a_moment(self):
        # past STOP_SECONDS / RESERVE commands, the reserve for those to come once left the first a moment each, so a
        # check that takes a second or two failed as timed out though the time for all of them was there
        scene = Scene(self)
        holds = [{"words": "The whole suite passes.", "command": "sleep 1.5", "piece": C}] + [
            {"words": f"The check {k} holds.", "command": "true", "piece": C} for k in range(6)
        ]
        shop(scene, holds=holds, on=False)
        with mock.patch.object(hooks, "STOP_SECONDS", 20), mock.patch.object(hold, "RESERVE", 5):
            pieces = told_pieces(
                scene.turn(lambda: (scene.declare("", C), scene.write("web/page.py", "changed\n"), scene.done(C)))
            )
        late = words.CHECK_RESULT.format(words="The whole suite passes.", result=words.result_said("late"))
        self.assertNotIn(late, pieces)
        self.assertIn(words.HELD.format(n=7), pieces)  # each ran in its share, and held

    def test_a_check_keeps_at_least_an_even_share_of_the_time_left(self):
        self.assertEqual(hold.share(540.0, 22), 540.0 / 23)  # 23 to run: the reserve alone would leave a moment
        self.assertEqual(hold.share(540.0, 3), 540.0 - 3 * hold.RESERVE)  # few to run: the reserve rules

    def test_a_check_with_none_after_it_may_take_all_the_time_left(self):
        left = 100.0
        self.assertEqual(hold.share(left, 0), left)
        self.assertEqual(hold.share(left, 3), left / 4)  # little left: an even share, more than the reserve leaves
        self.assertGreater(hold.share(10.0, 50), 0)  # never less than a moment of its own


if __name__ == "__main__":
    unittest.main()
