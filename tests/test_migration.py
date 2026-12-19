"""Opening 0.3.0 in a folder an earlier build wrote: no dead end. For each earlier form, a walk from the session's start
to an approved plan and one turn's end, with no step by hand between. A frame of a release before 0.3 is kept beside
the new one at the first approval and told; a frame file left out for any other fault is refused as before, and moved
nowhere."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import unittest
from pathlib import Path
from unittest import mock

from scene import Scene, shown
from test_pieces import ROOT, P, one, piece

from frameloop import claims, host, machine, reading, words


def row_id(scene, said, place=""):
    frame = claims.load(scene.project).frames[place]
    row = next(each for each in frame["claims"] if each["words"] == said)
    return claims.row_id(place, row)


def handle_for(scene, said, place=""):
    return reading.handles(claims.load(scene.project))[(place, row_id(scene, said, place))]


def plan_of(scene, said, place=""):
    frame = claims.load(scene.project).frames[place]
    row = next(each for each in frame["claims"] if each["words"] == said)
    return claims.plan_of(row)


OLDER = Path(__file__).resolve().parent / "older"


def laid(scene, form):
    """A project as the build named `form` left it, from tests/older."""
    for path in sorted((OLDER / form).rglob("*")):
        if path.is_file():
            scene.write(path.relative_to(OLDER / form).as_posix(), path.read_text("utf-8"))


def walk(scene, draft=None, carried=P):
    """The session starts, a plan is proposed and approved whole, and one turn works on its piece and ends: what
    the approval answered, and what the person read at the turn's end."""
    scene.hook("SessionStart")
    said = scene.propose(piece() if draft is None else draft)
    assert said["id"] is not None, said
    code, answer = scene.approving(said["id"], "--ticked", "0")
    assert code == 0, answer
    handle = handle_for(scene, carried)
    scene.hook("UserPromptSubmit", prompt="Build it.")
    scene.shell(f": frame-loop carries {handle}", call="walk-0")
    scene.write("list.py", "notes = sorted(notes)\n")
    scene.shell(f": frame-loop done {handle}", call="walk-1")
    return answer, shown(scene.hook("Stop", stop_hook_active=False))


class MigrationTests(unittest.TestCase):
    def ends(self, scene, answer, person):
        """The plan approved and written, and a turn's end that shows the person their block."""
        self.assertEqual(answer["written"], [str(scene.project / ROOT)])
        self.assertTrue(person.startswith(words.BLOCK_NAME), person)
        self.assertEqual([each["words"] for each in claims.load(scene.project).frames[""]["claims"]], [P])

    def test_a_folder_of_0_2_1_walks_to_an_approved_plan_and_its_folder_is_never_read(self):
        scene = Scene(self)
        laid(scene, "frame-loop-0.2.1")
        before = (scene.project / ".frame-loop" / "frame0.json").read_bytes()
        self.ends(scene, *walk(scene))
        self.assertEqual((scene.project / ".frame-loop" / "frame0.json").read_bytes(), before)  # left as it was

    def test_a_frame_of_the_pre_release_is_kept_beside_the_plan_at_the_first_approval_and_told(self):
        scene = Scene(self)
        laid(scene, "main")
        before = (scene.project / ROOT).read_bytes()
        answer, person = walk(scene)
        self.ends(scene, answer, person)
        kept = scene.project / ".frame" / claims.EARLIER_ASIDE
        self.assertEqual(kept.read_bytes(), before)  # nothing of it lost
        line = "frame-loop: .frame/frame.json · from a release before 0.3 · kept as .frame/frame-before-0.3.json"
        self.assertEqual(answer["said"].splitlines()[-1], line)  # told in one plain line, where it went

    def test_a_kept_name_already_taken_is_never_written_over(self):
        scene = Scene(self)
        laid(scene, "main")
        before = (scene.project / ROOT).read_bytes()
        scene.write(f".frame/{claims.EARLIER_ASIDE}", "the person's own\n")
        answer, person = walk(scene)
        self.ends(scene, answer, person)
        self.assertEqual((scene.project / ".frame" / claims.EARLIER_ASIDE).read_text("utf-8"), "the person's own\n")
        self.assertEqual((scene.project / ".frame" / "frame-before-0.3-2.json").read_bytes(), before)
        self.assertIn(".frame/frame-before-0.3-2.json", answer["said"])

    def test_kept_aside_on_windows_by_a_rename_and_never_where_every_name_is_taken(self):
        scene = Scene(self)
        scene.write(ROOT, "old\n")
        frame = scene.project / ROOT
        with mock.patch.object(host, "WINDOWS", True):  # Windows moves the file to its kept name
            kept = machine.keep_aside(frame, claims.EARLIER_ASIDE, scene.project)
        self.assertEqual((kept.name, kept.read_text("utf-8"), frame.exists()), (claims.EARLIER_ASIDE, "old\n", False))
        scene.write(ROOT, "older\n")
        with mock.patch.object(host, "new_file", side_effect=FileExistsError):  # every name already there
            with self.assertRaises(FileExistsError):
                machine.keep_aside(frame, claims.EARLIER_ASIDE, scene.project)
        self.assertEqual(frame.read_text("utf-8"), "older\n")  # nothing moved, nothing written over

    def test_a_frame_of_the_1_december_build_walks_to_an_approved_plan(self):
        scene = Scene(self)
        laid(scene, "build-2026-12-01")
        fresh = "Counts are kept for a year."
        draft = one(fresh, check={"words": "The year tests pass.", "command": "python3 -m unittest test_list"})
        answer, person = walk(scene, draft, fresh)
        self.assertEqual(answer["written"], [str(scene.project / ROOT)])
        self.assertTrue(person.startswith(words.BLOCK_NAME), person)
        self.assertEqual(
            [each["words"] for each in claims.load(scene.project).frames[""]["claims"]],
            [P, fresh],
        )  # the earlier rows stand, and the new plan joins them beside
        held = json.loads((scene.project / ROOT).read_text("utf-8"))
        self.assertNotIn("split", held)  # mended by the approval that wrote it
        self.assertNotIn("open", held)
        self.assertEqual(claims.load(scene.project).faults, {})

    def test_the_machines_old_approvals_and_switch_walk_to_an_approved_plan(self):
        scene = Scene(self)
        where = machine.folder(scene.project)
        where.mkdir(parents=True, exist_ok=True)
        (where / "approved.json").write_text(json.dumps({"version": 1, "ticked": ["a"], "sets": {"": {}}}), "utf-8")
        (where / machine.SWITCH).write_text("on\n", "utf-8")
        self.ends(scene, *walk(scene))

    def test_a_frame_file_that_is_not_json_is_still_refused_and_moved_nowhere(self):
        scene = Scene(self)
        said = scene.propose(piece())  # kept while no frame stands
        scene.write(ROOT, "{")
        scene.hook("SessionStart")
        self.assertIsNone(scene.propose(piece())["id"])  # refused before the picker while the file is left out
        code, answer = scene.approving(said["id"], "--ticked", "0")
        self.assertEqual(code, 1)  # a fault in the present: it wants the person's eye
        self.assertIn("not JSON", answer["said"])  # the fault named, in its present
        self.assertEqual((scene.project / ROOT).read_text("utf-8"), "{")
        self.assertFalse((scene.project / ".frame" / claims.EARLIER_ASIDE).exists())


if __name__ == "__main__":
    unittest.main()
