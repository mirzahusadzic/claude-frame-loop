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


class WaitingStopReusesDoneTests(unittest.TestCase):
    @unittest.skipIf(os.name == "nt", "the witness command needs fcntl.flock")
    def test_a_stop_that_waits_for_the_lock_reuses_a_done_at_the_same_tree(self):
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
        for session in sessions:  # both turns begin before the work changes
            scene.session = session
            scene.hook("UserPromptSubmit", prompt="Go.")
        scene.write("list.py", "notes = sorted(notes)\n")
        for session in sessions:  # each session declares the same piece done
            scene.session = session
            for verb in ("carries", "done"):
                scene.shell(f": frame-loop {verb} {handle}", call=f"{verb}-{session}")
        events = [
            json.dumps(
                {"hook_event_name": "Stop", "cwd": str(scene.project), "session_id": session, "stop_hook_active": False}
            )
            for session in sessions
        ]
        hook = """\
import os
import sys

sys.path.insert(0, sys.argv[1])
from frameloop import hooks  # noqa: E402

role, signaled, released = sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
if role == "first":
    mark = hooks._mark

    def gated_mark(*args, **more):
        commit = mark(*args, **more)
        os.write(signaled, b"1")  # the turn is kept, and this stop still holds the commands lock
        os.read(released, 1)
        return commit

    hooks._mark = gated_mark
else:
    commanding = hooks._commanding

    def gated_commanding(*args, **more):
        os.write(signaled, b"1")  # this stop has decided what is due, and waits for the other's lock
        return commanding(*args, **more)

    hooks._commanding = gated_commanding
hooks.main()
"""
        committed = os.pipe()
        ready = os.pipe()
        released = os.pipe()
        procs = []
        try:
            first = subprocess.Popen(
                [
                    sys.executable,
                    "-I",
                    "-c",
                    hook,
                    str(RUN.parent.parent),
                    "first",
                    str(committed[1]),
                    str(released[0]),
                ],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                encoding="utf-8",
                pass_fds=(committed[1], released[0]),
            )
            procs.append(first)
            os.close(committed[1])
            os.close(released[0])
            assert first.stdin is not None
            first.stdin.write(events[0])
            first.stdin.close()
            first.stdin = None
            self.assertEqual(os.read(committed[0], 1), b"1")
            second = subprocess.Popen(
                [sys.executable, "-I", "-c", hook, str(RUN.parent.parent), "second", str(ready[1]), "-1"],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                encoding="utf-8",
                pass_fds=(ready[1],),
            )
            procs.append(second)
            os.close(ready[1])
            assert second.stdin is not None
            second.stdin.write(events[1])
            second.stdin.close()
            second.stdin = None
            self.assertEqual(os.read(ready[0], 1), b"1")
            os.write(released[1], b"1")
            os.close(released[1])
            finished = [proc.communicate() for proc in procs]
        finally:
            for fd in (*committed, *ready, *released):
                try:
                    os.close(fd)
                except OSError:
                    pass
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
        self.assertEqual(sorted(snap.session for snap in kept[-2:]), sorted(sessions))
        self.assertEqual(len({snap.commit for snap in kept[-2:]}), 2)
        self.assertEqual(log.read_text("utf-8").splitlines(), ["run"])

    @unittest.skipIf(os.name == "nt", "the witness command needs fcntl.flock")
    def test_a_done_at_the_same_tree_with_changed_rows_runs_again(self):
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
        first, second = scene.session, f"{scene.session}-other"

        def end(session):
            event = json.dumps(
                {"hook_event_name": "Stop", "cwd": str(scene.project), "session_id": session, "stop_hook_active": False}
            )
            return launch.run(RUN, input=event, capture_output=True, text=True)

        scene.session = first
        scene.hook("UserPromptSubmit", prompt="Go.")
        scene.write("list.py", "notes = sorted(notes)\n")
        for verb in ("carries", "done"):
            scene.shell(f": frame-loop {verb} {handle}", call=f"{verb}-{first}")
        done = end(first)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(log.read_text("utf-8").splitlines(), ["run"])
        frame = scene.framed()  # its step changes while the work tree stands where the command held
        row = next(claim for claim in frame["claims"] if claim["words"] == P)
        row["step"]["lines"] = ["A changed step line."]
        scene.frame(frame)
        scene.session = second
        scene.hook("UserPromptSubmit", prompt="Go.")
        for verb in ("carries", "done"):
            scene.shell(f": frame-loop {verb} {handle}", call=f"{verb}-{second}")
        done = end(second)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(log.read_text("utf-8").splitlines(), ["run", "run"])


if __name__ == "__main__":
    unittest.main()
