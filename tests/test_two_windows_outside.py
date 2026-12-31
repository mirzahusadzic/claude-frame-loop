"""Two windows of one project whose turns end together: a file either changed outside the plan stays known, whichever
check tells last, until it is put back, a step takes it or a plan is approved after it."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import subprocess
import tempfile
import threading
import unittest
from pathlib import Path
from unittest import mock

from desk import FIRST, FOUND, KEPT, PASSED, SECOND, Desk
from reviewed import FINDS, KEEPS
from test_next_turns_check import LOOSE, SOON, Beside
from test_unfinished import RUN, rows

from frameloop import hooks, words


class TogetherTests(Beside):
    """The first window's check has read the log and not told what it found as the other's is over, or the other way."""

    def told(self, desk):
        """Of each turn's end, whose it was and the files it keeps as changed outside the plan."""
        return [(row["session"], (row.get("outside") or {}).get("paths")) for row in rows(desk, "turn")]

    def status(self, desk):
        return desk.scene.by_hand("status")[1]

    def ends_inside(self, desk):
        """The first window's turn ends, and right before it tells what it found the second's ends whole."""
        close, other = hooks._close, []

        def held(*given):
            if not other:
                event = {"hook_event_name": "Stop", "cwd": str(desk.scene.project), "session_id": SECOND}
                other.append(subprocess.run([str(RUN)], input=json.dumps(event), capture_output=True, text=True))
            return close(*given)

        with mock.patch.object(hooks, "_close", held):
            desk.ends(FIRST)
        self.assertEqual([done.returncode for done in other], [0])

    def test_what_the_window_that_ended_last_told_is_kept_by_the_one_that_tells_after_it(self):
        desk = Desk(self, (FIRST, SECOND))
        desk.made(FIRST, KEEPS, "keep.py", KEPT)
        desk.write(SECOND, "loose.py", LOOSE)
        self.ends_inside(desk)
        self.assertEqual(self.told(desk), [(SECOND, ["loose.py"]), (FIRST, ["loose.py"])])
        self.assertNotIn("file", rows(desk, "turn")[-1]["said"])  # told once, by the window that changed it
        for session in (FIRST, SECOND):
            desk.prompt(session)
            desk.ends(session)
            self.assertEqual(self.told(desk)[-1], (session, ["loose.py"]))

    def both(self):
        """The first window's step and a file of no step, and the second's step, whose review comes after: both told."""
        desk = self.under_review((FIRST, SECOND), loose="loose.py")
        desk.scene.fakes(claude={"reviews": ["yes"], "wait": str(self.go), "sleep": 1})
        desk.made(SECOND, FINDS, "find.py", FOUND)
        self.checks.append(self.check(desk, SECOND))
        self.saved(desk, 2)
        self.over()
        self.assertEqual(self.told(desk), [(FIRST, ["loose.py"]), (SECOND, ["loose.py"])])
        self.assertEqual(desk.stand(), (PASSED, PASSED))
        return desk

    def test_a_window_with_nothing_left_to_ask_waits_for_no_review_of_the_other(self):
        desk, ask, folder = Desk(self, (FIRST, SECOND)), hooks._ask_whole, tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        desk.made(FIRST, KEEPS, "keep.py", KEPT)
        desk.made(SECOND, FINDS, "find.py", FOUND)
        self.go, late = Path(folder.name, "go"), threading.Timer(SOON, lambda: self.go.touch())
        self.addCleanup(late.cancel)

        def held(*given):  # the second's turn ends right after the first's review, and its own goes on until it is let
            asked, event = len(desk.scene.calls()), {"hook_event_name": "Stop", "session_id": SECOND}
            desk.scene.fakes(claude={"reviews": ["yes"], "wait": str(self.go)})
            self.checks = [subprocess.Popen([str(RUN)], stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, text=True)]
            self.checks[0].stdin.write(json.dumps({**event, "cwd": str(desk.scene.project)}))
            self.checks[0].stdin.close()
            self.until(lambda: len(desk.scene.calls()) > asked)
            late.start()
            return ask(*given)

        with mock.patch.object(hooks, "_ask_whole", held):
            desk.ends(FIRST)
        self.assertEqual((self.told(desk), self.go.exists()), ([(FIRST, None)], False))
        self.over()
        self.assertEqual(desk.stand(), (PASSED, PASSED))

    def test_a_plan_whose_last_step_passed_beside_it_is_not_ready(self):
        desk = self.both()
        self.assertNotIn(words.READY, rows(desk, "turn")[-1]["said"])
        self.assertIn(words.files_outside(["loose.py"]), self.status(desk))
        self.assertNotIn(words.READY, self.status(desk))

    def test_one_put_back_since_is_let_go(self):
        desk = self.both()
        (desk.scene.project / "loose.py").unlink()
        desk.prompt(SECOND)
        desk.ends(SECOND)
        self.assertEqual(self.told(desk)[-1], (SECOND, None))
        self.assertIn(words.READY, self.status(desk))


class KeptTests(unittest.TestCase):
    """What a turn's end keeps beside what the newest one told since it began."""

    def kept(self, mine, theirs, order="mt", heard=2):
        """`mine` with `theirs`, their turns saved in this order, where the log held `heard` of it as it was read."""
        log = [*({"event": "ended", "commit": each} for each in order), {"event": "turn", "ended": "t"}]
        log[-1]["outside"] = theirs
        with mock.patch.object(hooks, "_recorded", return_value=log):
            return hooks._outside_since(None, None if heard is None else log[:heard], mine, "m")

    def row(self, *paths, pieces=("a",), unlinked=(), **before):
        return hooks._outside_row([*paths], [*unlinked], [*pieces], before)

    def test_a_file_both_changed_stood_before_as_the_turn_saved_first_says(self):
        mine, theirs = self.row("x", x="1"), self.row("x", "y", unlinked=["y"], x="2", y=None)
        for order, x in (("mt", "1"), ("tm", "2")):
            with self.subTest(order):
                kept = self.kept(mine, theirs, order)
                self.assertEqual(kept, self.row("x", "y", unlinked=["y"], x=x, y=None))

    def test_a_plan_approved_between_the_two_covers_what_the_one_before_it_kept(self):
        older, newer = self.row("old", pieces=["a"]), self.row("new", pieces=["a", "b"])
        self.assertEqual(self.kept(older, newer, "mt"), newer)
        self.assertEqual(self.kept(newer, older, "tm"), newer)
        # one retired by it leaves its rows unknown to the newer turn
        self.assertEqual(self.kept(older, self.row("new", pieces=["b"]), "mt"), self.row("new", pieces=["b"]))

    def test_a_row_heard_already_and_one_that_kept_none_change_nothing(self):
        mine, theirs = self.row("x"), self.row("y")
        self.assertEqual(self.kept(mine, theirs, heard=3), mine)
        for none in (None, {}, {"paths": ["y"]}):
            self.assertEqual(self.kept(mine, none), mine)
        self.assertIsNone(self.kept(None, theirs))  # a turn's end that broke before it saw the plan
        self.assertEqual(self.kept(mine, theirs, heard=None), mine)  # or before it read the log


if __name__ == "__main__":
    unittest.main()
