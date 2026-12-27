"""A hook that breaks leaves a note in the log of where it broke, by the tool's own code and with no value of the
project's; and a turn's end that broke before its work was recorded leaves its steps due at the next one."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import errno
import json
import re
import tempfile
import unittest
from unittest import mock

from reviewed import KEEPS, ends, planned, states, work

from frameloop import claims, hooks, machine, watch, words
from frameloop import work as work_

SAID = "a word of the project's own"


def no_room_for_the_record():
    """git refused by the system as a snapshot is committed, as where its record was more than one argument holds."""
    real = work_.subprocess.Popen

    def start(command, *args, **more):
        if "commit-tree" in command:
            raise OSError(errno.E2BIG, SAID, f"/{SAID}")
        return real(command, *args, **more)

    return mock.patch.object(work_.subprocess, "Popen", side_effect=start)


def notes(scene) -> list:
    return [row for row in machine.logged(scene.where) if row.get("event") == "broke"]


class BrokeTests(unittest.TestCase):
    def test_a_turns_end_that_breaks_notes_where_and_its_step_is_read_at_the_next(self):
        scene = planned(self)
        work(scene, KEEPS, "def keep(notes):\n    return notes\n")
        with no_room_for_the_record():
            told = ends(scene)[1]
        self.assertEqual(told, words.broke(work_.GitMissing()))
        (note,) = notes(scene)
        self.assertEqual((note["hook"], note["session"]), ("Stop", scene.session))
        self.assertEqual(note["error"], ["GitMissing", "OSError E2BIG"])
        self.assertTrue(all(re.fullmatch(r"\w+\.py:\d+ \S+", step) for step in note["where"]), note)
        self.assertEqual([step.split(" ")[1] for step in note["where"]][-1], "_spawn")
        self.assertIn("_mark", [step.split(" ")[1] for step in note["where"]])
        self.assertNotIn(SAID, json.dumps(note))
        self.assertIn(claims.digest("row", note), watch.recorded(scene.where))  # the hook's own, told as no other's

        ends(scene)
        self.assertEqual(states(scene)[KEEPS], "fulfilled")

    def test_a_note_keeps_the_last_steps_alone_and_one_that_cannot_be_kept_breaks_nothing(self):
        scene, failing = planned(self), mock.patch.object(hooks, "told", side_effect=ValueError(SAID))
        for most in (hooks.BROKE_STEPS, 2):
            with failing, mock.patch.object(hooks, "BROKE_STEPS", most):
                self.assertEqual(scene.hook("SessionStart")["systemMessage"], words.broke(ValueError()))
        whole, cut = notes(scene)
        self.assertEqual([step.split(" ")[1] for step in whole["where"]], ["respond", "answer", "start"])
        self.assertEqual(cut["where"], whole["where"][-2:])
        kept = watch.kept

        def but_the_note(where, names, *args, rows=(), **more):
            if any(row.get("event") == "broke" for row in rows):
                raise OSError(SAID)
            return kept(where, names, *args, rows=rows, **more)

        with failing, mock.patch.object(watch, "kept", side_effect=but_the_note):
            self.assertEqual(scene.hook("SessionStart")["systemMessage"], words.broke(ValueError()))
        self.assertEqual(len(notes(scene)), 2)

    def test_a_hook_that_breaks_in_no_project_notes_nothing_and_still_answers(self):
        self.assertIn("failed (", json.loads(hooks.respond("{"))["systemMessage"])
        with tempfile.TemporaryDirectory() as outside, mock.patch.object(hooks, "answer", side_effect=ValueError(SAID)):
            told = hooks.respond(json.dumps({"hook_event_name": "Stop", "cwd": outside, "session_id": "made-up"}))
        self.assertEqual(json.loads(told), {"systemMessage": words.broke(ValueError())})


if __name__ == "__main__":
    unittest.main()
