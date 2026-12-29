"""An OK whose answer never came is known by what was saved of it: approved with what the approval would have said, not
written and never to be, or not known yet. Its writer writes nothing once the time the picker gave it is over, so what
is found then stays so."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import contextlib
import io
import json
import os
import threading
import time
import unittest
from contextlib import contextmanager
from unittest import mock

from reviewed import FINDS, KEEPS
from reviewed import work as worked
from scene import Scene, never_finished
from test_approval_failed import PB, B, Killed, press, shown, with_a_finished_plan
from test_close_queued import FOUND, KEPT, TOLD, close, states
from test_close_queued import approved as planned
from test_plans import command_plan
from test_settled_by_you import asks, silent

from frameloop import __main__ as command
from frameloop import approval, claims, machine, proposal, watch, words, work

NOTHING = {"written": [], "approved": 0}


def tried(ref, digest, until):
    """The one attempt an OK over the only item of a plan is."""
    return command._try(ref, ([0], digest, None, None, until))


def word_of(scene) -> str:
    """The person's word as the band holds it before their OK."""
    return json.dumps(machine.copies(scene.where))


HAD = 20.0  # the seconds an OK has here, as one of the picker's has proposal.OK_SECONDS


def asked(scene, ref, digest, until, ticked="0", given="", had=HAD, after=1.0) -> tuple[int, dict]:
    """What the picker asks where an OK that `had` its seconds gave no answer, `after` the time it had: in this process,
    with the clock moved there, so no test waits for it."""
    argv = ["approved", ref, "--ticked", ticked, "--shown", digest, "--until", repr(until)]
    out, clock = io.StringIO(), time.time
    ahead = until + after - clock()
    with (
        mock.patch.object(command, "_project", return_value=(scene.project, None)),
        mock.patch.object(proposal, "OK_SECONDS", had),
        mock.patch.object(machine, "LOCK_SECONDS", 0.1),  # where it is held it stays so
        mock.patch.object(command.sys, "stdin", mock.Mock(buffer=io.BytesIO(given.encode("utf-8")))),
        mock.patch("time.time", side_effect=lambda: clock() + ahead),
        contextlib.redirect_stdout(out),
    ):
        code = command.main(argv)
    return code, json.loads(out.getvalue())


UNKNOWN = (1, {**NOTHING, "unknown": True})
UNWRITTEN = (1, {**NOTHING, "unwritten": True, "said": words.UNWRITTEN_IN_TIME})


