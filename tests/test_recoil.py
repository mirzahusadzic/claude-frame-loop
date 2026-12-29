"""Equilibrium: a frame rests where every row of it passed or was closed, nothing keeps its place open, every hold is
the person's, and the root is as the person ticked it."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

from scene import C, D, Scene, never_finished, passing, shop

from frameloop import claims, hooks, recoil, words

RULE = {"words": "The payment code stays untouched.", "untouched": ["pay/**"]}


def rested(test):
    """The shop with a path rule, each of its pieces done in a turn of its own work, so each passes as its command
    holds."""
    scene = shop(Scene(test), holds=[RULE, *passing(C, D)])
    scene.turn(lambda: (scene.declare("", C), scene.write("limits/count.py", "counts per client\n"), scene.done(C)))
    scene.turn(lambda: (scene.declare("", D), scene.write("web/page.py", "shows the count\n"), scene.done(D)))
    return scene


def ready(seen, ticks=None, sets=None, failing=None):
    return recoil.ready(
        seen.tree,
        seen.ticks if ticks is None else ticks,
        seen.shown,
        seen.sets if sets is None else sets,
        seen.failing if failing is None else failing,
    )


class ReadyTests(unittest.TestCase):
    def test_ready_is_an_equilibrium_of_the_whole_frame(self):
        never_finished(self)
        scene = rested(self)
        self.assertEqual(hooks.frame_told(scene.project).splitlines()[-1], words.READY)
        scene.write("limits/count.py", "changed\n")  # C's own file: open again
        self.assertNotIn(words.READY, hooks.frame_told(scene.project).splitlines())
        self.assertEqual(scene.standing("", C).tension, "opened")
        scene.turn(lambda: (scene.declare("", C), scene.write("limits/count.py", "counts again\n"), scene.done(C)))
        self.assertIn(words.READY, hooks.frame_told(scene.project).splitlines())

    def test_equilibrium_does_not_hold_while_a_failed_check_keeps_a_place_open(self):
        seen = hooks.see(rested(self).project)
        self.assertTrue(ready(seen))
        self.assertFalse(ready(seen, failing=frozenset({""})))

    def test_equilibrium_does_not_hold_where_the_work_has_moved_since_the_person_ticked_it(self):
        seen = hooks.see(rested(self).project)
        self.assertFalse(ready(seen, sets={"": {"claims": ["Changed words."], "holds": []}}))

    def test_equilibrium_does_not_hold_where_a_hold_is_not_the_persons(self):
        seen = hooks.see(rested(self).project)
        self.assertFalse(ready(seen, ticks=set(seen.ticks) - {claims.hold_tick("", RULE)}))


if __name__ == "__main__":
    unittest.main()
