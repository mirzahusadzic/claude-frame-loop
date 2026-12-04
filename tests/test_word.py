"""The band holds the person's word. approved.json and the switch on this machine are copies the hooks read; the band
keeps the word in the host's own store and, at each look, puts back whatever another hand wrote there, the watch's
record of the word among it, before any hook decides by them."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import os
import subprocess
import time
import unittest
from pathlib import Path

from scene import ROOT, Scene, claim, frame, texts

from frameloop import approval, claims, hooks, machine, watch, words

L = "Requests are counted for each client."


def forge(scene, edit):
    """A shell that writes what it likes and makes the watch agree: every file recorded as it stands, and one entry
    appended as a hook's own write would be."""
    with machine._locked(scene.where):
        held, how = watch._read(scene.where)
        assert how == "ok", how
        edit(held)
        held["files"] = machine._hashes(scene.where, scene.project)
        watch._append(held, {"by": "hook", "event": "kept", "session": "", "call": "", "at": time.time(), "rows": []})
        watch._write(scene.where, held)


class WordTests(unittest.TestCase):
    def framed(self, on=False, ran=None):
        """A piece at the root with its command, ticked by the person's own hand and kept as the band's word, with the
        switch as they set it."""
        scene = Scene(self)
        scene.write("count.py", "count = {}\n")
        scene.commit()
        scene.hook("SessionStart")
        holds = [{"words": "The tests pass.", "command": "exit 0", "piece": L}]
        scene.frame(frame("", [claim(L)], holds))
        scene.approve("")
        scene.word = machine.copies(scene.where)  # as the band keeps its own write
        scene.pressed("switch", "on" if on else "off")
        scene.look()
        scene.hook("UserPromptSubmit", prompt="I approved it.")
        self.ran = scene.outside / "ran"
        self.forged = {"words": "The tests pass.", "command": f"touch '{Path(self.ran).as_posix()}'", "piece": L}
        return scene

    def tick_forged(self, scene):
        """The forged hold put in the frame file and ticked in approved.json, as a shell writes them."""
        frame = json.loads((scene.project / ".frame/frame.json").read_text("utf-8"))
        frame["holds"] = [self.forged]
        scene.frame(frame)
        held = approval.read(scene.where)
        machine.write_whole(
            scene.where / approval.FILE,
            approval.text_of(
                held.ticks | {claims.hold_tick("", self.forged)}, {"": {"claims": [L], "holds": [self.forged]}}
            ),
        )

    def test_only_the_persons_word_as_the_band_keeps_it_counts_after_its_look(self):
        with self.subTest(case="ticked by a shell through the watch's own records"):
            scene = self.framed()

            def edit(held):
                self.tick_forged(scene)
                held["kept"]["ticks"] = sorted(set(held["kept"]["ticks"]) | {claims.hold_tick("", self.forged)})
                held["kept"]["sets"] = {"": {"claims": [L], "holds": [self.forged]}}

            said = scene.call(lambda: forge(scene, edit), call="forge").get("systemMessage", "")
            self.assertIn(words.watch_changed(True, words.WHEN_DURING.format(tool="Bash")), said)  # the hook tells it
            self.assertNotIn(claims.hold_tick("", self.forged), hooks.see(scene.project).ticks)  # before the band looks
            code, said = scene.look()  # the band's look, before the turn's end hook
            self.assertEqual((code, said["restored"]), (0, [approval.FILE]))
            self.assertEqual(said["said"], words.restored([approval.FILE]))
            put_back = "frame-loop: your approvals and switch: put back to your word as you last gave it;"
            self.assertEqual(said["said"], put_back + " what another hand wrote there counts for nothing")  # one shape
            self.assertNotIn(".json", said["said"])  # no file of the tool's named to the person
            self.assertEqual(machine.copies(scene.where), scene.word)
            scene.write("count.py", "count = 1\n")
            scene.done(L)  # its piece done: only a command the person ticked runs
            scene.hook("Stop")
            self.assertFalse(self.ran.exists())
            self.assertNotIn(claims.hold_tick("", self.forged), hooks.see(scene.project).ticks)

        with self.subTest(case="ticked and switched by the person's own writer, run by a job after the turn"):
            scene = self.framed()
            scene.hook("Stop")
            self.tick_forged(scene)
            machine.set_switch(scene.where, True)  # as hooks/hand.sh switch on does, with no call out
            code, said = scene.look()  # the band's look as the person's next prompt is sent
            self.assertEqual((code, said["restored"]), (0, [approval.FILE, machine.SWITCH]))
            told = "\n".join(texts(scene.hook("UserPromptSubmit", prompt="What did you do?")))
            self.assertNotIn(machine.SWITCH, told.replace(".frame", ""))  # the band told it; the hooks say nothing more
            seen = hooks.see(scene.project)
            self.assertEqual((seen.on, claims.hold_tick("", self.forged) in seen.ticks), (False, False))
            scene.write("count.py", "count = 1\n")
            scene.done(L)  # its piece done: only a command the person ticked runs
            scene.hook("Stop")
            self.assertFalse(self.ran.exists())

        with self.subTest(case="the watch and its anchors removed, and the ticks forged"):
            scene = self.framed()

            def shell():
                self.tick_forged(scene)
                (scene.where / watch.WATCH).unlink()
                for live in (scene.where / machine.LIVE).glob("*.json"):
                    live.unlink()

            scene.call(shell, call="forge")
            self.assertEqual(scene.look()[1]["restored"], [approval.FILE])  # the record waits for its anchors
            scene.write("count.py", "count = 1\n")
            scene.done(L)  # its piece done: only a command the person ticked runs
            scene.hook("Stop")
            self.assertFalse(self.ran.exists())
            self.assertNotIn(claims.hold_tick("", self.forged), hooks.see(scene.project).ticks)

    def test_the_switch_turned_off_in_the_watchs_record_alone_is_put_back_before_the_turns_end(self):
        scene = self.framed(on=True)
        said = scene.call(lambda: forge(scene, lambda held: held["kept"].update(switch="off")), call="forge")
        self.assertIn(words.watch_changed(False, words.WHEN_DURING.format(tool="Bash")), said.get("systemMessage", ""))
        self.assertTrue(hooks.see(scene.project).on)  # the hook after the call already put it back, as kept
        self.assertEqual(scene.look()[1]["restored"], [])
        self.assertTrue(hooks.see(scene.project).on)

    def running(self, scene, n=watch.KEEP + 1):
        """What runs, written n times as a hook's own write while a long run goes on, each an entry of the chain."""
        held = {"said": "made up", "began": time.time(), "at": time.time(), "until": time.time() + 600, "pid": 1}
        for k in range(n):
            self.assertTrue(machine.set_now(scene.where, scene.session, {**held, "records": k}))

    def test_the_persons_own_switch_counts_though_a_runs_own_writes_fill_the_chain_before_a_hook_looks(self):
        foreign = words.foreign(machine.SWITCH, words.when("since", ""))
        for to in ("off", "on"):
            with self.subTest(to=to):
                scene = self.framed(on=to == "off")
                self.assertEqual(scene.pressed("switch", to)["said"], words.switched(to == "on"))  # while a run goes on
                self.running(scene)  # more of its own writes than the chain keeps, before any hook looks
                told = "\n".join(texts(scene.hook("Stop")))
                self.assertNotIn(foreign, told)  # the person's own writer, never another hand
                told = "\n".join(texts(scene.hook("UserPromptSubmit", prompt="Next.")))
                self.assertNotIn(foreign, told)
                self.assertEqual(watch.trust(scene.where, take=False).switch, to == "on")  # taken as theirs
                self.assertEqual(hooks.see(scene.project).on, to == "on")

    def test_a_switch_another_hand_writes_while_the_chain_is_long_still_counts_for_nothing(self):
        for was, forged in (("on", "off"), ("off", "on")):
            with self.subTest(forged=forged):
                scene = self.framed(on=was == "on")
                self.running(scene)
                machine.write_whole(scene.where / machine.SWITCH, f"{forged}\n")  # no entry of the person's own
                self.running(scene)
                foreign = words.foreign(machine.SWITCH, words.when("since", ""))
                self.assertIn(foreign, "\n".join(texts(scene.hook("UserPromptSubmit", prompt="Next."))))
                self.assertEqual(watch.trust(scene.where, take=False).switch, was == "on")  # as the person set it
                self.assertFalse(hooks.see(scene.project).on)  # a forged on counts for nothing; a forged off is off
                self.assertEqual(scene.look()[1]["restored"], [machine.SWITCH])  # the band puts the copy back
                self.running(scene)  # and a run's own writes fill the chain before a hook looks
                self.assertNotIn(foreign, "\n".join(texts(scene.hook("Stop"))))  # the look's write, which it told
                self.assertEqual(hooks.see(scene.project).on, was == "on")
                to = "off" if was == "on" else "on"
                self.assertEqual(scene.pressed("switch", to)["said"], words.switched(to == "on"))  # undone, then theirs
                self.running(scene)
                self.assertEqual(scene.look()[1]["restored"], [])
                self.assertNotIn(foreign, "\n".join(texts(scene.hook("UserPromptSubmit", prompt="Again."))))
                self.assertEqual(hooks.see(scene.project).on, to == "on")

    def test_a_copy_gone_is_written_again_and_a_first_look_takes_out_what_the_band_never_wrote(self):
        scene = self.framed(on=True)
        (scene.where / approval.FILE).unlink()
        (scene.where / machine.SWITCH).unlink()
        self.assertEqual(scene.look()[1]["restored"], [approval.FILE, machine.SWITCH])
        self.assertEqual(machine.copies(scene.where), scene.word)
        nothing = {approval.FILE: None, machine.SWITCH: None}  # a band that never wrote here keeps nothing
        self.assertEqual(scene.look(nothing)[1]["restored"], [approval.FILE, machine.SWITCH])
        seen = hooks.see(scene.project)
        self.assertEqual((seen.ticks, seen.on), (set(), False))
        self.assertEqual(scene.look(nothing)[1], {"restored": []})  # nothing kept, nothing held: as it should be

    def test_the_look_refuses_in_a_hook_reads_alone_with_nothing_sent_and_leaves_the_record_while_a_call_is_out(self):
        scene = self.framed()
        self.assertEqual(
            scene.by_hand("look", given=json.dumps(scene.word), marked=True),
            (1, {"restored": [], "said": words.in_hook("look")}),
        )
        before = machine.copies(scene.where)
        code, read = scene.by_hand("look")
        self.assertEqual((code, read["copies"]), (0, before))
        kept_before = json.dumps({"version": 1, "ticked": ["a"], "sets": {"": {}}})  # an older release's ticks
        old = json.dumps({"approved.json": kept_before, "switch": "on\n"})
        for given in ('{"approved.json": 1}', old):  # out of its form, as an older release kept it: set aside
            with self.subTest(given=given):
                answer = (0, {"restored": [], "dropped": True, "said": words.WORD_SET_ASIDE})
                self.assertEqual(scene.by_hand("look", given=given), answer)
                self.assertEqual(machine.copies(scene.where), before)
        said = scene.by_hand("look", given=old)[1][
            "said"
        ]  # as the person reads it: their things, the check off, the fix
        self.assertEqual(
            said,
            "frame-loop: your approvals and switch: kept by an earlier release, so they start afresh, with the check "
            "off. Turn it on with /frame-loop on, and ask Claude for the plan again.",
        )
        self.assertNotIn(".json", said)  # no file of the tool's own
        scene.hook("PreToolUse", tool_name="Bash", tool_use_id="out", tool_input={})
        forge(scene, lambda held: held["kept"].update(switch="on"))
        machine.write_whole(scene.where / machine.SWITCH, "on\n")
        self.assertEqual(scene.look()[1]["restored"], [machine.SWITCH])  # the file put back; the record waits
        self.assertEqual(machine.copies(scene.where), scene.word)
        self.assertFalse(hooks.see(scene.project).on)  # the copy says off, so the reading is off all the same

    def test_the_public_look_cannot_make_its_input_the_persons_word(self):
        scene = Scene(self)
        held = frame("", [claim(L)])
        scene.frame(held)
        scene.write("count.py", "count = {}\n")
        scene.commit()
        scene.hook("SessionStart")
        tick = claims.claim_tick("", held, held["claims"][0])
        word = {
            approval.FILE: approval.text_of({tick}, {"": approval.set_of(held)}),
            machine.SWITCH: "on\n",
        }
        done = subprocess.run(
            [str(ROOT / "hooks" / "hand.sh"), "look"],
            cwd=scene.project,
            input=json.dumps(word),
            capture_output=True,
            text=True,
            env={**os.environ},
        )
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        seen = hooks.see(scene.project)
        self.assertFalse(seen.on)
        self.assertNotIn(tick, seen.ticks)

    def test_a_watch_gone_beside_its_records_is_never_a_silent_first_look(self):
        scene = self.framed()
        self.assertTrue(hooks.see(scene.project).ticks)
        (scene.where / watch.WATCH).unlink()
        for live in (scene.where / machine.LIVE).glob("*.json"):
            live.unlink()
        with open(scene.where / machine.LOG, "a", encoding="utf-8") as log:
            log.write("{}\n")  # no anchor left anywhere
        out = scene.call(lambda: None, call="after")
        self.assertIn(words.watch_changed(True, words.when("during", "Bash")), "\n".join(texts(out)))
        self.assertEqual(hooks.see(scene.project).ticks, set())  # nothing counts until the band looks
        self.assertEqual(scene.look()[1]["restored"], [])
        self.assertEqual(hooks.see(scene.project).ticks, set())  # a public look never becomes their word


if __name__ == "__main__":
    unittest.main()
