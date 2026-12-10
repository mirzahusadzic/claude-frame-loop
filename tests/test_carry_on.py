"""A carry lasts into the session's next turns until its done or the next carry, so a turn the band starts, as an
approval line or a block that goes on, needs no carry again. A done ends it, and work after it is no piece's."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

from test_pieces import approved

from frameloop import words

NO_PIECE = "no piece carried"


class CarryOnTests(unittest.TestCase):
    def test_work_in_the_next_turn_belongs_to_the_piece_last_carried(self):
        scene, handle = approved(self)
        scene.hook("UserPromptSubmit", prompt="Go.")
        scene.shell(f": frame-loop carries {handle}", call="c-1")
        scene.write("list.py", "notes = sorted(notes)\n")
        scene.hook("Stop", stop_hook_active=False)
        scene.hook("UserPromptSubmit", prompt="I approved the plan: 1 task.")  # a turn the band starts
        edit = {"file_path": str(scene.project / "list.py")}
        scene.hook("PreToolUse", tool_name="Edit", tool_use_id="e-1", tool_input=edit)
        scene.write("list.py", "notes = sorted(notes, key=len)\n")
        said = scene.hook("PostToolUse", tool_name="Edit", tool_use_id="e-1", tool_input=edit, tool_response={})
        self.assertNotIn(NO_PIECE, str(said))  # the call is told nothing: its work is the carried piece's
        self.assertNotIn(NO_PIECE, scene.ended())

    def test_a_done_ends_the_carry_for_the_turns_after_it(self):
        scene, handle = approved(self)
        scene.hook("UserPromptSubmit", prompt="Go.")
        scene.shell(f": frame-loop carries {handle}", call="c-1")
        scene.write("list.py", "notes = sorted(notes)\n")
        scene.shell(f": frame-loop done {handle}", call="c-2")
        scene.hook("Stop", stop_hook_active=False)
        told = scene.turn(lambda: scene.write("other.py", "x = 1\n"))
        self.assertIn(words.outside_plan(1), told)


if __name__ == "__main__":
    unittest.main()
