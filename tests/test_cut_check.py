"""A check cut short as its session closed: the next turn's end of any session in the project checks that work, cut
before its commit or while it read."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import subprocess
import unittest
from unittest import mock

from test_judged import P, tasked

from frameloop import claims, hooks, machine, steps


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
        self.assertEqual(standing(scene), "fulfilled")  # its commands held and its step was reviewed
        self.assertFalse((scene.where / machine.BEHIND / f"{cut}.json").exists())

    def test_a_check_cut_while_it_reviewed_is_owed_to_another_sessions_turns_end(self):
        scene, handle = tasked(self)
        worked(scene, handle)
        with mock.patch.object(hooks, "_own_pid", return_value=dead_pid()):
            with mock.patch.object(steps, "turn", side_effect=KeyboardInterrupt):
                with self.assertRaises(KeyboardInterrupt):  # the session closed while it reviewed
                    scene.hook("Stop", stop_hook_active=False)
        self.assertNotEqual(standing(scene), "fulfilled")
        later_turn(scene)
        self.assertEqual(standing(scene), "fulfilled")

    def test_a_replayed_check_reviews_nothing_while_the_later_sessions_prompt_waits(self):
        scene, handle = tasked(self)
        worked(scene, handle)
        machine.mark(scene.where, machine.BEHIND, scene.session, dead_pid())
        waiting = []
        real = steps.turn

        def reviews(*args, **kwargs):  # whether the later session's prompt still waits as the reviews begin
            waiting.append(machine.marked(scene.where, machine.BEHIND, "later-session", hooks.STOP_SECONDS + 60))
            return real(*args, **kwargs)

        with mock.patch.object(steps, "turn", side_effect=reviews):
            later_turn(scene)
        self.assertTrue(waiting)
        self.assertFalse(any(waiting))  # its prompt waits for commands and commits, never for a review
        self.assertEqual(standing(scene), "fulfilled")  # the cut work reviewed by the later session's own check

    def test_a_turns_end_still_reading_owes_nothing_to_another(self):
        rows = [
            {"event": "turn", "session": "a", "owed": []},
            {"event": "ended", "session": "b", "owed": [["", "x"]], "pid": dead_pid()},
            {"event": "ended", "session": "c", "owed": [["", "y"]], "pid": machine.os.getpid()},  # still reads
            {"event": "ended", "session": "d", "owed": [["", "z"]], "pid": dead_pid()},
            {"event": "turn", "session": "d", "owed": [], "ended": True},  # ended in full after all
        ]
        self.assertEqual(steps.owed_of(rows), {("", "x")})
        taken = [
            {"event": "ended", "session": "b", "owed": [["", "x"]], "pid": dead_pid()},
            {"event": "ended", "session": "e", "owed": [["", "x"]], "pid": machine.os.getpid(), "took": ["b"]},
            {"event": "turn", "session": "e", "owed": [], "ended": True},  # it read them, and owes nothing
        ]
        self.assertEqual(steps.owed_of(taken), set())


class LeftBehindTests(unittest.TestCase):
    def test_a_check_cut_while_it_reviewed_is_owed_to_its_own_session_alone(self):
        rows = [
            {"event": "turn", "session": "a", "owed": [["", "t"]]},
            {"event": "ended", "session": "a", "owed": [["", "x"]], "pid": dead_pid()},
            {"event": "ended", "session": "b", "owed": [["", "y"]], "pid": dead_pid()},
        ]
        self.assertEqual(steps.owed_to(rows, "a"), {("", "t"), ("", "x")})
        self.assertEqual(steps.owed_to(rows, "b"), {("", "y")})  # the last turn's end was another session's

    def test_no_folder_of_marks_leaves_nothing_behind(self):
        scene, _ = tasked(self)
        self.assertEqual(machine.left_behind(scene.where, "no-such-kind", scene.session), [])

    def test_a_mark_unread_or_out_of_form_or_still_owned_is_never_taken(self):
        scene, _ = tasked(self)
        folder = scene.where / machine.BEHIND
        folder.mkdir(exist_ok=True)
        (folder / "torn.json").write_text("{", encoding="utf-8")  # not read
        (folder / "listed.json").write_text("[1]\n", encoding="utf-8")  # no time
        (folder / "untimed.json").write_text('{"pid": 1}\n', encoding="utf-8")
        machine.mark(scene.where, machine.BEHIND, "living", machine.os.getpid())  # its process still runs
        machine.mark(scene.where, machine.BEHIND, "gone", dead_pid())
        self.assertEqual(machine.left_behind(scene.where, machine.BEHIND, scene.session), ["gone"])

    def test_a_replay_that_fails_takes_its_mark_out_and_lets_the_turns_end_go_on(self):
        scene, _ = tasked(self)
        with mock.patch.object(hooks, "_stop", side_effect=RuntimeError("cut")):
            hooks._replay(scene.project, scene.where, "cut-session")
        self.assertFalse((scene.where / machine.BEHIND / "cut-session.json").exists())


if __name__ == "__main__":
    unittest.main()
