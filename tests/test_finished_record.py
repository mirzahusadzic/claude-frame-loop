"""The record of finished plans: which plan is kept in it and when, what makes it count for nothing, and how it stands
with the check off."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import os
import unittest
from unittest import mock

import test_finished_stays_closed as closed
from reviewed import FINDS, KEEPS, ONE, SORTED, states
from scene import declared, entry, lay, on_item
from test_finished_stays_closed import COUNTED, approve, held

from frameloop import claims, finish, hooks, machine, watch, words


@unittest.skipIf(os.name == "nt", "the command is a POSIX shell's")
class RecordTests(unittest.TestCase):
    finished, stands = closed.FinishedTests.finished, closed.FinishedTests.stands

    def test_a_step_taken_up_again_before_the_plan_was_kept_stays_to_be_done(self):
        with mock.patch.object(
            finish, "note", return_value={}
        ):  # as where the watch's lock could not be had at that turn's end
            scene = self.finished()
        self.assertEqual(held(scene), {})
        scene.declare("", FINDS)  # in a turn no prompt began
        scene.hook("UserPromptSubmit", prompt="Go on.")
        self.assertEqual(held(scene), {})
        scene.write("find.py", "found = {}\n")
        self.assertEqual(states(scene)[FINDS], "opened")

    def test_a_plan_finished_before_this_release_is_kept_as_the_next_prompt_finds_it(self):
        with mock.patch.object(finish, "note", return_value={}):
            scene = self.finished()
        scene.hook("UserPromptSubmit", prompt="Go on.")
        self.assertEqual(len(held(scene)), 1)
        scene.write("keep.py", "nothing = None\n")
        self.stands(scene)

    def test_a_plan_brought_back_with_a_new_row_is_open_again(self):
        scene = self.finished()
        reason = {"words": "Count them as well.", "about": ONE}
        items = [
            declared("T1", ONE),
            entry("R11", SORTED, rests=[on_item("T1")]),
            entry("R19", COUNTED, rests=[on_item("T1")]),
        ]
        approve(scene, {**lay(items, [(KEEPS, ["R11", "R19"])]), "reason": reason})
        scene.hook("UserPromptSubmit", prompt="Go on.")
        self.assertEqual(states(scene)[ONE], "open")
        self.assertEqual(hooks.see(scene.project).tree.over, {})
        noted = scene.declare("", KEEPS)["hookSpecificOutput"]["additionalContext"]
        self.assertTrue(noted.startswith(words.carries_noted(KEEPS)))

    def test_what_another_hand_wrote_makes_no_plan_a_finished_one(self):
        scene = self.finished()
        path = scene.where / machine.FINISHED
        kept = path.read_text("utf-8")
        scene.write("keep.py", "nothing = None\n")
        self.assertEqual(states(scene)[ONE], "fulfilled")
        for text in (kept + "\n", "{", "[]", kept.replace('"version": 1', '"version": 2')):
            with self.subTest(text=text[:9]):
                path.write_text(text, "utf-8")
                self.assertEqual(states(scene)[ONE], "open")
        path.write_text(kept, "utf-8")
        self.assertEqual(states(scene)[ONE], "fulfilled")
        frame = scene.framed()  # and a row of it changed in the plan file is that plan no more
        frame["claims"][0]["words"] += "!"
        scene.frame(frame)
        self.assertEqual(hooks.see(scene.project).tree.over, {})

    def test_a_record_out_of_its_form_holds_no_plan(self):
        scene = self.finished()
        ((plan, kept),) = held(scene).items()
        wrong = [
            [],
            {},
            {**kept, "more": 1},
            {**kept, "added": None},
            {**kept, "on": 1},
            {**kept, "plan": None},
            {**kept, "rows": []},
        ]
        wrong += [{**kept, "rows": {"a": 1}}, {**kept, "steps": {"a": 1}}]
        for each in wrong:
            with self.subTest(held=str(each)[:40]):
                text = {"version": 1, "plans": {plan: each}}
                watch.kept(
                    scene.where,
                    (machine.FINISHED,),
                    lambda text=text: machine.keep_json(scene.where / machine.FINISHED, text),
                )
                self.assertEqual(hooks.see(scene.project).tree.over, {})

    def test_a_record_that_cannot_be_written_leaves_the_plan_to_the_next_event(self):
        with mock.patch.object(finish, "note", return_value={}):
            scene = self.finished()
        seen = hooks.see(scene.project)
        for raised in (OSError(28, "No space left on device"), machine.Locked()):
            with self.subTest(raised=type(raised).__name__):
                with mock.patch.object(finish.watch, "kept", side_effect=raised):
                    finish.note(seen, scene.session)
                self.assertEqual(held(scene), {})
        scene.hook("UserPromptSubmit", prompt="Go on.")
        self.assertEqual(len(held(scene)), 1)

    def test_with_the_check_off_it_stays_closed_until_the_check_is_on_again(self):
        scene = self.finished(on=False)
        self.assertEqual([each["on"] for each in held(scene).values()], [False])
        before = states(scene)
        scene.write("keep.py", "nothing = None\n")
        self.assertEqual(states(scene), before)
        self.assertEqual(hooks.finished(hooks.see(scene.project)), set(claims.plans(scene.framed())))
        scene.pressed("switch", "on")  # its steps were never reviewed, so they are owed that now
        self.assertEqual(hooks.see(scene.project).tree.over, {})
        self.assertEqual(states(scene)[ONE], "open")

    def test_one_that_passed_stays_closed_with_the_check_off_too(self):
        scene = self.finished()
        scene.pressed("switch", "off")
        scene.write("keep.py", "nothing = None\n")
        self.stands(scene)


if __name__ == "__main__":
    unittest.main()
