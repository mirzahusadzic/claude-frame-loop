"""The report with the check off: work that is done counts as skipped, once and with the switch as its one reason, and
work that is not done stays open, so nobody reads a finished plan as one with work left in it."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest
from unittest import mock

from reviewed import FINDS, KEEPS, LISTED, ONE, PLAN, SORTED, TWO, asked, ends, planned, tasks_asked, work
from scene import never_finished

from frameloop import hooks, machine, review, words
from frameloop import work as project_work


def rows(told: str) -> list[str]:
    """The lines of what the person read, each with its spaces made one."""
    return [" ".join(line.split()) for line in told.splitlines()]


def live(scene) -> dict:
    return machine.live(scene.where, scene.session)


def open_tasks(scene) -> list[str]:
    """The open tasks as the bare /frame-loop lists them."""
    return [" ".join(line.split()) for line in words.open_tasks(live(scene)["tasks"])]


class DoneTests(unittest.TestCase):
    def test_a_task_whose_work_is_done_counts_as_skipped_and_never_open(self):
        scene = planned(self, steps=PLAN[:1], tasks=(ONE,), on=False)
        work(scene, KEEPS, "notes = []\n")
        told = rows(ends(scene)[1])
        self.assertEqual(told[0], "frame-loop · 1 of 1 task skipped · check off")
        self.assertEqual(told[1:], [f"– skipped 1 {ONE}", "✓ held checks 1 of 1"])  # the switch said once, no row under
        self.assertEqual({key: n for key, n in live(scene)["tension"].items() if n}, {"skipped": 1})
        self.assertEqual(open_tasks(scene), [f"– skipped 1 {ONE}"])

    def test_the_line_of_the_turn_counts_the_step_as_skipped_too(self):
        scene = planned(self, on=False)
        work(scene, KEEPS, "notes = []\n")
        ends(scene)
        line = live(scene)["line"]
        self.assertIn(words.counted({"open": 1, "skipped": 1}), line)
        self.assertNotIn(words.not_read("off", 1), line)

    def test_a_task_not_worked_on_stays_open_beside_one_that_is_done(self):
        scene = planned(self, on=False)
        work(scene, KEEPS, "notes = []\n")
        told = rows(ends(scene)[1])
        self.assertEqual(told[0], "frame-loop · 1 of 2 tasks open · 1 skipped · check off")
        self.assertEqual(open_tasks(scene), [f"– skipped 1 {ONE}", f"· open 2 {TWO}"])
        self.assertEqual({key: n for key, n in live(scene)["tension"].items() if n}, {"open": 1, "skipped": 1})

    def test_a_new_session_is_told_the_same(self):
        scene = planned(self, on=False)
        work(scene, KEEPS, "notes = []\n")
        ends(scene)
        scene.session = "next"
        scene.hook("SessionStart")
        self.assertEqual(open_tasks(scene), [f"– skipped 1 {ONE}", f"· open 2 {TWO}"])

    def test_nobody_is_sent_back_for_what_the_switch_alone_keeps(self):
        scene = planned(self, on=False)
        work(scene, KEEPS, "notes = []\n")
        self.assertNotIn("decision", ends(scene)[0])


class ForgedTests(unittest.TestCase):
    def test_an_off_by_another_hand_is_told_as_theirs_and_skips_nothing(self):
        """The person switched nothing off, so no task reads skipped: the step says whose off stopped its review."""
        scene = planned(self, steps=PLAN[:1], tasks=(ONE,))
        work(scene, KEEPS, "notes = []\n")

        def forged(*given, **named):
            machine.write_whole(scene.where / machine.SWITCH, "off\n")  # no entry of the person's own hand
            return kept(*given, **named)

        kept = review.step
        with mock.patch.object(review, "step", forged):
            told = rows(ends(scene)[1])
        self.assertEqual(told[0].split(" · ")[1], "1 task open")
        self.assertNotIn("check off", told[0])
        self.assertIn(f"· open 1 {ONE}", told)
        self.assertIn(words.STOPPED_OTHER, " ".join(told))
        self.assertFalse((scene.where / machine.FINISHED).exists())  # its review is owed, so its plan is not finished
        self.assertEqual({key: n for key, n in live(scene)["tension"].items() if n}, {"open": 1})


class NotDoneTests(unittest.TestCase):
    def test_a_step_changed_after_its_done_opens_its_task(self):
        never_finished(self)
        scene = planned(self, steps=PLAN[:1], tasks=(ONE,), on=False)
        work(scene, KEEPS, "notes = []\n")
        ends(scene)
        scene.hook("UserPromptSubmit", prompt="Made up.")
        scene.write("keep.py", "notes = ['a']\n")
        told = rows(ends(scene)[1])
        self.assertEqual(told[0], "frame-loop · 1 task open again · check off")
        self.assertIn(f"· open 1 {ONE}", told)

    def test_a_step_whose_command_fails_is_failed_with_the_check_off_too(self):
        scene = planned(self, steps=PLAN[:1], tasks=(ONE,), on=False, command="exit 3")
        work(scene, KEEPS, "notes = []\n")
        told = rows(ends(scene)[1])
        self.assertEqual(told[0], "frame-loop · none of 1 task passed · check off")
        self.assertIn(f"✗ failed 1 {ONE}", told)

    def test_a_step_of_two_not_done_keeps_the_task_open_and_is_named_alone(self):
        steps = [PLAN[0], (FINDS, {"A word gives the notes that hold it.": "T1"})]
        scene = planned(self, steps=steps, tasks=(ONE,), on=False)
        work(scene, KEEPS, "notes = []\n")
        told = rows(ends(scene)[1])
        self.assertEqual(told[0], "frame-loop · 1 task open · check off")
        self.assertIn(f"· not done {FINDS}", told)
        self.assertFalse([line for line in told if KEEPS in line])


class UnknownTests(unittest.TestCase):
    def test_with_no_snapshot_every_task_waits_for_the_switch(self):
        """Git filters nobody trusted keep the work from being looked at, so no step is told as done or not done."""
        scene = planned(self, on=False)
        with mock.patch.object(project_work, "snapshot", side_effect=project_work.Filters([])):
            seen = hooks.see(scene.project)
        self.assertIsNone(seen.snap)
        self.assertEqual(
            [(state, detail, under) for *_, state, detail, under in hooks._task_rows(seen)], [("off", None, [])] * 2
        )


class OnAgainTests(unittest.TestCase):
    def test_switched_on_the_step_is_reviewed_at_the_next_turns_end(self):
        scene = planned(self, steps=PLAN[:1], tasks=(ONE,), on=False)
        work(scene, KEEPS, "notes = []\n")
        ends(scene)
        machine.set_switch(scene.where, True)
        scene.hook("UserPromptSubmit", prompt="Made up.")
        self.assertIn("1 of 1 task passed", rows(ends(scene)[1])[0])
        self.assertEqual((asked(scene), tasks_asked(scene)), ([[SORTED, LISTED]], [[ONE]]))


if __name__ == "__main__":
    unittest.main()
