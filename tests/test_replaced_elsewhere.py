"""The last look at a step whose code later steps replaced, beside a step of a second plan, and where the code of a
step cannot be read, is past what a review reads or stood so before."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest
from unittest import mock

from reviewed import (
    FINDS,
    HITS,
    KEEPS,
    LISTED,
    ONE,
    SORTED,
    TWO,
    answers,
    approve_plan,
    asked,
    ends,
    planned,
    requests,
    states,
    work,
)
from scene import never_finished
from test_other_steps import by_lines
from test_replaced_code import KEPT, MORE, SAME, THIRD, TURNED, TURNS, Replaced

from frameloop import review, words
from frameloop import work as chain

ADDS, PUTS, QUICK = "Adding is written anew.", "Adding puts a note in the list.", "Adding is quick."
SHOWS, SEEN, SHOWN = "The list is printed.", "Each note is printed.", "Notes are shown."
FIND = "def find(word):\n    return word\n"


class SecondPlanTests(Replaced):
    """All of a passed step's code is replaced by a step of another plan, then the rest of its own plan is done."""

    def beside(self, *given, more=True):
        """The first plan with its first step passed, and a second one whose first step wrote that code anew."""
        scene = self.kept()
        steps = [(ADDS, {PUTS: "T1"}), (SHOWS, {SEEN: "T2"})]
        approve_plan(scene, steps if more else steps[:1], (QUICK, SHOWN) if more else (QUICK,), lead="B")
        self.next(scene, ADDS, *given)
        self.assertEqual(asked(scene), [[SORTED, LISTED], [PUTS]])  # its own plan has a step to do
        self.assertEqual((states(scene)[KEEPS], states(scene)[ADDS]), ("fulfilled", "fulfilled"))
        self.assertEqual(
            states(scene)[QUICK], "open" if more else "fulfilled"
        )  # with a step of its plan to do, or none
        return scene

    def test_beside_a_plan_still_open_it_waits_while_that_step_is_worked_on(self):
        scene = self.beside(TURNED, "yes")
        self.next(scene, ADDS, TURNED + "\n\ndef more():\n    return 1\n", done=False)
        _, shown = self.next(scene, FINDS, FIND, "yes", path="find.py")
        self.assertEqual(asked(scene)[2:], [[HITS]])
        self.assertEqual((states(scene)[KEEPS], states(scene)[ONE]), ("unread", "open"))
        self.assertIn(words.BLOCK_TO_RUN, shown)
        out, shown = self.next(scene, ADDS, TURNED, "yes", TURNS)
        self.assertEqual(asked(scene)[-1], [SORTED, LISTED])
        self.assertIn("+    entries.insert(0, entry)", requests(scene)[-1]["patch"])
        self.assertEqual((states(scene)[KEEPS], states(scene)[ADDS], out["decision"]), ("open", "fulfilled", "block"))
        self.assertIn(words.replaced("It is so.", [ADDS]), " ".join(shown.split()))

    def test_beside_one_that_is_over_it_is_looked_at_with_that_step_as_it_was_done(self):
        scene = self.beside(SAME, "yes", more=False)
        out, _ = self.next(scene, FINDS, FIND, "yes", path="find.py")
        self.assertEqual(asked(scene)[2:], [[HITS], [SORTED, LISTED]])
        self.assertIn("+def add(entries, entry):", requests(scene)[-1]["patch"])
        self.assertEqual({states(scene)[said] for said in (ONE, TWO)}, {"fulfilled"})
        self.assertNotIn("decision", out)


class CodeTests(Replaced):
    def test_a_file_held_whole_that_nobody_can_read_as_text_now_leaves_the_step_as_it_passed(self):
        scene = planned(self)
        with mock.patch.object(chain, "TEXT_BYTES", 5):  # held whole, as an earlier release held a large one
            scene.declare("", FINDS)
            scene.write("find.py", FIND)
            work(scene, KEEPS, KEPT)
            ends(scene)
        self.assertEqual(states(scene)[KEEPS], "fulfilled")
        made = len(asked(scene))
        self.next(scene, FINDS, "\0" + SAME, "yes")
        self.assertEqual((asked(scene)[made:], states(scene)[KEEPS]), ([[HITS]], "fulfilled"))

    def test_a_look_at_a_row_that_had_not_passed_is_no_last_look_at_it_later(self):
        never_finished(self)  # a plan whose one open step was taken over is over, and nothing of it is asked again
        scene = planned(self)
        answers(scene, "yes", TURNS)
        work(scene, KEEPS, KEPT)
        scene.declare("", FINDS)
        scene.write("keep.py", TURNED)
        scene.done(FINDS)
        ends(scene)
        self.assertEqual(asked(scene), [[HITS], [SORTED, LISTED]])
        self.next(scene, KEEPS, KEPT, "yes", "no")  # written again, and what the later step had is gone
        self.assertEqual((states(scene)[KEEPS], states(scene)[FINDS]), ("fulfilled", "open"))
        made = len(asked(scene))
        self.next(scene, FINDS, TURNED, TURNS)  # and that one written again, the very code its row passed on
        self.assertEqual(asked(scene)[made:], [[SORTED, LISTED]])
        self.assertEqual((states(scene)[KEEPS], states(scene)[FINDS]), ("open", "fulfilled"))

    def test_a_step_past_what_a_review_reads_is_left_out_of_a_look_in_the_others(self):
        limit = mock.patch.object(review, "LIMIT_BYTES", 3000)
        limit.start()
        self.addCleanup(limit.stop)
        scene = self.kept(**MORE)
        self.next(scene, THIRD, "def cut(note):\n    return note[:9]\n", "yes", path="cut.py")
        found = "".join(f"def found_{n}(word):\n    return word\n" for n in range(100))
        scene.hook("UserPromptSubmit", prompt="Go on.")
        answers(scene, "no", by_lines(("no", []), ("no", [])))
        scene.declare("", FINDS)
        scene.write("find.py", found)
        scene.done(FINDS)
        work(scene, KEEPS, TURNED)
        ends(scene)
        self.assertEqual(asked(scene)[2:], [[SORTED, LISTED]] * 2)
        looked = requests(scene)[-1]["patch"]
        self.assertIn("+def cut(note):", looked)
        self.assertNotIn("found_1", looked)
        self.assertEqual((states(scene)[KEEPS], states(scene)[THIRD]), ("open", "fulfilled"))


if __name__ == "__main__":
    unittest.main()
