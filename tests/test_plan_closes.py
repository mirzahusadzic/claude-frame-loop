"""How a plan ends by itself: a row nothing here can check is asked of the person once, by one yes or no, when all else
of its plan is settled; and it hides nothing that failed beside it."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

from reviewed import FINDS, HITS, KEEPS, ONE, SORTED, TWO, answers, ends, planned, states, told, work
from scene import Scene, by_command, declared, entry, lay, on_item
from test_elsewhere import approve_all
from test_settled_by_you import answered, asks, held

from frameloop import claims, hooks, machine, words

LEFT = "An old list opens the same."  # what nothing here can check in one go
ASKED = (LEFT, words.CLOSE_ASK, [f"{words.AT_END} · {KEEPS}"])
WAITS = f"· open {LEFT} · {words.AT_END}"


def marked(test, seen=True, command=None, more=False, extra=False):
    """A plan of one task whose step has a row that needs opening, beside one a review reads where `seen` and a command
    where given; `more`, a second step for a task of its own; `extra`, the first is for no task at all."""
    scene = Scene(test)
    scene.write("README.md", "A list of notes.\n")
    on = [] if extra else [on_item("T1")]
    rows = [entry("L", LEFT, None, on, opening=True)]
    rows += [entry("R1", SORTED, rests=on)] if seen else []
    rows += [entry("C1", "The tests pass.", by_command("Run them.", command), on)] if command else []
    order = [(KEEPS, [each["id"] for each in rows])]
    if more:
        rows += [declared("T2", TWO), entry("R2", HITS, rests=[on_item("T2")])]
        order += [(FINDS, ["R2"])]
    approve_all(scene, lay([*([] if extra else [declared("T1", ONE)]), *rows], order))
    machine.set_switch(scene.where, True)
    scene.fakes(claude={"reviews": ["yes"]})
    scene.hook("UserPromptSubmit", prompt="Made up.")
    return scene


def done(scene, said=KEEPS, text="notes = []\n"):
    """The step's work done in a turn: whether the turn was held open, and what the person read, a line each."""
    work(scene, said, text)
    out, block = ends(scene)
    return held(out), [" ".join(line.split()) for line in block.split("\n")]


def finished(scene):
    return len(hooks.finished(hooks.see(scene.project)))


class AskedAtTheEndTests(unittest.TestCase):
    def test_it_is_asked_once_all_else_is_settled_and_a_yes_ends_the_plan(self):
        scene = marked(self, more=True)
        before, block = done(scene)
        self.assertEqual((before, asks(scene), finished(scene)), (False, [], 0))  # the other step is still to do
        self.assertIn(WAITS, block)  # and the report says why its task is open
        done(scene, FINDS, "found = []\n")
        self.assertEqual(asks(scene), [ASKED])
        self.assertEqual(answered(scene, 0), f"I answered in the picker:\n  1  {LEFT} · closed")
        scene.hook("UserPromptSubmit", prompt="Made up.")
        stands = states(scene)
        self.assertEqual((stands[KEEPS], stands[ONE], finished(scene), asks(scene)), ("fulfilled", "fulfilled", 1, []))

    def test_a_no_leaves_the_plan_open_and_it_is_asked_no_more(self):
        scene = marked(self)
        done(scene)
        self.assertEqual(answered(scene), f"I answered in the picker:\n  1  {LEFT} · left open")
        out = scene.turn(lambda: None)
        self.assertNotIn("decision", out if isinstance(out, dict) else {})
        self.assertEqual((asks(scene), finished(scene), states(scene)[ONE]), ([], 0, "open"))

    def test_with_nothing_else_under_the_task_a_yes_tells_it_closed_never_passed(self):
        scene = marked(self, seen=False)
        self.assertFalse(done(scene)[0])
        self.assertEqual((scene.calls(), asks(scene)), ([], [ASKED]))  # nothing of it is reviewed
        answered(scene, 0)
        scene.hook("UserPromptSubmit", prompt="Made up.")
        self.assertEqual((states(scene)[KEEPS], states(scene)[ONE], finished(scene)), ("rest", "rest", 1))

    def test_one_of_a_step_no_task_needs_is_asked_before_its_plan_ends(self):
        scene = marked(self, more=True, extra=True)
        done(scene, FINDS, "found = []\n")
        _, block = done(scene)
        # the task whose work ended a turn before is asked about now; the extra never passes with a row of it open
        self.assertEqual(block[1:4], [f"✓ passed 1 {TWO}", f"· open 2 Extra: {KEEPS}", WAITS])
        self.assertEqual((asks(scene), finished(scene)), ([ASKED], 0))
        self.assertEqual(answered(scene, 0), f"I answered in the picker:\n  1  {LEFT} · closed")
        self.assertEqual((states(scene)[KEEPS], finished(scene)), ("fulfilled", 1))

    def test_a_row_answered_in_two_windows_or_taken_from_the_step_changes_nothing_more(self):
        scene = marked(self, seen=False, command="true")
        done(scene)
        ident = scene.by_hand("line", scene.session)[1]["asks"]
        frame = scene.framed()
        self.assertEqual(answered(scene, 0), f"I answered in the picker:\n  1  {LEFT} · closed")
        self.assertEqual(scene.framed(), frame)  # the row closes by the person's tick alone
        again = scene.approving(ident, "--ticked", "0")[1]
        self.assertIn(f"{LEFT} · {words.ANSWERS['moved']}", again["said"])
        self.assertEqual((states(scene)[KEEPS], states(scene)[ONE]), ("fulfilled", "fulfilled"))  # by its command


class BesideTests(unittest.TestCase):
    """What failed in the same step is told and goes back as ever, and the row is asked about once it is mended."""

    def test_a_command_that_fails_beside_it_goes_back(self):
        scene = marked(self, seen=False, command="grep -q done keep.py")
        self.assertTrue(done(scene)[0])
        self.assertEqual(asks(scene), [])
        self.assertFalse(done(scene, text="done = []\n")[0])
        self.assertEqual(asks(scene), [ASKED])

    def test_a_no_beside_it_goes_back(self):
        scene = marked(self)
        answers(scene, told(("no", "The order is lost.")), "yes")
        self.assertTrue(done(scene)[0])
        self.assertEqual((asks(scene), states(scene)[ONE]), ([], "open"))


class EarlierTests(unittest.TestCase):
    def test_a_plan_approved_before_keeps_an_unknown_it_said_stays_open(self):
        scene = planned(self, command=None)
        frame = scene.framed()
        row = next(each for each in frame["claims"] if each["words"] == KEEPS)
        part = row["ledger"]["parts"][0]
        part.update(check=None, role="unknown")  # as a release before wrote one the picker showed as «Stays open»
        row["predicts"] = "open"
        scene.frame(frame)
        scene.approve("")
        scene.hook("UserPromptSubmit", prompt="Made up.")
        done(scene)
        self.assertEqual(states(scene)[ONE], "open")
        self.assertEqual(claims.load(scene.project).faults, {})


if __name__ == "__main__":
    unittest.main()
