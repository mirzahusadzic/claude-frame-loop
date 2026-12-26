"""A step declared done that changed no lines, as one whose work lies outside the repository: its rows and each lens
say just that, no call is made for it, and nothing of it holds the turn."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

from reviewed import KEEPS, ends, session_told, states
from scene import told_rows
from test_lens_told import FIRST, SCOPE, SECOND, ticked

WHY = "not reviewed · no lines changed"


class NoLinesTests(unittest.TestCase):
    def finished(self, state, *lenses):
        scene = ticked(self, *lenses)
        scene.declare("", KEEPS)
        scene.done(KEEPS)
        out, block = ends(scene)
        self.assertNotIn("decision", out, block)  # nothing the agent could mend holds its turn
        self.assertEqual(scene.calls(), [])
        self.assertEqual(states(scene)[KEEPS], state)
        return block.split("\n"), session_told(scene)

    def test_its_rows_say_that_no_lines_changed(self):
        block, told = self.finished("unreviewed", SCOPE, FIRST)
        self.assertIn(f"! not reviewed {KEEPS} · no lines changed", told_rows("\n".join(block)))
        self.assertIn(f"«{KEEPS}»: {WHY}", told)
        self.assertNotIn("not carried", "\n".join([*block, told]))

    def test_so_does_each_lens_with_scope_off(self):
        block, told = self.finished("skipped", FIRST, SECOND)
        for name in (FIRST, SECOND):
            self.assertIn(["◦", name, *WHY.split()], [line.split() for line in block])
        self.assertIn(f"frame-loop · {FIRST}, {SECOND} · {WHY}", told)
        self.assertNotIn("not carried", "\n".join([*block, told]))


if __name__ == "__main__":
    unittest.main()
