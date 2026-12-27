"""What the agent is told of the lenses the person ticked, where the turn is not held open: what each came to, as the
person's block says it, and not a finding alone."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

from reviewed import KEEPS, answers, ends, session_told, work
from test_lens_told import FIRST, FOUND, NONE, NOTHING, SCOPE, SECOND, SENTENCE, YES, answer, ticked

from frameloop import hooks, words


def of_lenses(said):
    """The lines of what the session is told that name a lens."""
    return [line for line in said.split("\n") if line.startswith((f"frame-loop · {FIRST}", f"frame-loop · {SECOND}"))]


class LensSessionTests(unittest.TestCase):
    def test_lenses_that_found_nothing_are_named_in_one_line_and_once(self):
        scene = ticked(self, SCOPE, FIRST, SECOND)
        answers(scene, answer(YES, **{FIRST: NOTHING, SECOND: NOTHING}))
        work(scene, KEEPS, "notes = []\n")
        self.assertNotIn("decision", ends(scene)[0])  # it is told, and nothing is asked of the agent
        self.assertEqual(of_lenses(session_told(scene)), [f"frame-loop · {FIRST}, {SECOND} · {NONE}"])
        self.assertEqual(of_lenses(session_told(scene)), [])

    def test_a_lens_that_gave_no_answer_is_named_with_why(self):
        scene = ticked(self, SCOPE, FIRST, SECOND)
        answers(scene, answer(YES, **{FIRST: NOTHING, SECOND: {"lines": [99], "sentence": SENTENCE}}))
        work(scene, KEEPS, "notes = []\n")
        ends(scene)
        unread = f"frame-loop · {SECOND} · not reviewed · {words.REVIEW_UNANSWERED}"
        self.assertEqual(of_lenses(session_told(scene)), [unread, f"frame-loop · {FIRST} · {NONE}"])

    def test_a_step_with_no_code_is_told_as_read_by_no_lens(self):
        scene = ticked(self, SCOPE, FIRST, SECOND)
        scene.declare("", KEEPS)
        scene.write("keep.md", "Notes keep their order.\n")
        scene.done(KEEPS)
        ends(scene)
        self.assertEqual(of_lenses(session_told(scene)), [f"frame-loop · {FIRST}, {SECOND} · {words.REVIEW_NO_CODE}"])

    def test_a_finding_comes_first_in_a_line_of_its_own(self):
        scene = ticked(self, SCOPE, FIRST, SECOND)
        answers(scene, answer(YES, **{FIRST: NOTHING, SECOND: FOUND}))
        work(scene, KEEPS, "notes = []\n")
        ends(scene, stop_hook_active=True)  # a turn held open already, whose block the agent is not sent
        found = f"frame-loop · {SECOND} · «{SENTENCE}» · keep.py:1"
        self.assertEqual(of_lenses(session_told(scene)), [found, f"frame-loop · {FIRST} · {NONE}"])

    def test_a_finding_brings_what_to_do_with_it_and_a_lens_that_found_nothing_does_not(self):
        way = [act for state, act in words.NEXT_ACTS if state.startswith("◦ a lens")][0]
        for said, times in ((FOUND, 1), (NOTHING, 0)):
            with self.subTest(said=said):
                scene = ticked(self, SCOPE, FIRST)
                answers(scene, answer(YES, **{FIRST: said}))
                work(scene, KEEPS, "notes = []\n")
                ends(scene)
                out = scene.hook("UserPromptSubmit", prompt="Made up.", **{hooks.ROOT: str(scene.project)})
                told = out["hookSpecificOutput"]["additionalContext"]
                self.assertEqual(told.count(way), times, told)


class ScopeAloneTests(unittest.TestCase):
    def test_with_scope_alone_no_line_tells_of_a_lens(self):
        scene = ticked(self, SCOPE)
        work(scene, KEEPS, "notes = []\n")
        ends(scene)
        told = session_told(scene)
        self.assertIn(f"«{KEEPS}»: passed", told)
        self.assertEqual((of_lenses(told), NONE in told), ([], False))


if __name__ == "__main__":
    unittest.main()
