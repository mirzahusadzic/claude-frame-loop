"""What runs now, at its edges: a refused write, a clearing retried, the quiet paths with
no run, and a beat that fails."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import threading
import time
import unittest
from unittest import mock

from scene import Scene

from frameloop import machine, now


class WriteTests(unittest.TestCase):
    def test_a_write_the_store_refuses_leaves_what_was_shown_and_the_live_file(self):
        scene = Scene(self)
        run = now.Run(scene.where, scene.session, "made up", time.time() + 60)
        with mock.patch.object(machine, "set_now", return_value=False) as refused:
            run.write(force=True)
        self.assertEqual(refused.call_count, 1)
        self.assertIsNone(run.shown)
        self.assertEqual(machine.live(scene.where, scene.session), {})
        with mock.patch.object(machine, "set_now", wraps=machine.set_now) as kept:
            run.write(force=True)
        self.assertEqual(kept.call_count, 1)
        self.assertIsNotNone(run.shown)
        self.assertEqual(machine.live(scene.where, scene.session)["now"]["said"], "made up")


class ClearingTests(unittest.TestCase):
    def test_taking_what_runs_out_is_tried_three_times_where_each_write_is_refused(self):
        scene = Scene(self)
        where, session = scene.where, scene.session
        real = machine.set_now
        calls = []

        def spy(target, name, held, spent=None):
            calls.append(held)
            if held is None:
                return False
            return real(target, name, held, spent)

        with mock.patch.object(machine, "set_now", spy):
            with now.running(where, session, "made up", time.monotonic() + 60):
                now.doing("made up")  # written as it first says what it does
                self.assertIn("now", machine.live(where, session))
        self.assertEqual(len([held for held in calls if held is None]), 3)
        self.assertIn("now", machine.live(where, session))

    def test_taking_what_runs_out_stops_at_the_first_write_that_lands(self):
        scene = Scene(self)
        where, session = scene.where, scene.session
        real = machine.set_now
        calls = []

        def spy(target, name, held, spent=None):
            calls.append(held)
            if held is None and len([each for each in calls if each is None]) < 2:
                return False
            return real(target, name, held, spent)

        with mock.patch.object(machine, "set_now", spy):
            with now.running(where, session, "made up", time.monotonic() + 60):
                pass
        self.assertEqual(len([held for held in calls if held is None]), 2)
        self.assertNotIn("now", machine.live(where, session))


class QuietTests(unittest.TestCase):
    def test_doing_with_no_run_is_quiet_and_keeps_no_live_file(self):
        scene = Scene(self)
        self.assertIsNone(now._RUN)
        now.doing("made up")
        self.assertIsNone(now._RUN)
        self.assertEqual(machine.live(scene.where, scene.session), {})

    def test_refresh_with_no_run_returns_quietly(self):
        self.assertIsNone(now._RUN)
        self.assertIsNone(now.refresh())

    def test_a_run_that_waited_resumes_what_it_first_said(self):
        scene = Scene(self)
        with now.running(scene.where, scene.session, "first", time.monotonic() + 60) as run:
            run.write(force=True)
            run.said = "next"
            now.resumed()
            self.assertEqual(run.said, "first")

    def test_running_with_no_session_writes_nothing_but_counts_all_the_same(self):
        scene = Scene(self)
        with mock.patch.object(machine, "set_now") as spy:
            with now.running(scene.where, "", "made up", time.monotonic() + 60):
                now.called()
                self.assertEqual(now._RUN.calls, 1)
            self.assertIsNone(now._RUN)
        self.assertEqual(spy.call_count, 0)
        self.assertEqual(machine.live(scene.where, ""), {})

    def test_a_call_with_no_run_is_quiet(self):
        scene = Scene(self)
        self.assertIsNone(now._RUN)
        now.called()
        self.assertIsNone(now._RUN)
        self.assertEqual(machine.live(scene.where, scene.session), {})


class TickingTests(unittest.TestCase):
    def test_a_beat_that_fails_is_let_go_and_the_wait_goes_on(self):
        scene = Scene(self)
        with now.running(scene.where, scene.session, "made up", time.monotonic() + 60):
            with mock.patch.object(now, "TICK_SECONDS", 0.01):
                calls = []
                beat = threading.Event()

                def flaky():
                    calls.append(1)
                    if len(calls) == 1:
                        raise RuntimeError("made up")
                    beat.set()

                with mock.patch.object(now, "refresh", flaky):
                    with now.ticking():
                        self.assertTrue(beat.wait(2))
        self.assertGreaterEqual(len(calls), 2)


if __name__ == "__main__":
    unittest.main()
