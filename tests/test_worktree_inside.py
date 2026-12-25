"""Another worktree of the project's own repository inside its folder, as Claude Code makes one, is no work of the
project; a submodule, a clone and another repository's worktree inside still count, each by its newest commit."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import os
import unittest

from desk import FIRST, Desk
from scene import Scene

from frameloop import work

INSIDE = ".claude/worktrees/one"


class WorktreeInsideTests(unittest.TestCase):
    def setUp(self):
        self.scene = scene = Scene(self)
        scene.write("notes.py", "first\n")
        scene.commit()

    def taken(self, project=None) -> str:
        return work.snapshot(project or self.scene.project, self.scene.where)

    def committed(self, inside):
        """A file written and committed in the repository inside, so its newest commit is another."""
        self.scene.write(f"{inside}/more.py", "second\n")
        self.scene.git("add", "more.py", cwd=self.scene.project / inside)
        self.scene.git("commit", "-q", "-m", "More", cwd=self.scene.project / inside)

    def test_a_worktree_made_inside_and_worked_in_changes_nothing_of_the_project(self):
        before = self.taken()
        self.scene.git("worktree", "add", "-q", INSIDE)
        self.assertEqual(self.taken(), before)
        self.committed(INSIDE)
        self.assertEqual(self.taken(), before)

    def test_one_the_projects_own_exclude_file_hides_changes_nothing_either(self):
        before = self.taken()
        self.scene.write(".git/info/exclude", "worktrees/\n")
        self.scene.git("worktree", "add", "-q", INSIDE)
        self.committed(INSIDE)
        self.assertEqual(self.taken(), before)

    def test_one_a_snapshot_before_held_is_taken_out_and_a_folder_it_took_the_place_of_too(self):
        self.scene.write("shelf/kept.py")
        self.scene.commit()
        self.taken()  # the tool's own index holds the folder's file from here
        self.scene.git("rm", "-r", "-q", "shelf")
        self.scene.git("worktree", "add", "-q", "shelf")
        self.assertEqual(self.scene.snapped("ls-tree", "-r", "--name-only", self.taken()).split(), ["notes.py"])

    def test_one_inside_a_project_that_is_a_worktree_itself_and_named_by_a_path_from_it(self):
        project = self.scene.project / "beside"
        self.scene.git("worktree", "add", "-q", "beside")
        before = self.taken(project)
        self.scene.git("worktree", "add", "-q", f"beside/{INSIDE}")
        link = project / INSIDE / ".git"
        named = link.read_text().split(": ", 1)[1].strip()
        link.write_text(f"gitdir: {os.path.relpath(named, os.path.realpath(link.parent))}\n")
        self.assertEqual(self.taken(project), before)

    def test_a_clone_a_submodule_and_another_repositorys_worktree_inside_still_count(self):
        outside = self.scene.project.parent / "outside"
        self.scene.git("clone", "-q", str(self.scene.project), str(outside))
        self.scene.git("clone", "-q", str(self.scene.project), "clone")
        self.scene.git("worktree", "add", "-q", str(self.scene.project / "theirs"), "-b", "theirs", cwd=outside)
        self.scene.git("-c", "protocol.file.allow=always", "submodule", "add", "-q", str(outside), "module")
        self.scene.git("clone", "-q", str(self.scene.project), "shaded/clone")
        self.scene.write(".git/info/exclude", "shaded/\n")
        for inside in ("clone", "theirs", "module", "shaded/clone"):
            with self.subTest(inside):
                before = self.taken()
                self.committed(inside)
                now = self.taken()
                self.assertEqual(work.changed(self.scene.project, self.scene.where, before, now), [inside])


class WorktreeMadeInATurnTests(unittest.TestCase):
    def test_a_worktree_a_session_makes_is_told_as_no_work_of_the_plan(self):
        desk = Desk(self, sessions=(FIRST,))
        begun = desk.begins(FIRST)
        desk.scene.git("worktree", "add", "-q", INSIDE)
        self.assertEqual(desk.ended(begun), "")
        self.assertNotIn(INSIDE, str(desk.ends(FIRST)))


if __name__ == "__main__":
    unittest.main()
