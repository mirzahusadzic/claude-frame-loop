"""A plan proposed again takes the place only of what lies under the task its reason is about: an id the frame gives
to other words elsewhere goes back at propose, named, and no approval touches another plan's tasks. The picker never
offers a plan the writer would refuse: propose tries it against the frame first, and an approval the frame moved
under asks for the plan again, never for a file of the tool's to be mended."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import shlex
import unittest

from scene import Scene, by_command, declared, entry, lay, on_item
from test_pieces import ROOT, P

from frameloop import claims, words

TASK = "Notes keep the order they came in."
VIEWED = "Saved notes load in the viewer."
VIEWER = "The viewer shows the saved notes."
STEP = "Notes are saved in the order they came."
YEAR = "The clock has a flag that prints the year."
WEEK = "The clock prints the week number of today."
YEARS = "The clock can be asked for the year alone."
WEEKS = "The clock prints the week number when asked."


def frame(scene) -> dict:
    return json.loads((scene.project / ROOT).read_text("utf-8"))


def tasks(scene) -> list:
    """The person's tasks in the frame, by their words: the rows above the pieces."""
    return sorted(each["words"] for each in frame(scene)["claims"] if each["owner"] == "parts")


class RelaidTests(unittest.TestCase):
    def setUp(self):
        self.scene = Scene(self)
        self.ok = shlex.quote(str(self.scene.outside / "pass"))
        (self.scene.outside / "pass").write_text("yes\n", "utf-8")

    def command(self, ident, said, rests, run="Run them."):
        return entry(ident, said, by_command(run, f"test -f {self.ok}"), [on_item(each) for each in rests])

    def approved(self, draft) -> None:
        said = self.scene.propose(draft)
        self.assertIsNotNone(said["id"], said)
        items = json.loads((self.scene.where / "proposals" / f"{said['id']}.json").read_text("utf-8"))["items"]
        code, answer = self.scene.approving(said["id"], "--ticked", ",".join(map(str, range(len(items)))))
        self.assertEqual(code, 0, answer)

    def test_a_plan_proposed_again_never_takes_ids_another_plan_holds(self):
        scene = self.scene
        year = [
            declared("UP1", YEAR),
            self.command("IM1", "With the year flag, the clock prints the local year.", ["UP1"]),
            self.command("IM2", "With the year flag and utc, the clock prints the utc year.", ["UP1"]),
        ]
        self.approved(lay(year, [(YEARS, ["IM1", "IM2"])]))
        week = [
            declared("WK1", WEEK),
            self.command("WK-IM1", "With the week flag, the clock prints the week.", ["WK1"]),
        ]
        self.approved(lay(week, [(WEEKS, ["WK-IM1"])]))
        before = (scene.project / ROOT).read_bytes()
        again = [  # the week plan again, under the first ids a fresh session gives: the year plan's
            declared("UP1", WEEK),
            self.command("IM1", "With the week flag, the clock prints the week.", ["UP1"], "Run it now."),
            self.command("IM2", "Without the week flag, the clock prints as before.", ["UP1"]),
        ]
        said = scene.propose(lay(again, [(WEEKS, ["IM1", "IM2"])], reason={"words": "Checked anew.", "about": WEEK}))
        self.assertIsNone(said["id"])
        self.assertEqual(
            said["faults"],
            [
                words.ledger_id_taken("UP1", YEAR),
                words.ledger_id_taken("IM1", "With the year flag, the clock prints the local year."),
                words.ledger_id_taken("IM2", "With the year flag and utc, the clock prints the utc year."),
            ],
        )
        self.assertEqual((scene.project / ROOT).read_bytes(), before)  # the year plan untouched
        self.assertEqual(tasks(scene), sorted([YEAR, WEEK]))

    def test_rows_of_one_task_reworded_in_place_go_through_and_one_from_another_task_goes_back(self):
        scene = self.scene
        first = [
            declared("UP1", TASK),
            entry("S1", "The list shows notes in order.", rests=[on_item("UP1")]),
            entry("S2", "A new note appears last in the list.", rests=[on_item("UP1")]),
            self.command("C", "The list tests pass.", ["UP1"]),
            declared("UP9", VIEWED),
            self.command("E", "The viewer tests pass.", ["UP9"]),
        ]
        self.approved(lay(first, [(P, ["S1", "S2", "C"]), (VIEWER, ["E"])]))
        why = {"words": "The list's rows said too little.", "about": "The list shows notes in order."}
        again = [  # two rows of the one task, each reworded under its own id, the reason about one of them
            declared("UP1", TASK),
            entry("S1", "The list shows notes in the order they came.", rests=[on_item("UP1")]),
            entry("S2", "A new note appears at the end of the list.", rests=[on_item("UP1")]),
            self.command("C", "The list tests pass.", ["UP1"]),
        ]
        stray = self.command("E", "The export tests pass.", ["UP1"])  # an id from under the other task
        said = scene.propose(lay([*again, stray], [(P, ["S1", "S2", "C", "E"])], reason=why))
        self.assertEqual(said["faults"], [words.ledger_id_taken("E", "The viewer tests pass.")])  # that id alone
        said = scene.propose(lay(again, [(P, ["S1", "S2", "C"])], reason=why))
        self.assertEqual(said["faults"], [])
        code, answer = scene.approving(said["id"], "--ticked", "0,1")
        self.assertEqual(code, 0, answer)
        self.assertEqual(tasks(scene), sorted([TASK, VIEWED]))  # no task outside it gone or come
        piece = next(each for each in frame(scene)["claims"] if each["words"] == P)
        self.assertEqual(
            [part["words"] for part in piece["ledger"]["parts"]],
            ["The list shows notes in the order they came.", "A new note appears at the end of the list."],
        )
        self.assertIn("The viewer tests pass.", [each["words"] for each in frame(scene)["holds"]])

    def test_a_row_resting_on_tasks_of_two_plans_rewords_both_in_place_and_removes_none(self):
        scene = self.scene
        self.approved(lay([declared("UP1", TASK), self.command("C", "The list tests pass.", ["UP1"])], [(P, ["C"])]))
        shown = "The viewer shows the notes in the order they came."
        second = [  # a later plan: the first plan's task declared again under its id, and a row resting on both
            declared("UP1", TASK),
            declared("UP2", VIEWED),
            entry("V", shown, rests=[on_item("UP2"), on_item("UP1")]),
        ]
        self.approved(lay(second, [(VIEWER, ["V"])]))
        before = tasks(scene)
        again = [  # the reason about that row: both tasks it rests on reworded in place, under their own ids
            declared("UP1", "Notes keep the order they were saved in."),
            declared("UP2", "Saved notes open in the viewer."),
            entry("V", shown, rests=[on_item("UP2"), on_item("UP1")]),
        ]
        said = scene.propose(lay(again, [(VIEWER, ["V"])], reason={"words": "Said too loosely.", "about": shown}))
        self.assertEqual(said["faults"], [])
        code, answer = scene.approving(said["id"], "--ticked", "0,1,2")
        self.assertEqual(code, 0, answer)
        self.assertEqual(len(tasks(scene)), len(before))  # in place: nothing removed
        self.assertEqual(
            tasks(scene), sorted(["Notes keep the order they were saved in.", "Saved notes open in the viewer."])
        )
        self.assertIn(
            "The list tests pass.", [each["words"] for each in frame(scene)["holds"]]
        )  # the first plan's check
        self.assertEqual(claims.load(scene.project).faults, {})

    def test_a_contract_left_out_of_a_plan_proposed_again_is_asked_back_and_laid_out_on_its_new_rows(self):
        scene = self.scene
        contract = {"how": "contract", "words": "Run it.", "command": f"test -f {self.ok}", "provider": P}
        pact = entry("K", "The viewer reads the list's format.", {**contract, "dependents": [VIEWER]}, [on_item("UP2")])
        first = [
            declared("UP1", TASK),
            declared("UP2", VIEWED),
            self.command("C", "The list tests pass.", ["UP1"]),
            self.command("D", "The viewer tests pass.", ["UP2"], "Run those."),
            pact,
        ]
        self.approved(lay(first, [(P, ["C"]), (VIEWER, ["D"])]))
        again = [  # the same plan under new ids, the contract left out
            declared("UP3", TASK),
            declared("UP4", VIEWED),
            self.command("C2", "The list tests pass.", ["UP3"]),
            self.command("D2", "The viewer tests pass.", ["UP4"], "Run them all."),
        ]
        why = {"words": "The viewer had no check of its own, so it could not pass.", "about": VIEWED}
        said = scene.propose(lay(again, [(P, ["C2"]), (VIEWER, ["D2"])], reason=why))
        self.assertIsNone(said["id"])  # sent back at propose, never refused at the person's approval
        self.assertEqual(
            said["faults"], [words.ledger_left_out(words.LEDGER_REF_NONE.format(words=pact["words"], id="UP2"))]
        )
        laid = {**pact, "id": "K2", "rests": [on_item("UP4")]}  # laid out again on its new rows
        said = scene.propose(lay([*again, laid], [(P, ["C2"]), (VIEWER, ["D2"])], reason=why))
        self.assertEqual(said["faults"], [])
        code, answer = scene.approving(said["id"], "--ticked", "0,1,2,3")
        self.assertEqual(code, 0, answer)
        held = [each for each in frame(scene)["holds"] if "contract" in each]
        self.assertEqual([each["ledger"]["rests"] for each in held], [[on_item("UP4")]])  # one, on its new rows
        self.assertEqual(claims.load(scene.project).faults, {})

    def test_a_row_laid_out_again_under_a_new_id_goes_back_where_another_rests_on_the_old_one(self):
        scene = self.scene
        first = [
            declared("UP1", TASK),
            declared("UP2", VIEWED),
            self.command("C", "The list tests pass.", ["UP1"]),
            self.command("D", "The viewer tests pass.", ["UP2", "UP1"], "Run those."),
        ]
        self.approved(lay(first, [(P, ["C"]), (VIEWER, ["D"])]))
        again = [declared("UP3", TASK), self.command("C2", "The list tests pass.", ["UP3"], "Run them now.")]
        said = scene.propose(lay(again, [(P, ["C2"])], reason={"words": "Checked anew.", "about": TASK}))
        self.assertIsNone(said["id"])  # the viewer's check rests on UP1: keep the task's id, and it stands
        got = words.LEDGER_REF_NONE.format(words=VIEWER, id="UP1")  # the viewer's piece rests on it first
        self.assertEqual(said["faults"], [words.ledger_left_out(got)])

    def test_a_step_a_plan_proposed_again_no_longer_lays_out_stays_in_the_frame(self):
        scene = self.scene  # a known limit of this release: nothing of a plan before leaves but what is laid out again
        first = [
            declared("UP1", TASK),
            self.command("C", "The list tests pass.", ["UP1"]),
            self.command("F", "The saved file tests pass.", ["UP1"], "Run those."),
        ]
        self.approved(lay(first, [(P, ["C"]), (STEP, ["F"])]))
        again = [declared("UP1", TASK), self.command("C", "The list tests pass.", ["UP1"])]
        self.approved(lay(again, [(P, ["C"])], reason={"words": "The second step was not needed.", "about": TASK}))
        self.assertIn(STEP, [each["words"] for each in frame(scene)["claims"]])
        why = {"words": "The task is done as the person sees it.", "about": TASK}  # the person's way out: close it
        self.approved(lay(first, [(P, ["C"]), (STEP, ["F"])], reason=why))  # laid out as it stands, the step with it
        self.assertEqual(scene.standing("", TASK).tension, "rest")  # closed by them

    def test_an_approval_the_frame_moved_under_is_refused_with_the_plan_to_ask_again(self):
        scene = self.scene
        later = [declared("UP7", TASK), self.command("E", "The export tests pass.", ["UP7"], "Run the export's.")]
        waiting = scene.propose(lay(later, [("Notes can be exported.", ["E"])]))  # sound as the frame stood
        self.assertEqual(waiting["faults"], [])
        self.approved(lay([declared("UP1", TASK), self.command("C", "The list tests pass.", ["UP1"])], [(P, ["C"])]))
        code, answer = scene.approving(waiting["id"], "--ticked", "0,1")
        self.assertEqual(code, 1)
        why = words.LEDGER_REF_NONE.format(words=P, id="UP1")
        self.assertEqual(answer["said"], words.plan_left_out(ROOT, why))
        self.assertTrue(answer["said"].endswith(words.ASK_PLAN_AGAIN))
        self.assertNotIn(words.MEND_FILE, answer["said"])  # never a file of the tool's own to mend

    def test_a_plan_the_writer_would_refuse_is_sent_back_at_propose_with_why(self):
        scene = self.scene
        self.approved(lay([declared("UP1", TASK), self.command("C", "The list tests pass.", ["UP1"])], [(P, ["C"])]))
        fresh = [  # a new plan, with no reason, that lays the task out under a new id: the old command rested on it
            declared("UP7", TASK),
            self.command("E", "The export tests pass.", ["UP7"], "Run the export's."),
        ]
        said = scene.propose(lay(fresh, [("Notes can be exported.", ["E"])]))
        self.assertIsNone(said["id"])
        got = words.LEDGER_REF_NONE.format(words=P, id="UP1")  # the piece it was built for, first
        self.assertEqual(said["faults"], [words.ledger_left_out(got)])
        self.assertNotIn(words.MEND_FILE, " ".join(said["faults"]) + said["said"])  # never a file of the tool's to mend


if __name__ == "__main__":
    unittest.main()
