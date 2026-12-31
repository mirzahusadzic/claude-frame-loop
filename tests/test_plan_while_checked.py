"""A plan proposed while the last turn's check still runs is kept and may be approved, and neither spoils the other: the
turn under review tells nothing of a plan that came after it, and its answer stands."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import os
import re
import subprocess
import time
import unittest

import launch
from reviewed import KEEPS, ONE, planned, states
from scene import ROOT, SEEN, declared, entry, lay, on_item

from frameloop import machine, piece, words, work

NEXT, STEP = "Notes can be printed.", "A print of the list."
WAITS = "test -f go || { touch began; while ! test -f go; do sleep 0.05; done; }"  # a command that waits for a file


def another():
    """A plan of one task, as the next turn proposes it."""
    return lay([declared("P1", NEXT), entry("S1", "The list is printed.", SEEN, [on_item("P1")])], [(STEP, ["S1"])])


class WhileCheckedTests(unittest.TestCase):
    def stands(self, scene, read):
        """The first task's step passed, and the task waits for the plan's other step alone."""
        self.assertRegex(read, rf"open +1  {re.escape(ONE)} · {words.BLOCK_TO_RUN}")
        self.assertEqual(states(scene)[KEEPS], "fulfilled")

    def begun(self, scene, there):
        """The turn's end as the band runs it, a process of its own, once `there` says that it is under way."""
        event = {"hook_event_name": "Stop", "cwd": str(scene.project), "session_id": scene.session}
        hook = subprocess.Popen(
            launch.argv(ROOT / "hooks" / "run.sh"),
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            env=dict(os.environ),
        )
        self.addCleanup(hook.wait)
        self.addCleanup(hook.stdout.close)
        self.addCleanup(hook.kill)
        hook.stdin.write(json.dumps(event))
        hook.stdin.close()
        until = time.monotonic() + 60
        while not there():
            self.assertLess(time.monotonic(), until)
            time.sleep(0.05)
        return hook

    def ended(self, scene, hook) -> tuple:
        """What the person read of that turn's end, and its row in the log."""
        out = json.loads(hook.stdout.read() or "{}")
        rows = [row for row in machine.logged(scene.where) if row.get("event") == "turn"]
        return out.get("systemMessage") or out.get("reason", ""), rows[-1]

    def looked(self, scene, *ids):
        """The band's look, naming what its picker holds."""
        ids = ",".join(ids)
        code, said = scene.by_hand("look", "--session", scene.session, "--waiting", ids, given=json.dumps(scene.word))
        self.assertEqual(code, 0, said)

    def reviewed(self):
        """A step done, its review asked and not answered until the file `go` is there."""
        scene = planned(self)
        go = scene.outside / "go"
        copies = ("approved.json", machine.SWITCH)  # the person's word, as the band keeps it
        scene.word = {name: (scene.where / name).read_text("utf-8") for name in copies}
        scene.fakes(claude={"reviews": ["yes"], "wait": str(go)})
        scene.declare("", KEEPS)
        scene.write("keep.py", "notes = []\n")
        scene.done(KEEPS)
        return scene, go, self.begun(scene, scene.calls)

    def test_a_plan_proposed_while_the_last_turn_is_reviewed_is_no_work_done_while_it_waited(self):
        scene, go, hook = self.reviewed()
        scene.hook("UserPromptSubmit", prompt="And let me print them.")
        scene.write("keep.py", "notes = []\n\n\ndef listed():\n    return notes\n")  # the same file, in the next turn
        kept = scene.propose(another())
        self.assertEqual(kept["faults"], [], kept)
        self.looked(scene, kept["id"])
        self.assertIsNone(hook.poll())  # still under review
        go.touch()
        said, row = self.ended(scene, hook)
        self.assertIn(ONE, said)
        self.assertNotIn("in the picker", said + row["said"])
        self.assertNotIn("unapproved", row)

    def test_a_plan_approved_while_the_last_turn_is_reviewed_leaves_its_answer_standing(self):
        scene, go, hook = self.reviewed()
        kept = scene.propose(another())
        code, said = scene.approving(kept["id"], "--ticked", "0,1")
        self.assertEqual((code, len(said.get("written") or [])), (0, 1), said)
        self.assertIsNone(hook.poll())
        go.touch()
        read, _ = self.ended(scene, hook)
        self.stands(scene, read)
        self.assertEqual(len(scene.calls()), 1)  # asked once
        self.assertIn(STEP, [row["words"] for row in scene.framed()["claims"]])

    def test_a_plan_is_kept_while_a_command_runs_and_its_approval_stops_that_command(self):
        scene = planned(self, command=WAITS)
        scene.declare("", KEEPS)
        scene.write("keep.py", "notes = []\n")
        scene.done(KEEPS)
        hook = self.begun(scene, (scene.project / "began").exists)
        kept = scene.propose(another())
        self.assertEqual(kept["faults"], [], kept)
        code, said = scene.approving(kept["id"], "--ticked", "0,1")
        self.assertEqual((code, len(said.get("written") or [])), (0, 1), said)  # one press, and nothing let it go
        self.assertNotIn("failed", self.ended(scene, hook)[0])
        self.assertEqual(len(piece.gave_way(work.chain(scene.project, scene.where))), 1)  # for the next turn's end
        (scene.project / "go").touch()
        read = scene.hook("Stop", stop_hook_active=False)["systemMessage"]
        self.stands(scene, read)


if __name__ == "__main__":
    unittest.main()
