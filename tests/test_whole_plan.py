"""What a task's own review is shown of its plan, and when: a later step that undoes a part of it, work done again after
a yes, two sessions at one plan, a step split as too large, and a check changed for a command."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

from desk import FIRST, FOUND, KEPT, SECOND, Desk
from reviewed import FINDS, HITS, KEEPS, ONE, TWO, answers, asked, ends, planned, states, tasks_asked, told
from scene import never_finished
from splits import HALVES, Split
from test_amend import amending, approved
from test_closed_row import closed
from test_unreviewed import NORTH, SOUTH
from test_whole_task import changed, made

from frameloop import words

WORDS, LIVE = "Search takes every word typed and filters as you type.", "Search is told as it filters."
MATCHES, FILTERS = "A search gives the notes that hold every word.", "The list filters with each key."
MATCH, FILTER = "Matching is written.", "Filtering is written."
EVERY = (
    "def search(notes, typed):\n    return [each for each in notes if all(word in each for word in typed.split())]\n"
)
WHILE_TYPED = "\n\ndef on_key(notes, typed):\n    return search(notes, typed)\n"
FIRST_WORD = EVERY.replace("all(word in each for word in typed.split())", "typed.split()[0] in each")
LOST = "The later lines match the first word alone."


def matched(test):
    """A plan of two steps for one task, each row of them true of its own step."""
    return planned(test, [(MATCH, {MATCHES: "T1"}), (FILTER, {FILTERS: "T1"})], (WORDS,), command=None)


class LaterStepTests(unittest.TestCase):
    def test_a_later_step_that_undoes_a_part_is_shown_beside_the_whole_task(self):
        scene = matched(self)
        answers(scene, tasks=(told(("no", LOST)),))
        made(scene, (MATCH, "s.py", EVERY), (FILTER, "s.py", FIRST_WORD + WHILE_TYPED))
        out, block = ends(scene)
        self.assertEqual((tasks_asked(scene), out.get("decision")), ([[WORDS]], "block"))
        self.assertIn("typed.split()[0] in each", changed(scene))
        self.assertIn("on_key", changed(scene))
        self.assertIn(LOST, block)
        self.assertEqual(states(scene)[WORDS], "open")
        answers(scene)
        made(scene, (FILTER, "s.py", EVERY + WHILE_TYPED))
        ends(scene, stop_hook_active=True)
        self.assertNotIn("typed.split()[0]", changed(scene))
        self.assertEqual((len(tasks_asked(scene)), states(scene)[WORDS]), (2, "fulfilled"))

    def test_a_task_waits_for_the_last_step_of_its_plan_and_is_asked_about_once(self):
        scene = matched(self)
        made(scene, (MATCH, "s.py", EVERY))
        _, block = ends(scene)
        self.assertEqual((asked(scene), tasks_asked(scene), states(scene)[WORDS]), ([[MATCHES]], [], "open"))
        self.assertNotIn(words.STATE_FAILED, block)
        scene.hook("UserPromptSubmit", prompt="Go on.")
        made(scene, (FILTER, "s.py", EVERY + WHILE_TYPED))
        ends(scene)
        self.assertEqual((tasks_asked(scene), states(scene)[WORDS]), ([[WORDS]], "fulfilled"))

    def test_a_yes_is_of_the_work_it_saw_and_of_no_later_work(self):
        never_finished(self)
        scene = matched(self)
        made(scene, (MATCH, "s.py", EVERY), (FILTER, "l.py", WHILE_TYPED))
        ends(scene)
        self.assertEqual(states(scene)[WORDS], "fulfilled")
        scene.hook("UserPromptSubmit", prompt="Match the first word alone.")
        answers(scene, tasks=(told(("no", LOST)),))
        made(scene, (MATCH, "s.py", FIRST_WORD))
        ends(scene)
        self.assertEqual((len(tasks_asked(scene)), states(scene)[WORDS]), (2, "open"))


class ClosedTests(unittest.TestCase):
    def test_a_step_that_fails_for_a_closed_task_alone_holds_the_other_tasks_no_longer(self):
        scene = planned(self, [(MATCH, {MATCHES: "T1", FILTERS: "T2"})], (WORDS, LIVE), command=None)
        answers(scene, told(("yes", "It does."), ("no", "No line filters.")))
        made(scene, (MATCH, "s.py", EVERY))
        ends(scene)
        self.assertEqual((tasks_asked(scene), states(scene)[WORDS], states(scene)[LIVE]), ([], "open", "open"))
        closed(scene, {"words": "It filters at enter.", "about": LIVE})
        scene.hook("UserPromptSubmit", prompt="I closed one.")
        ends(scene)
        self.assertEqual(
            (tasks_asked(scene), states(scene)[WORDS], states(scene)[LIVE]), ([[WORDS]], "fulfilled", "rest")
        )

    def test_a_step_never_begun_whose_task_or_every_row_the_person_closed_holds_the_others_no_longer(self):
        for about in (TWO, FINDS, HITS):
            with self.subTest(about):
                scene = planned(self, command=None)
                closed(scene, {"words": "It is not needed.", "about": about})
                scene.hook("UserPromptSubmit", prompt="I closed one.")
                made(scene, (KEEPS, "keep.py", KEPT))
                ends(scene)
                self.assertEqual((tasks_asked(scene), states(scene)[ONE]), ([[ONE]], "fulfilled"))


class TwoSessionTests(unittest.TestCase):
    def test_the_turn_that_ends_the_plan_asks_once_whichever_session_it_is(self):
        desk = Desk(self, command=None)
        desk.made(FIRST, KEEPS, "keep.py", KEPT)
        desk.made(SECOND, FINDS, "find.py", FOUND)
        desk.ends(FIRST)
        self.assertEqual(tasks_asked(desk.scene), [])
        desk.ends(SECOND)
        self.assertEqual(tasks_asked(desk.scene), [[ONE, TWO]])
        self.assertIn("def kept", changed(desk.scene))
        self.assertIn("def found", changed(desk.scene))
        self.assertEqual({states(desk.scene)[ONE], states(desk.scene)[TWO]}, {"fulfilled"})
        desk.prompt(FIRST)
        desk.ends(FIRST)
        self.assertEqual(len(tasks_asked(desk.scene)), 1)


class SplitTests(Split):
    def test_a_split_plan_past_what_a_review_reads_never_passes_unread(self):
        self.split(HALVES)
        self.away(*HALVES)
        for step, name in ((NORTH, "north.py"), (SOUTH, "south.py")):
            self.step(step, **{name: HALVES[name]})
        said = self.ended()
        self.assertEqual((self.unread(), tasks_asked(self.scene)), ({}, []))
        self.assertEqual(states(self.scene)[ONE], "unreviewed", said)
        self.assertIn("KB of code, limit", said)


class AmendedTests(unittest.TestCase):
    def test_a_check_changed_for_a_command_leaves_the_rest_to_the_tasks_own_review(self):
        never_finished(self)
        scene = matched(self)
        answers(scene, told(("yes", "It does.")), told(("no", "No line shows it.")))
        made(scene, (MATCH, "s.py", EVERY), (FILTER, "s.py", EVERY + WHILE_TYPED))
        ends(scene)
        self.assertEqual((tasks_asked(scene), states(scene)[WORDS]), ([], "open"))
        code, answer = amending(scene, FILTERS, "true")
        self.assertEqual(code, 0, answer)
        self.assertEqual(approved(scene, answer["id"])[0], 0)
        scene.hook("UserPromptSubmit", prompt="I approved it.")
        ends(scene)
        self.assertEqual((tasks_asked(scene), states(scene)[WORDS]), ([[WORDS]], "fulfilled"))


if __name__ == "__main__":
    unittest.main()
