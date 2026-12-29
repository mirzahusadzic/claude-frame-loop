"""What an approval counts for the person's line, which the band draws, is what its sentence tells the agent: each task
of the plan as it now stands, those it did not lay out again among them, and a row of a step closed as a row."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

from reviewed import HITS, ONE, TWO, planned
from scene import by_command, declared, entry, lay, on_item
from test_elsewhere import approve_all, approved_there, ordered, taken

from frameloop import words

NARROWER = "A search gives each note that holds a word, once."


def again():
    """The task TWO laid out again alone, the task ONE of the same plan left as it is."""
    check = by_command("Run them.", "true")
    rows = [
        declared("T2", TWO),
        entry("R21", "A word gives each note once.", rests=[on_item("T2")]),
        entry("C2", "The tests of the search pass.", check, [on_item("R21")]),
    ]
    reason = {"words": "A note came twice.", "about": TWO}
    return lay(rows, [(NARROWER, ["R21", "C2"])], reason=reason)


def head(answer) -> str:
    return answer["said"].splitlines()[0]


class CountTests(unittest.TestCase):
    def test_a_task_the_plan_laid_out_again_leaves_as_it_is_counts_for_both(self):
        answer = approve_all(planned(self), again())
        self.assertIn(ONE, answer["said"])  # the agent is told the plan whole
        self.assertEqual(answer["counted"], "2 tasks")
        self.assertTrue(head(answer).startswith(f"I approved the plan: {answer['counted']}"), head(answer))

    def test_a_row_of_a_step_closed_counts_as_a_row(self):
        reason = {"words": "The change already does it.", "about": [HITS]}
        answer = approve_all(planned(self), lay([], [], title="Close the row", reason=reason))
        self.assertEqual(answer["counted"], "1 row")
        self.assertEqual(answer["said"].splitlines()[1:], [f"  {words.task_row(1, HITS)} · closed"])  # as an answer

    def test_a_task_closed_with_a_row_counts_each_by_its_name(self):
        reason = {"words": "Neither is wanted any more.", "about": [ONE, HITS]}
        answer = approve_all(planned(self), lay([], [], title="Close both", reason=reason))
        self.assertEqual(answer["counted"], "1 task and 1 row")

    def test_a_plan_taken_on_counts_its_own_tasks_alone(self):
        scene = ordered(self)
        approved_there(self, scene)
        kept, shown = taken(scene)
        ticked = ",".join(str(n) for n in range(len(shown["proposal"]["items"])))
        code, answer = scene.approving(kept["id"], "--ticked", ticked)
        self.assertEqual((code, answer["counted"]), (0, "1 task"), answer)

    def test_an_approval_refused_counts_nothing(self):
        scene = planned(self)
        kept = scene.propose(again(), current=True)
        code, answer = scene.by_hand("approve", kept["id"], "--ticked", "0", "--shown", "none:none")
        self.assertEqual(code, 1, answer)
        self.assertNotIn("counted", answer)


if __name__ == "__main__":
    unittest.main()
