"""Work of a finished step put away and brought back, as a stash and its pop: by the session itself on its way to the
next step, nothing has changed, so the first stays done; put away by another hand and brought back while the next step
is carried it counts as that step's, so the first opens again and the next one's review is shown it; brought back while
its own step is carried it is that step's again, and its pass comes back with no call."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import unittest

from reviewed import FINDS, KEEPS, answers, asked, ends, planned, states, work

BASE = "a = 1\nb = 2\nc = 3\n"
DONE = "a = 1\nb = 20\nc = 3\nd = 4\n"
FOUND = "def find(word): ...\n"


def finished(test):
    """A scene whose first step is done and passed, and its next turn begun."""
    scene = planned(test)
    scene.write("keep.py", BASE)
    scene.commit()
    answers(scene, "yes")
    scene.hook("UserPromptSubmit", prompt="Made up.")
    work(scene, KEEPS, DONE)
    ends(scene)
    test.assertEqual(states(scene)[KEEPS], "fulfilled")
    scene.hook("UserPromptSubmit", prompt="Made up.")
    return scene


def next_step(scene):
    """The next step's work, the first one's brought back while it is carried."""
    scene.declare("", FINDS)
    scene.call(lambda: scene.write("keep.py", DONE), call="back")
    scene.write("find.py", FOUND)
    scene.done(FINDS)
    ends(scene)


def files_shown(scene):
    """The files of the change each review was given, a list a call."""
    patches = [json.loads(call["stdin"])["patch"].split("\n") for call in scene.calls()]
    return [[line[len("+++ b/") :] for line in patch if line.startswith("+++ b/")] for patch in patches]


class PutAwayTests(unittest.TestCase):
    def test_work_brought_back_while_the_next_step_is_carried_is_that_steps_and_its_review_is_shown_it(self):
        for over_a_turn in (False, True):
            with self.subTest(over_a_turn=over_a_turn):
                scene = finished(self)
                scene.write("keep.py", BASE)  # by another hand
                if over_a_turn:
                    ends(scene)
                    scene.hook("UserPromptSubmit", prompt="Made up.")
                next_step(scene)
                stands = states(scene)
                self.assertEqual((stands[KEEPS], stands[FINDS]), ("opened", "fulfilled"))
                self.assertEqual(files_shown(scene)[1:], [["find.py", "keep.py"]])  # no line goes unread

    def test_work_the_session_put_away_and_brought_back_itself_leaves_the_first_step_done(self):
        for over_a_turn in (False, True):
            with self.subTest(over_a_turn=over_a_turn):
                scene = finished(self)
                scene.call(lambda scene=scene: scene.write("keep.py", BASE), call="away")
                if over_a_turn:
                    ends(scene)
                    scene.hook("UserPromptSubmit", prompt="Made up.")
                next_step(scene)
                stands = states(scene)
                self.assertEqual((stands[KEEPS], stands[FINDS]), ("fulfilled", "fulfilled"))
                self.assertEqual(files_shown(scene)[1:], [["find.py"]])

    def test_work_landed_again_while_its_own_step_is_carried_brings_its_pass_back_with_no_call(self):
        scene = finished(self)
        scene.call(lambda: scene.write("keep.py", BASE), call="away")
        next_step(scene)
        scene.hook("UserPromptSubmit", prompt="Made up.")
        scene.call(lambda: scene.write("keep.py", BASE), call="away again")
        scene.declare("", KEEPS)
        scene.call(lambda: scene.write("keep.py", DONE), call="landed")
        scene.done(KEEPS)
        made = len(asked(scene))
        ends(scene)
        self.assertEqual(states(scene)[KEEPS], "fulfilled")
        self.assertEqual(len(asked(scene)), made)

    def test_work_only_committed_while_the_next_step_is_carried_stays_the_first_steps(self):
        scene = finished(self)
        scene.declare("", FINDS)
        scene.call(lambda: scene.commit("Kept."), call="commit")
        scene.write("find.py", FOUND)
        scene.done(FINDS)
        ends(scene)
        stands = states(scene)
        self.assertEqual((stands[KEEPS], stands[FINDS]), ("fulfilled", "fulfilled"))
        self.assertEqual(files_shown(scene)[1:], [["find.py"]])


if __name__ == "__main__":
    unittest.main()
