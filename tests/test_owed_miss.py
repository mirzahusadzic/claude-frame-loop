"""A row owed from an earlier turn that does not pass when it is read now goes back to the agent once, though the turn
changed nothing; a pass, a miss kept from before and the turn the way on started hold nothing."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

from test_judged import SAID, TASK, done_turn, row_id, tasked

from frameloop import machine


def held(out: dict) -> bool:
    return out.get("decision") == "block"


def reader(scene, task: str) -> None:
    """Every part rests, and the task's own reading gives `task`."""
    readers = {"reading-": "rests", "reading-" + row_id(scene, TASK)[:16]: task}
    scene.fakes(claude={"result": SAID}, gadfly={"readers": readers})


def owing(test):
    """TASK's piece done and its parts passing, the task's own reading unable to run: the task is owed to the next
    turn's end, and this one holds nothing. The scene."""
    scene, handle = tasked(test)
    reader(scene, "fail")
    out = done_turn(scene, handle)
    assert not held(out), out
    turn = [row for row in machine.logged(scene.where) if row.get("event") == "turn"][-1]
    assert ["", row_id(scene, TASK)] in turn.get("owed", []), turn
    return scene


def quiet(scene, prompt: str = "Thanks.", **more) -> dict:
    """A turn that changes nothing and declares nothing, and its end."""
    scene.hook("UserPromptSubmit", prompt=prompt)
    return scene.hook("Stop", **{"stop_hook_active": False, **more})


class OwedMissTests(unittest.TestCase):
    def test_a_quiet_turn_whose_owed_check_misses_goes_back_once(self):
        scene = owing(self)
        reader(scene, "gap")
        out = quiet(scene)
        self.assertTrue(held(out), out)
        self.assertIn(TASK, out["reason"])

    def test_a_quiet_turn_holds_nothing_when_its_owed_check_passes(self):
        scene = owing(self)
        reader(scene, "rests")
        self.assertFalse(held(quiet(scene)))

    def test_a_quiet_turn_holds_nothing_for_a_miss_told_before(self):
        scene, handle = tasked(self)
        reader(scene, "gap")
        self.assertTrue(held(done_turn(scene, handle)))  # the miss after work goes back, once
        self.assertFalse(held(scene.hook("Stop", stop_hook_active=True)))
        self.assertFalse(held(quiet(scene)))  # kept from before and owed to no one: no act of this turn
        self.assertFalse(held(quiet(scene, "And now?")))

    def test_the_turn_gone_on_in_is_not_held_again_for_the_same_miss(self):
        scene = owing(self)
        reader(scene, "gap")
        out = quiet(scene)
        self.assertTrue(held(out), out)
        self.assertFalse(held(scene.hook("Stop", stop_hook_active=True)))  # the host's mark on the turn gone on in
        self.assertFalse(held(quiet(scene, out["reason"])))  # the band's way on, sent as its own message
        self.assertFalse(held(quiet(scene, "And now?")))  # read now, the row is owed no more


if __name__ == "__main__":
    unittest.main()
