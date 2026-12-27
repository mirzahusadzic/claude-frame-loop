"""A plan brought back: what it leaves alone stays as it was, and a finished task asks nothing and stays finished."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import unittest

from reviewed import FINDS, HITS, KEEPS, LISTED, ONE, PLAN, RULE, SORTED, TWO, ends, planned, states, work
from scene import by_command, by_paths, declared, entry, lay, on_item
from test_amend import amending

from frameloop import claims, machine, words

ANY = "A word in any case gives the notes."  # the row a plan brought back adds
CASE = "The case is left aside."  # the step it adds
WHY = {"words": "The case is to be left aside.", "about": TWO}
SHARED = [(KEEPS, {SORTED: "T1", LISTED: "T2"}), (FINDS, {HITS: "T2"})]  # a first step that serves both tasks
KEPT = "The tests of step 1 pass."  # the command of the first step, which serves the first task


def tested(n: int, task: str) -> dict:
    return entry(f"C{n}", f"The tests of step {n} pass.", by_command("Run them.", "true"), [on_item(task)])


def otherwise(items: list, said: str, command: str) -> list:
    """The same rows, with another command under the words of one."""
    return [{**each, "check": by_command("Run them.", command)} if each["words"] == said else each for each in items]


def row(ident: str, said: str, task: str) -> dict:
    return entry(ident, said, rests=[on_item(task)])


class BroughtBackTests(unittest.TestCase):
    def begun(self, steps=PLAN, **plan):
        """The first step done and passed, and with it the first task; the second task still open."""
        scene = planned(self, steps=steps, **plan)
        work(scene, KEEPS, "def kept(notes):\n    return notes\n")
        ends(scene)
        scene.hook("UserPromptSubmit", prompt="Leave the case aside.")
        self.assertEqual((states(scene)[ONE], states(scene)[TWO]), ("fulfilled", "open"))
        return scene

    def back(self, scene, items, order, why=WHY):
        """The plan brought back, as the picker shows it."""
        kept = scene.propose(lay(items, order, reason=why))
        self.assertEqual(kept["faults"], [])
        return kept, scene.by_hand("show", kept["id"])[1]

    def approve(self, scene, kept, shown):
        every = ",".join(map(str, range(len(shown["proposal"]["items"]))))
        self.assertTrue(scene.approving(kept["id"], "--ticked", every)[1]["written"])
        scene.hook("UserPromptSubmit", prompt="Go on.")

    def step(self, scene, said):
        """A step of the plan file: the words of its rows, and of its commands."""
        frame = json.loads((scene.project / ".frame" / "frame.json").read_text("utf-8"))
        parts = next(each["ledger"]["parts"] for each in frame["claims"] if each["words"] == said)
        return [each["words"] for each in parts], [h["words"] for h in frame["holds"] if h.get("piece") == said]

    def whole(self, *less, more=()):
        """Both tasks sent again with all their work, but what is named, and a new row for the second."""
        rows = [row("R11", SORTED, "T1"), row("R12", LISTED, "T1"), tested(1, "T1")]
        rows += [row("R21", HITS, "T2"), tested(2, "T2"), row("R22", ANY, "T2"), *more]
        rows = [each for each in rows if each["words"] not in less]
        ids = [each["id"] for each in rows]
        steps = [(KEEPS, ("R11", "R12", "C1", "R13")), (FINDS, ("R21", "C2", "R22"))]
        order = [(said, [each for each in carries if each in ids]) for said, carries in steps]
        return [declared("T1", ONE), declared("T2", TWO), *rows], order

    def test_a_finished_task_sent_again_stays_as_it_is_whatever_the_plan_forgot_of_it(self):
        scene = self.begun()
        kept, shown = self.back(scene, *self.whole(LISTED, KEPT))
        self.assertIn(words.mended(ONE, "stays"), kept["said"])
        self.assertEqual(shown["leaves"], [])  # nothing of it leaves, so nothing is asked
        self.assertNotIn(ONE, [each["words"] for each in shown["proposal"]["items"]])
        self.assertEqual(shown["revision"]["counts"]["carried"], [1, 2])
        self.approve(scene, kept, shown)
        self.assertEqual(self.step(scene, KEEPS), ([SORTED, LISTED], [KEPT]))
        self.assertEqual((states(scene)[ONE], states(scene)[KEEPS]), ("fulfilled", "fulfilled"))

    def test_a_finished_task_stays_beside_a_path_rule_and_a_row_that_rests_on_it_twice(self):
        scene = self.begun(rule=("README.md",))
        items, order = self.whole()
        items = [{**each, "rests": [on_item("R11"), on_item("T1")]} if each["id"] == "R12" else each for each in items]
        self.assertEqual(self.back(scene, items, order)[1]["leaves"], [RULE])  # a rule of no task, forgotten: asked
        kept, shown = self.back(scene, [*items, entry("U", RULE, by_paths(RULE, ("README.md",)))], order)
        self.assertEqual((shown["leaves"], words.mended(ONE, "stays") in kept["said"]), ([], True))
        self.approve(scene, kept, shown)
        self.assertIn(RULE, [each["words"] for each in claims.load(scene.project).frames[""]["holds"]])
        self.assertEqual((states(scene)[ONE], states(scene)[KEEPS]), ("fulfilled", "fulfilled"))

    def test_a_finished_task_the_plan_changes_is_laid_out_and_asked_about(self):
        scene = self.begun()
        dated = "Each note has its date."
        about = {"words": "The date is to be kept.", "about": ONE}
        for case, more, why in (
            ("a new row under it", [row("R13", dated, "T1")], WHY),
            ("the reason is about it", [], about),
            ("the reason is about a row of it", [], {**about, "about": SORTED}),
        ):
            with self.subTest(case):
                kept, shown = self.back(scene, *self.whole(LISTED, more=more), why)
                self.assertNotIn(words.mended(ONE, "stays"), kept["said"])
                self.assertEqual(shown["leaves"], [LISTED])
                self.assertIn(ONE, [each["words"] for each in shown["proposal"]["items"]])

    def test_a_step_laid_out_again_keeps_its_row_and_command_for_the_task_left_alone(self):
        scene = self.begun(SHARED)
        items = [declared("T2", TWO), row("R12", LISTED, "T2"), row("R22", ANY, "T2")]
        kept, shown = self.back(scene, items, [(KEEPS, ["R12", "R22"])])
        self.assertEqual(shown["leaves"], [FINDS, "The tests of step 2 pass."])
        self.assertNotIn(words.mended(ONE, "unserved"), kept["said"])  # never asked whether to leave it for later
        self.approve(scene, kept, shown)
        self.assertEqual(self.step(scene, KEEPS), ([SORTED, LISTED, ANY], [KEPT]))
        self.assertEqual(states(scene)[KEEPS], "opened")  # it has a row more to build
        work(scene, KEEPS, "def kept(notes):\n    return [each.lower() for each in notes]\n")
        ends(scene)
        self.assertEqual({states(scene)[each] for each in (ONE, TWO, KEEPS)}, {"fulfilled"})

    def test_a_shared_step_that_only_loses_a_row_stays_passed_with_no_new_review(self):
        scene = self.begun(SHARED)
        made = len(scene.calls())
        kept, shown = self.back(scene, [declared("T2", TWO), row("R22", ANY, "T2")], [(CASE, ["R22"])])
        self.assertEqual(shown["leaves"], [FINDS, LISTED, "The tests of step 2 pass."])
        self.approve(scene, kept, shown)
        self.assertEqual(self.step(scene, KEEPS), ([SORTED], [KEPT]))
        self.assertEqual((states(scene)[ONE], states(scene)[KEEPS]), ("fulfilled", "fulfilled"))
        work(scene, CASE, "def case(notes):\n    return notes\n")
        self.assertNotIn(words.TENSIONS["opened"], ends(scene)[1])
        self.assertEqual((len(scene.calls()) - made, states(scene)[TWO]), (1, "fulfilled"))

    def test_a_step_that_loses_a_row_is_opened_where_a_command_of_its_words_runs_something_else(self):
        for case, command, stands in (("the same command", "true", "fulfilled"), ("another", "test -d .", "opened")):
            with self.subTest(case):
                scene = self.begun()
                items, order = self.whole(LISTED, more=[row("R13", "Each note has its date.", "T1")])
                order = [(KEEPS, ["R11", "C1"]), (CASE, ["R13"]), (FINDS, ["R21", "C2", "R22"])]
                kept, shown = self.back(scene, otherwise(items, KEPT, command), order)
                self.approve(scene, kept, shown)
                self.assertEqual(self.step(scene, KEEPS), ([SORTED], [KEPT]))
                self.assertEqual((states(scene)[KEEPS], states(scene)[ONE]), (stands, "open"))

    def test_a_row_of_a_shared_step_given_a_command_leaves_the_other_task_its_own(self):
        scene = self.begun(SHARED)
        kept = amending(scene, LISTED, "test -f keep.py", "A run shows it.")[1]
        self.assertEqual(kept["faults"], [])
        shown = scene.by_hand("show", kept["id"])[1]
        self.approve(scene, kept, shown)
        rows, commands = self.step(scene, KEEPS)
        self.assertEqual((rows, sorted(commands)), ([SORTED], sorted([KEPT, LISTED])))  # once, as a command alone
        self.assertNotEqual(states(scene)[KEEPS], "fulfilled")  # its new command has still to run
        made = len(scene.calls())
        scene.done(KEEPS)
        ends(scene)
        self.assertEqual(
            (states(scene)[KEEPS], states(scene)[ONE], states(scene)[TWO]), ("fulfilled", "fulfilled", "open")
        )
        self.assertLessEqual(len(scene.calls()) - made, 1)

    def off(self, scene):
        machine.set_switch(scene.where, False)
        scene.hook("UserPromptSubmit", prompt="Leave the case aside.")
        self.assertNotIn("fulfilled", states(scene).values())  # nothing reads as passed with the check off

    def test_a_finished_task_stays_as_it_is_with_the_check_off_too(self):
        scene = self.begun()
        self.off(scene)
        made = len(scene.calls())
        kept, shown = self.back(scene, *self.whole(LISTED, KEPT))
        self.assertIn(words.mended(ONE, "stays"), kept["said"])
        self.assertEqual(shown["leaves"], [])
        self.assertNotIn(ONE, [each["words"] for each in shown["proposal"]["items"]])
        self.approve(scene, kept, shown)
        self.assertEqual(self.step(scene, KEEPS), ([SORTED, LISTED], [KEPT]))
        self.assertNotIn("fulfilled", states(scene).values())  # and it still passes nothing
        ends(scene)
        self.assertEqual(len(scene.calls()), made)  # no review for any of it
        machine.set_switch(scene.where, True)
        scene.hook("UserPromptSubmit", prompt="Go on.")
        self.assertEqual((states(scene)[ONE], states(scene)[KEEPS]), ("fulfilled", "fulfilled"))

    def test_a_task_no_review_passed_or_whose_work_changed_since_is_asked_about_with_the_check_off(self):
        def never_read(scene):  # the second step, done with the check off alone
            self.off(scene)
            work(scene, FINDS, "def find(notes, word):\n    return [each for each in notes if word in each]\n")
            ends(scene)

        def changed(scene):
            self.off(scene)
            scene.write("keep.py", "def kept(notes):\n    return sorted(notes)\n")
            ends(scene)

        for case, happens, task, less in (("done unread", never_read, TWO, HITS), ("changed", changed, ONE, LISTED)):
            with self.subTest(case):
                scene = self.begun()
                happens(scene)
                made = len(scene.calls())
                about = {"words": "The case is to be left aside.", "about": ONE if task == TWO else TWO}
                items, order = self.whole(less, ANY)
                items = [*items, row("R13", "Each note has its date.", "T1" if task == TWO else "T2")]
                kept, shown = self.back(scene, items, [*order, (CASE, ["R13"])], about)
                self.assertNotIn(words.mended(task, "stays"), kept["said"])
                self.assertIn(task, [each["words"] for each in shown["proposal"]["items"]])
                self.assertEqual(shown["leaves"], [less])
                self.assertEqual(len(scene.calls()), made)


if __name__ == "__main__":
    unittest.main()
