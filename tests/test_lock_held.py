"""The watch's lock held while a turn's end works, as by another window's approval or another session: a check behind
the prompt waits for it, and one that cannot record its snapshot leaves the history before it as it was, so the steps
it was told are done are read at the next turn's end, and nothing of it is an error."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest
from unittest import mock

import hold_lock
from reviewed import KEEPS, ends, planned, states, work

from frameloop import hold, machine, watch, words
from frameloop import work as work_

CODE = "def keep(notes):\n    return notes\n"


def impatient(patience, short):
    """The lock waited for these seconds in all by a check behind the prompt, and `short` at once by any other hook."""
    return mock.patch.multiple(machine, LOCK_SECONDS=short, PATIENT_SECONDS=patience, create=True)


def behind(scene):
    """The turn's end as the band runs it, behind the prompt: what the person is shown of it."""
    machine.mark(scene.where, machine.BEHIND, scene.session)
    return ends(scene)[1]


def head(scene):
    """The newest snapshot of the history, and whether it is as a hook's own write left it."""
    return work_.head(scene.where), watch.own(scene.where, machine.SNAPSHOTS, strict=True)


class LockHeldTests(unittest.TestCase):
    def setUp(self):
        self.scene = planned(self)

    def held_after_the_commands(self, seconds=30):
        """The lock taken by another as the commands have run, and held for so long; and the child that holds it."""
        real, children = hold.done, []

        def done(*args):
            held = real(*args)
            children.append(hold_lock.holder(self, self.scene.where, seconds=seconds))
            return held

        return mock.patch.object(hold, "done", side_effect=done), children

    def test_a_check_behind_the_prompt_waits_for_the_lock_and_records_what_it_did(self):
        work(self.scene, KEEPS, CODE)
        taken, _ = self.held_after_the_commands(seconds=0.5)
        with impatient(20, 0.05), taken:
            told = behind(self.scene)
        self.assertNotIn("failed (", told)
        self.assertTrue(head(self.scene)[1])
        self.assertEqual(states(self.scene)[KEEPS], "fulfilled")

    def test_a_check_that_cannot_record_leaves_the_history_and_the_next_turns_end_reads_its_step(self):
        before = head(self.scene)
        work(self.scene, KEEPS, CODE)
        taken, children = self.held_after_the_commands()
        with impatient(0.2, 0.05), taken:
            told = behind(self.scene)
        self.assertEqual(head(self.scene), before)  # the history before it, still the hooks' own
        self.assertNotIn("failed (", told)
        self.assertIn(f"{KEEPS} · {words.READING_LOCKED}", told)
        self.assertIn(words.locked(""), machine.logged(self.scene.where)[-1]["said"])
        self.assertEqual(self.scene.calls(), [])  # no review is paid for what no history holds

        children[0].kill()
        children[0].wait()
        told = self.scene.person(lambda: self.scene.write("README.md", "A list of notes, kept.\n"))
        self.assertNotIn(words.READING_LOCKED, told)
        self.assertEqual(states(self.scene)[KEEPS], "fulfilled")


if __name__ == "__main__":
    unittest.main()
