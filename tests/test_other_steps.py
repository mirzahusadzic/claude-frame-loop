"""What a step's own change does not show is looked for in the other finished steps of its plan: in one more call at the
same turn's end, which passes a row only on a line of another step, and only while that step stays as it was read."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import unittest
from unittest import mock

from reviewed import (
    FINDS,
    HITS,
    KEEPS,
    LISTED,
    ONE,
    SORTED,
    TWO,
    answers,
    asked,
    ends,
    planned,
    requests,
    states,
    told,
    work,
)
from scene import by_command, declared, entry, lay, never_finished, on_item
from test_closed_row import closed
from test_footprint import chain
from test_judged import plan_of, row_id
from test_review_record import run

from frameloop import lens, machine, review, router, wider, words
from frameloop import work as git

KEEP, FIND = "NOTES = []\n", "def find(word):\n    return listed(word)\n"
ALONE, MISSED = "It only adds a list.", "Nothing in either file lists a note."


def by_lines(*rows):
    """A review's whole answer, a (verdict, the lines it names) a row."""
    said = told(*((verdict, "It is so.") for verdict, _ in rows))
    for each, (_, lines) in zip(said["structured_output"]["items"].values(), rows):
        each["lines"] = list(lines)
    return said


def sent(call):
    return json.loads(call["stdin"])


class Both(unittest.TestCase):
    def both(self, *said, keep=KEEP, find=FIND):
        """Both steps done in one turn, their reviews answered as said, call after call."""
        scene = planned(self)
        answers(scene, *said)
        work(scene, KEEPS, keep)
        work(scene, FINDS, find)
        return scene, ends(scene)


class OtherStepsTests(Both):
    def test_a_row_its_own_change_does_not_show_passes_by_a_line_of_another_step(self):
        scene, (out, shown) = self.both(
            told(("yes", "So."), ("no", "It only adds a list.")), "yes", by_lines(("yes", [3]))
        )
        self.assertEqual(asked(scene), [[SORTED, LISTED], [HITS], [LISTED]])
        last = requests(scene)[-1]
        self.assertEqual(last["task"], KEEPS)
        self.assertIn("[1] +NOTES = []", last["patch"])
        self.assertIn("[2] +def find(word):", last["patch"])  # numbered on through both steps' changes
        self.assertEqual({states(scene)[said] for said in (ONE, TWO, KEEPS, FINDS)}, {"fulfilled"})
        self.assertNotIn("decision", out)
        self.assertNotIn("It only adds a list.", shown)

    def test_a_yes_that_rests_on_its_own_lines_alone_changes_no_answer(self):
        scene, (out, shown) = self.both(
            told(("yes", "So."), ("no", "It only adds a list.")), "yes", by_lines(("yes", [1]))
        )
        self.assertEqual(len(asked(scene)), 3)
        self.assertEqual((out["decision"], states(scene)[KEEPS]), ("block", "open"))
        self.assertIn("It only adds a list.", shown)

    def test_a_step_with_no_change_of_its_own_passes_by_the_step_that_made_it_so(self):
        scene = planned(self)
        answers(scene, "yes", by_lines(("yes", [1]), ("yes", [2])))
        scene.declare("", KEEPS)
        scene.done(KEEPS)
        work(scene, FINDS, KEEP + FIND)
        out, _ = ends(scene)
        self.assertEqual(asked(scene), [[HITS], [SORTED, LISTED]])  # no call for its own change, as it has none
        self.assertEqual((states(scene)[KEEPS], out.get("decision")), ("fulfilled", None))

    def test_a_step_with_no_change_that_nothing_shows_stays_not_reviewed(self):
        scene = planned(self)
        answers(scene, "yes", by_lines(("no", []), ("yes", [2])))
        scene.declare("", KEEPS)
        scene.done(KEEPS)
        work(scene, FINDS, KEEP + FIND)
        _, shown = ends(scene)
        self.assertIn(words.NO_WORK, shown)
        self.assertEqual(states(scene)[KEEPS], "unreviewed")

    def test_a_row_that_passed_so_is_reviewed_again_once_that_step_changes(self):
        never_finished(self)
        scene, _ = self.both(told(("yes", "So."), ("no", "It only adds a list.")), "yes", by_lines(("yes", [3])))
        scene.hook("UserPromptSubmit", prompt="Made up.")
        scene.declare("", FINDS)
        scene.write("find.py", "def find(word):\n    return []\n")
        ends(scene)
        self.assertEqual(states(scene)[KEEPS], "unread")  # its check is still to come: the other step is not done
        self.assertEqual(len(asked(scene)), 3)
        answers(scene, "yes", told(("no", MISSED)))
        scene.hook("UserPromptSubmit", prompt="Made up.")
        scene.declare("", FINDS)
        scene.done(FINDS)
        _, shown = ends(scene)
        self.assertEqual(asked(scene)[3:], [[HITS], [LISTED]])
        self.assertEqual(states(scene)[KEEPS], "open")
        self.assertIn(MISSED, shown)

    def test_a_step_done_later_is_looked_in_and_nothing_is_asked_twice(self):
        scene = planned(self)
        answers(scene, told(("yes", "So."), ("no", "It only adds a list.")), "yes", by_lines(("yes", [3])))
        work(scene, KEEPS, KEEP)
        ends(scene)
        self.assertEqual(len(asked(scene)), 1)  # no other step is done yet
        scene.hook("UserPromptSubmit", prompt="Made up.")
        work(scene, FINDS, FIND)
        ends(scene)
        self.assertEqual(asked(scene)[1:], [[HITS], [LISTED]])
        self.assertEqual(states(scene)[KEEPS], "fulfilled")
        scene.hook("UserPromptSubmit", prompt="Made up.")
        ends(scene)
        self.assertEqual(len(asked(scene)), 3)

    def test_a_no_there_too_is_asked_again_by_no_later_turn(self):
        scene, _ = self.both(told(("yes", "So."), ("no", "It only adds a list.")), "yes", by_lines(("no", [])))
        for _ in range(2):
            scene.hook("UserPromptSubmit", prompt="Made up.")
            ends(scene)
        self.assertEqual(len(asked(scene)), 3)

    def test_the_rows_two_steps_lack_go_in_one_call(self):
        third = "A note can be taken out."
        steps = [(KEEPS, {SORTED: "T1"}), (FINDS, {HITS: "T2"}), (third, {"A note goes by its name.": "T2"})]
        scene = planned(self, steps)
        no = told(("no", "Nothing of it."))
        answers(scene, no, no, "yes", by_lines(("yes", [4]), ("no", [])))
        work(scene, KEEPS, KEEP)
        work(scene, FINDS, FIND)
        work(scene, third, "def drop(name):\n    pass\n")
        ends(scene)
        self.assertEqual(asked(scene)[3:], [[SORTED, HITS]])
        self.assertEqual(sent(scene.calls()[-1])["task"], f"{KEEPS}\n{FINDS}")
        self.assertEqual((states(scene)[KEEPS], states(scene)[FINDS]), ("fulfilled", "open"))

    def test_a_call_that_gave_no_answer_leaves_the_steps_own_and_is_made_again(self):
        broken = {"structured_output": None}
        no = told(("yes", "So."), ("no", "It only adds a list."))
        scene, (_, shown) = self.both(no, "yes", broken, broken, by_lines(("yes", [3])))
        self.assertEqual((states(scene)[KEEPS], len(asked(scene))), ("open", 4))
        self.assertIn("It only adds a list.", shown)
        scene.hook("UserPromptSubmit", prompt="Made up.")
        ends(scene)
        self.assertEqual((states(scene)[KEEPS], len(asked(scene))), ("fulfilled", 5))

    def test_a_change_too_large_beside_the_others_is_left_out(self):
        with mock.patch.object(review, "LIMIT_BYTES", 260):
            scene, _ = self.both(
                told(("yes", "So."), ("no", "Not there.")), "yes", "yes", find=f"FOUND = '{'x' * 90}'\n"
            )
        self.assertEqual(len(asked(scene)), 2)  # each was read by itself, and both together are past the limit
        self.assertEqual(states(scene)[KEEPS], "open")
        held = review.kept(
            scene.where, plan_of(scene, KEEPS), dict(chain(scene).snaps[-1].addresses)[row_id(scene, KEEPS)]
        )
        self.assertEqual(len(wider.looked(held)), 1)  # looked for there, as far as it can be


