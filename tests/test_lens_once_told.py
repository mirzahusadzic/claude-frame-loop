"""What a turn's end tells of a lens's reviewer that is asked once a step: its finding, kept with its attempt whatever
the step is mended to; after a mend that it saw an earlier version only; and why it waits or was not asked."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import unittest
from unittest import mock

from reviewed import KEEPS, answers, work
from routed import MODEL, Router, ended, message
from test_lens_once import FIRST, NAMED, SCOPE, THIRD, Once
from test_review_record import run

from frameloop import hooks, lens, machine, once, words

SENTENCE = "The list is read again for each note."
FOUND = {"lines": [1], "sentence": SENTENCE}
WHO = f"{MODEL} at high"
EARLIER_ONLY = f"◦ {FIRST} saw an earlier version only · {WHO}"


def finds(given):
    """An answer of the router's stand-in that finds the same in the first line, for each lens it is asked about."""
    said = {"lenses": {each["id"]: FOUND for each in json.loads(given["input"])["lenses"]}}
    return ended("completed", output=[message(json.dumps(said))])


class Told(Once):
    def finding(self, *names, **more):
        """A scene whose one-time reviewer found something in the step's first version."""
        scene = self.scene(*names, **more)
        self.router = Router(self, finds)
        self.block = self.done(scene, "notes = []\n")
        return scene

    def lenses(self, block):
        return [line for line in block if line.startswith("◦")]


class OnceFoundTests(Told):
    """Its finding, told once and kept."""

    def test_its_finding_is_told_with_where_it_stands_and_who_found_it(self):
        self.finding()
        self.assertEqual(self.lenses(self.block), [f"◦ {FIRST} «{SENTENCE}» · keep.py:1 · {WHO}"])
        self.assertEqual(self.out["decision"], "block")  # the agent reads it, once

    def test_it_is_kept_with_its_attempt_with_file_line_and_version_after_the_mend(self):
        scene = self.finding()
        (before,) = self.kept(scene)
        self.done(scene, "notes = [1]\n")
        (after,) = self.kept(scene)
        self.assertEqual(before, after)
        self.assertEqual(after["answers"], {FIRST: {**FOUND, "at": ["keep.py:1"]}})
        self.assertEqual((after["words"], len(after["address"]), len(after["patch"])), (KEEPS, 64, 64))

    def test_after_a_mend_you_read_that_it_saw_an_earlier_version_only(self):
        scene = self.finding()
        for text in ("notes = [1]\n", "notes = [1, 2]\n"):
            self.assertEqual(self.lenses(self.done(scene, text)), [EARLIER_ONLY])
            self.assertNotIn("decision", self.out)  # it holds no turn open again
        self.assertEqual(len(self.router.asked), 1)

    def test_a_step_done_again_unchanged_tells_nothing_of_it_again(self):
        scene = self.finding()
        self.assertEqual(self.lenses(self.done(scene, "notes = []\n")), [])

    def test_the_status_keeps_what_it_found_under_its_step(self):
        scene = self.finding()
        kept = f"  once per step · {FIRST} · «{SENTENCE}» · keep.py:1"
        self.assertIn(f"{kept} · {WHO}", hooks.frame_told(scene.project).split("\n"))
        work(scene, KEEPS, "notes = [1]\n")
        self.assertIn(f"{kept} · saw an earlier version only · {WHO}", hooks.frame_told(scene.project).split("\n"))
        self.assertNotIn(SENTENCE, hooks.told(hooks.see(scene.project)))  # a session that starts was told it once
        (scene.where / once.FILE).write_text("{}", "utf-8")
        self.assertNotIn(SENTENCE, hooks.frame_told(scene.project))  # another hand's record tells nothing

    def test_the_kept_reviews_list_each_attempt_with_the_version_it_saw(self):
        scene = self.finding()
        seen = self.kept(scene)[0]["address"][:12]
        self.done(scene, "notes = [1]\n")
        _, out = run(str(scene.project), cwd=scene.project)
        (head,) = [n for n, line in enumerate(out) if f"{KEEPS} · once per step · version {seen} · " in line]
        self.assertEqual(out[head + 1], f"  {FIRST} · «{SENTENCE}» · keep.py:1")

    def test_a_finding_no_turn_s_end_told_is_told_by_the_next_with_the_version_it_saw(self):
        for text, first in (("notes = []\n", ""), ("notes = [1]\n", " · saw an earlier version only")):
            with self.subTest(text=text):
                scene = self.scene()
                Router(self, finds)
                with mock.patch.object(once, "told"):  # cut before it was kept as told
                    self.done(scene, "notes = []\n")
                block = self.lenses(self.done(scene, text))
                self.assertEqual(block, [f"◦ {FIRST} «{SENTENCE}» · keep.py:1{first} · {WHO}"])
                self.assertEqual(self.lenses(self.done(scene, "notes = [2]\n")), [EARLIER_ONLY])


