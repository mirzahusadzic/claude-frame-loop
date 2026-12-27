"""A turn with no prompt kept beside other sessions' turns: sent on after its end, begun before another's end or with a
call still out then, asked in mid-work, or doing nothing at all."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

from desk import FIRST, PASSED, SECOND, Desk
from reviewed import FINDS, KEEPS, answers
from test_turn_without_prompt import row

from frameloop import piece, work

THIRD = "s1-third"  # a session whose prompts are never kept
KEPT = "def kept(notes):\n    return notes\n"
FOUND = "def found(notes, word):\n    return [note for note in notes if word in note]\n"
UNREAD = "unread"
UNLINKED = "linked to a task"  # what a file no step was carried for is told by


class BesideOthersTests(unittest.TestCase):
    def setUp(self):
        self.desk = Desk(self)
        self.scene = self.desk.scene

    def finished(self):
        """The first session's step made, reviewed and passed, and its turn ended."""
        self.desk.made(FIRST, KEEPS, "keep.py", KEPT)
        self.desk.ends(FIRST)
        self.assertEqual(self.desk.stand()[0], PASSED)

    def last(self):
        """The newest snapshot, a turn's end."""
        return work.chain(self.scene.project, self.scene.where).snaps[-1]

    def test_one_that_did_nothing_leaves_a_finished_step_finished(self):
        self.finished()
        self.assertEqual(self.desk.ends(THIRD), "")
        self.assertEqual(self.desk.stand(), (PASSED, UNREAD))

    def test_one_sent_on_after_its_end_leaves_what_was_finished_meanwhile(self):
        answers(self.scene, "no", "yes")
        self.desk.made(SECOND, FINDS, "find.py", "def found(notes, word):\n    return []\n")
        self.desk.ends(SECOND)
        self.finished()
        self.desk.made(SECOND, FINDS, "find.py", FOUND)
        self.desk.ends(SECOND)
        self.assertEqual(self.desk.stand(), (PASSED, PASSED))

    def test_one_a_finished_turn_ended_inside_keeps_both_steps(self):
        self.desk.carry(THIRD, FINDS)
        self.desk.write(THIRD, "find.py", FOUND)
        self.finished()
        self.desk.done(THIRD, FINDS)
        self.desk.ends(THIRD)
        self.assertEqual(self.desk.stand(), (PASSED, PASSED))
        self.assertEqual(self.desk.sent("kept", "found")[1:], [["found"]])

    def test_one_with_a_prompt_in_mid_work_is_read_from_its_beginning(self):
        self.desk.carry(THIRD, FINDS)
        self.desk.write(THIRD, "find.py", FOUND)
        self.finished()
        self.desk.prompt(THIRD)
        self.desk.done(THIRD, FINDS)
        self.desk.ends(THIRD)
        self.assertEqual(self.desk.stand(), (PASSED, PASSED))
        self.assertEqual(self.desk.sent("kept", "found")[1:], [["found"]])

    def test_edits_it_made_before_it_named_its_step_are_the_steps(self):
        self.finished()
        self.assertIn("find.py", self.desk.write(THIRD, "find.py", FOUND))
        self.assertIn("more.py", self.desk.write(THIRD, "more.py", "MORE = 1\n"))
        self.desk.carry(THIRD, FINDS)
        self.desk.done(THIRD, FINDS)
        self.assertNotIn(UNLINKED, self.desk.ends(THIRD))
        self.assertEqual(self.desk.stand(), (PASSED, PASSED))

    def test_a_line_of_the_finished_step_it_changed_itself_opens_that_step(self):
        self.finished()
        self.desk.carry(THIRD, FINDS)  # and not done yet, or the first would be reviewed as it stands now
        self.desk.write(THIRD, "keep.py", KEPT.replace("return notes", "return []"))
        self.desk.ends(THIRD)
        self.assertEqual(self.desk.stand()[0], "opened")

    def test_a_file_changed_by_hand_before_it_is_told_once_by_whoever_is_at_work(self):
        self.finished()
        self.scene.write("aside.py", "HAND = 1\n")
        self.desk.prompt(FIRST)
        self.assertEqual(self.desk.ends(THIRD), "")
        self.assertIn(UNLINKED, self.desk.ends(SECOND))  # at work as it was changed
        self.desk.ends(FIRST)
        self.scene.write("later.py", "HAND = 2\n")
        self.desk.prompt(FIRST)
        self.assertIn(UNLINKED, self.desk.ends(THIRD))
        self.assertEqual(self.desk.stand(), (PASSED, UNREAD))

    def test_a_call_out_as_another_turn_ended_is_its_own(self):
        self.desk.ends(THIRD)  # with no row, the watch alone knows it
        begun = self.desk.begins(THIRD, "find.py")
        self.scene.write("find.py", FOUND)
        self.finished()
        self.desk.ended(begun)
        self.desk.carry(THIRD, FINDS)
        self.desk.done(THIRD, FINDS)
        self.desk.ends(THIRD)
        self.assertEqual(self.desk.stand(), (PASSED, PASSED))

    def test_what_it_did_under_a_carry_an_earlier_turn_left_is_that_steps(self):
        self.desk.carry(THIRD, FINDS)
        self.desk.ends(THIRD)
        for session in (FIRST, SECOND):
            self.desk.ends(session)
        self.desk.write(THIRD, "find.py", FOUND)
        self.desk.prompt(FIRST)
        self.finished()
        self.desk.done(THIRD, FINDS)
        self.assertNotIn(UNLINKED, self.desk.ends(THIRD))
        self.assertEqual(self.desk.stand(), (PASSED, PASSED))

    def test_what_another_at_work_changed_before_its_first_call_is_never_its_own(self):
        for standing in (True, False):  # the step it works on, carried since its turn before, or named now
            with self.subTest(standing=standing):
                desk = Desk(self, (SECOND,))
                desk.carry(SECOND, FINDS if standing else KEEPS)
                if not standing:
                    desk.done(SECOND, KEEPS)
                desk.ends(SECOND)  # and it is sent on
                desk.prompt(FIRST)
                desk.carry(FIRST, KEEPS)
                desk.write(FIRST, "keep.py", KEPT)
                if not standing:
                    desk.carry(SECOND, FINDS)
                desk.write(SECOND, "find.py", FOUND)
                desk.done(SECOND, FINDS)
                self.assertNotIn(UNLINKED, desk.ends(SECOND))
                desk.done(FIRST, KEEPS)
                self.assertNotIn(UNLINKED, desk.ends(FIRST))
                self.assertEqual(desk.sent("kept", "found")[-2:], [["found"], ["kept"]])
                self.assertEqual(desk.stand(), (PASSED, PASSED))

    def test_one_that_did_nothing_tells_nothing_of_what_another_at_work_changed(self):
        self.finished()
        self.desk.prompt(FIRST)
        self.desk.carry(FIRST, FINDS)
        self.desk.write(FIRST, "find.py", FOUND)
        self.assertEqual(self.desk.ends(THIRD), "")
        self.desk.done(FIRST, FINDS)
        self.desk.ends(FIRST)
        self.assertEqual(self.desk.stand(), (PASSED, PASSED))

    def test_edits_of_one_with_no_step_are_told_and_the_step_named_in_the_next_turn_takes_them(self):
        for asked in (True, False):  # the next turn's own prompt, kept or not
            with self.subTest(asked=asked):
                desk = Desk(self, ())
                desk.write(THIRD, "find.py", FOUND)
                self.assertIn(UNLINKED, desk.ends(THIRD))  # the first turn's end of the project
                if asked:
                    desk.prompt(THIRD)
                desk.carry(THIRD, FINDS)
                desk.done(THIRD, FINDS)
                desk.ends(THIRD)
                self.assertEqual(desk.stand()[1], PASSED)
                self.assertEqual(desk.sent("found"), [["found"]])

    def test_its_snapshot_keeps_where_it_began(self):
        self.finished()
        began = self.last().commit
        self.desk.made(THIRD, FINDS, "find.py", FOUND)
        self.desk.ends(THIRD)
        self.assertEqual(self.last().began, began)


