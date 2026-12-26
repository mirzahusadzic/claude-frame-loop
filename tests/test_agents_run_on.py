"""A command an agent still runs keeps the person's OK, on or off waiting past the end of the turn that started the
agent, and past their next message. What is let go at either is what ended with the turn: the session's own calls
begun before it, and those of agents that run no more."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import os
import subprocess
import time
import unittest
from unittest import mock

from scene import Scene

from frameloop import hooks

ENDED = "frame_loop_ended"  # when the turn ended, as the band says it
RUNNING = "frame_loop_running"  # the agents that run on, as the band says it
OVER = ("Stop", "UserPromptSubmit")  # what lets go of the calls a turn left


class AgentsRunOnTests(unittest.TestCase):
    def setUp(self):
        self.scene = Scene(self)
        self.scene.hook("UserPromptSubmit", prompt="Run it.")

    def begins(self, call="c", tool="Bash", **more):
        self.scene.hook("PreToolUse", tool_name=tool, tool_use_id=call, tool_input={"command": "sleep 300"}, **more)

    def ends(self, call="c", **more):
        self.scene.hook("PostToolUse", tool_name="Bash", tool_use_id=call, tool_input={}, **more)

    def over(self, event, **more):
        self.scene.hook(event, **({"prompt": "And then?"} if event == "UserPromptSubmit" else {}), **more)

    def waits(self):
        code, said = self.scene.by_hand("switch", "on")
        self.assertEqual(code, int(said.get("busy") is True), said)
        return code == 1

    def test_the_command_of_an_agent_that_runs_on_holds_an_ok_until_it_ends(self):
        for event in OVER:
            with self.subTest(event=event):
                self.begins(agent_id="a1")
                self.over(event, **{ENDED: time.time(), RUNNING: ["a2", "a1"]})
                self.assertTrue(self.waits())
                self.ends(agent_id="a1")
                self.assertFalse(self.waits())

    def test_the_command_of_an_agent_that_has_ended_holds_nothing(self):
        for event in OVER:
            with self.subTest(event=event):
                self.begins(agent_id="a1")
                self.assertTrue(self.waits())
                self.over(event, **{ENDED: time.time(), RUNNING: ["a2"]})
                self.assertFalse(self.waits())

    def test_where_nobody_says_which_agents_run_the_command_of_each_stays(self):
        self.begins(agent_id="a1")
        self.over("Stop")  # no band runs here, so the host's own events are all there is
        self.over("UserPromptSubmit")
        self.assertTrue(self.waits())

    def test_the_sessions_own_command_is_let_go_as_before(self):
        for event in OVER:
            for more in ({ENDED: None, RUNNING: ["a1"]}, {}):
                with self.subTest(event=event, more=more):
                    self.begins()
                    if event == "UserPromptSubmit" and not more:
                        self.scene.hook("Stop")
                    self.over(event, **{**more, **({ENDED: time.time()} if more else {})})
                    self.assertFalse(self.waits())

    def test_a_check_that_ends_late_leaves_the_command_of_the_turn_begun_since(self):
        self.begins("left")  # refused, so its end is never told
        ended = time.time()
        self.begins("next")
        self.over("Stop", **{ENDED: ended, RUNNING: []})  # the check of the turn before, run behind the prompt
        self.assertTrue(self.waits())
        self.ends("next")
        self.assertFalse(self.waits())

    def test_a_message_sent_in_mid_turn_leaves_the_command_that_turn_runs(self):
        ended = time.time()
        self.begins("next")
        self.over("Stop", **{ENDED: ended, RUNNING: []})  # its check ended once the next turn had begun
        self.over("UserPromptSubmit", **{ENDED: ended, RUNNING: []})
        self.assertTrue(self.waits())

    def test_it_stays_in_each_project_the_agent_works_in(self):
        other = self.scene.outside / "queue"
        other.mkdir()
        subprocess.run(["git", "init", "-q", str(other)], check=True)

        def there(event, **more):
            said = {"cwd": str(self.scene.project), "session_id": self.scene.session, "hook_event_name": event, **more}
            hooks.respond(json.dumps(said))

        with mock.patch.dict(os.environ, {hooks.HOST_PROJECT: str(other)}):  # the session goes on in the other one
            there("UserPromptSubmit", prompt="Go on there.")
            for running, waits in ((["a1"], True), ([], False)):
                there("PreToolUse", tool_name="Bash", tool_use_id="c", tool_input={}, agent_id="a1")
                there("Stop", stop_hook_active=False, **{ENDED: time.time(), RUNNING: running})
                self.assertEqual(self.waits(), waits)


if __name__ == "__main__":
    unittest.main()