class OnceWhyTests(Told):
    """Why it waits or was not asked: never as passed."""

    def test_one_that_waits_for_the_rows_says_so(self):
        scene = self.scene()
        Router(self)
        answers(scene, "no", "yes")
        self.assertEqual(
            self.lenses(self.done(scene, "notes = []\n")), [f"◦ {FIRST} not asked yet · {words.ONCE['rows']} · {WHO}"]
        )
        self.assertEqual(
            self.lenses(self.done(scene, "notes = [1]\n")), [f"◦ {FIRST} nothing found in this change · {WHO}"]
        )

    def test_one_that_waits_for_rows_no_review_could_answer_says_so(self):
        scene = self.scene()
        Router(self)
        answers(scene, {"is_error": True, "exit": 1})
        self.assertIn(f"◦ {FIRST} not asked yet · {words.ONCE['rows']} · {WHO}", self.done(scene, "notes = []\n"))

    def test_one_that_waits_for_the_commands_says_so(self):
        scene = self.scene(command="test -f passes")
        Router(self)
        block = self.done(scene, "notes = []\n")
        self.assertEqual(self.lenses(block), [f"◦ {FIRST} not asked yet · {words.ONCE['commands']} · {WHO}"])
        scene.write("passes", "\n")
        block = self.done(scene, "notes = [1]\n")
        self.assertEqual(self.lenses(block), [f"◦ {FIRST} nothing found in this change · {WHO}"])

    def test_one_that_gave_no_answer_says_so_after_the_mend_and_never_that_it_saw_it(self):
        scene = self.scene()
        Router(self, (500, {"error": {}}))
        self.assertIn(f"◦ {FIRST} not reviewed · ", " ".join(self.done(scene, "notes = []\n")))
        block = self.lenses(self.done(scene, "notes = [1]\n"))
        self.assertEqual(block, [f"◦ {FIRST} not reviewed · {words.ONCE['lost']} · {WHO}"])

    def test_a_lens_given_to_a_reviewer_that_was_already_asked_says_so(self):
        scene = self.finding(SCOPE, FIRST, THIRD)
        machine.set_reviewer(scene.where, NAMED, name=THIRD, terms=lens.Terms(once=True))
        answers(scene, "yes")
        block = self.lenses(self.done(scene, "notes = [1]\n"))
        self.assertEqual(block, [EARLIER_ONLY, f"◦ {THIRD} not asked · {words.ONCE['had']} · {WHO}"])
        self.assertEqual(len(self.router.asked), 1)

    def test_none_of_them_is_counted_as_worth_a_call(self):
        for said in ({"waits": "made up"}, {"unasked": "made up"}, {"saw": True}, {"why": "made up"}):
            self.assertFalse(words.lens_read(said))
        self.assertTrue(words.lens_read({}))
        self.assertTrue(words.lens_read({**FOUND, "at": ["keep.py:1"]}))


if __name__ == "__main__":
    unittest.main()
