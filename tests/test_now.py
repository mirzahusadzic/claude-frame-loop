"""What runs now: while a turn's end reading runs, the session's live file holds what runs, when it began and the
counts the tool knows, as the hooks' own write; it is taken out as the run ends, however it ends, and one left by a
process that is gone is dropped; and what the run spent is told once. A plan's check runs nothing."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import os
import re
import subprocess
import sys
import threading
import time
import unittest
from pathlib import Path
from unittest import mock

import hold_lock
import launch
from scene import ROOT, Scene, shop, timeless
from test_footprint import work_on
from test_judged import judging, row_id
from test_pieces import P

from frameloop import account, hold, hooks, host, machine, now, reading, watch, words, work

SAID = "1. Each client's requests are counted.\n2. A test checks the count."


def spied(test) -> list:
    """Every write of what runs, in order, as machine.set_now is given it: what runs, or None where it is taken out."""
    seen, real = [], machine.set_now

    def spy(where, session, held, spent=None):
        seen.append(None if held is None else dict(held))
        return real(where, session, held, spent)

    patched = mock.patch.object(machine, "set_now", spy)
    patched.start()
    test.addCleanup(patched.stop)
    return seen


def live(scene) -> dict:
    return machine.live(scene.where, scene.session)


def done(scene, handle, *more):
    """A turn of the piece's work, declared done; what its end told the session."""
    return "\n".join(
        work_on(scene, {"list.py": "notes = sorted(notes)\n", **dict(more)}, f"carries {handle}", f"done {handle}")
    )


def records(scene) -> int:
    """Every record the stand-in Gadfly kept in the machine folder's runs."""
    return sum(len(path.read_text("utf-8").splitlines()) for path in (scene.where / "runs").rglob("*.jsonl"))


class TurnTests(unittest.TestCase):
    def test_a_turn_of_talk_after_a_piece_was_read_draws_no_line_of_a_run(self):
        scene, handle = judging(self)
        scene.fakes(claude={"result": SAID}, gadfly={"readers": {"reading-": "rests"}})
        done(scene, handle)
        seen = spied(self)
        scene.hook("UserPromptSubmit", prompt="thanks, later")
        scene.hook("Stop", stop_hook_active=False)  # nothing to read: nothing runs, so the band draws nothing new
        self.assertEqual([each for each in seen if each is not None], [])

    def test_a_turns_end_reading_says_what_runs_and_tells_what_it_spent_once(self):
        scene, handle = judging(self)
        scene.fakes(claude={"result": SAID}, gadfly={"readers": {"reading-": "rests"}})
        seen = spied(self)
        with mock.patch.object(now, "NOW_SECONDS", 0):
            told = done(scene, handle)
        said = [each["said"] for each in seen if each]
        self.assertEqual(said[0], words.now_commands(1))  # its piece's command runs first, then its parts are read
        self.assertEqual([words.now_commands(1), words.now_commands(2)], ["running 1 command", "running 2 commands"])
        self.assertIn(words.NOW_READING, said)  # then it reads, in one word: no part, piece or place named
        self.assertFalse([each for each in said if each not in (words.now_commands(1), words.NOW_READING)], said)
        self.assertIsNone(seen[-1])
        self.assertNotIn("now", live(scene))
        spent = now.Spent(0, len(scene.calls("claude")), records(scene), None)
        self.assertIn(words.took_reading(spent), timeless(told.split("\n")[0]).split(words.SEP))
        self.assertEqual(told.count(words.TOOK_READING.split("{")[0]), 1)  # told once, on the turn's own line
        self.assertGreater(spent.writer, 0)

    def test_while_the_writer_is_asked_the_band_is_told_so_from_inside_the_call(self):
        scene, handle = judging(self)
        scene.fakes(claude={"result": SAID, "sleep": 3}, gadfly={"readers": {"reading-": "rests"}})
        seen = spied(self)
        done(scene, handle)
        self.assertIn((words.NOW_READING, 1), [(each["said"], each["writer"]) for each in seen if each])  # as it writes
        self.assertIsNone(seen[-1])

    def test_a_turn_with_the_reading_off_writes_nothing_of_what_runs(self):
        scene = shop(Scene(self), on=False)
        seen = spied(self)
        told = scene.turn(lambda: scene.write("limits/count.py", "changed\n"))
        self.assertEqual(seen, [])
        self.assertNotIn(words.TOOK_READING.split("{")[0], told)


