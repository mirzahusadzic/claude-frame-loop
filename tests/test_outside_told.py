"""A file outside the plan keeps the plan from being told ready."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

from reviewed import FINDS, KEEPS, ends, planned, work

from frameloop import words


def turned(scene, change) -> str:
    """What the person reads of a turn whose one call makes this change."""
    scene.hook("UserPromptSubmit", prompt="Go on.")
    scene.call(change)
    return ends(scene)[1]


class ReadyTests(unittest.TestCase):
    def test_a_plan_with_a_file_outside_it_is_not_told_ready(self):
        scene = planned(self)
        work(scene, KEEPS, "notes = []\n")
        work(scene, FINDS, "found = []\n")
        ends(scene)
        self.assertIn(words.READY, scene.by_hand("status")[1])
        self.assertIn("1 file changed outside a task", turned(scene, lambda: scene.write("beside.py", "B = 2\n")))
        said = scene.by_hand("status")[1]
        self.assertIn("files outside the plan (beside.py)", said)
        self.assertNotIn("ready", said)
        start = scene.hook("SessionStart", source="startup")["hookSpecificOutput"]["additionalContext"]
        self.assertNotIn(words.READY, start)
        turned(scene, lambda: (scene.project / "beside.py").unlink())
        self.assertIn(words.READY, scene.by_hand("status")[1])  # put back as it was, nothing lies outside

    def test_the_turn_that_changed_it_is_not_told_ready_to_the_session_either(self):
        scene = planned(self)
        work(scene, KEEPS, "notes = []\n")
        work(scene, FINDS, "found = []\n")
        ends(scene)
        turned(scene, lambda: scene.write("beside.py", "B = 2\n"))
        told = scene.hook("UserPromptSubmit", prompt="Next.")["hookSpecificOutput"]["additionalContext"]
        self.assertNotIn(words.READY, told)


if __name__ == "__main__":
    unittest.main()
