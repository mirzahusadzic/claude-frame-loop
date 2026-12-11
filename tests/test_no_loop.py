"""No workflow holds the person or the session in a loop. A turn holds open only for what it did itself, a carry left
standing from before being no act; a turn the way on started is held no more, even where the band could not mark it;
the person's prompt waits for the work to be committed and never for a reader; and a change to tests alone leaves a
piece where its done left it, its commands run again and nothing read."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import os
import subprocess
import unittest
import uuid
from pathlib import Path
from unittest import mock

from test_judged import RISKY, P, done_turn, handle_for, tasked

from frameloop import claims, hold, hooks, ledger, machine, reading, words

RUN = Path(__file__).resolve().parent.parent / "hooks" / "run.sh"  # a hook as the host starts it, its own process
RAN = "The list tests pass."  # P's command, as the block names it
SECONDS = 30  # a prompt that waited for a reader would wait minutes: past this, it waited


def held(out: dict) -> bool:
    return out.get("decision") == "block"


def standing(scene, said):
    seen = hooks.see(scene.project)
    row = next(each for each in seen.tree.frames[""]["claims"] if each["words"] == said)
    return seen.shown[("", claims.row_id("", row))].tension


def said_in(scene, handle, change=None, prompt="Go on.", **more) -> dict:
    """A turn of the session's: its prompt, a carry of `handle` where one is named, `change`, and its end."""
    scene.hook("UserPromptSubmit", prompt=prompt)
    if handle:
        scene.shell(f": frame-loop carries {handle}", call=f"c-{uuid.uuid4().hex[:8]}")
    if change:
        change()
    return scene.hook("Stop", stop_hook_active=False, **more)


def moved(scene, n):
    """A change to P's own file, `list.py`, the n-th of its kind."""
    return lambda: scene.write("list.py", f"notes = sorted(notes, reverse={n % 2 == 0})  # {n}\n")


def opened(test):
    """P done and passed, then its file changed under the carry of the other piece, RISKY, which stands from then on:
    P is open again and not carried, so the turn is held. The scene, RISKY's handle and the way on."""
    scene, handle = tasked(test, risky="commanded")
    assert not held(done_turn(scene, handle))
    other = handle_for(scene, RISKY)
    out = said_in(scene, other, moved(scene, 1))
    assert held(out), out
    return scene, other, out["reason"]


def apart(scene, name, session=None, **more):
    """A hook as the host starts it: its own process through the launcher, given at most SECONDS."""
    event = {"hook_event_name": name, "cwd": str(scene.project), "session_id": session or scene.session, **more}
    done = subprocess.run(
        [str(RUN)], input=json.dumps(event), capture_output=True, text=True, timeout=SECONDS, env=dict(os.environ)
    )
    assert done.returncode == 0, done.stderr
    return json.loads(done.stdout) if done.stdout.strip() else {}


class StandingCarryTests(unittest.TestCase):
    """A carry left standing from an earlier turn is no act of the turn: only what the turn did holds it open."""

    def test_a_turn_that_changes_nothing_is_held_by_nothing_under_a_carry_left_standing(self):
        scene, _, _ = opened(self)
        for prompt in ("Thanks.", "What is left?", "Go on."):
            with self.subTest(prompt=prompt):
                self.assertFalse(held(said_in(scene, None, prompt=prompt)))  # P open again all the while

    def test_a_turn_that_changes_the_work_under_a_carry_left_standing_is_held_still(self):
        scene, _, _ = opened(self)
        self.assertTrue(held(said_in(scene, None, moved(scene, 2), prompt="Change it again.")))

    def test_a_carry_said_in_a_turn_that_changes_nothing_is_no_act_either(self):
        scene, other, _ = opened(self)
        self.assertFalse(held(said_in(scene, other, prompt="Carry on.")))

    def test_the_turns_after_a_done_are_held_by_nothing_while_nothing_is_open(self):
        scene, handle = tasked(self)
        self.assertFalse(held(done_turn(scene, handle)))
        for n in range(3):
            self.assertFalse(held(said_in(scene, None, prompt=f"Question {n}?")))


class EleventhTests(unittest.TestCase):
    """The case that was seen: a passed piece opened by work, then a turn of the band's and the person's own turns
    that change nothing. The turn is held once, and never again until the work changes."""

    def test_the_turn_is_held_once_and_no_turn_after_it_is_held_until_the_work_changes(self):
        scene, other, way = opened(self)  # held once, by the change
        holds = [
            held(said_in(scene, None, prompt=way)),  # the band's own message
            held(said_in(scene, None, prompt="this was very slow, why?")),
            held(said_in(scene, None, prompt="propose a design draft")),
            held(said_in(scene, other, prompt="I thought we solved this very case?")),  # a carry said, no change
        ]
        self.assertEqual(holds, [False] * 4)
        self.assertTrue(held(said_in(scene, None, moved(scene, 2), prompt="Change it.")))  # the work moved: held


if __name__ == "__main__":
    unittest.main()