class EndTests(unittest.TestCase):
    """What runs is taken out however the run ends: a failure, a lock held, a writer past its time."""

    def test_a_reading_that_fails_takes_what_runs_out_all_the_same(self):
        scene = shop(Scene(self))
        scene.fakes(claude={"result": SAID}, gadfly={"readers": {"reading-": "rests"}})
        seen = spied(self)
        with mock.patch.object(reading, "_turn", side_effect=RuntimeError()):
            told = scene.turn(lambda: scene.write("limits/count.py", "changed\n"))
        self.assertEqual(told, words.failed("RuntimeError"))
        self.assertEqual(seen, [None])  # nothing to show before it failed: no line, and taken out all the same
        self.assertNotIn("now", live(scene))

    def test_a_reading_another_turns_end_holds_says_it_waits_and_takes_it_out(self):
        scene, handle = judging(self)
        seen = spied(self)
        with (
            machine.waited(scene.where, machine.READING_LOCK, time.monotonic() + 5),
            mock.patch.object(hooks, "STOP_SECONDS", 63),
            mock.patch.object(now, "NOW_SECONDS", 0),
        ):
            told = done(scene, handle)
        self.assertIn(words.check_failed(1, words.READING_LOCKED), told.splitlines()[1:])  # a line of its own
        self.assertIn(words.NOW_WAITING, [each["said"] for each in seen if each])
        self.assertIsNone(seen[-1])
        self.assertNotIn("now", live(scene))

    def test_a_writer_past_its_time_takes_it_out_too(self):
        scene, handle = judging(self)
        scene.fakes(claude={"result": SAID, "sleep": 3}, gadfly={"readers": {"reading-": "rests"}})
        seen = spied(self)
        with mock.patch.object(account, "WRITER_SECONDS", 1):
            told = done(scene, handle)
        scene.told_unread(told, P, scene.late(scene.calls("claude")[-1]))
        self.assertIsNone(seen[-1])
        self.assertNotIn("now", live(scene))


