"""The rare ways a task stands beside the review of its own words: how the status tells it, what closes that review
off, and what is asked again or kept where an answer, a lock or whose the lines are is not to be had."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest
from unittest import mock

from reviewed import answers, approve_laid, asked, ends, planned, states, tasks_asked, told
from scene import Scene, declared, entry, lay, never_finished, on_item
from test_closed_row import closed
from test_settled_by_you import SILENT, asks
from test_whole_more import one, two
from test_whole_task import AROUND, BOTH, CUT, NO, SEARCH, SHORT, TASK, TITLE, TITLES, made

from frameloop import claims, hooks, machine, piece, recoil, review, watch, whole, words, work

RISK = "How fast a search is in many notes is not known."


def status(scene):
    """What the status says of the task, by its line."""
    return next(line for line in hooks.told(hooks.see(scene.project), whole=True).splitlines() if TASK in line)


class ToldTests(unittest.TestCase):
    """The row under the task passed, and its own words did not: the status gives its state and why, not «open» alone,
    which would read as work left to do."""

    def told_of(self, *said):
        scene = one(self)
        answers(scene, tasks=said)
        made(scene, (SEARCH, "s.py", TITLE))
        ends(scene)
        seen = hooks.see(scene.project)
        row = next(each for each in seen.tree.frames[""]["claims"] if each["words"] == SEARCH)
        self.assertEqual(seen.shown[("", claims.row_id("", row))].tension, "fulfilled")
        return status(scene)

    def test_turned_down_it_is_failed_with_the_reviews_sentence(self):
        line = words.task_told(TASK, "failed", f"«{NO}»", recoil.PLANNED)
        self.assertEqual(self.told_of(told(("no", NO))), line)

    def test_with_a_yes_that_names_no_changed_line_it_is_not_reviewed_and_says_so(self):
        unnamed = told(("yes", "It was there before."))
        unnamed["structured_output"]["items"]["I1"]["lines"] = []
        self.assertEqual(self.told_of(unnamed), words.task_told(TASK, "unreviewed", words.WHOLE_UNNAMED, None))

    def test_with_no_answer_it_is_open_and_says_what_kept_it_from_one(self):
        self.assertRegex(self.told_of(SILENT, SILENT), rf"^- open: {TASK} · review .+")


class NotAskedTests(unittest.TestCase):
    """What the person settled is not put to a review, and nothing is where there is nothing to ask beside."""

    def test_a_task_under_which_they_closed_a_step_stands_by_its_other_rows(self):
        scene = planned(self, [(SEARCH, {TITLES: "T1"}), (SHORT, {CUT: "T1"})], (TASK,), command=None)
        closed(scene, {"words": "The cut can wait.", "about": [SHORT]})
        made(scene, (SEARCH, "s.py", TITLE))
        ends(scene)
        stands = states(scene)
        self.assertEqual((stands[TASK], stands[SHORT]), ("fulfilled", "rest"))
        self.assertEqual((asked(scene), tasks_asked(scene)), ([[TITLES]], []))  # the task's words hold the cut too

    def test_a_risk_they_took_closes_no_review_of_its_task(self):
        scene = Scene(self)
        items = [
            declared("T1", TASK),
            entry("R1", TITLES, rests=[on_item("T1")]),
            entry("U1", RISK, None, [on_item("T1")], "unknown", "unverified", "unknown", "uncertainty"),
        ]
        approve_laid(scene, lay(items, [(SEARCH, ["R1"]), (SHORT, ["U1"])]))
        machine.set_switch(scene.where, True)
        scene.fakes(claude={"reviews": ["yes"]})
        scene.hook("UserPromptSubmit", prompt="Made up.")
        made(scene, (SEARCH, "s.py", BOTH))
        ends(scene)
        self.assertEqual((states(scene)[SHORT], states(scene)[TASK]), ("rest", "fulfilled"))
        self.assertEqual(tasks_asked(scene), [[TASK]])

    def test_no_plan_is_near_its_end_with_the_check_off_no_snapshot_or_no_plan(self):
        """A turn's end asks only with all three, so the look is called by itself."""
        never_finished(self)
        scene = one(self)
        made(scene, (SEARCH, "s.py", BOTH))
        ends(scene)
        seen = hooks.see(scene.project)
        self.assertTrue(whole.near(seen))
        for less in ({"on": False}, {"snap": None}, {"tree": claims.Tree()}):
            with self.subTest(less=list(less)):
                self.assertFalse(whole.near(seen._replace(**less)))


