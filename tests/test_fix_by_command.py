"""A fix that makes the software keep what it already claimed shows nothing new in its change: the session is told to
check it by a command that fails on the old code as it lays a plan out."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

from frameloop import words

FIX = "fails on the old code"


class PromptTests(unittest.TestCase):
    def test_the_rules_beside_the_brief_check_a_fix_of_a_promise_by_a_command_that_fails_on_the_old_code(self):
        rule = next(
            line for line in words.LAY_ANSWER.splitlines() if line.startswith("- Check by a command, never seen")
        )
        self.assertIn("a fix that makes the software keep what it already claimed", rule)
        self.assertIn(FIX, rule)


if __name__ == "__main__":
    unittest.main()
