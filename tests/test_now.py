"""What runs now: while a turn's end checks, the session's live file holds what runs, when it began and the calls
and tokens so far, as the hooks' own write; it is taken out as the run ends, however it ends, and one left by a
process that is gone is dropped; and what the run spent is told once."""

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

from frameloop import hold, hooks, host, machine, now, review, steps, watch, words, work

REVIEWING = words.now_review(1, 1)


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


class TurnTests(unittest.TestCase):
    def test_a_turn_of_talk_after_a_step_was_reviewed_draws_no_line_of_a_run(self):
        scene, handle = judging(self)
        scene.fakes()
        done(scene, handle)
        seen = spied(self)
        scene.hook("UserPromptSubmit", prompt="thanks, later")
        scene.hook("Stop", stop_hook_active=False)  # nothing to review: nothing runs, so the band draws nothing new
        self.assertEqual([each for each in seen if each is not None], [])

    def test_a_turns_end_says_what_runs_and_tells_what_it_spent_once(self):
        scene, handle = judging(self)
        scene.fakes()
        seen = spied(self)
        with mock.patch.object(now, "NOW_SECONDS", 0):
            told = done(scene, handle)
        said = [each["said"] for each in seen if each]
        self.assertEqual(said[0], words.now_command(1, 1))  # its command runs first, then its review is asked
        self.assertEqual(words.now_command(3, 18), "running command 3 of 18")
        self.assertEqual(sorted(set(said)), sorted({words.now_command(1, 1), words.NOW_TURN, REVIEWING}))
        self.assertEqual(said[-1], "reviewing 1 of 1")  # no row and no step named
        self.assertIsNone(seen[-1])
        self.assertNotIn("now", live(scene))
        reviews, ends = scene.calls(), scene.calls(added=True)  # its step's review, and what the plan's work added
        self.assertEqual((len(reviews), len(ends)), (1, 1))
        spent = now.Spent(0, len(reviews + ends), 220)
        self.assertIn(words.took_reading(spent), timeless(told.split("\n")[0]).split(words.SEP))
        self.assertEqual(told.count(words.TOOK_READING.split("{")[0]), 1)  # told once, on the turn's own line

    def test_while_a_review_is_out_the_band_is_told_which_from_inside_the_call(self):
        scene, handle = judging(self)
        scene.fakes(claude={"sleep": 3})
        seen = spied(self)
        done(scene, handle)
        self.assertIn((REVIEWING, 1), [(each["said"], each["calls"]) for each in seen if each])
        self.assertIsNone(seen[-1])

    def test_a_turn_with_the_check_off_writes_nothing_of_what_runs(self):
        scene = shop(Scene(self), on=False)
        seen = spied(self)
        told = scene.turn(lambda: scene.write("limits/count.py", "changed\n"))
        self.assertEqual(seen, [])
        self.assertNotIn(words.TOOK_READING.split("{")[0], told)


class EndTests(unittest.TestCase):
    """What runs is taken out however the run ends: a failure, a lock held, a review past its time."""

    def test_a_check_that_fails_takes_what_runs_out_all_the_same(self):
        scene = shop(Scene(self))
        scene.fakes()
        seen = spied(self)
        with mock.patch.object(steps, "turn", side_effect=RuntimeError()):
            told = scene.turn(lambda: scene.write("limits/count.py", "changed\n"))
        self.assertEqual(told, words.failed("RuntimeError"))
        self.assertEqual(seen, [None])  # nothing to show before it failed: no line, and taken out all the same
        self.assertNotIn("now", live(scene))

    def test_a_check_another_turns_end_holds_says_it_waits_and_takes_it_out(self):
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

    def test_a_review_past_its_time_takes_it_out_too(self):
        scene, handle = judging(self)
        scene.fakes(claude={"sleep": 3})
        seen = spied(self)
        with mock.patch.object(review, "CALL_SECONDS", 1):
            told = done(scene, handle)
        self.assertIn(words.read_line(P, "unreviewed", "fulfilled", words.REVIEW_LATE), told)
        self.assertIsNone(seen[-1])
        self.assertNotIn("now", live(scene))


