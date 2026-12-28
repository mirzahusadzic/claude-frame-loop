"""The reports of two checks of one session, where the first is held up between telling its turn and giving the band its
report: the person reads them in the turns' order, no message waits for it, and one that died there holds up nothing."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import re
import subprocess
import sys
import time
import unittest
from pathlib import Path

from desk import FIRST
from test_next_turns_check import LOOSE, SOON, Beside
from test_unfinished import rows

from frameloop import hooks, machine

ROOT = Path(__file__).resolve().parents[1]
# a check that waits as it comes to give its report, until the file it is given is gone
HELD = """
import os, sys, time
sys.path.insert(0, sys.argv[1])
from frameloop import hooks, machine
real = machine.add_report
def held(*given):
    while os.path.exists(sys.argv[2]):
        time.sleep(0.02)
    return real(*given)
machine.add_report = held
hooks.behind(sys.stdin.read())
"""


class ReportsTests(Beside):
    def two(self):
        """The first turn told, its report held up; the second turn told too."""
        desk = self.under_review(loose="one.py", held=True)
        desk.prompt(FIRST)
        desk.write(FIRST, "two.py", LOOSE)
        self.checks.append(self.check(desk, FIRST))
        self.saved(desk, 2)
        self.go.touch()
        self.until(lambda: len(rows(desk, "turn")) == 2)
        return desk

    def check(self, desk, session, held=False):
        if not held:
            return super().check(desk, session)
        self.stop = self.go.with_name("stop")
        self.stop.touch()
        event = {"hook_event_name": "Stop", "cwd": str(desk.scene.project), "session_id": session, hooks.BEHIND: True}
        hooks.respond(json.dumps(event))
        argv = [sys.executable, "-c", HELD, str(ROOT), str(self.stop)]
        child = subprocess.Popen(argv, stdin=subprocess.PIPE, text=True)
        child.stdin.write(json.dumps(event))
        child.stdin.close()
        self.addCleanup(child.wait)
        self.addCleanup(child.kill)
        return child

    def reports(self, desk):
        """Of each report the band is given, how many files it tells of."""
        given = machine.live(desk.scene.where, FIRST).get("reports", [])
        return [re.findall(r"(\d) files?’", report["said"]) for report in given]

    def test_the_second_waits_for_the_first_and_no_message_waits_for_either(self):
        desk = self.two()
        time.sleep(1)
        self.assertEqual(self.reports(desk), [])
        sent = time.monotonic()
        desk.prompt(FIRST)
        self.assertLess(time.monotonic() - sent, SOON)
        self.stop.unlink()
        self.over()
        self.assertEqual(self.reports(desk), [["1"], ["2"]])

    def test_one_that_died_before_its_report_holds_up_none(self):
        desk = self.two()
        self.checks[0].kill()
        self.over()
        self.assertEqual(self.reports(desk), [["2"]])


if __name__ == "__main__":
    unittest.main()
