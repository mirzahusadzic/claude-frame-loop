"""Work that waits for a plan: when it begins, which plan may take it, and when it stays outside every plan."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

from scene import Scene, entry, lay
from test_judged import SAID, asked
from test_pieces import P, R

from frameloop import claims, machine, piece, reading, work


class PendingTests(unittest.TestCase):
    def test_work_before_a_midturn_approval_is_no_pieces_pending_work(self):
        scene = Scene(self)
        scene.fakes(claude={"result": SAID}, gadfly={"readers": {"reading-": "rests"}})
        machine.set_switch(scene.where, True)
        scene.hook("UserPromptSubmit", prompt="Keep notes in order.")
        scene.write("list.py", "notes = [1]\n")
        scene.picked(lay([entry("R", R)], [(P, ["R"])], asked="Keep notes in order."), "--ticked", "0")
        self.assertNotIn("decision", scene.hook("Stop", stop_hook_active=False))

        handle = next(h for key, h in reading.handles(claims.load(scene.project)).items() if key[0] == "")
        scene.hook("UserPromptSubmit", prompt="Now carry it.")
        scene.shell(f": frame-loop carries {handle}", call="late-carry")
        scene.shell(f": frame-loop done {handle}", call="late-done")
        scene.hook("Stop", stop_hook_active=False)

        writer = "\n".join(call["stdin"] for call in scene.calls("claude"))
        held = work.chain(scene.project, scene.where)
        owners = piece.owners_at(scene.project, scene.where, held.snaps[-1].tree)
        self.assertNotIn("notes = [1]", writer)
        self.assertEqual(asked(scene, "reading-"), [])
        self.assertTrue(piece.outside(owners, "list.py"))
        self.assertIsNone(piece._approved_base([{"event": "prompt"}], 1))


if __name__ == "__main__":
    unittest.main()
