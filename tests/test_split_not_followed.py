"""A step split where its work cannot be followed line by line: in a file past the bound of what is read so, in the very
turn that is split, or in a history that reaches back no further. What nobody can tell apart is held, read and asked
about whole, and nothing of it passes on a guess."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest
from unittest import mock

from reviewed import KEEPS, LISTED, ONE, SORTED, ends, planned
from splits import HALVES, LIMIT, Split, counted
from test_footprint import handle_for
from test_passage import edit, mark, prompted
from test_unreviewed import NORTH, SOUTH, approved, offered, split_plan, table

from frameloop import claims, hooks, machine, review, wider, work

OLD, MADE = table("old", 6), table("made", 4)  # lines there before the plan, and lines the large step put beside them
KEPT = "first = 1\n", "last = 1\n"  # the lines around them
FULL, MORE, BARE = (between.join(KEPT) for between in (OLD, OLD + MADE, ""))


class NotFollowedTests(Split):
    def larger(self) -> None:
        """A review reads more from now on, as a file held whole is sent whole, with both its sides."""
        more = mock.patch.object(review, "LIMIT_BYTES", 3 * LIMIT)
        more.start()
        self.addCleanup(more.stop)

    def test_a_file_held_whole_is_read_against_what_stood_before_the_split_step(self):
        whole = mock.patch.object(work, "TEXT_BYTES", 2000)  # so each file of the large step is past it
        whole.start()
        self.addCleanup(whole.stop)
        before, third = {"north.py": table("old", 60)}, table("third", 80)
        self.split({**HALVES, "third.py": third}, before)
        self.larger()
        self.edited("north.py", before["north.py"])  # set aside, as it stood before the large step
        self.away("south.py")
        self.step(NORTH, **{"north.py": HALVES["north.py"]})
        self.step(SOUTH, **{"south.py": HALVES["south.py"]})
        said = self.ended()
        self.assertHeld(said, {"third.py": (80, 0)})  # both sides of the first are read, the lines it wrote over too
        self.assertIn("1 file of a split step, read by no review · third.py", said)
        self.again()
        self.step(SOUTH, "third.py", **{"third.py": third})  # the same work, now that step's own: so it is asked again
        self.assertRead(self.ended())

    def taking_out(self):
        """The large step once more after it was too large: lines taken out of a file, in a turn that has not ended."""
        small = mock.patch.object(review, "LIMIT_BYTES", LIMIT)
        small.start()
        self.addCleanup(small.stop)
        self.scene = planned(self, [(KEEPS, {SORTED: "T1", LISTED: "T1"})], (ONE,), files={"old.py": FULL})
        self.before, self.given = {"old.py": counted(FULL)}, {}
        self.step(KEEPS, **HALVES)
        self.assertIn("KB of code, limit", ends(self.scene)[1])
        prompted(self.scene)
        mark(self.scene, f"carries {handle_for(self.scene, KEEPS)}")
        edit(self.scene, "old.py", BARE)

    def test_lines_taken_out_in_the_turn_that_is_split_are_held_until_a_later_turn_takes_them_out(self):
        self.taking_out()
        approved(self.scene, *offered(self.scene, split_plan()))
        self.sent = len(self.scene.calls())
        self.step(NORTH, *HALVES, **{"north.py": HALVES["north.py"], "old.py": [FULL, BARE]})
        self.step(SOUTH, **{"south.py": HALVES["south.py"]})
        said = self.ended()  # no turn's end yet says whose those lines were, so nobody was asked about them
        self.assertHeld(said, {"old.py": (0, 6)})
        self.assertIn("6 taken out of a split step, read by no review · old.py", said)
        self.again()
        self.step(NORTH, **{"old.py": [FULL, BARE]})
        self.assertRead(self.ended())

    def held(self) -> dict:
        """What of the split step no review read, by file, as a look at the work now tells it."""
        seen = hooks.see(self.scene.project)
        (found,) = wider.unmade(self.scene.project, self.scene.where, seen.tree, seen.snap).values()
        return {path: [one and (len(one[0]), one[1]) for one in each] for path, each in found.items()}

    def test_where_the_history_begins_with_the_split_steps_turn_none_of_what_it_took_out_counts_as_its_own(self):
        def then():
            self.scene.hook("Stop", stop_hook_active=False)
            prompted(self.scene)
            self.step(KEEPS, **{"old.py": BARE})

        self.split({**HALVES, "old.py": MORE}, {"old.py": FULL}, then=then)
        halves = {name: [(90, 0)] for name in HALVES}
        self.assertEqual(self.held(), {**halves, "old.py": [(0, 6)]})  # less the four lines it had made itself
        snaps = work.chain(self.scene.project, self.scene.where).snaps
        ended = next(n for n, snap in reversed(list(enumerate(snaps))) if snap.kind == "turn")
        with mock.patch.object(work, "CHAIN_COMMITS", len(snaps) - ended):
            self.assertEqual(self.held(), {**halves, "old.py": [(0, 10)]})
        with mock.patch.object(work, "TEXT_BYTES", 2000):  # no file is read less from one look to the next: a guard
            self.assertEqual(self.held(), {"old.py": [(0, 6)]})


class NoTurnEndedTests(unittest.TestCase):
    def test_a_step_laid_out_again_before_any_turn_ended_begins_with_nothing_of_the_one_it_replaced(self):
        scene = planned(self)
        approved(scene, *offered(scene, split_plan()))
        self.assertTrue(claims.dropped_steps(scene.project, scene.framed()))
        mark(scene, f"carries {handle_for(scene, NORTH)}")
        (row,) = [each for each in machine.logged(scene.where) if each.get("event") == "marker"]
        self.assertNotIn("split", row)


if __name__ == "__main__":
    unittest.main()
