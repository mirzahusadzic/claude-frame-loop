"""What a turn's end says was not read, each time with the true reason: files held back from a review by their names, a
step that had no other file, documents past the limit, work another step took over in the same turn, and a record of
the work before that is gone."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import unittest

from reviewed import FINDS, KEEPS, LISTED, PLAN, SORTED, answers, asked, ends, planned, states, told
from routed import MODEL, Router
from scene import told_rows
from test_taken_lines import begun, turn

from frameloop import lens, machine, review, router

FIRST = lens.OFFERED[0]
KEY = "sk-ant-" + "a1B2" * 12  # in no form of a real key's, but one the screen knows
NOTHING = {"lines": [], "sentence": ""}


def flat(block):
    """The block's lines, each with its columns' space taken together."""
    return told_rows(block)


def says(rows=(), **lenses):
    """A review's whole answer: yes for so many rows, and what each lens asked says."""
    held = told(*[("yes",)] * len(rows))
    items = held["structured_output"] if rows else {}
    return {**held, "structured_output": {**items, "lenses": lenses}}


class WhyTests(unittest.TestCase):
    def scene(self, *lenses, own=None, **more):
        scene = planned(self, **more)
        if lenses:
            machine.set_lenses(scene.where, scene.framed()["claims"][0]["plan"], lenses, ())
        if own:
            machine.set_reviewer(scene.where, router.Named(MODEL, "high"), name=FIRST, terms=own)
        return scene

    def step(self, scene, files, said=KEEPS):
        """One step's files written while it is carried, and what the person reads as the turn ends."""
        scene.declare("", said)
        for path, text in files.items():
            scene.write(path, text)
        scene.done(said)
        return flat(ends(scene)[1])


class HeldBackTests(WhyTests):
    """Files named as keys, hidden or holding a secret, which no review was sent, or not whole."""

    FILES = {"keep.py": "notes = []\n", ".env.py": "word = 1\n", "other.py": f"key = '{KEY}'\nn = 1\n"}

    def test_the_block_names_each_file_held_back_and_the_step_passes_on_the_rest(self):
        scene = self.scene()
        block = self.step(scene, self.FILES)
        self.assertIn("◦ held back .env.py, other.py", block)
        self.assertEqual((asked(scene), states(scene)[KEEPS]), ([[SORTED, LISTED]], "fulfilled"))
        self.assertNotIn(KEY, scene.calls()[0]["stdin"])
        again = self.step(scene, {})  # the same version, reviewed once: nothing of it is told twice
        self.assertFalse([line for line in again if "held back" in line], again)

    def test_a_lens_says_what_it_found_and_the_files_are_named_once_beside_it(self):
        scene = self.scene(lens.SCOPE, FIRST)
        answers(scene, says(rows=(SORTED, LISTED), **{FIRST: NOTHING}))
        block = self.step(scene, self.FILES)
        at = block.index("◦ held back .env.py, other.py")
        self.assertEqual(block[at - 1], f"◦ {FIRST} nothing found in this change")

    def test_a_reviewer_asked_once_names_them_too(self):
        scene, _ = self.scene(FIRST, own=lens.Terms(once=True)), Router(self)  # Scope off: that call alone
        self.assertIn("◦ held back .env.py, other.py", self.step(scene, self.FILES))

    def test_a_step_whose_every_file_was_held_back_says_so_and_never_that_it_has_no_code(self):
        for lenses in ((), (lens.SCOPE, FIRST)):
            with self.subTest(lenses=lenses):
                scene = self.scene(*lenses)
                block = self.step(scene, {".env.py": "word = 1\n", "tests/test_keep.py": "n = 1\n"})
                self.assertIn(f"! not reviewed {KEEPS} · review held back (.env.py)", block)
                self.assertFalse([line for line in block if "no code" in line or line.startswith("◦")], block)
                self.assertEqual((scene.calls(), states(scene)[KEEPS]), ([], "unreviewed"))

    def test_with_scope_off_the_lens_says_so(self):
        block = self.step(self.scene(FIRST), {".env.py": "word = 1\n"})
        self.assertIn(f"◦ {FIRST} not reviewed · review held back (.env.py)", block)

    def test_a_step_with_tests_alone_has_no_code_to_read(self):
        block = self.step(self.scene(), {"tests/test_keep.py": "n = 1\n"})
        self.assertIn(f"! not reviewed {KEEPS} · no code to read", block)
        self.assertFalse([line for line in block if "held back" in line], block)


