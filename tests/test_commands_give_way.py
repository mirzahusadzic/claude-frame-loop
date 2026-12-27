"""The commands a turn's end runs give way to the person: an OK, a switch or a message of theirs stops the one that
runs and keeps the next from starting, goes through in a moment, and each stopped command runs at the next turn's end.
A command stopped so is no failure, passes nothing and sends nobody back."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import os
import shlex
import subprocess
import time
import unittest
from pathlib import Path
from unittest import mock

from reviewed import asked
from scene import Scene, by_command, declared, entry, lay, on_item

from frameloop import claims, hooks, machine, now, piece, steps, watch, words, work

RUN = Path(__file__).resolve().parent.parent / "hooks" / "run.sh"
LONG = 60  # seconds each slow command sleeps: nothing here may wait for one
SOON = 20  # and what the person sent goes through well within this
TASK, STEP, ROW = "The notes stay in order.", "The notes are sorted", "The notes are sorted by their time."
OTHER, STEP_2 = "The notes can be counted.", "The notes are counted"
LAST = "The count is printed"


class GiveWay(unittest.TestCase):
    def setUp(self):
        """A plan of one step with a command that sleeps until `fast` stands, the check on, every row answered yes."""
        self.scene = scene = Scene(self)
        scene.write("README.md", "A list of notes.\n")
        self.began, self.fast, self.ran = (scene.outside / name for name in ("began", "fast", "ran"))
        began, fast, ran = (shlex.quote(str(path)) for path in (self.began, self.fast, self.ran))
        self.slow = f"touch {began}; test -f {fast} || sleep {LONG}; echo ran >> {ran}"
        ident = self.plan(TASK, STEP, ROW, self.slow)
        code, said = scene.approving(ident, "--ticked", "0,1")
        self.assertEqual(code, 0, said)
        machine.set_switch(scene.where, True)
        scene.fakes()

    def plan(self, task, step, row, command, last=None) -> str:
        """A plan of one task and one step, and a `last` one with no command, kept as the session proposes it."""
        items = [
            declared("T1", task),
            entry("W1", row, rests=[on_item("T1")]),
            entry("C1", f"The tests of «{step}» pass.", by_command("Run them.", command), [on_item("T1")]),
        ]
        items += [entry("W2", f"{last} too.", rests=[on_item("T1")])] if last else []
        return self.scene.propose(lay(items, [(step, ["W1", "C1"]), *([(last, ["W2"])] if last else [])]))["id"]

    def event(self, name, **more) -> str:
        base = {"hook_event_name": name, "cwd": str(self.scene.project), "session_id": self.scene.session}
        return json.dumps({**base, **more})

    def turn(self, *markers, change="notes = sorted(notes)\n", step=STEP):
        """A turn of the step's work, up to its end."""
        self.scene.hook("UserPromptSubmit", prompt="Go.")
        handle = steps.handles(claims.load(self.scene.project))[("", self.row(step))]
        for n, verb in enumerate(markers):
            if n:
                self.scene.write("list.py", change)
            self.scene.shell(f": frame-loop {verb} {handle}", call=f"m-{time.time_ns()}")

    def row(self, step=STEP) -> str:
        frame = claims.load(self.scene.project).frames[""]
        return claims.row_id("", next(each for each in frame["claims"] if each["words"] == step))

    def check(self) -> subprocess.Popen:
        """The turn's end as the host runs it: marked due by the hook it waits for, and checked in a process of its own
        behind the prompt, given back once its slow command runs."""
        end = self.event("Stop", stop_hook_active=False, **{hooks.BEHIND: True})
        self.assertEqual(hooks.respond(end), "")
        child = subprocess.Popen(
            [str(RUN), hooks.CHECKS],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            env=dict(os.environ),
        )
        self.addCleanup(lambda: child.poll() is None and child.kill())
        child.stdin.write(end)
        child.stdin.close()
        self.until(self.began.exists)
        return child

    def until(self, so) -> None:
        end = time.monotonic() + SOON
        while not so():
            self.assertLess(time.monotonic(), end, "it never came")
            time.sleep(0.05)

    def ended(self, child) -> str:
        """The check's own end: it woke nobody, and what its report tells the person."""
        out, err = child.stdout.read(), child.stderr.read()
        self.assertEqual((child.wait(SOON), out, err), (0, "", ""))
        return "\n".join(each["said"] for each in self.scene.by_hand("line", self.scene.session)[1]["reports"])

    def timed(self, act):
        """What `act` gives, which took well under the command's own time."""
        began = time.monotonic()
        given = act()
        self.assertLess(time.monotonic() - began, SOON)
        return given

    def standing(self, said=STEP):
        return self.scene.standing("", said).tension


