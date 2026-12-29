"""A session that moved into a worktree inside the project has a long command out there. It stands below the main
folder, and held the person's OK, on or off in the main folder until it ended. It holds them only where it may reach
that folder, as by its name or by a step up."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import os
import unittest

import test_moved_session as moved

from frameloop import machine


class WorktreeCallTests(unittest.TestCase):
    setUp, event, call, moves = (getattr(moved.MovedTests, name) for name in ("setUp", "event", "call", "moves"))

    def held(self, command, cwd=None):
        """Whether the person's off in the main folder is refused while a command given so is out."""
        self.made += 1
        call = {"tool_name": "Bash", "tool_use_id": f"call-{self.made}", "tool_input": {"command": command}}
        self.event("PreToolUse", **call, **({} if cwd is None else {"cwd": str(cwd)}))
        code, said = self.main.by_hand("switch", "off")
        self.event("PostToolUse", **call, tool_response={})
        self.assertEqual(self.main.by_hand("switch", "on")[0], 0)  # its end lets them write again, whatever it was
        self.assertEqual(code == 1, "a Bash call is out" in said["said"], said)
        return code == 1

    def test_a_command_at_work_in_the_worktree_keeps_nobody_waiting_in_the_main_folder(self):
        self.moves(self.side)
        inside = self.side.project
        for command in ("npm test", f"cd {inside} && npm test", f"cat {inside}/a.py", "git log main..HEAD", "go ./..."):
            with self.subTest(command):
                self.assertFalse(self.held(command))
        (inside / "deep").mkdir()
        self.assertFalse(self.held("npm test", cwd=inside / "deep"))

    def test_its_folder_named_past_a_link_is_its_own_too(self):
        self.moves(self.side)
        link = self.main.outside / "linked" / self.main.project.name
        link.parent.mkdir()
        os.symlink(self.main.project, link)
        inside = link / moved.INSIDE
        self.assertFalse(self.held(f"cd {inside} && npm test", cwd=inside))
        self.assertFalse(self.held(f"cd {os.path.realpath(inside)} && npm test", cwd=inside))

    def test_one_that_may_reach_the_main_folder_holds_their_answer(self):
        self.moves(self.side)
        top, kept = self.main.project, machine.folder(self.main.project)
        beside = f"cat {self.side.project}.txt"  # a file of the main folder, its name begun as the worktree's
        named = (f"cd {top} && npm test", f"cat {top}/a.py", f"ls {kept}", beside, f"ls {self.side.project}-old")
        for command in ("cd ../../.. && npm test", "ls ..", *named):
            with self.subTest(command):
                self.assertTrue(self.held(command))

    def test_a_shell_elsewhere_below_the_main_folder_holds_it_as_before(self):
        self.moves(self.side)
        plain, other = self.main.project / "plain", self.main.project / "other"
        plain.mkdir()
        other.mkdir()
        self.main.git("init", "-q", str(other))  # a repository of its own is work of the project it lies in
        for shell in (self.main.project, plain, other, self.main.project / "gone"):
            with self.subTest(shell.name):
                self.assertTrue(self.held("npm test", cwd=shell))


if __name__ == "__main__":
    unittest.main()
