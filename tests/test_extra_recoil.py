"""An extra the person kept is a numbered row of its own, with no task above it: its own command failing in the turn
sends the turn back once, with the check on or off, as a piece under a task does; a pass, a stopped command, the turn
the way on started, an open prediction and a row closed hold nothing."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest
from unittest import mock

from scene import C, Scene, shop
from test_judged import done_turn, tasked

from frameloop import claims, hold, hooks, steps


def extra(test, command: str = "false", on: bool = True):
    """The piece C kept as an extra, its one command `command`, approved with the check `on`: the scene and C's
    handle."""
    scene = shop(Scene(test), holds=[{"words": "The build is clean.", "command": command, "piece": C}], on=on)
    key = ("", claims.row_id("", scene.row("", C)))
    return scene, steps.handles(claims.load(scene.project))[key]


def change(scene, handle: str) -> None:
    """A turn that carries C, changes its file and declares it done."""
    scene.hook("UserPromptSubmit", prompt="Go.")
    scene.shell(f": frame-loop carries {handle}", call="carry")
    scene.write("limits/count.py", "changed\n")
    scene.done(C)


def held(out: dict) -> bool:
    return out.get("decision") == "block"


class ExtraRecoilTests(unittest.TestCase):
    def test_an_extra_whose_command_fails_goes_back_once(self):
        for on in (True, False):
            with self.subTest(on=on):
                scene, handle = extra(self, on=on)
                change(scene, handle)
                out = scene.hook("Stop", stop_hook_active=False)
                self.assertTrue(held(out), out)
                self.assertIn(C, out["reason"])
                self.assertIn("The build is clean. · exit 1", out["reason"])

    def test_a_failed_extra_holds_nothing_once_gone_on(self):
        scene, handle = extra(self)
        change(scene, handle)
        self.assertFalse(held(scene.hook("Stop", stop_hook_active=True)))  # the host's mark on the turn gone on in
        scene, handle = extra(self)
        change(scene, handle)
        first = scene.hook("Stop", stop_hook_active=False)
        self.assertTrue(held(first), first)
        scene.hook("UserPromptSubmit", prompt=scene.notice())  # the host's, by which the agent goes on
        scene.done(C)
        self.assertFalse(held(scene.hook("Stop", stop_hook_active=False)))
        scene.hook("UserPromptSubmit", prompt="Update a different file.")
        scene.write("readme.txt", "unrelated\n")
        self.assertFalse(held(scene.hook("Stop", stop_hook_active=False)))  # a failure kept from before starts none

    def test_an_extra_whose_command_passes_holds_nothing(self):
        scene, handle = extra(self, command="true")
        change(scene, handle)
        self.assertFalse(held(scene.hook("Stop", stop_hook_active=False)))

    def test_a_stopped_command_sends_no_extra_back(self):
        scene, handle = extra(self)
        change(scene, handle)
        stopped = ("command", "The build is clean.", hold.STOPPED, [], None)
        with mock.patch.object(hold, "_run", return_value=stopped):
            self.assertFalse(held(scene.hook("Stop", stop_hook_active=False)))

    def test_an_extra_whose_plan_left_a_row_open_goes_back_and_a_closed_one_holds_nothing(self):
        scene, handle = extra(self)
        change(scene, handle)
        scene.hook("Stop", stop_hook_active=True)  # C failed, its turn gone on in: held by nothing
        seen = hooks.see(scene.project)
        root = seen.tree.frames[""]
        failed = frozenset([claims.hold_tick("", root["holds"][0])])
        row = next(item for item in root["claims"] if item["words"] == C)
        self.assertTrue(hooks._recoil(seen, {"rows": []}, failed))
        self.assertFalse(hooks._recoil(seen, {"rows": []}))  # no command of it failed now
        row["predicts"] = "open"
        self.assertTrue(hooks._recoil(seen, {"rows": []}, failed))
        row["predicts"], row["state"] = "fulfilled", "rest"
        self.assertFalse(hooks._recoil(seen, {"rows": []}, failed))

    def test_a_piece_under_a_task_still_goes_back_as_before(self):
        scene, handle = tasked(self, passes=False)
        self.assertTrue(held(done_turn(scene, handle)))


if __name__ == "__main__":
    unittest.main()