@unittest.skipIf(os.name == "nt", "the command is a POSIX shell's")
class TheirsGoesFirstTests(GiveWay):
    def test_an_ok_stops_the_command_and_goes_through_in_a_moment(self):
        other = self.plan(OTHER, STEP_2, "The list prints a count.", "true")
        self.turn("carries", "done")
        child = self.check()
        code, said = self.timed(lambda: self.scene.approving(other, "--ticked", "0,1"))
        self.assertEqual((code, said.get("busy")), (0, None), said)
        self.ended(child)
        self.assertFalse(self.ran.exists())  # stopped, never left to run on

    def test_a_message_stops_it_too_and_the_command_runs_at_the_next_turns_end(self):
        self.turn("carries", "done")
        child = self.check()
        self.timed(lambda: self.scene.hook("UserPromptSubmit", prompt="One more thing."))
        report = self.ended(child)
        self.assertEqual(machine.lasts(self.scene.where), {})  # no failure of the work
        self.assertNotIn("failed", report)
        self.assertEqual((self.standing(), asked(self.scene)), ("unread", []))
        state = hooks._piece_state(hooks.see(self.scene.project), STEP, {}, {})
        self.assertEqual(state, ("unread", words.BLOCK_TO_RUN))  # done, its check still to come
        self.fast.write_text("yes\n", "utf-8")
        self.scene.hook("Stop", stop_hook_active=False)  # a turn that changed nothing
        self.assertEqual(self.ran.read_text("utf-8"), "ran\n")
        self.assertEqual((self.standing(), len(asked(self.scene))), ("fulfilled", 1))
        self.assertEqual(piece.gave_way(work.chain(self.scene.project, self.scene.where)), ())
        self.scene.hook("UserPromptSubmit", prompt="Thanks.")
        self.scene.hook("Stop", stop_hook_active=False)
        self.assertEqual(self.ran.read_text("utf-8"), "ran\n")  # once

    def test_a_command_that_held_before_stays_so_and_runs_again_all_the_same(self):
        ident = self.plan(OTHER, STEP_2, "The notes are counted whole.", self.slow, LAST)
        self.assertEqual(self.scene.approving(ident, "--ticked", "0,1,2")[0], 0)
        self.fast.write_text("yes\n", "utf-8")
        self.turn("carries", "done", step=STEP_2, change="count = len(notes)\n")
        self.scene.hook("Stop", stop_hook_active=False)
        self.assertEqual(self.standing(STEP_2), "fulfilled")
        self.fast.unlink()
        self.began.unlink()
        self.turn("carries", "done", step=LAST, change="count = len(notes)\nprint(count)\n")  # the plan ends
        child = self.check()  # its command runs once more
        self.timed(lambda: self.scene.hook("UserPromptSubmit", prompt="One more thing."))
        self.ended(child)
        self.assertEqual(self.standing(STEP_2), "fulfilled")
        self.fast.write_text("yes\n", "utf-8")
        self.scene.hook("Stop", stop_hook_active=False)
        self.assertEqual(self.ran.read_text("utf-8"), "ran\nran\n")

    def test_each_answer_of_theirs_goes_first(self):
        for argv in (("switch", "off"), ("filters", "off"), ("reviewer", "session")):
            with self.subTest(argv[0]):
                self.scene.by_hand("switch", "on")
                self.began.unlink(missing_ok=True)
                self.turn("carries", "done", change=f"notes = sorted(notes)  # {argv[0]}\n")
                child = self.check()
                code, answer = self.timed(lambda argv=argv: self.scene.by_hand(*argv))
                self.assertEqual((code, answer.get("busy")), (0, None), answer)
                self.ended(child)
        self.assertFalse(self.ran.exists())

    def test_what_was_stopped_sends_nobody_back(self):
        self.turn("carries", "done")
        child = self.check()
        self.scene.hook("UserPromptSubmit", prompt="One more thing.")
        self.ended(child)
        turns = [row for row in machine.logged(self.scene.where) if row.get("event") == "turn"]
        self.assertNotIn("way", turns[-1])
        self.assertNotIn("asks", turns[-1])

    def test_a_step_changed_since_runs_it_at_its_own_next_done(self):
        self.turn("carries", "done")
        child = self.check()
        self.scene.hook("UserPromptSubmit", prompt="One more thing.")
        self.ended(child)
        self.fast.write_text("yes\n", "utf-8")
        self.scene.write("list.py", "notes = sorted(notes, key=added)\n")
        self.scene.hook("Stop", stop_hook_active=False)
        self.assertFalse(self.ran.exists())
        self.assertEqual(self.standing(), "opened")
        self.turn("carries", "done", change="notes = sorted(notes, key=time)\n")
        self.scene.hook("Stop", stop_hook_active=False)
        self.assertEqual((self.ran.read_text("utf-8"), self.standing()), ("ran\n", "fulfilled"))


