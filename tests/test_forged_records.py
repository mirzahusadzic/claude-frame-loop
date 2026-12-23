"""A record another hand forged counts for nothing beside a watch it deleted. The results of the commands and the
chain's newest snapshot are read as the hooks' own only where a hook wrote them, and so is the history for Crossings."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import unittest
from unittest import mock

from scene import C, Scene
from test_records_vouched import one_piece

from frameloop import claims, history, hooks, machine, piece, watch, work

GUARD = {"words": "Protected files stay untouched.", "untouched": ["protected/**"]}


class ForgedRecordTests(unittest.TestCase):
    def begun_again(self, scene, looked) -> None:
        """The watch deleted by another hand, then begun again by the band's look and a prompt, or by it alone."""
        (scene.where / watch.WATCH).unlink()
        if looked:
            scene.look(word=machine.copies(scene.where))
        scene.hook("UserPromptSubmit", prompt="Next.")

    def own(self, scene, name) -> bool:
        return watch.own(scene.where, name, (scene.where / name).read_bytes(), strict=True)

    def test_a_result_forged_beside_a_deleted_watch_counts_for_nothing(self):
        for looked in (True, False):
            with self.subTest(looked=looked):
                scene = one_piece(self, [GUARD])
                scene.hook("UserPromptSubmit", prompt="Start.")
                scene.done(C)
                scene.ended()
                scene.hook("UserPromptSubmit", prompt="Change protected work.")
                scene.write("protected/token.txt", "changed\n")
                scene.ended()
                self.assertIn("", hooks.see(scene.project).failing)
                machine.write_whole(scene.where / machine.LAST, "{}\n")  # the rule that did not hold, taken out
                self.begun_again(scene, looked)
                self.assertFalse(self.own(scene, machine.LAST))
                # with no look of the band's the person's ticks count for nothing either, so no check is theirs to know
                gave = {each["result"] for each in machine.lasts(scene.where).values()}
                self.assertEqual(gave, {"unknown"} if looked else set())
                self.assertEqual(bool(watch.trust(scene.where, take=False).ticks), looked)

    def test_a_snapshot_forged_beside_a_deleted_watch_declares_nothing_done(self):
        for looked in (True, False):
            with self.subTest(looked=looked):
                scene = one_piece(self)
                scene.hook("UserPromptSubmit", prompt="Start.")
                frames, tree = claims.load(scene.project), work.snapshot(scene.project, scene.where)
                held, cid = work.chain(scene.project, scene.where), claims.claim_id("", C)
                found = piece.of(frames)[("", cid)]
                paths = piece.footprint(scene.project, scene.where, held, cid)
                address = piece.address(scene.project, scene.where, tree, "", found, paths)
                gave = {piece.checked_at("", found["holds"][0], address): "held"}
                more = {"began": held.snaps[-1].commit, "done": (cid,), "addresses": {cid: address}, "checked": gave}
                fake = work.mark(scene.project, scene.where, tree, "turn", scene.session, **more)
                machine.write_whole(scene.where / machine.SNAPSHOTS, fake + "\n")
                self.begun_again(scene, looked)
                snaps = work.chain(scene.project, scene.where).snaps
                self.assertFalse([snap.done for snap in snaps if snap.done])
                self.assertNotEqual(hooks.see(scene.project).shown[("", cid)].tension, "fulfilled")

    def test_a_history_another_hand_wrote_is_never_recorded_as_the_hooks_own(self):
        scene = Scene(self)
        scene.hook("UserPromptSubmit", prompt="Start.")
        forged = {"version": history.VERSION, "project": scene.where.name, "rows": [{"source": "forged"}]}
        (scene.where / history.NAME).write_text(json.dumps(forged) + "\n", "utf-8")
        with mock.patch.object(history, "keeping", return_value=True):
            for _ in range(2):  # the first left it and took it for its own; the next then wrote on it
                history.remember(scene.where, "", {C: "rests"}, "0" * 64)
                self.assertFalse(self.own(scene, history.NAME))
        self.assertEqual(json.loads((scene.where / history.NAME).read_text("utf-8")), forged)


if __name__ == "__main__":
    unittest.main()
