"""Each task is asked about in its own words as its plan ends, beside all the plan's own work and nothing else."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import re
import unittest

from reviewed import answers, approve_plan, asked, ends, planned, states, tasks_asked, told

from frameloop import whole

TASK, CUTS = "Search looks in titles and bodies.", "A long search is cut."
TITLES, CUT = "Search looks in titles.", "Long searches are cut."
SEARCH, SHORT = "Search is written.", "Long searches end."
BOTH = "def search(notes, word):\n    return [note for note in notes if word in note.title or word in note.body]\n"
TITLE = BOTH.replace(" or word in note.body", "")
AROUND = "from titles_only import search\n\ndef cut(notes, word):\n    return search(notes, word[:50])\n"
OTHER = "\n\ndef exported(note):\n    return note.body\n"
NO = "The lines look in the title alone."


def changed(scene, call=-1):
    """The numbered lines a call was shown."""
    patch = json.loads(scene.calls()[call]["stdin"])["patch"]
    return "\n".join(line for line in patch.splitlines() if re.match(r"\[\d+\] [+-]", line))


def made(scene, *work):
    for said, path, text in work:
        scene.declare("", said)
        scene.write(path, text)
        scene.done(said)


class WholeTests(unittest.TestCase):
    def test_a_task_whose_rows_ask_for_less_does_not_pass_until_it_is_whole(self):
        scene = planned(self, [(SEARCH, {TITLES: "T1"})], (TASK,), command=None)
        answers(scene, tasks=(told(("no", NO)),))
        made(scene, (SEARCH, "s.py", TITLE))
        out, block = ends(scene)
        self.assertEqual((asked(scene), tasks_asked(scene)), ([[TITLES]], [[TASK]]))
        self.assertEqual((states(scene)[TASK], out.get("decision")), ("open", "block"))
        self.assertIn(NO, block)
        answers(scene, "yes")
        made(scene, (SEARCH, "s.py", BOTH))
        ends(scene, stop_hook_active=True)
        self.assertEqual((tasks_asked(scene), states(scene)[TASK]), ([[TASK]] * 2, "fulfilled"))

    def test_a_later_step_that_goes_round_it_in_another_file_is_shown_with_it(self):
        scene = planned(self, [(SEARCH, {TITLES: "T1"}), (SHORT, {CUT: "T2"})], (TASK, CUTS), command=None)
        answers(scene, tasks=(told(("no", NO), ("yes", "It cuts.")),))
        made(scene, (SEARCH, "s.py", BOTH), (SHORT, "c.py", AROUND))
        ends(scene)
        self.assertEqual(tasks_asked(scene), [[TASK, CUTS]])
        self.assertIn("note.body", changed(scene))
        self.assertIn("titles_only", changed(scene))
        self.assertEqual((states(scene)[TASK], states(scene)[CUTS]), ("open", "fulfilled"))


class WhoseTests(unittest.TestCase):
    def test_another_plan_and_a_hand_give_it_nothing_in_the_same_file(self):
        scene = planned(self, [(SEARCH, {TITLES: "T1"})], (TASK,), command=None)
        approve_plan(scene, [(SHORT, {CUT: "T1"})], (CUTS,), None, lead="X")
        scene.write("s.py", "HAND = 'note.body'\n")
        scene.hook("UserPromptSubmit", prompt="Go on.")
        theirs = "HAND = 'note.body'\n" + OTHER
        made(scene, (SHORT, "s.py", theirs), (SEARCH, "s.py", TITLE + theirs))
        ends(scene)
        self.assertEqual(sorted(tasks_asked(scene)), sorted([[TASK], [CUTS]]))
        mine = [n for n, call in enumerate(scene.calls()) if json.loads(call["stdin"])["task"] == TASK]
        self.assertIn("note.title", changed(scene, *mine))
        self.assertNotIn("note.body", changed(scene, *mine))

    def test_a_yes_that_names_no_line_of_the_plan_is_no_pass(self):
        scene = planned(self, [(SEARCH, {TITLES: "T1"})], (TASK,), command=None)
        nothing = told(("yes", "It was there."))
        nothing["structured_output"]["items"]["I1"]["lines"] = [999]
        answers(scene, tasks=(nothing,))
        made(scene, (SEARCH, "s.py", TITLE))
        ends(scene)
        self.assertNotEqual(states(scene)[TASK], "fulfilled")

    def test_a_yes_kept_of_a_step_in_the_same_words_counts_only_with_a_line_of_the_plan(self):
        self.assertNotIn("verdict", whole._counted({"verdict": "yes", "lines": []}, 3))
        for lines, stands in (([999], "unreviewed"), ([1], "fulfilled")):
            with self.subTest(lines=lines):
                scene = planned(self, [(SEARCH, {TASK: "T1"})], (TASK,), command=None)
                said = told(("yes", "It does."))
                said["structured_output"]["items"]["I1"]["lines"] = lines
                answers(scene, said)
                made(scene, (SEARCH, "s.py", BOTH))
                ends(scene)
                self.assertEqual((asked(scene), states(scene)[TASK]), ([[TASK]], stands))


if __name__ == "__main__":
    unittest.main()
