"""The machine folder's less travelled roads: the records an older watch left, a copied machine folder, the project a
session names, and a record that moves before the session note records it."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import unittest
from pathlib import Path
from unittest import mock

from scene import Scene

from frameloop import machine, watch


class AdoptionTests(unittest.TestCase):
    def test_a_legacy_watch_that_cannot_be_read_adopts_nothing(self):
        """The helper is called directly: its fallback is the form of an older watch that cannot be read."""
        scene = Scene(self)
        for failure in (OSError("gone"), ValueError("bad")):
            with self.subTest(failure=type(failure).__name__), mock.patch.object(watch, "_read", side_effect=failure):
                self.assertEqual(machine._adoptable(scene.where), {})

    def test_a_folder_shape_is_copied_only_when_every_file_moved_to_another_entry(self):
        """The helper is called directly: it classifies the shape of a machine folder copied whole."""
        scene = Scene(self)
        original = scene.where / "kept-record"
        machine.write_whole(original, "same\n")
        state = machine._digest(original)

        self.assertFalse(machine._copied(scene.where, {}))  # no machine file to copy
        self.assertFalse(machine._copied(scene.where, {original.name: "short"}))  # no shape to compare
        self.assertFalse(machine._copied(scene.where, {original.name: state}))  # still at the same entry

        copied = scene.where / "copied-record"
        machine.write_whole(copied, "same\n")
        self.assertTrue(machine._copied(scene.where, {copied.name: state}))


class VouchedRecordTests(unittest.TestCase):
    def test_a_vouched_last_results_record_that_is_no_object_holds_nothing(self):
        scene = Scene(self)
        watch.look(scene.where, scene.project, "SessionStart", scene.session)
        path = scene.where / machine.LAST
        watch.kept(scene.where, (machine.LAST,), lambda: machine.write_whole(path, "[]\n"))
        self.assertTrue(watch.own(scene.where, machine.LAST, path.read_bytes(), strict=True))
        self.assertEqual(machine.lasts(scene.where), {})


class SessionFileTests(unittest.TestCase):
    def test_the_project_is_not_taken_from_a_session_folder_that_cannot_be_listed(self):
        """The helper is called directly: its fallback is the form of a session folder that cannot be listed."""
        scene = Scene(self)
        sessions = machine.home().joinpath(*machine.MACHINE, machine.SESSIONS)
        machine.folders(sessions)
        with mock.patch.object(Path, "glob", side_effect=OSError("gone")):
            self.assertIsNone(machine._project_at(scene.where))

    def test_a_session_file_that_cannot_be_read_names_no_project(self):
        """The helper is called directly: its fallback is the form of a session file that cannot be read."""
        scene = Scene(self)
        machine.write_whole(machine._session_file(scene.session), "{")
        self.assertIsNone(machine._project_at(scene.where))

    def test_a_session_file_that_is_no_object_names_no_project(self):
        """The helper is called directly: its fallback is the form of a session file that is no object."""
        scene = Scene(self)
        machine.write_whole(machine._session_file(scene.session), "[]\n")
        self.assertIsNone(machine._project_at(scene.where))

        machined = "made-up-session-that-is-no-object"
        machine.write_whole(machine._session_file(machined), "[]\n")
        self.assertEqual(machine.session_projects(machined), [])
        self.assertIsNone(machine.session_started(machined))

    def test_a_project_path_that_cannot_be_resolved_is_passed_over(self):
        """The helper is called directly: its fallback is the form of a project path that cannot be resolved."""
        scene = Scene(self)
        resolved = Path.resolve

        def refuse(path, *rest, **named):
            if path in (Path.cwd(), scene.project):
                raise ValueError("bad")
            return resolved(path, *rest, **named)

        with (
            mock.patch.object(machine, "folder", return_value=scene.where),
            mock.patch.object(Path, "resolve", refuse),
            mock.patch.object(Path, "glob", return_value=[]),
        ):
            self.assertIsNone(machine._project_at(scene.where))


class SessionNoteTests(unittest.TestCase):
    def legacy(self):
        """A scene whose session file already stands, with an older watch that names it and one record whose bytes it
        did not keep."""
        scene = Scene(self)
        machine.write_whole(scene.where / machine.LAST, "{}\n")
        watch.look(scene.where, scene.project, "SessionStart", scene.session)
        machine.note_session(scene.session, scene.project, started=True)
        path = scene.where / watch.WATCH
        held = json.loads(path.read_text("utf-8"))
        held[watch.CONTENT] = {"accounts/made-up.json": "0" * 64}
        machine.write_whole(path, json.dumps(held, sort_keys=True) + "\n")
        return scene

    def test_an_adopted_record_that_moves_before_the_write_is_not_recorded_as_the_hooks_own(self):
        scene = self.legacy()
        original = watch.kept
        calls = []

        def move_first(where, names, write=None, rows=(), optional=False):
            calls.append(tuple(names))
            if len(calls) == 1:
                machine.write_whole(where / machine.LAST, '{"moved": true}\n')
            return original(where, names, write=write, rows=rows, optional=optional)

        with mock.patch.object(watch, "kept", side_effect=move_first):
            machine.note_session(scene.session, scene.project, started=True)

        self.assertEqual(len(calls), 2)
        self.assertIn(machine.LAST, calls[0])
        self.assertEqual(calls[1], (machine._session_key(scene.session),))
        self.assertEqual(machine.session_projects(scene.session), [scene.project])
        raw = (scene.where / machine.LAST).read_bytes()
        self.assertFalse(watch.own(scene.where, machine.LAST, raw, strict=True))


if __name__ == "__main__":
    unittest.main()
