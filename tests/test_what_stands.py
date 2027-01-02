"""What of a plan laid out again the plan's own frame holds already, as the picker is told it by `show`: the same words
in the same step for the same tasks and by the same check. By it the picker lets a proposal go once the person turned
down all that is new in it, and never one with a change nobody answered."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import unittest

from scene import Scene, by_command, declared, entry, lay, on_item

from frameloop import machine

OK = "test -d ."
TASK, OTHER = "Notes are listed in order.", "Notes leave as a file."
FIRST, SECOND = "The list is sorted.", "The list is drawn."
ORDER, LAST, KEEPS = "A note stands after the older ones.", "The newest note is marked.", "May each list be kept too?"
CHECKS, HOLDS = "The list tests pass.", "The file holds each note."


class StandsTests(unittest.TestCase):
    def setUp(self):
        self.scene = Scene(self)

    def kept(self, draft) -> dict:
        said = self.scene.propose(draft)
        self.assertEqual(said["faults"], [], said)
        return json.loads((self.scene.where / machine.PROPOSALS / f"{said['id']}.json").read_text("utf-8"))

    def first(self) -> None:
        held = self.kept(self.laid())
        code, answer = self.scene.approving(held["id"], "--ticked", ",".join(map(str, range(len(held["items"])))))
        self.assertEqual(code, 0, answer)

    def laid(self, one=("R1", "C"), two=("R2",), rows=None, reason=None, fresh=()) -> dict:
        """A plan of two tasks and two steps, each row given in `rows` in place of its own."""
        items = {
            "T1": declared("T1", TASK),
            "T2": declared("T2", OTHER),
            "R1": entry("R1", ORDER, rests=[on_item("T1")]),
            "R2": entry("R2", LAST, rests=[on_item("T1")]),
            "R4": entry("R4", HOLDS, rests=[on_item("T2")]),
            "C": entry("C", CHECKS, by_command("Run them.", OK), [on_item("T1")]),
            **{each["id"]: each for each in (*(rows or ()), *fresh)},
        }
        return lay(list(items.values()), [(FIRST, [*one]), (SECOND, [*two, "R4"])], reason=reason)

    def stands(self, **more) -> tuple:
        """What stands of the plan laid out again, and the rows it would leave."""
        held = self.kept(self.laid(reason={"words": "A list is kept too.", "about": TASK}, **more))
        code, shown = self.scene.by_hand("show", held["id"])
        self.assertEqual(code, 0, shown)
        found = shown["revision"]["stands"]
        said = [each["words"] for each in held["items"]]
        parts = [[part["words"] for part in each["ledger"].get("parts") or []] for each in held["items"]]
        return (
            [said[n] for n in found["items"]],
            [(said[n], parts[n][j]) for n, j in found["parts"]],
            [held["holds"][n]["words"] for n in found["holds"]],
            shown["leaves"],
        )

    EXTRA = entry("R3", KEEPS, {"how": "person", "words": KEEPS}, [on_item("T1")])
    PARTS = [(FIRST, ORDER), (SECOND, LAST), (SECOND, HOLDS)]
    ALL = ([TASK, OTHER, FIRST, SECOND], PARTS, [CHECKS], [])

    def test_a_question_alone_beside_the_plan_as_it_stands(self):
        self.first()
        self.assertEqual(self.stands(two=("R2", "R3"), fresh=[self.EXTRA]), self.ALL)

    def test_two_rows_that_changed_steps_are_new_where_they_are_now(self):
        self.first()
        items, parts, holds, leaves = self.stands(one=("R2", "C"), two=("R1", "R3"), fresh=[self.EXTRA])
        self.assertEqual((items, holds, leaves), (self.ALL[0], self.ALL[2], []))  # no row's words are gone
        self.assertEqual(parts, [(SECOND, HOLDS)])

    def test_a_row_for_another_task_is_new(self):
        self.first()
        moved = entry("R2", LAST, rests=[on_item("T2")])
        parts = self.stands(two=("R2", "R3"), rows=[moved], fresh=[self.EXTRA])[1]
        self.assertEqual(parts, [self.ALL[1][0], self.ALL[1][2]])

    def test_a_row_in_other_words_or_by_another_check_is_new(self):
        self.first()
        for other in (
            entry("R2", "The oldest note is marked.", {"how": "seen", "words": LAST}, [on_item("T1")]),
            entry("R2", LAST, {"how": "person", "words": "Is the newest the one to mark?"}, [on_item("T1")]),
        ):
            with self.subTest(row=other["words"]):
                parts = self.stands(two=("R2", "R3"), rows=[other], fresh=[self.EXTRA])[1]
                self.assertEqual(parts, [self.ALL[1][0], self.ALL[1][2]])

    def test_a_command_that_moved_to_another_step_or_task_is_new(self):
        self.first()
        self.assertEqual(self.stands(one=("R1",), two=("R2", "C", "R3"), fresh=[self.EXTRA])[2], [])
        other = entry("C", CHECKS, by_command("Run them.", OK), [on_item("T2")])
        self.assertEqual(self.stands(two=("R2", "R3"), rows=[other], fresh=[self.EXTRA])[2], [])


if __name__ == "__main__":
    unittest.main()
