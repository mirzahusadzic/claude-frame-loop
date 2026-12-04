"""Two sessions end a turn at the same moment, and neither turn is lost.

A public-way process test: one approved project, two sessions, each after a
prompt in that session and after work changed in the project, then both Stop
events as real processes through hooks/run.sh. Both processes are started with
their stdin held open, their events staged, and both pipes closed back to back,
so both Stop hooks are released back to back without any sleep, clock, deadline,
barrier, or mock deciding the verdict.

A one-shot approved command is the deterministic witness: a Python command
that takes an exclusive non-blocking flock on a lock file in temp and fails
where another process holds it, then appends one line to a log. The tool runs
a turn's commands under its own lock and keeps a pass with the turn, so the
shared command, due for both sessions at the same content, runs once and no
turn reports a check failure. The verdict never reads a clock: both Stop
processes exit 0, both sessions keep turn rows in the log, both turn snapshots
keep their sessions in the chain, the log holds one run, and no check stays
failed.
"""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import os
import shlex
import subprocess
import sys
import unittest
from pathlib import Path

import launch
from scene import Scene, by_command, entry, lay, shown

from frameloop import claims, machine, reading, words, work

RUN = Path(__file__).resolve().parent.parent / "hooks" / "run.sh"  # the hook as the host starts it

P = "Notes are listed in the order they were added."
R = "A note added twice is listed twice."
S = "An empty list prints nothing."

WITNESS = """\
import fcntl
import sys

lock_path, log_path = sys.argv[1], sys.argv[2]
lock = open(lock_path, "w")
try:
    fcntl.flock(lock.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
except OSError:
    sys.exit(1)  # another command holds it now: fail instead of running twice
with open(log_path, "a", encoding="utf-8") as log:
    log.write("run\\n")
"""


def row_id(scene, said, place=""):
    frame = claims.load(scene.project).frames[place]
    row = next(each for each in frame["claims"] if each["words"] == said)
    return claims.row_id(place, row)


def handle_for(scene, said, place=""):
    return reading.handles(claims.load(scene.project))[(place, row_id(scene, said, place))]


class TwoSessionsEndTogetherTests(unittest.TestCase):
    @unittest.skipIf(os.name == "nt", "the witness command needs fcntl.flock")
    def test_two_stop_processes_at_once_keep_both_turns_and_run_the_shared_command_once(self):
        scene = Scene(self)
        lock, log, script = (scene.outside / name for name in ("witness.lock", "runs.log", "witness.py"))
        script.write_text(WITNESS, "utf-8")
        command = " ".join(shlex.quote(each) for each in (sys.executable, str(script), str(lock), str(log)))
        items = [
            entry("R", R),
            entry("S", S),
            entry("C", "The list tests pass.", check=by_command("Run them.", command)),
        ]
        ident = scene.propose(lay(items, [(P, ["R", "S", "C"])]))
        code, said = scene.approving(ident["id"], "--ticked", "0")
        self.assertEqual(code, 0, said)
        handle = handle_for(scene, P)
        sessions = (scene.session, f"{scene.session}-other")
        for session in sessions:  # each turn begins in its own session
            scene.session = session
            scene.hook("UserPromptSubmit", prompt="Go.")
        scene.write("list.py", "notes = sorted(notes)\n")  # the work both turns end
        for session in sessions:  # each session declares the piece carried and done
            scene.session = session
            for verb in ("carries", "done"):
                scene.shell(f": frame-loop {verb} {handle}", call=f"{verb}-{session}")
        events = [
            json.dumps(
                {"hook_event_name": "Stop", "cwd": str(scene.project), "session_id": session, "stop_hook_active": False}
            )
            for session in sessions
        ]
        procs = [
            subprocess.Popen(
                launch.argv(RUN),
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                encoding="utf-8",
            )
            for _ in sessions
        ]
        try:  # staged together, released together: each reads its event only at EOF
            for proc, event in zip(procs, events):
                self.assertIsNotNone(proc.stdin)
                assert proc.stdin is not None
                proc.stdin.write(event)
                proc.stdin.flush()
            for proc in procs:
                assert proc.stdin is not None
                proc.stdin.close()
                proc.stdin = None  # communicate must not flush a pipe the test has already closed
            finished = [proc.communicate() for proc in procs]
        finally:
            for proc in procs:
                if proc.poll() is None:
                    proc.kill()
                    proc.wait()
        self.assertEqual([proc.returncode for proc in procs], [0, 0], [each[1] for each in finished])
        answers = [json.loads(each[0]) if each[0].strip() else {} for each in finished]
        self.assertTrue(all(shown(answer).startswith(words.BLOCK_NAME) for answer in answers), answers)
        turns = [row for row in machine.logged(scene.where) if row.get("event") == "turn"]
        for session in sessions:
            self.assertTrue([row for row in turns if row.get("session") == session], f"no turn row kept for {session}")
        kept = [snap for snap in work.chain(scene.project, scene.where).snaps if snap.kind == "turn"]
        self.assertGreaterEqual(len(kept), 2)
        self.assertEqual(sorted(snap.session for snap in kept[-2:]), sorted(sessions))
        self.assertEqual(len({snap.commit for snap in kept[-2:]}), 2)
        self.assertEqual(log.read_text("utf-8").splitlines(), ["run"])  # due for both, run once
        self.assertEqual(
            [each for each in machine.lasts(scene.where).values() if each.get("result") == "failed"], []
        )  # and no turn reports a check failure


if __name__ == "__main__":
    unittest.main()
