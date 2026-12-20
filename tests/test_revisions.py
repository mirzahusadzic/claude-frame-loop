"""A plan laid out again is kept where the session meant something plain by it: a reason about two rows of one plan
names both, and a row of its own plan may take new words or a new check, the picker asking it again. An id that
falls under a task the revision leaves as it is takes a new name, free across every plan, so that task keeps what it
had; a step that serves such a task stays whole. `show` gives the picker the checks the plan held before, and what
the revision adds, revises and carries."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import shlex
import unittest

from scene import Scene, by_command, declared, entry, lay, on_item
from test_pieces import ROOT, P

from frameloop import machine

TASK = "Notes keep the order they came in."
VIEWED = "Saved notes load in the viewer."
VIEWER = "The viewer shows the saved notes."
ORDER = "The list shows notes in order."
LAST = "A new note appears last in the list."
SEEN_FIRST = "No list existed before this work."
SORTED = "Notes are sorted by when they were written."
SORTED_ASK = {"how": "person", "words": "Should notes sort by when they were written?"}
KEPT_ORDER = "Notes keep their order across restarts."
KEPT_ASK = {"how": "person", "words": "Should notes keep their order across restarts?"}
PINNED = "Pinned notes stay above the rest."
PINNED_ASK = {"how": "person", "words": "Should pinned notes stay above the rest?"}
VIEWS = "The viewer lists each saved note."
SHARED = "A note opened in the viewer keeps its place in the list."
SHARED_AGAIN = "An opened note keeps its place in the list."
EXPORT = "Notes can be exported to a file."
EXPORTS = "Notes export to a file."


def found(ident, said):
    """An item found in the project, which nothing reads."""
    return entry(ident, said, None, role="evidence", provenance="source_supported", status="observed", layer="evidence")


def frame(scene) -> dict:
    return json.loads((scene.project / ROOT).read_text("utf-8"))


class RevisionTests(unittest.TestCase):
    def setUp(self):
        self.scene = Scene(self)
        (self.scene.outside / "pass").write_text("yes\n", "utf-8")
        self.ok = f"test -f {shlex.quote(str(self.scene.outside / 'pass'))}"

    def kept(self, said) -> dict:
        self.assertEqual(said["faults"], [], said)
        return json.loads((self.scene.where / machine.PROPOSALS / f"{said['id']}.json").read_text("utf-8"))

    def approved(self, draft) -> dict:
        held = self.kept(self.scene.propose(draft))
        self.approve(held)
        return held

    def approve(self, held) -> None:
        ticked = ",".join(map(str, range(len(held["items"]))))
        code, answer = self.scene.approving(held["id"], "--ticked", ticked)
        self.assertEqual(code, 0, answer)

    def shown(self, held) -> dict:
        code, shown = self.scene.by_hand("show", held["id"])
        self.assertEqual(code, 0, shown)
        return shown

    def first(self) -> dict:
        items = [
            declared("UP1", TASK),
            entry("S1", ORDER, rests=[on_item("UP1")]),
            entry("S2", LAST, rests=[on_item("UP1")]),
            entry("C", "The list tests pass.", by_command("Run them.", self.ok), [on_item("UP1")]),
            found("F2", SEEN_FIRST),
            declared("UP9", VIEWED),
            entry("E", "The viewer tests pass.", by_command("Run them.", self.ok), [on_item("UP9")]),
        ]
        return self.approved(lay(items, [(P, ["S1", "S2", "C"]), (VIEWER, ["E"])]))

    def test_a_reason_about_two_rows_of_one_plan_is_kept(self):
        self.first()
        reason = {"words": "Both rows said too little.", "about": [ORDER, LAST]}
        again = [
            declared("UP1", TASK),
            entry("S1", "The list shows notes in the order they came.", rests=[on_item("UP1")]),
            entry("S2", "A new note appears at the end of the list.", rests=[on_item("UP1")]),
            entry("C", "The list tests pass.", by_command("Run them.", self.ok), [on_item("UP1")]),
        ]
        held = self.approved(lay(again, [(P, ["S1", "S2", "C"])], reason=reason))
        self.assertEqual(held["reason"]["about"], [ORDER, LAST])  # both rows named, in the plan they came from
        piece = next(each for each in frame(self.scene)["claims"] if each["words"] == P)
        self.assertEqual(
            [part["words"] for part in piece["ledger"]["parts"]],
            ["The list shows notes in the order they came.", "A new note appears at the end of the list."],
        )
        self.assertIn(VIEWED, [each["words"] for each in frame(self.scene)["claims"]])  # the other task as it was

    def test_a_held_id_of_its_own_plan_may_change(self):
        self.first()
        reason = {"words": "The order row said too little.", "about": ORDER}
        again = [
            declared("UP1", TASK),
            entry("S1", "The list shows notes in the order they came.", rests=[on_item("UP1")]),
            entry("S2", LAST, by_command("Run them.", self.ok), [on_item("UP1")]),  # its check, a command now
            entry("C", "The list tests pass.", by_command("Run them.", self.ok), [on_item("UP1")]),
            found("F2", "No list existed before the work began."),  # an item found, in new words
            entry("E", "The export tests pass.", by_command("Run them.", self.ok), [on_item("UP1")]),  # the viewer's id
        ]
        draft = lay(again, [(P, ["S1", "S2", "C", "E"])], reason=reason)
        held = self.kept(self.scene.propose(draft))
        ids = {item["words"]: item["id"] for item in held["ledger"]["items"]}
        self.assertEqual(ids[LAST], "S2")  # changed in place under the task it lays out again
        self.assertEqual(ids["No list existed before the work began."], "F2")
        self.assertEqual(ids["The export tests pass."], "E.2")  # the viewer's task keeps its own E
        ticked = ",".join(map(str, range(len(held["items"]))))
        code, answer = self.scene.approving(held["id"], "--ticked", ticked)
        self.assertEqual(code, 0, answer)
        holds = [each["words"] for each in frame(self.scene)["holds"]]
        self.assertIn(LAST, holds)  # a command now
        self.assertIn("The viewer tests pass.", holds)  # the task left as it was keeps its check
        self.assertIn("The export tests pass.", holds)
        self.assertIn("No list existed before the work began.", [each["words"] for each in frame(self.scene)["found"]])

    def test_a_reason_naming_several_rows_asks_each_again(self):
        items = [
            declared("UP1", TASK),
            entry("Q1", SORTED, SORTED_ASK, [on_item("UP1")], "interpretation", layer="user_posture"),
            entry("Q2", KEPT_ORDER, KEPT_ASK, [on_item("UP1")], "interpretation", layer="user_posture"),
            entry("Q3", PINNED, PINNED_ASK, [on_item("UP1")], "interpretation", layer="user_posture"),
            entry("C", "The list tests pass.", by_command("Run them.", self.ok), [on_item("UP1")]),
        ]
        self.approved(lay(items, [(P, ["Q1", "Q2", "Q3", "C"])]))
        reason = {"words": "Both choices were read too narrowly.", "about": [SORTED, KEPT_ORDER]}
        again = [*items[:4], entry("C", "The list tests pass.", by_command("Run each.", self.ok), [on_item("UP1")])]
        held = self.kept(self.scene.propose(lay(again, [(P, ["Q1", "Q2", "Q3", "C"])], reason=reason)))
        answered = [said for said, _ in self.shown(held)["settled"]]
        self.assertIn(PINNED, answered)  # a question the reason does not name stands answered
        self.assertNotIn(SORTED, answered)  # each the list names is asked again
        self.assertNotIn(KEPT_ORDER, answered)

    def relaid(self, more=()) -> dict:
        """The first plan laid out again about its order row: that row reworded, the list's command run another way,
        a new command beside it, and `more`."""
        other = f"test -d {shlex.quote(str(self.scene.outside))}"
        reason = {"words": "The list tests ran the wrong check.", "about": ORDER}
        again = [
            declared("UP1", TASK),
            entry("S1", "The list shows notes in the order they came.", rests=[on_item("UP1")]),
            entry("S2", LAST, rests=[on_item("UP1")]),
            entry("C", "The list tests pass.", by_command("Run them.", other), [on_item("UP1")]),
            entry("D", "The order tests pass.", by_command("Run them.", self.ok), [on_item("UP1")]),
            *more,
        ]
        carried = [item["id"] for item in again if item.get("provenance") != "declared"]
        return self.kept(self.scene.propose(lay(again, [(P, carried)], reason=reason)))

    def test_show_names_each_revised_check(self):
        fresh = self.first()
        self.assertIsNone(self.shown(fresh)["revision"])  # a new plan replaces nothing
        held = self.relaid()
        before = {each["words"]: each for each in self.shown(held)["revision"]["before"]}
        now = {each["words"]: each for each in held["holds"]}
        self.assertEqual(before["The list tests pass."]["command"], self.ok)  # the check it replaces
        self.assertNotEqual(now["The list tests pass."]["command"], self.ok)  # beside the new one
        self.assertNotIn("The order tests pass.", before)  # a new check replaces none
        self.assertEqual(before["The viewer tests pass."]["command"], self.ok)  # a check of a task left as it was

    def test_show_counts_what_a_revision_adds_revises_and_carries(self):
        self.first()
        pinned = [declared("UP2", PINNED), entry("PIN", "A pinned note shows first.", rests=[on_item("UP2")])]
        counts = self.shown(self.relaid(pinned))["revision"]["counts"]
        # the pinned task is new, the list's reworded, the viewer's as it was; the order tests are a new command, the
        # list's run another way, the viewer's as they were
        self.assertEqual(counts, {"new": [1, 1], "revised": [1, 1], "carried": [1, 1]})

    def viewer(self) -> None:
        """A first plan whose viewer step serves the viewer's task alone, with two parts and a command."""
        items = [
            declared("UP1", TASK),
            entry("S1", ORDER, rests=[on_item("UP1")]),
            entry("S2", LAST, rests=[on_item("UP1")]),
            entry("C", "The list tests pass.", by_command("Run them.", self.ok), [on_item("UP1")]),
            declared("UP9", VIEWED),
            entry("V", VIEWS, rests=[on_item("UP9")]),
            entry("X", SHARED, rests=[on_item("UP9")]),
            entry("E", "The viewer tests pass.", by_command("Run them.", self.ok), [on_item("UP9")]),
        ]
        self.approved(lay(items, [(P, ["S1", "S2", "C"]), (VIEWER, ["V", "X", "E"])]))

    def test_a_revision_keeps_the_work_of_tasks_it_leaves(self):
        self.viewer()
        reason = {"words": "The order row said too little.", "about": ORDER}
        again = [
            declared("UP1", TASK),
            entry("S1", "The list shows notes in the order they came.", rests=[on_item("UP1")]),
            entry("S2", LAST, rests=[on_item("UP1")]),
            entry("X", SHARED, rests=[on_item("UP1")]),  # a part of the viewer's step, carried under this task now
            entry("C", "The list tests pass.", by_command("Run them.", self.ok), [on_item("UP1")]),
        ]
        held = self.kept(self.scene.propose(lay(again, [(P, ["S1", "S2", "X", "C"])], reason=reason)))
        self.approve(held)
        after = frame(self.scene)
        parts = {each["words"]: [part["words"] for part in each["ledger"].get("parts", [])] for each in after["claims"]}
        self.assertEqual(parts[VIEWER], [VIEWS])  # the viewer's step keeps every other row, as the person approved it
        self.assertIn("The viewer tests pass.", [each["words"] for each in after["holds"]])  # and its command

    def test_a_reused_id_takes_a_fresh_one_and_keeps_the_work(self):
        self.first()
        other = [
            declared("UP5", EXPORT),
            entry("E.2", "The export tests pass.", by_command("Run them.", self.ok), [on_item("UP5")]),
        ]
        self.approved(lay(other, [(EXPORTS, ["E.2"])], title="Export"))  # a second plan, which holds E.2
        reason = {"words": "The order row said too little.", "about": ORDER}
        again = [
            declared("UP1", TASK),
            entry("S1", "The list shows notes in the order they came.", rests=[on_item("UP1")]),
            entry("S2", LAST, rests=[on_item("UP1")]),
            entry("C", "The list tests pass.", by_command("Run them.", self.ok), [on_item("UP1")]),
            entry("E", "The sort tests pass.", by_command("Run them.", self.ok), [on_item("UP1")]),  # the viewer's id
        ]
        held = self.kept(self.scene.propose(lay(again, [(P, ["S1", "S2", "C", "E"])], reason=reason)))
        ids = {item["words"]: item["id"] for item in held["ledger"]["items"]}
        self.assertEqual(ids["The sort tests pass."], "E.3")  # E.2 is the export plan's
        self.approve(held)
        holds = {each["words"]: each["ledger"]["id"] for each in frame(self.scene)["holds"]}
        self.assertEqual(holds["The viewer tests pass."], "E")  # the viewer's task keeps its check
        self.assertEqual(holds["The export tests pass."], "E.2")
        self.assertEqual(holds["The sort tests pass."], "E.3")

    def test_an_id_another_plan_holds_takes_one_free_in_every_plan(self):
        mine = [
            declared("UP1", TASK),
            entry("S1", ORDER, rests=[on_item("UP1")]),
            entry("S2", LAST, rests=[on_item("UP1")]),
            entry("K.2", "The list tests pass.", by_command("Run them.", self.ok), [on_item("UP1")]),
        ]
        self.approved(lay(mine, [(P, ["S1", "S2", "K.2"])]))
        other = [
            declared("UP5", EXPORT),
            entry("K", "The export tests pass.", by_command("Run them.", self.ok), [on_item("UP5")]),
        ]
        self.approved(lay(other, [(EXPORTS, ["K"])], title="Export"))  # a second plan, which holds K
        reason = {"words": "The order row said too little.", "about": ORDER}
        again = [
            declared("UP1", TASK),
            entry("S1", "The list shows notes in the order they came.", rests=[on_item("UP1")]),
            entry("S2", LAST, rests=[on_item("UP1")]),
            entry("K", "The sort tests pass.", by_command("Run them.", self.ok), [on_item("UP1")]),  # the export's id
        ]
        held = self.kept(self.scene.propose(lay(again, [(P, ["S1", "S2", "K"])], reason=reason)))
        ids = {item["words"]: item["id"] for item in held["ledger"]["items"]}
        self.assertEqual(ids["The sort tests pass."], "K.3")  # K.2 is this plan's own, never taken in passing
        self.assertEqual(self.shown(held)["leaves"], ["The list tests pass."])  # the check it drops, offered to leave

    def moved(self, ident) -> dict:
        """The viewer's plan laid out again about its order row, with the viewer step's row in SHARED's words carried
        under the list's task as `ident`, approved; the frame it wrote."""
        reason = {"words": "The order row said too little.", "about": ORDER}
        again = [
            declared("UP1", TASK),
            entry("S1", "The list shows notes in the order they came.", rests=[on_item("UP1")]),
            entry("S2", LAST, rests=[on_item("UP1")]),
            entry(ident, SHARED, rests=[on_item("UP1")]),
            entry("C", "The list tests pass.", by_command("Run them.", self.ok), [on_item("UP1")]),
        ]
        self.approved(lay(again, [(P, ["S1", "S2", ident, "C"])], reason=reason))
        return frame(self.scene)

    @staticmethod
    def parts_of(after) -> list:
        """Every row of every step, as (the step's words, the row's id, its words)."""
        return [
            (each["words"], part["id"], part["words"])
            for each in after["claims"]
            for part in (each.get("ledger") or {}).get("parts") or []
        ]

    def test_a_row_in_kept_words_stands_once_under_the_revision(self):
        self.viewer()
        held = [row for row in self.parts_of(self.moved("X")) if row[2] == SHARED]
        self.assertEqual(held, [(P, "X", SHARED)])  # once, under the list's step, by the id the revision gave it

    def test_a_row_in_kept_words_keeps_the_revisions_id(self):
        self.viewer()
        rows = self.parts_of(self.moved("Y"))
        self.assertEqual([row for row in rows if row[2] == SHARED], [(P, "Y", SHARED)])
        self.assertNotIn("Y.2", [row[1] for row in rows])  # no new name for it
        self.assertNotIn("X", [row[1] for row in rows])  # and the row it took the place of is gone

    def test_an_emptied_step_is_offered_to_leave(self):
        items = [
            declared("UP1", TASK),
            entry("S1", ORDER, rests=[on_item("UP1")]),
            entry("C", "The list tests pass.", by_command("Run them.", self.ok), [on_item("UP1")]),
            declared("UP9", VIEWED),
            entry("X", SHARED, rests=[on_item("UP9")]),  # the viewer step's only row, with no command
        ]
        self.approved(lay(items, [(P, ["S1", "C"]), (VIEWER, ["X"])]))
        reason = {"words": "The order row said too little.", "about": ORDER}
        again = [
            declared("UP1", TASK),
            entry("S1", "The list shows notes in the order they came.", rests=[on_item("UP1")]),
            entry("X", SHARED, rests=[on_item("UP1")]),
            entry("C", "The list tests pass.", by_command("Run them.", self.ok), [on_item("UP1")]),
        ]
        held = self.kept(self.scene.propose(lay(again, [(P, ["S1", "X", "C"])], reason=reason)))
        self.assertIn(VIEWER, self.shown(held)["leaves"])  # the step left with nothing, offered to leave
        self.approve(held)
        self.assertNotIn(VIEWER, [each["words"] for each in frame(self.scene)["claims"]])  # never kept empty


if __name__ == "__main__":
    unittest.main()
