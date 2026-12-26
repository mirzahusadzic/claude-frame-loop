"""A plan stays until each of its steps is settled: one no review could answer for keeps it from leaving until the
person answered, and a plan that waits for their word alone holds up no other. A step that passed stands as it passed
where finished steps wrote over every line of it."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import unittest

from reviewed import FINDS, KEEPS, ONE, PLAN, answers, ends, planned, told, work
from test_plans import approve, command_plan

from frameloop import claims, hooks, machine, settle, watch, words

SILENT = {"structured_output": {}}  # an answer with no yes or no for any row
NO = told(("no", "The order is lost."), ("yes",))
ORDER = {"steps": PLAN[:1], "tasks": (ONE,)}  # a plan of one step


def finished(scene) -> int:
    """How many plans would leave at the next approval."""
    return len(hooks.finished(hooks.see(scene.project)))


def waiting(scene) -> int:
    """How many plans wait for the person's word alone."""
    return len(settle.waiting(hooks.see(scene.project)))


def plans(scene) -> int:
    return len(claims.plans(scene.framed()))


def silent(test, **more):
    """A plan of one step, done, whose review gave no answer: the picker asks about it."""
    scene = planned(test, **{**ORDER, **more})
    answers(scene, SILENT)
    work(scene, KEEPS, "notes = []\n")
    ends(scene)
    return scene


def answer(scene, *yes):
    """The person's OK over what the picker asked by itself, yes to the steps numbered."""
    ident = scene.by_hand("line", scene.session)[1]["asks"]
    code, said = scene.approving(ident, "--ticked", ",".join(map(str, yes)))
    assert code == 0, said


def beside(scene, step="Notes are searched.", ident="S1") -> tuple:
    """A new plan proposed: its id, and the open plans the picker asks about before it adds one more."""
    kept = scene.propose(command_plan(step, step, ident, f"The command of {step}"), current=True)
    return kept["id"], scene.by_hand("show", kept["id"])[1]["beside"]


class StaysTests(unittest.TestCase):
    def test_a_plan_with_a_step_nobody_reviewed_stays_until_the_yes(self):
        scene = silent(self)
        self.assertEqual(finished(scene), 0)
        approve(scene, command_plan("Export", "Notes leave as files.", "B1"))
        self.assertEqual(plans(scene), 2)  # it did not leave
        answer(scene, 0)
        self.assertEqual(finished(scene), 1)
        approve(scene, command_plan("Search", "Notes are searched.", "C1", "The search passes."))
        self.assertEqual(plans(scene), 2)  # now it did

    def test_a_no_keeps_it(self):
        scene = silent(self)
        answer(scene)
        self.assertEqual(finished(scene), 0)
        approve(scene, command_plan("Export", "Notes leave as files.", "B1"))
        self.assertEqual(plans(scene), 2)

    def test_with_the_check_off_it_stays_too(self):
        scene = silent(self)
        machine.set_switch(scene.where, False)
        self.assertEqual(finished(scene), 0)
        machine.set_switch(scene.where, True)
        answer(scene, 0)
        machine.set_switch(scene.where, False)
        self.assertEqual(finished(scene), 1)

    def test_one_an_older_release_left_so_leaves_as_it_did(self):
        scene = silent(self)
        (path,) = (scene.where / machine.REVIEWS).rglob("*.json")
        old = {key: said for key, said in json.loads(path.read_text("utf-8")).items() if key != "cause"}
        name = path.relative_to(scene.where).as_posix()
        watch.kept(scene.where, (name,), lambda: machine.keep_json(path, old))  # as its own hook wrote it
        self.assertEqual(finished(scene), 1)

    def test_a_yes_to_the_steps_a_contract_opened_lets_the_plan_leave(self):
        scene = planned(self, command=None)
        plan = claims.plan_of(scene.framed()["claims"][0])
        seen = hooks.see(scene.project)
        pact = {
            "words": "Both agree.",
            "command": "false",
            "contract": {"provider": KEEPS, "dependents": [FINDS]},
            "plan": plan,
        }
        frame = json.loads(json.dumps(seen.tree.frames[""]))
        frame["holds"].append(pact)
        tree = claims.Tree(frames={"": frame}, faults={})
        lasts = {claims.hold_tick("", pact): {"across": [FINDS], "result": "failed"}}
        for state, count in (("open", 0), ("rest", 1)):
            for row in frame["claims"]:
                row["state"] = state if row["words"] == FINDS else "rest" if row["owner"] == "work" else "open"
            shown = {("", claims.row_id("", row)): seen.shown[next(iter(seen.shown))] for row in frame["claims"]}
            shown = {key: said._replace(tension="rest") for key, said in shown.items()}
            self.assertEqual(len(hooks.finished(seen._replace(tree=tree, lasts=lasts, shown=shown))), count, state)


class CountedTests(unittest.TestCase):
    def test_a_plan_that_waits_for_the_persons_word_is_none_of_the_two_open(self):
        scene = silent(self)
        approve(scene, command_plan("Export", "Notes leave as files.", "B1"))
        ident, asked = beside(scene)
        self.assertEqual(asked, [])
        self.assertEqual(scene.approving(ident, "--ticked", "0")[0], 0)
        self.assertEqual(plans(scene), 3)
        ident, asked = beside(scene, "Notes are printed.", "P1")  # two open beside it, and one more asked for
        self.assertEqual(asked, ["Notes leave as files.", "Notes are searched."])
        code, said = scene.approving(ident, "--ticked", "0")
        self.assertEqual((code, said["said"]), (1, words.frame_full(2)))

    def test_nor_one_they_left_open(self):
        scene = silent(self)
        answer(scene)
        approve(scene, command_plan("Export", "Notes leave as files.", "B1"))
        self.assertEqual(beside(scene)[1], [])

    def test_nor_one_whose_failed_step_was_asked_about(self):
        for command, given in (("false", ()), ("true", (NO,))):
            with self.subTest(command=command):
                scene = planned(self, **ORDER, command=command)
                approve(scene, command_plan("Export", "Notes leave as files.", "B1"))
                answers(scene, *given or ("yes",))
                work(scene, KEEPS, "notes = []\n")
                self.assertEqual(ends(scene)[0]["decision"], "block")  # sent back: the work goes on
                self.assertEqual(waiting(scene), 0)
                ends(scene, stop_hook_active=True)  # nothing was mended: asked now
                self.assertEqual(waiting(scene), 1)
                self.assertEqual(beside(scene)[1], [])

    def test_one_with_a_step_still_to_do_counts(self):
        scene = planned(self)
        answers(scene, SILENT)
        work(scene, KEEPS, "notes = []\n")
        ends(scene)
        approve(scene, command_plan("Export", "Notes leave as files.", "B1"))
        self.assertEqual(beside(scene)[1], [ONE, "Notes leave as files."])


if __name__ == "__main__":
    unittest.main()
