"""What stands beside the watch's lock held by another: a prompt that cannot record its snapshot, one passed by
another's as it is made, a history another hand broke while a check ran, and the waits themselves."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import time
import unittest
from unittest import mock

import hold_lock
from reviewed import KEEPS, ends, planned, states, work
from test_lock_held import CODE, head, impatient

from frameloop import hooks, machine, words
from frameloop import work as work_


class BesideTheLockTests(unittest.TestCase):
    def setUp(self):
        self.scene = planned(self)

    def test_a_prompt_that_cannot_record_leaves_the_history_and_its_turn_is_read_all_the_same(self):
        before = head(self.scene)
        child = hold_lock.holder(self, self.scene.where)
        with impatient(0.2, 0.05):
            self.scene.hook("UserPromptSubmit", prompt="Keep them in order.")
        self.assertEqual(head(self.scene), before)
        child.kill()
        child.wait()
        work(self.scene, KEEPS, CODE)
        self.assertNotIn("failed (", ends(self.scene)[1])
        self.assertEqual(states(self.scene)[KEEPS], "fulfilled")

    def test_a_snapshot_made_while_another_becomes_the_newest_is_made_again_after_it(self):
        scene, real, others = self.scene, work_.mark, []

        def mark(project, where, tree, kind, session, *rest, **more):
            made = real(project, where, tree, kind, session, *rest, **more)
            if not others:  # another session's prompt, past its wait for the mark's own lock
                others.append(None)
                others[0] = hooks._mark(project, where, tree, "prompt", "another-session")
            return made

        with mock.patch.object(work_, "mark", side_effect=mark), mock.patch.object(hooks, "MARK_SECONDS", 0.1):
            scene.hook("UserPromptSubmit", prompt="And find them.")
        newest = work_.chain(scene.project, scene.where).snaps[-2:]
        self.assertEqual([snap.session for snap in newest], ["another-session", scene.session])
        self.assertEqual(newest[0].commit, others[0])

    def test_a_step_done_as_another_hand_breaks_the_history_is_due_at_the_next_turns_end_and_no_error(self):
        scene, real = self.scene, hooks._mark
        work(scene, KEEPS, CODE)

        def mark(*args, **more):
            made = real(*args, **more)
            machine.write_whole(scene.where / machine.SNAPSHOTS, "0" * 40 + "\n")
            return made

        with mock.patch.object(hooks, "_mark", side_effect=mark):
            told = ends(scene)[1]
        self.assertNotIn("failed (", told)
        self.assertIn(f"{KEEPS} · {words.BLOCK_DUE}", told)
        self.assertEqual(scene.calls(), [])

    def test_a_step_done_while_the_lock_was_held_a_moment_is_due_and_no_check_reads_failed(self):
        scene, real = self.scene, hooks._mark
        work(scene, KEEPS, CODE)

        def mark(*args, **more):
            child = hold_lock.holder(self, scene.where)
            made = real(*args, **more)
            child.kill()
            child.wait()
            return made

        with impatient(0.2, 0.05), mock.patch.object(hooks, "_mark", side_effect=mark):
            told = ends(scene)[1]
        self.assertIn(f"{KEEPS} · {words.BLOCK_DUE}", told)
        shown = json.loads((scene.where / "live" / f"{scene.session}.json").read_text("utf-8"))
        self.assertIsNone(shown.get("alert"))  # the band names no failure, as the turn goes on
        self.assertTrue(machine.logged(scene.where)[-1]["owed"])

    def test_the_waits_of_one_event_share_its_patience_and_the_bands_line_never_waits_it(self):
        hold_lock.holder(self, self.scene.where)

        def took(ask) -> float:
            started = time.monotonic()
            ask()
            return time.monotonic() - started

        def wait():
            with self.assertRaises(machine.Locked), machine._locked(self.scene.where):
                self.fail("the lock is another's")

        with impatient(0.6, 0.1):
            machine.patient(machine.PATIENT_SECONDS)
            self.addCleanup(machine.patient, 0)
            line = took(lambda: machine.set_now(self.scene.where, self.scene.session, {"said": "made up"}))
            first, second = took(wait), took(wait)
        self.assertLess(line, 0.5)
        self.assertGreaterEqual(first, 0.6)
        self.assertLess(second, 0.5)


if __name__ == "__main__":
    unittest.main()