class SwitchedOffTests(unittest.TestCase):
    """The person's switch off stops a check that runs: no review starts after it, and the one in flight is
    stopped with all it started."""

    def off_once(self, scene, off=None):
        """The person's /frame-loop off, from a thread, once a review was asked: its exit code and answer; or `off`,
        another hand's write of the switch."""
        switched = []

        def switch():
            waited = time.monotonic() + 60
            while not scene.calls() and time.monotonic() < waited:
                time.sleep(0.05)
            switched.append(off() if off else scene.by_hand("switch", "off"))

        thread = threading.Thread(target=switch)
        thread.start()
        self.addCleanup(thread.join)
        return thread, switched

    def test_off_while_a_review_runs_stops_it_and_no_other_is_asked(self):
        scene, handle = judging(self)
        scene.fakes(claude={"sleep": 30})
        thread, switched = self.off_once(scene)
        started = time.monotonic()
        told = done(scene, handle)
        thread.join()
        self.assertLess(time.monotonic() - started, 20)  # the review's 30 s never waited out
        self.assertEqual(switched[0][1]["said"], words.switched(False))
        (call,) = scene.calls()  # no further call started
        self.assertFalse(host.alive(call["pid"]))  # the one in flight stopped
        self.assertEqual(live(scene)["alert"], words.STOPPED_ALERT)  # the line says who stopped it
        turn = [row for row in machine.logged(scene.where) if row.get("event") == "turn"][-1]
        self.assertNotIn("owed", turn)  # nothing owed for it
        self.assertIn(words.read_line(P, "unread", "fulfilled", words.STOPPED), turn["aside"])
        self.assertNotIn(words.STOPPED, told.split("\n")[0])
        scene.by_hand("switch", "on")  # on again, no turn's end reviews it: the status says none is kept
        self.assertIn(f"{P}{words.SEP}{words.NO_REVIEW_KEPT}", scene.by_hand("status")[1])

    def test_an_off_another_hand_writes_stops_the_run_too_but_is_named_theirs_and_leaves_its_rows_owed(self):
        scene, handle = judging(self)
        scene.fakes(claude={"sleep": 30})

        def forged():  # no entry of the person's own hand
            machine.write_whole(scene.where / machine.SWITCH, "off\n")

        thread, _ = self.off_once(scene, forged)
        started = time.monotonic()
        done(scene, handle)
        thread.join()
        self.assertLess(time.monotonic() - started, 20)  # any off stops the run
        (call,) = scene.calls()
        self.assertFalse(host.alive(call["pid"]))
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

    def test_once_off_no_review_starts_and_a_run_begun_off_or_outside_a_run_never_halts(self):
        scene = shop(Scene(self))
        scene.fakes()
        asked = review.request(P, ["A row."], "[1] + a line")
        self.assertFalse(now.halted())  # outside a run
        with now.running(scene.where, scene.session, words.NOW_TURN, time.monotonic() + 60) as run:
            self.assertFalse(now.halted())
            machine.set_switch(scene.where, False)
            until = time.monotonic() + 60
            self.assertEqual(review._asked(scene.where, asked, (None, None), until)[1], words.STOPPED)
            self.assertEqual(work.ask(["claude", "--version"], scene.project, 5), (None, b""))  # nor any call
            machine.set_switch(scene.where, True)
            self.assertTrue(now.halted())  # kept once seen
        self.assertEqual((scene.calls(), run.calls), ([], 0))  # none started, none counted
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
        out = scene.hook("Stop", stop_hook_active=False)  # its check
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
            "calls": 0,
            "tokens": 0,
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
        scene.fakes(claude={"sleep": 3})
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
        while not scene.calls() or "now" not in live(scene):  # the review asked: the hook is mid-run
            self.assertLess(time.monotonic(), waited)
            time.sleep(0.05)
        hook.kill()  # as the host stops a hook the person interrupted: nothing of it runs on
        hook.wait()
        held = scene.by_hand("line", scene.session)[1]["now"]
        self.assertEqual(held["ended"], words.NOW_STOPPED)  # left behind, and said to have been stopped
        self.assertIn(held["said"], (words.NOW_TURN, REVIEWING))
        self.assertEqual(held["spent"], words.spent_said(0, held["calls"]))  # the calls begun, as they moved

    def test_the_line_counts_the_calls_and_the_tokens_so_far_and_never_a_naught(self):
        scene = shop(Scene(self), on=False)
        scene.hook("SessionStart")
        held = {"said": REVIEWING, "began": time.time(), "at": time.time()}
        for counts, spent in (
            ({"calls": 0, "tokens": 0}, ""),
            ({"calls": 1, "tokens": 0}, "1 model call"),
            ({"calls": 3, "tokens": 12000}, "3 model calls, 12.0k tokens"),
            ({"writer": 46, "records": 9}, ""),  # a run an older release left behind
        ):
            with self.subTest(counts=counts):
                run = {**held, **counts, "pid": os.getpid(), "until": time.time() + 600}
                self.assertTrue(machine.set_now(scene.where, scene.session, run))
                got = scene.by_hand("line", scene.session)[1]["now"]
                self.assertEqual((got["said"], got["spent"]), (REVIEWING, spent))
                self.assertEqual({key: got[key] for key in run}, run)

    def test_the_line_says_why_a_run_ended_where_its_process_is_gone_or_its_limit_passed(self):
        scene = shop(Scene(self), on=False)
        scene.hook("SessionStart")
        gone = subprocess.Popen([sys.executable, "-c", "pass"])
        gone.wait()
        held = {"said": "made up", "began": time.time(), "at": time.time(), "calls": 0}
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


