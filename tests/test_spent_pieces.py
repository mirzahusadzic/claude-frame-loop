"""Work under tasks the person closed stays closed: a piece every task it serves was closed by the person opens no
more after an edit, runs no command and is read no more, and keeps no plan from finishing, its failed command
among them."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

from scene import Scene, by_command, declared, entry, lay, on_item
from test_checked import handle_for
from test_footprint import work_on
from test_plan_limit import approved_whole
from test_plans import PB, F, approve, command_plan

from frameloop import claims, hooks, words

TASK = "Notes keep the order they came in."
PIECE = "The list keeps notes in the order they came."
CLOSE = {"words": "Settled by hand, and left as it is.", "about": [TASK]}


def planned(scene, command):
    """A task over one piece its command alone shows, approved whole: the piece's handle."""
    items = [declared("T", TASK), entry("C", "The list tests pass.", by_command("Run them.", command), [on_item("T")])]
    approved_whole(scene, lay(items, [(PIECE, ["C"])], title="Order"))
    return handle_for(scene, PIECE)


def standing(scene, said):
    seen = hooks.see(scene.project)
    row = next(each for each in scene.framed()["claims"] if each["words"] == said)
    return seen.shown[("", claims.row_id("", row))].tension


class SpentTests(unittest.TestCase):
    def test_work_under_closed_tasks_stays_closed_after_an_edit(self):
        scene = Scene(self)
        handle = planned(scene, "true")
        work_on(scene, {"list.py": "notes = sorted(notes)\n"}, f"carries {handle}", f"done {handle}")
        approved_whole(scene, lay([], [], title="Close the order", reason=CLOSE, asked=TASK))
        said = "\n".join(work_on(scene, {"list.py": "notes = reversed(notes)\n"}, f"carries {handle}"))
        self.assertNotIn(words.piece_reopened(PIECE, ["list.py"]), said)  # its every task closed: it opens no more
        self.assertEqual(standing(scene, PIECE), "rest")
        self.assertEqual(standing(scene, TASK), "rest")
        again = "\n".join(work_on(scene, {"list.py": "notes = list(notes)\n"}, f"carries {handle}", f"done {handle}"))
        self.assertNotIn(words.piece_unjudged(PIECE), again)  # declared done again: nothing is run or read
        self.assertFalse([call for call in scene.calls("gadfly") if call["argv"][:1] == ["firm"]])

    def test_a_plan_of_closed_tasks_retires(self):
        scene = Scene(self)
        handle = planned(scene, "false")  # its command fails, and the person closes the task above it
        work_on(scene, {"list.py": "notes = sorted(notes)\n"}, f"carries {handle}", f"done {handle}")
        approved_whole(scene, lay([], [], title="Close the order", reason=CLOSE, asked=TASK))
        plan = claims.plan_of(next(each for each in scene.framed()["claims"] if each["words"] == PIECE))
        self.assertIn(plan, hooks.finished(hooks.see(scene.project)))  # what its command last gave counts no more
        approve(scene, command_plan("Export", PB, "B1", F))
        self.assertNotIn(plan, claims.plans(scene.framed()))  # retired at the next approval


if __name__ == "__main__":
    unittest.main()