class SwitchedOffTests(unittest.TestCase):
    """The person's switch off stops a check that runs: no call to a writer, maker or reader starts after it, and the
    one in flight is stopped with all it started."""

    def off_once(self, scene, program, off=None):
        """The person's /frame-loop off, from a thread, once `program` was called for a model: its exit code and
        answer; or `off`, another hand's write of the switch."""
        switched = []

        def called() -> bool:
            return any(program == "claude" or each["argv"][0] in ("firm", "run") for each in scene.calls(program))

        def switch():
            waited = time.monotonic() + 60
            while not called() and time.monotonic() < waited:
                time.sleep(0.05)
            switched.append(off() if off else scene.by_hand("switch", "off"))

        thread = threading.Thread(target=switch)
        thread.start()
        self.addCleanup(thread.join)
        return thread, switched

    def test_off_while_the_writer_runs_stops_it_and_no_reader_is_called(self):
        scene, handle = judging(self)
        scene.fakes(claude={"result": SAID, "sleep": 30}, gadfly={"readers": {"reading-": "rests"}})
        thread, switched = self.off_once(scene, "claude")
        started = time.monotonic()
        told = done(scene, handle)
        thread.join()
        self.assertLess(time.monotonic() - started, 20)  # the writer's 30 s never waited out
        self.assertEqual(switched[0][1]["said"], words.switched(False))
        writer = scene.calls("claude")
        self.assertEqual(len(writer), 1)  # no further call started
        self.assertFalse(host.alive(writer[0]["pid"]))  # the one in flight stopped
        self.assertEqual([each for each in scene.calls("gadfly") if each["argv"][0] in ("firm", "run")], [])
        self.assertEqual(live(scene)["alert"], words.STOPPED_ALERT)  # the line says who stopped it
        turn = [row for row in machine.logged(scene.where) if row.get("event") == "turn"][-1]
        self.assertNotIn("owed", turn)  # nothing owed for it
        self.assertIn(words.read_line(P, "unread", "fulfilled", words.STOPPED), turn["aside"])
        self.assertNotIn(words.STOPPED, told.split("\n")[0])

    def test_an_off_another_hand_writes_stops_the_run_too_but_is_named_theirs_and_leaves_its_rows_owed(self):
        scene, handle = judging(self)
        scene.fakes(claude={"result": SAID, "sleep": 30}, gadfly={"readers": {"reading-": "rests"}})

        def forged():  # no entry of the person's own hand
            machine.write_whole(scene.where / machine.SWITCH, "off\n")

        thread, _ = self.off_once(scene, "claude", forged)
        started = time.monotonic()
        done(scene, handle)
        thread.join()
        self.assertLess(time.monotonic() - started, 20)  # any off stops the run
        writer = scene.calls("claude")
        self.assertEqual(len(writer), 1)
        self.assertFalse(host.alive(writer[0]["pid"]))
        on = words.foreign(machine.SWITCH, words.when("since", ""), True)  # the check as the person set it: on
        self.assertEqual(live(scene)["alert"], on)
        turn = [row for row in machine.logged(scene.where) if row.get("event") == "turn"][-1]
        self.assertEqual(turn["owed"], [["", row_id(scene, P)]])
        self.assertIn(words.read_line(P, "unread", "fulfilled", words.STOPPED_OTHER), turn["aside"])  # never theirs
        self.assertTrue(watch.trust(scene.where, take=False).switch)  # the check stays on, as the person set it

    def test_the_persons_off_seen_before_its_record_is_written_is_still_named_theirs(self):
        scene = shop(Scene(self))
        slow = (  # the person's hand, held up between its two writes: the switch, then its record in the chain
            "import sys, time\n"
            "from pathlib import Path\n"
            "from frameloop import machine\n"
            "whole = machine.write_whole\n"
            "def late(path, text, top=None):\n"
            "    whole(path, text, top)\n"
            "    if Path(path).name == machine.SWITCH:\n"
            "        print('written', flush=True)\n"
            "        time.sleep(1)\n"
            "machine.write_whole = late\n"
            "machine.set_switch(Path(sys.argv[1]), False)\n"
        )
        with now.running(scene.where, scene.session, words.NOW_TURN, time.monotonic() + 60):
            hand = subprocess.Popen(
                [sys.executable, "-c", slow, str(scene.where)],
                cwd=ROOT,
                env={**os.environ, "PYTHONPATH": str(ROOT)},
                stdout=subprocess.PIPE,
                text=True,
                encoding="utf-8",
            )
            self.addCleanup(hand.stdout.close)
            self.addCleanup(hand.wait)
            self.assertEqual(hand.stdout.readline().strip(), "written")  # the switch reads off, its record not yet
            self.assertTrue(now.halted())  # waits for the hand's hold of the lock, so reads its record too
            self.assertEqual(now.stopped_why(), words.STOPPED)

    def test_an_off_seen_inside_this_process_own_hold_or_past_a_lock_it_cannot_have_is_read_as_it_stands(self):
        scene = shop(Scene(self))
        with now.running(scene.where, scene.session, words.NOW_TURN, time.monotonic() + 60):
            machine.write_whole(scene.where / machine.SWITCH, "off\n")  # no entry of the person's own hand
            with machine._locked(scene.where):
                started = time.monotonic()
                self.assertTrue(now.halted())  # never waits on its own lock
                self.assertLess(time.monotonic() - started, 1)
            self.assertEqual(now.stopped_why(), words.STOPPED_OTHER)
        scene = shop(Scene(self))
        with now.running(scene.where, scene.session, words.NOW_TURN, time.monotonic() + 60):
            machine.write_whole(scene.where / machine.SWITCH, "off\n")
            hold_lock.holder(self, scene.where)  # another process holds the lock past the wait
            self.assertTrue(now.halted())  # still stops
            self.assertEqual(now.stopped_why(), words.STOPPED_OTHER)

    def test_once_off_no_writer_starts_and_a_run_begun_off_or_outside_a_run_never_halts(self):
        scene = shop(Scene(self))
        scene.fakes(claude={"result": SAID})
        self.assertFalse(now.halted())  # outside a run
        with now.running(scene.where, scene.session, words.NOW_TURN, time.monotonic() + 60) as run:
            self.assertFalse(now.halted())
            machine.set_switch(scene.where, False)
            self.assertEqual(account._write(scene.where / "writer", "Ask.", "Given.", 5), ("", words.STOPPED))
            self.assertEqual(work.ask(["gadfly", "--version"], scene.project, 5), (None, b""))  # nor any call
            machine.set_switch(scene.where, True)
            self.assertTrue(now.halted())  # kept once seen
        self.assertEqual((scene.calls(), run.writer), ([], 0))  # none started, none counted
        with now.running(scene.where, scene.session, words.NOW_TURN, time.monotonic() + 60):
            machine.set_switch(scene.where, False)
        with now.running(scene.where, scene.session, words.NOW_TURN, time.monotonic() + 60):
            self.assertFalse(now.halted())  # begun with the switch off, as a measure's folder holds none


