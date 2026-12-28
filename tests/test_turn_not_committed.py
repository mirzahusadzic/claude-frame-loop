"""A turn's end that cannot commit its turn, or that leaves its commands for a message: what it did not record is found
whole by the next one, and no command that held runs again for it."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import shlex
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

from desk import FIRST, FOUND, HAND, KEPT, PASSED, SECOND, Desk, carried, closed
from reviewed import FINDS, KEEPS
from test_unfinished import rows

from frameloop import hold, hooks, machine, now, unfinished

MORE = "\n\ndef more():\n    return 2\n"  # what changes the step's work


class LockTests(unittest.TestCase):
    def test_a_check_that_let_a_message_go_runs_no_command_though_the_messages_mark_is_gone(self):
        desk = carried(self)
        desk.done(FIRST, KEEPS)
        where, asked = desk.scene.where, iter((True,))
        ran = []
        seen = mock.patch.object(now, "waited_for", lambda _: next(asked, False))  # once, and then no more
        runs = mock.patch.object(hold.work, "run", side_effect=lambda *given: ran.append(given))
        with machine.waited(where, machine.COMMANDS_LOCK, time.monotonic()), seen, runs:
            desk.ends(FIRST)
        self.assertEqual((ran, desk.sent("kept"), desk.stand()[0]), ([], [], "unread"))
        desk.prompt(FIRST)
        desk.ends(FIRST)
        self.assertEqual((desk.sent("kept"), desk.stand()[0]), ([["kept"]], PASSED))

    def test_a_turn_that_cannot_be_committed_is_found_whole_by_the_next_turns_end(self):
        desk = carried(self)
        desk.done(FIRST, KEEPS)
        head = (desk.scene.where / machine.SNAPSHOTS).read_text()
        with self.committing(desk):
            said = desk.ends(FIRST)
        self.assertEqual((desk.scene.where / machine.SNAPSHOTS).read_text(), head)
        self.assertEqual((rows(desk, "turn")[-1].get(machine.UNKEPT), desk.sent("kept")), (True, []))
        self.assertNotIn("open again", said)
        desk.ends(FIRST)
        self.assertEqual((desk.sent("kept"), desk.stand()[0]), ([["kept"]], PASSED))

    def test_no_command_that_held_in_such_a_turn_runs_again_while_its_work_stands(self):
        for later, times in ((KEPT, 1), (KEPT + MORE, 2)):  # as it was, and with the step's work changed since
            with self.subTest(times=times), tempfile.TemporaryDirectory() as folder:
                ran = Path(folder, "ran")
                desk = Desk(self, (FIRST,), command=f"echo ran >> {shlex.quote(str(ran))}")
                desk.made(FIRST, KEEPS, "keep.py", KEPT)
                with self.committing(desk):
                    desk.ends(FIRST)
                    desk.ends(FIRST)  # nor in a second one
                self.assertEqual((ran.read_text("utf-8").count("ran"), desk.stand()[0]), (1, "unread"))
                desk.made(FIRST, KEEPS, "keep.py", later)
                desk.ends(FIRST)
                self.assertEqual((ran.read_text("utf-8").count("ran"), desk.stand()[0]), (times, PASSED))
                desk.prompt(FIRST)
                desk.ends(FIRST)
                self.assertEqual((ran.read_text("utf-8").count("ran"), desk.stand()[0]), (times, PASSED))
                self.assertEqual(len(desk.sent("kept")), 1)

    def test_nor_does_one_that_ran_once_more_as_the_plan_ended_there(self):
        for hand, times in ((False, 3), (True, 4)):  # the work as it stood, and with another file changed since
            with self.subTest(times=times), tempfile.TemporaryDirectory() as folder:
                ran = Path(folder, "ran")
                desk = Desk(self, (FIRST,), command=f"echo ran >> {shlex.quote(str(ran))}")
                desk.made(FIRST, FINDS, "find.py", FOUND)
                desk.ends(FIRST)
                desk.prompt(FIRST)
                desk.made(FIRST, KEEPS, "keep.py", KEPT)
                with self.committing(desk):
                    desk.ends(FIRST)
                    desk.ends(FIRST)
                self.assertEqual(ran.read_text("utf-8").count("ran"), 3)  # each at its done, and the first once more
                if hand:
                    desk.scene.write("other.py", HAND)
                desk.ends(FIRST)
                self.assertEqual((ran.read_text("utf-8").count("ran"), desk.stand()), (times, (PASSED, PASSED)))

    def test_work_changed_and_put_back_is_held_to_the_same_work_alone(self):
        with tempfile.TemporaryDirectory() as folder:
            ran, wrong = Path(folder, "ran"), Path(folder, "wrong")
            count = f"echo ran >> {shlex.quote(str(ran))}"
            desk = Desk(self, (FIRST,), command=f"{count}; test ! -f {shlex.quote(str(wrong))}")
            desk.made(FIRST, KEEPS, "keep.py", KEPT)
            with self.committing(desk):
                desk.ends(FIRST)
            wrong.touch()
            desk.made(FIRST, KEEPS, "keep.py", KEPT + MORE)
            self.assertIn("failed", desk.ends(FIRST))  # other work, so it runs, and what held before is none of it
            self.assertEqual((ran.read_text("utf-8").count("ran"), desk.sent("kept")), (2, []))
            wrong.unlink()
            desk.prompt(FIRST)
            desk.made(FIRST, KEEPS, "keep.py", KEPT)
            desk.ends(FIRST)
            self.assertEqual((desk.sent("kept", "more"), desk.stand()[0]), ([["kept"]], PASSED))
            desk.prompt(FIRST)
            desk.made(FIRST, FINDS, "find.py", FOUND)  # the plan ends: the earlier command runs once more, kept or not
            before = ran.read_text("utf-8").count("ran")
            desk.ends(FIRST)
            self.assertEqual((ran.read_text("utf-8").count("ran") - before, desk.stand()), (2, (PASSED, PASSED)))

    def test_a_result_another_hand_wrote_into_the_log_counts_for_nothing(self):
        with tempfile.TemporaryDirectory() as folder:
            ran = Path(folder, "ran")
            desk = Desk(self, (FIRST,), command=f"echo ran >> {shlex.quote(str(ran))}; false")
            desk.made(FIRST, KEEPS, "keep.py", KEPT)
            with self.committing(desk), mock.patch.object(hooks.hold, "done", wraps=hooks.hold.done) as commands:
                desk.ends(FIRST)
            (key,) = (each[3] for each in commands.call_args[0][0])
            machine.log(desk.scene.where, {"event": "turn", "session": FIRST, machine.UNKEPT: True, "held": [key]})
            desk.ends(FIRST)
            self.assertEqual((ran.read_text("utf-8").count("ran"), desk.sent("kept")), (2, []))

    def test_a_settled_turn_that_cannot_be_committed_is_left_to_the_next_event(self):
        desk = carried(self)
        closed(desk, FIRST)
        with self.committing(desk):
            desk.prompt(SECOND)
        desk.carry(SECOND, KEEPS)
        desk.done(SECOND, KEEPS)
        self.assertNotIn("linked", desk.ends(SECOND))
        self.assertEqual((desk.sent("kept"), desk.stand()[0]), ([["kept"]], PASSED))

    def committing(self, desk):
        """Another turn's end holds the turns' lock for longer than anyone waits for it."""
        patched = mock.patch.multiple(hooks, TURN_SECONDS=0.2)
        patched.start()
        self.addCleanup(patched.stop)
        settled = mock.patch.object(unfinished, "SETTLE_SECONDS", 0.2)
        settled.start()
        self.addCleanup(settled.stop)
        return machine.waited(desk.scene.where, machine.TURN_LOCK, time.monotonic())


if __name__ == "__main__":
    unittest.main()
