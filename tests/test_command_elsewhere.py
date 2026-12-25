"""A command holds up what the person presses in a project only where it touches that project: a session at work in
another one, which stood here once, keeps no OK, on or off waiting here."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import itertools
import json
import os
import subprocess
import unittest
from unittest import mock

from scene import SEEN, Scene, declared, entry, lay, on_item

from frameloop import hooks, machine, watch

PEERS = itertools.count(1)


class ElsewhereTests(unittest.TestCase):
    def setUp(self):
        self.scene, self.session = Scene(self), f"another-session-{next(PEERS)}"
        self.other = self.scene.outside / "queue"
        self.other.mkdir()
        subprocess.run(["git", "init", "-q", str(self.other)], check=True)

    def peer(self, name, shell, project=None, **more):
        """An event of another session, its project as the host names it and its shell standing where it stands."""
        event = {"hook_event_name": name, "cwd": str(shell), "session_id": self.session, **more}
        with mock.patch.dict(os.environ, {hooks.HOST_PROJECT: str(project or self.other)}):
            return hooks.respond(json.dumps(event))

    def begins(self, command, shell=None):
        shell = self.other if shell is None else shell
        self.peer("PreToolUse", shell, tool_name="Bash", tool_use_id="c", tool_input={"command": command})

    def ends(self, command):
        given = {"tool_name": "Bash", "tool_use_id": "c", "tool_input": {"command": command}, "tool_response": {}}
        self.peer("PostToolUse", self.other, **given)

    def worked_here(self):
        """The other session began in this project, and the host then took it to its own."""
        self.peer("SessionStart", self.scene.project, self.scene.project)
        self.peer("UserPromptSubmit", self.other, prompt="Go on there.")
        self.assertEqual(machine.session_projects(self.session), [self.scene.project, self.other])

    def test_a_session_that_goes_on_after_a_cut_keeps_its_project_wherever_its_shell_stands(self):
        self.scene.frame({"version": 2, "place": "", "claims": [], "holds": [{"words": "It runs.", "command": "true"}]})
        self.peer("SessionStart", self.other)
        told = self.peer("SessionStart", self.scene.project, source="compact")
        self.assertEqual(machine.session_started(self.session), self.other)
        self.assertEqual(machine.session_projects(self.session), [self.other])
        self.assertNotIn("It runs.", told)  # nor is it told this project's plan as its own
        self.assertFalse(self.scene.where.exists())

    def test_a_start_with_no_folder_from_the_host_takes_the_shells(self):
        with mock.patch.dict(os.environ):
            os.environ.pop(hooks.HOST_PROJECT, None)
            self.scene.hook("SessionStart", cwd=str(self.other))
        self.assertEqual(machine.session_started(self.scene.session), self.other)

    def test_a_command_run_in_another_project_holds_up_no_ok_nor_off(self):
        self.worked_here()
        items = [declared("T1", "It counts."), entry("W1", "The count is kept.", SEEN, [on_item("T1")])]
        kept = self.scene.propose(lay(items, [{"words": "The list counts", "carries": ["W1"]}]))
        self.begins("sleep 300")
        code, said = self.scene.approving(kept["id"], "--ticked", "0,1")
        self.assertEqual((code, said.get("busy")), (0, None), said)
        code, said = self.scene.by_hand("switch", "on")
        self.assertEqual((code, said["switch"]), (0, "on"), said)
        self.scene.hook("UserPromptSubmit", prompt="Go on.")
        self.assertTrue(watch.trust(self.scene.where, take=False).switch)  # and it counts as the person's own

    def test_a_command_that_touches_this_project_holds_them_until_it_ends(self):
        self.worked_here()
        top = self.scene.project
        for command, shell in (
            ("sleep 300", top),
            ("sleep 300", top / "deep"),
            (f"ls {top}", None),
            (f"cat '{top}/notes.py'", None),
            ("cd ../shop && ls", None),
            (f"cat ~/.frame/loop/claude/{self.scene.where.name}/switch", None),
        ):
            with self.subTest(command=command, shell=shell):
                (top / "deep").mkdir(exist_ok=True)
                self.begins(command, shell)
                code, said = self.scene.by_hand("switch", "on")
                self.assertEqual((code, said.get("busy")), (1, True), said)
                self.ends(command)  # its shell moved on meanwhile
                self.assertEqual(self.scene.by_hand("switch", "on")[0], 0)

    def test_a_folder_whose_name_only_holds_this_ones_is_another(self):
        self.worked_here()
        self.begins("ls ../shop-2 ../my.shop ../workshop ../shop.old", shell="")  # nor does a shell of no folder
        self.assertEqual(self.scene.by_hand("switch", "on")[0], 0)

    def test_a_tool_that_is_given_a_path_here_holds_them_too_however_deep_it_lies(self):
        self.worked_here()
        given = {"edits": [{"path": str(self.scene.project / "notes.py"), "line": 3}]}
        self.peer("PreToolUse", self.other, tool_name="mcp__files__edit", tool_use_id="c", tool_input=given)
        self.assertEqual(self.scene.by_hand("switch", "on")[0], 1)


if __name__ == "__main__":
    unittest.main()
