"""Another repository put where a tracked folder was is counted by its newest commit, whatever the tool's kept index
still holds of the folder, and one with no commit yet is counted too, so the snapshots, and the check with them, go
on."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import os
import unittest
from unittest import mock

from scene import Scene

from frameloop import work


def framed(case):
    """A project with a commit and a .frame folder, which every snapshot leaves out."""
    scene = Scene(case)
    scene.write("shop.py")
    scene.write(".frame/retired/old.json", "{}\n")
    return scene


class ReplacedFolderTests(unittest.TestCase):
    def replaced(self, committed: bool = True):
        """A project whose tracked vendor/ gave way to a repository of its own after a turn's end kept the index."""
        scene = framed(self)
        for name in ("vendor/one.py", "vendor/two/three.py"):
            scene.write(name)
        scene.commit()
        scene.ended()
        scene.git("rm", "-rq", "vendor")
        scene.write("vendor/theirs.py", "A = 1\n")
        vendor = scene.project / "vendor"
        scene.git("init", "-q", cwd=vendor)
        if committed:
            scene.git("add", "theirs.py", cwd=vendor)
            scene.git("commit", "-qm", "Theirs", cwd=vendor)
        return scene, vendor

    def entry(self, scene, tree) -> list:
        """What the snapshot holds at vendor/: its mode and its id."""
        mode, _, oid = scene.snapped("ls-tree", tree, "vendor").split("\t")[0].split()
        return [mode, oid]

    def test_the_repository_is_counted_by_its_newest_commit(self):
        scene, vendor = self.replaced()
        tree = work.snapshot(scene.project, scene.where)
        head = scene.git("rev-parse", "HEAD", cwd=vendor).strip()
        self.assertEqual(self.entry(scene, tree), [work.GITLINK, head])
        scene.write("vendor/theirs.py", "A = 2\n")
        scene.git("commit", "-qam", "Theirs again", cwd=vendor)
        after = work.snapshot(scene.project, scene.where)
        self.assertEqual(self.entry(scene, after)[1], scene.git("rev-parse", "HEAD", cwd=vendor).strip())
        self.assertEqual(work.changed(scene.project, scene.where, tree, after), ["vendor"])

    def test_a_repository_with_no_commit_yet_stands_too_and_its_first_commit_is_seen(self):
        for given in ("sha1", "sha256"):
            with self.subTest(given=given), mock.patch.dict(os.environ, {"GIT_DEFAULT_HASH": given}):
                scene, vendor = self.replaced(committed=False)
                tree = work.snapshot(scene.project, scene.where)
                self.assertEqual(self.entry(scene, tree)[0], work.GITLINK)
                scene.git("add", "theirs.py", cwd=vendor)
                scene.git("commit", "-qm", "Theirs", cwd=vendor)
                after = work.snapshot(scene.project, scene.where)
                self.assertEqual(work.changed(scene.project, scene.where, tree, after), ["vendor"])

    def test_a_new_repository_with_no_commit_at_the_top_of_a_project_stops_nothing(self):
        scene = framed(self)
        scene.write("lib/theirs.py")
        scene.git("init", "-q", cwd=scene.project / "lib")
        self.assertNotIn("Git", scene.ended())

    def test_the_turn_end_after_it_tells_no_failure(self):
        scene, _ = self.replaced()
        self.assertNotIn("Git", scene.ended())

    def test_a_repository_inside_a_folder_put_where_a_tracked_file_was_stands_too(self):
        scene = framed(self)
        scene.write("vendor")
        scene.commit()
        scene.ended()
        scene.git("rm", "-q", "vendor")
        scene.write("vendor/inner/theirs.py")
        scene.git("init", "-q", cwd=scene.project / "vendor/inner")
        tree = work.snapshot(scene.project, scene.where)
        held = scene.snapped("ls-tree", "-r", tree, "vendor").split()
        self.assertEqual((held[0], held[3]), (work.GITLINK, "vendor/inner"))


if __name__ == "__main__":
    unittest.main()
