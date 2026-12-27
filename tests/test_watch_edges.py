"""The watch's edge paths: the first close, a deleted record, a refused lock, the session's end, and every unsound
chain."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import time
import unittest
from pathlib import Path
from unittest import mock

from scene import Scene, claim, frame, shop

from frameloop import approval, claims, hooks, machine, watch, words


class CloseBaselineTests(unittest.TestCase):
    def test_close_on_the_first_look_logs_a_row_with_no_head(self):
        scene = Scene(self)
        scene.write("count.py", "count = 1\n")
        scene.commit()
        self.assertFalse((scene.where / watch.WATCH).exists())
        seen = watch.close(
            scene.where,
            scene.project,
            "Stop",
            scene.session,
            lambda late: {"event": "turn", "session": scene.session, "said": "made up"},
        )
        self.assertEqual(seen.changes, [])
        rows = machine.logged(scene.where)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["watch"]["n"], -1)
        self.assertEqual(rows[0]["watch"]["head"], "")
        self.assertEqual(seen.anchor["n"], 0)
        self.assertEqual(seen.trust, watch.Trust(frozenset(), {}, False))


class KeptDeletedTests(unittest.TestCase):
    def test_kept_deleting_a_tracked_file_drops_it_from_the_record(self):
        scene = shop(Scene(self))
        scene.call(lambda: None)
        name = "proposals/9.json"
        self.assertTrue(watch.kept(scene.where, (name,), lambda: machine.keep_json(scene.where / name, {"n": 1})))
        held, how = watch._read(scene.where)
        self.assertEqual(how, "ok")
        self.assertIn(name, held["files"])
        self.assertTrue(watch.kept(scene.where, (name,), lambda: (scene.where / name).unlink()))
        held, how = watch._read(scene.where)
        self.assertEqual(how, "ok")
        self.assertNotIn(name, held["files"])
        self.assertNotIn(name, machine._hashes(scene.where, scene.project))


class KeptLockedTests(unittest.TestCase):
    def test_kept_without_the_lock_writes_rows_but_records_nothing(self):
        scene = shop(Scene(self))
        scene.call(lambda: None)
        before = len(machine.logged(scene.where))
        row = {"event": "carries", "claim": "made-up"}
        with mock.patch.object(machine, "_locked", side_effect=machine.Locked()):
            self.assertTrue(watch.kept(scene.where, (), rows=(row,)))
        rows = machine.logged(scene.where)
        self.assertEqual(len(rows), before + 1)
        self.assertEqual(rows[-1]["claim"], "made-up")
        self.assertNotIn(claims.digest("row", rows[-1]), watch.recorded(scene.where))


class EndTests(unittest.TestCase):
    def test_end_with_no_watch_writes_nothing(self):
        scene = Scene(self)
        watch.end(scene.where, scene.session)
        self.assertEqual(watch._read(scene.where), (None, "absent"))
        self.assertFalse((scene.where / watch.WATCH).exists())
        self.assertEqual(watch.out(scene.where), [])

    def test_end_lets_go_only_the_session_that_ended(self):
        scene = shop(Scene(self))
        scene.hook("PreToolUse", tool_name="Bash", tool_use_id="call-a", tool_input={})
        mine = scene.session
        scene.session = "another-session"
        scene.hook("PreToolUse", tool_name="Agent", tool_use_id="call-b", tool_input={})
        scene.session = mine
        self.assertEqual(set(watch.out(scene.where)), {"Bash", "Agent"})
        watch.end(scene.where, mine)
        self.assertEqual(watch.out(scene.where), ["Agent"])
        held, how = watch._read(scene.where)
        self.assertEqual(how, "ok")
        last = held["chain"][str(max(int(key) for key in held["chain"]))]
        self.assertEqual((last["by"], last["event"], last["session"]), ("hook", "SessionEnd", mine))


class ClosedTests(unittest.TestCase):
    def test_a_session_the_watch_holds_nothing_of_is_not_told_as_ended(self):
        scene = Scene(self)
        scene.hook("SessionStart")
        scene.hook("SessionEnd", reason="clear")
        self.assertTrue(watch.closed(scene.where, scene.session))
        self.assertFalse(watch.closed(scene.where, "one-nobody-knows"))
        (scene.where / machine.WATCH).write_text("{", "utf-8")
        self.assertFalse(watch.closed(scene.where, scene.session))  # nor any, where the watch cannot be read


class AnchorTests(unittest.TestCase):
    def test_anchor_of_an_empty_chain_names_no_head(self):
        held = watch._empty()
        found = watch.anchor_of(held)
        self.assertEqual(found["n"], -1)
        self.assertEqual(found["head"], "")
        self.assertEqual(found["kept"], watch._kept_digest(held["kept"]))


class OpenedTests(unittest.TestCase):
    def test_a_newer_anchor_breaks_the_chain_and_a_rewritten_one_does_too(self):
        scene = shop(Scene(self))
        scene.hook("SessionStart")
        held, how = watch._read(scene.where)
        self.assertEqual(how, "ok")
        live = machine.live(scene.where, scene.session)
        self.assertIsInstance(live.get("watch"), dict)
        numbers = watch._numbers(held)
        # An anchor past the chain's end is cut short.
        past = {"n": numbers[-1] + 1000, "head": "0" * 64, "kept": live["watch"]["kept"]}
        self.assertFalse(watch._anchored(held, [past]))
        # An anchor in range with another head is rewritten.
        other = {"n": numbers[-1], "head": "0" * 64, "kept": live["watch"]["kept"]}
        if other["head"] != live["watch"]["head"]:
            self.assertFalse(watch._anchored(held, [other]))
        else:  # the head is already zeroes: name another digest to mismatch it.
            self.assertFalse(watch._anchored(held, [{"n": numbers[-1], "head": "1" * 64, "kept": "x"}]))

    def test_a_watch_gone_beside_its_anchor_is_told_and_keeps_nothing_until_the_bands_look(self):
        scene = shop(Scene(self))
        scene.hook("SessionStart")
        ticked = set(watch.trust(scene.where, take=False).ticks)
        self.assertTrue(ticked)
        word = {name: (scene.where / name).read_text("utf-8") for name in (approval.FILE, machine.SWITCH)}
        (scene.where / watch.WATCH).unlink()
        looked = watch.look(scene.where, scene.project, "UserPromptSubmit", scene.session)
        self.assertTrue(any(change.name == watch.WATCH and change.kind == "watch-lost" for change in looked.changes))
        self.assertEqual(set(looked.trust.ticks), set())  # an anchor alone restores nothing: it may be forged
        code, _ = scene.by_hand("look", "--session", scene.session, "--waiting", "", given=json.dumps(word))
        self.assertEqual(code, 0)  # the band's look, with the person's word as its store keeps it
        scene.hook("UserPromptSubmit", prompt="Next.")
        self.assertEqual(set(watch.trust(scene.where, take=False).ticks), ticked)  # theirs again

    def test_a_watch_gone_beside_its_anchor_keeps_no_filter_trust_until_the_person_gives_it_again(self):
        scene = shop(Scene(self))
        code, answer = scene.by_hand("filters", "on")
        self.assertEqual(code, 0, answer)
        scene.hook("SessionStart")  # takes the person's trust, and anchors it
        (scene.where / watch.WATCH).unlink()
        looked = watch.look(scene.where, scene.project, "UserPromptSubmit", scene.session)
        self.assertTrue(any(change.kind == "watch-lost" for change in looked.changes))
        self.assertFalse(looked.trust.filters)  # not from an anchor that may be forged
        code, answer = scene.by_hand("filters", "on")  # their own hand, as the alert tells them
        self.assertEqual(code, 0, answer)
        scene.hook("UserPromptSubmit", prompt="Made up.")
        self.assertTrue(watch.trust(scene.where, take=False).filters)
        machine.write_whole(scene.where / machine.FILTERS, "on\n")  # another hand, after the watch is gone again
        (scene.where / watch.WATCH).unlink()
        looked = watch.look(scene.where, scene.project, "UserPromptSubmit", scene.session)
        self.assertFalse(looked.trust.filters)
        self.assertFalse(machine.filters_on(scene.where))

    def test_a_hook_tells_a_watch_its_anchor_no_longer_names(self):
        scene = shop(Scene(self))
        scene.hook("SessionStart")
        live_path = machine._live(scene.where, scene.session)
        held_live = json.loads(live_path.read_text("utf-8"))
        held_live["watch"] = {"n": 9999, "head": "0" * 64, "kept": held_live["watch"]["kept"]}
        machine.write_whole(live_path, json.dumps(held_live) + "\n")
        looked = watch.look(scene.where, scene.project, "UserPromptSubmit", scene.session)
        self.assertTrue(any(change.name == watch.WATCH for change in looked.changes))

    def test_an_unrecorded_log_anchor_cannot_make_a_forged_word_count(self):
        scene = Scene(self)
        held = frame("", [claim("The list is shown.", step=None, plan="A")])
        scene.frame(held)
        scene.write("README.md")
        scene.commit()
        scene.hook("SessionStart")
        tick = claims.claim_tick("", held, held["claims"][0])
        machine.write_whole(scene.where / "approved.json", approval.text_of({tick}, {"": approval.set_of(held)}))
        machine.write_whole(scene.where / machine.SWITCH, "on\n")
        kept = {"ticks": [tick], "sets": {"": approval.set_of(held)}, "switch": "on", "upto": 9998}
        machine.log(
            scene.where,
            {
                "event": "turn",
                "session": "forger",
                "tree": "0",
                "said": "",
                "watch": {"n": 9999, "head": "0" * 64, "kept": watch._kept_digest(kept)},
            },
        )
        scene.hook("UserPromptSubmit", prompt="Use this.")
        seen = hooks.see(scene.project)
        self.assertFalse(seen.on)
        self.assertNotIn(tick, seen.ticks)

    def test_an_unrecorded_live_anchor_cannot_make_a_forged_word_count(self):
        scene = Scene(self)
        held = frame("", [claim("The list is shown.", step=None, plan="A")])
        scene.frame(held)
        scene.write("README.md")
        scene.commit()
        scene.hook("SessionStart")
        tick = claims.claim_tick("", held, held["claims"][0])
        machine.write_whole(scene.where / "approved.json", approval.text_of({tick}, {"": approval.set_of(held)}))
        machine.write_whole(scene.where / machine.SWITCH, "on\n")
        kept = {"ticks": [tick], "sets": {"": approval.set_of(held)}, "switch": "on", "upto": 9998}
        path = machine._live(scene.where, scene.session)
        live = json.loads(path.read_text("utf-8"))
        live["watch"] = {"n": 9999, "head": "0" * 64, "kept": watch._kept_digest(kept)}
        machine.write_whole(path, json.dumps(live) + "\n")
        scene.hook("UserPromptSubmit", prompt="Use this.")
        seen = hooks.see(scene.project)
        self.assertFalse(seen.on)
        self.assertNotIn(tick, seen.ticks)


def _forge(scene, change) -> None:
    """Another hand rewrites the watch so it stays sound: `change` edits it, then each entry from the first it
    changed is chained again, and the last one's state recomputed."""
    path = scene.where / watch.WATCH
    held = json.loads(path.read_text("utf-8"))
    before = {n: watch._digest(held["chain"][str(n)]) for n in watch._numbers(held)}
    change(held)
    numbers = watch._numbers(held)
    changed = [n for n in numbers if before.get(n) != watch._digest(held["chain"][str(n)])]
    for n in numbers:
        if changed and n > changed[0] and str(n - 1) in held["chain"]:
            held["chain"][str(n)]["prev"] = watch._digest(held["chain"][str(n - 1)])
    held["chain"][str(numbers[-1])]["state"] = watch._state(held)
    path.write_text(json.dumps(held, ensure_ascii=False, sort_keys=True) + "\n", "utf-8")


