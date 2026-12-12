"""What the band's look puts back is told as what it was: the person's approvals, their switch, or both, each that
differed from their word, and no more."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import unittest

from scene import Scene
from test_plans import PA, F, approve, command_plan

from frameloop import approval, machine, words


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


if __name__ == "__main__":
    unittest.main()