class StopAskedTests(unittest.TestCase):
    """The person's off, asked of a check that runs behind the prompt before their switch can be written: a mark the
    check halts at as at their off, which no command's window refuses, and a command it stops told not run."""

    def scene(self):
        scene = shop(Scene(self))
        machine.set_switch(scene.where, True)
        scene.hook("UserPromptSubmit", prompt="On.")
        return scene

    def test_the_stop_is_asked_inside_a_commands_window_and_halts_the_run_as_the_persons(self):
        scene = self.scene()
        self.assertEqual(scene.by_hand("stop", scene.session)[1], {"stopping": False})  # no check runs: nothing asked
        machine.mark(scene.where, machine.BEHIND, scene.session, os.getpid())  # a check runs behind the prompt
        with now.running(scene.where, scene.session, words.NOW_TURN, time.monotonic() + 60):
            self.assertFalse(now.halted())
            with watch.commanding(scene.where):  # its command runs: the person's hand refuses, the stop does not
                self.assertEqual(scene.by_hand("stop", scene.session)[1], {"stopping": True})
            self.assertTrue(now.halted())
            self.assertFalse(now._RUN.foreign)  # the person's own off, never another hand's

    def test_a_command_the_stop_halts_is_told_not_run_and_none_starts_after_it(self):
        scene = self.scene()
        with now.running(scene.where, scene.session, words.NOW_TURN, time.monotonic() + 60):
            with mock.patch.object(now, "halted", return_value=True):
                ran = hold._run(
                    "command", "The list tests pass.", "true", lambda: True, scene.project, time.monotonic() + 30
                )
        self.assertEqual(ran[2], hold.STOPPED)  # «not run», never failed, its last result left as it was


