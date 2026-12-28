"""How a row is worded sends no plan back, nor how long it is: the person sees each row whole in the picker and can say
no to it there, so a path first, two sentences, the tool's own words, a list, an id or a second question all reach them.
What a row of any length does from there on is in tests/test_rows_of_any_length.py."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

from scene import SEEN, Scene, declared, entry, lay, on_item

from frameloop import ledger

TASK = "Notes are listed in the order they came."
STEP = "The list keeps the order notes came in."
ON_TASK = [on_item("T1")]
OWN = "Each part of the list keeps its order."  # a word the tool uses itself, which the request does not hold


def row(said: str) -> dict:
    """A plan of one task and one step whose one row says `said`."""
    return lay([declared("T1", TASK), entry("R1", said, SEEN, ON_TASK)], [(STEP, ["R1"])])


def step(said: str) -> dict:
    """A plan whose step says `said`."""
    return lay([declared("T1", TASK), entry("R1", "The oldest note is first.", SEEN, ON_TASK)], [(said, ["R1"])])


class FreedTests(unittest.TestCase):
    """Each wording that sent a plan back, now kept at its first send in the very words it came in."""

    def kept(self, scene: Scene, draft: dict, said: str) -> None:
        answer = scene.propose(draft)
        self.assertEqual((answer["faults"], answer["id"] is not None), ([], True), said)
        self.assertIn(said, (scene.where / "proposals" / f"{answer['id']}.json").read_text("utf-8"))

    def test_each_wording_reaches_the_picker_as_a_row_and_as_a_step(self):
        scene = Scene(self)
        for name, said in {
            "a file first": "notes.py sorts the list by when notes came.",
            "a folder first": "src/list keeps the order notes came in.",
            "two sentences": "The list is sorted. Old notes come first.",
            "the tool's own word": OWN,
            "another row's id": "The oldest note is first, as T1 asks.",
        }.items():
            with self.subTest(name):
                self.kept(scene, row(said), said)
                self.kept(scene, step(said), said)

    def test_a_question_may_ask_two_things(self):
        scene = Scene(self)
        said = "Is it the time added? Or the title?"
        asks = entry(
            "Q1", "The order is by the time added.", {"how": "person", "words": said}, ON_TASK, role="interpretation"
        )
        self.kept(scene, lay([declared("T1", TASK), asks], [("Notes keep one order.", ["Q1"])]), said)

    def test_a_row_that_looks_like_several_is_not_named_beside_another_fault(self):
        asks = {"how": "person", "words": "I take it as the time added."}
        rows = [declared("T1", TASK), entry("R1", "The order is by the time added.", asks, ON_TASK)]
        said = Scene(self).propose(lay(rows, [("The list, sort and add tests pass; the page is fresh.", ["R1"])]))
        self.assertEqual(len(said["faults"]), 1, said["faults"])
        self.assertIn("items[1].check.words", said["faults"][0])


class KeptTests(unittest.TestCase):
    """What still sends a row back: a question with no question mark."""

    def test_a_question_still_ends_on_its_question_mark(self):
        asks = entry(
            "Q1", "The order is by the time added.", {"how": "person", "words": "I take it as the time added."}, ON_TASK
        )
        draft = lay([declared("T1", TASK), asks], [("Notes keep one order.", ["Q1"])])
        found = ledger.form_faults({key: draft[key] for key in ledger.KEYS}, "ledger")
        self.assertEqual(
            [(each.where, each.expect) for each in found], [("ledger.items[1].check.words", "row-question")]
        )


if __name__ == "__main__":
    unittest.main()
