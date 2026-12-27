"""The words a session reads of the workflow: one name for a step of the plan, one act for a state, and each word that
the plan's rows or the block use told where the session first meets it."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import re
import unittest

from scene import ROOT, Scene, texts
from test_judged import judging
from test_propose_text import FIELDS, FRONT

from frameloop import machine, watch, words

# Where "piece" still stands: the words no row of a plan holds, a value of the plan file, and the two faults of that
# file whose words the shared cases fix for every client (`contract/`).
SPARED = {FIELDS["words"], '"piece" or "close"', words.PUT_WITH_NONE, words.CHECK_WITH_NONE}


def bare(said: str) -> str:
    """A text less its slots, which a code name fills in and nobody reads."""
    return re.sub(r"\{[a-z]+\}", "", said)


class NameTests(unittest.TestCase):
    def test_a_step_has_one_name_in_every_text(self):
        told = (ROOT / "docs" / "told.md").read_text("utf-8")
        blocks = re.findall(r"````text\n(.*?)\n````", told, re.S)
        lines = [line for block in blocks for line in block.splitlines() if line not in SPARED]
        self.assertGreater(len(lines), 400)
        self.assertEqual([line for line in lines if re.search(r"\bpieces?\b", bare(line))], [])


class ActTests(unittest.TestCase):
    states = [state for state, _ in words.NEXT_ACTS]

    def test_no_state_stands_beside_two_acts(self):
        self.assertEqual(len(self.states), len(set(self.states)))
        self.assertEqual([state for state in self.states if state.startswith(words.STATE_NOT_READ)], [])
        acts = dict(words.NEXT_ACTS)
        self.assertEqual(acts[f"not done, or {words.NO_REVIEW_KEPT}"], "declare the step done")
        self.assertTrue(acts[f"{words.BLOCK_TO_RUN}, or {words.BLOCK_DUE}"].startswith("nothing: "))

    def test_a_lens_and_an_extra_say_what_they_are(self):
        self.assertTrue(any(state.startswith("◦ a lens the person ticked, as security") for state in self.states))
        self.assertIn("extra, work that serves none of their tasks", self.states)


class FirstWordsTests(unittest.TestCase):
    def test_a_session_knows_when_the_review_reads_and_what_no_review_means(self):
        for said in (
            "a review reads each finished step once your turn ends",
            "say in your last message that no review read the work",
            "nor does measuring, trying something out or pushing",
        ):
            with self.subTest(said=said):
                self.assertIn(said, words.PROPOSE)
        self.assertIn("With the check on, one review reads each finished step’s code change", FRONT)

    def test_the_markers_say_when_what_they_take_and_what_the_new_folder_is(self):
        carry, done = words.CARRY.index("carries <handle>"), words.CARRY.index("done <handle>")
        self.assertLess(words.CARRY.index("before the first edit of a step"), carry)
        self.assertLess(carry, words.CARRY.index("once it is finished"))
        self.assertLess(words.CARRY.index("once it is finished"), done)
        self.assertIn("`.frame/` holds the approved plan", words.CARRY)

    def test_a_question_and_a_risk_say_what_becomes_of_them(self):
        self.assertIn("ask them as they approve", FRONT)
        self.assertIn("nothing is done for it", FIELDS["check"])


class DoneTests(unittest.TestCase):
    def done(self, scene: Scene, handle: str) -> str:
        scene.hook("UserPromptSubmit", prompt="Made up.")
        scene.write("list.py", "notes = sorted(notes)\n")
        return texts(scene.shell(f": frame-loop done {handle}", call="done"))[0]

    def test_a_done_says_its_check_is_still_to_come(self):
        said = self.done(*judging(self))
        self.assertTrue(said.endswith(words.SEP + words.REVIEW_COMES), said)

    def test_a_done_with_the_check_off_says_nobody_reads_it(self):
        scene, handle = judging(self)
        machine.set_switch(scene.where, False)
        said = self.done(scene, handle)
        self.assertTrue(said.endswith(words.SEP + words.NOT_READ_STATES["off"]), said)

    def test_a_carry_promises_no_check(self):
        scene, handle = judging(self)
        self.assertNotIn(words.REVIEW_COMES, texts(scene.shell(f": frame-loop carries {handle}", call="carries"))[0])


class SwitchTests(unittest.TestCase):
    """The start tells the switch as it stood, and the person may set it before their first message."""

    def test_a_switch_set_since_the_start_is_told_with_the_next_message_and_once(self):
        scene = Scene(self)
        self.assertIn("check off", words.NO_FRAME.format(switch=words.OFF))
        scene.hook("SessionStart", source="startup")
        self.assertEqual(texts(scene.hook("UserPromptSubmit", prompt="Made up.")), [])
        for setting, said in (("on", words.SWITCHED), ("off", words.SWITCHED_OFF)):
            with self.subTest(setting=setting):
                scene.pressed("switch", setting)
                self.assertEqual(texts(scene.hook("UserPromptSubmit", prompt="Made up.")), [said])
                self.assertEqual(texts(scene.hook("UserPromptSubmit", prompt="Made up again.")), [])

    def test_only_the_persons_own_switch_since_that_session_was_told_counts(self):
        scene = Scene(self)
        scene.hook("SessionStart", source="startup")
        scene.pressed("switch", "on")
        scene.hook("SessionStart", source="startup", session_id="other")  # which tells it as it stands
        self.assertEqual(texts(scene.hook("UserPromptSubmit", prompt="Made up.", session_id="other")), [])
        self.assertTrue(watch.switched_untold(scene.where, scene.session))
        (scene.where / watch.WATCH).write_text("{}", "utf-8")
        self.assertFalse(watch.switched_untold(scene.where, scene.session))


if __name__ == "__main__":
    unittest.main()
