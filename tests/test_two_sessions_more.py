"""Two sessions at work in one project at once, where whose a change is takes more to tell: one file both edit, a
command that runs past the other's turn, a file still being written as a turn ends, and a session that closed."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

from desk import FIRST, PASSED, SECOND, Desk
from reviewed import FINDS, KEEPS, asked
from scene import declared, entry, lay, on_item

from frameloop import beside, ledger, proposal

LINES = [f"line {n}\n" for n in range(1, 31)]


def text(first="", last=""):
    """One file both work on: each writes at its own end of it."""
    return "".join([first, *LINES, last])


class OneFileTests(unittest.TestCase):
    def test_a_file_both_edit_goes_line_by_line_to_the_step_whose_call_wrote_each(self):
        desk = Desk(self, sessions=())
        desk.scene.write("both.py", text())
        for session in (SECOND, FIRST):
            desk.prompt(session)
        desk.carry(FIRST, KEEPS)
        desk.carry(SECOND, FINDS)
        desk.write(FIRST, "both.py", text("kept = 1\n"))
        desk.write(SECOND, "both.py", text("kept = 1\n", "found = 1\n"))
        desk.write(FIRST, "both.py", text("kept = 2\n", "found = 1\n"))
        desk.done(FIRST, KEEPS)
        desk.ends(FIRST)
        desk.write(SECOND, "both.py", text("kept = 2\n", "found = 2\n"))
        desk.done(SECOND, FINDS)
        block = desk.ends(SECOND)
        self.assertEqual(desk.sent("kept", "found"), [["kept"], ["found"]])
        self.assertEqual(desk.stand(), (PASSED, PASSED), block)

    def test_a_step_both_finished_stays_passed_and_is_reviewed_once(self):
        desk = Desk(self)
        desk.carry(FIRST, KEEPS)
        desk.write(FIRST, "keep.py", "kept = 1\n")
        desk.done(FIRST, KEEPS)
        desk.carry(SECOND, KEEPS)
        desk.done(SECOND, KEEPS)
        desk.ends(FIRST)
        block = desk.ends(SECOND)
        self.assertEqual(desk.stand()[0], PASSED, block)
        self.assertNotIn("linked", block)
        self.assertEqual(len(asked(desk.scene)), 1)

    def test_a_step_both_worked_on_is_reviewed_with_what_each_did(self):
        desk = Desk(self)
        desk.carry(FIRST, KEEPS)
        desk.carry(SECOND, KEEPS)
        desk.write(FIRST, "keep.py", "kept = 1\n")
        desk.write(SECOND, "more.py", "more = 1\n")
        desk.ends(FIRST)
        desk.done(SECOND, KEEPS)
        block = desk.ends(SECOND)
        self.assertEqual(desk.sent("kept", "more"), [["kept", "more"]])
        self.assertEqual(desk.stand()[0], PASSED, block)

    def test_a_step_both_worked_on_in_one_file_is_reviewed_with_the_lines_of_each(self):
        desk = Desk(self, sessions=())
        desk.scene.write("both.py", text())
        for session in (SECOND, FIRST):
            desk.prompt(session)
        desk.carry(FIRST, KEEPS)
        desk.carry(SECOND, KEEPS)
        desk.write(FIRST, "both.py", text("kept = 1\n"))
        desk.write(SECOND, "both.py", text("kept = 1\n", "more = 1\n"))
        desk.ends(FIRST)
        desk.done(SECOND, KEEPS)
        block = desk.ends(SECOND)
        self.assertEqual(desk.sent("kept", "more"), [["kept", "more"]])
        self.assertEqual(desk.stand()[0], PASSED, block)

    def test_what_a_step_took_out_and_a_file_that_is_no_text_stay_its_own(self):
        desk = Desk(self, sessions=())
        desk.scene.write("both.py", text("old = 1\n"))
        for session in (SECOND, FIRST):
            desk.prompt(session)
        desk.carry(FIRST, KEEPS)
        desk.carry(SECOND, FINDS)
        desk.write(FIRST, "both.py", text())
        desk.write(FIRST, "keep.dat", "kept\0\n")
        desk.write(SECOND, "find.py", "found = 1\n")
        desk.done(FIRST, KEEPS)
        desk.ends(FIRST)
        desk.write(SECOND, "find.dat", "found\0\n")
        desk.done(SECOND, FINDS)
        block = desk.ends(SECOND)
        self.assertEqual(desk.sent("old", "found = 1"), [["old"], ["found = 1"]])
        self.assertEqual(desk.stand(), (PASSED, PASSED), block)

    def test_a_file_made_no_text_and_text_again_goes_to_the_step_that_wrote_it_last(self):
        desk = Desk(self, sessions=())
        desk.scene.write("notes.py", text())
        desk.prompt(FIRST)
        desk.ends(FIRST)
        for session in (SECOND, FIRST):
            desk.prompt(session)
        desk.carry(SECOND, FINDS)
        desk.write(SECOND, "find.py", "found = 1\n")
        desk.done(SECOND, FINDS)
        desk.ends(SECOND)
        desk.carry(FIRST, KEEPS)
        desk.write(FIRST, "keep.py", "kept = 1\n")
        desk.write(FIRST, "notes.py", "kept\0\n")
        desk.done(FIRST, KEEPS)
        desk.carry(FIRST, FINDS)
        desk.write(FIRST, "notes.py", text("found = 2\n"))
        desk.done(FIRST, FINDS)
        block = desk.ends(FIRST)
        self.assertEqual(desk.sent("kept", "found"), [["found"], ["kept"], ["found"]])
        self.assertEqual(desk.stand(), (PASSED, PASSED), block)

    def test_what_a_session_changed_while_still_alone_stays_its_own_in_a_file_the_other_edits(self):
        desk = Desk(self, sessions=())
        desk.scene.write("both.py", text())
        desk.prompt(FIRST)
        desk.carry(FIRST, KEEPS)
        desk.write(FIRST, "both.py", text("kept = 1\n"))
        desk.prompt(SECOND)
        desk.carry(SECOND, FINDS)
        desk.write(SECOND, "both.py", text("kept = 1\n", "found = 1\n"))
        desk.done(SECOND, FINDS)
        second = desk.ends(SECOND)
        desk.done(FIRST, KEEPS)
        block = desk.ends(FIRST)
        self.assertEqual(desk.sent("kept", "found"), [["found"], ["kept"]])
        self.assertEqual(desk.stand(), (PASSED, PASSED), block)
        self.assertNotIn("linked", second)  # what the first had under way before is its own to tell

    def test_a_plan_approved_meanwhile_leaves_each_step_what_its_session_changed(self):
        desk = Desk(self)
        desk.write(FIRST, "keep.py", "kept = 1\n")
        desk.carry(FIRST, KEEPS)
        desk.carry(SECOND, FINDS)
        desk.write(SECOND, "find.py", "found = 1\n")
        desk.done(SECOND, FINDS)
        desk.ends(SECOND)
        items = [declared("X1", "Notes can be shared."), entry("X2", "A note has a link.", rests=[on_item("X1")])]
        ident, path = proposal.keep(desk.scene.where, ledger.proposal_of(lay(items, [("Each has one.", ["X2"])])))
        desk.scene.ticked(ident, [0, 1], proposal.shown(path.read_bytes()))
        desk.write(FIRST, "more.py", "more = 1\n")
        desk.done(FIRST, KEEPS)
        block = desk.ends(FIRST)
        self.assertEqual(desk.sent("kept", "more", "found"), [["found"], ["kept", "more"]])
        self.assertEqual(desk.stand(), (PASSED, PASSED), block)


class CallsAtOnceTests(unittest.TestCase):
    def test_a_command_that_runs_past_the_others_turn_keeps_what_it_wrote_early(self):
        desk = Desk(self)
        desk.carry(FIRST, KEEPS)
        desk.carry(SECOND, FINDS)
        long = desk.begins(FIRST)
        desk.scene.write("keep.py", "kept = 1\n")
        desk.write(SECOND, "find.py", "found = 1\n")
        desk.done(SECOND, FINDS)
        desk.ends(SECOND)
        desk.scene.write("late.py", "late = 1\n")
        desk.ended(long)
        desk.done(FIRST, KEEPS)
        block = desk.ends(FIRST)
        self.assertEqual(desk.sent("kept", "late", "found"), [["found"], ["kept", "late"]])
        self.assertEqual(desk.stand(), (PASSED, PASSED), block)

    def test_a_file_still_being_written_as_a_turn_ends_is_not_that_turns(self):
        desk = Desk(self)
        desk.carry(FIRST, KEEPS)
        desk.carry(SECOND, FINDS)
        desk.write(FIRST, "keep.py", "kept = 1\n")
        begun = desk.begins(SECOND, "find.py")
        desk.scene.write("find.py", "found = 1\n")
        desk.done(FIRST, KEEPS)
        first = desk.ends(FIRST)
        desk.ended(begun)
        desk.done(SECOND, FINDS)
        second = desk.ends(SECOND)
        self.assertEqual(desk.sent("kept", "found"), [["kept"], ["found"]])
        self.assertEqual(desk.stand(), (PASSED, PASSED), second)
        self.assertNotIn("linked", first + second)

    def test_a_file_both_edit_still_being_written_as_a_turn_ends_leaves_that_turn_its_own_lines(self):
        desk = Desk(self, sessions=())
        desk.scene.write("both.py", text())
        for session in (SECOND, FIRST):
            desk.prompt(session)
        desk.carry(FIRST, KEEPS)
        desk.carry(SECOND, FINDS)
        desk.write(FIRST, "both.py", text("kept = 1\n"))
        begun = desk.begins(SECOND, "both.py")
        desk.scene.write("both.py", text("kept = 1\n", "found = 1\n"))
        desk.done(FIRST, KEEPS)
        first = desk.ends(FIRST)
        desk.ended(begun)
        desk.done(SECOND, FINDS)
        second = desk.ends(SECOND)
        self.assertEqual(desk.sent("kept", "found"), [["kept"], ["found"]])
        self.assertEqual(desk.stand(), (PASSED, PASSED), second)
        self.assertNotIn("linked", first)

    def test_a_command_that_began_before_the_others_turn_keeps_what_it_wrote_before_it(self):
        desk = Desk(self, sessions=(FIRST,))
        long = desk.begins(FIRST)
        desk.scene.write("keep.py", "kept = 1\n")
        desk.scene.write("early.py", "early = 1\n")
        desk.prompt(SECOND)
        desk.carry(SECOND, FINDS)
        desk.write(SECOND, "find.py", "found = 1\n")
        desk.done(SECOND, FINDS)
        desk.scene.write("keep.py", "kept = 1\nkept = 2\n")
        desk.ended(long)
        desk.carry(FIRST, KEEPS)
        self.assertNotIn("linked", desk.ends(SECOND))
        desk.done(FIRST, KEEPS)
        block = desk.ends(FIRST)
        given = desk.sent("early", "kept = 1", "kept = 2", "found")
        self.assertEqual(given, [["found"], ["early", "kept = 1", "kept = 2"]])
        self.assertEqual(desk.stand(), (PASSED, PASSED), block)

    def test_a_file_seen_as_the_others_command_ended_goes_to_the_edit_that_names_it(self):
        desk = Desk(self)
        desk.carry(FIRST, KEEPS)
        desk.carry(SECOND, FINDS)
        long = desk.begins(FIRST)
        begun = desk.begins(SECOND, "find.py")
        desk.scene.write("keep.py", "kept = 1\n")
        desk.scene.write("find.py", "found = 1\n")
        desk.ended(long)  # the hook after the edit has not run yet
        desk.ended(begun)
        desk.done(SECOND, FINDS)
        desk.ends(SECOND)
        desk.done(FIRST, KEEPS)
        block = desk.ends(FIRST)
        self.assertEqual(desk.sent("kept", "found"), [["found"], ["kept"]])
        self.assertEqual(desk.stand(), (PASSED, PASSED), block)


class UnlinkedTests(unittest.TestCase):
    def test_a_file_of_no_step_is_told_by_the_session_that_changed_it(self):
        desk = Desk(self)
        desk.carry(FIRST, KEEPS)
        desk.write(FIRST, "keep.py", "kept = 1\n")
        desk.write(SECOND, "loose.py", "loose = 1\n")
        desk.done(FIRST, KEEPS)
        self.assertNotIn("linked", desk.ends(FIRST))
        self.assertIn("1 file’s changes weren’t linked to a task", desk.ends(SECOND))

    def test_a_file_of_a_session_that_closed_in_its_turn_is_told_by_the_other(self):
        desk = Desk(self)
        desk.carry(FIRST, KEEPS)
        desk.write(FIRST, "keep.py", "kept = 1\n")
        desk.write(SECOND, "loose.py", "loose = 1\n")
        desk.scene.hook("SessionEnd", reason="other")
        desk.done(FIRST, KEEPS)
        block = desk.ends(FIRST)
        self.assertIn("1 file’s changes weren’t linked to a task", block)
        self.assertEqual(desk.sent("kept", "loose"), [["kept"]])

    def test_a_session_alone_under_a_carry_keeps_no_row_of_its_calls(self):
        desk = Desk(self, sessions=(FIRST,))
        desk.carry(FIRST, KEEPS)
        desk.write(FIRST, "keep.py", "kept = 1\n")
        self.assertEqual(desk.strays(FIRST), [])

    def test_a_tree_gone_from_the_store_tells_no_change(self):
        desk = Desk(self)
        project, where, gone = desk.scene.project, desk.scene.where, "1" * 40
        row = {"event": "stray", "session": FIRST, "before": gone, "tree": "2" * 40}
        self.assertEqual(beside._claim(project, where, row), ({}, {}))
        self.assertEqual(beside.held_at(project, where, gone, {"keep.py": None}), gone)
        self.assertEqual(beside._so_far(project, where, [], gone, "2" * 40, 0.0, 0), ({}, {}))


if __name__ == "__main__":
    unittest.main()
