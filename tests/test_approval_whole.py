"""An approval is read again under its lock, and its writes are whole or none."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import io
import json
import threading
import unittest
from unittest import mock

from scene import Scene
from test_footprint import work_on
from test_plans import approve, command_plan, handle

from frameloop import __main__ as command
from frameloop import claims, hooks, machine, proposal

B = "Notes can be exported."
PA = "The list keeps the order notes came in."
PB = "Notes leave as files."


class ApprovalWholeTests(unittest.TestCase):
    def test_a_plan_a_stop_opens_while_an_approval_waits_is_not_retired(self):
        scene = Scene(self)
        approve(scene, command_plan("Count", PA, "A1", "The command passes."))
        machine.set_switch(scene.where, True)
        scene.hook("UserPromptSubmit", prompt="The check is on.")
        named = handle(scene, PA)
        work_on(scene, {"count.py": "count = 1\n"}, f"carries {named}", f"done {named}")
        old = claims.plan_of(scene.row("", PA))
        self.assertIn(old, hooks.finished(hooks.see(scene.project)))

        waiting = scene.propose(command_plan("Export", PB, "B1", B), current=True)["id"]
        code, shown = scene.by_hand("show", waiting)
        self.assertEqual(code, 0, shown)
        waited, release, answers = threading.Event(), threading.Event(), []
        real = proposal.tick

        def paused(*args, **more):
            waited.set()
            release.wait()
            return real(*args, **more)

        def press():
            answers.append(command.approve(waiting, [0], shown["shown"]))

        out = io.StringIO()
        with (
            mock.patch.object(command, "_project", return_value=(scene.project, None)),
            mock.patch.object(command, "_out", return_value=None),
            mock.patch.object(command.proposal, "tick", side_effect=paused),
            mock.patch.object(command.sys, "stdout", out),
        ):
            pressing = threading.Thread(target=press)
            pressing.start()
            waited.wait()
            work_on(scene, {"count.py": "count = 2\n"}, f"carries {named}")
            self.assertNotIn(old, hooks.finished(hooks.see(scene.project)))
            release.set()
            pressing.join()

        self.assertEqual(answers, [0])
        answer = json.loads(out.getvalue())
        self.assertIsNone(answer["retired"])
        self.assertEqual(scene.lefted(), [])
        self.assertIn(PA, [row["words"] for row in scene.framed()["claims"]])


if __name__ == "__main__":
    unittest.main()
