"""A change another hand makes to the tool's records between two events is told, though the band's look comes first and
is the watch's newest entry. What that look puts back, and what the tool or the person's own hand writes, is told as
no other hand's."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import os
import signal
import subprocess
import sys
import time
import unittest
from unittest import mock

from reviewed import KEEPS, answers, ends, planned, session_told, told, work
from scene import ROOT

from frameloop import approval, machine, watch, words

# A hook of its own process that writes the chain's head and is asked to stop as it writes, by its own thread or while
# another holds the lock, or with nothing under way.
STOPPED = """
import os, signal, sys, threading, time
from pathlib import Path
from frameloop import machine, watch
where, how = Path(sys.argv[1]), sys.argv[2]
def stop():
    os.kill(os.getpid(), signal.SIGTERM)
def write():
    machine.write_whole(where / machine.SNAPSHOTS, "0" * 40)
    stop() if how == "own" else began.set() or time.sleep(0.3)
def kept():
    watch.kept(where, (machine.SNAPSHOTS,), write)
began = threading.Event()
if how == "none":
    with machine._locked(where):
        pass
    stop()
elif how == "own":
    kept()
else:
    with machine._locked(where):
        pass
    other = threading.Thread(target=kept)
    other.start()
    began.wait()
    stop()
    other.join()
time.sleep(5)
print("went on")
"""
CHANGED = "after frame-loop's last look"  # when a change between two events is told to have been


def reviewed(test):
    """A step done, one of its rows answered no, so the folder holds a plan and a review, with the turn after it
    begun; and the word as the band keeps it."""
    scene = planned(test)
    scene.word = scene.by_hand("look")[1]["copies"]
    answers(scene, told(("no", "It does not."), ("yes", "It does.")))
    work(scene, KEEPS, "x = 1\n")
    ends(scene)
    session_told(scene)
    return scene


def foreign(scene) -> list:
    """Another hand's change to a review, a plan, a result and the frame file; each by the name it is told by."""
    review = next((scene.where / machine.REVIEWS).rglob("*.json"))
    review.write_text(review.read_text("utf-8").replace('"no"', '"yes"'), "utf-8")
    plan = scene.where / machine.PROPOSALS / "1.json"
    plan.write_text(plan.read_text("utf-8") + " ", "utf-8")
    (scene.where / machine.LAST).write_text("{}\n", "utf-8")
    frame = scene.project / ".frame" / "frame.json"
    held = json.loads(frame.read_text("utf-8"))
    held["claims"][0]["words"] = "Another task."
    frame.write_text(json.dumps(held), "utf-8")
    return [review.relative_to(scene.where).as_posix(), "proposals/1.json", machine.LAST, ".frame/frame.json"]


def stopped(scene, how) -> tuple:
    """How that hook ended, and what it said past the stop."""
    env = {**os.environ, "PYTHONPATH": str(ROOT)}
    argv = [sys.executable, "-c", STOPPED, str(scene.where), how]
    done = subprocess.run(argv, env=env, stdout=subprocess.PIPE, text=True, timeout=30)
    return done.returncode, done.stdout


class ToldTests(unittest.TestCase):
    def test_a_change_between_turns_is_told_though_the_band_looked_first(self):
        scene = reviewed(self)
        changed = foreign(scene)
        for _ in range(2):  # as at an OK, then at the prompt
            self.assertEqual(scene.look()[1]["restored"], [])
        said = session_told(scene)
        self.assertEqual([name for name in changed if name not in said], [])
        self.assertNotIn(CHANGED, session_told(scene))  # told once

    def test_a_change_while_a_turn_ends_is_told_though_the_band_looked_since(self):
        scene = reviewed(self)
        watch.look(scene.where, scene.project, "Stop", scene.session)
        changed = foreign(scene)
        scene.look()
        late = watch.close(scene.where, scene.project, "Stop", scene.session, lambda changes: {"event": "turn"})
        self.assertEqual({change.name for change in late.changes}, set(changed))

    def test_a_watch_gone_with_its_anchors_is_told_though_the_band_looked_first(self):
        scene = reviewed(self)
        live = (scene.where / machine.LIVE).glob("*.json")
        for path in (scene.where / watch.WATCH, scene.where / machine.LOG, *live):
            path.unlink()
        scene.look()
        self.assertIn(words.watch_changed(False, CHANGED), session_told(scene))


class OwnTests(unittest.TestCase):
    def test_what_the_look_put_back_is_told_as_no_other_hands(self):
        scene = reviewed(self)
        (scene.where / approval.FILE).write_text(approval.text_of((), {}), "utf-8")
        (scene.where / machine.SWITCH).write_text("off\n", "utf-8")
        self.assertEqual(sorted(scene.look()[1]["restored"]), sorted(watch.OWN))
        self.assertNotIn(CHANGED, session_told(scene))

    def test_the_persons_own_writes_before_the_look_are_told_as_no_other_hands(self):
        scene = reviewed(self)
        for verb in (("switch", "off"), ("filters", "on"), ("switch", "on")):
            scene.pressed(*verb)
        scene.look()
        self.assertNotIn(CHANGED, session_told(scene))
        self.assertTrue(machine.reading_on(scene.where))

    def test_a_write_the_host_stops_is_told_as_no_other_hands(self):
        scene = reviewed(self)
        self.assertEqual(stopped(scene, "own"), (-signal.SIGTERM, ""))
        scene.look()
        self.assertNotIn(CHANGED, session_told(scene))

    def test_a_folder_the_band_looks_into_first_is_told_of_nothing(self):
        scene = planned(self)
        scene.word = scene.by_hand("look")[1]["copies"]
        scene.where.rename(scene.outside / "moved")  # the machine folder taken away whole
        self.assertEqual(sorted(scene.look()[1]["restored"]), sorted(watch.OWN))
        said = session_told(scene)
        self.assertNotIn(CHANGED, said)
        self.assertNotIn(words.watch_changed(False, CHANGED), said)


class BegunTests(unittest.TestCase):
    def test_looks_that_leave_no_hooks_entry_in_a_full_chain_begin_no_watch(self):
        scene = reviewed(self)
        copies = {name: machine.copies(scene.where)[name] for name in watch.OWN}
        with mock.patch.object(watch, "KEEP", 3):
            for _ in range(5):
                watch.witness(scene.where, copies)
        chain = json.loads((scene.where / watch.WATCH).read_text("utf-8"))["chain"]
        self.assertEqual({entry["by"] for entry in chain.values()}, {"hand"})
        said = session_told(scene)
        self.assertNotIn(CHANGED, said)
        self.assertNotIn(words.watch_changed(False, CHANGED), said)


@unittest.skipIf(os.name == "nt", "Windows stops a process with no signal")
class StopTests(unittest.TestCase):
    def test_a_stop_waits_for_a_write_and_its_record_and_for_nothing_else(self):
        scene = reviewed(self)
        for how in ("other", "none"):
            with self.subTest(how):
                began = time.monotonic()
                self.assertEqual(stopped(scene, how), (-signal.SIGTERM, ""))
                self.assertLess(time.monotonic() - began, 4)
                held = json.loads((scene.where / watch.WATCH).read_text("utf-8"))["files"]
                self.assertEqual(held[machine.SNAPSHOTS], machine._digest(scene.where / machine.SNAPSHOTS))


if __name__ == "__main__":
    unittest.main()
