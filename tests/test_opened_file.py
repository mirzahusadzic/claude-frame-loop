"""A file nobody could read, once somebody makes it readable again, is no change of its own: neither the call that opens
it nor the turn's end tells it as changed for no step. What is written in it after that is told as ever."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import os
import unittest

from desk import FIRST, Desk
from reviewed import FINDS, KEEPS
from scene import by_command, declared, entry, lay, never_finished, on_item

from frameloop import ledger, proposal, words

KEPT = "def add(notes, one):\n    notes.append(one)\n"


@unittest.skipIf(os.name == "nt", "chmod does not refuse a read on Windows; test_host holds its ACL")
class OpenedFileTests(unittest.TestCase):
    def setUp(self):
        self.desk = Desk(self, sessions=(FIRST,), files={"old.py": "old = 1\n"})

    def closed(self, path, text):
        """A file written and closed at once, so nobody read what it holds now."""
        self.desk.scene.write(path, text)
        (self.desk.scene.project / path).chmod(0)

    def opened(self, path, text=None) -> str:
        """A call of the session's that makes the file readable, and writes it where a text is given: what it is told
        in that call's own answer."""
        begun = self.desk.begins(FIRST)
        (self.desk.scene.project / path).chmod(0o644)
        if text is not None:
            self.desk.scene.write(path, text)
        return self.desk.ended(begun)

    def ended(self) -> str:
        said = self.desk.ends(FIRST)
        self.desk.prompt(FIRST)
        return said

    def step_closed(self):
        """The step done with its file closed as the session wrote it, which nobody could review so."""
        self.desk.carry(FIRST, KEEPS)
        begun = self.desk.begins(FIRST)
        self.closed("keep.py", KEPT)
        self.desk.ended(begun)
        self.desk.done(FIRST, KEEPS)
        self.assertIn("unreadable", self.ended())

    def test_a_steps_file_opened_by_the_agent_opens_the_step_and_is_not_told_as_unlinked(self):
        self.step_closed()
        self.assertEqual(self.opened("keep.py"), "")
        said = self.ended()
        self.assertIn(f"open again {KEEPS}", said)
        self.assertNotIn("linked", said)

    def test_a_steps_file_opened_by_the_person_between_turns_is_not_told_as_unlinked(self):
        self.step_closed()
        self.desk.ends(FIRST)
        (self.desk.scene.project / "keep.py").chmod(0o644)
        self.desk.prompt(FIRST)
        said = self.ended()
        self.assertIn(f"open again {KEEPS}", said)
        self.assertNotIn("linked", said)

    def test_a_file_edited_in_a_call_after_the_one_that_opened_it_is_told(self):
        self.step_closed()
        self.opened("keep.py")
        said = self.desk.write(FIRST, "keep.py", KEPT + "more = 1\n")
        self.assertIn(words.strayed(["keep.py"]), said)
        self.assertIn("1 file’s changes weren’t linked", self.ended())

    def test_a_file_no_step_wrote_is_told_as_it_was_written_and_not_as_it_is_opened(self):
        self.closed("old.py", "old = 2\n")
        self.desk.prompt(FIRST)
        self.assertIn("1 file’s changes weren’t linked", self.ended())
        self.approved()
        self.assertNotIn("linked", self.ended())  # settled by the plan approved after it
        self.assertEqual(self.opened("old.py"), "")
        self.assertNotIn("linked", self.ended())
        self.assertIn("old.py", self.desk.write(FIRST, "old.py", "old = 3\n"))
        self.assertIn("1 file’s changes weren’t linked", self.ended())

    def carried(self, step) -> str:
        """What the session's marker is answered."""
        out = self.desk.by(FIRST).declare("", step)
        return out["hookSpecificOutput"]["additionalContext"]

    def test_the_step_named_next_takes_in_a_file_only_opened_where_no_step_wrote_it(self):
        never_finished(self)
        self.step_closed()
        self.opened("keep.py")
        self.assertNotIn("keep.py", self.carried(FINDS))
        self.desk.write(FIRST, "find.py", "def find(notes, word):\n    return [n for n in notes if word in n]\n")
        self.desk.done(FIRST, FINDS)
        self.closed("old.py", "old = 2\n")
        self.ended()
        self.opened("old.py")
        self.assertIn("old.py", self.carried(KEEPS))

    def approved(self):
        """A plan of one more task, approved in the session's picker, and its next prompt."""
        scene = self.desk.by(FIRST)
        items = [declared("P1", "Notes can be printed."), entry("P2", "A page prints.", by_command("Run it.", "true"))]
        items[1]["rests"] = [on_item("P1")]
        plan = ledger.proposal_of(lay(items, [("A page of notes goes to the printer.", ["P2"])]))
        ident, path = proposal.keep(scene.where, plan)
        scene.ticked(ident, range(len(plan["items"])), proposal.shown(path.read_bytes()))
        self.desk.prompt(FIRST)


if __name__ == "__main__":
    unittest.main()
