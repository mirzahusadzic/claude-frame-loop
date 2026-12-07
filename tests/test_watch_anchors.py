"""A broken watch keeps nothing a forged anchor offers, and an approval's request boundary outlives the chain."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import unittest
from unittest import mock

from scene import Scene, claim, frame, plan, shop

from frameloop import approval, claims, hooks, ledger, machine, watch, words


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


class BoundaryTests(unittest.TestCase):
    def test_a_boundary_outlives_many_trims_and_refuses_the_request_before_it(self):
        scene = shop(Scene(self))
        scene.hook("SessionStart")
        old = plan("Old notes are counted.", rest="Old notes are listed.")
        old.update(title="Old notes", asked="Keep the old notes.", laid=ledger.laid_of("Keep the old notes."))
        scene.sent(old["asked"])
        machine.approve(scene.where, [], {"": approval.set_of(scene.framed())})
        boundary = watch.request_boundary(scene.where)
        self.assertIsNotNone(boundary)
        new = plan("New notes are counted.", rest="New notes are listed.")
        new.update(title="New notes", asked="Keep the new notes.", laid=ledger.laid_of("Keep the new notes."))
        scene.sent(new["asked"])
        self.assertEqual(hooks.prompts(scene.where, current=True), {ledger.asked_digest(new["asked"])})

        with mock.patch.object(watch, "KEEP", 4):
            for _ in range(12):
                watch.kept(scene.where, ())

        held, how = watch._read(scene.where)
        self.assertEqual(how, "ok")
        self.assertEqual(held.get("boundary"), boundary)
        self.assertNotIn(str(boundary), held["chain"])
        self.assertLessEqual(len(held["chain"]), watch.KEEP)
        self.assertEqual(watch.request_boundary(scene.where), boundary)
        self.assertEqual(hooks.prompts(scene.where, current=True), {ledger.asked_digest(new["asked"])})

        refused = scene.propose(old)
        self.assertIsNone(refused["id"])
        self.assertEqual(refused["said"], words.no_request(scene.project.name))
        kept = scene.propose(new)
        self.assertIsNotNone(kept["id"])

    def test_a_public_main_watch_without_a_boundary_still_loads(self):
        scene = shop(Scene(self))
        scene.hook("SessionStart")
        held, how = watch._read(scene.where)
        self.assertEqual(how, "ok")
        boundary = held.pop("boundary", None)
        self.assertIsNotNone(boundary)
        last = held["chain"][str(watch._numbers(held)[-1])]
        last["state"] = claims.digest("watch-state", held["files"], held["calls"], held["kept"])
        machine.keep_json(scene.where / watch.WATCH, held)
        self.assertEqual(watch._read(scene.where)[1], "ok")
        self.assertEqual(watch.request_boundary(scene.where), boundary)

    def test_a_public_main_watch_that_trimmed_its_approval_refuses_a_stale_request(self):
        scene = shop(Scene(self))
        scene.hook("SessionStart")
        old = plan("Old notes are counted.", rest="Old notes are listed.")
        old.update(title="Old notes", asked="Keep the old notes.", laid=ledger.laid_of("Keep the old notes."))
        scene.sent(old["asked"])
        machine.approve(scene.where, [], {"": approval.set_of(scene.framed())})
        scene.sent("Keep the new notes.")
        with mock.patch.object(watch, "KEEP", 4):
            for _ in range(12):
                watch.kept(scene.where, ())
        held, how = watch._read(scene.where)
        self.assertEqual(how, "ok")
        held.pop("boundary")
        last = held["chain"][str(watch._numbers(held)[-1])]
        last["state"] = claims.digest("watch-state", held["files"], held["calls"], held["kept"])
        machine.keep_json(scene.where / watch.WATCH, held)

        self.assertIsNone(watch.request_boundary(scene.where))
        self.assertEqual(hooks.prompts(scene.where, current=True), set())
        self.assertIn(ledger.asked_digest(old["asked"]), hooks.prompts(scene.where, current=False))

    def test_a_public_main_watch_that_trimmed_its_approval_takes_the_next_message_as_the_request(self):
        scene = shop(Scene(self))
        scene.hook("SessionStart")
        scene.sent("Keep the old notes.")
        machine.approve(scene.where, [], {"": approval.set_of(scene.framed())})
        scene.sent("Keep the new notes.")  # a prompt takes the approval, so the chain may trim it
        with mock.patch.object(watch, "KEEP", 4):
            for _ in range(12):
                watch.kept(scene.where, ())
        held, how = watch._read(scene.where)
        self.assertEqual(how, "ok")
        held.pop("boundary")  # as public main kept it, its approval trimmed away
        last = held["chain"][str(watch._numbers(held)[-1])]
        last["state"] = claims.digest("watch-state", held["files"], held["calls"], held["kept"])
        machine.keep_json(scene.where / watch.WATCH, held)
        self.assertEqual(hooks.prompts(scene.where, current=True), set())  # nothing older can be shown to stand
        scene.sent("Count the notes.")  # their next message, after the upgrade
        self.assertEqual(hooks.prompts(scene.where, current=True), {ledger.asked_digest("Count the notes.")})

    def test_a_boundary_not_in_its_form_breaks_the_watch(self):
        scene = shop(Scene(self))
        scene.hook("SessionStart")
        machine.approve(scene.where, [], {"": approval.set_of(scene.framed())})
        held, _ = watch._read(scene.where)
        self.assertIn("boundary", held)
        stale = json.loads(json.dumps(held))
        stale["boundary"] = 0
        stale["chain"][str(watch._numbers(stale)[-1])]["state"] = watch._state(stale)
        machine.keep_json(scene.where / watch.WATCH, stale)
        self.assertEqual(watch._read(scene.where)[1], "broken")
        for bad in ("0", -1, watch._numbers(held)[-1] + 1):
            with self.subTest(bad=bad):
                altered = json.loads(json.dumps(held))
                altered["boundary"] = bad
                altered["chain"][str(watch._numbers(altered)[-1])]["state"] = watch._state(altered)
                machine.keep_json(scene.where / watch.WATCH, altered)
                self.assertEqual(watch._read(scene.where)[1], "broken")
        empty = watch._empty()
        empty["boundary"] = 0
        machine.keep_json(scene.where / watch.WATCH, empty)
        self.assertEqual(watch._read(scene.where)[1], "broken")


class LicenceHandTests(unittest.TestCase):
    def test_hand_entry_takes_hand_branch_only_for_a_look_outside_a_call(self):
        """Calls the private helper because the road is a form check of the hand branch."""
        kept = {"ticks": [], "sets": {}, "switch": "off", "upto": 0}
        look = {
            "chain": {"0": {"n": 0, "by": "hand", "look": True, "during": [], "at": 1000.0}},
            "kept": dict(kept),
            "calls": {},
        }
        self.assertTrue(watch._licence(look, 0, set()))
        plain = {
            "chain": {"0": {"n": 0, "by": "hand", "at": 1000.0}},
            "kept": dict(kept),
            "calls": {},
        }
        self.assertFalse(watch._licence(plain, 0, set()))
        in_call = {
            "chain": {
                "0": {
                    "n": 0,
                    "by": "hook",
                    "event": "PreToolUse",
                    "session": "s",
                    "call": "c1",
                    "at": 1000.0,
                },
                "1": {"n": 1, "by": "hand", "look": True, "during": [], "at": 1010.0},
            },
            "kept": dict(kept),
            "calls": {},
        }
        self.assertFalse(watch._licence(in_call, 1, set()))


if __name__ == "__main__":
    unittest.main()
