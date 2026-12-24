"""An approval whose writing failed is called off: nothing of it is finished later, and the next OK writes it whole.
One cut by the end of its process is finished by the next event, as ever."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import io
import json
import unittest
from contextlib import contextmanager
from unittest import mock

from scene import Scene, plan
from test_plans import command_plan, finished_frame, lefted

from frameloop import __main__ as command
from frameloop import approval, claims, hooks, machine, watch, words

PA = "The list keeps the order notes came in."
PB = "Notes leave as files."
B = "Notes can be exported."


class Killed(BaseException):
    """The end of the process in the middle of a write, which nothing of the tool's catches."""


def shown(scene, draft) -> tuple[str, str]:
    ref = scene.propose(draft, current=True)["id"]
    code, answer = scene.by_hand("show", ref)
    assert code == 0, answer
    return ref, answer["shown"]


def press(scene, ref: str, digest: str, *patches) -> tuple[int, dict]:
    """The person's OK in this process, so a write of it can be made to fail."""
    out = io.StringIO()
    with (
        mock.patch.object(command, "_project", return_value=(scene.project, None)),
        mock.patch.object(command, "_out", return_value=None),
        mock.patch.object(command.sys, "stdout", out),
    ):
        for patch in patches:
            patch.start()
        try:
            code = command.approve(ref, [0], digest)
        finally:
            for patch in patches:
                patch.stop()
    return code, json.loads(out.getvalue())


def failing(at: int, count: list):
    """Each write of a file counted, and the one numbered `at` made to fail before it writes anything."""

    def of(real):
        def write(*args, **more):
            count.append(args[0])
            if len(count) == at:
                raise OSError("no room left")
            return real(*args, **more)

        return write

    # a whole write goes through `write_after`, so each is counted once
    return [
        mock.patch.object(machine, name, side_effect=of(getattr(machine, name)))
        for name in ("write_after", "write_new")
    ]


def unwritable(path):
    """The writing of one file refused, as in a folder nobody may write in."""
    real = machine.write_after

    def write(at, *args, **more):
        if at == path:
            raise OSError("read-only")
        return real(at, *args, **more)

    return mock.patch.object(machine, "write_after", side_effect=write)


def with_a_finished_plan(test) -> Scene:
    scene = Scene(test)
    scene.frame(finished_frame(PA))
    scene.write("README.md")
    scene.commit()
    scene.approve("")
    return scene


def ticked(scene) -> bool:
    """Whether the frame as it stands is the person's, each row and check of it."""
    return set(claims.ticks("", scene.framed())) <= hooks.watch.trust(scene.where, take=False).ticks


