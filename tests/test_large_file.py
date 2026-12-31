"""A file larger than a review may read, made or changed by two steps in one turn: its lines are followed like those of
any other, so each step's review is given its own part. A file that size is compared by the lines that stand once on
each side, within a bound, and one an earlier release held whole is followed again once no step still holds it."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import difflib
import json
import random
import unittest
from unittest import mock

from reviewed import FINDS, KEEPS, ONE, TWO, approve_plan, asked, ends, planned, states
from scene import declared, entry, lay, on_item
from test_finished_stays_closed import approve, held, next_plan

from frameloop import claims, compare, hooks, piece, review, work

MORE, LESS = "Notes are kept in a book.", "A book has an end."  # the steps of a second plan
LATER = [(MORE, {"Each note has a page.": "T1"}), (LESS, {"The last page says so.": "T2"})]
TASKS = ("Notes make a book.", "The book is short.")


def rows(name, count):
    return "".join(f"{name}_{n} = 'made up text for this row {n}'\n" for n in range(count))


def step(scene, said, name, text):
    scene.declare("", said)
    scene.call(lambda: scene.write(name, text), tool="Write", call=f"{said}-{len(text)}")
    scene.done(said)


def given(scene, row):
    """What the newest review of a step's row was given as added, a line's name each."""
    sent = [json.loads(call["stdin"]) for call in scene.calls()]
    patch = next(each["patch"] for each in reversed(sent) if row in str(each["items"]))
    added = [line.split("] ", 1)[1] for line in patch.split("\n") if "] +" in line]
    return {line[1:].split("_")[0] for line in added if line[1:].strip()}


class LargeFileTests(unittest.TestCase):
    def test_a_file_made_in_two_halves_by_two_steps_has_each_half_reviewed(self):
        scene = planned(self)
        first, second = rows("north", 3600), rows("south", 3600)
        self.assertLess(max(len(first), len(second)), review.LIMIT_BYTES)
        self.assertGreater(len(first + second), review.LIMIT_BYTES)
        step(scene, KEEPS, "big.py", first)
        step(scene, FINDS, "big.py", first + second)
        said = ends(scene)[1]
        self.assertEqual({states(scene)[step] for step in (KEEPS, FINDS)}, {"fulfilled"}, said)
        self.assertEqual([given(scene, "listed once"), given(scene, "A word gives")], [{"north"}, {"south"}])
        # both halves together are more than one review may read, so no task is told passed by its own words
        self.assertEqual({states(scene)[task] for task in (ONE, TWO)}, {"unreviewed"}, said)
        self.assertIn(f"KB of code, limit {review.LIMIT_BYTES // 1024} KB", said)

    def test_a_large_file_from_before_the_plan_is_reviewed_by_what_each_step_changed_in_it(self):
        text = rows("old", 9000)
        scene = planned(self, files={"big.py": text})
        first = text.replace("old_10 =", "north_10 =")
        step(scene, KEEPS, "big.py", first)
        step(scene, FINDS, "big.py", first.replace("old_8000 =", "south_8000 ="))
        said = ends(scene)[1]
        self.assertEqual({states(scene)[task] for task in (ONE, TWO)}, {"fulfilled"}, said)
        self.assertEqual([given(scene, "listed once"), given(scene, "A word gives")], [{"north"}, {"south"}])


class HeldBeforeTests(unittest.TestCase):
    def held_whole(self, made=False, then=lambda scene: None):
        """A plan whose step KEEPS changed a file past the bound of an earlier release, or made it, and what comes
        `then` in that turn, as that release left it."""
        text = rows("old", 60)
        self.scene = planned(self, files=None if made else {"big.py": text})
        self.text = text.replace("old_10 =", "north_10 =")
        then(self.scene)
        with mock.patch.object(work, "TEXT_BYTES", 500):
            step(self.scene, KEEPS, "big.py", self.text)
            ends(self.scene)

    def assertStaysDone(self):
        """Another step of the open plan changes a line of the file: the one done before is not reviewed once more."""
        scene, calls = self.scene, len(asked(self.scene))
        scene.hook("UserPromptSubmit", prompt="Go on.")
        step(scene, FINDS, "big.py", self.text.replace("old_50 =", "south_50 ="))
        said = ends(scene)[1]
        self.assertEqual({states(scene)[task] for task in (ONE, TWO)}, {"fulfilled"}, said)
        self.assertEqual(len(asked(scene)) - calls, 1, said)

    def test_it_is_followed_by_its_lines_once_the_plan_that_held_it_left(self):
        self.held_whole()
        scene = self.scene
        scene.hook("UserPromptSubmit", prompt="Go on.")
        step(scene, FINDS, "find.py", "found = 1\n")
        ends(scene)
        self.assertEqual(len(held(scene)), 1)
        approve_plan(scene, LATER, TASKS, finished=list(held(scene)))
        scene.hook("UserPromptSubmit", prompt="And a book.")
        first = self.text.replace("old_20 =", "page_20 =")
        step(scene, MORE, "big.py", first)
        step(scene, LESS, "big.py", first.replace("old_50 =", "last_50 ="))
        said = ends(scene)[1]
        self.assertEqual({states(scene)[task] for task in TASKS}, {"fulfilled"}, said)
        self.assertEqual([given(scene, "has a page"), given(scene, "last page")], [{"page"}, {"last"}])

    def test_a_done_step_that_holds_it_stays_done_while_its_plan_is_open(self):
        self.held_whole()
        self.assertStaysDone()

    def test_one_whose_every_line_another_step_wrote_over_is_looked_at_once_more(self):
        self.held_whole()
        scene, calls = self.scene, len(asked(self.scene))
        scene.hook("UserPromptSubmit", prompt="Go on.")
        step(scene, FINDS, "big.py", self.text.replace("north_10 =", "south_10 ="))
        said = ends(scene)[1]
        self.assertEqual({states(scene)[task] for task in (ONE, TWO)}, {"fulfilled"}, said)
        self.assertEqual(len(asked(scene)) - calls, 2, said)

    def test_a_step_taken_out_of_its_plan_and_brought_back_holds_it_still(self):
        self.held_whole(made=True)
        every = {cid for _, cid in piece.of(hooks.see(self.scene.project).tree)}
        with mock.patch.object(claims, "retired_steps", return_value=every):  # as its row stands beside the frame too
            self.assertStaysDone()

    def test_it_stays_whole_while_a_step_done_before_may_have_held_it_unknown(self):
        def beside(scene):
            tasks = [declared(f"T{n}", said) for n, said in enumerate(TASKS, 1)]
            each = [entry(f"W{n}", said, rests=[on_item(f"T{n}")]) for n, (_, (said,)) in enumerate(LATER, 1)]
            approve(scene, lay([*tasks, *each], [(MORE, ["W1"]), (LESS, ["W2"])], title="A book"))
            scene.hook("UserPromptSubmit", prompt="Go.")
            step(scene, MORE, "book.py", "pages = 1\n")

        self.held_whole(then=beside)
        scene = self.scene
        scene.hook("UserPromptSubmit", prompt="Go on.")
        step(scene, FINDS, "find.py", "found = 1\n")
        ends(scene)
        approve(scene, next_plan())
        self.assertNotIn(ONE, states(scene))  # the plan that changed the file left
        scene.hook("UserPromptSubmit", prompt="And its end.")
        step(scene, LESS, "big.py", self.text.replace("old_50 =", "last_50 ="))
        ends(scene)
        kept = dict(work.chain(scene.project, scene.where).snaps[-1].owners)["big.py"]
        self.assertIsInstance(kept, work.Whole)


class CompareTests(unittest.TestCase):
    def assertChange(self, old, new, change):
        """The opcodes cover both sides in order, what they call equal is, and none is empty or joined wrong."""
        i = j = 0
        for kind, i1, i2, j1, j2 in change:
            self.assertEqual((i1, j1), (i, j))
            sides = {"insert": (False, True), "delete": (True, False)}.get(kind, (True, True))
            self.assertEqual((i1 < i2, j1 < j2), sides)
            if kind == "equal":
                self.assertEqual(old[i1:i2], new[j1:j2])
            i, j = i2, j2
        self.assertEqual((i, j), (len(old), len(new)))

    def test_a_text_of_an_ordinary_size_is_compared_as_before(self):
        chance = random.Random(3)
        for _ in range(300):
            old, new = ([chance.choice("abcdef") for _ in range(chance.randrange(14))] for _ in range(2))
            as_before = difflib.SequenceMatcher(None, old, new, autojunk=False).get_opcodes()
            self.assertEqual(compare.opcodes(old, new), as_before)

    def test_a_large_text_is_covered_whole_whatever_repeats_in_it(self):
        chance = random.Random(3)
        for gap in (0, 4, compare.GAP):
            with mock.patch.multiple(compare, FINE=-1, GAP=gap):
                for _ in range(1500):
                    old, new = ([chance.choice("abcdefghij") for _ in range(chance.randrange(12))] for _ in range(2))
                    self.assertChange(old, new, compare.opcodes(old, new))

    def test_a_large_text_never_has_two_long_stretches_compared_line_with_line(self):
        old = ["}\n" if n % 3 else f"row_{n}\n" for n in range(30000)]
        new = [line for n, line in enumerate(old) if n % 900] + ["}\n"] * 4000
        asked, plain = [], compare._fine

        def fine(was, now):
            asked.append(len(was) * len(now))
            return plain(was, now)

        with mock.patch.object(compare, "FINE", 1000), mock.patch.object(compare, "_fine", fine):
            change = compare.opcodes(old, new)
        self.assertChange(old, new, change)
        self.assertLessEqual(max(asked), compare.GAP)
        same = sum(i2 - i1 for kind, i1, i2, _, _ in change if kind == "equal")
        self.assertEqual(same, 30000 - 34)  # each line that stayed is known as the same

    def test_a_long_stretch_with_no_line_that_stands_once_is_put_in_the_place_of_the_other(self):
        old, new = ["head\n", *["a\n", "b\n"] * 900, "foot\n"], ["head\n", *["b\n", "b\n", "a\n"] * 800, "foot\n"]
        with (
            mock.patch.object(compare, "FINE", 1000),
            mock.patch.object(compare, "_anchors", wraps=compare._anchors) as looked,
        ):
            change = compare.opcodes(old, new)
        self.assertChange(old, new, change)
        self.assertEqual([kind for kind, *_ in change], ["equal", "replace", "equal"])
        self.assertEqual(looked.call_count, 2)  # the file and then the stretch, which got no shorter

    def test_two_edits_far_apart_are_two_changes_though_no_line_around_them_stands_once_in_the_file(self):
        old = [f"row_{n}\n" for n in range(3000)] * 2
        new = [*old[:200], "first\n", *old[200:2700], "last\n", *old[2700:]]
        with mock.patch.object(compare, "FINE", 1000):
            self.assertEqual(
                compare.opcodes(old, new),
                [
                    ("equal", 0, 200, 0, 200),
                    ("insert", 200, 200, 200, 201),
                    ("equal", 200, 2700, 201, 2701),
                    ("insert", 2700, 2700, 2701, 2702),
                    ("equal", 2700, 6000, 2702, 6002),
                ],
            )

    def test_a_stretch_is_taken_again_so_often_and_no_more(self):
        old = [f"row_{at}\n" for n in range(3000) for at in (n, n - 1)]  # each time the last row alone stands once
        new = [line for row in old for line in (row, "}\n")]
        with (
            mock.patch.object(compare, "FINE", 1000),
            mock.patch.object(compare, "_anchors", wraps=compare._anchors) as looked,
        ):
            change = compare.opcodes(old, new)
        self.assertChange(old, new, change)
        self.assertLessEqual(looked.call_count, 2 * compare.DEEP + 1)

    def test_a_line_known_as_another_steps_is_no_text_to_measure(self):
        self.assertEqual(compare.opcodes(["a\n"], [None, "a\n"]), [("insert", 0, 0, 0, 1), ("equal", 0, 1, 1, 2)])


if __name__ == "__main__":
    unittest.main()
