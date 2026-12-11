"""The person sees every check: a line on the band from a check's commands to its last reader call, an alert that
stands until their next prompt, a message that waits for the commands told as waiting, what a done's check will read
told before it runs, and a check that passed nothing told with what it spent."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import os
import unittest
import uuid
from unittest import mock

from test_judged import SAID, P, done_turn, tasked

from frameloop import claims, hold, hooks, machine, reading, words


def live(scene) -> dict:
    return machine.live(scene.where, scene.session)


def behind_done(scene, handle):
    """A turn of P's, done, its end marked due behind the prompt as the band's Stop marks it."""
    scene.hook("UserPromptSubmit", prompt="Go.")
    scene.shell(f": frame-loop carries {handle}", call=f"s-{uuid.uuid4().hex[:8]}")
    scene.write("list.py", f"notes = sorted(notes)  # {uuid.uuid4().hex[:6]}\n")
    scene.shell(f": frame-loop done {handle}", call=f"s-{uuid.uuid4().hex[:8]}")
    scene.hook("Stop", stop_hook_active=False, **{hooks.BEHIND: True})


if __name__ == "__main__":
    unittest.main()
