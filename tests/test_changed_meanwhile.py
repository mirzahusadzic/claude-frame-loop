"""An OK refused because a plan in the frame changed as it was written says that as its reason, and names a folder
linked or not writable only where the writing itself failed."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import io
import json
import unittest
from unittest import mock

from scene import Scene, entry, lay

from frameloop import __main__ as command
from frameloop import claims, hooks, machine, proposal, words

FIRST, SECOND = "Notes are kept in order.", "Notes can be exported."


class ChangedMeanwhileTests(unittest.TestCase):
    def setUp(self):
        """A plan approved, and a second one the person is about to approve."""
        self.scene = Scene(self)
        first = self.offered(FIRST)
        self.assertEqual(self.scene.by_hand("approve", first[0], "--ticked", "0", "--shown", first[1])[0], 0)
        self.offer = self.offered(SECOND)
        self.path = self.scene.project / claims.file_of("")

    def offered(self, said) -> tuple:
        ident = self.scene.propose(lay([entry("Y1", f"{said[:-1]} at once.")], [(said, ["Y1"])]))["id"]
        return ident, self.scene.by_hand("show", ident)[1]["shown"]

    def pressed(self) -> str:
        """The OK's answer, refused, with the frame as another hand left it."""
        out = io.StringIO()
        with (
            mock.patch.object(command, "_project", return_value=(self.scene.project, None)),
            mock.patch.object(command, "_out", return_value=None),
            mock.patch.object(command.sys, "stdout", out),
        ):
            self.assertEqual(command.approve(self.offer[0], [0], self.offer[1]), 1)
        self.assertNotIn(SECOND, self.path.read_text("utf-8"))
        return json.loads(out.getvalue())["said"]

    def changed(self, n: int) -> None:
        """Another hand's change to the plan approved."""
        frame = json.loads(self.path.read_text("utf-8"))
        frame["claims"][0]["of"] = f"Changed {n} times."
        self.path.write_text(json.dumps(frame, ensure_ascii=False, indent=1) + "\n", "utf-8")

    def test_a_frame_changed_each_time_it_was_read_is_the_reason(self):
        framed, times = proposal._framed, []

        def meanwhile(*given):
            times.append(None)
            self.changed(len(times))
            return framed(*given)

        with mock.patch.object(proposal, "_framed", meanwhile):
            self.assertEqual(self.pressed(), words.FRAME_MOVED)
        self.assertEqual(len(times), proposal.AGAIN)

    def test_a_finished_plan_changed_before_it_was_moved_is_the_reason(self):
        def finished(seen):
            self.changed(1)
            return claims.plans(seen.tree.frames[""])

        with mock.patch.object(hooks, "finished", finished):
            self.assertEqual(self.pressed(), words.FRAME_MOVED)

    def test_a_folder_linked_or_not_writable_is_named_where_the_writing_failed(self):
        with mock.patch.object(machine, "write_whole", side_effect=OSError("not writable")):
            self.assertEqual(self.pressed(), words.UNWRITTEN)
        self.assertNotIn(words.APPROVE_WHY["unwritten"], words.FRAME_MOVED)


if __name__ == "__main__":
    unittest.main()