class FoundAtTests(unittest.TestCase):
    """The work as the first call of a turn with no prompt found it, by the log's rows, each tree by a name."""

    def found(self, *rows):
        return piece._found_at(list(rows), "me", -1, "now")

    def test_as_it_is_now_where_the_turn_made_no_call(self):
        self.assertEqual(self.found(row("ended", "other", 1)), (0, "now"))

    def test_as_the_call_left_it_less_its_own_change(self):
        others = row("prompt", "other", 1)
        self.assertEqual(self.found(others, row("stray", "me", 3, begun=2, before="was")), (0, "was"))
        self.assertEqual(self.found(others, {**row("stray", "me", 3, begun=2), "from": "was"}), (0, "was"))
        self.assertEqual(self.found(others, row("marker", "me", 3)), (0, "t"))

    def test_as_the_last_row_before_it_has_the_work_where_others_ended_calls_as_it_ran(self):
        early, late = {**row("prompt", "other", 1), "tree": "early"}, row("stray", "other", 5, begun=4)
        self.assertEqual(self.found(early, late, row("stray", "me", 6, begun=3, before="was")), (0, "early"))
        self.assertEqual(self.found(late, row("stray", "me", 6, begun=3, before="was")), (-1, "t"))


if __name__ == "__main__":
    unittest.main()