class AskedTests(GiveWay):
    """How a command is asked to give way, and when it is not."""

    def test_no_command_is_stopped_while_a_call_of_the_sessions_keeps_the_hand_waiting_too(self):
        scene = self.scene
        scene.hook("UserPromptSubmit", prompt="Go.")
        scene.hook("PreToolUse", tool_name="Bash", tool_use_id="c-1", tool_input={"command": "sleep 9"})
        with watch.commanding(scene.where):
            self.assertEqual(sorted(watch.cleared(scene.where)), sorted(["Bash", watch.COMMAND]))
            self.assertFalse((scene.where / machine.GIVE_WAY).exists())

    def test_a_command_that_does_not_end_keeps_the_hand_waiting_as_before(self):
        with mock.patch.object(watch, "GIVE_SECONDS", 0.2), watch.commanding(self.scene.where):
            self.assertEqual(watch.cleared(self.scene.where), [watch.COMMAND])
            mark = machine.owner(self.scene.where, machine.GIVE_WAY, str(os.getpid()))
            self.assertEqual(mark, os.getpid())

    def test_with_no_watch_nothing_is_out(self):
        (self.scene.where / machine.WATCH).unlink()
        self.assertEqual(watch.cleared(self.scene.where), [])

    def test_no_run_gives_way_outside_a_turns_end(self):
        self.assertFalse(now.gives_way())

    def test_a_wish_left_by_a_process_that_ended_goes_at_the_next_turns_end(self):
        gone = subprocess.Popen(["true"])
        gone.wait()
        machine.mark(self.scene.where, machine.GIVE_WAY, str(gone.pid), gone.pid)
        self.scene.hook("Stop", stop_hook_active=False)
        self.assertEqual(list((self.scene.where / machine.GIVE_WAY).iterdir()), [])

    def test_a_record_out_of_form_leaves_nothing_to_run(self):
        for said in (None, "x", [["tick"]], [["tick", 1]], ["tick"], {"tick": "at"}):
            self.assertEqual(work._later(said), ())
        self.assertEqual(work._later([["tick", "a", "b"], []]), (("tick", ("a", "b")),))


if __name__ == "__main__":
    unittest.main()
