"""A session killed in the middle of a command left that call out for up to an hour, and the person's OK, on or off
waited for it. It is let go once the session's process is surely gone, as the person answers and at any session's next
message; a session that may still run holds their answer as before."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

import test_killed_in_mid_turn as killed
from desk import FIRST, FOUND, HAND, KEPT, SECOND, WAITS, Desk, taken_up
from reviewed import FINDS, KEEPS
from test_finished_stays_closed import next_plan

from frameloop import host, watch

HELD = "a Bash call is out"


@unittest.skipIf(host.WINDOWS, "a process is not looked up on Windows, so none is known as gone there")
class LeftOutTests(unittest.TestCase):
    process, kill, prompted = killed.KilledTests.process, killed.KilledTests.kill, killed.KilledTests.prompted

    def crashed(self, first=lambda desk: None, then=lambda desk: None, named=True, killed=True, **more):
        """A desk whose first session was killed in a command, its process named by the host or not, after what comes
        `first`, and `then` between its message and that command."""
        desk, process = Desk(self, (), **more), self.process()
        first(desk)
        self.prompted(desk, FIRST, process, named)
        then(desk)
        desk.begins(FIRST)
        if killed:
            self.kill(process)
        return desk

    def off(self, desk):
        code, said = desk.scene.by_hand("switch", "off")
        return (code, said["switch"], HELD in said["said"])

    def test_the_persons_off_is_written_right_after(self):
        desk = self.crashed()
        self.assertEqual(self.off(desk), (0, "off", False))

    def test_their_ok_is_written_right_after(self):
        def first(desk):
            self.kept = desk.by(SECOND).propose(next_plan())["id"]

        desk = self.crashed(first)
        every = range(len(desk.scene.by_hand("show", self.kept)[1]["proposal"]["items"]))
        code, said = desk.scene.approving(self.kept, "--ticked", ",".join(map(str, every)))
        self.assertEqual(code, 0, said)

    def test_what_they_answered_then_counts_as_theirs(self):
        desk = self.crashed(on=False)
        self.assertEqual(desk.scene.by_hand("switch", "on")[0], 0)
        desk.prompt(SECOND)
        desk.carry(SECOND, FINDS)
        desk.write(SECOND, "find.py", FOUND)
        desk.done(SECOND, FINDS)
        desk.by(SECOND).hook("Stop", stop_hook_active=False)
        self.assertEqual(desk.sent("found"), [["found"]])  # reviewed, as an on written in a call would not have it

    def test_the_next_message_of_another_session_lets_it_go(self):
        desk = self.crashed()
        self.assertEqual(list(watch.calling(desk.scene.where)), [FIRST])
        desk.prompt(SECOND)
        self.assertEqual(watch.calling(desk.scene.where), {})

    def test_the_work_it_left_is_still_its_steps_after_an_answer(self):
        def then(desk):
            desk.carry(FIRST, KEEPS)
            desk.write(FIRST, "keep.py", KEPT)

        desk = self.crashed(then=then)
        desk.scene.write("other.py", HAND)
        self.off(desk)
        desk.scene.by_hand("switch", "on")
        said = taken_up(desk, SECOND)
        self.assertIn(WAITS, said)  # its step passed, the plan goes on
        self.assertEqual(desk.sent("kept", "by_hand"), [["kept"]])  # and none of what a hand changed since

    def test_a_session_whose_process_lives_holds_their_answer(self):
        self.assertEqual(self.off(self.crashed(killed=False)), (1, "on", True))

    def test_so_does_one_whose_process_the_host_never_named(self):
        desk = self.crashed(named=False)
        desk.prompt(SECOND)
        self.assertEqual(self.off(desk), (1, "on", True))

    def test_so_does_one_taken_up_again_in_another_process(self):
        desk, process = Desk(self, ()), self.process()
        self.prompted(desk, FIRST, process)
        self.kill(process)
        desk.by(FIRST).hook("SessionStart", source="resume")
        desk.begins(FIRST)
        self.assertEqual(self.off(desk), (1, "on", True))


if __name__ == "__main__":
    unittest.main()
