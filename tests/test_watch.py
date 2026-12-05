"""The machine folder keeps the reading's files whole, and watches them: an examination the picker shows, changed
during a call, is told as any file the tool decides by is."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import os
import sys
import time
import unittest

from scene import Scene, shop

from frameloop import claims, machine, watch, words


class KeptTests(unittest.TestCase):
    def test_a_json_file_is_kept_whole_and_read_back_and_a_torn_one_reads_as_none(self):
        scene = Scene(self)
        path = scene.where / "accounts" / "a-b.json"
        machine.keep_json(path, {"claims": ["Counts are kept."]})
        self.assertEqual(machine.read_json(scene.where, path), {"claims": ["Counts are kept."]})
        self.assertEqual(sorted(p.name for p in path.parent.iterdir()), ["a-b.json"])
        path.write_text("{", "utf-8")
        self.assertIsNone(machine.read_json(scene.where, path))
        self.assertIsNone(machine.read_json(scene.where, scene.where / "not-there.json"))

    def test_the_machine_folders_are_told_apart_from_the_project(self):
        scene = Scene(self)
        (scene.where / "writer").mkdir(parents=True)
        self.assertTrue(machine.inside(str(scene.where / "writer")))
        self.assertFalse(machine.inside(str(scene.project)))


class WatchTests(unittest.TestCase):
    def test_the_persons_switch_before_a_sessions_end_is_theirs_at_the_next_start(self):
        scene = Scene(self)
        scene.hook("SessionStart", source="startup")
        scene.by_hand("switch", "on")  # typed in a session with no prompt in it, as a first look at a project is
        scene.hook("SessionEnd", reason="prompt_input_exit")  # lets the session's calls go, and looks at nothing
        said = json.dumps(scene.hook("SessionStart", source="startup"))
        self.assertNotIn(words.OWN_THINGS["switch"], said)  # no other hand is told
        self.assertIsNone(machine.live(scene.where, scene.session).get("alert"))
        self.assertTrue(watch.trust(scene.where, take=False).switch)  # taken as theirs

    def test_own_follows_the_bytes_a_hooks_write_left_and_nothing_else(self):
        scene = Scene(self)
        name = f"{machine.ACCOUNTS}/made-up.json"
        machine.folders(scene.where)
        machine.keep_json(scene.where / name, {"claims": ["Counted."]})
        self.assertTrue(watch.own(scene.where, name))  # no watch kept here, as in a measure's own folder: as before
        scene.hook("SessionStart")
        self.assertFalse(watch.own(scene.where, name))  # watched from now on: no hook wrote these bytes
        watch.kept(scene.where, (name,), lambda: machine.keep_json(scene.where / name, {"claims": ["Counted."]}))
        self.assertTrue(watch.own(scene.where, name))
        machine.keep_json(scene.where / name, {"claims": ["Changed."]})  # another hand, well formed
        self.assertFalse(watch.own(scene.where, name))
        machine.keep_json(scene.where / watch.WATCH, {})
        self.assertFalse(watch.own(scene.where, name))  # a broken watch vouches for nothing

    def test_an_account_stays_the_hooks_own_past_the_chains_bound(self):
        scene = Scene(self)
        scene.hook("SessionStart")
        name = f"{machine.ACCOUNTS}/made-up.json"
        watch.kept(scene.where, (name,), lambda: machine.keep_json(scene.where / name, {"claims": ["Counted."]}))
        for _ in range(watch.KEEP + 4):  # every entry that recorded the write is trimmed away
            watch.kept(scene.where, ())
        held = json.loads((scene.where / watch.WATCH).read_text("utf-8"))
        self.assertLessEqual(len(held["chain"]), watch.KEEP)
        self.assertTrue(watch.own(scene.where, name))  # so no writer is paid to write it again

    def test_an_upgrade_takes_the_accounts_an_older_watch_left_and_writes_none_again(self):
        scene = Scene(self)
        scene.hook("SessionStart")
        kept_, moved = f"{machine.ACCOUNTS}/kept.json", f"{machine.ACCOUNTS}/moved.json"
        for name in (kept_, moved):
            write = lambda name=name: machine.keep_json(scene.where / name, {"claims": [name]})  # noqa: E731
            watch.kept(scene.where, (name,), write)
        held = json.loads((scene.where / watch.WATCH).read_text("utf-8"))
        held.pop(watch.CONTENT)  # as an older release kept it, with no bytes recorded
        machine.write_whole(scene.where / watch.WATCH, json.dumps(held, sort_keys=True) + "\n")
        self.assertTrue(watch.own(scene.where, kept_))  # read as it was before the upgrade
        machine.keep_json(scene.where / moved, {"claims": ["Another hand."]})  # changed since the watch last saw it
        other = f"{machine.ACCOUNTS}/other.json"
        watch.kept(scene.where, (other,), lambda: machine.keep_json(scene.where / other, {"claims": ["New."]}))
        self.assertTrue(watch.own(scene.where, kept_))  # adopted as the older watch left it
        self.assertFalse(watch.own(scene.where, moved))  # another hand's since then is no hook's
        self.assertTrue(watch.own(scene.where, other))

    def test_the_request_boundary_is_the_newest_hand_that_sets_a_place_and_a_row_after_it_is_later(self):
        scene = Scene(self)
        self.assertIsNone(watch.request_boundary(scene.where))
        held = watch._empty()
        watch._append(held, {"by": "hand", "sets": {"": {}}, "ticked": []})
        machine.keep_json(scene.where / watch.WATCH, held)
        self.assertEqual(watch.request_boundary(scene.where), 0)
        self.assertTrue(watch.after({}, None))
        self.assertTrue(watch.after({"watch": {"n": 1}}, 0))
        self.assertFalse(watch.after({"watch": {"n": 0}}, 0))
        self.assertFalse(watch.after({}, 0))

    def test_an_account_another_hand_changes_during_a_call_is_told_as_another_hands(self):
        scene = shop(Scene(self))
        name = f"{machine.ACCOUNTS}/made-up.json"
        machine.keep_json(scene.where / name, {"kept": True})
        self.assertEqual(scene.call(lambda: None), {})
        out = scene.call(lambda: (scene.where / name).write_text("{}\n", "utf-8"))
        self.assertEqual(
            out["hookSpecificOutput"]["additionalContext"], words.foreign(name, words.when("during", "Bash"))
        )  # the hook's own else

    def test_a_hooks_own_write_is_recorded_and_another_hands_before_it_is_still_told(self):
        scene = shop(Scene(self))
        name = f"{machine.ACCOUNTS}/made-up.json"
        self.assertEqual(scene.call(lambda: None), {})
        own = scene.call(lambda: watch.kept(scene.where, (name,), lambda: machine.keep_json(scene.where / name, {})))
        self.assertEqual(own, {})

        def both():
            (scene.where / name).write_text("{}\n", "utf-8")  # another hand first
            watch.kept(scene.where, (name,), lambda: machine.keep_json(scene.where / name, {"kept": True}))

        out = scene.call(both, call="call-2")
        self.assertEqual(
            out["hookSpecificOutput"]["additionalContext"], words.foreign(name, words.when("during", "Bash"))
        )

    def test_rows_a_hook_keeps_are_recorded_by_their_digests_and_a_row_appended_by_hand_is_not(self):
        scene = shop(Scene(self))
        scene.call(lambda: None)
        watch.kept(scene.where, (), rows=({"event": "carries", "claim": "made-up"},))
        with (scene.where / machine.LOG).open("a", encoding="utf-8") as log:
            log.write(json.dumps({"event": "carries", "claim": "forged"}) + "\n")
        known = watch.recorded(scene.where)
        kept = [row for row in machine.tail(scene.where) if claims.digest("row", row) in known]
        self.assertEqual([row["claim"] for row in kept if row.get("event") == "carries"], ["made-up"])


class ShapeTests(unittest.TestCase):
    def test_a_watch_whose_kept_ticks_or_calls_are_out_of_form_is_no_sound_watch(self):
        for case, change in (
            ("a tick that is no digest", lambda held: held["kept"].update(ticks=[{}])),
            ("a call whose tool is no name", lambda held: held["calls"].update(out={"at": 1.0, "tool": ["Bash"]})),
        ):
            with self.subTest(case=case):
                scene = Scene(self)
                held = watch._empty()
                change(held)
                machine.keep_json(scene.where / watch.WATCH, held)
                self.assertEqual(watch._read(scene.where)[1], "broken")
                self.assertEqual(watch.trust(scene.where), watch.Trust(frozenset(), {}, False))


class SwitchedSinceTests(unittest.TestCase):
    def test_switched_since_needs_a_sound_watch_a_time_and_a_hand_write_out_of_any_call(self):
        scene = Scene(self)
        self.assertFalse(watch.switched_since(scene.where, time.time()))  # no watch kept yet
        machine.keep_json(scene.where / watch.WATCH, {})  # well formed JSON, but no sound watch
        self.assertFalse(watch.switched_since(scene.where, time.time()))
        before = time.time()
        code, answer = scene.by_hand("switch", "on")
        self.assertEqual(code, 0, answer)
        self.assertTrue(watch.switched_since(scene.where, before))  # the person's own hand, after the time
        self.assertFalse(watch.switched_since(scene.where, time.time()))  # nothing set since
        self.assertFalse(watch.switched_since(scene.where, "now"))  # no time to stand after
        self.assertFalse(watch.switched_since(scene.where, None))
        scene.hook("SessionStart")
        scene.hook("PreToolUse", tool_name="Bash", tool_use_id="call-1", tool_input={})
        during = time.time()
        machine.set_switch(scene.where, False)  # the person's hand while a call is out: recorded with the call
        self.assertFalse(watch.switched_since(scene.where, during))  # a switch made in a call counts for nothing


class ContentLinkTests(unittest.TestCase):
    @unittest.skipIf(sys.platform == "win32", "a link needs a right Windows hands seldom grant")
    def test_a_link_is_no_plain_file_so_it_digests_to_none(self):
        scene = Scene(self)
        machine.folders(scene.where)
        (scene.where / "target.json").write_text("{}\n", "utf-8")
        os.symlink(scene.where / "target.json", scene.where / "linked.json")
        self.assertIsNone(watch._content(scene.where, "linked.json"))  # a link is never opened, not a failure
        self.assertIsNotNone(watch._content(scene.where, "target.json"))


class FiltersOffTakeTests(unittest.TestCase):
    def test_a_recorded_filters_off_entry_taken_from_the_chain_drops_the_kept_trust(self):
        scene = shop(Scene(self))
        code, answer = scene.by_hand("filters", "on")
        self.assertEqual(code, 0, answer)
        scene.hook("UserPromptSubmit", prompt="Made up.")
        self.assertTrue(watch.trust(scene.where, take=False).filters)
        held, how = watch._read(scene.where)
        self.assertEqual(how, "ok")
        self.assertEqual(held["kept"].get("filters"), "on")
        code, answer = scene.by_hand("filters", "off")
        self.assertEqual(code, 0, answer)
        scene.hook("UserPromptSubmit", prompt="Made up.")
        self.assertFalse(watch.trust(scene.where, take=False).filters)
        held, how = watch._read(scene.where)
        self.assertEqual(how, "ok")
        self.assertNotIn("filters", held["kept"])


if __name__ == "__main__":
    unittest.main()
