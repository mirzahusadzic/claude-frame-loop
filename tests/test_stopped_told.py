"""The page on checking tells that a stopped turn leaves nothing waiting, and what may still hold an answer."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest
from pathlib import Path

from frameloop import watch

PAGE = (Path(__file__).resolve().parent.parent / "docs" / "checking.md").read_text("utf-8")


class StoppedToldTests(unittest.TestCase):
    def setUp(self):
        section = PAGE.split("\n- **How long it waits.** ", 1)[1].split("\n- **", 1)[0]
        self.said = " ".join(section.split())

    def test_neither_an_ok_nor_a_typed_answer_waits_once_the_turn_is_stopped(self):
        self.assertIn("refused or stopped is let go as its turn ends", self.said)
        self.assertIn("neither your OK in the picker nor what you type waits for it", self.said)
        self.assertNotIn("next message", self.said)

    def test_an_agents_command_still_holds_it_and_for_how_long(self):
        self.assertIn("up to an hour", self.said)
        self.assertEqual(watch.CALL_SECONDS, 3600)


if __name__ == "__main__":
    unittest.main()