class LateApprovalTests(unittest.TestCase):
    def given(self, scene, ref, digest, ticked="0") -> tuple[float, dict]:
        """An OK written in its time, whose answer the picker never had."""
        until = time.time() + HAD
        code, answer = scene.by_hand("approve", ref, "--ticked", ticked, "--shown", digest, "--until", repr(until))
        self.assertEqual(code, 0, answer)
        return until, answer

    def test_one_saved_is_told_as_the_approval_would_have_told_it(self):
        scene = with_a_finished_plan(self)
        ref, digest = shown(scene, command_plan("Export", PB, "B1", B))
        before = word_of(scene)
        until, answer = self.given(scene, ref, digest)
        code, late = asked(scene, ref, digest, until, given=before)
        self.assertEqual((code, late), (0, {**answer, "written": late["written"]}))
        self.assertEqual(sorted(late["written"]), sorted(answer["written"]))
        self.assertIn("1 finished plan retired", late["said"])

    def test_it_is_told_with_its_word_though_another_window_put_the_copies_back(self):
        scene = with_a_finished_plan(self)
        ref, digest = shown(scene, command_plan("Export", PB, "B1", B))
        before = word_of(scene)
        until, answer = self.given(scene, ref, digest)
        self.assertEqual(scene.by_hand("look", given=before)[0], 0)
        self.assertNotEqual(machine.copies(scene.where), answer["word"])
        word = asked(scene, ref, digest, until, given=before)[1]["word"]
        self.assertEqual(approval.parse(word[approval.FILE]), approval.parse(answer["word"][approval.FILE]))
        self.assertEqual(scene.by_hand("look", given=json.dumps(word))[1]["restored"], [approval.FILE])
        # nor does it move a word that holds the approval already
        held = json.dumps(answer["word"])
        self.assertEqual(asked(scene, ref, digest, until, given=held)[1]["word"], answer["word"])

    def test_a_writer_that_comes_late_writes_nothing_and_never_will(self):
        scene = with_a_finished_plan(self)
        ref, digest = shown(scene, command_plan("Export", PB, "B1", B))
        frame, before = scene.framed(), machine.copies(scene.where)
        until, answers = time.time() + 0.5, []

        def written():
            argv = ("--ticked", "0", "--shown", digest, "--until", repr(until))
            answers.append(scene.by_hand("approve", ref, *argv))

        writer = threading.Thread(target=written)
        with machine._locked(scene.where):  # a hook's write holds it past the time the OK had
            writer.start()
            time.sleep(0.6)
            self.assertEqual(asked(scene, ref, digest, until), UNKNOWN)  # and as long as it does, nobody knows
        writer.join()
        self.assertEqual(answers[0][0], 1, answers)
        self.assertEqual(asked(scene, ref, digest, until, had=0.5), UNWRITTEN)
        self.assertEqual((scene.framed(), machine.copies(scene.where)), (frame, before))

    def test_before_its_time_is_over_nobody_says_what_became_of_it(self):
        scene = with_a_finished_plan(self)
        ref, digest = shown(scene, command_plan("Export", PB, "B1", B))
        self.assertEqual(asked(scene, ref, digest, time.time(), after=-0.1), UNKNOWN)

    def test_where_the_lock_cannot_be_opened_nobody_knows_either(self):
        scene = with_a_finished_plan(self)
        ref, digest = shown(scene, command_plan("Export", PB, "B1", B))
        lock = scene.where / machine.LOCK
        lock.chmod(0o400)
        self.addCleanup(lock.chmod, 0o600)
        self.assertEqual(asked(scene, ref, digest, time.time()), UNKNOWN)

    def test_one_cut_short_is_finished_first(self):
        scene = with_a_finished_plan(self)
        ref, digest = shown(scene, command_plan("Export", PB, "B1", B))
        before, until = word_of(scene), time.time() + HAD
        frame, real = scene.project / claims.file_of(""), machine.write_after

        @contextmanager
        def write(path, *args, **more):
            with real(path, *args, **more):
                yield
                if path == frame:  # the word is written, and the frame not yet in its place
                    raise Killed()

        with watch.no_later(tried(ref, digest, until)), self.assertRaises(Killed):
            press(scene, ref, digest, mock.patch.object(machine, "write_after", side_effect=write))
        self.assertNotIn(PB, [row["words"] for row in scene.framed()["claims"]])
        code, answer = asked(scene, ref, digest, until, given=before)
        self.assertEqual(code, 0, answer)
        self.assertIn(PB, [row["words"] for row in scene.framed()["claims"]])
        self.assertEqual(answer["word"], machine.copies(scene.where))

    def test_one_cut_before_anything_was_sealed_is_not_written(self):
        scene = with_a_finished_plan(self)
        ref, digest = shown(scene, command_plan("Export", PB, "B1", B))
        frame, until = scene.framed(), time.time() + HAD
        cut = mock.patch.object(proposal, "_seal_journal", side_effect=Killed)
        with watch.no_later(tried(ref, digest, until)), self.assertRaises(Killed):
            press(scene, ref, digest, cut)
        self.assertEqual(asked(scene, ref, digest, until), UNWRITTEN)
        self.assertEqual(scene.framed(), frame)
        self.assertFalse((scene.where / machine.JOURNAL).exists())

    def test_an_attempt_is_known_by_its_time_and_by_each_answer(self):
        scene, *_ = silent(self)
        worked(scene, FINDS, "found = []\n")
        scene.hook("Stop", stop_hook_active=False)
        ref = scene.by_hand("line", scene.session)[1]["asks"]
        digest = scene.by_hand("show", ref)[1]["shown"]
        until, _ = self.given(scene, ref, digest, "1")
        self.assertEqual(asked(scene, ref, digest, until, "1")[0], 0)
        for other, ticked in ((until, "0"), (until, "0,1"), (until - 0.001, "1")):
            self.assertEqual(asked(scene, ref, digest, other, ticked), UNWRITTEN, (other, ticked))

    def test_with_the_chain_begun_again_neither_the_plan_there_nor_its_absence_tells(self):
        never_finished(self)
        scene = Scene(self)
        ref, digest = shown(scene, command_plan("Export", PB, "B1", B))
        until, _ = self.given(scene, ref, digest)
        (scene.where / machine.WATCH).unlink()
        self.assertEqual(asked(scene, ref, digest, until), UNKNOWN)  # approved, and by which attempt nobody knows
        scene.hook("UserPromptSubmit", prompt="Go on.")  # a chain of its own from here on
        self.assertEqual(asked(scene, ref, digest, until), UNKNOWN)
        for path in (scene.where / "approved.json", scene.project / claims.file_of("")):
            held = path.read_bytes()
            path.unlink()
            self.assertEqual(asked(scene, ref, digest, until), UNKNOWN, path.name)  # gone, not never written
            path.write_bytes(held)

    def test_another_attempt_at_a_plan_that_stands_is_not_taken_for_it(self):
        never_finished(self)
        scene = Scene(self)
        ref, digest = shown(scene, command_plan("Export", PB, "B1", B))
        until, _ = self.given(scene, ref, digest)
        other = until - 0.001
        self.assertEqual(asked(scene, ref, digest, other, had=600), UNKNOWN)  # in a chain younger than that one
        (scene.where / machine.WATCH).unlink()
        self.assertEqual(asked(scene, ref, digest, other), UNKNOWN)
        # both files last written before that attempt began: it wrote neither, whatever stands in them
        for path in (scene.where / "approved.json", scene.project / claims.file_of("")):
            os.utime(path, (other - HAD - 1, other - HAD - 1))
        self.assertEqual(asked(scene, ref, digest, other), UNWRITTEN)

    def test_a_close_is_told_as_a_close(self):
        scene = planned(self)
        ref = close(scene, FOUND, TOLD)
        digest = scene.by_hand("show", ref)[1]["shown"]
        self.assertEqual(asked(scene, ref, digest, time.time(), "0,1,2,3", had=0), UNWRITTEN)
        until, answer = self.given(scene, ref, digest, "0,1,2,3")
        code, late = asked(scene, ref, digest, until, "0,1,2,3")
        self.assertEqual((code, late["said"], late["counted"]), (0, answer["said"], answer["counted"]))
        (scene.where / machine.WATCH).unlink()
        self.assertEqual(asked(scene, ref, digest, until, "0,1,2,3"), UNKNOWN)
        self.assertEqual((states(scene)[FOUND], states(scene)[KEPT]), ("rest", "open"))

    def test_a_proposal_that_reads_otherwise_now_was_written_only_where_the_hand_says_so(self):
        never_finished(self)
        scene = Scene(self)
        ref, digest = shown(scene, command_plan("Export", PB, "B1", B))
        until, _ = self.given(scene, ref, digest)
        (scene.where / machine.PROPOSALS / f"{ref}.json").unlink()
        code, late = asked(scene, ref, digest, until)
        self.assertEqual(code, 0, late)
        self.assertIn("1 task", late["said"])
        self.assertEqual(asked(scene, ref, digest, until - 0.001), UNWRITTEN)

    def test_answers_on_steps_are_told_as_they_are_kept(self):
        scene, *_ = silent(self)
        worked(scene, FINDS, "found = []\n")
        scene.hook("Stop", stop_hook_active=False)
        self.assertEqual([said for said, *_ in asks(scene)], [KEEPS, FINDS])
        ref = scene.by_hand("line", scene.session)[1]["asks"]
        digest = scene.by_hand("show", ref)[1]["shown"]
        for ticked in ("", "1"):
            self.assertEqual(asked(scene, ref, digest, time.time(), ticked, had=0), UNWRITTEN, ticked)
        before = word_of(scene)
        until, answer = self.given(scene, ref, digest, "1")
        code, late = asked(scene, ref, digest, until, "1", given=before)
        self.assertEqual((code, late["said"], late["word"]), (0, answer["said"], answer["word"]))
        self.assertIn(f"1  {KEEPS} · left open", late["said"])
        self.assertIn(f"2  {FINDS} · accepted without a review", late["said"])

    def test_an_answer_about_a_step_that_changed_is_told_as_not_used_here_too(self):
        scene, *_ = silent(self)
        worked(scene, FINDS, "found = []\n")
        scene.hook("Stop", stop_hook_active=False)
        ref = scene.by_hand("line", scene.session)[1]["asks"]
        digest = scene.by_hand("show", ref)[1]["shown"]
        scene.write("keep.py", "notes = list()\n")  # after the picker asked about its step
        until, answer = self.given(scene, ref, digest, "0,1")
        code, late = asked(scene, ref, digest, until, "0,1")
        self.assertEqual((code, late["said"]), (0, answer["said"]))
        self.assertIn(f"1  {KEEPS} · changed after the question · answer not used", late["said"])

    def test_answers_that_were_all_no_are_found_too(self):
        scene, *_ = silent(self)
        ref = scene.by_hand("line", scene.session)[1]["asks"]
        digest = scene.by_hand("show", ref)[1]["shown"]
        until, answer = self.given(scene, ref, digest, "")
        code, late = asked(scene, ref, digest, until, "")
        self.assertEqual((code, late["said"]), (0, answer["said"]))
        with machine._locked(scene.where):
            self.assertEqual(asked(scene, ref, digest, until, ""), UNKNOWN)

    def test_only_an_approval_that_broke_says_so_beside_its_reason(self):
        said = {"said": words.failed("OSError", "command")}
        git = {"said": words.git_failed("fatal: no such commit")}
        plan = ["1", "--ticked", "0", "--shown", "a" * 64]
        later = [*plan, "--until", repr(time.time())]
        for argv, error, answer in (
            (["approve", *later], OSError(), {**said, "broke": True}),
            (["approve", *plan], work.GitFailed("fatal: no such commit"), git),  # asked before anything is written
            (["approve", *plan], work.Filters(), {"said": words.FILTERS_UNTRUSTED}),
            (["approved", *later], OSError(), said),  # nothing found out, so it is asked again
            (["where"], OSError(), said),
            (["show", "1"], OSError(), said),
            (["switch", "on"], OSError(), said),
        ):
            with (
                self.subTest(argv=argv[:2], error=type(error).__name__),
                mock.patch.object(command, "_project", side_effect=error),
                mock.patch.object(command.sys, "stdin", mock.Mock(buffer=io.BytesIO(b""))),
                contextlib.redirect_stdout(io.StringIO()) as out,
            ):
                self.assertEqual((command.main(argv), json.loads(out.getvalue())), (1, answer))

    def test_it_is_asked_in_its_form_alone(self):
        scene = with_a_finished_plan(self)
        ref, digest = shown(scene, command_plan("Export", PB, "B1", B))
        for argv in (("--ticked", "0", "--shown", digest), ("--ticked", "0", "--until", "1.0")):
            self.assertNotEqual(scene.by_hand("approved", ref, *argv)[0], 0)
        nobody = ("--ticked", "0", "--shown", digest, "--until", "nan")
        self.assertNotEqual(scene.by_hand("approved", ref, *nobody)[0], 0)
        self.assertIn(
            words.NOT_GIT,
            scene.by_hand("approved", ref, "--ticked", "0", "--shown", digest, "--until", "1", cwd=scene.outside)[1][
                "said"
            ],
        )


if __name__ == "__main__":
    unittest.main()
