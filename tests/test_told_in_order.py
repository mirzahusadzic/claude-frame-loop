"""What the checks of one session's turns tell where a turn ended while the one before it was still reviewed: each in
the turns' own order, and nothing lost of one whose process died."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import re
import time
import unittest

from desk import FIRST, FOUND, PASSED, SECOND
from reviewed import FINDS
from test_next_turns_check import LOOSE, Beside
from test_unfinished import rows

from frameloop import machine


class ToldTests(Beside):
    """What the checks tell, each in its turn."""

    def test_three_turns_tell_in_their_order_and_each_goes_on_with_what_the_last_kept(self):
        desk = self.under_review(loose="one.py")
        for turn, name in ((2, "two.py"), (3, "three.py")):
            desk.prompt(FIRST)
            desk.write(FIRST, name, LOOSE)
            self.checks.append(self.check(desk, FIRST))
            self.saved(desk, turn)
        time.sleep(1)
        self.assertEqual(rows(desk, "turn"), [])  # neither has a review of its own to wait for, and neither tells yet
        self.over()
        kept = [row["outside"]["paths"] for row in rows(desk, "turn")]
        self.assertEqual(kept, [["one.py"], ["one.py", "two.py"], ["one.py", "three.py", "two.py"]])
        self.assertEqual([row["ended"] for row in rows(desk, "turn")], [row["commit"] for row in rows(desk, "ended")])
        reports = [report["said"] for report in machine.live(desk.scene.where, FIRST)["reports"]]
        self.assertEqual([re.findall(r"(\d) files?’", said) for said in reports], [["1"], ["2"], ["3"]])

    def test_a_step_another_turn_finished_meanwhile_is_never_told_as_open_again(self):
        for other in (FIRST, SECOND):
            with self.subTest(other):
                desk = self.under_review(sorted({FIRST, other}))
                desk.prompt(other)
                desk.made(other, FINDS, "find.py", FOUND)
                self.checks.append(self.check(desk, other))
                self.saved(desk, 2)
                self.over()
                said = {row["ended"]: row["said"] for row in rows(desk, "turn")}
                self.assertEqual([text for text in said.values() if "open again" in text], [])
                self.assertEqual(desk.stand(), (PASSED, PASSED))

    def test_a_check_that_died_leaves_its_review_to_the_one_that_waited_for_it(self):
        desk = self.under_review()
        desk.prompt(FIRST)
        desk.made(FIRST, FINDS, "find.py", FOUND)
        self.checks.append(self.check(desk, FIRST))
        self.saved(desk, 2)
        self.checks[0].kill()
        self.over()
        self.assertEqual(sorted(desk.sent("kept", "found")), [["found"], ["kept"], ["kept"]])
        self.assertEqual((desk.stand(), len(rows(desk, "turn"))), ((PASSED, PASSED), 1))

    def test_an_off_meanwhile_stops_both_and_leaves_nothing_owed(self):
        for written in (True, False):  # an off that waits for another's call is a mark till then
            with self.subTest(written):
                desk = self.under_review()
                desk.prompt(FIRST)
                desk.made(FIRST, FINDS, "find.py", FOUND)
                self.checks.append(self.check(desk, FIRST))
                self.saved(desk, 2)
                if written:
                    self.assertEqual(desk.scene.by_hand("switch", "off")[0], 0)
                else:
                    machine.mark(desk.scene.where, machine.STOP, FIRST)
                for child in self.checks:
                    child.wait(30)
                self.assertEqual(desk.sent("kept", "found"), [["kept"]])
                self.assertEqual([row.get("owed") for row in rows(desk, "turn")], [None, None])
                self.assertFalse(machine.has_mark(desk.scene.where, machine.STOP, FIRST))


if __name__ == "__main__":
    unittest.main()
