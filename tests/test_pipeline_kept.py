"""The pipeline is not nerfed: in a plan whose every command passes, the reader is still asked each row seen in the
work in its check's words, each choice the person settled in its own words, and the person's task above them in
theirs. A command passing stands for none of them."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

from scene import by_command, declared, entry, on_item
from test_settled_choice import IN_GUIDE, MEMBER, RIGHT, SETTLE, VIS_FIRST, guided, questions

from frameloop import reading

TASK = "The guide of the islands puts Vis first."
SEEN_ROW = "The guide names each island on a line."
SEEN_CHECK = "The guide shows one island on each line."


class PipelineKeptTests(unittest.TestCase):
    def test_every_reading_is_asked_while_every_command_passes(self):
        items = [
            declared("UP1", TASK),
            entry("R", SEEN_ROW, {"how": "seen", "words": SEEN_CHECK}, [on_item("UP1")]),
            entry("IN1", VIS_FIRST, SETTLE, [on_item("UP1")], "interpretation", layer="user_posture"),
            entry("C", IN_GUIDE, by_command("Find Vis.", MEMBER), [on_item("UP1")]),
        ]
        scene = guided(self, items, 1, guide=RIGHT)
        asked = questions(scene)
        self.assertIn(reading.question(SEEN_CHECK), asked)  # a row seen in the work, in its check's words
        self.assertIn(reading.question(VIS_FIRST), asked)  # the settled choice, in its own words
        self.assertTrue(any(TASK in text for text in asked))  # the person's task above, in theirs
        self.assertEqual(scene.standing("", TASK).tension, "fulfilled")


if __name__ == "__main__":
    unittest.main()