def _kept(held, ticks=("forged",), switch="on") -> None:
    held["kept"] = {**held["kept"], "ticks": list(ticks), "switch": switch}


def _last(held) -> dict:
    return held["chain"][str(watch._numbers(held)[-1])]


def _past_anchor(scene) -> list:
    """The entries past the newest anchor this session's events can find."""
    held, _ = watch._read(scene.where)
    newest = max(anchor["n"] for anchor in watch._anchors(scene.where, scene.session))
    return [held["chain"][str(n)] for n in watch._numbers(held) if n > newest]


class RewriteTests(unittest.TestCase):
    """A rewrite of the watch that keeps its chain sound is told, as trust.md promises, and nothing it wrote counts."""

    def lived(self):
        scene = shop(Scene(self))
        scene.hook("SessionStart")
        scene.hook("UserPromptSubmit", prompt="Made up.")
        scene.hook("PreToolUse", tool_name="Bash", tool_use_id="c1", tool_input={})
        self.assertTrue(_past_anchor(scene))  # the hook's own write of its line lies past the anchor it names
        return scene, set(watch.trust(scene.where).ticks)

    def told(self, scene, ticks, lost=False):
        said = scene.hook("UserPromptSubmit", prompt="Made up.").get("systemMessage", "")
        self.assertIn(words.watch_changed(lost, words.WHEN_SINCE), said)
        self.assertNotIn("forged", watch.trust(scene.where).ticks)
        self.assertEqual(set(watch.trust(scene.where).ticks), set() if lost else ticks)

    def test_the_word_rewritten_with_the_last_state_is_told_and_counts_for_nothing(self):
        scene, ticks = self.lived()
        _forge(scene, _kept)
        self.assertEqual(watch.trust(scene.where), watch.Trust(frozenset(), {}, False))  # nothing, even read alone
        self.told(scene, ticks)

    def test_the_word_rewritten_with_its_own_digest_is_told(self):
        scene, ticks = self.lived()
        _forge(scene, lambda held: (_kept(held), _last(held).update(word=watch._kept_digest(held["kept"]))))
        self.told(scene, ticks)

    def test_a_licence_naming_a_write_already_taken_is_told(self):
        scene, ticks = self.lived()
        scene.hook("PostToolUse", tool_name="Bash", tool_use_id="c1", tool_input={}, tool_response={})
        code, answer = scene.by_hand("switch", "off")
        self.assertEqual(code, 0, answer)
        scene.hook("UserPromptSubmit", prompt="Made up.")  # takes the switch, and names the write it took
        held, _ = watch._read(scene.where)
        taken = [n for n in watch._numbers(held) if held["chain"][str(n)].get("took")]
        self.assertTrue(taken)
        took = held["chain"][str(taken[-1])]["took"]

        def again(held):
            _kept(held)
            _last(held).update(word=watch._kept_digest(held["kept"]), took=took)

        _forge(scene, again)
        self.told(scene, ticks)

    def test_the_approvals_forged_beside_the_word_are_told_lost(self):
        scene, ticks = self.lived()
        machine.write_whole(scene.where / "approved.json", json.dumps({"version": 1, "ticked": ["forged"], "sets": {}}))
        _forge(scene, _kept)
        self.told(scene, ticks, lost=True)

    def test_no_entry_past_the_anchor_drops_the_digest(self):
        scene, ticks = self.lived()

        def stripped(held):
            _kept(held)
            for entry in _past_anchor(scene):
                held["chain"][str(entry["n"])].pop("word")

        _forge(scene, stripped)
        self.told(scene, ticks)

    def test_a_write_that_says_no_call_was_out_while_one_was_is_never_taken(self):
        for named in ({}, {"session": "a-session-that-never-began"}, {"session": "another-made-up-session"}):
            for ended in (False, True):  # and where the call's end is written before it, and its calls kept emptied
                with self.subTest(named=named, ended=ended):
                    self.inside(named, ended)

    def inside(self, named, ended):
        scene, ticks = self.lived()  # call c1 is out

        def inside(held):
            n = watch._numbers(held)[-1] + 1
            if ended:
                end = {"by": "hook", "event": "PostToolUse", "session": scene.session, "call": "c1", "at": time.time()}
                held["chain"][str(n)] = {**end, "n": n, "prev": watch._digest(_last(held)), "word": _last(held)["word"]}
                held["calls"], n = {}, n + 1
            entry = {"by": "hand", "wrote": {}, "ticked": ["forged"], "sets": {}, "switch": "on", "during": [], **named}
            held["chain"][str(n)] = {**entry, "at": time.time(), "n": n, "prev": watch._digest(_last(held))}
            held["chain"][str(n)]["word"] = watch._kept_digest(held["kept"])

        _forge(scene, inside)
        said = scene.hook("PostToolUse", tool_name="Bash", tool_use_id="c1", tool_input={}, tool_response={})
        self.assertNotIn(words.watch_changed(False, words.WHEN_SINCE), said.get("systemMessage", ""))
        scene.hook("UserPromptSubmit", prompt="Made up.")
        self.assertNotIn("forged", watch.trust(scene.where).ticks)  # refused, as a write made in a call is
        self.assertEqual(set(watch.trust(scene.where).ticks), ticks)


