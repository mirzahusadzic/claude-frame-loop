"""A session the host moves into a worktree midway, as its EnterWorktree does: the hooks still get the folder it began
in, so the band names the one it works in now. The work there is checked there, and what the session left behind keeps
nobody waiting. Before a call the host passes on nothing the band adds."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import copy
import json
import os
import unittest
from unittest import mock

from reviewed import KEEPS, ONE, SORTED, asked, planned
from scene import declared, entry, lay, on_item, shown

from frameloop import claims, hooks, machine, steps, watch

INSIDE = ".claude/worktrees/side"
OTHER = "another-session-in-the-project"
SAID = "1 file’s changes weren’t linked to a task"


class MovedTests(unittest.TestCase):
    def setUp(self):
        self.main, self.made = planned(self), 0
        self.main.git("add", "README.md")  # and never the plan, which stays the project's own
        self.main.git("commit", "-q", "-m", "Begin")
        self.main.git("worktree", "add", "-q", INSIDE)
        self.side = copy.copy(self.main)  # the worktree, a project with a plan of its own
        self.side.project = self.main.project / INSIDE
        plan = lay([declared("T1", ONE), entry("W1", SORTED, rests=[on_item("T1")])], [(KEEPS, ["W1"])])
        code, said = self.side.approving(self.side.propose(plan)["id"], "--ticked", "0,1")
        self.assertEqual((code, self.side.by_hand("switch", "on")[0]), (0, 0), said)
        self.main.hook("SessionEnd", reason="other")  # the one that approved both plans
        named = mock.patch.dict(os.environ, {hooks.HOST_PROJECT: str(self.main.project)})
        named.start()  # and so for every event from here on, wherever the session goes
        self.addCleanup(named.stop)
        self.at, self.session = self.main.project, "a-session-that-moves"
        self.event("SessionStart")
        self.event("UserPromptSubmit", prompt="Work in a worktree.")

    def event(self, name, **more):
        """An event as the host and the band give it: the folder the session works in now, but before a call."""
        said = {} if name == "PreToolUse" else {hooks.ROOT: str(self.at)}
        event = {"hook_event_name": name, "cwd": str(self.at), "session_id": self.session, **said, **more}
        out = hooks.respond(json.dumps(event))
        return json.loads(out) if out else {}

    def call(self, tool, does=lambda: None, given=None):
        self.made += 1
        call = {"tool_name": tool, "tool_use_id": f"call-{self.made}", "tool_input": given or {}}
        self.event("PreToolUse", **call)
        does()
        return self.event("PostToolUse", **call, tool_response={})

    def moves(self, scene):
        self.call("EnterWorktree", lambda: setattr(self, "at", scene.project))

    def marks(self, scene, verb):
        (handle,) = [h for (_, cid), h in steps.handles(claims.load(scene.project)).items() if self.named(scene, cid)]
        return self.call("Bash", given={"command": f": frame-loop {verb} {handle}"})

    def named(self, scene, cid):
        return claims.row_id("", scene.row("", KEEPS)) == cid

    def ends(self, scene):
        """The turn's end, with what the person read of it, and how many turns' ends each project then holds."""
        told = shown(self.event("Stop", stop_hook_active=False))
        return told, [sum(row["event"] == "turn" for row in machine.logged(each.where)) for each in (scene, self.main)]

    def test_work_in_the_worktree_is_checked_there_and_work_after_it_where_the_session_began(self):
        before = len(asked(self.main))
        self.moves(self.side)
        self.marks(self.side, "carries")
        self.call("Write", lambda: self.side.write("keep.py", "def add(notes, one):\n    notes.append(one)\n"))
        self.marks(self.side, "done")
        told, ended = self.ends(self.side)
        self.assertIn("1 of 1 task passed", told)
        self.assertEqual((ended, len(asked(self.main)) - before), ([1, 0], 1))
        self.event("UserPromptSubmit", prompt="Now leave it.")
        self.moves(self.main)
        self.call("Write", lambda: self.main.write("aside.py", "one = 1\n"))
        told, ended = self.ends(self.side)
        self.assertIn(SAID, told)
        self.assertEqual(ended, [1, 1])

    def test_the_call_that_moves_it_is_let_go_in_both_projects(self):
        self.moves(self.side)
        self.assertEqual([watch.out(each.where) for each in (self.main, self.side)], [[], []])
        self.moves(self.main)
        self.assertEqual([watch.out(each.where) for each in (self.main, self.side)], [[], []])

    def test_a_command_run_where_it_went_holds_up_no_ok_where_it_was(self):
        self.main.git("worktree", "add", "-q", str(self.main.outside / "aside"))
        self.at = self.main.outside / "aside"
        self.event("UserPromptSubmit", prompt="Go on there.")  # as the host's own change of folder moves it
        self.event("PreToolUse", tool_name="Bash", tool_use_id="long", tool_input={"command": "sleep 300"})
        self.assertEqual([watch.out(machine.folder(each)) for each in (self.at, self.main.project)], [["Bash"], []])

    def test_a_start_after_a_cut_there_tells_the_plan_of_the_worktree(self):
        self.moves(self.side)
        told = self.event("SessionStart", source="compact")["hookSpecificOutput"]["additionalContext"]
        rows = {each["words"] for each in claims.load(self.main.project).frames[""]["claims"]}
        self.assertIn(KEEPS, told)
        self.assertFalse([said for said in rows - {KEEPS, ONE, SORTED} if said in told])

    def test_a_folder_named_out_of_its_form_is_none(self):
        for said in (None, 5, "side", ["/"]):
            with self.subTest(said=said):
                self.event("UserPromptSubmit", prompt="Go on.", **{hooks.ROOT: said})
                self.assertEqual(machine.session_projects(self.session)[-1], self.main.project)

    def test_a_file_changed_by_hand_where_it_was_is_told_by_the_session_still_there(self):
        self.ends(self.main)
        self.event("UserPromptSubmit", prompt="Now move.")
        self.moves(self.side)
        self.ends(self.side)
        self.main.write("aside.py", "HAND = 1\n")
        self.at, moved = self.main.project, self.session
        self.session = OTHER
        self.event("UserPromptSubmit", prompt="Go on here.")
        told, _ = self.ends(self.main)
        self.assertIn(SAID, told)
        self.assertIn(moved, watch.still_open(self.main.where))  # it has not ended, and may come back


if __name__ == "__main__":
    unittest.main()
