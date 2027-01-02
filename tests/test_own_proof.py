"""A task reads passed only on a row or a command of its own that passed; what the person settled is told as theirs."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest
from unittest import mock

from reviewed import FINDS, HITS, KEEPS, LISTED, ONE, PLAN, SORTED, TWO, answers, ends, planned, states, told, work
from scene import Scene, by_command, declared, entry, lay, on_item
from test_closed_row import closed
from test_elsewhere import approve_all

from frameloop import hooks, machine, proposal, words

SHARED = [(KEEPS, {SORTED: "T1", LISTED: "T2"})]  # one step for both tasks, a row for each
WHY = {"words": "The change already does it; the reviewer missed the line."}
LAST = "Notes can be searched."
RISK = "An old store may read slower."


def flat(block):
    return [" ".join(line.split()) for line in block.split("\n")]


def settled(test, steps, *rows, verdicts=("no", "yes"), command=None):
    """The first step done and reviewed with these answers, then these rows of it closed by the person as they are."""
    scene = planned(test, steps=steps, command=command)
    answers(scene, told(*[(each, "It is not there.") for each in verdicts]), "yes")
    work(scene, KEEPS, "notes = []\n")
    ends(scene)
    closed(scene, {**WHY, "about": list(rows)})
    scene.hook("UserPromptSubmit", prompt="Made up.")  # the person's close, taken
    return scene


def finished(scene):
    """How many plans of the scene are finished."""
    return len(hooks.finished(hooks.see(scene.project)))


class OwnEvidenceTests(unittest.TestCase):
    """A task reads passed only where a row or a command that rests on that very task passed."""

    def test_in_a_shared_step_the_other_tasks_row_is_no_evidence(self):
        scene = settled(self, SHARED, SORTED)
        stands = states(scene)
        self.assertEqual((stands[KEEPS], stands[ONE], stands[TWO]), ("fulfilled", "rest", "fulfilled"))
        self.assertEqual(finished(scene), 0)  # a task of it passed, so it waits for the look at what its work added
        ends(scene)
        self.assertEqual(finished(scene), 1)

    def test_the_report_counts_what_the_person_settled_apart_from_what_passed(self):
        scene = settled(self, SHARED, SORTED)
        work(scene, KEEPS, "notes = [1]\n")  # changed and done again, so the turn's end tells both tasks
        block = flat(ends(scene)[1])
        self.assertIn("2 of 2 tasks settled · 1 passed · 1 closed by you", " ".join(block))
        self.assertIn(f"– closed by you 1 {ONE}", block)
        self.assertIn(f"✓ passed 2 {TWO}", block)

    def test_a_task_whose_every_row_the_person_closed_is_told_closed(self):
        scene = settled(self, PLAN, SORTED, LISTED, verdicts=("no", "no"))
        self.assertEqual((states(scene)[KEEPS], states(scene)[ONE]), ("rest", "rest"))

    def test_one_own_row_that_passed_is_enough_beside_one_closed(self):
        scene = settled(self, PLAN, SORTED)
        self.assertEqual(states(scene)[ONE], "fulfilled")

    def test_a_command_of_its_own_that_held_is_enough(self):
        scene = settled(self, PLAN, SORTED, LISTED, verdicts=("no", "no"), command="true")
        self.assertEqual(states(scene)[ONE], "fulfilled")

    def test_a_command_of_the_other_task_is_not(self):
        shared = [(KEEPS, {LISTED: "T2", SORTED: "T1"})]  # its command rests on the first row's task, the second one
        scene = settled(self, shared, SORTED, verdicts=("yes", "no"), command="true")
        self.assertEqual((states(scene)[ONE], states(scene)[TWO]), ("rest", "fulfilled"))

    def test_the_session_is_told_it_closed_in_the_plan_as_it_stands(self):
        lines = hooks.told(hooks.see(settled(self, SHARED, SORTED).project), whole=True)
        self.assertIn(f"- {words.REST}: {ONE}", lines)
        self.assertIn(f"- {words.FULFILLED}: {TWO}", lines)

    def test_an_open_plan_is_named_by_a_task_still_to_do_never_one_the_person_settled(self):
        scene = planned(self, tasks=(ONE, TWO, LAST), steps=[*SHARED, (FINDS, {HITS: "T3"})], command=None)
        answers(scene, told(("no", "It is not there."), ("yes",)), "yes")
        work(scene, KEEPS, "notes = []\n")
        ends(scene)
        closed(scene, {**WHY, "about": [SORTED]})
        with mock.patch.object(proposal, "OPEN_PLANS", 1):
            self.assertEqual(hooks.open_beside(hooks.see(scene.project)), [LAST])

    def test_with_the_check_off_what_the_person_closed_is_told_so_and_the_rest_skipped(self):
        scene = settled(self, SHARED, SORTED)
        machine.set_switch(scene.where, False)
        scene.hook("UserPromptSubmit", prompt="Made up.")
        found = {said: state for _, _, said, state, *_ in hooks._task_rows(hooks.see(scene.project))}
        self.assertEqual(found, {ONE: "rest", TWO: "off"})


class RiskTests(unittest.TestCase):
    """What the person took as a risk at the approval is settled by it, and is no evidence that a task passed."""

    def plan(self, *more):
        scene = Scene(self)
        scene.write("README.md", "A list of notes.\n")
        risk = entry("R1", RISK, None, [on_item("T1")], "unknown")
        approve_all(scene, lay([declared("T1", ONE), risk, *more], [("The risk is taken.", ["R1"]), *self.order(more)]))
        machine.set_switch(scene.where, True)
        scene.fakes(claude={"reviews": ["yes"]})
        scene.hook("UserPromptSubmit", prompt="Made up.")
        return scene

    def order(self, more):
        return [(FINDS, [each["id"] for each in more])] if more else []

    def test_a_task_with_a_risk_alone_is_told_closed(self):
        scene = self.plan()
        self.assertEqual(states(scene)[ONE], "rest")

    def test_beside_a_row_that_passed_it_is_told_passed(self):
        scene = self.plan(entry("R2", HITS, by_command("Run them.", "true"), [on_item("T1")]))
        self.assertEqual(states(scene)[ONE], "open")  # the work is still to do
        work(scene, FINDS, "def find(word): ...\n")
        ends(scene)
        self.assertEqual(states(scene)[ONE], "fulfilled")


if __name__ == "__main__":
    unittest.main()
