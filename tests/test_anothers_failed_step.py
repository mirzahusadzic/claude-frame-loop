"""A step that did not pass sends back the session that works on it, never another at work beside it: whose it is, its
newest marker says, for as long as that session is open."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

from desk import FIRST, SECOND, Desk
from reviewed import FINDS, KEEPS, ONE, TWO, answers, ends, locked_out, states
from test_other_steps import by_lines

from frameloop import words

THIRD = "third"
KEPT = "def kept(notes):\n    return notes\n"
FOUND = "def found(notes, word):\n    return [note for note in notes if word in note]\n"


class AnothersFailedStepTests(unittest.TestCase):
    def setUp(self):
        self.desk = Desk(self)
        self.scene = self.desk.scene

    def made(self, session, said, path, text):
        """The step's work as the session makes it, and its done; its turn has not ended."""
        self.desk.carry(session, said)
        self.desk.write(session, path, text)
        self.desk.done(session, said)

    def sent_on(self, session) -> str:
        """What the session is sent on to settle as its turn ends; nothing where the turn is let end."""
        out, _ = ends(self.desk.by(session))
        return out.get("reason", "") if out.get("decision") == "block" else ""

    def failed(self):
        """The first session's step made and failed, that session sent back for it."""
        self.made(FIRST, KEEPS, "keep.py", KEPT)
        answers(self.scene, "no", "yes")
        self.assertIn(ONE, self.sent_on(FIRST))

    def test_a_step_that_failed_in_another_open_session_lets_this_ones_turn_end(self):
        self.failed()
        self.made(SECOND, FINDS, "find.py", FOUND)
        self.assertEqual(self.sent_on(SECOND), "")

    def test_a_step_the_other_session_mends_meanwhile_lets_this_ones_turn_end(self):
        self.failed()
        self.desk.prompt(FIRST)
        self.desk.write(FIRST, "keep.py", KEPT.replace("return notes", "return list(notes)"))
        self.made(SECOND, FINDS, "find.py", FOUND)
        self.assertEqual(self.sent_on(SECOND), "")

    def test_once_that_session_ended_its_failed_step_sends_back_the_next_to_work(self):
        self.failed()
        self.desk.by(FIRST).hook("SessionEnd", reason="other")
        self.made(SECOND, FINDS, "find.py", FOUND)
        self.assertIn(ONE, self.sent_on(SECOND))

    def test_a_turn_that_changed_nothing_is_not_sent_back_by_what_another_session_changed_meanwhile(self):
        self.failed()
        self.desk.by(FIRST).hook("SessionEnd", reason="other")
        self.desk.prompt(SECOND)
        self.desk.prompt(THIRD)
        self.desk.carry(THIRD, FINDS)
        self.desk.write(THIRD, "find.py", FOUND)
        self.assertEqual(self.sent_on(SECOND), "")
        self.assertIn(ONE, self.sent_on(THIRD))  # whose own change it was

    def test_a_failed_step_whose_marker_is_no_longer_kept_is_in_nobodys_hands(self):
        self.failed()
        log = self.scene.where / "log.jsonl"
        kept = [line for line in log.read_text().splitlines() if '"event":"done"' not in line.replace(" ", "")]
        kept = [line for line in kept if '"event":"carries"' not in line.replace(" ", "")]
        log.write_text("".join(f"{line}\n" for line in kept))
        self.made(SECOND, FINDS, "find.py", FOUND)
        self.assertIn(ONE, self.sent_on(SECOND))

    def test_a_step_this_turn_itself_opened_again_sends_it_back(self):
        self.made(FIRST, KEEPS, "keep.py", KEPT)
        self.assertEqual(self.sent_on(FIRST), "")
        self.desk.carry(SECOND, FINDS)
        self.desk.write(SECOND, "keep.py", KEPT.replace("return notes", "return []"))
        self.assertIn(ONE, self.sent_on(SECOND))

    def test_a_no_to_the_other_sessions_step_read_as_this_ones_turn_ends_is_not_its_to_mend(self):
        self.made(FIRST, KEEPS, "keep.py", KEPT)
        with locked_out():
            self.sent_on(FIRST)  # no review could be made: owed to the next turn's end, whoever's
        self.made(SECOND, FINDS, "find.py", FOUND)
        answers(self.scene, "no", "yes", "no")
        self.assertEqual(self.sent_on(SECOND), "")
        self.assertEqual(len(self.scene.calls()), 3)  # each step's own, and the failed one's in the other's change

    def test_a_turn_sent_back_for_its_own_step_is_not_told_to_settle_the_others(self):
        self.failed()
        self.made(SECOND, FINDS, "find.py", FOUND)
        answers(self.scene, "no")
        told = self.sent_on(SECOND)
        self.assertIn(TWO, told)
        self.assertNotIn(ONE, told)

    def test_a_step_of_the_other_session_that_this_ones_change_shows_is_told_as_passed(self):
        self.failed()
        self.made(SECOND, FINDS, "find.py", FOUND)
        answers(self.scene, "no", by_lines(("yes", [3]), ("yes", [3]), ("no", [3])))  # keep.py has the lines before
        told = self.sent_on(SECOND)
        self.assertIn(TWO, told)
        # its step passed, and its task waits for the last step of the plan
        self.assertRegex(told, rf"{words.OPEN}\s+1\s+{ONE} · {words.BLOCK_TO_RUN}")
        self.assertEqual(states(self.scene)[KEEPS], "fulfilled")


if __name__ == "__main__":
    unittest.main()
