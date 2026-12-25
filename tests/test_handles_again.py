"""An approval tells the handles of the steps still to do: a plan brought back keeps the words of most of its steps, so
their handles were told long before, and the agent may hold them no more."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

from reviewed import FILES, FINDS, HITS, KEEPS, TWO, ends, planned
from scene import by_command, declared, entry, lay, on_item, texts
from test_amend import amending, approved

from frameloop import claims, steps, words

NARROWER = "A word gives each note once."


class HandlesAgainTests(unittest.TestCase):
    def setUp(self):
        self.scene = planned(self)

    def finish(self, step):
        """A turn that makes the step's work and declares it done, and the message after it."""
        self.scene.declare("", step)
        self.scene.write(FILES[step], "notes = []\n")
        self.scene.done(step)
        ends(self.scene)
        self.told()

    def brought(self):
        """The search's task laid out again, its step in the same words with another row, and approved."""
        rows = [
            declared("T2", TWO),
            entry("R21", NARROWER, rests=[on_item("T2")]),
            entry("C2", "The tests of the search pass.", by_command("Run them.", "true"), [on_item("R21")]),
        ]
        reason = {"words": "A note came twice.", "about": TWO}
        self.approve(lay(rows, [(FINDS, ["R21", "C2"])], reason=reason))

    def approve(self, draft):
        code, answer = approved(self.scene, self.scene.propose(draft)["id"])
        self.assertEqual(code, 0, answer)

    def told(self) -> list:
        """The steps whose handles the next message gives, each with its own."""
        said = "\n".join(texts(self.scene.hook("UserPromptSubmit", prompt="Go on."))).splitlines()
        short = {row: handle for (_, _), handle, row in self.handles()}
        found = [row for row in (KEEPS, FINDS) if words.HANDLE_LINE.format(handle=short[row], words=row) in said]
        self.assertEqual(bool(found), words.HANDLES_PIECES in said)
        self.said = said
        return found

    def handles(self):
        tree = claims.load(self.scene.project)
        named = {claims.row_id("", each): each["words"] for each in tree.frames[""]["claims"]}
        return [(key, handle, named[key[1]]) for key, handle in steps.handles(tree).items()]

    def test_a_plan_brought_back_tells_each_step_not_done_though_its_words_stayed(self):
        self.finish(KEEPS)
        self.brought()
        self.assertEqual(self.told(), [FINDS])

    def test_a_step_of_the_same_plan_not_laid_out_again_is_told_too(self):
        self.brought()
        self.assertEqual(self.told(), [KEEPS, FINDS])

    def test_a_message_with_nothing_approved_since_the_last_tells_none(self):
        self.assertEqual(self.told(), [])
        self.brought()
        self.assertEqual([self.told(), self.told()], [[KEEPS, FINDS], []])

    def test_a_done_step_the_plan_changed_is_told_as_it_is_to_be_done_again(self):
        self.finish(KEEPS)
        self.finish(FINDS)
        self.brought()
        self.assertEqual(self.told(), [FINDS])

    def test_with_the_check_off_a_done_step_is_not_told(self):
        self.scene.by_hand("switch", "off")
        self.finish(KEEPS)
        self.brought()
        self.assertEqual(self.told(), [FINDS])

    def test_a_step_under_a_task_the_person_closed_is_not_told(self):
        self.approve(lay([], [], title="Close it", reason={"words": "Not wanted now.", "about": TWO}))
        self.assertEqual(self.told(), [KEEPS])

    def test_a_step_whose_check_was_amended_is_told_by_that_line_alone(self):
        self.finish(FINDS)
        code, answer = approved(self.scene, amending(self.scene, HITS, "true")[1]["id"])
        self.assertEqual(code, 0, answer)
        self.assertEqual(self.told(), [KEEPS])
        self.assertEqual(len([line for line in self.said if FINDS in line and "handle" in line]), 1, self.said)


if __name__ == "__main__":
    unittest.main()
