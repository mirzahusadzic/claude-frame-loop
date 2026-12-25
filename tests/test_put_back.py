"""What the band's look puts back is told as what it was: the person's approvals, their switch, or both, each that
differed from their word, and no more. And a file of the work changed while no step was carried is told until a step
takes it, but one put back as it stood before that change holds no work: it is told no more, counted no more, and never
told as a change of its own."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import unittest

from reviewed import KEEPS, ends, planned, work
from scene import Scene
from test_plans import PA, F, approve, command_plan

from frameloop import approval, hooks, machine, words

NOTES = "A list of notes.\n"  # as `planned` writes it
NAME = "frame-loop · "  # what the block leaves out of a line under its head
TOLD = tuple(line.replace(NAME, "") for line in (words.not_linked(1), words.outside_plan(1)))


def kept(scene) -> dict:
    """What the newest turn's end kept of the files outside the plan."""
    turns = [row for row in machine.logged(scene.where) if row.get("event") == "turn"]
    return turns[-1].get("outside") or {}


class PutBackTests(unittest.TestCase):
    def test_a_put_back_names_the_copy_that_differed_and_no_other(self):
        scene = Scene(self)
        approve(scene, command_plan("Order", PA, "Y1", F))
        _, kept = scene.by_hand("look")
        word = kept["copies"]
        cases = {
            "approvals alone": ({approval.FILE: approval.text_of((), {})}, "frame-loop: approvals · put back"),
            "switch alone": ({machine.SWITCH: "on\n"}, "frame-loop: switch · put back"),
            "both": (
                {approval.FILE: approval.text_of((), {}), machine.SWITCH: "on\n"},
                "frame-loop: approvals and switch · put back",
            ),
        }
        for case, (written, said) in cases.items():
            with self.subTest(case=case):
                for name, text in written.items():  # another hand's write, not the person's
                    (scene.where / name).write_text(text, "utf-8")
                code, answer = scene.by_hand("look", given=json.dumps(word))
                self.assertEqual((code, sorted(answer["restored"])), (0, sorted(written)))
                self.assertEqual(answer["said"], said)
                copies = machine.copies(scene.where)  # each put back as the word says, a switch never set as off
                self.assertEqual(copies[approval.FILE], word[approval.FILE])
                self.assertIn(copies[machine.SWITCH], (word[machine.SWITCH], "off\n"))
        self.assertEqual(words.restored([]), "frame-loop: approvals · put back")


class FileCase(unittest.TestCase):
    """A plan approved with nothing carried yet, and what a turn tells of a file changed for no step."""

    def setUp(self):
        self.scene = planned(self)

    def prompt(self):
        self.scene.hook("UserPromptSubmit", prompt="Go on.")

    def tells(self, shown):
        self.assertTrue(any(line in shown for line in TOLD), shown)

    def tells_nothing(self, shown):
        self.assertFalse([line for line in shown.splitlines() if "linked" in line or "outside" in line], shown)

    def counted(self) -> int:
        flags = hooks._flags(hooks.see(self.scene.project))
        return flags["unlinked"] + flags["unplanned"]

    def changed(self, name="README.md", text="Changed.\n"):
        """A turn that changes a file with no step carried."""
        self.scene.write(name, text)
        self.tells(ends(self.scene)[1])
        self.assertEqual(self.counted(), 1)


class FileTests(FileCase):
    def test_put_back_in_a_later_turn_it_is_told_no_more(self):
        self.changed()
        self.prompt()
        self.scene.write("README.md", NOTES)
        self.assertEqual(self.counted(), 0)  # the band counts none at once
        self.tells_nothing(ends(self.scene)[1])
        self.assertEqual(kept(self.scene), {})
        self.prompt()
        work(self.scene, KEEPS, "a = 1\n")
        self.tells_nothing(ends(self.scene)[1])

    def test_put_back_by_the_person_between_two_turns_it_is_told_no_more(self):
        self.changed()
        self.scene.write("README.md", NOTES)
        self.prompt()
        work(self.scene, KEEPS, "a = 1\n")
        self.tells_nothing(ends(self.scene)[1])
        self.assertEqual(self.counted(), 0)


if __name__ == "__main__":
    unittest.main()
