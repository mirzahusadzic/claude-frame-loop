"""Which commands a turn's end runs: those of the steps finished in it alone. The commands of steps finished before run
once more as the last step of their plan ends, and one that did not hold runs again at once. While they run, the line
above the prompt says how far it is."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import os
import shlex
import time
import unittest
from unittest import mock

from reviewed import asked
from scene import Scene, by_command, declared, entry, lay, on_item

from frameloop import claims, machine, now, steps, words

TASK = "The notes can be read back."
STEPS = ("The notes are kept", "The notes are sorted", "The notes are counted")
LINES = (
    "notes = []\nname = 'notes'\n",
    "in_order = sorted(notes)\n",
    "count = len(notes)\n",
)  # what each step puts into one file


@unittest.skipIf(os.name == "nt", "the command is a POSIX shell's")
class OnceTests(unittest.TestCase):
    def setUp(self):
        """A plan of three steps that write one file, each with a command that notes its number as it runs and fails
        while the file holds «broken <its number>», the check on and every row answered yes."""
        self.scene = scene = Scene(self)
        scene.write("README.md", "A list of notes.\n")
        self.ran = scene.outside / "ran"
        items, order = [declared("T1", TASK)], []
        for n, said in enumerate(STEPS, 1):
            command = f"echo {n} >> {shlex.quote(str(self.ran))}; ! grep -q 'broken {n}' list.py"
            items.append(entry(f"W{n}", f"{said} in one file.", rests=[on_item("T1")]))
            items.append(entry(f"C{n}", f"Test {n} passes.", by_command("Run it.", command), [on_item("T1")]))
            order.append((said, [f"W{n}", f"C{n}"]))
        pact = {"how": "contract", "words": "Run it.", "command": f"echo 9 >> {shlex.quote(str(self.ran))}"}
        pact.update(provider=STEPS[0], dependents=[STEPS[2]])
        items.append(entry("P9", "The count fits the notes.", pact, [on_item("T1")]))
        code, said = scene.approving(scene.propose(lay(items, order))["id"], "--ticked", "0,1,2,3")
        self.assertEqual(code, 0, said)
        machine.set_switch(scene.where, True)
        scene.fakes()
        self.text = ""

    def handle(self, n: int) -> str:
        frame = claims.load(self.scene.project).frames[""]
        row = next(each for each in frame["claims"] if each["words"] == STEPS[n - 1])
        return steps.handles(claims.load(self.scene.project))[("", claims.row_id("", row))]

    def mark(self, verb: str, n: int) -> None:
        self.scene.shell(f": frame-loop {verb} {self.handle(n)}", call=f"m-{time.time_ns()}")

    def turn(self, *finished, text=None, carries=(), closed=True) -> str:
        """A turn that finishes each step named, its line put at the end of the file, or `text` in its place; and what
        its end told the person."""
        self.scene.hook("UserPromptSubmit", prompt="Go on.")
        for n in finished or carries:
            self.mark("carries", n)
            self.text = self.text + LINES[n - 1] if text is None else text
            self.scene.write("list.py", self.text)
            if finished:
                self.mark("done", n)
        if not finished and not carries and text is not None:
            self.text = text
            self.scene.write("list.py", text)
        self.ran.write_text("", "utf-8")
        told = self.scene.hook("Stop", stop_hook_active=False)
        return told.get("reason") or told.get("systemMessage") or ""

    def commands(self, contract=False) -> list[int]:
        """The number of each command of a step the last turn's end ran, and 9 for the contract where asked."""
        ran = sorted(map(int, self.ran.read_text("utf-8").split()))
        return ran if contract else [n for n in ran if n != 9]

    def standing(self, n: int):
        return self.scene.standing("", STEPS[n - 1]).tension

    def test_each_turns_end_runs_its_own_and_the_earlier_ones_run_once_more_as_the_plan_ends(self):
        self.turn(1)
        self.assertEqual(self.commands(), [1])
        self.turn(2)  # in the same file, beside the first step's lines
        self.assertEqual(self.commands(), [2])
        self.assertEqual([self.standing(n) for n in (1, 2)], ["fulfilled"] * 2)
        line = []  # what the line above the prompt says meanwhile
        with mock.patch.object(now, "doing", side_effect=line.append):
            said = self.turn(3)
        self.assertEqual(self.commands(), [1, 2, 3])
        self.assertIn(words.BLOCK_CHECKS.format(n=4, m=4), said)  # the contract with them
        self.assertEqual(line[:4], [f"running command {n} of 4" for n in (1, 2, 3, 4)])
        self.assertEqual([self.standing(n) for n in (1, 2, 3)], ["fulfilled"] * 3)
        self.assertEqual(len(asked(self.scene)), 3)  # and nothing is reviewed twice
        self.turn(text=self.text + "# read back by hand\n")  # the plan has ended: a later change runs none
        self.assertEqual(self.commands(), [])

    def test_a_step_that_a_later_one_broke_is_told_as_the_plan_ends_and_runs_again_at_once(self):
        self.turn(1)
        said = self.turn(2, text=self.text + LINES[1] + "# broken 1\n")
        self.assertEqual((self.commands(), self.standing(1)), ([2], "fulfilled"))
        self.assertNotIn("failed", said)
        said = self.turn(3)
        self.assertEqual((self.commands(), self.standing(1)), ([1, 2, 3], "open"))
        self.assertIn("failed", said)
        self.turn(text=self.text.replace("# broken 1\n", ""))  # mended, and nothing declared
        self.assertEqual((self.commands(), self.standing(1)), ([1], "fulfilled"))

    def test_a_step_that_a_later_one_changed_is_reviewed_at_once_and_tested_at_the_end(self):
        self.turn(1)
        self.turn(2, text=self.text.replace("notes = []", "notes = ['one']") + LINES[1])
        self.assertEqual(self.commands(), [2])
        self.assertEqual([self.standing(n) for n in (1, 2)], ["fulfilled"] * 2)
        self.assertEqual(len(asked(self.scene)), 3)  # the first step's row is read as its lines stand now
        self.turn(3)
        self.assertEqual(self.commands(), [1, 2, 3])

    def test_a_contract_waits_for_the_plans_end_too_where_a_later_step_changed_one_it_joins(self):
        self.turn(1)
        self.assertEqual(self.commands(contract=True), [1, 9])  # it joins the first step and the third
        self.turn(2, text=self.text.replace("notes = []", "notes = ['one']") + LINES[1])
        self.assertEqual(self.commands(contract=True), [2])
        self.turn(3)
        self.assertEqual(self.commands(contract=True), [1, 2, 3, 9])

    def test_a_step_declared_done_again_over_the_same_work_runs_none(self):
        self.turn(1, 2, 3)
        self.assertEqual(self.commands(), [1, 2, 3])  # all finished in one turn: once each
        self.scene.hook("UserPromptSubmit", prompt="And?")
        self.mark("done", 3)
        self.ran.write_text("", "utf-8")
        self.scene.hook("Stop", stop_hook_active=False)
        self.assertEqual(self.commands(), [])

    def test_a_plan_with_a_step_left_to_do_or_opened_by_hand_has_not_ended(self):
        self.turn(1)
        self.turn(3)
        self.assertEqual(self.commands(), [3])
        self.turn(text=self.text.replace("notes = []", "notes = ['one']"))  # by hand, under no step
        self.turn(2)
        self.assertEqual(self.commands(), [2])
        self.turn(1, text=self.text)
        self.assertEqual(self.commands(), [1, 2, 3])


if __name__ == "__main__":
    unittest.main()
