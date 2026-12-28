"""A check whose process dies once its turn is saved: what the turn changed for no step is told all the same, once."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

from desk import FIRST, PASSED, Desk
from test_next_turns_check import GONE, LOOSE, Beside
from test_unfinished import rows

from frameloop import hooks


class DiedTests(Beside):
    """A check whose process died once its turn was saved, with a file changed for no step in that turn."""

    def told(self, desk, turns=2):
        """Of each turn after it, whether its end tells of the file."""
        found = []
        for _ in range(turns):
            desk.prompt(FIRST)
            said = desk.ends(FIRST)
            found.append("outside a task" in said or "linked to a task" in said)
        return found

    def test_the_next_turns_end_tells_the_file_once(self):
        desk = self.under_review(loose="loose.py")
        self.checks[0].kill()
        self.over()
        self.assertEqual(self.told(desk), [True, False])
        self.assertEqual(desk.stand()[0], PASSED)

    def test_one_that_waited_for_the_check_before_it_loses_none_either(self):
        desk = self.under_review()
        for turn, name in ((2, "one.py"), (3, "two.py")):
            desk.prompt(FIRST)
            desk.write(FIRST, name, LOOSE)
            self.checks.append(self.check(desk, FIRST))
            self.saved(desk, turn)
        self.checks[2].kill()
        self.over()
        kept = [row.get("outside", {}).get("paths") for row in rows(desk, "turn")]
        self.assertEqual(kept, [None, ["one.py"]])
        self.assertEqual(self.told(desk), [True, False])
        self.assertEqual(rows(desk, "turn")[-1]["outside"]["paths"], ["one.py", "two.py"])

    def test_what_it_kept_stands_beside_the_newest_turns_until_a_plan_is_approved_after_it(self):
        desk = Desk(self, (FIRST,))
        seen = hooks.see(desk.scene.project)
        knows = {"pieces": hooks._pieces_now(seen)}
        told = {"event": "turn", "outside": {**knows, "paths": ["told.py"], "before": {"told.py": "a"}}}
        lost = {**knows, "paths": ["lost.py", "told.py"], "unlinked": ["lost.py"], "before": {"told.py": "b"}}
        died = {"event": "ended", "session": FIRST, "commit": "c", "pid": GONE, "outside": lost}
        held = {"paths": ["lost.py", "told.py"], "unlinked": ["lost.py"], "before": {"told.py": "a"}}
        self.assertEqual(hooks._outside_held(seen.tree, [told, died]), held)
        self.assertEqual(hooks._never_told(seen.tree, [told, died]), {"lost.py"})
        before = {**died, "outside": {**lost, "pieces": []}}  # it knew none of the plan's steps
        for rows_ in ([told], [told, before], [told, {**died, "outside": None}]):
            self.assertEqual(hooks._outside_held(seen.tree, rows_), told["outside"])
            self.assertEqual(hooks._never_told(seen.tree, rows_), set())

    def test_a_file_put_back_before_then_is_not_told(self):
        desk = self.under_review(loose="loose.py")
        self.checks[0].kill()
        self.over()
        (desk.scene.project / "loose.py").unlink()
        self.assertEqual(self.told(desk), [False, False])


if __name__ == "__main__":
    unittest.main()
