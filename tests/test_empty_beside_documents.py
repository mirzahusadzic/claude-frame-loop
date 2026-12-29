"""A step declared done with nothing done for it is told so, also where documents changed in the same turn: they are the
work of the step that wrote them, or of none. A step that wrote documents, or only commits them, ends as ever. And where
no other step holds code to look in, nobody is asked and the report names no reviewer."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

from reviewed import answers, ends, states, told
from scene import Scene, declared, entry, lay, on_item
from test_elsewhere import approve_all

from frameloop import hooks, machine, words

GUIDED, FOUND = "The guide tells how notes are sorted.", "Notes are found by a word."  # the tasks
PAGE, SEARCH = "The guide says how the list sorts.", "A search gives each note that holds a word."  # the steps
UNCHANGED = "not reviewed · no lines changed"
NAMED = "reviewer Opus"  # as the report's last line begins


class Desk(unittest.TestCase):
    def desk(self, on=True, second=SEARCH):
        """A plan of two tasks and a step for each, the first one's a page, approved, with every row answered no."""
        scene = Scene(self)
        scene.write("list.py", "notes = []\n")
        items = [
            declared("T1", GUIDED),
            declared("T2", FOUND),
            entry("R1", "The guide names the order.", rests=[on_item("T1")]),
            entry("R2", "A word gives the notes that hold it.", rests=[on_item("T2")]),
        ]
        approve_all(scene, lay(items, [(PAGE, ["R1"]), (second, ["R2"])]))
        machine.set_switch(scene.where, on)
        scene.fakes(claude={"reviews": ["no"]})
        scene.hook("UserPromptSubmit", prompt="Made up.")
        return scene

    def step(self, scene, said, files=None):
        """A step carried, its files written, each of no text taken out, and the step declared done."""
        scene.declare("", said)
        for path, text in (files or {}).items():
            if text is None:
                (scene.project / path).unlink()
            else:
                scene.write(path, text)
        scene.done(said)

    def ended(self, scene):
        """The turn's end: whether Claude was sent back, and the report the person read, as one line."""
        out, block = ends(scene)
        return out.get("decision") == "block", " ".join(block.split())

    def finished(self, scene):
        return len(hooks.finished(hooks.see(scene.project)))


class EmptyTests(Desk):
    """What a step without a change of its own comes to, and what still ends as documents."""

    def test_beside_a_step_of_a_page_it_is_told_and_sent_back_in_either_order(self):
        for first, then in (
            ((PAGE, {"guide.md": "By day.\n"}), (SEARCH, None)),
            ((SEARCH, None), (PAGE, {"guide.md": "By day.\n"})),
        ):
            with self.subTest(first=first[0]):
                scene = self.desk()
                self.step(scene, *first)
                self.step(scene, *then)
                back, block = self.ended(scene)
                self.assertEqual((states(scene)[GUIDED], states(scene)[FOUND]), ("documents", "unreviewed"))
                self.assertIn(UNCHANGED, block.replace(f" {SEARCH}", ""))
                self.assertTrue(back)
                self.assertEqual((self.finished(scene), scene.calls()), (0, []))

    def test_beside_a_page_no_step_wrote_it_is_told_too(self):
        scene = self.desk()
        scene.write("other.md", "A guide to something else.\n")  # by a hand, before any step is named
        self.step(scene, SEARCH)
        self.ended(scene)
        self.assertEqual(states(scene)[FOUND], "unreviewed")

    def test_a_blank_line_is_no_work(self):
        scene = self.desk()
        self.step(scene, PAGE, {"guide.md": "By day.\n"})
        self.step(scene, SEARCH, {"other.md": "\n\n"})
        self.ended(scene)
        self.assertEqual(states(scene)[FOUND], "unreviewed")

    def test_sent_back_once_it_is_then_asked_of_the_person(self):
        scene = self.desk()
        self.step(scene, PAGE, {"guide.md": "By day.\n"})
        self.step(scene, SEARCH)
        self.assertTrue(self.ended(scene)[0])
        scene.done(SEARCH)  # nothing to change, and said so
        self.assertIsNone(ends(scene, stop_hook_active=True)[0].get("decision"))
        self.assertIsNotNone(machine.live(scene.where, scene.session)["asks"])

    def test_code_another_step_wrote_still_shows_its_row(self):
        scene = self.desk()
        self.step(scene, PAGE, {"guide.md": "By day.\n", "find.py": "def find(word): ...\n"})
        self.step(scene, SEARCH)
        answers(scene, told(("yes", "The change adds it.")))
        self.ended(scene)
        self.assertEqual(states(scene)[FOUND], "fulfilled")

    def test_with_the_check_off_it_is_skipped_and_never_told_as_documents(self):
        scene = self.desk(on=False)
        self.step(scene, PAGE, {"guide.md": "By day.\n"})
        self.step(scene, SEARCH)
        _, block = self.ended(scene)
        self.assertEqual((states(scene)[GUIDED], states(scene)[FOUND]), ("documents", "open"))
        self.assertIn(f"{words.STATE_SKIPPED} 2 {FOUND}", block)

    def test_a_page_the_next_step_wrote_over_or_put_back_stays_the_work_of_its_own_step(self):
        again = "The guide reads as one text."
        for later, mine, theirs in (
            (False, "By day.\n", "By their day.\n"),
            (True, "By day.\n", "By their day.\n"),
            (True, None, "Old.\n"),
        ):
            with self.subTest(later=later, mine=mine):
                scene = self.desk(second=again)
                scene.write("guide.md", "Old.\n")
                ends(scene)  # it stood before the plan's work
                scene.hook("UserPromptSubmit", prompt="Made up.")
                self.step(scene, PAGE, {"guide.md": mine})
                if later:
                    ends(scene)
                    scene.hook("UserPromptSubmit", prompt="Made up.")
                self.step(scene, again, {"guide.md": theirs, "more.md": "And more.\n"})
                self.ended(scene)
                self.assertEqual((states(scene)[PAGE], states(scene)[again]), ("documents", "documents"))
                self.assertEqual(self.finished(scene), 1)


class NamedTests(Desk):
    """The report names a reviewer only where one was asked."""

    def test_nobody_is_named_where_no_other_step_holds_code(self):
        scene = self.desk()
        self.step(scene, PAGE, {"guide.md": "By day.\n"})
        self.step(scene, SEARCH)
        _, block = self.ended(scene)
        self.assertIn(UNCHANGED, block.replace(f" {SEARCH}", ""))
        self.assertEqual(scene.calls(), [])
        self.assertNotIn(NAMED, block)

    def test_who_looked_in_another_steps_code_is(self):
        scene = self.desk()
        self.step(scene, PAGE, {"find.py": "def find(word): ...\n"})
        self.step(scene, SEARCH)
        _, block = self.ended(scene)
        self.assertIn(NAMED, block)


if __name__ == "__main__":
    unittest.main()
