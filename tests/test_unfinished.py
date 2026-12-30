"""The record a session leaves of a turn it never finished, and the event that settles that turn."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import os
import shlex
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path
from unittest import mock

from desk import FIRST, FOUND, HAND, KEPT, PASSED, SECOND, THIRD, Desk, carried, closed, stopped, taken_up
from reviewed import FINDS, KEEPS

from frameloop import hooks, machine, unfinished, work

RUN = Path(__file__).resolve().parent.parent / "hooks" / "run.sh"
LONG = 40  # seconds a slow command takes: nothing here may wait for one


def rows(desk, event):
    lines = (desk.scene.where / "log.jsonl").read_text("utf-8").splitlines()
    return [row for row in map(json.loads, lines) if row.get("event") == event]


def left(desk):
    """Each session that left its turn in the middle, with what stood in the step's file then."""
    trees = [(row["session"], row["tree"]) for row in rows(desk, "left")]
    return [(session, desk.scene.snapped("show", f"{tree}:keep.py")) for session, tree in trees]


# A check that has found all it tells, and tells it once a file is there: as `hooks/run.sh` starts it, but for that.
HELD = """import os, sys, time
sys.path.insert(0, sys.argv[1])
from frameloop import hooks
told, there = hooks._close, sys.argv.pop()
def held(*given):
    while not os.path.exists(there):
        time.sleep(0.05)
    return told(*given)
hooks._close = held
hooks.main()"""


def checked(desk, session, there=None):
    """The session's turn's end as the host runs it, marked due and then checked in a process of its own, which tells
    what it found only once the file `there` is, where one is named."""
    event = {"hook_event_name": "Stop", "cwd": str(desk.scene.project), "session_id": session, hooks.BEHIND: True}
    hooks.respond(json.dumps(event))
    held = [sys.executable, "-I", "-c", HELD, str(RUN.parent.parent), hooks.CHECKS, str(there)]
    child = subprocess.Popen(
        held if there else [str(RUN), hooks.CHECKS],
        stdin=subprocess.PIPE,
        stdout=subprocess.DEVNULL,
        text=True,
        env={**os.environ, machine.IN_HOOK: "1"},
    )
    child.stdin.write(json.dumps(event))
    child.stdin.close()
    return child


class LeftTests(unittest.TestCase):
    """The record of a turn that ended in the middle."""

    def test_a_session_closed_or_cleared_leaves_its_work_as_it_stood(self):
        for reason in ("other", "clear"):
            with self.subTest(reason):
                desk = carried(self)
                closed(desk, FIRST, reason)
                desk.scene.write("keep.py", KEPT + HAND)
                self.assertEqual(left(desk), [(FIRST, KEPT)])

    def test_one_stopped_and_then_closed_leaves_it_as_the_stop_found_it(self):
        desk = carried(self)
        stopped(desk, FIRST)
        desk.scene.write("keep.py", KEPT + HAND)
        closed(desk, FIRST)
        self.assertEqual(left(desk), [(FIRST, KEPT)])

    def test_one_whose_agent_went_on_after_the_stop_leaves_it_as_the_close_found_it(self):
        desk = carried(self)
        stopped(desk, FIRST)
        desk.write(FIRST, "keep.py", KEPT + FOUND)
        closed(desk, FIRST)
        self.assertEqual(left(desk), [(FIRST, KEPT), (FIRST, KEPT + FOUND)])
        taken_up(desk, SECOND)
        self.assertEqual(desk.sent("kept", "found"), [["kept", "found"]])

    def test_a_word_of_a_stop_after_their_next_message_leaves_nothing(self):
        desk = carried(self)
        ended = time.time()
        desk.prompt(FIRST)
        stopped(desk, FIRST, ended)
        self.assertEqual(left(desk), [])

    def test_one_with_no_step_in_hand_leaves_nothing(self):
        desk = Desk(self, (FIRST, SECOND))
        desk.write(FIRST, "other.py", "one = 1\n")  # no step named
        closed(desk, FIRST)
        desk.made(SECOND, FINDS, "find.py", FOUND)
        desk.ends(SECOND)  # its turn has its own end
        closed(desk, SECOND)
        self.assertEqual(left(desk), [])

    def test_one_whose_work_git_cannot_take_leaves_nothing_and_ends_all_the_same(self):
        desk = carried(self)
        with mock.patch.object(work, "snapshot", side_effect=work.GitFailed("made up")):
            self.assertEqual(desk.by(FIRST).hook("SessionEnd", reason="other"), {})
        self.assertEqual(left(desk), [])


