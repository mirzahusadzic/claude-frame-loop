"""The check is not nerfed: in a plan whose every command passes, the review still answers for each row seen in the work
and each choice the person settled, each in its own words. A command passing stands for none of them."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

from reviewed import asked, states
from scene import declared, entry, on_item
from test_settled_choice import RIGHT, SETTLE, VIS_FIRST, guided, member

TASK = "The guide of the islands puts Vis first."
SEEN_ROW = "The guide names each island on a line."
SEEN_CHECK = "The guide shows one island on each line."


class PipelineKeptTests(unittest.TestCase):
    def test_every_row_is_asked_about_while_every_command_passes(self):
        items = [
            declared("UP1", TASK),
            entry("R", SEEN_ROW, {"how": "seen", "words": SEEN_CHECK}, [on_item("UP1")]),
            entry("IN1", VIS_FIRST, SETTLE, [on_item("UP1")], "interpretation", layer="user_posture"),
            member("UP1"),
        ]
        scene = guided(self, items, RIGHT, "yes", rows=2)
        self.assertEqual(asked(scene), [[SEEN_ROW, VIS_FIRST]])
        self.assertEqual(states(scene)[TASK], "fulfilled")


if __name__ == "__main__":
    unittest.main()
