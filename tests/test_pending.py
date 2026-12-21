"""Work that waits for a plan: when it begins, which plan may take it, and when it stays outside every plan."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

from scene import Scene, entry, lay
from test_footprint import Q
from test_pieces import P, R, S

from frameloop import claims, machine, piece, steps, work


class PendingTests(unittest.TestCase):
    def test_work_before_a_midturn_approval_is_no_pieces_pending_work(self):
        scene = Scene(self)
        scene.fakes()
        machine.set_switch(scene.where, True)
        scene.hook("UserPromptSubmit", prompt="Keep notes in order.")
        scene.write("list.py", "notes = [1]\n")
        scene.picked(lay([entry("R", R)], [(P, ["R"])], asked="Keep notes in order."), "--ticked", "0")
        self.assertNotIn("decision", scene.hook("Stop", stop_hook_active=False))

        handle = next(h for key, h in steps.handles(claims.load(scene.project)).items() if key[0] == "")
        scene.hook("UserPromptSubmit", prompt="Now carry it.")
        scene.shell(f": frame-loop carries {handle}", call="late-carry")
        scene.shell(f": frame-loop done {handle}", call="late-done")
        scene.hook("Stop", stop_hook_active=False)

        held = work.chain(scene.project, scene.where)
        owners = piece.owners_at(scene.project, scene.where, held.snaps[-1].tree)
        self.assertEqual(scene.calls(), [])  # none of its work to ask about
        self.assertTrue(piece.outside(owners, "list.py"))
        self.assertIsNone(piece._approved_base([{"event": "prompt"}], 1))

    def test_work_done_while_no_piece_is_carried_is_taken_by_no_piece_carried_later(self):
        scene = Scene(self)
        scene.fakes()
        machine.set_switch(scene.where, True)
        scene.hook("UserPromptSubmit", prompt="Plan A.")
        scene.picked(lay([entry("R", R)], [(P, ["R"])], asked="Plan A."), "--ticked", "0")
        scene.turn(lambda: scene.write("a.py", "a = 1\n"))
        scene.picked(lay([entry("S", S)], [(Q, ["S"])], asked="Made up."), "--ticked", "0")

        frame = claims.load(scene.project)
        key = next(key for key, each in piece.of(frame).items() if each["words"] == P)
        handle = steps.handles(frame)[key]
        scene.hook("UserPromptSubmit", prompt="Carry A now.")
        scene.shell(f": frame-loop carries {handle}", call="carry-a")
        scene.shell(f": frame-loop done {handle}", call="done-a")
        scene.hook("Stop", stop_hook_active=False)

        held = work.chain(scene.project, scene.where)
        owners = piece.owners_at(scene.project, scene.where, held.snaps[-1].tree)
        self.assertTrue(piece.outside(owners, "a.py"))  # no piece takes a line it did not carry
        self.assertEqual(scene.calls(), [])  # a piece with no work of its own is asked nothing about


if __name__ == "__main__":
    unittest.main()
