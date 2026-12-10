"""A failed check's last lines of output, told to the session alone at its next prompt, so its cause needs no rerun
by hand; nothing of it where it looks like it holds a secret, and the person's block as it was."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

from scene import C, Scene, shop

from frameloop import machine, work

FAILING = "printf 'first line\\nAssertionError: 2 != 3\\n'; exit 1"
SECRET = "printf 'token ghp_abcdefghijklmnopqrstuvwxyz0123456789AB\\n'; exit 1"


def aside_after(test, command):
    """A piece C done with one command, which fails: the turn row's aside, for the session alone, and what the person
    read."""
    scene = Scene(test)
    shop(scene, holds=[{"words": "The tests pass.", "command": command, "piece": C}], on=False)
    told = scene.person(lambda: (scene.declare("", C), scene.write("limits/count.py", "x = 1\n"), scene.done(C)))
    turns = [row for row in machine.logged(scene.where) if row.get("event") == "turn"]
    return turns[-1].get("aside") or [], told


class OutputTests(unittest.TestCase):
    def test_a_failed_checks_last_lines_go_to_the_session_alone(self):
        aside, told = aside_after(self, FAILING)
        self.assertIn("    AssertionError: 2 != 3", aside)
        self.assertNotIn("AssertionError", told)  # the person's block keeps its own line

    def test_output_that_looks_like_a_secret_is_never_told(self):
        aside, _ = aside_after(self, SECRET)
        self.assertFalse([line for line in aside if "ghp_" in line])

    def test_the_tail_keeps_the_last_lines_alone(self):
        many = "".join(f"line {n}\\n" for n in range(100))
        ran = work.run(f"printf '{many}'; exit 1", Scene(self).project, 10)
        lines = ran.tail.splitlines()
        self.assertEqual((len(lines), lines[-1]), (work.TAIL_LINES, "line 99"))


if __name__ == "__main__":
    unittest.main()
