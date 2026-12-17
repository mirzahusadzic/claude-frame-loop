"""A choice the person settled in the picker stays the reader's to judge, whatever commands pass: settled beside a
command, alone, or above one, the reader is asked it in its own words and a reader that rejects it keeps the task
open. A promise of the person's that only a membership command checks is still read in its own words. The case:
a guide that must list Vis first, a command that only finds Vis in it, and the guide written Hvar first."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

from scene import Scene, by_command, declared, entry, lay, on_item
from test_footprint import work_on
from test_judged import SAID, asked, handle_for, plan_of, row_id

from frameloop import claims, machine, reading, words

LAY = " ".join(words.LAY_ANSWER.split())  # the propose prompt's rules, as one line

TASK = "Write a guide of the islands."
VIS_FIRST = "The guide lists Vis first."
IN_GUIDE = "Vis is in the guide."
STEP = "The guide names the islands."
REVERSED, RIGHT = "Hvar\nVis\n", "Vis\nHvar\n"
MEMBER = "grep -qx Vis guide.txt"
SETTLE = {"how": "person", "words": "Should Vis come first in the guide?"}


def guided(test, items, tasks, guide=REVERSED, rejects=()):
    """The plan of `items`, one step of STEP carrying all but the declared ones, approved with the check on; the
    guide written as `guide` under that step and the step done, each row of `rejects` read as failed. The scene."""
    scene = Scene(test)
    scene.write("README.md", "Islands.\n")
    carried = [item["id"] for item in items if item.get("provenance") != "declared"]
    ident = scene.propose(lay(items, [(STEP, carried)]))["id"]
    code, said = scene.approving(ident, "--ticked", ",".join(str(n) for n in range(tasks + 1)))
    assert code == 0, said
    machine.set_switch(scene.where, True)
    scene.hook("UserPromptSubmit", prompt="On.")
    plan = plan_of(scene, STEP)
    readers = {"reading-": "rests"}
    for said_ in rejects:  # a part by its words, else a task of the person's by its row
        held = [each for each in scene.framed()["claims"] if each["words"] == said_]
        ident_ = row_id(scene, said_) if held else claims.claim_id("", said_, plan)
        readers[f"reading-{ident_[:16]}"] = "gap"
    scene.fakes(claude={"result": SAID}, gadfly={"readers": readers})
    handle = handle_for(scene, STEP)
    work_on(scene, {"guide.txt": guide}, f"carries {handle}", f"done {handle}")
    return scene


def questions(scene):
    """The words each reading frame asked the reader."""
    return [frame["inputs"][0]["text"] for frame in asked(scene, "reading-")]


class SettledChoiceTests(unittest.TestCase):
    def test_a_settled_choice_beside_a_passing_command_keeps_the_task_open(self):
        items = [
            declared("UP1", TASK),
            entry("IN1", VIS_FIRST, SETTLE, [on_item("UP1")], "interpretation", layer="user_posture"),
            entry("C", IN_GUIDE, by_command("Find Vis.", MEMBER), [on_item("UP1")]),
        ]
        scene = guided(self, items, 1, rejects=[VIS_FIRST])
        self.assertIn(reading.question(VIS_FIRST), questions(scene))  # read though the command passed
        self.assertNotEqual(scene.standing("", STEP).tension, "fulfilled")
        self.assertNotEqual(scene.standing("", TASK).tension, "fulfilled")

    def test_a_settled_choice_alone_stays_open_when_rejected(self):
        items = [
            declared("UP1", TASK),
            entry("IN1", VIS_FIRST, SETTLE, [on_item("UP1")], "interpretation", layer="user_posture"),
        ]
        scene = guided(self, items, 1, rejects=[VIS_FIRST])
        self.assertIn(reading.question(VIS_FIRST), questions(scene))
        self.assertNotEqual(scene.standing("", STEP).tension, "fulfilled")

    def test_a_parent_choice_above_a_passing_command_stays_open(self):
        items = [
            declared("UP1", TASK),
            entry("IN1", VIS_FIRST, SETTLE, [on_item("UP1")], "interpretation", layer="user_posture"),
            entry("C", IN_GUIDE, by_command("Find Vis.", MEMBER), [on_item("IN1")]),  # the command under the choice
        ]
        scene = guided(self, items, 1, rejects=[VIS_FIRST])
        self.assertIn(reading.question(VIS_FIRST), questions(scene))
        self.assertNotEqual(scene.standing("", STEP).tension, "fulfilled")
        self.assertNotEqual(scene.standing("", TASK).tension, "fulfilled")

    def test_a_promise_only_membership_checks_is_read_in_its_own_words(self):
        items = [declared("UP1", VIS_FIRST), entry("C", IN_GUIDE, by_command("Find Vis.", MEMBER), [on_item("UP1")])]
        scene = guided(self, items, 1, rejects=[VIS_FIRST])
        self.assertEqual(scene.standing("", STEP).tension, "fulfilled")  # the command held: Vis is in the guide
        self.assertTrue(any(VIS_FIRST in text for text in questions(scene)))  # the promise read in its own words
        self.assertNotEqual(scene.standing("", VIS_FIRST).tension, "fulfilled")  # Hvar first: the promise stays open

    def test_a_guide_with_vis_first_passes_the_same_promise(self):
        items = [declared("UP1", VIS_FIRST), entry("C", IN_GUIDE, by_command("Find Vis.", MEMBER), [on_item("UP1")])]
        scene = guided(self, items, 1, guide=RIGHT)
        self.assertTrue(any(VIS_FIRST in text for text in questions(scene)))
        self.assertEqual(scene.standing("", VIS_FIRST).tension, "fulfilled")

    def test_the_prompt_keeps_a_reading_for_what_no_command_tests(self):
        self.assertIn("Give a command no promise it does not test, and leave that promise to its reading.", LAY)
        self.assertIn("never that it comes first", LAY)


if __name__ == "__main__":
    unittest.main()
