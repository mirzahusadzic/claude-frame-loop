"""A command the person refused, or stopped with its turn, ends with no word to the hooks: the next message after that
turn lets it go, by the moment the band heard the turn end, and one sent while the turn still runs lets nothing go."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import os
import subprocess
import time
import unittest
from unittest import mock

from scene import Scene

from frameloop import hooks, watch

ENDED = "frame_loop_ended"  # as the band sets it on the prompt it passes on: when the last main turn ended


class RefusedCallTests(unittest.TestCase):
    def setUp(self):
        self.scene = Scene(self)

    def says(self, words="And the next thing?", **more):
        self.scene.hook("UserPromptSubmit", prompt=words, **more)

    def begins(self, call="c", tool="Bash", **more):
        self.scene.hook("PreToolUse", tool_name=tool, tool_use_id=call, tool_input={"command": "sleep 300"}, **more)

    def waits(self):
        code, said = self.scene.by_hand("switch", "on")
        self.assertEqual(code, int(said.get("busy") is True), said)
        return code == 1

    def test_a_refused_command_waits_for_the_next_message_and_no_longer(self):
        for tool in ("Bash", "Agent"):  # an agent it started in that turn was stopped with it
            with self.subTest(tool=tool):
                self.says("Run it.")
                self.begins(tool=tool)
                self.assertTrue(self.waits())  # the turn ended with no Stop: only the band heard of it
                self.says(**{ENDED: time.time()})
                self.assertFalse(self.waits())

    def test_what_is_written_after_that_message_counts_as_the_persons_own(self):
        self.says("Run it.")
        self.begins()
        self.says(**{ENDED: time.time()})
        self.assertFalse(self.waits())
        self.says()
        self.assertTrue(watch.trust(self.scene.where, take=False).switch)

    def test_a_message_sent_while_the_turn_runs_lets_none_of_its_calls_go(self):
        before = time.time()  # the turn before this one ended
        self.says("Run it.", **{ENDED: before})
        self.begins()
        self.says("And count them.", **{ENDED: before})
        self.assertTrue(self.waits())

    def test_a_call_a_background_agent_began_after_the_turn_stays(self):
        self.says("Run it.")
        ended = time.time()
        self.begins(agent_id="a1")
        self.says(**{ENDED: ended})
        self.assertTrue(self.waits())

    def test_another_sessions_command_stays(self):
        self.begins(session_id="another-made-up-session")
        self.says(**{ENDED: time.time()})
        self.assertTrue(self.waits())

    def test_with_no_word_of_the_turns_end_nothing_is_let_go(self):
        for said in ({}, {ENDED: None}, {ENDED: True}, {ENDED: "now"}, {ENDED: float("nan")}):
            with self.subTest(said=said):
                self.begins()
                self.says(**said)
                self.assertTrue(self.waits())

    def test_a_refused_command_is_let_go_in_each_project_it_touched(self):
        other = self.scene.outside / "queue"
        other.mkdir()
        subprocess.run(["git", "init", "-q", str(other)], check=True)
        self.says("Run it.")
        with mock.patch.dict(os.environ, {hooks.HOST_PROJECT: str(other)}):  # the session goes on in the other one
            for event in (
                {"hook_event_name": "UserPromptSubmit", "prompt": "Go on there."},
                {"hook_event_name": "PreToolUse", "tool_name": "Bash", "tool_use_id": "c", "tool_input": {}},
            ):
                hooks.respond(json.dumps({"cwd": str(self.scene.project), "session_id": self.scene.session, **event}))
            self.assertTrue(self.waits())
            self.says(**{ENDED: time.time()})
        self.assertFalse(self.waits())


if __name__ == "__main__":
    unittest.main()