class SettledTests(unittest.TestCase):
    """What the next message or turn's end makes of such a turn."""

    def test_one_that_ends_while_another_is_in_its_turn_is_settled_as_that_one_ends(self):
        desk = carried(self, (FIRST, SECOND))
        desk.carry(SECOND, FINDS)
        closed(desk, FIRST)
        desk.write(SECOND, "find.py", FOUND)
        desk.done(SECOND, FINDS)
        desk.ends(SECOND)
        self.assertEqual((desk.sent("kept", "found"), desk.stand()), ([["found"]], ("unread", PASSED)))
        taken_up(desk, SECOND)
        self.assertEqual((desk.sent("kept", "found")[1:], desk.stand()), ([["kept"]], (PASSED, PASSED)))

    def test_its_file_is_told_as_work_for_no_task_by_no_later_turn(self):
        desk = carried(self)
        closed(desk, FIRST)
        desk.prompt(SECOND)
        self.assertNotIn("linked", desk.ends(SECOND))
        self.assertEqual([row.get("outside") for row in rows(desk, "turn")], [None, None])

    def test_one_whose_end_kept_nothing_is_read_from_the_disk(self):
        desk = carried(self)
        with mock.patch.object(work, "snapshot", side_effect=work.GitFailed("made up")):
            closed(desk, FIRST)
        time.sleep(0.02)  # the disk's own time tells what is changed since from the session's last change
        desk.scene.write("other.py", HAND)
        self.assertIn("weren’t linked to a task", taken_up(desk, SECOND))
        self.assertEqual((desk.sent("kept", "by_hand"), desk.stand()), ([["kept"]], (PASSED, "unread")))

    def test_one_at_work_again_is_left_to_its_own_turns_end(self):
        desk = carried(self)
        closed(desk, FIRST)
        desk.by(FIRST).hook("SessionStart", source="resume")
        desk.begins(FIRST)  # a turn no message began
        desk.prompt(SECOND)
        self.assertEqual(rows(desk, "turn"), [])

    def test_what_another_hand_changed_meanwhile_is_told_with_the_message_that_settles_it(self):
        desk = carried(self)
        closed(desk, FIRST)
        (desk.scene.where / "switch").write_text("off\n", encoding="utf-8")
        self.assertIn("another hand", desk.prompt(SECOND).get("systemMessage", ""))
        self.assertEqual([row["session"] for row in rows(desk, "turn")], [FIRST])

    def test_the_message_that_settles_it_waits_for_no_command_of_another_check_and_stops_none(self):
        for session in (SECOND, FIRST):  # another one, and the same one taken up again
            with self.subTest(session), tempfile.TemporaryDirectory() as folder:
                began, fast = Path(folder, "began"), Path(folder, "fast")
                wait = f"for i in $(seq {LONG * 10}); do test -f {shlex.quote(str(fast))} && break; sleep 0.1; done"
                slow = f"echo began >> {shlex.quote(str(began))}; {wait}"
                desk = Desk(self, (FIRST, THIRD), command=slow)
                desk.carry(FIRST, KEEPS)
                desk.write(FIRST, "keep.py", KEPT)
                desk.made(THIRD, FINDS, "find.py", FOUND)
                check = checked(desk, THIRD)
                self.addCleanup(check.kill)
                while not began.exists() and check.poll() is None:
                    time.sleep(0.05)
                closed(desk, FIRST)
                desk.scene.write("other.py", HAND)
                sent = time.monotonic()
                desk.prompt(session)
                self.assertLess(time.monotonic() - sent, LONG / 4)
                self.assertEqual([row["session"] for row in rows(desk, "turn")][-1:], [FIRST])
                self.assertEqual((check.poll(), began.read_text("utf-8").count("began")), (None, 1))
                fast.touch()
                self.assertEqual((check.wait(LONG), began.read_text("utf-8").count("began")), (0, 1))
                desk.done(session, KEEPS)
                self.assertIn("weren’t linked to a task", desk.ends(session))
                self.assertEqual(sorted(desk.sent("kept", "found", "by_hand")), [["found"], ["kept"]])
                self.assertEqual(desk.stand(), (PASSED, PASSED))

    def test_a_message_that_comes_while_its_own_check_settles_one_still_stops_that_checks_commands(self):
        with tempfile.TemporaryDirectory() as folder:
            began = Path(folder, "began")
            desk = Desk(self, (FIRST, SECOND), command=f"touch {shlex.quote(str(began))}; sleep {LONG}")
            desk.carry(FIRST, KEEPS)
            desk.write(FIRST, "keep.py", KEPT)
            desk.made(SECOND, FINDS, "find.py", FOUND)
            closed(desk, FIRST)
            asked = desk.scene.where / machine.GIVE_WAY
            with machine.waited(desk.scene.where, machine.COMMANDS_LOCK, time.monotonic()):  # so the check stands there
                check = checked(desk, SECOND)
                self.addCleanup(check.kill)
                sent, message = time.monotonic(), threading.Thread(target=desk.prompt, args=(SECOND,))
                message.start()
                while not (asked / f"{check.pid}.json").exists() and time.monotonic() - sent < LONG / 4:
                    time.sleep(0.05)
            message.join()
            self.assertLess(time.monotonic() - sent, LONG / 2)
            self.assertFalse(began.exists())
            self.assertEqual([row["session"] for row in rows(desk, "turn")][:1], [FIRST])

    def test_it_is_settled_once_and_one_that_breaks_waits_for_the_next(self):
        desk = carried(self)
        closed(desk, FIRST)
        with mock.patch.object(hooks, "_stop", side_effect=ValueError("made up")):
            desk.prompt(SECOND)
        lock = machine.waited(desk.scene.where, machine.TURN_LOCK, time.monotonic())
        with lock, mock.patch.object(unfinished, "SETTLE_SECONDS", 0.2):  # and so does one that finds no moment for it
            desk.prompt(SECOND)
        self.assertEqual(rows(desk, "turn"), [])
        until = unfinished._until(desk.scene.where, FIRST)
        desk.prompt(SECOND)
        self.assertEqual(len(rows(desk, "turn")), 1)
        with mock.patch.object(unfinished, "_until", side_effect=[until, None, None]):  # another settled it meanwhile
            unfinished.settle(desk.scene.project, desk.scene.where)
        self.assertEqual(len(rows(desk, "turn")), 1)


if __name__ == "__main__":
    unittest.main()
