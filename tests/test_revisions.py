"""A plan laid out again is kept where the session meant something plain by it: a reason about two rows of one plan
names both, and a row of its own plan may take new words or a new check, the picker asking it again. An id that
falls under a task the revision leaves as it is takes a new name, so that task keeps what it had."""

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
        ticked = ",".join(map(str, range(len(held["items"]))))
        code, answer = self.scene.approving(held["id"], "--ticked", ticked)
        self.assertEqual(code, 0, answer)
        return held

    def first(self) -> None:
        items = [
            declared("UP1", TASK),
            entry("S1", ORDER, rests=[on_item("UP1")]),
            entry("S2", LAST, rests=[on_item("UP1")]),
            entry("C", "The list tests pass.", by_command("Run them.", self.ok), [on_item("UP1")]),
            found("F2", SEEN_FIRST),
            declared("UP9", VIEWED),
            entry("E", "The viewer tests pass.", by_command("Run them.", self.ok), [on_item("UP9")]),
        ]
        self.approved(lay(items, [(P, ["S1", "S2", "C"]), (VIEWER, ["E"])]))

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
        code, shown = self.scene.by_hand("show", held["id"])
        self.assertEqual(code, 0, shown)
        self.assertNotIn("The list shows notes in the order they came.", json.dumps(shown["settled"]))  # asked again
        ticked = ",".join(map(str, range(len(held["items"]))))
        code, answer = self.scene.approving(held["id"], "--ticked", ticked)
        self.assertEqual(code, 0, answer)
        holds = [each["words"] for each in frame(self.scene)["holds"]]
        self.assertIn(LAST, holds)  # a command now
        self.assertIn("The viewer tests pass.", holds)  # the task left as it was keeps its check
        self.assertIn("The export tests pass.", holds)
        self.assertIn("No list existed before the work began.", [each["words"] for each in frame(self.scene)["found"]])


if __name__ == "__main__":
    unittest.main()
