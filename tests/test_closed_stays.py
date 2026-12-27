"""Rows the person closed stay closed when their code changes later: a step whose every row they closed opens no more
and holds no turn, and one closed beside others leaves its own task settled while the others are asked again."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

from reviewed import FINDS, KEEPS, LISTED, ONE, PLAN, SORTED, TWO, answers, asked, ends, planned, states, told
from test_closed_row import closed

STEPS = [(KEEPS, {SORTED: "T1", LISTED: "T2"}), PLAN[1]]  # the first step's rows, each under a task of its own
WHY = "The change already does it; the reviewer missed the line."


def flat(block):
    return [" ".join(line.split()) for line in block.split("\n")]


class ClosedTests(unittest.TestCase):
    def refused(self, *rows, command=None, verdicts=("no", "no")):
        """The step done once with these answers, then these rows of it closed by the person as they stand."""
        scene = planned(self, steps=STEPS, command=command)
        answers(scene, told(*[(each, "It is not there.") for each in verdicts]), "yes")
        self.turn(scene, "notes = []\n", done=True)
        closed(scene, {"words": WHY, "about": list(rows)})
        scene.hook("UserPromptSubmit", prompt="Made up.")  # the person's close, taken
        return scene

    def turn(self, scene, text, carried=KEEPS, done=False):
        """One turn that writes the step's file, under a step's carry or none: whether it is held open, and what the
        person reads."""
        if carried:
            scene.declare("", carried)
        scene.write("keep.py", text)
        if done:
            scene.done(carried)
        out, block = ends(scene)
        scene.hook("UserPromptSubmit", prompt="Made up.")
        return out.get("decision") == "block", flat(block)


class WholeTests(ClosedTests):
    """Every row of the step closed, and no command to hold it."""

    def test_a_step_whose_every_row_is_closed_opens_no_more_whoever_changes_its_lines(self):
        for carried in (KEEPS, FINDS, None):
            with self.subTest(carried=carried):
                scene = self.refused(SORTED, LISTED)
                held, block = self.turn(scene, "notes = [1]\n", carried)
                self.assertFalse(held, block)
                self.assertFalse([line for line in block if "open again" in line], block)
                stands = states(scene)
                self.assertEqual((stands[KEEPS], stands[ONE]), ("rest", "fulfilled"))
                self.assertEqual(len(asked(scene)), 1)  # nothing is asked of it again

    def test_declared_done_again_nothing_of_it_is_asked(self):
        scene = self.refused(SORTED, LISTED)
        held, _ = self.turn(scene, "notes = [1]\n", done=True)
        self.assertEqual((held, len(asked(scene)), states(scene)[KEEPS]), (False, 1, "rest"))


class BesideTests(ClosedTests):
    """One row of the step closed, the other passed."""

    def test_the_closed_rows_task_stays_settled_while_the_other_is_asked_again(self):
        scene = self.refused(SORTED, verdicts=("no", "yes"))
        self.assertEqual(states(scene)[ONE], "fulfilled")
        _, block = self.turn(scene, "notes = [1]\n")
        self.assertIn(f"✓ passed 1 {ONE}", block)
        self.assertEqual(states(scene)[ONE], "fulfilled")
        self.assertNotEqual(states(scene)[TWO], "fulfilled")
        at = next(n for n, line in enumerate(block) if line.endswith(f"2 {TWO}"))
        self.assertEqual([n for n, line in enumerate(block) if f"open again {KEEPS}" in line], [at + 1], block)
        self.turn(scene, "notes = [2]\n", done=True)
        self.assertEqual(asked(scene), [[SORTED, LISTED], [LISTED]])
        self.assertEqual(states(scene)[KEEPS], "fulfilled")

    def test_a_row_still_open_opens_the_step_and_holds_the_turn(self):
        scene = self.refused(SORTED, verdicts=("no", "yes"))
        held, _ = self.turn(scene, "notes = [1]\n")
        self.assertTrue(held)


class CommandTests(ClosedTests):
    """Every row of the step closed, and a command that is not."""

    def last(self, scene):
        """The plan's other step done, which ends the plan: the commands of this one run once more."""
        scene.declare("", FINDS)
        scene.write("find.py", "def find(word): ...\n")
        scene.done(FINDS)
        out, block = ends(scene)
        return out.get("decision") == "block", flat(block)

    def test_the_step_stays_and_its_command_runs_again_as_the_plan_ends(self):
        scene = self.refused(SORTED, LISTED, command="! grep -q broken keep.py")
        held, block = self.turn(scene, "notes = [1]\n")
        self.assertEqual((held, states(scene)[KEEPS]), (False, "fulfilled"), block)
        self.assertFalse([line for line in block if "open again" in line or "held" in line], block)
        held, block = self.last(scene)
        self.assertEqual((held, states(scene)[KEEPS]), (False, "fulfilled"), block)
        self.assertTrue([line for line in block if "held" in line and "2 of 2" in line], block)

    def test_a_command_that_fails_on_the_change_holds_the_step_open_as_the_plan_ends(self):
        scene = self.refused(SORTED, LISTED, command="! grep -q broken keep.py")
        self.assertFalse(self.turn(scene, "broken = 1\n")[0])
        held, block = self.last(scene)
        self.assertTrue(held, block)
        self.assertEqual(states(scene)[KEEPS], "open")


if __name__ == "__main__":
    unittest.main()
