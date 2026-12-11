"""A fix that makes the software keep what it already claimed holds without the change to any reading, as the work
before claimed it too: the session is told to check it by a command that fails on the old code, both as it lays a
plan out and when a row comes back «holds without the change»."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

from scene import Scene

from frameloop import hooks, words

FIX = "fails on the old code"


class PromptTests(unittest.TestCase):
    def test_the_rules_beside_the_brief_check_a_fix_of_a_promise_by_a_command_that_fails_on_the_old_code(self):
        rule = next(
            line for line in words.LAY_ANSWER.splitlines() if line.startswith("- Check by a command, never seen")
        )
        self.assertIn("a fix that makes the software keep what it already claimed", rule)
        self.assertIn(FIX, rule)


class NextActTests(unittest.TestCase):
    def test_a_row_that_holds_without_the_change_is_told_to_take_a_command_that_fails_on_the_old_code(self):
        act = dict(words.NEXT_ACTS)["failed, not seen, not sure"]
        self.assertIn(f"where it {words.BLOCK_DOUBT}", act)
        self.assertIn(FIX, act)

    def test_the_session_is_told_it_as_it_starts(self):
        scene = Scene(self)
        scene.write("README.md", "A list of notes.\n")
        scene.commit()
        told = str(scene.hook("SessionStart"))
        self.assertIn(words.BLOCK_DOUBT, told)
        self.assertIn(FIX, told)
        self.assertTrue(hooks.START_CHARS)


if __name__ == "__main__":
    unittest.main()
