"""A turn its session never finished: what it did counts for the step it carried, where the session was closed, cleared,
or stopped and then closed, was taken up again, or had another at work beside it."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import tempfile
import unittest
from pathlib import Path

from desk import FIRST, FOUND, HAND, KEPT, PASSED, SECOND, THIRD, WAITS, Desk, carried, closed, stopped, taken_up
from reviewed import FINDS, KEEPS


class EndedTests(unittest.TestCase):
    def test_its_lines_are_the_steps_it_carried_and_what_the_person_changed_since_is_no_steps(self):
        for how in ("closed", "stopped, then closed", "taken up again"):
            with self.subTest(how):
                desk = carried(self)
                (stopped if "stopped" in how else closed)(desk, FIRST)
                desk.scene.write("keep.py", KEPT + HAND)
                desk.scene.write("other.py", HAND)
                if "again" in how:
                    desk.by(FIRST).hook("SessionStart", source="resume")
                elif "then" in how:
                    closed(desk, FIRST, "clear")
                said = taken_up(desk, FIRST if "again" in how else SECOND)
                self.assertIn(WAITS, said)
                self.assertEqual(desk.stand(), (PASSED, "unread"))
                self.assertIn("weren’t linked to a task", said)
                self.assertEqual(desk.sent("kept", "by_hand"), [["kept"]])

    def test_a_step_declared_done_in_it_is_checked_at_the_next_turns_end_and_not_before(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        ran = Path(folder.name) / "ran"
        desk = Desk(self, (FIRST,), command=f"echo ran >> {ran}")
        desk.made(FIRST, KEEPS, "keep.py", KEPT)
        closed(desk, FIRST)
        desk.prompt(SECOND)
        self.assertEqual((ran.exists(), desk.sent("kept"), desk.stand()), (False, [], ("unread", "unread")))
        desk.made(SECOND, FINDS, "find.py", FOUND)
        desk.ends(SECOND)
        self.assertEqual(sorted(desk.sent("kept", "found")), [["found"], ["kept"]])
        self.assertEqual((ran.read_text("utf-8").split(), desk.stand()), (["ran"] * 2, (PASSED, PASSED)))

    def test_one_at_work_beside_it_keeps_its_own(self):
        desk = carried(self, (FIRST, THIRD))
        desk.carry(THIRD, FINDS)
        desk.write(THIRD, "find.py", FOUND)
        closed(desk, FIRST)
        taken_up(desk, SECOND)
        self.assertEqual((desk.sent("kept", "found"), desk.stand()), ([["kept"]], (PASSED, "unread")))
        desk.done(THIRD, FINDS)
        desk.ends(THIRD)
        self.assertEqual((desk.sent("kept", "found")[1:], desk.stand()), ([["found"]], (PASSED, PASSED)))


if __name__ == "__main__":
    unittest.main()
