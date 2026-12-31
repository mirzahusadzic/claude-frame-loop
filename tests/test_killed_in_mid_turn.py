"""A session killed in the middle of its turn, with no word of its end: its work counts for the step it carried once its
process is surely gone, and only what stood before its last event does."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import os
import subprocess
import sys
import time
import unittest
from unittest import mock

from desk import FIRST, FOUND, HAND, KEPT, PASSED, SECOND, THIRD, WAITS, Desk, taken_up
from reviewed import FINDS, KEEPS

from frameloop import host, unfinished


@unittest.skipIf(host.WINDOWS, "a process is not looked up on Windows, so none is known as gone there")
class KilledTests(unittest.TestCase):
    def process(self):
        """A process of its own for a session to run in."""
        made = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(120)"])
        self.addCleanup(self.kill, made)
        return made

    def kill(self, process):
        process.kill()
        process.wait()

    def carried(self, named=True):
        """A desk whose first session runs in a process, which the host names or not, with the work of a step made."""
        desk, process = Desk(self, ()), self.process()
        self.prompted(desk, FIRST, process, named)
        desk.carry(FIRST, KEEPS)
        desk.write(FIRST, "keep.py", KEPT)
        return desk, process

    def prompted(self, desk, session, process, named=True):
        given = {unfinished.HOST_PROCESS: str(process.pid)} if named else {}
        with mock.patch.dict(os.environ, given), mock.patch.object(os, "getppid", return_value=process.pid):
            desk.prompt(session)

    def settled(self, desk):
        """The sessions whose turn has an end, once another session's message came."""
        desk.prompt(SECOND)
        lines = (desk.scene.where / "log.jsonl").read_text("utf-8").splitlines()
        return [row["session"] for row in map(json.loads, lines) if row["event"] == "turn"]

    def test_what_it_did_is_the_steps_and_a_file_changed_right_after_is_not(self):
        desk, process = self.carried()
        self.kill(process)
        desk.scene.write("other.py", HAND)
        said = taken_up(desk, SECOND)
        self.assertIn(WAITS, said)
        self.assertIn("weren’t linked to a task", said)
        self.assertEqual(desk.sent("kept", "by_hand"), [["kept"]])

    def test_its_own_file_written_again_after_its_last_event_counts_for_no_step(self):
        for how in ("by the person", "by its own command, still out"):
            with self.subTest(how):
                desk, process = self.carried()
                if "own" in how:
                    desk.begins(FIRST)
                    time.sleep(0.02)  # the disk's own time tells what was written after the event
                    desk.scene.write("keep.py", KEPT + HAND)
                    self.kill(process)
                else:
                    self.kill(process)
                    desk.scene.write("keep.py", KEPT + HAND)
                taken_up(desk, SECOND)
                self.assertEqual((desk.sent("kept", "by_hand"), desk.stand()[0]), ([], "unreviewed"))

    def test_a_file_git_hides_stays_out_of_the_review_though_its_rule_is_gone_since(self):
        for after in ("other.py", None):  # another file changed since, or none: the work is kept as a tree of its own
            with self.subTest(after):
                desk, process = self.carried()
                rules = desk.scene.project / ".git/info/exclude"
                rules.write_text("private.py\n", "utf-8")
                desk.write(FIRST, "private.py", "def private():\n    return 1\n")
                self.kill(process)
                if after:
                    desk.scene.write(after, HAND)
                desk.prompt(SECOND)
                rules.write_text("", "utf-8")
                desk.carry(SECOND, KEEPS)
                desk.done(SECOND, KEEPS)
                desk.ends(SECOND)
                self.assertEqual((desk.sent("kept", "private"), desk.stand()[0]), ([["kept"]], PASSED))

    def test_one_beside_it_whose_process_lives_is_at_work_still(self):
        desk, process = self.carried()
        beside = self.process()
        self.prompted(desk, THIRD, beside)
        desk.carry(THIRD, FINDS)
        desk.write(THIRD, "find.py", FOUND)
        self.assertEqual(self.settled(desk), [])
        self.kill(process)
        self.assertEqual(self.settled(desk), [FIRST])
        desk.done(THIRD, FINDS)
        desk.ends(THIRD)
        self.assertEqual((desk.sent("kept", "found"), desk.stand()), ([["found"]], ("unread", PASSED)))

    def test_one_whose_number_another_process_has_now_is_gone(self):
        desk, _ = self.carried()
        with mock.patch.object(host, "began", return_value="another moment"):
            self.assertEqual(self.settled(desk), [FIRST])

    def test_one_that_cannot_be_looked_up_for_sure_counts_as_at_work(self):
        for how in ("the host names no process", "another computer", "another account's process"):
            with self.subTest(how):
                desk, process = self.carried(named="no process" not in how)
                self.kill(process)
                with (
                    mock.patch.object(host, "here", return_value="elsewhere" if "computer" in how else host.here()),
                    mock.patch.object(os, "kill", side_effect=PermissionError() if "account" in how else os.kill),
                ):
                    self.assertEqual(self.settled(desk), [])


if __name__ == "__main__":
    unittest.main()
