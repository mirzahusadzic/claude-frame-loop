"""Files changed while no piece was carried, as the person reads them: while a task of the plan stood open, the work
was most likely that task's, so its changes were not linked to a task; with every task settled, it lies outside a
task. Each file keeps the line it was first told by, so a task settled later never words it again, and the session's
own lines keep the precise reason, no piece carried."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import unittest

from scene import shown
from test_judged import done_turn, tasked

from frameloop import hooks, machine, words


def uncarried(scene, path: str = "notes.txt") -> dict:
    """A turn that changes a file with no piece carried, and its end: what the hook answered."""
    scene.hook("UserPromptSubmit", prompt="Note it down.")
    scene.call(lambda: scene.write(path, f"a note for {path}\n"), tool="Write", call=f"w-{path}")
    return scene.hook("Stop", stop_hook_active=False)


def bare(said: str) -> str:
    """A line as the block sets it under its head: without the tool's name, which the head carries."""
    return said.split(words.SEP, 1)[1]


def flags(scene) -> dict:
    return hooks._flags(hooks.see(scene.project))


class WordingTests(unittest.TestCase):
    def test_files_changed_while_a_task_is_open_read_as_not_linked(self):
        scene, _ = tasked(self)  # its task stands open: nothing done yet
        person = shown(uncarried(scene))
        self.assertIn(bare(words.not_linked(1)), person)
        self.assertNotIn(bare(words.outside_plan(1)), person)
        self.assertEqual((flags(scene)["unlinked"], flags(scene)["unplanned"]), (1, 0))

    def test_files_changed_with_every_task_settled_read_as_outside_a_task(self):
        scene, handle = tasked(self)
        self.assertNotIn("decision", done_turn(scene, handle))  # its one task passed: none stands open
        person = shown(uncarried(scene))
        self.assertIn(bare(words.outside_plan(1)), person)
        self.assertNotIn(bare(words.not_linked(1)), person)
        self.assertEqual((flags(scene)["unlinked"], flags(scene)["unplanned"]), (0, 1))

    def test_settling_a_task_later_leaves_the_warnings_words(self):
        scene, handle = tasked(self)
        scene.hook("UserPromptSubmit", prompt="Note it down.")
        scene.write("notes.txt", "a note\n")  # by the person's own hand: a step takes in what the session edited alone
        scene.hook("Stop", stop_hook_active=False)  # told while its task stood open
        done_turn(scene, handle)  # the task settles; the note stays no piece's
        turn = [row for row in machine.logged(scene.where) if row.get("event") == "turn"][-1]
        self.assertIn(bare(words.not_linked(1)), turn["said"])
        self.assertNotIn(bare(words.outside_plan(1)), turn["said"])
        self.assertEqual(turn["outside"]["unlinked"], ["notes.txt"])
        later = shown(uncarried(scene, "more.txt"))  # a file changed now, every task settled, beside it
        self.assertIn(bare(words.not_linked(1)), later)
        self.assertIn(bare(words.outside_plan(1)), later)

    def test_the_agents_own_lines_still_say_no_piece_carried(self):
        scene, _ = tasked(self)
        scene.hook("UserPromptSubmit", prompt="Note it down.")
        out = scene.call(lambda: scene.write("notes.txt", "a note\n"), tool="Write", call="w-own")
        self.assertIn(words.strayed(["notes.txt"]), json.dumps(out, ensure_ascii=False))
        scene.hook("Stop", stop_hook_active=False)
        turn = [row for row in machine.logged(scene.where) if row.get("event") == "turn"][-1]
        self.assertIn(words.UNDECLARED_HOW, turn.get("aside") or [])
        self.assertIn("no piece carried", words.UNDECLARED_HOW)


if __name__ == "__main__":
    unittest.main()
