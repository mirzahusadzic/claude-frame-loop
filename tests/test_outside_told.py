"""A file outside the plan keeps the plan from being told ready, and what git itself brought in, as a pull or a merge,
is nobody's work here: it is never told as changed for no task."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import os
import subprocess
import unittest

from reviewed import FINDS, KEEPS, ends, planned, work

from frameloop import words

WHO = {f"GIT_{who}_{what}": "made-up@localhost" for who in ("AUTHOR", "COMMITTER") for what in ("NAME", "EMAIL")}
NOT_LINKED = "weren’t linked to a task"


def git(folder, *said):
    subprocess.run(["git", *said], cwd=folder, check=True, capture_output=True, env={**os.environ, **WHO})


def shared(test):
    """A plan of two steps in a project whose first commit another folder has too, and that folder, one commit on."""
    scene = planned(test)
    git(scene.project, "commit", "-q", "--allow-empty", "-m", "base")
    ends(scene)
    far = scene.outside / "far"
    git(scene.outside, "clone", "-q", str(scene.project), str(far))
    (far / "pulled.py").write_text("PULLED = 1\n", "utf-8")
    git(far, "add", "-A")
    git(far, "commit", "-qm", "far")
    return scene, far


def pull(scene, far, *more):
    git(scene.project, "pull", "-q", "--no-rebase", "--no-edit", *more, str(far))


def turned(scene, change) -> str:
    """What the person reads of a turn whose one call makes this change."""
    scene.hook("UserPromptSubmit", prompt="Go on.")
    scene.call(change)
    return ends(scene)[1]


class ReadyTests(unittest.TestCase):
    def test_a_plan_with_a_file_outside_it_is_not_told_ready(self):
        scene = planned(self)
        work(scene, KEEPS, "notes = []\n")
        work(scene, FINDS, "found = []\n")
        ends(scene)
        self.assertIn(words.READY, scene.by_hand("status")[1])
        self.assertIn("1 file changed outside a task", turned(scene, lambda: scene.write("beside.py", "B = 2\n")))
        said = scene.by_hand("status")[1]
        self.assertIn("files outside the plan (beside.py)", said)
        self.assertNotIn("ready", said)
        start = scene.hook("SessionStart", source="startup")["hookSpecificOutput"]["additionalContext"]
        self.assertNotIn(words.READY, start)
        turned(scene, lambda: (scene.project / "beside.py").unlink())
        self.assertIn(words.READY, scene.by_hand("status")[1])  # put back as it was, nothing lies outside

    def test_the_turn_that_changed_it_is_not_told_ready_to_the_session_either(self):
        scene = planned(self)
        work(scene, KEEPS, "notes = []\n")
        work(scene, FINDS, "found = []\n")
        ends(scene)
        turned(scene, lambda: scene.write("beside.py", "B = 2\n"))
        told = scene.hook("UserPromptSubmit", prompt="Next.")["hookSpecificOutput"]["additionalContext"]
        self.assertNotIn(words.READY, told)


class BroughtTests(unittest.TestCase):
    def test_what_a_pull_brings_is_told_as_nobodys_work(self):
        scene, far = shared(self)
        self.assertNotIn(NOT_LINKED, turned(scene, lambda: pull(scene, far)))
        self.assertTrue((scene.project / "pulled.py").exists())

    def test_so_is_what_a_merge_brings_beside_a_commit_made_here(self):
        scene, far = shared(self)
        git(scene.project, "commit", "-q", "--allow-empty", "-m", "here")
        self.assertNotIn(NOT_LINKED, turned(scene, lambda: pull(scene, far)))

    def test_so_is_what_a_merge_still_open_brings(self):
        scene, far = shared(self)
        git(scene.project, "commit", "-q", "--allow-empty", "-m", "here")
        self.assertNotIn(NOT_LINKED, turned(scene, lambda: pull(scene, far, "--no-commit")))

    def test_so_is_what_the_person_pulled_between_two_turns(self):
        scene, far = shared(self)
        pull(scene, far)
        said = turned(scene, lambda: None)
        self.assertNotIn(NOT_LINKED, said)
        self.assertNotIn("outside a task", said)

    def test_a_file_changed_beside_the_pull_is_told_alone(self):
        scene, far = shared(self)

        def both():
            pull(scene, far)
            scene.write("own.py", "OWN = 1\n")

        self.assertIn(f"1 file’s changes {NOT_LINKED}", turned(scene, both))

    def test_a_pulled_file_changed_again_here_is_told(self):
        scene, far = shared(self)

        def both():
            pull(scene, far)
            scene.write("pulled.py", "PULLED = 2\n")

        self.assertIn(f"1 file’s changes {NOT_LINKED}", turned(scene, both))

    def test_a_file_committed_here_is_told(self):
        scene, _ = shared(self)

        def commit():
            scene.write("own.py", "OWN = 1\n")
            git(scene.project, "add", "-A")
            git(scene.project, "commit", "-qm", "own")

        self.assertIn(f"1 file’s changes {NOT_LINKED}", turned(scene, commit))


if __name__ == "__main__":
    unittest.main()