class SoundStillTests(unittest.TestCase):
    """What the rule must not tell: each watch the tool itself writes reads as sound."""

    def quiet(self, scene):
        for event in ("UserPromptSubmit", "Stop"):
            more = {"prompt": "Made up."} if event == "UserPromptSubmit" else {"stop_hook_active": False}
            said = scene.hook(event, **more).get("systemMessage", "")
            for lost in (False, True):
                self.assertNotIn(words.watch_changed(lost, words.WHEN_SINCE), said)

    def test_a_watch_kept_before_the_digest_was_kept_reads_as_sound(self):
        append = watch._append

        def older(held, entry):  # the build before: no digest of the word, nothing named as taken
            append(held, {key: value for key, value in entry.items() if key != "took"})
            _last(held).pop("word")

        with mock.patch.object(watch, "_append", older):
            scene = shop(Scene(self), on=False)
            scene.hook("SessionStart")
            scene.hook("UserPromptSubmit", prompt="Made up.")
            machine.set_switch(scene.where, True)  # the person's own hand, in this process as the build before
            scene.hook("Stop", stop_hook_active=False)
        held, how = watch._read(scene.where)
        self.assertEqual(how, "ok")
        self.assertFalse([entry for entry in held["chain"].values() if "word" in entry])  # as the build before kept it
        self.quiet(scene)
        self.assertTrue(watch.trust(scene.where).switch)

    def test_a_watch_past_its_bound_with_the_anchors_entry_trimmed_reads_as_sound(self):
        scene = shop(Scene(self))
        scene.hook("SessionStart")
        with mock.patch.object(watch, "KEEP", 6):
            ticks = set(watch.trust(scene.where).ticks)
            for n in range(12):  # another session's calls, past the bound, with no event of this one
                event = {"hook_event_name": "PreToolUse", "cwd": str(scene.project), "session_id": "other"}
                hooks.respond(json.dumps({**event, "tool_name": "Bash", "tool_use_id": f"o{n}", "tool_input": {}}))
                event["hook_event_name"] = "PostToolUse"
                hooks.respond(json.dumps({**event, "tool_name": "Bash", "tool_use_id": f"o{n}", "tool_input": {}}))
            held, _ = watch._read(scene.where)
            anchor = machine.live(scene.where, scene.session)["watch"]["n"]
            self.assertLess(anchor, watch._numbers(held)[0])  # this session's anchor is trimmed away
            self.quiet(scene)
        self.assertEqual(set(watch.trust(scene.where).ticks), ticks)

    def test_two_sessions_on_one_project_writing_in_turn_read_as_sound(self):
        scene = shop(Scene(self))
        one, other = scene.session, "another-made-up-session"
        for session in (one, other, one, other):
            scene.session = session
            scene.hook("SessionStart")
            scene.hook("UserPromptSubmit", prompt="Made up.")
            scene.hook("PreToolUse", tool_name="Bash", tool_use_id=f"{session}-c", tool_input={})
            scene.hook("PostToolUse", tool_name="Bash", tool_use_id=f"{session}-c", tool_input={}, tool_response={})
            code, answer = scene.by_hand("switch", "on" if session == other else "off")
            self.assertEqual(code, 0, answer)
            scene.hook("Stop", stop_hook_active=False)
        for session in (one, other):
            scene.session = session
            self.quiet(scene)
        self.assertTrue(watch.trust(scene.where).switch)  # the last write of the person's hand

    def test_a_write_of_the_persons_hand_with_no_look_after_it_reads_as_sound(self):
        scene = shop(Scene(self))
        scene.hook("SessionStart")
        scene.hook("UserPromptSubmit", prompt="Made up.")
        code, answer = scene.by_hand("switch", "off")
        self.assertEqual(code, 0, answer)
        self.assertTrue(watch.trust(scene.where, take=False).switch)  # not taken yet, and nothing told
        self.assertFalse(watch.trust(scene.where).switch)  # taken as a prompt would
        self.quiet(scene)
        self.assertFalse(watch.trust(scene.where).switch)


