"""The same words may stand twice where the tool tells the two apart: a step and a row it holds, a command and the row
beside it, a task and the row that serves it, and rows under steps of two plans. Each still stands, closes and leaves
by itself. What a plan file holds once, a task's words and a step's, stays refused."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

from reviewed import answers, states, work
from scene import SEEN, Scene, by_command, declared, entry, lay, on_item
from test_amend import amending, approved

from frameloop import approval, claims, ledger, machine, proposal, words

TASK, STEP = "Notes are listed in the order they came.", "The list keeps the order notes came in."
ROW, OTHER = "The oldest note is first.", "Notes can be found by a word."
ON_TASK = [on_item("T1")]


def plan(*items, order=((STEP, ("R1",)),), task=TASK, **more):
    return lay([declared("T1", task), *items], order, **more)


def seen_row(said, ident="R1"):
    return entry(ident, said, SEEN, ON_TASK)


def command(said, ident="C1", run="true"):
    return entry(ident, said, by_command("Run it.", run), ON_TASK)


def ran(scene) -> list:
    """The commands the frame holds, in its order."""
    return [hold["command"] for hold in scene.framed()["holds"]]


def approve(scene, draft):
    """The plan kept and approved whole, as the person approves it in the picker."""
    said = scene.propose(draft, current=True)
    assert said["id"] is not None, said
    held, raw = proposal.read(scene.where, said["id"])
    scene.ticked(said["id"], range(len(held["items"])), proposal.shown(raw))


def faults(draft):
    found = ledger.form_faults({key: draft[key] for key in ledger.KEYS})
    return [(each.where, each.expect) for each in found]


class FormTests(unittest.TestCase):
    def test_words_the_tool_tells_apart_may_stand_twice(self):
        for name, draft in {
            "a step in its own row's words": plan(seen_row(STEP)),
            "a step in its own command's words": plan(command(STEP), order=[(STEP, ["C1"])]),
            "a command beside its row": plan(seen_row(ROW), command(ROW), order=[(STEP, ["R1", "C1"])]),
            "a task in its row's words": plan(seen_row(TASK)),
            "a task in its command's words": plan(command(TASK), order=[(STEP, ["C1"])]),
            "two commands that run different things": plan(
                command(ROW), command(ROW, "C2", "test -f README.md"), order=[(STEP, ["C1", "C2"])]
            ),
        }.items():
            with self.subTest(name):
                self.assertEqual(faults(draft), [])

    def test_words_that_would_make_two_things_one_are_still_refused(self):
        two = [("A first step.", ["R1"]), ("A next step.", ["R2"])]
        for name, draft, where, expect in (
            ("two rows", plan(seen_row(ROW), seen_row(ROW, "R2"), order=two), "ledger.items[2].words", "unique"),
            ("a command twice", plan(command(ROW), command(ROW, "C2")), "ledger.items[2].words", "unique"),
            ("two tasks", plan(declared("T2", TASK), seen_row(ROW)), "ledger.items[1].words", "unique"),
            ("two steps", plan(seen_row(ROW), seen_row(OTHER, "R2"), order=[(STEP, ["R1"]), (STEP, ["R2"])]),
             "ledger.order[1].words", "step-words"),
            ("a step in its task's words", plan(seen_row(ROW), order=[(TASK, ["R1"])]),
             "ledger.order[0].words", "step-words"),
            ("a step in another step's row", plan(seen_row(ROW), seen_row(OTHER, "R2"),
             order=[(OTHER, ["R1"]), (STEP, ["R2"])]), "ledger.order[0].words", "step-words"),
        ):  # fmt: skip
            with self.subTest(name):
                self.assertIn((where, expect), faults(draft))


class StandingTests(unittest.TestCase):
    def test_a_task_a_step_and_a_command_in_a_rows_words_each_stand_by_themselves(self):
        scene = Scene(self)
        scene.write("README.md", "A list of notes.\n")
        rows = [seen_row(TASK), seen_row(STEP, "R2"), command(TASK), command(STEP, "C2")]
        approve(scene, plan(*rows, order=[(STEP, ["R1", "R2", "C1", "C2"])]))
        self.assertEqual(claims.load(scene.project).faults, {})
        machine.set_switch(scene.where, True)
        scene.fakes(claude={"reviews": ["yes"]})
        no = {"items": {"I1": {"lines": [1], "sentence": "It sorts by name.", "verdict": "no"},
                        "I2": {"lines": [1], "sentence": "It keeps them.", "verdict": "yes"}}}  # fmt: skip
        answers(scene, {"structured_output": no})
        scene.hook("UserPromptSubmit", prompt="Made up.")
        work(scene, STEP, "notes = sorted(notes)\n")
        scene.hook("Stop", stop_hook_active=False)
        self.assertEqual(states(scene)[TASK], "open")  # its command held, its row in the same words was answered no
        answers(scene, "yes")
        scene.hook("UserPromptSubmit", prompt="Made up.")
        work(scene, STEP, "notes = list(notes)\n")
        scene.hook("Stop", stop_hook_active=False)
        self.assertEqual(states(scene), {TASK: "fulfilled", STEP: "fulfilled"})

    def test_a_row_left_out_is_told_though_a_command_in_its_words_stays(self):
        scene = Scene(self)
        approve(scene, plan(seen_row(ROW), seen_row(OTHER, "R2"), command(ROW), order=[(STEP, ["R1", "R2", "C1"])]))
        why = {"words": "The step is too large.", "about": STEP}
        again = plan(seen_row(OTHER, "R2"), command(ROW), order=[("Smaller steps.", ["R2", "C1"])], reason=why)
        root = claims.load(scene.project).frames[""]
        held = {**ledger.proposal_of(again), "plan": claims.plan_of(root["claims"][0]), proposal.SPLIT: STEP}
        self.assertEqual(proposal.leaving(scene.project, held), [ROW])


class ChecksTests(unittest.TestCase):
    """Two commands of a step in the same words each stand by what they run, and neither goes with the other untold."""

    WHY = {"words": "The list is long.", "about": TASK}

    def opened(self, *items) -> Scene:
        scene = Scene(self)
        scene.write("README.md", "A list of notes.\n")
        approve(scene, plan(*items, order=[(STEP, [each["id"] for each in items])]))
        return scene

    def again(self, scene, *items) -> list:
        """What a plan laid out again with these items would leave out; then it is approved."""
        draft = plan(*items, order=[(STEP, [each["id"] for each in items])], reason=self.WHY)
        ident = scene.propose(draft)["id"]
        leaves = scene.by_hand("show", ident)[1]["leaves"]
        held, raw = proposal.read(scene.where, ident)
        scene.ticked(ident, range(len(held["items"])), proposal.shown(raw))
        return leaves

    def test_a_check_given_way_to_a_command_stands_beside_the_command_in_its_words(self):
        for name, items, said in (
            ("a row", (seen_row(ROW), command(ROW)), ROW),
            ("a task", ({**declared("T1", TASK), "check": SEEN}, command(TASK)), TASK),
        ):
            with self.subTest(name):
                scene = Scene(self)
                scene.write("README.md", "A list of notes.\n")
                carried = [each["id"] for each in items]
                items = items if carried[0] == "T1" else (declared("T1", TASK), *items)
                approve(scene, lay(list(items), [(STEP, carried)]))
                code, answer = amending(scene, said, "test -f README.md")
                self.assertEqual((code, answer["faults"]), (0, []), answer)
                self.assertEqual(approved(scene, answer["id"])[0], 0)
                self.assertCountEqual(ran(scene), ["true", "test -f README.md"])
                self.assertEqual(claims.load(scene.project).faults, {})

    def test_a_command_laid_out_again_takes_the_place_of_its_own_alone(self):
        scene = self.opened(command(ROW), command(ROW, "C2", "test -f README.md"))
        self.assertEqual(ran(scene), ["true", "test -f README.md"])
        self.assertEqual(self.again(scene, command(ROW), command(ROW, "C2", "test -s README.md")), [])
        self.assertEqual(ran(scene), ["true", "test -s README.md"])

    def test_a_command_the_plan_no_longer_holds_is_told_though_another_in_its_words_stays(self):
        scene = self.opened(command(ROW), command(ROW, "C2", "test -f README.md"))
        self.assertEqual(self.again(scene, command(ROW, "C2", "test -f README.md")), [f"{ROW} · true"])
        self.assertEqual(ran(scene), ["test -f README.md"])

    def test_a_command_left_out_in_the_words_of_a_task_or_row_that_stays_is_told_by_what_it_runs(self):
        """«Left out» and a task's own words would read as if the task went."""
        for name, dropped, told in (
            ("a task's", [command(TASK)], [f"{TASK} · true"]),
            ("a row's", [command(ROW)], [f"{ROW} · true"]),
            ("a step's", [command(STEP)], [f"{STEP} · true"]),
            ("one of its own", [command("The list is read.")], ["The list is read."]),
        ):
            with self.subTest(name):
                scene = self.opened(seen_row(ROW), *dropped)
                self.assertEqual(self.again(scene, seen_row(ROW)), told)

    def test_a_row_and_its_command_left_out_in_the_same_words_are_asked_once(self):
        scene = self.opened(seen_row(ROW), command(ROW), seen_row(OTHER, "R2"))
        self.assertEqual(self.again(scene, seen_row(OTHER, "R2")), [ROW])


