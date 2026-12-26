"""A turn the person stopped, or ended by refusing a call, ends with no word of the host's to the hooks, so the band
says it as it hears it: the calls that turn left are let go at once, and the person's OK, on or off waits for no
message."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import os
import subprocess
import time
import unittest
from unittest import mock

from scene import Scene

from frameloop import hooks, machine, watch

STOPPED = "TurnStopped"  # the event the band makes of a main turn that raised no turn's end
ENDED = "frame_loop_ended"  # when it ended
RUNNING = "frame_loop_running"  # the agents that run on


class StoppedTurnTests(unittest.TestCase):
    def setUp(self):
        self.scene = Scene(self)
        self.says("Run it.")

    def says(self, words="And the next thing?", **more):
        self.scene.hook("UserPromptSubmit", prompt=words, **more)

    def begins(self, call="c", tool="Bash", **more):
        self.scene.hook("PreToolUse", tool_name=tool, tool_use_id=call, tool_input={"command": "sleep 300"}, **more)

    def stops(self, at=None, **more):
        return self.scene.hook(STOPPED, **{ENDED: time.time() if at is None else at, **more})

    def waits(self, to="on"):
        code, said = self.scene.by_hand("switch", to)
        self.assertEqual(code, int(said.get("busy") is True), said)
        return code == 1

    def chain(self):
        return json.loads((self.scene.where / machine.WATCH).read_text())["chain"]

    def test_the_command_a_stopped_turn_left_holds_nothing_from_then_on(self):
        for tool in ("Bash", "Agent"):  # an agent it started in that turn was stopped with it
            with self.subTest(tool=tool):
                self.begins(tool=tool)
                self.assertTrue(self.waits())
                self.assertFalse(self.stops())  # nothing is told of it
                self.assertFalse(self.waits())

    def test_what_is_written_after_it_counts_as_the_persons_own(self):
        self.begins()
        self.stops()
        self.assertFalse(self.waits())
        self.says()
        self.assertTrue(watch.trust(self.scene.where, take=False).switch)

    def test_what_is_written_while_the_command_still_ran_never_counts(self):
        self.begins()
        (self.scene.where / machine.SWITCH).write_text("on\n")  # as the command itself could
        self.stops()
        self.says()
        self.assertFalse(watch.trust(self.scene.where, take=False).switch)

    def test_a_command_of_another_session_stays(self):
        self.begins(session_id="another-made-up-session")
        self.stops()
        self.assertTrue(self.waits())

    def test_a_command_a_background_agent_began_since_stays(self):
        ended = time.time()
        self.begins(agent_id="a1")
        self.stops(ended)
        self.assertTrue(self.waits())

    def test_a_command_an_agent_still_runs_stays_until_it_ends(self):
        self.begins(agent_id="a1")
        for more in ({RUNNING: ["a2", "a1"]}, {}):  # and where nobody says which agents run, none is let go
            with self.subTest(**more):
                self.stops(**more)
                self.assertTrue(self.waits())
        self.scene.hook("PostToolUse", tool_name="Bash", tool_use_id="c", tool_input={}, agent_id="a1")
        self.assertFalse(self.waits())

    def test_a_command_of_an_agent_stopped_with_the_turn_is_let_go(self):
        self.begins("mine")
        self.begins(agent_id="a1")
        self.stops(**{RUNNING: ["a2"]})
        self.assertFalse(self.waits())

    def test_the_word_of_it_come_late_lets_no_command_of_the_next_turn_go(self):
        self.begins("old")
        ended = time.time()
        self.says(**{ENDED: ended})  # it let the old one go itself
        self.begins("new")
        before = self.chain()
        self.stops(ended)
        self.assertEqual(self.chain(), before)
        self.assertTrue(self.waits())

    def test_a_moment_in_no_form_lets_nothing_go(self):
        self.begins()
        for at in (True, "now", float("nan"), 0):
            with self.subTest(at=at):
                self.stops(at)
                self.assertTrue(self.waits())

    def test_a_turn_that_left_no_command_out_records_nothing(self):
        before = self.chain()
        self.stops()
        self.assertEqual(self.chain(), before)

    def test_a_change_of_another_hand_before_it_is_still_told_with_the_next_message(self):
        self.begins()
        (self.scene.where / machine.SWITCH).write_text("on\n")
        self.stops()
        said = self.scene.hook("UserPromptSubmit", prompt="And the next thing?")
        self.assertIn("switch", json.dumps(said))

    def test_it_is_let_go_in_each_project_it_touched(self):
        other = self.scene.outside / "queue"
        other.mkdir()
        subprocess.run(["git", "init", "-q", str(other)], check=True)
        with mock.patch.dict(os.environ, {hooks.HOST_PROJECT: str(other)}):  # the session goes on in the other one
            for event in (
                {"hook_event_name": "UserPromptSubmit", "prompt": "Go on there."},
                {"hook_event_name": "PreToolUse", "tool_name": "Bash", "tool_use_id": "c", "tool_input": {}},
            ):
                hooks.respond(json.dumps({"cwd": str(self.scene.project), "session_id": self.scene.session, **event}))
            self.assertTrue(self.waits())
            self.stops()
        self.assertFalse(self.waits())
        self.assertIn(self.scene.session, watch.left(self.scene.where))  # it is still at work in the other one

    def test_with_the_watch_gone_or_its_lock_held_it_answers_nothing(self):
        self.begins()
        with mock.patch.object(watch, "stopped", side_effect=machine.Locked()):
            self.assertFalse(self.stops())
        (self.scene.where / machine.WATCH).unlink()
        self.assertFalse(self.stops())


if __name__ == "__main__":
    unittest.main()