class SpentTests(unittest.TestCase):
    """What the checks of a session spent, kept beside its line in the live file for the band's resting line, and
    told in short wherever a person reads tokens."""

    def test_each_run_adds_what_it_spent_to_the_sessions_own_and_the_line_answers_it(self):
        scene = shop(Scene(self))
        where, session = scene.where, scene.session
        scene.hook("UserPromptSubmit", prompt="Made up.")  # the hooks' own line, which the watch records
        with now.running(where, session, words.NOW_TURN, time.monotonic() + 60) as run:
            run.calls += 2
        self.assertEqual(machine.live(where, session)["spent"], {"tokens": 0, "calls": 2})
        with now.running(where, session, words.NOW_TURN, time.monotonic() + 60) as run:
            run.calls, run.tokens = 4, 900
        self.assertEqual(machine.live(where, session)["spent"], {"tokens": 900, "calls": 6})
        machine.set_live(where, session, "the next event's line", {"open": 1}, 2.0)  # a hook's own line keeps it
        self.assertEqual(machine.live(where, session)["spent"], {"tokens": 900, "calls": 6})
        code, said = scene.by_hand("line", session)
        self.assertEqual((code, said["spent"]), (0, words.spent_said(900, 6)))  # said, as the band draws it
        self.assertEqual(said["spent"], "6 model calls, 900 tokens")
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
        self.assertEqual(words.spend(now.Spent(47, 1, 8214)), "1 model call, 8.2k tokens")
        self.assertEqual(words.spend(now.Spent(47, 11, 0)), "11 model calls")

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
        spent = now.Spent(100, 3, 185500)
        self.assertEqual(words.took_reading(spent), "the check took 1 m 40 s for 3 model calls, 185.5k tokens")
        self.assertEqual(
            words.pieces_block(spent, [], read=True).splitlines()[0],
            "frame-loop · 1 m 40 s · 3 model calls, 185.5k tokens",  # no count of tasks where there is none
        )


if __name__ == "__main__":
    unittest.main()
