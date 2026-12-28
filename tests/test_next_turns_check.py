"""A turn that ends while its own session's turn before it is still reviewed: its work is saved as it ended, the next
message waits for no review, and the band goes on showing the review that runs."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

from desk import FIRST, FOUND, HAND, KEPT, PASSED, SECOND, Desk
from reviewed import FINDS, KEEPS
from test_unfinished import checked, rows

from frameloop import machine, now, steps

SOON = 8  # seconds a message may take here: the wait it had was `machine.BEHIND_GRACE`, 20
LOOSE = "a = 1\n"  # a file no step takes
GONE = 2**22 + 1  # a process no system here has


class Beside(unittest.TestCase):
    """A session whose first turn is reviewed by a stand-in that answers only once `self.go` is there."""

    def under_review(self, sessions=(FIRST,), loose=None, **more):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.go = Path(folder.name, "go")
        desk = Desk(self, sessions)
        desk.scene.fakes(claude={"reviews": ["yes"], "wait": str(self.go)})
        desk.made(FIRST, KEEPS, "keep.py", KEPT)
        if loose:
            desk.write(FIRST, loose, LOOSE)
        self.checks = [self.check(desk, FIRST, **more)]
        self.until(desk.scene.calls)
        return desk

    def check(self, desk, session):
        child = checked(desk, session)
        self.addCleanup(child.wait)
        self.addCleanup(child.kill)
        return child

    def until(self, there, seconds=20):
        end = time.monotonic() + seconds
        while not there():
            self.assertLess(time.monotonic(), end, "it never came")
            time.sleep(0.05)

    def saved(self, desk, turns):
        self.until(lambda: len(rows(desk, "ended")) == turns)

    def over(self):
        self.go.touch()
        for child in self.checks:
            child.wait(30)


class SavedTests(Beside):
    """The turn's work, saved as it ended."""

    def test_the_next_message_waits_for_no_review_and_what_is_changed_after_it_is_the_next_turns(self):
        desk = self.under_review()
        desk.prompt(FIRST)
        desk.made(FIRST, FINDS, "find.py", FOUND)
        self.checks.append(self.check(desk, FIRST))
        self.saved(desk, 2)
        sent = time.monotonic()
        desk.prompt(FIRST)
        self.assertLess(time.monotonic() - sent, SOON)
        self.assertIsNone(self.checks[0].poll())
        desk.scene.write("find.py", FOUND + HAND)
        self.over()
        turns = rows(desk, "turn")
        self.assertEqual([desk.scene.snapped("show", f"{row['tree']}:find.py") for row in turns[1:]], [FOUND])
        self.assertNotIn("linked", turns[1]["said"])
        self.assertIn("outside a task", desk.ends(FIRST))
        self.assertEqual((desk.sent("kept", "found", "by_hand"), desk.stand()), ([["kept"], ["found"]], (PASSED,) * 2))

    def test_a_message_sent_at_once_is_not_held_either(self):
        desk = self.under_review()
        desk.prompt(FIRST)
        desk.made(FIRST, FINDS, "find.py", FOUND)
        self.checks.append(self.check(desk, FIRST))
        sent = time.monotonic()
        desk.prompt(FIRST)
        self.assertLess(time.monotonic() - sent, SOON)
        self.over()
        desk.ends(FIRST)  # its command gave way to that message where it had not run yet, and runs now
        self.assertEqual((desk.sent("kept", "found"), desk.stand()), ([["kept"], ["found"]], (PASSED,) * 2))

    def test_the_end_of_a_check_leaves_the_mark_of_the_turn_after_it(self):
        desk = self.under_review()
        machine.mark(desk.scene.where, machine.BEHIND, FIRST)  # the next turn ended, its check not begun
        machine.mark(desk.scene.where, machine.STOP, FIRST)  # and the person's off, asked of that one
        self.over()
        self.assertTrue(machine.has_mark(desk.scene.where, machine.BEHIND, FIRST))
        self.assertTrue(machine.has_mark(desk.scene.where, machine.STOP, FIRST))


class RowTests(unittest.TestCase):
    """Which check the rows say is over, and what the band shows of two at once."""

    def setUp(self):
        lives = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])
        self.addCleanup(lives.wait)
        self.addCleanup(lives.kill)
        self.living, self.lives = lives, lives.pid

    def test_a_check_is_over_by_its_own_row_or_a_later_ones_never_an_earlier_ones(self):
        def began(commit, pid=self.lives, session=FIRST):
            return {"event": "ended", "session": session, "commit": commit, "pid": pid, "owed": [["", commit]]}

        def told(commit):
            return {"event": "turn", "session": FIRST, "ended": commit}

        both = [began("a"), began("b")]
        self.assertTrue(steps.reviewing(both, FIRST, "b"))
        self.assertFalse(steps.reviewing(both, FIRST, "a"))
        self.assertTrue(steps.reviewing([*both, told("a")], FIRST))
        self.assertFalse(steps.reviewing([*both, told("a"), told("b")], FIRST))
        self.assertFalse(steps.reviewing([*both, told("a")], FIRST, "b"))
        self.assertTrue(steps.reviewing([*both, told("a"), began("c")], FIRST, "c"))  # the second has not told
        self.assertFalse(steps.reviewing([*both, told("b"), began("c")], FIRST, "c"))  # what it left was taken
        self.assertFalse(steps.reviewing([began("a", session=SECOND), began("b")], FIRST, "b"))
        self.assertFalse(steps.reviewing([began("a", pid=GONE), began("b")], FIRST, "b"))
        other = {**began("a"), "began": "another moment"}  # its number was given to another process since
        self.assertFalse(steps.reviewing([other, began("b")], FIRST, "b"))
        self.assertEqual(steps.died([other]), [other])
        dead = [began("a", GONE), began("b", GONE)]
        self.assertEqual(steps.cut([*dead, told("a")]), [(FIRST, {("", "b")})])
        self.assertEqual(steps.cut([*dead, told("b")]), [])
        self.assertEqual(steps.cut([*dead, told(True)]), [])  # as an earlier release logs it

    def test_the_line_goes_on_with_the_review_while_the_next_check_runs_its_commands(self):
        desk = Desk(self, (FIRST,))
        where = desk.scene.where
        theirs = {
            "said": "made up",
            "pid": self.lives,
            "until": time.time() + 60,
            "at": time.time(),
            "began": time.time(),
        }
        machine.set_now(where, FIRST, theirs)
        with now.running(where, FIRST, "commands", time.monotonic() + 60) as run:
            run.write(force=True)
            self.assertEqual(machine.live(where, FIRST)["now"], theirs)
        self.assertEqual(machine.live(where, FIRST)["now"], theirs)
        self.living.kill()
        self.living.wait()  # its process is gone
        with now.running(where, FIRST, "commands", time.monotonic() + 60) as run:
            run.write(force=True)
            self.assertEqual(machine.live(where, FIRST)["now"]["said"], "commands")
        self.assertNotIn("now", machine.live(where, FIRST))


if __name__ == "__main__":
    unittest.main()
