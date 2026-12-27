"""A plan laid out again replaces only the rows of its own plan: an id the frame gives to other words elsewhere goes
back at propose, named, and no approval touches another plan's rows. Rows, checks and found items it no longer lays out
are kept beside the frame under .frame/retired, and the picker shows each that would leave. The same words laid out
again as another plan go back, since a row's words stand frame-wide. The picker never offers a plan the writer would
refuse: propose tries it against the frame first, and an approval the frame moved under asks for the plan again, never
for a file of the tool's to be mended."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import shlex
import unittest

from scene import Scene, by_command, declared, entry, lay, on_item
from test_pieces import ROOT, P

from frameloop import claims, machine, words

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


def lefted(scene) -> dict:
    """Each file kept beside the frame for a plan that left, by its words: its rows' and its checks'."""
    folder = scene.project / ".frame" / "retired"
    found = {}
    for path in sorted(folder.glob("*.json")):
        held = json.loads(path.read_text("utf-8"))
        found[path.name] = ([each["words"] for each in held["claims"]], [each["words"] for each in held["holds"]])
    return found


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
        self.assertEqual(said["faults"], [], said)  # kept, every id the year plan holds given another
        kept = json.loads((scene.where / machine.PROPOSALS / f"{said['id']}.json").read_text("utf-8"))["ledger"]
        self.assertEqual([item["id"] for item in kept["items"]], ["UP1.2", "IM1.2", "IM2.2"])
        self.assertEqual((scene.project / ROOT).read_bytes(), before)  # the year plan untouched
        self.assertEqual(tasks(scene), sorted([YEAR, WEEK]))

    def test_rows_of_one_task_reworded_in_place_go_through_and_one_from_another_task_takes_a_new_name(self):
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
        self.assertEqual(said["faults"], [])  # kept, that id alone named anew, so the other task keeps its own
        kept = json.loads((scene.where / machine.PROPOSALS / f"{said['id']}.json").read_text("utf-8"))["ledger"]
        self.assertEqual([item["id"] for item in kept["items"]], ["UP1", "S1", "S2", "C", "E.2"])
        said = scene.propose(lay(again, [(P, ["S1", "S2", "C"])], reason=why))
        self.assertEqual(said["faults"], [])
        code, answer = scene.approving(said["id"], "--ticked", "0,1")
        self.assertEqual(code, 0, answer)
        self.assertEqual(tasks(scene), sorted([TASK, VIEWED]))  # a task it does not lay out stays as it is
        piece = next(each for each in frame(scene)["claims"] if each["words"] == P)
        self.assertEqual(
            [part["words"] for part in piece["ledger"]["parts"]],
            ["The list shows notes in the order they came.", "A new note appears at the end of the list."],
        )
        self.assertIn("The list tests pass.", [each["words"] for each in frame(scene)["holds"]])
        self.assertIn("The viewer tests pass.", [each["words"] for each in frame(scene)["holds"]])  # under it, kept
        self.assertEqual(lefted(scene), {})  # nothing under the task laid out again was dropped

    def test_a_row_resting_on_two_tasks_rewords_both_in_place_and_keeps_the_old_words_beside(self):
        scene = self.scene
        self.approved(lay([declared("UP1", TASK), self.command("C", "The list tests pass.", ["UP1"])], [(P, ["C"])]))
        shown = "The viewer shows the notes in the order they came."
        second = [  # the plan again, about its task: a second task and a row resting on both join the same plan
            declared("UP1", TASK),
            declared("UP2", VIEWED),
            self.command("C", "The list tests pass.", ["UP1"]),
            entry("V", shown, rests=[on_item("UP2"), on_item("UP1")]),
        ]
        about = {"words": "The viewer needs its own row.", "about": TASK}
        self.approved(lay(second, [(P, ["C"]), (VIEWER, ["V"])], reason=about))
        before = tasks(scene)
        again = [  # the reason about that row: both tasks it rests on reworded in place, under their own ids
            declared("UP1", "Notes keep the order they were saved in."),
            declared("UP2", "Saved notes open in the viewer."),
            self.command("C", "The list tests pass.", ["UP1"]),
            entry("V", shown, rests=[on_item("UP2"), on_item("UP1")]),
        ]
        why = {"words": "Said too loosely.", "about": shown}
        said = scene.propose(lay(again, [(P, ["C"]), (VIEWER, ["V"])], reason=why))
        self.assertEqual(said["faults"], [])
        code, answer = scene.approving(said["id"], "--ticked", "0,1,2,3")
        self.assertEqual(code, 0, answer)
        self.assertEqual(len(tasks(scene)), len(before))  # in place: nothing removed
        self.assertEqual(
            tasks(scene), sorted(["Notes keep the order they were saved in.", "Saved notes open in the viewer."])
        )
        self.assertIn(
            "The list tests pass.", [each["words"] for each in frame(scene)["holds"]]
        )  # the plan's own check stays
        (gone, _) = next(iter(lefted(scene).values()))
        self.assertEqual(gone, [TASK, VIEWED])  # the words as they stood are kept beside the frame
        self.assertEqual(claims.load(scene.project).faults, {})

    def test_a_contract_left_out_of_a_plan_proposed_again_would_leave_and_is_laid_out_on_its_new_rows(self):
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
        self.assertIsNotNone(said["id"], said)  # kept: what it would leave is shown, not sent back
        self.assertEqual(said["faults"], [])
        code, shown = scene.by_hand("show", said["id"])
        self.assertEqual(code, 0)
        self.assertEqual(shown["leaves"], [pact["words"]])  # the picker names each row that would leave
        laid = {**pact, "id": "K2", "rests": [on_item("UP4")]}  # laid out again on its new rows, one check in new words
        again[3]["words"] = "Every viewer test passes."
        said = scene.propose(lay([*again, laid], [(P, ["C2"]), (VIEWER, ["D2"])], reason=why))
        self.assertEqual(said["faults"], [])
        code, answer = scene.approving(said["id"], "--ticked", "0,1,2,3")
        self.assertEqual(code, 0, answer)
        held = [each for each in frame(scene)["holds"] if "contract" in each]
        self.assertEqual([each["ledger"]["rests"] for each in held], [[on_item("UP4")]])  # one, on its new rows
        self.assertEqual(claims.load(scene.project).faults, {})

    def test_a_contract_leaves_with_a_step_it_joins_though_its_own_task_stays(self):
        """Kept, it would name a step the plan no longer has, and no words of the session's could bring the plan in."""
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
        again = [declared("UP1", TASK), self.command("C", "The list tests pass.", ["UP1"])]  # its task under a new step
        why = {"words": "The step was named for the wrong work.", "about": TASK}
        said = scene.propose(lay(again, [(STEP, ["C"])], reason=why))
        self.assertEqual(said["faults"], [])
        self.assertEqual(scene.by_hand("show", said["id"])[1]["leaves"], [P, pact["words"]])  # the picker asks so
        code, answer = scene.approving(said["id"], "--ticked", "0,1")
        self.assertEqual(code, 0, answer)
        self.assertEqual(claims.load(scene.project).faults, {})
        self.assertEqual(
            sorted(each["words"] for each in frame(scene)["holds"]), sorted(c["words"] for c in first[2:4])
        )
        self.assertEqual(tasks(scene), sorted([TASK, VIEWED]))  # the other task and its step stay as they were
        self.assertIn(pact["words"], next(iter(lefted(scene).values()))[1])  # kept beside the frame

    def test_a_row_laid_out_again_under_a_new_id_leaves_what_rested_on_the_old_one(self):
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
        self.assertIsNotNone(said["id"], said)  # kept: the rows it no longer lays out would leave with it
        self.assertEqual(said["faults"], [])
        code, shown = scene.by_hand("show", said["id"])
        self.assertEqual(code, 0)
        self.assertEqual(shown["leaves"], [VIEWER, "The viewer tests pass."])  # each, in the frame's order
        self.assertNotIn(VIEWED, shown["leaves"])  # a task it does not lay out stays as it is

    def test_a_step_a_plan_proposed_again_no_longer_lays_out_leaves_the_frame(self):
        scene = self.scene
        first = [
            declared("UP1", TASK),
            self.command("C", "The list tests pass.", ["UP1"]),
            self.command("F", "The saved file tests pass.", ["UP1"], "Run those."),
        ]
        self.approved(lay(first, [(P, ["C"]), (STEP, ["F"])]))
        again = [declared("UP1", TASK), self.command("C", "The list tests pass.", ["UP1"])]
        self.approved(lay(again, [(P, ["C"])], reason={"words": "The second step was not needed.", "about": TASK}))
        self.assertNotIn(STEP, [each["words"] for each in frame(scene)["claims"]])
        (gone, checks) = next(iter(lefted(scene).values()))
        self.assertEqual(gone, [STEP])  # kept beside the frame with its check, never read
        self.assertEqual(checks, ["The saved file tests pass."])
        self.assertIn("The list tests pass.", [each["words"] for each in frame(scene)["holds"]])
        self.assertEqual(tasks(scene), [TASK])  # the task itself stays open
        self.assertEqual(scene.standing("", TASK).tension, "open")

    def test_an_approval_the_frame_moved_under_is_refused_with_the_plan_to_ask_again(self):
        scene = self.scene
        later = [declared("UP7", TASK), self.command("E", "The export tests pass.", ["UP7"], "Run the export's.")]
        waiting = scene.propose(lay(later, [("Notes can be exported.", ["E"])]))  # sound as the frame stood
        self.assertEqual(waiting["faults"], [])
        self.approved(lay([declared("UP1", TASK), self.command("C", "The list tests pass.", ["UP1"])], [(P, ["C"])]))
        code, answer = scene.approving(waiting["id"], "--ticked", "0,1")
        self.assertEqual(code, 1)
        why = '`claims[2].words` · words no other claim here has · got "Notes keep the order they came in."'
        self.assertEqual(answer["said"], words.plan_left_out(ROOT, why))
        self.assertTrue(answer["said"].startswith(words.NOT_TAKEN.split("{fault}")[0]), answer["said"])  # no advice
        self.assertNotIn(words.LEFT_OUT_UNTIL.format(reason=""), answer["said"])  # never a file of the tool's own

    def test_a_plan_the_writer_would_refuse_is_sent_back_at_propose_with_why(self):
        scene = self.scene
        self.approved(lay([declared("UP1", TASK), self.command("C", "The list tests pass.", ["UP1"])], [(P, ["C"])]))
        fresh = [  # a new plan, with no reason, that lays the task out again in the same words
            declared("UP7", TASK),
            self.command("E", "The export tests pass.", ["UP7"], "Run the export's."),
        ]
        said = scene.propose(lay(fresh, [("Notes can be exported.", ["E"])]))
        self.assertIsNone(said["id"])
        # by the item the session sent, never by a place in the frame it has not seen
        self.assertEqual(said["faults"], [words.unformed(claims.Unformed("items[UP7].words", "unshared", TASK))])
        self.assertNotIn(words.LEFT_OUT_UNTIL.format(reason=""), " ".join(said["faults"]) + said["said"])  # no file


if __name__ == "__main__":
    unittest.main()