class StoppedCheckTests(unittest.TestCase):
    def test_a_command_the_persons_off_stopped_while_it_ran_is_told_stopped(self):
        """The helper is called directly: the off comes while the command runs, after it was let start."""
        with (
            mock.patch.object(hold.now, "halted", side_effect=[False, True]),
            mock.patch.object(hold.work, "run", return_value=work.Ran(1, True, False)) as ran,
        ):
            got = hold._run("command", "The tests pass.", "exit 1", lambda: True, Path("."), time.monotonic() + 60)
        ran.assert_called_once()
        self.assertEqual(got, ("command", "The tests pass.", hold.STOPPED, [], None))  # stopped, never failed

    def test_a_check_the_person_stopped_holds_no_turn_and_its_command_is_told_not_run_never_failed(self):
        from test_checked import counted, passing

        scene = Scene(self)
        scene.write("README.md", "A list of notes.\n")
        handle, _ = counted(scene, on=True)
        passing(scene, False)  # its command would fail, had it run to its end
        scene.hook("UserPromptSubmit", prompt="Go.")
        scene.shell(f": frame-loop carries {handle}", call="carry")
        scene.write("list.py", "notes = sorted(notes)\n")
        scene.shell(f": frame-loop done {handle}", call="done")
        scene.hook("Stop", stop_hook_active=False, **{hooks.BEHIND: True})  # due, run behind the prompt
        machine.mark(scene.where, machine.STOP, scene.session)  # the person's off, asked as it began
        out = scene.hook("Stop", stop_hook_active=False)  # the band's child
        self.assertNotIn("decision", out)  # no turn of the agent's starts from a stop of theirs
        turn = [row for row in machine.logged(scene.where) if row.get("event") == "turn"][-1]
        self.assertNotIn("way", turn)
        self.assertEqual(machine.lasts(scene.where), {})  # no failure kept for a command that never ended
        said = json.dumps(out, ensure_ascii=False)
        self.assertIn(words.STATE_NOT_RUN, said)
        self.assertNotIn(words.WHY_NOT_STARTED, said)  # it was stopped, not never started


