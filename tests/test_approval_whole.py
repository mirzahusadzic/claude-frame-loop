"""An approval is read again under its lock, and its writes are whole or none."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import hashlib
import io
import json
import threading
import unittest
from unittest import mock

from scene import Scene, plan
from test_footprint import work_on
from test_plans import approve, command_plan, finished_frame, handle, lefted

from frameloop import __main__ as command
from frameloop import approval, claims, hooks, machine, proposal, words

B = "Notes can be exported."
PA = "The list keeps the order notes came in."
PB = "Notes leave as files."


def journal_form():
    """A journal in the form the approval writes, before any of its files have moved."""
    return {
        "version": 1,
        "id": "a" * 16,
        "at": 0.0,
        "files": [
            {
                "scope": "machine",
                "name": approval.FILE,
                "mode": "whole",
                "before": None,
                "after": approval.text_of((), {}),
            },
            {
                "scope": "project",
                "name": claims.file_of(""),
                "mode": "whole",
                "before": None,
                "after": json.dumps(claims.empty_pieces(""), indent=1) + "\n",
            },
        ],
        "aside": None,
        "wrote": [approval.FILE, claims.file_of("")],
        "ticked": [],
        "sets": {},
        "unticked": [],
    }


class ApprovalWholeTests(unittest.TestCase):
    def test_a_plan_a_stop_opens_while_an_approval_waits_is_not_retired(self):
        scene = Scene(self)
        approve(scene, command_plan("Count", PA, "A1", "The command passes."))
        machine.set_switch(scene.where, True)
        scene.hook("UserPromptSubmit", prompt="The check is on.")
        named = handle(scene, PA)
        work_on(scene, {"count.py": "count = 1\n"}, f"carries {named}", f"done {named}")
        old = claims.plan_of(scene.row("", PA))
        self.assertIn(old, hooks.finished(hooks.see(scene.project)))

        waiting = scene.propose(command_plan("Export", PB, "B1", B), current=True)["id"]
        code, shown = scene.by_hand("show", waiting)
        self.assertEqual(code, 0, shown)
        waited, release, answers = threading.Event(), threading.Event(), []
        real = proposal.tick

        def paused(*args, **more):
            waited.set()
            release.wait()
            return real(*args, **more)

        def press():
            answers.append(command.approve(waiting, [0], shown["shown"]))

        out = io.StringIO()
        with (
            mock.patch.object(command, "_project", return_value=(scene.project, None)),
            mock.patch.object(command, "_out", return_value=None),
            mock.patch.object(command.proposal, "tick", side_effect=paused),
            mock.patch.object(command.sys, "stdout", out),
        ):
            pressing = threading.Thread(target=press)
            pressing.start()
            waited.wait()
            try:
                work_on(scene, {"count.py": "count = 2\n"}, f"carries {named}")
                self.assertNotIn(old, hooks.finished(hooks.see(scene.project)))
            finally:
                release.set()
                pressing.join()

        self.assertEqual(answers, [0])
        answer = json.loads(out.getvalue())
        self.assertIsNone(answer["retired"])
        self.assertEqual(scene.lefted(), [])
        self.assertIn(PA, [row["words"] for row in scene.framed()["claims"]])

    def test_a_journal_not_in_form_writes_nothing(self):
        scene = Scene(self)
        scene.write("README.md")
        scene.commit()
        machine.folders(scene.where)
        (scene.where / machine.JOURNAL).write_text("{", "utf-8")
        before = (approval.read(scene.where), claims.load(scene.project))

        scene.hook("UserPromptSubmit", prompt="After a bad journal.")

        self.assertFalse((scene.where / machine.JOURNAL).exists())
        self.assertEqual((approval.read(scene.where), claims.load(scene.project)), before)

    def test_the_journal_refuses_a_form_it_did_not_write(self):
        scene = Scene(self)
        scene.write("README.md")
        scene.commit()
        machine.folders(scene.where)
        cases = {}
        cases["version"] = {"version": 1}
        cases["file"] = {**journal_form(), "files": [{}]}
        cases["approved"] = {**journal_form(), "files": [journal_form()["files"][1]]}
        cases["frame"] = {**journal_form(), "files": [journal_form()["files"][0]]}
        cases["wrote"] = {**journal_form(), "wrote": ["elsewhere.json"]}
        cases["sets"] = {**journal_form(), "sets": {"": {}}}
        cases["aside"] = {**journal_form(), "aside": {"path": claims.file_of(""), "name": "../aside"}}
        for name, held in cases.items():
            with self.subTest(name=name):
                machine.write_whole(scene.where / machine.JOURNAL, json.dumps(held) + "\n")
                found, digest = proposal.journal(scene.where)
                self.assertEqual(found, {})
                self.assertTrue(digest)

        with mock.patch.object(machine, "mine", side_effect=OSError("cut short")):
            self.assertEqual(proposal.journal(scene.where), ({}, ""))
            self.assertFalse(proposal.finish_journal(scene.where, scene.project, journal_form()))
        with mock.patch.object(claims, "plain_bytes", side_effect=OSError("cut short")):
            with self.assertRaises(OSError):
                proposal._journal_entry(
                    scene.where, scene.project, scene.where / approval.FILE, "machine", "whole", "text"
                )
        with mock.patch.object(machine, "remove", side_effect=OSError("cut short")):
            proposal.drop_journal(scene.where)

    def test_a_journal_is_sealed_only_into_a_sound_watch(self):
        scene = Scene(self)
        machine.folders(scene.where)
        machine.write_whole(scene.where / machine.JOURNAL, "journal\n")
        proposal._seal_journal(scene.where, "a" * 16, 0.0)
        self.assertTrue((scene.where / machine.WATCH).exists())

        broken = Scene(self)
        machine.folders(broken.where)
        machine.write_whole(broken.where / machine.JOURNAL, "journal\n")
        machine.write_whole(broken.where / machine.WATCH, "{")
        with self.assertRaises(machine.Locked):
            proposal._seal_journal(broken.where, "b" * 16, 0.0)

    def test_retired_ticks_can_still_be_written_alone(self):
        scene = Scene(self)
        held = finished_frame(PA)
        ticked = set(claims.ticks("", held))
        self.assertTrue(
            proposal._retired_ticks(scene.where, {"A": held}, [("A", "A.json", "text")], ticked, writes=None)
        )
        self.assertTrue((scene.where / machine.RETIRED / "A.json").exists())

    def test_a_finished_journal_keeps_one_earlier_frame_aside(self):
        scene = Scene(self)
        frame = scene.project / claims.file_of("")
        frame.parent.mkdir(parents=True)
        old = "old frame\n"
        frame.write_text(old, "utf-8")
        before = hashlib.sha256(old.encode("utf-8")).hexdigest()
        held = journal_form()
        held["files"][1]["before"] = before
        held["files"][1]["after"] = "new frame\n"
        held["aside"] = {"path": claims.file_of(""), "name": claims.EARLIER_ASIDE, "before": before}

        self.assertTrue(proposal.finish_journal(scene.where, scene.project, held))
        aside = frame.with_name(claims.EARLIER_ASIDE)
        self.assertEqual(aside.read_text("utf-8"), old)
        self.assertTrue(proposal.finish_journal(scene.where, scene.project, held))
        self.assertEqual([path.name for path in frame.parent.glob("frame-before-0.3*.json")], [aside.name])
        self.assertFalse(proposal._aside_taken(scene.project, held["aside"], None))
        (frame.parent / "frame-before-0.3-2.json").mkdir()
        self.assertTrue(proposal._aside_taken(scene.project, held["aside"], before))
        self.assertFalse(proposal._aside_taken(scene.project, held["aside"], "0" * 64))
        with mock.patch.object(machine, "names", side_effect=OSError("cut short")):
            self.assertFalse(proposal._aside_taken(scene.project, held["aside"], before))

    def test_a_journal_moved_by_another_hand_writes_nothing(self):
        scene = Scene(self)
        scene.frame(finished_frame(PA))
        scene.write("README.md")
        scene.commit()
        scene.approve("")
        kept = scene.propose(command_plan("Export", PB, "B1", B), current=True)
        code, shown = scene.by_hand("show", kept["id"])
        self.assertEqual(code, 0, shown)
        real = machine.write_whole
        target = scene.where / approval.FILE

        def write(path, text, *args, **more):
            result = real(path, text, *args, **more)
            if path == target:
                raise OSError("cut short")
            return result

        with (
            mock.patch.object(command, "_project", return_value=(scene.project, None)),
            mock.patch.object(command, "_out", return_value=None),
            mock.patch.object(machine, "write_whole", side_effect=write),
            mock.patch.object(command.sys, "stdout", io.StringIO()),
        ):
            self.assertEqual(command.approve(kept["id"], [0], shown["shown"]), 1)
        self.assertTrue((scene.where / machine.JOURNAL).exists())
        scene.frame(finished_frame("A task another hand wrote."))
        before = (scene.project / claims.file_of("")).read_bytes()

        scene.hook("UserPromptSubmit", prompt="After another hand moved the frame.")

        self.assertFalse((scene.where / machine.JOURNAL).exists())
        self.assertEqual((scene.project / claims.file_of("")).read_bytes(), before)

    def test_a_first_approval_cut_at_its_word_or_frame_finishes_whole(self):
        for place in ("machine", "project"):
            with self.subTest(place=place):
                scene = Scene(self)
                scene.write("README.md")
                scene.commit()
                kept = scene.propose(plan(), current=True)
                code, shown = scene.by_hand("show", kept["id"])
                self.assertEqual(code, 0, shown)
                real = machine.write_whole
                target = scene.where / approval.FILE if place == "machine" else scene.project / claims.file_of("")

                def write(path, text, *args, real=real, target=target, **more):
                    result = real(path, text, *args, **more)
                    if path == target:
                        raise OSError("cut short")
                    return result

                out = io.StringIO()
                with (
                    mock.patch.object(command, "_project", return_value=(scene.project, None)),
                    mock.patch.object(command, "_out", return_value=None),
                    mock.patch.object(machine, "write_whole", side_effect=write),
                    mock.patch.object(command.sys, "stdout", out),
                ):
                    code = command.approve(kept["id"], [0], shown["shown"])
                self.assertEqual(code, 1)
                self.assertEqual(json.loads(out.getvalue())["said"], words.UNWRITTEN)
                self.assertTrue((scene.where / machine.JOURNAL).exists())
                if place == "machine":
                    self.assertFalse((scene.project / claims.file_of("")).exists())

                scene.hook("UserPromptSubmit", prompt="After the cut.")
                self.assertFalse((scene.where / machine.JOURNAL).exists())
                self.assertEqual(claims.load(scene.project).faults, {})
                self.assertIsNone(approval.read(scene.where).fault)
                self.assertLessEqual(
                    set(claims.ticks("", scene.framed())), hooks.watch.trust(scene.where, take=False).ticks
                )

    def test_a_cut_after_every_approval_write_is_whole_at_the_next_event(self):
        def waiting(scene):
            kept = scene.propose(command_plan("Export", PB, "B1", B), current=True)
            code, shown = scene.by_hand("show", kept["id"])
            self.assertEqual(code, 0, shown)
            return kept["id"], shown["shown"]

        def press(scene, ref, shown, cut=None, writes=None):
            real_whole, real_new, count = machine.write_whole, machine.write_new, [0]

            def wrote(real):
                def write(*args, **more):
                    result = real(*args, **more)
                    count[0] += 1
                    if writes is not None:
                        writes.append(count[0])
                    if count[0] == cut:
                        raise OSError("cut short")
                    return result

                return write

            out = io.StringIO()
            with (
                mock.patch.object(command, "_project", return_value=(scene.project, None)),
                mock.patch.object(command, "_out", return_value=None),
                mock.patch.object(machine, "write_whole", side_effect=wrote(real_whole)),
                mock.patch.object(machine, "write_new", side_effect=wrote(real_new)),
                mock.patch.object(command.sys, "stdout", out),
            ):
                code = command.approve(ref, [0], shown)
            return code, json.loads(out.getvalue()), list(writes or [])

        def ready(test):
            scene = Scene(test)
            scene.frame(finished_frame(PA))
            scene.write("README.md")
            scene.commit()
            scene.approve("")
            tree = claims.load(scene.project)
            old = set(claims.ticks("", tree.frames[""]))
            ref, shown = waiting(scene)
            return scene, ref, shown, old

        scene, ref, shown, old = ready(self)
        writes = []
        code, answer, _ = press(scene, ref, shown, writes=writes)
        self.assertEqual(code, 0, answer)
        self.assertFalse((scene.where / machine.JOURNAL).exists())
        self.assertTrue(writes)

        for cut in range(1, writes[-1] + 1):
            with self.subTest(cut=cut):
                scene, ref, shown, old = ready(self)
                code, answer, _ = press(scene, ref, shown, cut)
                self.assertEqual(code, 1, answer)
                self.assertEqual(answer["said"], words.UNWRITTEN)
                self.assertTrue((scene.where / machine.JOURNAL).exists())
                scene.hook("UserPromptSubmit", prompt="After the cut.")
                self.assertFalse((scene.where / machine.JOURNAL).exists())
                if cut == 1:  # the journal was not yet sealed in the watch, so nothing had begun
                    self.assertFalse(lefted(scene))
                    self.assertIn(PA, [row["words"] for row in scene.framed()["claims"]])
                    self.assertNotIn(PB, [row["words"] for row in scene.framed()["claims"]])
                    self.assertFalse(set(claims.ticks("", scene.framed())) - old)
                    continue
                self.assertEqual(len(lefted(scene)), 1)
                self.assertNotIn(PA, [row["words"] for row in scene.framed()["claims"]])
                self.assertIn(PB, [row["words"] for row in scene.framed()["claims"]])
                now = set(claims.ticks("", scene.framed()))
                self.assertTrue(now)
                self.assertFalse(now & old)
                self.assertLessEqual(now, approval.approved(scene.where))
                self.assertLessEqual(now, hooks.watch.trust(scene.where, take=False).ticks)


if __name__ == "__main__":
    unittest.main()
