"""A plan stays until each of its steps is settled: one no review could answer for keeps it from leaving until the
person answered, and a plan that waits for their word alone holds up no other. A step that passed stands as it passed
where finished steps wrote over every line of it."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import unittest

from reviewed import FINDS, HITS, KEEPS, ONE, PLAN, TWO, answers, asked, ends, planned, session_told, states, told, work
from scene import Scene, by_command, declared, entry, lay, on_item
from test_plans import approve, command_plan

from frameloop import claims, hooks, machine, piece, settle, watch, words
from frameloop import work as work_

SILENT = {"structured_output": {}}  # an answer with no yes or no for any row
NO = told(("no", "The order is lost."), ("yes",))
ORDER = {"steps": PLAN[:1], "tasks": (ONE,)}  # a plan of one step


def row_id(row) -> str:
    return claims.row_id("", row)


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


KEPT = "def keep(note):\n    return [note]\n"  # the first step's work
NEW = "def hold(entry):\n    return [entry, 1]\n"  # no line of it left


def reviews(scene, said):
    """How many reviews were asked of a step's own change, by its words."""
    return [json.loads(call["stdin"])["task"] for call in scene.calls()].count(said)


class WrittenOverTests(unittest.TestCase):
    """A step that passed, and a later step that writes over its lines in its own turn."""

    def kept(self, *given, text=KEPT, command="true", **more):
        scene = planned(self, command=command, **more)
        answers(scene, *given, "yes")
        work(scene, KEEPS, text)
        ends(scene)
        return scene

    def over(self, scene, text=NEW, done=True, said=FINDS):
        """The later step writes the first one's file in a turn of its own: the turn's end, and what is shown of it."""
        scene.hook("UserPromptSubmit", prompt="Go on.")
        scene.declare("", said)
        scene.write("keep.py", text)
        if done:
            scene.done(said)
        return ends(scene)

    def test_it_stands_as_it_passed_with_no_review_and_its_command_run_again(self):
        scene = self.kept(command="echo x >> ../ran")
        self.assertEqual(states(scene)[KEEPS], "fulfilled")
        ran, made = (scene.project.parent / "ran").read_text("utf-8").count("x"), len(asked(scene))
        out, said = self.over(scene)
        self.assertNotIn("decision", out)
        self.assertNotIn(words.STATE_OPEN_AGAIN, said)
        self.assertEqual((states(scene)[KEEPS], states(scene)[FINDS]), ("fulfilled", "fulfilled"))
        self.assertEqual(len(asked(scene)), made + 1)  # the later step's own alone
        self.assertEqual((scene.project.parent / "ran").read_text("utf-8").count("x"), ran + 2)
        self.assertNotIn(words.STATE_OPEN_AGAIN, session_told(scene))
        self.assertEqual(finished(scene), 1)

    def test_a_command_of_it_that_fails_now_opens_it(self):
        scene = self.kept(command="grep -q note keep.py")
        self.over(scene)
        self.assertNotEqual(states(scene)[KEEPS], "fulfilled")

    def test_it_waits_for_the_step_that_wrote_over_it_to_be_done(self):
        scene = self.kept()
        self.over(scene, done=False)
        self.assertEqual(states(scene)[KEEPS], "opened")
        scene.hook("UserPromptSubmit", prompt="Go on.")
        scene.done(FINDS)
        ends(scene)
        self.assertEqual((states(scene)[KEEPS], states(scene)[FINDS]), ("fulfilled", "fulfilled"))

    def test_a_line_of_its_own_left_has_it_reviewed_again_but_a_bracket_does_not(self):
        text = "KEPT = [\n    1,\n]\n"
        for new, made in (("HELD = {\n    2,\n]\n", 1), ("KEPT = [\n    2,\n]\n", 2)):
            with self.subTest(new=new):
                scene = self.kept(text=text)
                self.over(scene, new)
                self.assertEqual((states(scene)[KEEPS], reviews(scene, KEEPS)), ("fulfilled", made))

    def test_a_change_no_step_made_opens_it(self):
        def by_hand(scene):  # a line of it changed by the person, and then the rest by the later step
            scene.write("keep.py", KEPT.replace("[note]", "note"))

        for between in (by_hand, None):
            with self.subTest(between=between):
                scene = self.kept()
                if between:
                    between(scene)
                    self.over(scene)
                else:  # all of it in no step's window
                    scene.write("keep.py", NEW)
                    scene.hook("UserPromptSubmit", prompt="Go on.")
                    work(scene, FINDS, "found = []\n")
                    ends(scene)
                self.assertEqual(states(scene)[KEEPS], "opened")

    def test_a_file_it_holds_whole_goes_with_its_lines(self):
        for hand, made in ((False, 1), (True, 2)):  # past another hand's change it is read again as it stands
            with self.subTest(hand=hand):
                scene = planned(self)
                scene.declare("", KEEPS)
                scene.write("keep.bin", "\0one")  # no text: held whole
                work(scene, KEEPS, KEPT)
                ends(scene)
                if hand:
                    scene.write("keep.bin", "\0two")
                scene.hook("UserPromptSubmit", prompt="Go on.")
                scene.declare("", FINDS)
                scene.write("keep.bin", "\0three")
                scene.write("keep.py", NEW)
                scene.done(FINDS)
                ends(scene)
                self.assertEqual((states(scene)[KEEPS], reviews(scene, KEEPS)), ("fulfilled", made))

    def test_a_turn_whose_windows_nobody_kept_says_nothing_of_whose_change_it_was(self):
        scene = self.kept()
        self.over(scene, done=False)
        held = work_.chain(scene.project, scene.where)
        cid = next(row_id(row) for row in scene.framed()["claims"] if row["words"] == KEEPS)
        owners = piece._read(held.snaps[-1])
        owners.walked = held.snaps[-1].tree, owners
        asked = (scene.project, scene.where, held, cid, held.snaps[-1].tree, owners)
        taker = next(row_id(row) for row in scene.framed()["claims"] if row["words"] == FINDS)
        self.assertEqual(piece.written_over(*asked), {taker})
        older = [*held.snaps[:-1], held.snaps[-1]._replace(windows=None)]  # as an earlier release kept a turn
        self.assertIsNone(piece.written_over(*asked[:2], held._replace(snaps=older), *asked[3:]))

    def test_one_that_did_not_pass_does_not_pass_by_it(self):
        for given in ((NO,), (SILENT, SILENT)):  # a no, and no answer the second time it is asked either
            with self.subTest(given=given):
                scene = self.kept(*given)
                answers(scene, "yes", "no")  # nor does the later step's change show it
                self.over(scene)
                self.assertNotEqual(states(scene)[KEEPS], "fulfilled")

    def test_one_with_no_row_a_review_answers_for_never_passed(self):
        step, ran = "Older notes are read too.", by_command("Run them.", "true")
        rows = [
            entry("O1", "A list of an older version reads the same.", None, [on_item("T1")], opening=True),
            entry("C1", "The tests of the older list pass.", ran, [on_item("T1")]),
            entry("R1", HITS, rests=[on_item("T2")]),
        ]
        scene = Scene(self)
        ident = scene.propose(
            lay([declared("T1", ONE), declared("T2", TWO), *rows], [(step, ["O1", "C1"]), (FINDS, ["R1"])])
        )["id"]
        shown = scene.by_hand("show", ident)[1]["proposal"]
        self.assertEqual(scene.approving(ident, "--ticked", ",".join(map(str, range(len(shown["items"])))))[0], 0)
        machine.set_switch(scene.where, True)
        scene.fakes(claude={"reviews": ["yes"]})
        scene.hook("UserPromptSubmit", prompt="Made up.")
        scene.declare("", step)
        scene.write("keep.py", KEPT)
        scene.done(step)
        ends(scene)
        self.assertEqual(states(scene)[step], "unread")
        self.over(scene)
        self.assertEqual(states(scene)[step], "unread")

    def test_one_that_took_lines_out_itself_is_still_its_own(self):
        scene = self.kept(text=KEPT, files={"keep.py": "old = 1\nend = 2\n"})
        self.over(scene)
        self.assertEqual((states(scene)[KEEPS], reviews(scene, KEEPS)), ("fulfilled", 1))  # its lines took their place
        scene = self.kept(text="end = 2\n" + KEPT, files={"keep.py": "old = 1\nend = 2\n"})
        self.over(scene, "end = 2\n" + NEW)
        self.assertEqual(reviews(scene, KEEPS), 2)  # what it took out alone still stands, so it is read again


if __name__ == "__main__":
    unittest.main()
