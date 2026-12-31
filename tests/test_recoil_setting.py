"""CLAUDE_RECOIL keeps the history for Crossings: exactly memory or ask adds a row for each row a review answers
now, as Crossings recalls by the same rule; unset, empty or any other value adds none and leaves the rows kept before.
The check's own recoil never reads it: with recoil off, a failed task still goes back with the reviewer's sentence."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import os
import unittest
from unittest import mock

from scene import shown
from test_history import added
from test_judged import TASK, WHY, S, done_turn, missing, tasked

from frameloop import history

SETTING = "CLAUDE_RECOIL"  # the name Crossings reads by the same rule: the contract, so spelled out here


def recoil(value):
    """The environment with CLAUDE_RECOIL set to `value`, or unset where None."""
    env = {name: said for name, said in os.environ.items() if name != SETTING}
    if value is not None:
        env[SETTING] = value
    return mock.patch.dict(os.environ, env, clear=True)


def kept(scene):
    """The rows the history holds; None where no history was written."""
    path = scene.where / history.NAME
    return json.loads(path.read_text("utf-8"))["rows"] if path.is_file() else None


def read_under(test, value):
    """TASK's piece done under the setting `value`, every row answered yes: the scene."""
    scene, handle = tasked(test)
    with recoil(value):
        done_turn(scene, handle)
    return scene


class RecoilSettingTests(unittest.TestCase):
    def test_memory_keeps_a_row_for_each_row_answered_now(self):
        scene = read_under(self, "memory")
        rows = kept(scene)
        self.assertEqual([row["observed"] for row in rows], ["rests", "rests", "rests"])  # its task's own among them

    def test_ask_keeps_rows_as_memory_does(self):
        rows = kept(read_under(self, "ask"))
        self.assertTrue(rows, rows)

    def test_a_review_with_recoil_unset_or_off_keeps_no_row(self):
        for value in (None, "", "off", "Memory", " memory", "memory\n"):  # values matched exactly
            with self.subTest(value=value):
                scene = read_under(self, value)
                self.assertEqual(scene.standing("", TASK).tension, "fulfilled")  # judged as ever
                self.assertIsNone(kept(scene))

    def test_rows_kept_before_stay_while_recoil_is_off(self):
        scene = read_under(self, "memory")
        before = (scene.where / history.NAME).read_bytes()
        with recoil("off"):
            added(scene, 99)
        self.assertEqual((scene.where / history.NAME).read_bytes(), before)
        with recoil("memory"):
            added(scene, 99)
        self.assertEqual(len(kept(scene)), len(json.loads(before)["rows"]) + 1)  # kept again once it is on

    def test_recoil_off_still_sends_a_failed_task_back_with_the_reviewers_sentence(self):
        scene, handle = tasked(self)
        missing(scene, S)
        with recoil("off"):
            out = done_turn(scene, handle)
        self.assertEqual(out.get("decision"), "block", out)
        self.assertIn(TASK, shown(out))
        self.assertIn(f"«{WHY}»", shown(out))
        self.assertIsNone(kept(scene))

    def test_the_pinned_home_clears_the_recoil_setting(self):
        self.assertNotIn(SETTING, os.environ)
        self.assertEqual(history.RECOIL_SETTING, SETTING)


if __name__ == "__main__":
    unittest.main()
