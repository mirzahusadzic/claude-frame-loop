"""A step that passed, all of whose code later steps replaced, is looked at once more as its plan ends: beside the code
that took its place, in one call, whose no counts as any other."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

from reviewed import (
    FINDS,
    HITS,
    KEEPS,
    LISTED,
    ONE,
    PLAN,
    SORTED,
    TWO,
    answers,
    asked,
    ends,
    planned,
    requests,
    states,
    tasks_asked,
    work,
)
from test_other_steps import by_lines
from test_plan_waits import finished
from test_settled_by_you import answered, asks

from frameloop import words

KEY = "AKIA" + "ABCDEFGHIJKLMNOP"  # made up, and never whole in this file
KEPT = "def keep(notes, note):\n    notes.append(note)\n"  # the first step's work
SAME = "def add(entries, entry):\n    entries.extend([entry])\n"  # all of it written anew, and the order kept
TURNED = "def add(entries, entry):\n    entries.insert(0, entry)\n"  # all of it written anew, and the order lost
TURNS = by_lines(("no", [2]), ("yes", [2]))  # the order is lost, and each note is still listed once
THIRD, SHORT, THREE = "Long notes are cut.", "A note past the limit is cut.", "Notes stay short."
MORE = {"steps": [*PLAN, (THIRD, {SHORT: "T3"})], "tasks": (ONE, TWO, THREE)}


class Replaced(unittest.TestCase):
    def kept(self, *given, text=KEPT, beside=None, **more):
        """The first step done and passed in a turn of its own, with `beside` its other files."""
        scene = planned(self, **more)
        answers(scene, *(given or ["yes"]), "yes")
        scene.declare("", KEEPS)
        for path, said in (beside or {}).items():
            scene.write(path, said)
        work(scene, KEEPS, text)
        ends(scene)
        self.assertEqual(states(scene)[KEEPS], "fulfilled")
        return scene

    def next(self, scene, said, text, *given, path="keep.py", done=True):
        """A later step that writes the first one's file, in a turn of its own: what its end answers and shows."""
        scene.hook("UserPromptSubmit", prompt="Go on.")
        if given:
            answers(scene, *given)
        scene.declare("", said)
        scene.write(path, text)
        if done:
            scene.done(said)
        return ends(scene)

    def again(self, scene, *given):
        """One more turn's end, with nothing changed."""
        scene.hook("UserPromptSubmit", prompt="Go on.")
        if given:
            answers(scene, *given)
        return ends(scene)


class LastLookTests(Replaced):
    def test_a_good_rewrite_passes_with_one_call_more_beside_the_code_there_now(self):
        scene = self.kept()
        out, shown = self.next(scene, FINDS, SAME)
        self.assertEqual(asked(scene), [[SORTED, LISTED], [HITS], [SORTED, LISTED]])
        last = requests(scene)[-1]
        self.assertEqual(last["task"], KEEPS)
        self.assertIn("+def add(entries, entry):", last["patch"])
        self.assertIn("-def keep(notes, note):", last["patch"])
        self.assertEqual({states(scene)[said] for said in (ONE, TWO, KEEPS, FINDS)}, {"fulfilled"})
        self.assertNotIn("decision", out)
        self.assertNotIn(words.STATE_OPEN_AGAIN, shown)

    def test_a_rewrite_that_undoes_the_row_fails_it_and_names_the_step_that_did(self):
        scene = self.kept()
        out, shown = self.next(scene, FINDS, TURNED, "yes", TURNS)
        self.assertEqual((out["decision"], states(scene)[KEEPS]), ("block", "open"))
        self.assertEqual((states(scene)[ONE], states(scene)[TWO]), ("open", "open"))
        self.assertEqual(tasks_asked(scene), [])  # no task is asked about while a step of the plan is to be mended
        self.assertIn(words.replaced("It is so.", [FINDS]), " ".join(shown.split()))
        self.assertIn(f"«{FINDS}»", shown)
        self.assertNotIn(LISTED, shown)  # the row that still holds is no failure

    def test_a_step_that_keeps_a_line_of_its_own_gets_no_such_look(self):
        scene = self.kept()
        self.next(scene, FINDS, KEPT.replace("append(note)", "extend([note])"))
        self.assertEqual(asked(scene)[1:], [[SORTED, LISTED], [HITS]])  # its own review, as its lines changed
        self.assertEqual(states(scene)[KEEPS], "fulfilled")


class WhenTests(Replaced):
    def test_it_waits_until_nothing_else_of_the_plan_is_left(self):
        scene = self.kept(**MORE)
        self.next(scene, FINDS, TURNED, "yes", TURNS)
        self.assertEqual(asked(scene)[1:], [[HITS]])  # a step is still to do, which may write the code again
        self.assertEqual(states(scene)[KEEPS], "fulfilled")
        self.next(scene, THIRD, "def cut(note):\n    return note[:9]\n", "yes", TURNS, path="cut.py")
        self.assertEqual(asked(scene)[2:], [[SHORT], [SORTED, LISTED]])
        self.assertEqual(states(scene)[KEEPS], "open")

    def test_nothing_is_asked_twice_while_the_code_stays(self):
        for given in ("yes", TURNS):
            with self.subTest(given=given):
                scene = self.kept()
                self.next(scene, FINDS, SAME, "yes", given)
                stood = states(scene)
                self.again(scene, "yes")
                self.assertEqual((len(asked(scene)), states(scene)), (3, stood))


class NoAnswerTests(Replaced):
    def test_with_no_answer_the_plan_stays_open_and_the_next_turns_end_asks_again(self):
        scene = self.kept()
        silent = {"structured_output": {}}
        out, shown = self.next(scene, FINDS, SAME, "yes", silent, silent)
        self.assertEqual((states(scene)[KEEPS], states(scene)[ONE]), ("unread", "open"))
        self.assertNotIn("decision", out)
        self.assertIn(words.BLOCK_TO_RUN, shown)
        made = len(asked(scene))
        self.again(scene, "yes")
        self.assertEqual(asked(scene)[made:], [[SORTED, LISTED]])
        self.assertEqual((states(scene)[KEEPS], states(scene)[ONE]), ("fulfilled", "fulfilled"))

    def test_code_no_review_can_read_reads_not_reviewed_and_the_person_is_asked(self):
        scene = self.kept(beside={"order.py": "ORDER = []\n"})
        scene.hook("UserPromptSubmit", prompt="Go on.")
        scene.declare("", FINDS)
        scene.write("order.py", f'KEY = "{KEY}"\n')
        scene.write("keep.py", SAME)
        scene.done(FINDS)
        out, shown = ends(scene)
        self.assertEqual(asked(scene)[1:], [[HITS]])  # a no over a file sent in part would say nothing
        self.assertEqual((states(scene)[KEEPS], states(scene)[ONE]), ("unreviewed", "unreviewed"))
        self.assertIn(words.review_held_back(["order.py"]), shown)
        self.assertNotIn("decision", out)
        self.assertEqual([said for said, *_ in asks(scene)], [KEEPS])
        self.assertEqual(finished(scene), 0)
        answered(scene, 0)
        self.assertEqual((states(scene)[KEEPS], states(scene)[ONE]), ("unreviewed", "unreviewed"))
        self.assertEqual(finished(scene), 1)


if __name__ == "__main__":
    unittest.main()