class TwoPlansTests(unittest.TestCase):
    def opened(self, theirs=None) -> Scene:
        """A plan whose step's row is ROW, and with `theirs` a second plan beside it whose step's row says that."""
        scene = Scene(self)
        scene.write("README.md", "A list of notes.\n")
        approve(scene, plan(seen_row(ROW)))
        if theirs is not None:
            approve(scene, plan(seen_row(theirs), task=OTHER, order=[("A search looks in each note.", ["R1"])]))
            self.assertEqual((claims.load(scene.project).faults, len(claims.plans(scene.framed()))), ({}, 2))
        return scene

    def test_closing_a_task_leaves_another_plans_row_in_its_words_open(self):
        scene = self.opened(TASK)
        root = scene.framed()
        (mine,) = {claims.plan_of(claim) for claim in root["claims"] if claim["words"] == TASK}
        self.assertEqual(ledger.named_plans(root, TASK), {mine})  # a reason in its words is about the task
        approve(scene, lay([], [], reason={"words": "It is no longer wanted.", "about": TASK}))
        root = scene.framed()
        self.assertEqual({claim["words"]: claim["state"] for claim in root["claims"]}[TASK], "rest")
        (row,) = ledger.holders(root, TASK)
        self.assertNotIn(claims.part_tick("", row, TASK), approval.read(scene.where).ticks)

    def test_a_close_in_words_of_rows_in_two_plans_is_refused_with_the_field_named(self):
        scene = self.opened(ROW)
        said = scene.propose(lay([], [], reason={"words": "It is no longer wanted.", "about": ROW}))
        self.assertIsNone(said["id"], said)
        self.assertEqual(said["faults"], [words.unformed(claims.Unformed("reason.about", "unique", ROW))])

    def test_a_task_or_a_step_in_words_another_plan_holds_is_still_refused(self):
        scene = self.opened()
        for name, draft in {
            "its task": plan(seen_row("A tag is a word."), task=TASK, order=[("Tags are kept.", ["R1"])]),
            "its step": plan(seen_row("A tag is a word."), task="Notes have tags.", order=[(STEP, ["R1"])]),
        }.items():
            with self.subTest(name):
                self.assertIsNone(scene.propose(draft, current=True)["id"])


if __name__ == "__main__":
    unittest.main()
