"""A step declared done whose check has not run yet is told so, wherever a step's state is told: while its turn still
runs, while the turn's end runs its commands, and while it is reviewed. It never reads as not done, nor as if its done
had been lost."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import os
import unittest
from unittest import mock

from reviewed import FINDS, KEEPS, ONE, answers, planned, told, work

from frameloop import hooks, machine, review, words
from frameloop import work as work_

TO_RUN = words.BLOCK_TO_RUN


def status(scene) -> str:
    """Each step's line as the person's status gives it, and as a session is told it as it starts."""
    code, said = scene.by_hand("status")
    assert code == 0, said
    return said


def line_of(said: str, step: str) -> str:
    return next(line for line in said.splitlines() if step in line)


def tasks(scene) -> list:
    return scene.by_hand("line", scene.session)[1]["tasks"]


class CheckDueTests(unittest.TestCase):
    def test_a_step_done_says_its_check_is_still_to_run_while_its_turn_goes_on(self):
        scene = planned(self)
        self.assertIn(words.STATE_NOT_DONE, line_of(status(scene), KEEPS))
        work(scene, KEEPS, "notes = []\n")
        self.assertEqual(line_of(status(scene), KEEPS), f"- not read: {KEEPS} · {TO_RUN}")
        self.assertIn(words.STATE_NOT_DONE, line_of(status(scene), FINDS))  # the one nobody did

    def test_a_session_that_starts_meanwhile_is_told_so_too(self):
        scene = planned(self)
        work(scene, KEEPS, "notes = []\n")
        mine, scene.session = scene.session, "another-window"
        said = scene.hook("SessionStart", source="startup")["hookSpecificOutput"]["additionalContext"]
        self.assertEqual(line_of(said, KEEPS), f"- not read: {KEEPS} · {TO_RUN}")
        self.assertIn(f"not read, {TO_RUN}, or {words.BLOCK_DUE} → nothing", said)  # and that it has nothing to do
        scene.session = mine

    def test_it_says_so_while_the_check_reviews_it_and_then_what_came_of_it(self):
        scene, seen = planned(self), []
        work(scene, KEEPS, "notes = []\n")
        real = review.step

        def reviewed(*given, **named):
            with mock.patch.object(os, "getpid", return_value=os.getppid()):  # asked from another process
                seen.append(line_of(status(scene), KEEPS))
            return real(*given, **named)

        with mock.patch.object(review, "step", reviewed):
            scene.hook("Stop", stop_hook_active=False)
        self.assertEqual(seen, [f"- not read: {KEEPS} · {TO_RUN}"])
        self.assertTrue(line_of(status(scene), KEEPS).startswith("- passed: "))

    def test_one_done_again_after_a_change_is_not_told_as_open_again(self):
        scene = planned(self)
        work(scene, KEEPS, "notes = []\n")
        scene.hook("Stop", stop_hook_active=False)
        scene.hook("UserPromptSubmit", prompt="Mend it.")
        scene.declare("", KEEPS)
        scene.write("keep.py", "notes = list()\n")
        self.assertTrue(line_of(status(scene), KEEPS).startswith("- open again: "))  # not done again yet
        scene.done(KEEPS)
        self.assertEqual(line_of(status(scene), KEEPS), f"- not read: {KEEPS} · {TO_RUN}")

    def test_one_taken_up_again_after_its_done_is_not_done(self):
        scene = planned(self)
        work(scene, KEEPS, "notes = []\n")
        scene.declare("", KEEPS)
        self.assertIn(words.STATE_NOT_DONE, line_of(status(scene), KEEPS))

    def test_the_done_of_a_session_that_ended_with_its_turn_unfinished_waits_for_no_check(self):
        scene = planned(self)
        work(scene, KEEPS, "notes = []\n")
        scene.hook("SessionEnd", reason="other")
        self.assertIn(words.STATE_NOT_DONE, line_of(status(scene), KEEPS))

    def test_a_turns_end_that_died_with_its_session_before_its_work_was_kept_is_still_to_run(self):
        scene = planned(self)
        work(scene, KEEPS, "notes = []\n")
        machine.mark(scene.where, machine.BEHIND, scene.session, 2**22 + 1)  # its process is gone
        scene.hook("SessionEnd", reason="other")
        self.assertIn(TO_RUN, line_of(status(scene), KEEPS))  # the next turn's end of any session takes it

    def test_the_task_it_serves_says_it_to_the_person_as_soon_as_the_step_is_done(self):
        scene, due = planned(self), words.open_task(1, ONE, "open", TO_RUN, False)
        self.assertNotIn(due, tasks(scene))
        work(scene, KEEPS, "notes = []\n")
        self.assertIn(due, tasks(scene))  # in the turn that did it, with no other event since
        scene.hook("UserPromptSubmit", prompt="And the rest?")
        self.assertIn(due, tasks(scene))
        scene.declare("", FINDS)
        self.assertIn(due, tasks(scene))  # another step begun leaves it so
        scene.declare("", KEEPS)
        self.assertNotIn(due, tasks(scene))  # taken up again, it is not done

    def test_a_done_nobody_can_place_leaves_the_tasks_as_they_were(self):
        scene = planned(self)
        before = tasks(scene)
        with mock.patch.object(hooks, "see", side_effect=work_.GitFailed("gone")):
            work(scene, KEEPS, "notes = []\n")
        self.assertEqual(tasks(scene), before)

    def test_the_block_of_its_own_turn_tells_what_the_check_found(self):
        scene = planned(self)
        answers(scene, told(("no", "The order is lost."), ("yes",)))
        work(scene, KEEPS, "notes = []\n")
        out = scene.hook("Stop", stop_hook_active=False)
        self.assertNotIn(TO_RUN, out["reason"])
        self.assertIn("The order is lost.", out["reason"])

    def test_the_block_of_another_sessions_turn_says_so_of_it(self):
        scene = planned(self)
        work(scene, KEEPS, "notes = []\n")
        mine, scene.session = scene.session, "another-window"
        scene.hook("SessionStart", source="startup")
        scene.hook("UserPromptSubmit", prompt="Find them.")
        work(scene, FINDS, "def find(word):\n    return word\n")
        seen = hooks.see(scene.project)
        self.assertEqual(hooks._piece_state(seen, KEEPS, {}, {}), ("unread", TO_RUN))
        scene.session = mine

    def test_with_the_check_off_the_head_says_so_alone(self):
        scene = planned(self, on=False)
        work(scene, KEEPS, "notes = []\n")
        self.assertNotIn(TO_RUN, status(scene))

    def test_it_is_no_failure_of_the_check(self):
        self.assertFalse(words.failed_check(words.BLOCK_TO_RUN))


if __name__ == "__main__":
    unittest.main()