class LeftBehindTests(unittest.TestCase):
    def test_the_bands_bound_for_a_silent_run_lies_well_past_the_hooks_beat(self):
        source = (ROOT / "hooks" / "band" / "line.ts").read_text("utf-8")
        stale = int(re.search(r"export const STALE_SECONDS = (\d+)\n", source).group(1))
        self.assertGreater(stale, 3 * now.BEAT_SECONDS)  # three beats missed before it is taken as ended
        self.assertGreater(now.BEAT_SECONDS, now.NOW_SECONDS)

    def test_what_runs_in_a_process_now_gone_is_dropped_at_the_next_event_and_one_that_lives_is_kept(self):
        scene = shop(Scene(self), on=False)
        scene.hook("SessionStart")
        gone = subprocess.Popen([sys.executable, "-c", "pass"])
        gone.wait()
        alive = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])
        self.addCleanup(alive.wait)
        self.addCleanup(alive.kill)
        held = {
            "said": "made up",
            "began": time.time(),
            "at": time.time(),
            "until": time.time() + 600,
            "writer": 0,
            "records": 0,
            "tokens": None,
        }
        for pid, until, kept in (
            (gone.pid, held["until"], False),
            (alive.pid, held["until"], True),
            (alive.pid, time.time() - 1, False),
        ):
            with self.subTest(pid=pid, kept=kept):
                self.assertTrue(machine.set_now(scene.where, scene.session, {**held, "pid": pid, "until": until}))
                out = scene.hook("PreToolUse", tool_name="Bash", tool_use_id=f"c-{pid}-{kept}", tool_input={})
                self.assertEqual(out, {})  # its own write, told as nobody's
                self.assertEqual("now" in live(scene), kept)
                self.assertEqual(scene.by_hand("line", scene.session)[1]["now"] is not None, kept)
                scene.hook("PostToolUse", tool_name="Bash", tool_use_id=f"c-{pid}-{kept}", tool_input={})

    def test_a_turns_end_stopped_mid_run_leaves_its_now_and_the_line_says_it_was_stopped(self):
        scene, handle = judging(self)
        scene.fakes(claude={"result": SAID, "sleep": 3}, gadfly={"readers": {"reading-": "rests"}})
        scene.hook("UserPromptSubmit", prompt="Made up.")
        scene.shell(f": frame-loop carries {handle}", call=f"carries {handle}")
        scene.write("list.py", "changed\n")
        scene.shell(f": frame-loop done {handle}", call=f"done {handle}")
        event = {"hook_event_name": "Stop", "cwd": str(scene.project), "session_id": scene.session}
        hook = subprocess.Popen(
            launch.argv(ROOT / "hooks" / "run.sh"),
            stdin=subprocess.PIPE,
            stdout=subprocess.DEVNULL,
            text=True,
            encoding="utf-8",
            env=dict(os.environ),
        )
        hook.stdin.write(json.dumps(event))
        hook.stdin.close()
        waited = time.monotonic() + 60
        while not scene.calls("claude") or "now" not in live(scene):  # the writer asked: the hook is mid-run
            self.assertLess(time.monotonic(), waited)
            time.sleep(0.05)
        hook.kill()  # as the host stops a hook the person interrupted: nothing of it runs on
        hook.wait()
        held = scene.by_hand("line", scene.session)[1]["now"]
        self.assertEqual(held["ended"], words.NOW_STOPPED)  # left behind, and said to have been stopped
        self.assertGreater(held["about"], 0)  # about how many reader calls it takes, known as it began
        if not held["records"]:  # stopped while the writer wrote, before any reader: its calls, as they moved
            self.assertEqual((held["said"], held["spent"]), (words.NOW_TURN, words.spent_said(0, held["writer"])))
        else:  # the calls so far of about how many, as the band draws them
            calls = words.NOW_CALLS.format(n=held["records"], about=held["about"])
            self.assertEqual((held["said"], held["spent"]), (words.NOW_READING, calls))

    def test_while_the_writer_works_the_line_counts_its_calls_and_never_a_reading_standing_still(self):
        scene = shop(Scene(self), on=False)
        scene.hook("SessionStart")
        held = {"said": words.NOW_READING, "began": time.time(), "at": time.time(), "about": 84, "records": 0}
        cases = (
            ({"writer": 0}, words.NOW_TURN, ""),  # nothing asked yet: no reading said, and no naught counted
            ({"writer": 46}, words.NOW_TURN, words.spent_said(0, 46)),  # the account written, call by call
            ({"writer": 46, "records": 9}, words.NOW_READING, words.NOW_CALLS.format(n=9, about=84)),  # reading
        )
        for counts, said, spent in cases:
            with self.subTest(counts=counts):
                run = {**held, **counts, "pid": os.getpid(), "until": time.time() + 600}
                self.assertTrue(machine.set_now(scene.where, scene.session, run))
                got = scene.by_hand("line", scene.session)[1]["now"]
                self.assertEqual((got["said"], got["spent"]), (said, spent))

    def test_the_live_reader_drops_its_estimate_as_soon_as_it_reaches_it(self):
        scene = shop(Scene(self), on=False)
        scene.hook("SessionStart")
        held = {
            "said": words.NOW_READING,
            "began": time.time(),
            "at": time.time(),
            "pid": os.getpid(),
            "until": time.time() + 600,
            "writer": 5,
            "tokens": 12000,
            "about": 108,
        }
        for n, expected in ((96, "96 of about 108 calls"), (108, "108 model calls"), (120, "120 model calls")):
            with self.subTest(records=n):
                run = {**held, "records": n}
                self.assertTrue(machine.set_now(scene.where, scene.session, run))
                got = scene.by_hand("line", scene.session)[1]["now"]
                self.assertEqual(got["spent"], expected)
                self.assertEqual({key: got[key] for key in run}, run)

    def test_the_line_says_why_a_run_ended_where_its_process_is_gone_or_its_limit_passed(self):
        scene = shop(Scene(self), on=False)
        scene.hook("SessionStart")
        gone = subprocess.Popen([sys.executable, "-c", "pass"])
        gone.wait()
        held = {"said": "made up", "began": time.time(), "at": time.time(), "writer": 0, "records": 0}
        for pid, until, ended in (
            (gone.pid, time.time() + 600, words.NOW_STOPPED),
            (os.getpid(), time.time() - 1, words.NOW_PAST),  # the test's own process lives on, past the run's limit
            (os.getpid(), time.time() + 600, None),  # it lives, within its limit: no cause is known
        ):
            with self.subTest(ended=ended):
                self.assertTrue(machine.set_now(scene.where, scene.session, {**held, "pid": pid, "until": until}))
                self.assertEqual(scene.by_hand("line", scene.session)[1]["now"].get("ended"), ended)

    def test_a_write_the_watchs_lock_refuses_is_let_go_and_none_is_made_while_this_process_holds_it(self):
        scene = shop(Scene(self), on=False)
        scene.hook("SessionStart")
        before = (scene.where / machine.LIVE / f"{scene.session}.json").read_text("utf-8")
        with machine._locked(scene.where):
            run = now.Run(scene.where, scene.session, "made up", time.time() + 60)
            started = time.monotonic()
            run.write(force=True)  # never waits on its own lock
            self.assertLess(time.monotonic() - started, 1)
        self.assertEqual((scene.where / machine.LIVE / f"{scene.session}.json").read_text("utf-8"), before)
        hold_lock.holder(self, scene.where)
        self.assertFalse(machine.set_now(scene.where, scene.session, {"said": "made up"}))
        self.assertEqual((scene.where / machine.LIVE / f"{scene.session}.json").read_text("utf-8"), before)


