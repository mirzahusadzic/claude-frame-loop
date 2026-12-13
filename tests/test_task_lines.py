"""A task read now that fails, is not seen or not sure hands the agent alone the lines of what changed it was read
against, as a part of a piece does, and the person's block tells the task as it did."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

from scene import shown
from test_judged import SAID, TASK, done_turn, row_id, tasked

from frameloop import machine, words

LINES = ("Notes are kept in the order they came.", "A test lists them.")  # the account SAID tells


def missed(test) -> tuple:
    """TASK's piece done, its parts passing and the task's own reading not passing: what the agent is given aside,
    and what the person is shown."""
    scene, handle = tasked(test)
    readers = {"reading-": "rests", "reading-" + row_id(scene, TASK)[:16]: "gap"}
    scene.fakes(claude={"result": SAID}, gadfly={"readers": readers})
    person = shown(done_turn(scene, handle))
    turn = [row for row in machine.logged(scene.where) if row.get("event") == "turn"][-1]
    return turn.get("aside") or [], person


class TaskLinesTests(unittest.TestCase):
    def test_a_task_that_misses_hands_the_agent_its_lines(self):
        aside, _ = missed(self)
        lead = words.read_against([TASK])
        self.assertEqual(aside.count(lead), 1, aside)
        under = aside[aside.index(lead) + 1 :]
        for line in LINES:
            self.assertEqual(under.count(f"  {line}"), 1, under)

    def test_the_block_shows_a_task_that_misses_as_before(self):
        _, person = missed(self)
        self.assertIn(TASK, person)
        self.assertNotIn(words.read_against([TASK]), person)
        for line in LINES:
            self.assertNotIn(line, person)


if __name__ == "__main__":
    unittest.main()
