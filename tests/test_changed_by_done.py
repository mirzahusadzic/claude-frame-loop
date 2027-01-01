"""A finished step that steps finished since changed is reviewed again by itself, as the work stands: nobody declares it
done again, and what another hand changed opens it as ever."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import unittest
from unittest import mock

from reviewed import FINDS, HITS, KEEPS, LISTED, ONE, SORTED, TWO, answers, asked, ends, planned, states, told
from test_settled_by_you import asks

from frameloop import hooks, machine, piece, words

ADDS = "NOTES = []\n\n\ndef add(note):\n    NOTES.append(note)\n    return note\n"
TURNED = ADDS.replace("NOTES.append(note)", "NOTES.insert(0, note)")
FIND = "\n\ndef find(word):\n    return [note for note in NOTES if word in note]\n"
COUNTS, COUNTED, THREE = "A count follows the notes.", "The count is of all notes.", "Notes are counted."
MORE = [(KEEPS, {SORTED: "T1", LISTED: "T1"}), (FINDS, {HITS: "T2"}), (COUNTS, {COUNTED: "T3"})]
NO = told(("no", "New notes come first."), ("yes", "It is a list."))


def turn(scene, *steps, prompt="Made up."):
    """One turn: each step (its words, the text of keep.py it leaves, whether it is declared done), and its end."""
    scene.hook("UserPromptSubmit", prompt=prompt)
    for said, text, done in steps:
        scene.declare("", said)
        scene.write("keep.py", text)
        if done:
            scene.done(said)
    return ends(scene)


def patch(scene, n):
    return json.loads(scene.calls()[n]["stdin"])["patch"]


class ChangedByDoneTests(unittest.TestCase):
    def kept(self, **more):
        """The first step done and passed, in a turn of its own."""
        scene = planned(self, **more)
        turn(scene, (KEEPS, ADDS, True))
        self.assertEqual(states(scene)[KEEPS], "fulfilled")
        return scene

    def test_it_is_reviewed_again_as_the_work_stands(self):
        scene = self.kept()
        out, shown = turn(scene, (FINDS, TURNED + FIND, True))
        self.assertEqual(sorted(asked(scene)), sorted([[SORTED, LISTED], [SORTED, LISTED], [HITS]]))
        self.assertIn("     NOTES.insert(0, note)\n", patch(scene, 1))  # the later step's line, as it stands
        self.assertIn("] +def add(note):\n", patch(scene, 1))
        self.assertNotIn("append", patch(scene, 1))
        self.assertNotIn("decision", out)
        self.assertNotIn(words.STATE_OPEN_AGAIN, shown)
        self.assertEqual((states(scene)[KEEPS], states(scene)[FINDS]), ("fulfilled", "fulfilled"))
        turn(scene)
        self.assertEqual(len(asked(scene)), 3)  # once a change

    def test_it_reads_the_work_as_it_stands_though_a_turn_of_no_step_lies_between(self):
        scene = self.kept()
        scene.hook("UserPromptSubmit", prompt="Made up.")
        scene.write("other.py", "x = 1\n")
        ends(scene)
        turn(scene, (FINDS, TURNED + FIND, True))
        self.assertNotIn("append", patch(scene, 1))
        self.assertEqual(states(scene)[KEEPS], "fulfilled")

    def test_a_no_there_goes_back_with_the_word_to_undo_nothing_asked_for_since(self):
        scene = self.kept()
        again = "Turned round, the newest note comes first."  # of the look in the plan's other steps, which says no too
        answers(scene, NO, "yes", told(("no", again)))
        out, shown = turn(scene, (FINDS, TURNED + FIND, True))
        self.assertEqual(out["decision"], "block")
        self.assertIn(f"«{again}»", shown)
        rooted = scene.hook("UserPromptSubmit", prompt="Made up.", **{hooks.ROOT: str(scene.project)})
        heard = rooted["hookSpecificOutput"]["additionalContext"]
        self.assertIn("something the person asked for since makes the row untrue, undo nothing", heard)

    def test_one_left_so_is_asked_of_the_person(self):
        scene = self.kept()
        answers(scene, NO, "yes", "no")
        turn(scene, (FINDS, TURNED + FIND, True))
        out, _ = ends(scene, stop_hook_active=True)  # the turn went on and changed nothing for it
        self.assertNotIn("decision", out)
        self.assertEqual([(said, question) for said, question, _ in asks(scene)], [(KEEPS, words.CLOSE_ASK)])

    def test_a_change_by_another_hand_opens_it_again(self):
        scene = self.kept()
        scene.write("keep.py", TURNED)
        out, shown = turn(scene, (FINDS, TURNED + FIND, True))
        self.assertIn(words.STATE_OPEN_AGAIN, shown)
        self.assertEqual(asked(scene), [[SORTED, LISTED], [HITS]])
        self.assertEqual(states(scene)[KEEPS], "opened")

    def test_a_step_not_done_yet_opens_it_and_its_done_has_it_reviewed(self):
        scene = self.kept()
        turn(scene, (FINDS, TURNED + FIND, False))
        self.assertEqual((states(scene)[KEEPS], len(asked(scene))), ("opened", 1))
        turn(scene, (FINDS, TURNED + FIND, True))
        self.assertEqual(sorted(asked(scene)[1:]), sorted([[SORTED, LISTED], [HITS]]))
        self.assertEqual(states(scene)[KEEPS], "fulfilled")

    def test_one_changed_by_a_step_that_was_changed_itself_is_reviewed_with_it(self):
        scene = planned(self, steps=MORE, tasks=(ONE, TWO, THREE))
        turn(scene, (KEEPS, ADDS, True))
        half = TURNED.replace("return note", "return len(NOTES)") + FIND
        turn(scene, (FINDS, TURNED + FIND, True), (COUNTS, half, False))
        self.assertEqual(states(scene)[KEEPS], "opened")  # a step not done yet changed it too
        turn(scene, (COUNTS, half.replace("if word in note", "if word in str(note)"), True))
        self.assertEqual(sorted(asked(scene)[-3:]), sorted([[SORTED, LISTED], [HITS], [COUNTED]]))
        self.assertEqual({states(scene)[said] for said in (KEEPS, FINDS, COUNTS)}, {"fulfilled"})

    def test_a_change_nobody_can_follow_opens_it_as_ever(self):
        """As past a turn's end an earlier release kept, which says of no line whose change it was."""
        scene = self.kept()
        with mock.patch.object(piece, "_walks", return_value=None):
            turn(scene, (FINDS, TURNED + FIND, True))
            self.assertEqual((states(scene)[KEEPS], len(asked(scene))), ("opened", 2))

    def test_with_the_check_off_it_waits_for_its_review(self):
        scene = self.kept()
        machine.set_switch(scene.where, False)
        turn(scene, (FINDS, TURNED + FIND, True))
        self.assertEqual(len(asked(scene)), 1)
        machine.set_switch(scene.where, True)
        turn(scene)
        self.assertEqual(sorted(asked(scene)[1:]), sorted([[SORTED, LISTED], [HITS]]))


if __name__ == "__main__":
    unittest.main()
