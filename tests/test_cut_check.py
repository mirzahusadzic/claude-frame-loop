"""A check cut short as its session closed: the next turn's end of any session in the project checks that work, cut
before its commit or while it read."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import subprocess
import unittest
from unittest import mock

from test_judged import P, tasked

from frameloop import claims, hooks, machine, reading


def dead_pid() -> int:
    """The id of a process that has ended."""
    child = subprocess.Popen(["true"])
    child.wait()
    return child.pid


def worked(scene, handle) -> None:
    """A prompt, the piece P carried, a change and its done, with no turn's end yet."""
    scene.hook("UserPromptSubmit", prompt="Go.")
    scene.shell(f": frame-loop carries {handle}", call="c-1")
    scene.write("list.py", "notes = sorted(notes)\n")
    scene.shell(f": frame-loop done {handle}", call="c-2")


def standing(scene, said=P) -> str:
    seen = hooks.see(scene.project)
    row = next(each for each in seen.tree.frames[""]["claims"] if each["words"] == said)
    return seen.shown[("", claims.row_id("", row))].tension


def later_turn(scene) -> None:
    """Another session's prompt and its turn's end, run behind the prompt as the band runs it."""
    scene.session = "later-session"
    scene.hook("UserPromptSubmit", prompt="Later.")
    machine.mark(scene.where, machine.BEHIND, scene.session)  # the band's pass-on: due now
    scene.hook("Stop", stop_hook_active=False)


class CutTests(unittest.TestCase):
    def test_a_check_cut_before_its_commit_runs_at_another_sessions_turns_end(self):
        scene, handle = tasked(self)
        worked(scene, handle)
        cut = scene.session
        machine.mark(scene.where, machine.BEHIND, cut, dead_pid())  # its band's child died with the session
        self.assertNotEqual(standing(scene), "fulfilled")
        later_turn(scene)
        self.assertEqual(standing(scene), "fulfilled")  # its commands held and its rows were read
        self.assertFalse((scene.where / machine.BEHIND / f"{cut}.json").exists())

    def test_a_check_cut_while_it_read_is_owed_to_another_sessions_turns_end(self):
        scene, handle = tasked(self)
        worked(scene, handle)
        with mock.patch.object(hooks, "_reader_pid", return_value=dead_pid()):
            with mock.patch.object(reading, "turn", side_effect=KeyboardInterrupt):
                with self.assertRaises(KeyboardInterrupt):  # the session closed while it read
                    scene.hook("Stop", stop_hook_active=False)
        self.assertNotEqual(standing(scene), "fulfilled")
        later_turn(scene)
        self.assertEqual(standing(scene), "fulfilled")

    def test_a_turns_end_still_reading_owes_nothing_to_another(self):
        rows = [
            {"event": "turn", "session": "a", "owed": []},
            {"event": "ended", "session": "b", "owed": [["", "x"]], "pid": dead_pid()},
            {"event": "ended", "session": "c", "owed": [["", "y"]], "pid": machine.os.getpid()},  # still reads
            {"event": "ended", "session": "d", "owed": [["", "z"]], "pid": dead_pid()},
            {"event": "turn", "session": "d", "owed": [], "ended": True},  # ended in full after all
        ]
        self.assertEqual(reading.owed_of(rows), {("", "x")})
        taken = [
            {"event": "ended", "session": "b", "owed": [["", "x"]], "pid": dead_pid()},
            {"event": "ended", "session": "e", "owed": [["", "x"]], "pid": machine.os.getpid(), "took": ["b"]},
            {"event": "turn", "session": "e", "owed": [], "ended": True},  # it read them, and owes nothing
        ]
        self.assertEqual(reading.owed_of(taken), set())


if __name__ == "__main__":
    unittest.main()
