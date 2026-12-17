"""No approved row stands without a state or a reason: the status tells each row its state, and each row not read why,
as a piece not done or a reading owed to the next turn's end, so an audit finds no row silently unchecked."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

from scene import Scene, declared, entry, lay, on_item
from test_footprint import work_on
from test_judged import SAID, handle_for
from test_settled_choice import RIGHT, STEP, TASK

from frameloop import machine, words

MAP = "A map stands beside the guide."


def mixed(test):
    """A guide's piece done while the reader cannot be reached, and a map's piece never done: the status."""
    scene = Scene(test)
    scene.write("README.md", "Islands.\n")
    items = [
        declared("UP1", TASK),
        entry(
            "R",
            "The guide names each island on a line.",
            {"how": "seen", "words": "One island a line."},
            [on_item("UP1")],
        ),
        entry(
            "M",
            "The guide has a map of the islands.",
            {"how": "seen", "words": "The guide shows a map."},
            [on_item("UP1")],
        ),
    ]
    ident = scene.propose(lay(items, [(STEP, ["R"]), (MAP, ["M"])]))["id"]
    assert scene.approving(ident, "--ticked", "0,1,2")[0] == 0
    machine.set_switch(scene.where, True)
    scene.hook("UserPromptSubmit", prompt="On.")
    scene.fakes(claude={"result": SAID}, gadfly={"readers": {"reading-": "fail"}, "opening": "no connection"})
    handle = handle_for(scene, STEP)
    work_on(scene, {"guide.txt": RIGHT}, f"carries {handle}", f"done {handle}")
    return scene.by_hand("status")[1].splitlines()


class EveryRowToldTests(unittest.TestCase):
    def test_a_row_not_read_says_why(self):
        lines = mixed(self)
        guide = next(line for line in lines if line.endswith(STEP) or f"{STEP}{words.SEP}" in line)
        self.assertEqual(guide, words.SEP.join([words.claim("unread", STEP, "fulfilled", False, {}), words.BLOCK_DUE]))
        drawn = next(line for line in lines if MAP in line)
        self.assertEqual(
            drawn, words.SEP.join([words.claim("unread", MAP, "fulfilled", False, {}), words.NOT_READ_STATES["undone"]])
        )

    def test_every_row_has_a_state_or_a_reason(self):
        lines = mixed(self)
        rows = [line for line in lines if line.startswith("- ")]
        self.assertEqual(len(rows), 3)  # the task, the two pieces
        for line in rows:
            state, _, rest = line[2:].partition(": ")
            self.assertTrue(state and rest, line)
            if state == words.STATE_NOT_READ:
                self.assertIn(words.SEP, rest, line)  # and why


if __name__ == "__main__":
    unittest.main()