def record(served="made by private-1, read by a reader", trial="baseline", sha="a" * 64, usage=None, opening=None):
    raw = json.dumps({"made": {"sha256": sha, "text": "1. A step."}, "read": "yes"}) if sha else ""
    return {
        "input": "claim",
        "trial": trial,
        "served": served,
        "raw": raw,
        "usage": usage or {},
        "observation": None if opening else "yes",
        "opening": opening,
    }


class CountTests(unittest.TestCase):
    """The counts are read from Gadfly's records as its command keeps them, one record a call, as they grow."""

    def test_records_are_counted_as_they_grow_and_a_line_in_mid_write_is_not(self):
        scene = Scene(self)
        folder = machine.folders(scene.where / "runs" / "made-up" / "runs")
        run = now.Run(scene.where, "", "made up", time.time() + 60)

        def add(*held, torn=""):
            with open(folder / "1.jsonl", "a", encoding="utf-8") as file:
                file.write("".join(json.dumps(each) + "\n" for each in held) + torn)

        with now.records(None):
            pass  # a command that makes no call counts nothing
        run.reading = folder
        add(record(usage={"input_tokens": 100, "output_tokens": 20, "reasoning_tokens": 5}), record(trial="repeat"))
        run.recount()
        self.assertEqual(run.counts, now.Counts(2, 120))
        add(
            record(trial="input-inversion", sha="b" * 64),
            record(opening="the maker failed (OSError)", sha=""),
            torn='{"input": "claim", "tri',
        )
        run.recount()
        self.assertEqual(run.counts, now.Counts(4, 120))
        add(torn='al": "baseline"}\n')  # the line in mid-write, whole now
        add(record(served="made by kept-step, read by a reader", sha="c" * 64))
        run.recount()
        self.assertEqual(run.counts, now.Counts(6, 120))

    def test_each_gadfly_command_that_makes_calls_names_where_it_keeps_its_records(self):
        self.assertEqual(str(reading._records_of(["firm", "f.json", "--runs", "r/runs", "--json"])), "r/runs")
        for args in (["gate", "a", "b", "--runs", "r"], ["report", "f", "r/1.jsonl"], ["--version"], []):
            self.assertIsNone(reading._records_of(args))

    def test_no_record_with_usage_leaves_the_tokens_unknown_and_the_spend_says_its_calls(self):
        spent = now.Spent(4, 2, 9, None)
        self.assertEqual(words.spend(spent), words.SPENT_CALLS.format(n=11))
        self.assertEqual(words.spend(spent._replace(tokens=61204)), words.SPENT_TOKENS.format(tokens="61.2k"))
        self.assertEqual(words.spend(now.Spent(1, 1, 0, None)), words.SPENT_CALLS_ONE)


