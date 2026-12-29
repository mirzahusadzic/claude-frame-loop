"""Edits a step split off left are the smaller step's that makes them again: set aside before its carry or under it,
they are reviewed as its change, and no line of a step still in the plan goes with them."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import difflib
import unittest
from unittest import mock

from reviewed import FINDS, KEEPS, answers, ends, planned, states
from test_footprint import handle_for
from test_passage import begun, edit, mark, over, prompted, sent
from test_unreviewed import NORTH, SOUTH, approved, offered, split_plan, table

from frameloop import claims, compare, piece, review, work

LINES = 90
MATCHER = difflib.SequenceMatcher
FIND = "def find(word):\n    return word\n"


class AfterSplitTests(unittest.TestCase):
    def split(self):
        """A plan whose step FINDS passed, and whose step KEEPS was too large to review and is split in two, its two
        tables still in the work, find() among them in the first one's file."""
        limit = mock.patch.object(review, "LIMIT_BYTES", 5000)
        limit.start()
        self.addCleanup(limit.stop)
        scene = planned(self)
        answers(scene, "yes")
        scene.ended()
        prompted(scene)
        mark(scene, f"carries {handle_for(scene, FINDS)}")
        edit(scene, "north.py", FIND)
        mark(scene, f"done {handle_for(scene, FINDS)}")
        mark(scene, f"carries {handle_for(scene, KEEPS)}")
        edit(scene, "north.py", FIND + table("north", LINES))
        edit(scene, "south.py", table("south", LINES))
        mark(scene, f"done {handle_for(scene, KEEPS)}")
        ends(scene)
        self.assertEqual((states(scene)[FINDS], len(scene.calls())), ("fulfilled", 1))
        prompted(scene)
        approved(scene, *offered(scene, split_plan()))
        return scene

    def aside(self, scene):
        """Both files put away at once, find() with them, by a call of the session's."""
        begun(scene, "aside")
        for name in ("north", "south"):
            (scene.project / f"{name}.py").unlink()
        over(scene, "aside")

    def made_again(self, scene, first=lambda: None):
        """Each table made again under its own step's carry, `first` right after the first carry."""
        north, south = handle_for(scene, NORTH), handle_for(scene, SOUTH)
        mark(scene, f"carries {north}")
        first()
        edit(scene, "north.py", FIND + table("north", LINES))
        mark(scene, f"done {north}")
        mark(scene, f"carries {south}")
        edit(scene, "south.py", table("south", LINES))
        mark(scene, f"done {south}")
        return ends(scene)[1]

    def reviewed(self, scene):
        """Both smaller steps passed on their own table alone, added whole, and find() is still the first step's."""
        found = states(scene)
        self.assertEqual([found[said] for said in (NORTH, SOUTH, FINDS)], ["fulfilled"] * 3)
        self.assertEqual(len(scene.calls()), 3)
        given = sent(scene, 1).split("\n")
        self.assertEqual(sum("] +north_" in line for line in given), LINES)
        self.assertEqual(sum("] +south_" in line for line in given), LINES)
        self.assertEqual(len(given), 2 * LINES)

    def test_edits_set_aside_before_the_carry_are_the_smaller_steps_once_made_again(self):
        scene = self.split()
        self.aside(scene)
        self.made_again(scene)
        self.reviewed(scene)

    def test_edits_set_aside_under_the_carry_are_the_smaller_steps_once_made_again(self):
        scene = self.split()
        self.made_again(scene, lambda: self.aside(scene))
        self.reviewed(scene)

    def test_edits_never_set_aside_are_not_the_smaller_steps(self):
        scene = self.split()
        mark(scene, f"carries {handle_for(scene, NORTH)}")
        mark(scene, f"done {handle_for(scene, NORTH)}")
        answers(scene, "no")
        self.assertIn("no lines changed", ends(scene)[1])
        self.assertEqual(len(scene.calls()), 2)  # its row was looked for in the plan's other steps alone
        # and a step of a plan that stands no more leaves none to be made again
        frame = scene.framed()
        old = claims.row_id("", {**scene.row("", NORTH), "words": KEEPS})
        self.assertEqual(claims.dropped_steps(scene.project, frame), {old})
        for each in (*frame["claims"], *frame["holds"], *frame.get("found", ())):
            each["plan"] = "another"
        self.assertEqual(claims.dropped_steps(scene.project, frame), set())

    def less(self, texts) -> tuple:
        """What stays of the first of `texts`, all a dropped step's, where the work went over the others, and how many
        lines were compared to tell."""
        sizes = []

        def compared(junk, one, other, autojunk=True):
            sizes.append(min(len(one), len(other)))
            return MATCHER(junk, one, other, autojunk=autojunk)

        with (
            mock.patch.object(compare.difflib, "SequenceMatcher", compared),
            mock.patch.object(piece.work, "lines", lambda project, where, tree, path: texts[int(tree)]),
            mock.patch.object(piece.work, "entries", lambda *given: {"notes.py": ("100644", "0")}),
            mock.patch.object(piece.work, "blob", lambda project, where, text: text),
            mock.patch.object(piece.work, "rewritten", lambda project, where, tree, files: files),
        ):
            owners = piece.Owners({"notes.py": ["dropped"] * len(texts[0])})
            trees = tuple(str(n) for n in range(1, len(texts)))
            files = piece._less(None, None, owners, "0", trees, frozenset({"dropped"}))
        return (files["notes.py"] or ("", ""))[1].splitlines(True), sum(sizes)

    def test_what_was_set_aside_is_found_by_comparing_only_what_differs(self):
        old = [f"note_{n % 7} = 1\n" for n in range(600)]
        middle = [[*old[: 300 - cut], *old[300 + cut :]] for cut in (50, 100, 150)]
        self.assertEqual(self.less([old, *middle]), (middle[-1], 0))  # set aside bit by bit
        self.assertEqual(
            self.less([old, [], old[:200], old[:400]]), ([], 0)
        )  # at once, and made again in several edits

    def undone(self, texts, *cuts) -> tuple:
        """The first of `texts`, all a dropped step's but what its `cuts` took out, as if that step had never done what
        the others, which the work went over, undid of it; whose its lines then are, and how many were compared."""
        sizes = []

        def compared(junk, one, other, autojunk=True):
            sizes.append(min(len(one), len(other)))
            return MATCHER(junk, one, other, autojunk=autojunk)

        with (
            mock.patch.object(compare.difflib, "SequenceMatcher", compared),
            mock.patch.object(piece.work, "lines", lambda project, where, tree, path: texts[int(tree)]),
            mock.patch.object(piece.work, "entries", lambda *given: {"notes.py": ("100644", "0")}),
            mock.patch.object(piece.work, "blob", lambda project, where, text: text),
            mock.patch.object(piece.work, "rewritten", lambda project, where, tree, files: files),
            mock.patch.object(piece, "_its_own", lambda *given: set()),  # what it took out was the project's before
        ):
            owners = piece.Owners({"notes.py": ["dropped"] * len(texts[0])})
            owners.taken = {"notes.py": cuts}
            trees = tuple(str(n) for n in range(1, len(texts)))
            made, files = piece._undone(None, None, None, owners, "0", trees, frozenset({"dropped"}), "smaller")
        self.assertEqual(made.windows, ((piece.BACK, files),))
        left = (files["notes.py"] or ("", ""))[1].splitlines(True)
        return left, made.get("notes.py", []), sum(sizes)

    def test_what_was_set_aside_of_a_split_step_is_found_so_too(self):
        old = [f"note_{n % 7} = 1\n" for n in range(600)]
        middle = [[*old[: 300 - cut], *old[300 + cut :]] for cut in (50, 100, 150)]
        self.assertEqual(self.undone([old, *middle]), (middle[-1], ["dropped"] * 300, 0))  # set aside bit by bit
        again = [old, [], old[:200], old[:400]]
        self.assertEqual(self.undone(again), ([], [], 0))  # at once, and made again in several edits

    def test_what_was_put_back_is_found_by_comparing_only_what_differs(self):
        old = [f"note_{n % 7} = 1\n" for n in range(600)]
        cut = work.Cut(300, 300, "dropped", True, "0", 0, 40, claims.digest("taken", "".join(old[:40])))
        whole = [*old[:300], *old[:40], *old[300:]]  # each of its forty lines like the many around them
        kept = [*["dropped"] * 300, *[None] * 40, *["dropped"] * 300]
        self.assertEqual(self.undone([old, whole], cut), (whole, kept, 40))


if __name__ == "__main__":
    unittest.main()