class ApprovalFailedTests(unittest.TestCase):
    def test_a_first_plan_that_could_not_be_written_stays_unwritten_until_the_next_ok(self):
        scene = Scene(self)
        scene.write("README.md")
        scene.commit()
        ref, digest = shown(scene, plan())
        frame = scene.project / claims.file_of("")
        code, answer = press(scene, ref, digest, unwritable(frame))
        self.assertEqual((code, answer["said"]), (1, words.UNWRITTEN))
        self.assertFalse((scene.where / machine.JOURNAL).exists())
        self.assertFalse((scene.where / approval.FILE).exists())  # as before the press, so nothing is told of it

        told = json.dumps(scene.hook("UserPromptSubmit", prompt="Go on."), ensure_ascii=False)
        self.assertNotIn(words.foreign(approval.FILE, words.WHEN_SINCE), told)
        self.assertFalse(frame.exists())  # no press since, so nothing is approved

        code, answer = press(scene, ref, digest)
        self.assertEqual(code, 0, answer)
        scene.hook("UserPromptSubmit", prompt="And now.")
        self.assertTrue(ticked(scene))

    def test_a_write_that_fails_at_any_point_leaves_the_plan_before_as_it_was(self):
        scene, count = with_a_finished_plan(self), []
        before, word = scene.framed(), approval.read(scene.where)
        ref, digest = shown(scene, command_plan("Export", PB, "B1", B))
        for at in range(1, 20):  # one failure after another on the same plan, as nothing is left of any of them
            with self.subTest(at=at):
                count.clear()
                code, answer = press(scene, ref, digest, *failing(at, count))
                if len(count) < at:
                    break
                if scene.framed() != before:  # its files are written whole: only the watch's own record failed
                    self.assertEqual(code, 0, answer)
                    break
                self.assertEqual((code, answer["said"]), (1, words.UNWRITTEN))
                self.assertFalse((scene.where / machine.JOURNAL).exists())
                told = json.dumps(scene.hook("UserPromptSubmit", prompt="After the failure."), ensure_ascii=False)
                self.assertNotIn(words.foreign(approval.FILE, words.WHEN_SINCE), told)
                self.assertEqual((scene.framed(), approval.read(scene.where)), (before, word))
        self.assertGreater(at, 5)  # the journal, its seal, what left, its ticks, the frame and the word each failed
        scene.hook("UserPromptSubmit", prompt="After the OK that went through.")
        self.assertEqual([row["words"] for row in scene.framed()["claims"] if row["words"] in (PA, PB)], [PB])
        self.assertTrue(ticked(scene))
        self.assertEqual(len(lefted(scene)), 1)

    def test_a_frame_of_an_earlier_release_is_kept_once_over_two_presses(self):
        scene = Scene(self)
        scene.write("README.md")
        scene.commit()
        frame = scene.project / claims.file_of("")
        frame.parent.mkdir(parents=True)
        old = json.dumps({"version": 1, "claims": [], "holds": []}) + "\n"
        frame.write_text(old, "utf-8")
        ref, digest = shown(scene, plan())
        code, answer = press(scene, ref, digest, unwritable(frame))
        self.assertEqual((code, answer["said"]), (1, words.UNWRITTEN))
        self.assertEqual(frame.read_text("utf-8"), old)
        code, answer = press(scene, ref, digest)
        self.assertEqual(code, 0, answer)
        kept = [path.name for path in frame.parent.glob("frame-before-0.3*.json")]
        self.assertEqual(kept, [claims.EARLIER_ASIDE])
        self.assertIn(claims.EARLIER_ASIDE, answer["said"])

    def test_a_plan_written_whole_that_the_watch_could_not_record_is_told_approved_and_counts_next(self):
        scene = with_a_finished_plan(self)
        ref, digest = shown(scene, command_plan("Export", PB, "B1", B))
        frame, real = scene.project / claims.file_of(""), watch._write
        before = frame.read_bytes()

        def write(where, held):
            if frame.read_bytes() != before:
                raise OSError("no room left")
            return real(where, held)

        code, answer = press(scene, ref, digest, mock.patch.object(watch, "_write", side_effect=write))
        self.assertEqual(code, 0, answer)  # every file of it is written, so it is not told as nothing written
        self.assertEqual(answer["approved"], 1 + len(scene.framed()["holds"]) + len(scene.framed()["claims"]) - 1)
        self.assertTrue((scene.where / machine.JOURNAL).exists())
        scene.hook("UserPromptSubmit", prompt="Go on.")
        self.assertFalse((scene.where / machine.JOURNAL).exists())
        self.assertTrue(ticked(scene))

    def test_a_plan_whose_process_ended_midway_is_finished_by_the_next_event(self):
        scene = with_a_finished_plan(self)
        ref, digest = shown(scene, command_plan("Export", PB, "B1", B))
        frame, real = scene.project / claims.file_of(""), machine.write_after

        @contextmanager
        def write(path, *args, **more):
            with real(path, *args, **more):
                yield
                if path == frame:  # the word is written, and the frame not yet in its place
                    raise Killed()

        with self.assertRaises(Killed):
            press(scene, ref, digest, mock.patch.object(machine, "write_after", side_effect=write))
        self.assertTrue((scene.where / machine.JOURNAL).exists())
        scene.hook("UserPromptSubmit", prompt="After the crash.")
        self.assertFalse((scene.where / machine.JOURNAL).exists())
        self.assertIn(PB, [row["words"] for row in scene.framed()["claims"]])
        self.assertTrue(ticked(scene))


if __name__ == "__main__":
    unittest.main()
