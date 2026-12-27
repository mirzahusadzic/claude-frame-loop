"""A command the person runs by `!` begins a turn with no prompt. What it changed is theirs: it is told, and neither
opens the turn again nor breaks a path rule, while the session's own change in that turn still does both."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

from desk import FIRST, PASSED, Desk
from reviewed import KEEPS

KEPT = "def kept(notes):\n    return notes\n"
LEFT = "kept as it is.txt"


class OwnCommandTests(unittest.TestCase):
    def setUp(self):
        self.desk = Desk(self, (FIRST,), rule=(LEFT,), files={LEFT: "One.\n"})
        self.scene = self.desk.scene
        self.desk.made(FIRST, KEEPS, "keep.py", KEPT)
        self.desk.ends(FIRST)
        self.assertEqual(self.desk.stand()[0], PASSED)

    def ends(self):
        """The turn's end, and whether it holds the turn open."""
        out = self.scene.hook("Stop", stop_hook_active=False)
        return out.get("decision") == "block", " ".join((out.get("reason") or out.get("systemMessage") or "").split())

    def test_a_finished_step_they_took_out_is_open_again_and_sends_nobody_back(self):
        (self.scene.project / "keep.py").unlink()
        held, told = self.ends()
        self.assertFalse(held, told)
        self.assertIn("open again", told)
        self.assertNotEqual(self.desk.stand()[0], PASSED)

    def test_the_sessions_own_change_beside_theirs_sends_it_back(self):
        self.scene.write("beside.py", "BESIDE = 1\n")  # by the person's command
        self.desk.write(FIRST, "keep.py", "def kept(notes):\n    return []\n")
        held, told = self.ends()
        self.assertTrue(held, told)
        self.assertIn("open again", told)

    def test_a_file_of_a_path_rule_they_changed_stands_as_they_left_it(self):
        self.scene.write(LEFT, "Two.\n")
        held, told = self.ends()
        self.assertFalse(held, told)
        self.assertNotIn("failed", told)
        self.desk.prompt(FIRST)
        self.desk.write(FIRST, LEFT, "One.\n")
        held, told = self.ends()
        self.assertTrue(held, told)  # the session put back what they changed
        self.assertIn("failed", told)


if __name__ == "__main__":
    unittest.main()