class AgainTests(unittest.TestCase):
    """Nothing counts that was not kept or cannot be shown, and what was said once is not asked for again."""

    def test_an_answer_that_could_not_be_kept_counts_for_nothing_and_is_asked_again(self):
        scene = one(self)
        made(scene, (SEARCH, "s.py", BOTH))
        with mock.patch.object(whole, "watch", mock.Mock(wraps=watch, kept=mock.Mock(return_value=False))):
            _, block = ends(scene)
        self.assertEqual((states(scene)[TASK], tasks_asked(scene)), ("open", [[TASK]]))
        self.assertIn(words.BLOCK_TO_RUN, block)
        scene.turn(lambda: None)
        self.assertEqual((states(scene)[TASK], tasks_asked(scene)), ("fulfilled", [[TASK]] * 2))

    def test_where_git_cannot_say_whose_each_line_is_no_task_is_asked_about(self):
        scene = one(self)
        made(scene, (SEARCH, "s.py", BOTH))
        with mock.patch.object(whole, "piece", mock.Mock(wraps=piece, owners_at=mock.Mock(return_value=None))):
            _, block = ends(scene)
        self.assertEqual((states(scene)[TASK], tasks_asked(scene)), ("unreviewed", []))
        self.assertIn(f"{TASK} · {words.GIT_UNSHOWN}", block)
        self.assertEqual([said for said, *_ in asks(scene)], [TASK])

    def keep_yes(self, scene, plan, record):
        """A hook's own write of a review that said yes to each row of this one."""
        name = review.name_of(review.Step(plan, "", record["address"], ()))
        said = {**record, "rows": [{**row, "verdict": "yes"} for row in record["rows"]]}
        self.assertTrue(watch.kept(scene.where, (name,), lambda: machine.keep_json(scene.where / name, said)))

    def test_of_answers_kept_about_the_same_lines_a_no_stands_wherever_it_lies(self):
        scene = two(self)
        answers(scene, tasks=(told(("no", NO), ("yes", "It cuts.")),))
        made(scene, (SEARCH, "s.py", TITLE), (SHORT, "c.py", AROUND))
        ends(scene)
        plan = claims.plan_of(scene.framed()["claims"][0])
        look = next(each for each in whole.looks(hooks.see(scene.project)))
        record = review.kept(scene.where, plan, look.address)
        for address in ("0" * len(look.address), "f" * len(look.address)):  # one read before it, and one after
            self.keep_yes(scene, plan, {**record, "address": address})
        found = whole._known(scene.where, plan, record["patch"], [TASK], 99)
        self.assertEqual((found[TASK]["verdict"], found[TASK]["sentence"]), ("no", NO))

    def test_a_file_too_large_to_follow_done_again_unchanged_is_not_reviewed_twice(self):
        never_finished(self)
        scene = one(self, files={"s.py": "import os\n"})
        with mock.patch.object(work, "TEXT_BYTES", 5):
            made(scene, (SEARCH, "s.py", BOTH))
            ends(scene)
            calls = len(scene.calls())
            scene.hook("UserPromptSubmit", prompt="Is it done?")
            made(scene, (SEARCH, "s.py", BOTH))
            ends(scene)
        self.assertEqual((asked(scene), len(scene.calls())), ([[TITLES]], calls))


if __name__ == "__main__":
    unittest.main()
