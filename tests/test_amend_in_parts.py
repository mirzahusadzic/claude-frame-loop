"""One check changed in a plan that was laid out again in part: no one proposal holds such a plan whole any more, so
the plan an amend starts from is made of each item as its newest proposal laid it out, and only the check named
changes."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

from scene import Scene, by_command, declared, entry, lay, on_item
from test_amend import amending, approved, kept

from frameloop import claims, machine, words
from frameloop import proposal as writer

LIST, COUNT = "The list shows every note.", "The page counts the notes."
SHOWS, SORTED, NEWER = "The list is drawn from the notes.", "The notes are sorted by name.", "The newest note is first."
COUNTS, FOLLOWS = "The count is drawn on the page.", "The count follows each note added."
LISTS, COUNTING, TESTED = "The list is built", "The count is built", "The tests of the count pass."
OLDEST = "The oldest note is last."  # taken out with the second plan
MADE = "The count's place on the page was chosen."


def in_parts(test) -> Scene:
    """A plan of two tasks approved whole, then the first task alone laid out again, one of its rows another and one
    left out."""
    scene = Scene(test)
    scene.write("README.md", "A list of notes.\n")
    items = [
        declared("T1", LIST),
        declared("T2", COUNT),
        entry("A1", SHOWS, rests=[on_item("T1")]),
        entry("A2", SORTED, rests=[on_item("T1")]),
        entry("A3", OLDEST, rests=[on_item("T1")]),
        entry("B1", COUNTS, rests=[on_item("T2"), on_item("F1")]),
        entry("B2", FOLLOWS, rests=[on_item("T2")]),
        entry("B3", TESTED, by_command("Run them.", "true"), rests=[on_item("T2")]),
        entry("F1", MADE, None, provenance="source_supported", status="observed", role="evidence", layer="evidence"),
    ]
    order = [(LISTS, ["A1", "A2", "A3"]), (COUNTING, ["B3", "B1", "B2"])]
    test.assertEqual(approved(scene, scene.propose(lay(items, order))["id"])[0], 0)
    again(test, scene, NEWER, "Sorting by name was wrong.")
    return scene


def again(test, scene, said: str, why: str) -> None:
    """The first task alone laid out again, its second row now `said`, and approved."""
    items = [declared("T1", LIST), entry("A1", SHOWS, rests=[on_item("T1")]), entry("A2", said, rests=[on_item("T1")])]
    draft = lay(items, [(LISTS, ["A1", "A2"])], reason={"words": why, "about": LIST})
    given = scene.propose(draft)
    test.assertEqual(given["faults"], [])
    test.assertEqual(approved(scene, given["id"])[0], 0)


def standing(scene) -> dict:
    """What the frame holds: each row's words with its parts', each check's with what it runs, and what was found."""
    root = claims.load(scene.project).frames[""]
    rows = {row["words"]: [part["words"] for part in row["ledger"].get("parts") or []] for row in root["claims"]}
    return {
        "rows": rows,
        "checks": {hold["words"]: hold["command"] for hold in root["holds"]},
        "found": [each["words"] for each in root.get(claims.FOUND) or []],
    }


class AmendInPartsTests(unittest.TestCase):
    def test_a_check_of_the_task_left_as_it_was_can_be_changed(self):
        scene = in_parts(self)
        was = standing(scene)
        code, said = amending(scene, said=FOLLOWS, command="test -f README.md")
        self.assertEqual(code, 0, said)
        self.assertEqual(standing(scene), was)  # nothing moves before the person's press
        self.assertEqual(approved(scene, said["id"])[0], 0)
        was["rows"][COUNTING].remove(FOLLOWS)
        was["checks"][FOLLOWS] = "test -f README.md"
        self.assertEqual(standing(scene), was)  # the one check, and nothing else of either task

    def test_a_check_of_the_task_laid_out_again_can_be_changed(self):
        scene = in_parts(self)
        was = standing(scene)
        code, said = amending(scene, said=NEWER, command="true")
        self.assertEqual(code, 0, said)
        self.assertEqual(approved(scene, said["id"])[0], 0)
        was["rows"][LISTS].remove(NEWER)
        was["checks"][NEWER] = "true"
        self.assertEqual(standing(scene), was)

    def test_it_starts_from_the_newest_approval_that_holds_the_check(self):
        scene = in_parts(self)
        again(self, scene, "The note opened last is first.", "The newest is not what was asked.")
        code, said = amending(scene, said=SHOWS, command="true")  # held alike by three proposals
        self.assertEqual(code, 0, said)
        held = kept(scene, said["id"])
        laid = {each["id"]: each["words"] for each in held[writer.LEDGER]["items"]}
        self.assertEqual(laid["A2"], "The note opened last is first.")
        self.assertEqual(laid["B2"], FOLLOWS)
        self.assertEqual(held["reason"]["about"], LISTS)

    def test_one_changed_after_another_keeps_the_first(self):
        scene = in_parts(self)
        for said in (FOLLOWS, NEWER, COUNTS):
            code, answer = amending(scene, said=said, command="true")
            self.assertEqual(code, 0, answer)
            self.assertEqual(approved(scene, answer["id"])[0], 0)
        now = standing(scene)
        self.assertEqual(now["checks"], {TESTED: "true", FOLLOWS: "true", NEWER: "true", COUNTS: "true"})
        self.assertEqual(now["rows"], {LIST: [], COUNT: [], LISTS: [SHOWS], COUNTING: []})
        self.assertEqual(now["found"], [MADE])

    def test_it_stands_under_the_requests_of_every_approval_it_is_made_of(self):
        scene = in_parts(self)
        code, said = amending(scene, said=FOLLOWS)
        self.assertEqual(code, 0, said)
        asked = kept(scene, said["id"])[writer.LEDGER]["asked"]
        self.assertIn(COUNT, asked)
        self.assertIn(LIST, asked)

    def test_a_plan_with_an_item_in_no_proposal_kept_is_refused(self):
        scene = in_parts(self)
        (scene.where / machine.PROPOSALS / "1.json").write_text("{}\n", "utf-8")  # the one that holds the second task
        code, said = amending(scene, said=NEWER)
        self.assertEqual(code, 1, said)
        why = words.AMEND_UNBOUND.format(field="target")
        self.assertEqual(said["faults"], [words.PROPOSAL_FAULT.format(reason=why)])


if __name__ == "__main__":
    unittest.main()