class PapersTests(WhyTests):
    def test_documents_past_the_limit_are_called_documents_with_no_way_out(self):
        scene = self.scene(lens.SCOPE, FIRST, lens.DOCUMENTS)
        page = "A line of a long page.\n" * (review.LIMIT_BYTES // 20)
        block = self.step(scene, {"keep.py": "notes = []\n", "docs/keep.md": page})
        (line,) = [line for line in block if line.startswith(f"◦ {FIRST}")]
        limit = review.LIMIT_BYTES // 1024
        self.assertRegex(line, rf"^◦ {FIRST} not reviewed · \d+ KB with its documents, limit {limit} KB$")
        self.assertEqual(states(scene)[KEEPS], "fulfilled")

    def test_code_past_the_limit_still_says_what_settles_it(self):
        block = self.step(self.scene(), {"keep.py": "a_line_of_code = 1\n" * (review.LIMIT_BYTES // 15)})
        self.assertTrue([line for line in block if "KB of code" in line and "split it" in line], block)


class TakenOverTests(WhyTests):
    """A step whose every line another rewrote or took out later in the same turn, its rows shown by no other step."""

    ROW = f"! not reviewed {KEEPS} · work taken over by «{FINDS}»"

    def test_lines_another_step_rewrote_in_the_same_turn_are_told_as_its(self):
        scene = begun(self)
        first, second = (lambda text: lambda: scene.write("keep.py", text)), "a = 2\nb = 2\n"
        answers(scene, "yes", "no")
        block = flat(turn(scene, (KEEPS, first("a = 1\nb = 1\n")), (FINDS, first(second))))
        self.assertIn(self.ROW, block)
        calls = [json.loads(each["stdin"]) for each in scene.calls()]
        self.assertEqual([call["task"] for call in calls], [FINDS, KEEPS])  # the last in the change of the other

    def test_a_file_another_step_took_away_in_the_same_turn_is_told_as_its(self):
        scene = begun(self)
        answers(scene, "yes", "no")
        gone = lambda: ((scene.project / "keep.py").unlink(), scene.write("find.py", "found = 1\n"))  # noqa: E731
        self.assertIn(self.ROW, flat(turn(scene, (KEEPS, lambda: scene.write("keep.py", "a = 1\n")), (FINDS, gone))))

    def test_lines_of_an_earlier_turn_and_of_this_one_name_the_steps_that_took_them(self):
        third = "The list is shown on a page."

        def writes(scene, *lines):
            return lambda: scene.write("keep.py", "".join(f"{line}\n" for line in lines))

        for passed in (False, True):
            with self.subTest(passed=passed):
                scene = planned(self, steps=[*PLAN, (third, {"The page holds the list.": "T1"})])
                answers(scene, "yes" if passed else "no")
                turn(scene, (KEEPS, writes(scene, "a = 1", "z = 1")))
                answers(scene, "yes", "yes", "no")
                ours, theirs = (writes(scene, *each, "more = 1") for each in (("a = 1", "z = 1"), ("a = 2", "z = 2")))
                last = writes(scene, "a = 2", "z = 2", "less = 3")
                block = flat(turn(scene, (KEEPS, ours), (FINDS, theirs), (third, last)))
                if passed:  # what it had passed on is gone, so the last look counts, with each step that took a line
                    row = next((line for line in block if SORTED in line), "")
                    self.assertTrue(row.startswith(f"✗ failed {SORTED}"), block)
                    self.assertTrue(row.endswith(f"work taken over by «{FINDS}», «{third}»"), block)
                else:
                    self.assertIn(f"! not reviewed {KEEPS} · work taken over by «{third}»", block)

    def test_a_step_that_took_its_own_lines_out_again_has_no_work(self):
        scene = begun(self)
        kept = scene.project / "keep.py"
        block = flat(turn(scene, (KEEPS, lambda: scene.write("keep.py", "a = 1\n")), (KEEPS, lambda: kept.unlink())))
        self.assertFalse([line for line in block if "taken over" in line], block)


class LostTests(WhyTests):
    """The chain's head taken away by another hand: what a turn changed is read against another base, and said so."""

    def test_a_head_taken_away_is_told_with_what_the_change_was_read_against(self):
        scene = self.scene()
        away = (scene.where / machine.SNAPSHOTS).unlink

        def lost(text):
            block = self.step(scene, {"find.py": text}, FINDS)
            scene.hook("UserPromptSubmit", prompt="Made up.")
            return [line for line in block if "read against" in line]

        said = "turn · read against {} · earlier work not found"
        self.assertEqual(lost("found = 1\n"), [])
        away()  # in the turn
        self.assertEqual(lost("found = 2\n"), [said.format("an empty tree, no commit yet")])
        away()  # between two turns
        scene.hook("UserPromptSubmit", prompt="Made up.")
        self.assertEqual(lost("found = 3\n"), [said.format("the turn's first snapshot")])
        self.assertEqual(lost("found = 4\n"), [])  # said once: the record began again


if __name__ == "__main__":
    unittest.main()
