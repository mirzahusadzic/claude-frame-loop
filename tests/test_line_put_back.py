"""A line changed while no step was carried and put back holds no work, though a step has changed other lines of its
file since: what no step made is held against how it first stood, and what a step changed there is the step's."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import unittest

from reviewed import FINDS, KEEPS, ends, planned
from test_put_back import FileCase, kept

from frameloop import words

SAME = "    return None\n"  # a line that stands twice
TEXT = ["def first():\n", SAME, "\n", "ONE = 1\n", "TWO = 2\n", "THREE = 3\n", "\n", "def last():\n", SAME]
SHARED = "both.py"


class LineTests(FileCase):
    def setUp(self, text=TEXT):
        self.scene, self.now = (
            planned(self, files={SHARED: "".join(text)}),
            {f"n{n}": line for n, line in enumerate(text)},
        )

    def puts(self, **lines):
        """The file with some of its lines, by their place, as given: one of them taken out where it is None."""
        self.now = {**self.now, **lines}
        self.scene.write(SHARED, "".join(line for line in self.now.values() if line is not None))

    def step(self, said=KEEPS, **lines):
        self.scene.declare("", said)
        self.puts(**lines)
        self.scene.done(said)

    def began(self):
        """A turn that changed a line for no step, and one whose step changed another."""
        self.puts(n4="TWO = 22\n")
        self.tells(ends(self.scene)[1])
        self.prompt()
        self.step(n0="def begin():\n")

    def test_put_back_after_a_step_changed_other_lines_it_is_told_no_more(self):
        self.began()
        self.tells(ends(self.scene)[1])  # the line still stands changed
        self.prompt()
        self.puts(n4=TEXT[4])
        self.assertEqual(self.counted(), 0)  # the band counts none at once
        self.tells_nothing(ends(self.scene)[1])
        self.assertEqual(kept(self.scene), {})
        self.prompt()
        self.step(FINDS, n8="    return 0\n")
        self.tells_nothing(ends(self.scene)[1])

    def test_put_back_in_the_steps_own_turn_it_is_told_no_more(self):
        self.began()
        self.puts(n4=TEXT[4])
        self.tells_nothing(ends(self.scene)[1])
        self.assertEqual(self.counted(), 0)

    def test_what_a_step_took_out_there_is_the_steps(self):
        self.puts(n4="TWO = 22\n")
        ends(self.scene)
        self.prompt()
        self.step(n0=None, n1=None, n3="ONE = 11\n")
        self.puts(n4=TEXT[4])
        self.tells_nothing(ends(self.scene)[1])

    def test_a_file_made_for_none_that_holds_a_steps_lines_alone_is_told_no_more(self):
        self.changed("made.py", "mine = 1\n")
        self.prompt()
        self.scene.declare("", KEEPS)
        self.scene.write("made.py", "mine = 1\nits = 2\n")
        self.scene.done(KEEPS)
        self.scene.write("made.py", "its = 2\n")
        self.tells_nothing(ends(self.scene)[1])

    def test_with_another_line_still_changed_or_gone_it_is_told(self):
        for case in ({"n5": "THREE = 33\n"}, {"n5": None}, {"n8": None}, {"n2": None}, {"n6": "\n\n"}):
            with self.subTest(case=case):
                self.setUp()
                self.puts(n4="TWO = 22\n")
                ends(self.scene)
                self.prompt()
                self.step(n1=None)  # the step took out a line that reads as another does
                self.puts(n4=TEXT[4], **case)
                self.tells(ends(self.scene)[1])
                self.assertEqual(self.counted(), 1)

    def test_what_cannot_be_held_line_by_line_is_told_as_it_was(self):
        for case, text, mode in (("its mode", TEXT, 0o755), ("no text", [*TEXT, "\0"], 0o644)):
            with self.subTest(case=case):
                self.setUp(text)
                self.puts(n4="TWO = 22\n")
                ends(self.scene)
                self.prompt()
                self.step(n0="def begin():\n")
                self.puts(n4=TEXT[4])
                (self.scene.project / SHARED).chmod(mode)
                self.tells(ends(self.scene)[1])

    def test_the_call_that_puts_it_back_is_told_nothing_of_it(self):
        self.began()
        told = words.strayed([SHARED])
        out = self.scene.call(lambda: self.puts(n4="TWO = 222\n"), tool="Edit", call="one")
        self.assertIn(told, json.dumps(out, ensure_ascii=False))
        out = self.scene.call(lambda: self.puts(n4=TEXT[4]), tool="Edit", call="two")
        self.assertNotIn(told, json.dumps(out, ensure_ascii=False))
        for call, change in (("three", lambda: self.puts(n5=None)), ("four", self.runs)):
            out = self.scene.call(change, tool="Edit", call=call)
            self.assertIn(told, json.dumps(out, ensure_ascii=False))

    def runs(self):
        """The file as it first stood but for the step's line, made one the shell can run."""
        self.puts(n5=TEXT[5])
        (self.scene.project / SHARED).chmod(0o755)


if __name__ == "__main__":
    unittest.main()