class SpentTests(unittest.TestCase):
    """What the checks of a session spent, kept beside its line in the live file for the band's resting line, and
    told in short wherever a person reads tokens."""

    def test_each_run_adds_what_it_spent_to_the_sessions_own_and_the_line_answers_it(self):
        scene = shop(Scene(self))
        where, session = scene.where, scene.session
        scene.hook("UserPromptSubmit", prompt="Made up.")  # the hooks' own line, which the watch records
        with now.running(where, session, words.NOW_TURN, time.monotonic() + 60) as run:
            run.writer += 2
        self.assertEqual(machine.live(where, session)["spent"], {"tokens": 0, "calls": 2})
        with now.running(where, session, words.NOW_TURN, time.monotonic() + 60) as run:
            run.done = now.Counts(records=4, tokens=900)
        self.assertEqual(machine.live(where, session)["spent"], {"tokens": 900, "calls": 6})
        machine.set_live(where, session, "the next event's line", {"open": 1}, 2.0)  # a hook's own line keeps it
        self.assertEqual(machine.live(where, session)["spent"], {"tokens": 900, "calls": 6})
        code, said = scene.by_hand("line", session)
        self.assertEqual((code, said["spent"]), (0, words.spent_said(900, 6)))  # said, as the band draws it
        self.assertEqual(said["spent"], "900 tokens")
        machine.set_live(where, "another-session", "x", {}, 1.0)
        self.assertNotIn("spent", machine.live(where, "another-session"))  # nothing spent: nothing kept

    def test_tokens_are_told_in_short_with_one_rule_of_rounding(self):
        cases = {
            0: "0",
            842: "842",
            999: "999",
            1000: "1.0k",
            8200: "8.2k",
            9949: "9.9k",
            9950: "10.0k",
            57300: "57.3k",
            422300: "422.3k",
            999949: "999.9k",
            999950: "1m",
            1000000: "1m",
            1250000: "1.3m",
            12340000: "12.3m",
        }
        for n, said in cases.items():
            with self.subTest(n=n):
                self.assertEqual(words.tokens(n), said)
        self.assertEqual(words.spend(now.Spent(47, 1, 9, 8214)), "8.2k tokens")
        self.assertEqual(words.spend(now.Spent(47, 2, 9, None)), "11 model calls")
        self.assertEqual(words.spend(now.Spent(0, 0, 0, None)), words.NO_CALL)

    def test_seconds_past_a_minute_are_told_as_minutes_wherever_a_person_reads_how_long(self):
        cases = {
            0: "0 s",
            42: "42 s",
            59: "59 s",
            60: "1 m",
            100: "1 m 40 s",
            120: "2 m",
            3599: "59 m 59 s",
            3600: "60 m",
            47.9: "47 s",
        }  # the band draws the same from the templates `line` hands it, TIME_UNITS
        for seconds, said in cases.items():
            with self.subTest(seconds=seconds):
                self.assertEqual(words.duration(seconds), said)
        spent = now.Spent(100, 1, 9, 185500)
        self.assertEqual(words.took_reading(spent), "the check took 1 m 40 s for 185.5k tokens")
        self.assertEqual(
            words.pieces_block(spent, [], read=True).splitlines()[0],
            "frame-loop · 1 m 40 s · 185.5k tokens",  # the time and spend of what was read, no count where no task is
        )


if __name__ == "__main__":
    unittest.main()
