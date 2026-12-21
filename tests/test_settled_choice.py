"""A choice the person settled in the picker is the review's to judge, whatever commands pass: settled beside a
command, alone, or above one, the review answers for it in its own words and a no keeps the task open. A promise of the
person's keeps an item the review answers for beside its command, so a command that tests only a part of it passes no
task alone: a guide that must list Vis first, a command that only finds Vis in it, and the guide written Hvar first."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import unittest

from reviewed import ends, states, told
from scene import Scene, by_command, declared, entry, lay, on_item

from frameloop import machine, words

LAY = " ".join(words.LAY_ANSWER.split())  # the propose prompt's rules, as one line

TASK = "Write a guide of the islands."
VIS_FIRST = "The guide lists Vis first."
IN_GUIDE = "Vis is in the guide."
STEP = "The guide names the islands."
REVERSED, RIGHT = 'islands = ["Hvar", "Vis"]\n', 'islands = ["Vis", "Hvar"]\n'
MEMBER = "grep -q Vis guide.py"
SETTLE = {"how": "person", "words": "Should Vis come first in the guide?"}


def guided(test, items, guide, said, rows=1):
    """The plan of `items`, one step of STEP carrying all but the declared ones, approved with the check on; the guide
    written as `guide` under that step and the step done, its review answering `said` for each of its `rows`. The
    scene."""
    scene = Scene(test)
    scene.write("README.md", "Islands.\n")
    carried = [item["id"] for item in items if item.get("provenance") != "declared"]
    ident = scene.propose(lay(items, [(STEP, carried)]))["id"]
    code, answer = scene.approving(ident, "--ticked", "0,1")
    assert code == 0, answer
    machine.set_switch(scene.where, True)
    scene.fakes(claude={"reviews": [told(*[(said, "Hvar is written before Vis." if said == "no" else "")] * rows)]})
    scene.hook("UserPromptSubmit", prompt="On.")
    scene.declare("", STEP)
    scene.write("guide.py", guide)
    scene.done(STEP)
    ends(scene)
    return scene


def choice(*rests):
    """The choice the person settled, resting on each item named."""
    return entry("IN1", VIS_FIRST, SETTLE, [on_item(each) for each in rests], "interpretation", layer="user_posture")


def member(rests):
    return entry("C", IN_GUIDE, by_command("Find Vis.", MEMBER), [on_item(rests)])


class SettledChoiceTests(unittest.TestCase):
    def judged(self, items, guide, said):
        """How the step and the task stand once the review answered `said`, the choice asked in its own words."""
        scene = guided(self, items, guide, said)
        [call] = scene.calls()
        sent = json.loads(call["stdin"])
        self.assertEqual([each["item"] for each in sent["items"]], [VIS_FIRST])  # in its own words, never as a question
        shown = states(scene)
        return shown[STEP], shown[items[0]["words"]]

    def test_a_settled_choice_beside_a_passing_command_keeps_the_task_open(self):
        items = [declared("UP1", TASK), choice("UP1"), member("UP1")]
        self.assertEqual(self.judged(items, REVERSED, "no"), ("open", "open"))
        self.assertEqual(self.judged(items, RIGHT, "yes"), ("fulfilled", "fulfilled"))

    def test_a_settled_choice_alone_stays_open_when_rejected(self):
        self.assertEqual(self.judged([declared("UP1", TASK), choice("UP1")], REVERSED, "no"), ("open", "open"))

    def test_a_parent_choice_above_a_passing_command_stays_open(self):
        items = [declared("UP1", TASK), choice("UP1"), member("IN1")]  # the command under the choice
        self.assertEqual(self.judged(items, REVERSED, "no"), ("open", "open"))

    def test_a_promise_beside_a_membership_command_stays_open_on_a_no(self):
        seen = entry("S", "Vis is the first island of the guide.", {"how": "seen"}, [on_item("UP1")])
        items = [declared("UP1", VIS_FIRST), seen, member("UP1")]
        scene = guided(self, items, REVERSED, "no")
        self.assertEqual((states(scene)[STEP], states(scene)[VIS_FIRST]), ("open", "open"))  # Vis is in it, not first

    def test_the_prompt_keeps_the_review_for_what_no_command_tests(self):
        self.assertIn("Give a command no promise it does not test, and leave that promise to the review.", LAY)
        self.assertIn("never that it comes first", LAY)


if __name__ == "__main__":
    unittest.main()
