"""A broken watch keeps nothing a forged anchor offers, and an approval's request boundary outlives the chain."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import unittest

from scene import Scene, claim, frame, shop

from frameloop import approval, claims, hooks, machine, watch, words


class BrokenAnchorTests(unittest.TestCase):
    def test_a_broken_watch_keeps_nothing_a_forged_live_or_log_anchor_offers(self):
        scene = Scene(self)
        held = frame("", [claim("The notes are shown.", step=None, plan="A")])
        scene.frame(held)
        scene.write("README.md")
        scene.commit()
        scene.hook("SessionStart")

        tick = claims.claim_tick("", held, held["claims"][0])
        machine.write_whole(scene.where / approval.FILE, approval.text_of({tick}, {"": approval.set_of(held)}))
        machine.write_whole(scene.where / machine.SWITCH, "on\n")
        kept = {"ticks": [tick], "sets": {"": approval.set_of(held)}, "switch": "on", "upto": -1}
        forged = {**machine.live(scene.where, scene.session)["watch"], "kept": watch._kept_digest(kept)}
        path = machine._live(scene.where, scene.session)
        live = json.loads(path.read_text("utf-8"))
        machine.write_whole(path, json.dumps({**live, "watch": forged}) + "\n")
        machine.log(
            scene.where,
            {"event": "turn", "session": "forger", "tree": "0", "said": "", "watch": forged},
        )
        machine.write_whole(scene.where / watch.WATCH, "{}\n")

        out = scene.hook("UserPromptSubmit", prompt="Use this.")
        seen = hooks.see(scene.project)
        self.assertFalse(seen.on)
        self.assertNotIn(tick, seen.ticks)
        self.assertIn(words.watch_changed(True, words.WHEN_SINCE), json.dumps(out, ensure_ascii=False))

    def test_a_broken_watch_counts_again_from_the_band_look(self):
        scene = shop(Scene(self))
        scene.hook("SessionStart")
        ticked = set(watch.trust(scene.where, take=False).ticks)
        word = machine.copies(scene.where)
        self.assertTrue(ticked)
        self.assertEqual(word["switch"], "on\n")

        (scene.where / watch.WATCH).unlink()
        scene.hook("UserPromptSubmit", prompt="Before the look.")
        self.assertEqual(watch.trust(scene.where, take=False), watch.Trust(frozenset(), {}, False))

        code, answer = scene.look(word=word)
        self.assertEqual(code, 0, answer)
        scene.hook("UserPromptSubmit", prompt="After the look.")
        seen = hooks.see(scene.project)
        self.assertTrue(seen.on)
        self.assertEqual(set(seen.ticks), ticked)
if __name__ == "__main__":
    unittest.main()