class SaidTests(Both):
    """A failed row gives the reason of the look that had the whole plan's code in view, where that one said no too."""

    OWN = told(("yes", "So."), ("no", ALONE))

    def test_after_a_no_of_both_looks_the_second_ones_reason_is_told_and_goes_back_to_claude(self):
        scene, (out, shown) = self.both(self.OWN, "yes", told(("no", MISSED)))
        self.assertEqual((states(scene)[KEEPS], out.get("decision")), ("open", "block"))
        for text in (shown, out["reason"]):
            self.assertIn(f"«{MISSED}»", text)
            self.assertNotIn(ALONE, text)

    def test_a_yes_of_the_second_look_that_passes_nothing_leaves_the_first_ones_reason(self):
        scene, (_, shown) = self.both(self.OWN, "yes", by_lines(("yes", [])))
        self.assertEqual((states(scene)[KEEPS], len(asked(scene))), ("open", 3))
        self.assertIn(f"«{ALONE}»", shown)
        self.assertNotIn("It is so.", shown)


class EdgeTests(Both):
    """What the look goes by where a step's work is no code, is gone, or cannot be read in time."""

    PASSED = (told(("yes", "So."), ("no", "It only adds a list.")), "yes", by_lines(("yes", [3])))

    def test_a_step_of_tests_alone_passes_by_the_code_another_step_wrote(self):
        scene = planned(self)
        answers(scene, "yes", by_lines(("yes", [1]), ("yes", [])))
        scene.declare("", KEEPS)
        scene.write("tests/test_keep.py", "def test_keep():\n    pass\n")
        scene.done(KEEPS)
        work(scene, FINDS, KEEP + FIND)
        ends(scene)
        self.assertEqual(states(scene)[KEEPS], "fulfilled")  # a yes that names no line rests on all it was read beside

    def test_a_yes_that_names_no_line_changes_no_answer_of_a_step_with_code_of_its_own(self):
        scene, _ = self.both(*self.PASSED[:2], by_lines(("yes", [])))
        self.assertEqual(states(scene)[KEEPS], "open")

    def test_a_reviewer_asked_once_a_step_reads_it_after_another_step_passed_its_rows(self):
        scene = planned(self)
        machine.set_lenses(scene.where, plan_of(scene, KEEPS), (lens.SCOPE, "security"), ())
        machine.set_reviewer(scene.where, router.Named("sonnet", "low"), name="security", terms=lens.Terms(once=True))
        answers(scene, *self.PASSED, "yes")
        work(scene, KEEPS, KEEP)
        work(scene, FINDS, FIND)
        ends(scene)
        asks = [sorted(set(each) & {"items", "lenses"}) for each in requests(scene)]
        self.assertEqual(asks, [["items"], ["items"], ["items"], ["lenses"], ["lenses"]])  # each step's one look, last

    def test_a_row_whose_ground_left_the_plan_falls_back_to_its_steps_own_answer(self):
        scene, _ = self.both(*self.PASSED)
        why = {"words": "A command is enough for this.", "about": TWO}
        items = [declared("T2", TWO), entry("U", HITS, by_command(HITS, "true"), [on_item("T2")])]
        shown = "A command alone shows the search."
        ident = scene.propose(lay(items, [(shown, ["U"])], reason=why))["id"]
        code, said = scene.approving(ident, "--ticked", "0,1")
        self.assertEqual(code, 0, said)
        self.assertEqual(states(scene)[KEEPS], "unread")
        scene.hook("UserPromptSubmit", prompt="Made up.")
        ends(scene)
        self.assertEqual((states(scene)[KEEPS], len(asked(scene))), ("unread", 3))  # a step of the plan is to come
        scene.hook("UserPromptSubmit", prompt="Made up.")
        scene.done(shown)
        ends(scene)
        self.assertEqual((states(scene)[KEEPS], len(asked(scene))), ("open", 3))

    def test_a_step_the_person_closed_is_looked_for_nowhere(self):
        scene = planned(self)
        answers(scene, *self.PASSED)
        work(scene, KEEPS, KEEP)
        ends(scene)
        closed(scene, {"words": "The list is enough for now.", "about": [KEEPS]})
        scene.hook("UserPromptSubmit", prompt="Made up.")
        work(scene, FINDS, FIND)
        ends(scene)
        self.assertEqual(asked(scene), [[SORTED, LISTED], [HITS]])

    def test_a_look_with_no_time_left_is_made_at_the_next_turns_end(self):
        real = review._once

        def late(where, step, held, names, scope, *rest):
            return (
                (review._spent(None, None), words.NO_TIME)
                if step.rows == (LISTED,)
                else real(where, step, held, names, scope, *rest)
            )

        with mock.patch.object(review, "_once", late):
            scene, _ = self.both(*self.PASSED)
        self.assertEqual((states(scene)[KEEPS], len(asked(scene))), ("open", 2))
        scene.hook("UserPromptSubmit", prompt="Made up.")
        ends(scene)
        self.assertEqual((states(scene)[KEEPS], len(asked(scene))), ("fulfilled", 3))

    def test_a_step_whose_change_git_cannot_show_is_left_out(self):
        real = review.change
        with mock.patch.object(review, "change", side_effect=lambda *a: real(*a)) as change:
            scene, _ = self.both(*self.PASSED[:2], by_lines(("no", [])))
            change.side_effect = git.GitFailed
            order = {row_id(scene, FINDS): "a"}
            self.assertEqual(wider._changes(scene.project, scene.where, chain(scene), order, set()), ("", {}))

    def test_a_step_passed_so_keeps_its_pass_once_finished_steps_wrote_over_it(self):
        scene, _ = self.both(*self.PASSED)
        scene.hook("UserPromptSubmit", prompt="Made up.")
        scene.declare("", FINDS)
        scene.write("keep.py", "FOUND = {}\n")
        scene.done(FINDS)
        answers(scene, "yes", by_lines(("yes", [3])))
        ends(scene)
        self.assertEqual(states(scene)[KEEPS], "fulfilled")

    def test_the_kept_reviews_tell_what_the_other_steps_showed(self):
        scene, _ = self.both(*self.PASSED)
        held = review.kept(
            scene.where, plan_of(scene, KEEPS), dict(chain(scene).snaps[-1].addresses)[row_id(scene, KEEPS)]
        )
        code, out = run(str(scene.project), cwd=scene.outside)
        self.assertEqual(code, 0, out)
        at = next(n for n, line in enumerate(out) if words.REVIEWERS["beside"] in line)
        self.assertTrue(out[at].endswith(" · 1 model call, 110 tokens"), out[at])
        self.assertEqual(out[at + 1], f"  yes · {LISTED} · It is so.")
        self.assertEqual(len(held["wider"]["rows"][0]["on"]), 1)


if __name__ == "__main__":
    unittest.main()
