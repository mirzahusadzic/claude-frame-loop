"""A check that waits while another session's check runs its commands: a message sent meanwhile waits for neither, the
command that runs is left to its end, and what the first check leaves runs once, at the next turn's end."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import shlex
import tempfile
import time
import unittest
from pathlib import Path

from desk import FIRST, FOUND, HAND, KEPT, PASSED, SECOND, THIRD, Desk, closed
from reviewed import FINDS, KEEPS
from test_unfinished import checked, rows

from frameloop import machine

LONG = 40  # seconds a slow command takes: no message may wait for one
MORE = "\n\ndef more():\n    return 2\n"  # what a session goes on to write in the step's file


class QueuedTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.ran, self.fast = Path(folder.name, "ran"), Path(folder.name, "fast")

    def desk(self, *sessions, wrote=""):
        """A desk where SECOND's check runs its command, which goes on until `fast` is there."""
        ran, fast = shlex.quote(str(self.ran)), shlex.quote(str(self.fast))
        wait = f"for i in $(seq {LONG * 10}); do test -f {fast} && break; sleep 0.1; done"
        desk = Desk(self, sessions, command=f"echo began >> {ran}; {wait}; {wrote}echo ended >> {ran}")
        return desk

    def running(self, desk):
        desk.made(SECOND, FINDS, "find.py", FOUND)
        other = self.check(desk, SECOND)
        self.until(lambda: self.told("began") == 1)
        return other

    def check(self, desk, session):
        child = checked(desk, session)
        self.addCleanup(child.kill)
        self.until(lambda: machine.owner(desk.scene.where, machine.BEHIND, session) == child.pid)
        return child

    def queued(self, *sessions, wrote=""):
        """The same, and FIRST's own check, which waits behind it."""
        desk = self.desk(*(sessions or (SECOND, FIRST)), wrote=wrote)
        other = self.running(desk)
        desk.made(FIRST, KEEPS, "keep.py", KEPT)
        own = self.check(desk, FIRST)
        time.sleep(1)
        return desk, other, own

    def until(self, so):
        end = time.monotonic() + LONG / 2
        while not so():
            self.assertLess(time.monotonic(), end, "it never came")
            time.sleep(0.05)

    def told(self, word):
        return self.ran.read_text("utf-8").split().count(word) if self.ran.exists() else 0

    def message(self, desk, session):
        """The session's next message, which waits for no command."""
        sent = time.monotonic()
        desk.prompt(session)
        self.assertLess(time.monotonic() - sent, LONG / 4)

    def goes_on(self, other):
        """The other check's command still runs, the only one that ever began, and is let to its end now."""
        self.assertEqual((other.poll(), self.told("began"), self.told("ended")), (None, 1, 0))
        self.fast.touch()
        self.assertEqual((other.wait(LONG), self.told("ended")), (0, 1))

    def test_a_message_leaves_the_command_that_runs_and_both_steps_pass(self):
        desk, other, own = self.queued(wrote="echo made >> made.txt; ")
        self.message(desk, FIRST)
        self.assertEqual(own.wait(LONG), 0)
        self.goes_on(other)
        self.assertEqual((desk.sent("kept", "found"), desk.stand()), ([["found"]], ("unread", PASSED)))
        told = [row.get("said") or "" for row in rows(desk, "turn")]
        self.assertEqual([said.count("during commands") for said in told], [0, 1])  # by the one whose command wrote it
        said = desk.ends(FIRST)  # its command runs now, and the other's once more, as their plan ended meanwhile
        self.assertEqual((self.told("began"), self.told("ended")), (3, 3))
        self.assertEqual((desk.sent("kept", "found"), desk.stand()), ([["found"], ["kept"]], (PASSED, PASSED)))
        for each in (*told, said):
            for word in ("open again", "failed", "goes on"):
                self.assertNotIn(word, each)

    def test_what_the_session_goes_on_to_write_stays_its_steps(self):
        desk, other, own = self.queued()
        self.message(desk, FIRST)
        self.assertEqual(own.wait(LONG), 0)
        desk.carry(FIRST, KEEPS)
        desk.write(FIRST, "keep.py", KEPT + MORE)
        self.goes_on(other)  # its turn is committed over an edit of a turn that has not ended
        desk.done(FIRST, KEEPS)
        self.assertNotIn("linked", desk.ends(FIRST))
        self.assertEqual(desk.sent("kept", "more", "found"), [["found"], ["kept", "more"]])
        self.assertEqual(desk.stand(), (PASSED, PASSED))

    def test_two_checks_that_wait_each_let_their_own_message_go(self):
        desk, other, own = self.queued(SECOND, FIRST, THIRD)
        desk.write(THIRD, "third.py", HAND)
        third = self.check(desk, THIRD)
        time.sleep(1)
        self.message(desk, THIRD)
        self.assertEqual((third.wait(LONG), own.poll()), (0, None))  # whose session sent nothing, so it waits on
        self.message(desk, FIRST)
        self.assertEqual(own.wait(LONG), 0)
        self.goes_on(other)
        desk.ends(FIRST)
        self.assertEqual(desk.sent("kept", "found", "by_hand"), [["found"], ["kept"]])
        self.assertEqual(desk.stand(), (PASSED, PASSED))

    def test_a_check_that_settles_a_turn_waits_for_no_command_to_do_so(self):
        desk = self.desk(SECOND, FIRST, THIRD)
        desk.carry(THIRD, KEEPS)
        desk.write(THIRD, "keep.py", KEPT)
        other = self.running(desk)
        closed(desk, THIRD)
        own = self.check(desk, FIRST)
        self.until(lambda: [row["session"] for row in rows(desk, "turn")] == [THIRD])
        self.message(desk, FIRST)
        self.assertEqual(own.wait(LONG), 0)
        self.goes_on(other)
        self.assertEqual(desk.stand(), ("unread", PASSED))

    def test_with_no_message_it_waits_and_runs_its_own_after_the_others(self):
        desk, other, own = self.queued()
        self.assertEqual((other.poll(), own.poll(), self.told("began")), (None, None, 1))
        self.fast.touch()
        self.assertEqual((other.wait(LONG), own.wait(LONG)), (0, 0))
        self.assertEqual((self.told("began"), self.told("ended")), (3, 3))  # the first again as the plan ends
        self.assertEqual(desk.stand(), (PASSED, PASSED))


if __name__ == "__main__":
    unittest.main()
