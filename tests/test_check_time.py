"""A check's own time at a turn's end: each command may take what is left less a reserve for each one still to come,
so one slow check fails as late alone, and the checks after it still run. One cut short so runs once more in the time
the others left."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

from scene import C, Scene, shop, told_pieces

from frameloop import hold, hooks, machine, words


class ShareTests(unittest.TestCase):
    def test_a_slow_check_fails_as_late_alone_and_the_checks_after_it_still_run(self):
        scene = Scene(self)
        holds = [
            {"words": "The whole suite passes.", "command": "sleep 30", "piece": C},
            {"words": "The page builds.", "command": "true", "piece": C},
            {"words": "The lint is clean.", "command": "true", "piece": C},
        ]
        shop(scene, holds=holds, on=False)
        began = time.monotonic()
        with mock.patch.object(hooks, "STOP_SECONDS", 8), mock.patch.object(hold, "RESERVE", 2):
            pieces = told_pieces(
                scene.turn(lambda: (scene.declare("", C), scene.write("web/page.py", "changed\n"), scene.done(C)))
            )
        self.assertLess(time.monotonic() - began, 8)
        late = [each for each in pieces if words.WHY_TIMED_OUT in each]
        self.assertEqual(len(late), 1)  # a line of its own, after the turn's line
        self.assertIn("The whole suite passes.", late[0])
        self.assertIn(words.HELD_CHECKS.format(n=2, m=3), pieces)  # the two after it ran, and held

    def test_many_checks_each_keep_an_even_share_rather_than_a_moment(self):
        # past STOP_SECONDS / RESERVE commands, the reserve for those to come once left the first a moment each, so a
        # check that takes a second or two failed as timed out though the time for all of them was there
        scene = Scene(self)
        holds = [{"words": "The whole suite passes.", "command": "sleep 1.5", "piece": C}] + [
            {"words": f"The check {k} holds.", "command": "true", "piece": C} for k in range(6)
        ]
        shop(scene, holds=holds, on=False)
        with mock.patch.object(hooks, "STOP_SECONDS", 20), mock.patch.object(hold, "RESERVE", 5):
            pieces = told_pieces(
                scene.turn(lambda: (scene.declare("", C), scene.write("web/page.py", "changed\n"), scene.done(C)))
            )
        self.assertEqual([each for each in pieces if words.WHY_TIMED_OUT in each], [])
        self.assertIn(words.HELD_CHECKS.format(n=7, m=7), pieces)  # each ran in its share, and held

    def test_a_check_keeps_at_least_an_even_share_of_the_time_left(self):
        self.assertEqual(hold.share(540.0, 22), 540.0 / 23)  # 23 to run: the reserve alone would leave a moment
        self.assertEqual(hold.share(540.0, 3), 540.0 - 3 * hold.RESERVE)  # few to run: the reserve rules

    def test_a_check_with_none_after_it_may_take_all_the_time_left(self):
        left = 100.0
        self.assertEqual(hold.share(left, 0), left)
        self.assertEqual(hold.share(left, 3), left / 4)  # little left: an even share, more than the reserve leaves
        self.assertGreater(hold.share(10.0, 50), 0)  # never less than a moment of its own


class Clocked:
    """The commands due at a turn's end run on a clock of its own, so a case at full size takes no time: `takes` gives
    the seconds each needs, by its words, `ends` how one ends where it is not held, and `runs` each run made, as
    (words, the seconds it was given)."""

    def __init__(self, takes: dict, ends: "dict | None" = None, left: float = 540.0) -> None:
        self.takes, self.ends, self.now, self.left, self.runs = takes, ends or {}, 1000.0, left, []

    def monotonic(self) -> float:
        return self.now

    def _run(self, kind, name, command, persons, project, deadline):
        given = deadline - self.now
        if given <= 0:
            return (kind, name, "spent", [], None)
        self.runs.append((name, round(given, 3)))
        self.now += min(given, self.takes[name])
        ends = self.ends.get(name, [])
        if len(ends) >= len(self.runs_of(name)):  # this run's own end, where the case names one
            return (kind, name, *ends[len(self.runs_of(name)) - 1])
        return (kind, name, "held", [], 0) if self.takes[name] < given else (kind, name, "late", [], None)

    def runs_of(self, name: str) -> list:
        return [seconds for said, seconds in self.runs if said == name]

    def done(self) -> tuple:
        found = [
            ("", {"words": name, "command": "true"}, f"key {name}", f"at {name}", (), False) for name in self.takes
        ]
        with mock.patch.object(hold, "time", self), mock.patch.object(hold, "_run", self._run):
            self.checks, results, _ = hold.done(found, set(), Path("."), self.now + self.left)
        return {check[1]: check[2] for check in self.checks}, {at[3:]: result for at, result in results.items()}


QUICK = {f"The check {k} holds.": 0.5 for k in range(12)}
SUITE = "The whole suite passes."


class SecondRunTests(unittest.TestCase):
    """A check cut short runs once more, after the others, where they left it more time than it had."""

    def shop(self, command):
        """The slow check first in its piece, then twelve quick ones, and the file its runs are counted in."""
        kept = tempfile.TemporaryDirectory()
        self.addCleanup(kept.cleanup)
        runs = Path(kept.name) / "runs"
        scene = Scene(self)
        slow = {"words": SUITE, "command": f"echo ran >> '{runs}'; {command}", "piece": C}
        shop(scene, holds=[slow, *({"words": said, "command": "true", "piece": C} for said in QUICK)], on=False)
        return scene, runs

    def told(self, scene, seconds, reserve):
        with mock.patch.object(hooks, "STOP_SECONDS", seconds), mock.patch.object(hold, "RESERVE", reserve):
            return told_pieces(
                scene.turn(lambda: (scene.declare("", C), scene.write("web/page.py", "changed\n"), scene.done(C)))
            )

    def test_a_slow_check_before_twelve_quick_ones_holds_in_the_time_they_left(self):
        # a suite that needs 4.5 of 12 s was cut at 3.6 as the twelve after it each kept a reserve, then used none of it
        scene, runs = self.shop("sleep 4.5")
        pieces = self.told(scene, 12, 0.7)
        self.assertEqual(runs.read_text().split(), ["ran", "ran"])  # cut short once, then run again
        self.assertIn(words.HELD_CHECKS.format(n=13, m=13), pieces)  # every check held, the slow one too
        self.assertEqual(machine.lasts(scene.where), {})  # and nothing of the first run is kept as failed

    def test_a_check_that_hangs_runs_twice_at_most_inside_the_turns_time(self):
        scene, runs = self.shop("sleep 60")
        began = time.monotonic()
        pieces = self.told(scene, 8, 0.45)
        self.assertLess(time.monotonic() - began, 30)  # never the minute the check would take: both its runs were cut
        self.assertEqual(runs.read_text().split(), ["ran", "ran"])
        self.assertIn(words.HELD_CHECKS.format(n=12, m=13), pieces)
        self.assertEqual([each["result"] for each in machine.lasts(scene.where).values()], ["late"])
        run = Clocked({SUITE: 900, **QUICK})  # at full size, on a clock of its own
        run.done()
        self.assertEqual((len(run.runs_of(SUITE)), run.now - 1000), (2, 540))  # both runs end inside the turn's time

    def test_a_second_run_the_person_stops_keeps_the_first_result(self):
        stopped = Clocked({SUITE: 600, **QUICK}, {SUITE: [("late", [], None), (hold.STOPPED, [], None)]})
        checks, results = stopped.done()
        self.assertEqual(len(stopped.runs_of(SUITE)), 2)
        self.assertEqual((checks[SUITE], results[SUITE]), ("late", "late"))  # it timed out, and that stands

    def test_at_full_size_a_suite_of_four_minutes_holds_before_twelve_quick_checks(self):
        run = Clocked({SUITE: 244, **QUICK})
        checks, results = run.done()
        self.assertEqual(run.runs_of(SUITE), [180, 354])  # 540 less 12 reserves; then all the others left
        self.assertEqual(set(checks.values()) | set(results.values()), {"held"})

    def test_a_check_the_others_left_no_more_time_runs_once(self):
        run = Clocked({SUITE: 600, "The page builds.": 0.5, "The lint is clean.": 0.5})
        checks, _ = run.done()
        self.assertEqual(run.runs_of(SUITE), [480])  # most of the time already: a second could only be shorter
        self.assertEqual(checks[SUITE], "late")

    def test_a_second_run_waits_for_a_reserve_more_than_the_first_had(self):
        run = Clocked({SUITE: 600, **{said: 0.0 for said in list(QUICK)[:9]}}, left=539)  # 269 given, 270 left
        run.done()
        self.assertEqual(run.runs_of(SUITE), [269])  # as long again, for a second more
        run = Clocked({SUITE: 600, **{said: 0.0 for said in list(QUICK)[:10]}})
        run.done()
        self.assertEqual(run.runs_of(SUITE), [240, 300])

    def test_two_checks_cut_short_share_the_time_left_in_their_order(self):
        run = Clocked({SUITE: 200, "The build ends.": 60, **QUICK})
        checks, results = run.done()
        self.assertEqual(len(run.runs_of(SUITE)), 2)
        self.assertEqual(len(run.runs_of("The build ends.")), 2)
        self.assertEqual(set(checks.values()) | set(results.values()), {"held"})
        self.assertLessEqual(run.now, 1000 + 540)  # inside the turn's time all the same

    def test_a_second_run_that_ends_gives_its_own_result(self):
        ends = [("late", [], None), ("failed", [], 1)]
        checks, results = Clocked({SUITE: 244, **QUICK}, {SUITE: ends}).done()
        self.assertEqual((checks[SUITE], results[SUITE]), ("failed", "failed"))  # it ran to its end, and said no
        ends = [("late", [], None), ("unstarted", [], None)]
        checks, results = Clocked({SUITE: 244, **QUICK}, {SUITE: ends}).done()
        self.assertEqual((checks[SUITE], results[SUITE]), ("late", "late"))  # the second never ran: the first stands

    def test_a_check_that_left_something_running_is_not_run_beside_it(self):
        run = Clocked({SUITE: 244, **QUICK}, {SUITE: [("late", ["lingers"], None)]})
        checks, _ = run.done()
        self.assertEqual((len(run.runs_of(SUITE)), checks[SUITE]), (1, "late"))


class TimeToldTests(unittest.TestCase):
    """Where a check timed out, the line and the row that tell it say after how long."""

    def test_the_time_is_told_in_minutes_and_seconds(self):
        self.assertEqual(words.result_said("late", 180.0), "failed · timed out after 3 m")
        self.assertEqual(words.result_said("late", 100.4), "failed · timed out after 1 m 40 s")
        self.assertEqual(words.result_said("late", 0.4), "failed · timed out after 1 s")  # never after no time at all
        self.assertEqual(words.result_said("late"), "failed · timed out")  # where the time is not known
        self.assertEqual(words.result_said("failed", 180.0), "failed")  # only where time is what ended it

    def test_the_turns_line_and_the_persons_row_tell_the_time_a_check_was_given(self):
        for told in (Scene.turn, Scene.person):
            with self.subTest(told=told.__name__):
                self.told_after(told)

    def told_after(self, told):
        scene = Scene(self)
        shop(scene, holds=[{"words": SUITE, "command": "sleep 30", "piece": C}], on=False)
        with mock.patch.object(hooks, "STOP_SECONDS", 3):
            said = told(scene, lambda: (scene.declare("", C), scene.write("web/page.py", "changed\n"), scene.done(C)))
        late = [line for line in said.splitlines() if words.WHY_TIMED_OUT in line]
        self.assertEqual(len(late), 1, said)
        self.assertIn(SUITE, late[0])
        self.assertRegex(late[0], r"timed out after [123] s$")

    def test_a_check_cut_short_twice_is_told_by_its_second_and_longer_time(self):
        run = Clocked({SUITE: 600, **QUICK})
        run.done()
        self.assertEqual(run.runs_of(SUITE), [180, 354])
        late = words.CHECK_RESULT.format(words=SUITE, result="failed · timed out after 5 m 54 s")
        self.assertEqual(words.check_faults(run.checks), [late])

    def test_a_later_turn_tells_only_that_it_timed_out_as_the_record_holds_no_time(self):
        scene = Scene(self)
        shop(scene, holds=[{"words": SUITE, "command": "sleep 30", "piece": C}], on=False)
        with mock.patch.object(hooks, "STOP_SECONDS", 2):
            scene.turn(lambda: (scene.declare("", C), scene.write("web/page.py", "changed\n"), scene.done(C)))
        (last,) = machine.lasts(scene.where).values()
        self.assertEqual(last, {"place": "", "kind": "command", "name": SUITE, "result": "late"})  # as released
        self.assertIn("failed · timed out at its last run", words.still_failed("late", SUITE))


if __name__ == "__main__":
    unittest.main()
