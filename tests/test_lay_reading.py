"""Laying out keeps a reading beside the commands of every task that says what the software does: a command shows
only what it tests, so a behaviour task never stands on one command alone, and no reading is dropped to make a task
pass. A task no line of an account could show, as a test or a heading, still takes a command alone."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

from scene import Scene

ASKED = "The list keeps notes in the order they came, and the README tells how."


def laid(test) -> str:
    """What `propose` answers a title alone, as the band sends it first: the lay prompt and its rules, as the session
    reads them, each run of spaces one."""
    scene = Scene(test)
    scene.hook("UserPromptSubmit", prompt=ASKED)
    said = scene.propose({"title": "Notes", "asked": ASKED, "laid": None})
    test.assertIsNone(said["id"], said)
    return " ".join(f"{said['lay']}\n{said['said']}".split())


class LayReadingTests(unittest.TestCase):
    def test_laying_out_asks_a_reading_beside_commands(self):
        told = laid(self)
        self.assertIn("A command shows only what it tests", told)
        self.assertIn(
            "Every task that says what the software does keeps a reading of that behaviour, an item checked seen, "
            "beside its commands",
            told,
        )

    def test_laying_out_never_drops_a_reading_to_pass(self):
        self.assertIn("no reading is ever dropped to make a task pass", laid(self))

    def test_one_command_no_longer_stands_for_a_task(self):
        told = laid(self)
        self.assertNotIn("the task then passes by the command", told)  # one command no longer settles a behaviour
        self.assertIn(
            "A declared commitment that no line of an account could show takes a command as its own check", told
        )
        self.assertIn("«It has a heading of its own.»", told)  # a heading still takes a command alone

    def test_an_exact_fact_task_takes_its_command_as_its_own_check(self):
        told = laid(self)
        self.assertIn(  # an exact fact alone takes its command, the behaviour it serves read apart
            "so does a task that is an exact fact alone, as a file's digest or a version string, any behaviour it "
            "serves staying a promise of its own with its reading",
            told,
        )


if __name__ == "__main__":
    unittest.main()
