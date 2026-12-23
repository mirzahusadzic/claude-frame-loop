"""Files hidden under the person's own Git rules stay in the snapshot whatever the files beside them are called, and a
refusal by Git to say which are hidden is a snapshot that failed, never one with nothing hidden."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import os
import unittest
from unittest import mock

from scene import Scene

from frameloop import work

SIGNS = (":!odd.py", ":^odd.py", ":(glob)odd.py", ":(exclude)odd.py", ":odd.py", "-odd.py")  # what git reads as its own


def hiding(case, *names):
    """A project whose own rules hide every odd.py and notes.py, holding `names` and inner/notes.py."""
    scene = Scene(case)
    scene.write("shop.py")
    scene.commit()
    (scene.project / ".git/info/exclude").write_text("*odd.py\n*notes.py\n", "utf-8")
    for name in (*names, "inner/notes.py"):
        scene.write(name, "A = 1\n")
    return scene


def answering(code):
    """Git as it is, but with `code` as its answer to which paths are ignored."""
    ran = work._ran_git

    def git(args, *rest):
        return (code, b"") if args[0] == "check-ignore" else ran(args, *rest)

    return mock.patch.object(work, "_ran_git", side_effect=git)


class HiddenNamesTests(unittest.TestCase):
    def seen(self, scene):
        """The paths a change to the hidden inner/notes.py shows as changed."""
        before = work.snapshot(scene.project, scene.where)
        self.assertIn("inner/notes.py", work.hidden(scene.where, before))
        scene.write("inner/notes.py", "A = 2\n")
        return work.changed(scene.project, scene.where, before, work.snapshot(scene.project, scene.where))

    def test_a_change_to_a_hidden_file_is_seen_beside_names_git_reads_as_its_own_signs(self):
        scene = hiding(self, *SIGNS)
        self.assertEqual(self.seen(scene), ["inner/notes.py"])
        hidden = work.hidden(scene.where, work.snapshot(scene.project, scene.where))
        self.assertEqual(hidden, {*SIGNS, "inner/notes.py"})

    def test_a_tracked_file_whose_folder_became_a_link_leaves_the_hidden_ones_seen(self):
        scene = hiding(self)
        scene.write("logs/odd.py")
        scene.git("add", "-f", "logs/odd.py")
        scene.git("commit", "-qm", "Keep one all the same")
        (scene.project / "logs/odd.py").unlink()
        (scene.project / "logs").rmdir()
        try:
            os.symlink("inner", scene.project / "logs")
        except OSError as why:
            self.skipTest(f"no link here: {why}")
        self.assertEqual(self.seen(scene), ["inner/notes.py"])

    def test_a_refusal_by_git_fails_the_snapshot_and_no_match_does_not(self):
        scene = hiding(self)
        with answering(128), self.assertRaises(work.GitFailed):
            work.snapshot(scene.project, scene.where)
        with answering(1):
            self.assertEqual(work.hidden(scene.where, work.snapshot(scene.project, scene.where)), set())

    def test_a_refusal_by_git_is_told_at_the_turns_end(self):
        scene = hiding(self)
        scene.hook("UserPromptSubmit", prompt="Go on.")
        with answering(128):
            told = scene.ended()
        self.assertIn("Git", told)


if __name__ == "__main__":
    unittest.main()