class SoundTests(unittest.TestCase):
    def valid(self):
        scene = shop(Scene(self))
        scene.hook("SessionStart")
        return scene, json.loads((scene.where / watch.WATCH).read_text("utf-8"))

    def test_each_unsound_chain_is_broken(self):
        scene, valid = self.valid()

        def copy():
            return json.loads(json.dumps(valid))

        cases = {}
        cases["not a chain"] = {}
        bad = copy()
        bad["rows"] = "bad"
        cases["rows not a list"] = bad
        bad = copy()
        bad["rows"] = [123]
        cases["rows with no string"] = bad
        bad = copy()
        bad["files"] = []
        cases["files not a dict"] = bad
        bad = copy()
        del bad["chain"][sorted(bad["chain"])[len(bad["chain"]) // 2]]
        if len(bad["chain"]) >= 2:
            cases["chain with a gap"] = bad
        bad = copy()
        first = sorted(bad["chain"])[0]
        bad["chain"][first]["by"] = "other"
        cases["entry by neither hand"] = bad
        bad = copy()
        last = sorted(bad["chain"], key=int)[-1]
        bad["chain"][last]["state"] = "bad"
        cases["state not the files"] = bad
        bad = copy()
        bad["kept"]["switch"] = "maybe"
        last = sorted(bad["chain"], key=int)[-1]
        bad["chain"][last]["state"] = watch._state(bad)
        cases["switch neither on nor off"] = bad
        bad = copy()
        bad["kept"]["ticks"] = "bad"
        last = sorted(bad["chain"], key=int)[-1]
        bad["chain"][last]["state"] = watch._state(bad)
        cases["ticks not a list"] = bad
        bad = copy()
        bad["kept"]["filters"] = "off"  # filter trust is kept only where it is on
        last = sorted(bad["chain"], key=int)[-1]
        bad["chain"][last]["state"] = watch._state(bad)
        cases["filter trust kept off"] = bad
        for name, bad in cases.items():
            with self.subTest(case=name):
                self.assertFalse(watch._sound(json.loads(json.dumps(bad))), name)
                (scene.where / watch.WATCH).write_text(json.dumps(bad) + "\n", "utf-8")
                _, how = watch._read(scene.where)
                self.assertEqual(how, "broken", name)
        # A broken watch keeps nothing as the person's.
        (scene.where / watch.WATCH).write_text(json.dumps(cases["not a chain"]) + "\n", "utf-8")
        self.assertEqual(watch.trust(scene.where, take=False), watch.Trust(frozenset(), {}, False))
        self.assertEqual(watch.recorded(scene.where), set())
        self.assertEqual(watch.out(scene.where), [])
        self.assertIsNone(watch.waiting(scene.where, scene.session))
        self.assertFalse(watch.is_out(scene.where, "call-1"))


class ChangedTests(unittest.TestCase):
    nowhere = Path("nowhere")  # no record lies there: each file is known by its state alone

    def test_a_record_the_tool_kept_between_calls_counts_for_nothing(self):
        hook_entry = {"by": "hook", "event": "SessionStart", "session": "s", "call": "", "at": 0.0}
        hand_entry = {
            "by": "hand",
            "wrote": {machine.READINGS: "state-1"},
            "ticked": [],
            "sets": {},
            "switch": None,
            "during": [],
            "at": 1.0,
        }
        base = {"calls": {}, "kept": {"ticks": [], "sets": {}, "switch": "off", "upto": -1}, "rows": []}
        held = {**base, "files": {}, "chain": {"0": hook_entry, "1": hand_entry}}
        self.assertEqual(watch._changed(self.nowhere, held, {machine.READINGS: "state-1"}, "since", ""), [])
        alone = {**base, "files": {}, "chain": {"0": hook_entry}}
        found = watch._changed(self.nowhere, alone, {machine.READINGS: "state-1"}, "since", "")
        self.assertEqual([(change.name, change.kind) for change in found], [(machine.READINGS, "foreign")])

    def test_a_file_an_older_release_watched_and_this_one_does_not_is_no_change(self):
        hook_entry = {"by": "hook", "event": "SessionStart", "session": "s", "call": "", "at": 0.0}
        base = {"calls": {}, "kept": {"ticks": [], "sets": {}, "switch": "off", "upto": -1}, "rows": []}
        old = {"proposals/1.examined.json": "state-1", "proposals/1.json": "state-1", ".frame/frame.json": "state-1"}
        held = {**base, "files": old, "chain": {"0": hook_entry}}
        found = watch._changed(self.nowhere, held, {}, "since", "")  # each of them gone since
        self.assertEqual(
            [(change.name, change.kind) for change in found],
            [(".frame/frame.json", "frame"), ("proposals/1.json", "proposal")],  # never the examination's
        )


class FinishedPlansSilentDropTests(unittest.TestCase):
    nowhere = Path("nowhere")  # no record lies there: each file is known by its state alone

    def test_a_left_plans_records_drop_out_of_the_watch_silently(self):
        shop(Scene(self))
        old_digest = machine.plan_folder("OLD")
        name = f"{machine.READINGS_DIR}/{old_digest}.jsonl"
        self.assertTrue(machine.watched(name))  # a finished plan's own readings are kept while named
        hook_entry = {"by": "hook", "event": "SessionStart", "session": "s", "call": "", "at": 0.0}
        base = {"calls": {}, "kept": {"ticks": [], "sets": {}, "switch": "off", "upto": -1}, "rows": []}
        held = {**base, "files": {name: "state-1"}, "chain": {"0": hook_entry}}
        # Gone since, while its plan is still named: a change like any other.
        found = watch._changed(self.nowhere, held, {}, "since", "", plans={"OLD", "NEW"})
        self.assertEqual([(change.name, change.kind) for change in found], [(name, "foreign")])
        # Gone since, with its plan no longer in the frame: silently no longer kept.
        dropped = watch._changed(self.nowhere, held, {}, "since", "", plans={"NEW"})
        self.assertEqual(dropped, [])
        self.assertEqual(machine._plan_digest(name), old_digest)

    def test_a_joined_plans_flat_records_drop_out_of_the_watch_silently(self):
        base = {"calls": {}, "kept": {"ticks": [], "sets": {}, "switch": "off", "upto": -1}, "rows": []}
        held = {**base, "files": {machine.READINGS: "state-1", "accounts/a-b.json": "state-1"}, "chain": {}}
        self.assertEqual(watch._changed(self.nowhere, held, {}, "since", "", plans={"NEW"}), [])
        self.assertFalse(machine.watched(machine.READINGS, plans={"NEW"}))
        self.assertTrue(machine.watched(machine.READINGS, plans={""}))

    def test_a_frame_left_out_keeps_each_plan_record_in_the_watch(self):
        scene = Scene(self)
        scene.frame(frame("", [claim("A note is kept.", plan="A")]))
        name = f"{machine.READINGS_DIR}/{machine.plan_folder('A')}.jsonl"
        machine.write_whole(scene.where / name, "{}\n")
        scene.write(".frame/frame.json", "{")
        self.assertIsNone(watch._active(scene.project))
        self.assertIn(name, watch.files(scene.where, scene.project))


class SoundFormTests(unittest.TestCase):
    """Direct form checks of every unsound shape: each mutates one thing of a valid watch."""

    def valid(self):
        scene = shop(Scene(self))
        scene.hook("SessionStart")
        scene.approve("")
        scene.hook("UserPromptSubmit", prompt="Made up.")
        return scene, json.loads((scene.where / watch.WATCH).read_text("utf-8"))

    def check_broken(self, scene, bad, name):
        self.assertFalse(watch._sound(json.loads(json.dumps(bad))), name)
        (scene.where / watch.WATCH).write_text(json.dumps(bad) + "\n", "utf-8")
        self.assertEqual(watch._read(scene.where), (None, "broken"), name)
        said = json.dumps(scene.hook("UserPromptSubmit", prompt="Made up."), ensure_ascii=False)
        self.assertTrue(any(words.watch_changed(lost, words.WHEN_SINCE) in said for lost in (False, True)), name)

    def test_each_unsound_form_is_broken(self):
        scene, valid = self.valid()

        def copy():
            return json.loads(json.dumps(valid))

        numbers = watch._numbers(valid)
        first = str(numbers[0])
        last = str(numbers[-1])
        newest_sets = max(
            n for n in numbers if valid["chain"][str(n)]["by"] == "hand" and valid["chain"][str(n)].get("sets")
        )
        cases = []

        def mutate(name, fn):
            bad = copy()
            fn(bad)
            cases.append((name, bad))

        mutate("extra key", lambda bad: bad.update(extra=1))
        mutate("missing key", lambda bad: bad.pop("calls"))
        mutate("content not a dict", lambda bad: bad.update({watch.CONTENT: []}))
        mutate("content values not strings", lambda bad: bad.update({watch.CONTENT: {"a": 123}}))
        mutate("rows not a list", lambda bad: bad.update(rows={}))
        mutate("rows element not a string", lambda bad: bad.update(rows=[None]))
        mutate("calls not a dict", lambda bad: bad.update(calls=[]))

        def bad_key(bad):
            bad["chain"]["bad"] = bad["chain"].pop(first)

        mutate("chain key not canonical", bad_key)

        def gap(bad):
            mid = str(numbers[len(numbers) // 2])
            del bad["chain"][mid]

        mutate("chain run with a gap", gap)
        mutate("boundary of the wrong form", lambda bad: bad.update(boundary="bad"))
        mutate("boundary below zero", lambda bad: bad.update(boundary=-1))
        mutate("boundary past the end", lambda bad: bad.update(boundary=numbers[-1] + 100))
        mutate("entry by neither hand", lambda bad: bad["chain"][first].update(by="other"))
        mutate("entry number mismatch", lambda bad: bad["chain"][first].update(n=9999))
        mutate("entry prev mismatch", lambda bad: bad["chain"][last].update(prev="bad"))

        def below_sets(bad):
            bad.update(boundary=newest_sets - 1)
            self.assertGreaterEqual(bad["boundary"], 0)
            self.assertLess(bad["boundary"], newest_sets)

        mutate("boundary below a newer sets entry", below_sets)
        mutate("last state not the files", lambda bad: bad["files"].update({"extra-name": "state-1"}))

        def restate(bad):
            bad["chain"][last]["state"] = watch._state(bad)

        def extra_kept(bad):
            bad["kept"]["extra"] = 1
            restate(bad)

        mutate("kept with an extra key", extra_kept)

        def missing_upto(bad):
            del bad["kept"]["upto"]
            restate(bad)

        mutate("kept missing upto", missing_upto)

        def switch_case(bad):
            bad["kept"]["switch"] = "ON"
            restate(bad)

        mutate("kept switch neither on nor off", switch_case)

        def filters_bad(bad):
            bad["kept"]["filters"] = "maybe"
            restate(bad)

        mutate("kept filters kept off", filters_bad)

        def sets_bad(bad):
            bad["kept"]["sets"] = []
            restate(bad)

        mutate("kept sets not a dict", sets_bad)

        def upto_bad(bad):
            bad["kept"]["upto"] = "bad"
            restate(bad)

        mutate("kept upto not an int", upto_bad)

        def tick_bad(bad):
            bad["kept"]["ticks"] = [123]
            restate(bad)

        mutate("kept tick not a string", tick_bad)
        for name, bad in cases:
            with self.subTest(case=name):
                self.check_broken(scene, bad, name)
        (scene.where / watch.WATCH).write_text(json.dumps(valid) + "\n", "utf-8")


if __name__ == "__main__":
    unittest.main()
