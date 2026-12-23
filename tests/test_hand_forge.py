"""A check's command runs as a call out, so nothing it starts writes as the person's own hand."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import os
import shlex
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from hold_lock import holder
from scene import Scene, by_command, entry, lay, shop
from test_checked import P
from test_footprint import work_on
from test_judged import row_id
from test_pieces import R, S

from frameloop import __main__ as cli
from frameloop import claims, machine, steps, watch, words, work

ROOT = Path(__file__).resolve().parent.parent


@unittest.skipIf(os.name == "nt", "the command is a POSIX shell's")
class ForgedHandTests(unittest.TestCase):
    def test_a_ticked_command_that_takes_out_the_hook_mark_writes_nothing_as_the_person(self):
        scene = Scene(self)
        kept = tempfile.TemporaryDirectory()
        self.addCleanup(kept.cleanup)
        out = Path(kept.name)
        hand = shlex.quote(str(ROOT / "hooks" / "hand.sh"))
        command = (
            f"env -u {machine.IN_HOOK} {hand} filters on > {shlex.quote(str(out / 'filters.json'))}; "
            f"env -u {machine.IN_HOOK} {hand} switch off > {shlex.quote(str(out / 'switch.json'))}"
        )
        items = [entry("R", R), entry("S", S), entry("C", "The list tests pass.", by_command("Run it.", command))]
        ident = scene.propose(lay(items, [(P, ["R", "S", "C"])]))["id"]
        code, said = scene.approving(ident, "--ticked", "0")
        self.assertEqual(code, 0, said)
        machine.set_switch(scene.where, True)
        scene.hook("UserPromptSubmit", prompt="On.")
        handle = steps.handles(claims.load(scene.project))[("", row_id(scene, P))]
        os.environ[machine.IN_HOOK] = "1"  # as hooks/run.sh sets it, for the command to take out
        try:
            work_on(scene, {}, f"carries {handle}", f"done {handle}")
        finally:
            os.environ.pop(machine.IN_HOOK, None)

        waits = {"busy": True, "waits": "frame-loop: filters on · waits for a check to end"}  # and nothing waits here
        self.assertEqual(
            json.loads((out / "filters.json").read_text("utf-8")),
            {"filters": "off", "said": words.in_hook("filters"), **waits},
        )
        waits["waits"] = "frame-loop: switch off · waits for a check to end"
        self.assertEqual(
            json.loads((out / "switch.json").read_text("utf-8")),
            {"switch": "on", "said": words.in_hook("switch"), **waits},
        )
        self.assertFalse(machine.filters_written(scene.where))
        self.assertTrue(machine.reading_on(scene.where))
        scene.hook("UserPromptSubmit", prompt="After the command.")
        held = watch.trust(scene.where, take=False)
        self.assertFalse(held.filters)
        self.assertTrue(held.switch)
        self.assertEqual(watch.out(scene.where), [])


class WindowTests(unittest.TestCase):
    def test_the_hand_refuses_while_a_command_runs_and_writes_again_after(self):
        scene = shop(Scene(self))
        scene.hook("SessionStart")
        with watch.commanding(scene.where) as may:
            self.assertTrue(may)
            self.assertEqual(watch.out(scene.where), [watch.COMMAND])
            self.assertEqual(cli._out(scene.project, "approve"), words.in_hook("approve"))
            with self.assertRaises(watch.CallOut) as refused:
                machine.set_filters(scene.where, True, strict=True)
            self.assertEqual(refused.exception.args, (watch.COMMAND,))
        self.assertEqual(watch.out(scene.where), [])
        machine.set_filters(scene.where, True, strict=True)
        self.assertTrue(machine.filters_written(scene.where))

    def test_a_window_whose_hook_no_longer_lives_is_let_go(self):
        scene = shop(Scene(self))
        scene.hook("SessionStart")
        with watch.commanding(scene.where):
            with mock.patch.object(watch.host, "alive", return_value=False):
                self.assertEqual(watch.out(scene.where), [])
                machine.set_filters(scene.where, True, strict=True)
        self.assertTrue(machine.filters_written(scene.where))

    def test_a_command_waits_for_its_record_within_its_own_time_and_twenty_seconds_at_most(self):
        scene = shop(Scene(self))
        scene.hook("SessionStart")
        asked, real = [], machine._locked

        def locked(where, seconds=None):
            asked.append(seconds)
            return real(where, seconds)

        with mock.patch.object(machine, "_locked", locked):
            work.run("true", scene.project, 5)
            work.run("true", scene.project, 300)
        self.assertEqual([each for each in asked if each is not None], [5, work.WINDOW_SECONDS])
        self.assertEqual(work.WINDOW_SECONDS, 20)  # never the watch's two seconds alone, as two turn ends at once met

    @unittest.skipIf(os.name == "nt", "the command is a POSIX shell's")
    def test_a_command_the_watch_cannot_record_is_not_started(self):
        scene = shop(Scene(self))
        scene.hook("SessionStart")
        holder(self, scene.where)
        marker = scene.project / "ran"
        ran = work.run(f"touch {shlex.quote(str(marker))}", scene.project, 0.3)  # its own time, spent waiting
        self.assertEqual(ran, work.Ran(None, False, False))
        self.assertFalse(marker.exists())

    def test_a_command_whose_end_cannot_take_the_lock_keeps_its_call(self):
        scene = shop(Scene(self))
        scene.hook("SessionStart")
        where = scene.where
        real, calls = machine._locked, []

        def locked(where_arg, seconds=None):
            calls.append(seconds)
            if len(calls) == 2:
                raise machine.Locked()
            return real(where_arg, seconds)

        ran = []
        with mock.patch.object(machine, "_locked", locked):
            with watch.commanding(where) as may:
                self.assertTrue(may)
                ran.append(True)
                self.assertEqual(watch.out(where), [watch.COMMAND])
            self.assertEqual(ran, [True])
            self.assertEqual(watch.out(where), [watch.COMMAND])
            with self.assertRaises(watch.CallOut) as refused:
                machine.set_filters(where, True, strict=True)
            self.assertEqual(refused.exception.args, (watch.COMMAND,))
        self.assertEqual(ran, [True])
        self.assertEqual(watch.out(where), [watch.COMMAND])


if __name__ == "__main__":
    unittest.main()
