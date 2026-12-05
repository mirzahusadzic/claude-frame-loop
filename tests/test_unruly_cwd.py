"""A session's Stop from a folder that is not the started project: its turn still ends there."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import tempfile
import unittest
from pathlib import Path

import launch
from scene import C, Scene, passing, shop, shown

from frameloop import machine, words, work

RUN = Path(__file__).resolve().parent.parent / "hooks" / "run.sh"


def _unruly_stop(test, cwd, other=None):
    """The shop started and one turn ended in the project, a change, then Stop from `cwd`: the turn still ends in
    the started project, told normally with a turn row logged and a turn snapshot chained."""
    scene = shop(Scene(test), holds=passing(C))
    scene.hook("SessionStart")
    scene.hook("UserPromptSubmit", prompt="Made up.")
    scene.hook("Stop", stop_hook_active=False)
    scene.write("limits/count.py", "changed\n")
    turns_before = [
        row for row in machine.logged(scene.where) if row.get("event") == "turn" and row.get("session") == scene.session
    ]
    snaps_before = [
        snap
        for snap in work.chain(scene.project, scene.where).snaps
        if snap.kind == "turn" and snap.session == scene.session
    ]
    other_turns = [row for row in machine.logged(other.where) if row.get("event") == "turn"] if other else []
    other_snaps = [snap for snap in work.chain(other.project, other.where).snaps] if other else []
    event = {"hook_event_name": "Stop", "cwd": str(cwd), "session_id": scene.session, "stop_hook_active": False}
    done = launch.run(RUN, input=json.dumps(event), capture_output=True, text=True, cwd=scene.project)
    test.assertEqual(done.returncode, 0, done.stderr)
    out = json.loads(done.stdout) if done.stdout.strip() else {}
    test.assertTrue(out, "the turn's end from elsewhere still answers")
    said = json.dumps(out)
    test.assertNotIn(words.NOT_GIT, said)
    test.assertNotIn(words.NO_GIT, said)
    test.assertTrue(shown(out).startswith(words.BLOCK_NAME), shown(out))
    turns = [
        row for row in machine.logged(scene.where) if row.get("event") == "turn" and row.get("session") == scene.session
    ]
    test.assertGreater(len(turns), len(turns_before), "the turn was logged in the started project")
    snaps = [
        snap
        for snap in work.chain(scene.project, scene.where).snaps
        if snap.kind == "turn" and snap.session == scene.session
    ]
    test.assertGreater(len(snaps), len(snaps_before), "the turn's snapshot joined the started project's chain")
    if other is not None:
        test.assertEqual([row for row in machine.logged(other.where) if row.get("event") == "turn"], other_turns)
        test.assertEqual([snap for snap in work.chain(other.project, other.where).snaps], other_snaps)


class UnrulyCwdTests(unittest.TestCase):
    def test_stop_from_another_repository_ends_the_started_projects_turn(self):
        other = Scene(self)
        other.write("x.txt")
        other.commit()
        _unruly_stop(self, other.project, other)

    def test_stop_from_a_plain_folder_with_no_git_ends_the_started_projects_turn(self):
        held = tempfile.TemporaryDirectory(prefix="plain-")
        self.addCleanup(held.cleanup)
        _unruly_stop(self, Path(held.name))

    def test_stop_from_a_removed_folder_ends_the_started_projects_turn(self):
        gone = Path(tempfile.mkdtemp(prefix="gone-"))
        gone.rmdir()  # the test's own empty folder, so the hook starts from one that is gone: nothing recursive
        self.addCleanup(lambda: gone.rmdir() if gone.is_dir() else None)
        _unruly_stop(self, gone)


if __name__ == "__main__":
    unittest.main()
