"""A step that changed nothing itself, as its work was written under another step: what the lenses found in that work
is told as it is, no lens reads as unread for the empty step, and the plan finishes once every row passed."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import unittest

import test_lens_told
from reviewed import FINDS, KEEPS, answers, ends, session_told, states, work
from routed import MODEL, Router
from scene import told_rows
from test_lens_told import FOUND, NONE, NOTHING, SCOPE, SENTENCE, answer, lines, ticked
from test_other_steps import FIND, KEEP, by_lines

from frameloop import hooks, lens, machine, router, words

ALL = lens.OFFERED
FIRST = ALL[0]
SHOWN = by_lines(("yes", [1]), ("yes", [2]))  # the empty step's rows, passed by the other one's change
WAY = next(act for state, act in words.NEXT_ACTS if state == f"not reviewed, {words.NO_WORK}")
OUT_OF_FORM = {"lines": [99], "sentence": SENTENCE}
UNREAD = f"not reviewed · {words.REVIEW_UNANSWERED}"
OWN = router.Named(MODEL, "high")


def every(said):
    """The line of each lens, all of them saying the same."""
    return [f"◦ {name} {said}" for name in ALL]


class NoChangeTests(unittest.TestCase):
    def found(self, **said):
        """What the review of the step with the change gives: its row passed, each lens found nothing but as said; no
        answer for one that is None, as it has a reviewer of its own."""
        held = {name: said.get(name, NOTHING) for name in ALL}
        return answer([("yes",)], **{name: each for name, each in held.items() if each is not None})

    def empty(self, scene, *said, commit=False):
        """The work of both steps written under the second, and the first declared done with no change of its own; the
        turn's end's block, what the session's next prompt says, and whether the plan is finished then."""
        answers(scene, *said)
        work(scene, FINDS, KEEP + FIND)
        if commit:
            scene.git("add", "-A")
            scene.git("commit", "-q", "-m", "Notes")
        scene.declare("", KEEPS)
        scene.done(KEEPS)
        return self.over(scene)

    def over(self, scene):
        self.out, block = ends(scene)
        self.block = told_rows(block)
        out = scene.hook("UserPromptSubmit", prompt="Made up.", **{hooks.ROOT: str(scene.project)})
        self.told = out.get("hookSpecificOutput", {}).get("additionalContext", "")
        return lines(block)

    def finished(self, scene):
        held = scene.where / machine.FINISHED
        return bool(held.exists() and json.loads(held.read_text("utf-8"))["plans"])

    def passed(self, scene):
        return set(states(scene).values()) == {"fulfilled"}

    def test_what_the_lenses_found_in_the_work_is_told_and_the_plan_is_finished(self):
        for commit in (False, True):
            with self.subTest("committed" if commit else "not committed"):
                scene = ticked(self, SCOPE, *ALL)
                self.assertEqual(self.empty(scene, self.found(), SHOWN, commit=commit), every(NONE))
                self.assertIn(f"frame-loop · {', '.join(ALL)} · {NONE}", self.told.split("\n"))
                self.assertNotIn(words.NO_WORK, self.told)
                self.assertNotIn(WAY, self.told)  # a step that passed is not to be made again
                self.assertTrue(self.passed(scene))
                self.assertTrue(self.finished(scene))
                self.assertNotIn("decision", self.out)

    def test_a_step_done_in_a_later_turn_says_it_changed_no_lines_and_no_more(self):
        scene = ticked(self, SCOPE, *ALL)
        answers(scene, self.found(), SHOWN)
        work(scene, FINDS, KEEP + FIND)
        self.assertEqual(self.over(scene), every(NONE))
        self.assertFalse(self.finished(scene))
        scene.declare("", KEEPS)
        scene.done(KEEPS)
        self.assertEqual(self.over(scene), every(words.NO_WORK))
        self.assertNotIn("not reviewed", self.told)
        self.assertNotIn(WAY, self.told)
        self.assertTrue(self.finished(scene))

    def test_a_finding_in_that_work_is_told_alone_for_its_lens_and_holds_the_turn_open(self):
        scene = ticked(self, SCOPE, *ALL)
        said = self.empty(scene, self.found(**{FIRST: FOUND}), SHOWN)
        self.assertEqual(said, [f"◦ {FIRST} «{SENTENCE}» · find.py:1", *every(NONE)[1:]])
        self.assertEqual(self.out["decision"], "block")
        self.assertFalse(self.finished(scene))  # its step may still be mended
        self.over(scene)
        self.assertTrue(self.finished(scene))

    def test_an_answer_out_of_form_still_reads_not_reviewed_and_keeps_the_plan_a_turn(self):
        scene = ticked(self, SCOPE, *ALL)
        said = self.empty(scene, self.found(**{FIRST: OUT_OF_FORM}), SHOWN)
        self.assertEqual(said, [f"◦ {FIRST} {UNREAD}", *every(NONE)[1:]])
        self.assertFalse(self.finished(scene))
        self.over(scene)
        self.assertTrue(self.finished(scene))

    def test_code_a_review_could_not_read_still_reads_not_reviewed(self):
        scene = ticked(self, SCOPE, *ALL)
        answers(scene, SHOWN)
        work(scene, FINDS, KEEP + FIND + f"token = 'ghp_{'a1B2' * 9}'\n")
        scene.declare("", KEEPS)
        scene.done(KEEPS)
        self.over(scene)
        self.assertIn("not reviewed", " ".join(self.block))
        self.assertNotIn(NONE, " ".join(self.block))
        self.assertFalse(self.finished(scene))

    def test_a_lens_with_a_reviewer_of_its_own_is_told_by_what_that_one_read(self):
        for once in (False, True):
            with self.subTest("asked once a step" if once else "asked at every version"):
                scene, stand_in = ticked(self, SCOPE, *ALL), Router(self)
                machine.set_reviewer(scene.where, OWN, name=FIRST, terms=lens.Terms(once=once))
                said = self.empty(scene, self.found(**{FIRST: None}), SHOWN)
                self.assertCountEqual(said, [f"◦ {FIRST} {NONE} · {MODEL} at high", *every(NONE)[1:]])
                self.assertEqual(len(stand_in.asked), 1)
                self.assertTrue(self.finished(scene))

    def test_an_empty_step_no_other_change_shows_stays_open_for_the_person(self):
        scene = ticked(self, SCOPE, *ALL)
        said = self.empty(scene, self.found(), by_lines(("no", [1]), ("no", [2])))
        self.assertEqual(said, every(NONE))
        self.assertEqual(states(scene)[KEEPS], "unreviewed")
        self.assertIn(f"! not reviewed {KEEPS} · {words.NO_WORK}", self.block)
        self.over(scene)
        self.assertFalse(self.finished(scene))

    def test_one_whose_lines_the_next_step_took_over_hides_nothing_either(self):
        scene = ticked(self, SCOPE, *ALL)
        answers(scene, self.found(), SHOWN)
        for said, text in ((KEEPS, KEEP), (FINDS, "ITEMS = []\n" + FIND)):
            scene.declare("", said)
            scene.write("app.py", text)
            scene.done(said)
        self.assertEqual(self.over(scene), every(NONE))
        self.assertTrue(self.passed(scene))
        self.assertTrue(self.finished(scene))

    def test_with_scope_off_a_plan_with_such_a_step_may_finish_as_any_other(self):
        scene = ticked(self, *ALL)
        self.assertEqual(self.empty(scene, answer(**dict.fromkeys(ALL, NOTHING))), every(NONE))
        self.assertEqual(set(states(scene).values()), {"skipped"})
        self.assertTrue(self.finished(scene))

    def test_with_scope_off_one_declared_done_by_itself_is_still_told_not_reviewed(self):
        scene = ticked(self, *ALL)
        answers(scene, answer(**dict.fromkeys(ALL, NOTHING)))
        work(scene, FINDS, KEEP + FIND)
        self.assertEqual(self.over(scene), every(NONE))
        scene.declare("", KEEPS)
        scene.done(KEEPS)
        self.assertEqual(self.over(scene), every(f"not reviewed · {words.NO_WORK}"))  # whose work it was is unknown
        self.assertIn(WAY, self.told)
        self.assertFalse(self.finished(scene))  # so its change can still be made
        self.over(scene)
        self.assertTrue(self.finished(scene))

    def test_code_that_was_not_there_to_read_is_told_before_lines_that_were_not_changed(self):
        for wrote, empty in ((FINDS, KEEPS), (KEEPS, FINDS)):  # whichever step the plan has first
            with self.subTest(wrote):
                scene = ticked(self, *ALL)
                scene.declare("", wrote)
                scene.write("tests/test_find.py", "assert True\n")
                scene.done(wrote)
                scene.declare("", empty)
                scene.done(empty)
                self.assertEqual(self.over(scene), every(words.REVIEW_NO_CODE))
                self.assertEqual(scene.calls(), [])

    def test_a_step_its_commands_alone_show_that_changed_nothing_lets_its_plan_finish(self):
        scene = test_lens_told.CommandsAloneTests.printed(self, SCOPE, FIRST)
        scene.declare("", "Each note is printed once.")
        scene.done("Each note is printed once.")
        self.assertEqual(self.over(scene), [f"◦ {FIRST} {words.NO_WORK}"])
        self.assertTrue(self.finished(scene))

    def test_with_the_check_off_since_such_a_plan_stays_finished(self):
        scene = ticked(self, SCOPE, *ALL)
        self.empty(scene, self.found(), SHOWN)
        machine.set_switch(scene.where, False)
        session_told(scene)
        self.assertTrue(self.finished(scene))


if __name__ == "__main__":
    unittest.main()
