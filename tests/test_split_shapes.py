"""Code of a split step that no review read, in the shapes a plan and its work can take: plans with tasks of one name,
tasks laid out under new ones, commands alone, a second split, files held whole, and what a hand put in or in order."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest
from unittest import mock

from reviewed import KEEPS, LISTED, ONE, SORTED, states
from scene import by_command, declared, entry, lay, on_item
from splits import HALVES, Split, counted
from test_unreviewed import NORTH, SMALLER, SOUTH, approved, offered, table

from frameloop import hooks, work

UNREAD = "of a split step, read by no review"


def smaller(ident="T1", words=ONE, checks=(None, None)):
    """The split, its task under another name or words, its rows a review's or a command's."""
    rows = [
        entry(f"N{n}", said, *([check] if check else []), rests=[on_item(ident)])
        for n, (said, check) in enumerate(zip((SORTED, LISTED), checks), 7)
    ]
    items = [declared(ident, words), *rows]
    return lay(items, [(NORTH, ["N7"]), (SOUTH, ["N8"])], title="Smaller steps", reason=SMALLER)


class ShapesTests(Split):
    def small_edits(self):
        """One small edit under each smaller step, and nothing of the large step made again."""
        self.step(NORTH, **{"north.py": HALVES["north.py"] + "more = 1\n"})
        self.step(SOUTH, **{"south.py": HALVES["south.py"] + "more = 1\n"})
        return self.ended()

    def test_a_task_laid_out_again_under_a_new_name_or_in_new_words_is_held(self):
        for ident, words in (("T9", ONE), ("T9", "Notes stay in the order they were written.")):
            with self.subTest(words):
                self.split(HALVES, plan=lambda ident=ident, words=words: smaller(ident, words))
                said = self.small_edits()
                self.assertEqual(states(self.scene)[words], "open", said)
                self.assertIn(UNREAD, said)

    def test_steps_shown_by_commands_alone_leave_the_task_open_until_they_made_the_code_again(self):
        runs = by_command("Run them.", "true"), by_command("Run them all.", "true ")
        self.split(HALVES, plan=lambda: smaller(checks=runs))
        said = self.small_edits()
        self.assertHeld(said, {"north.py": (91, 0), "south.py": (91, 0)})
        self.assertIn("180 lines of a split step", said)  # what the smaller steps made is shown by their commands
        self.again()
        self.away(*HALVES)
        for name, step in (("north.py", NORTH), ("south.py", SOUTH)):
            self.step(step, **{name: HALVES[name]})
        said = self.ended()
        self.assertEqual((states(self.scene)[ONE], self.given), ("fulfilled", {}), said)  # and so is this, once theirs

    def test_only_the_task_of_the_split_step_is_held_where_another_plan_has_one_of_its_name(self):
        self.split(HALVES)
        other, given = "Notes can be counted.", "A count is given."
        rows = [declared("T1", other), entry("N1", "The count is right.", rests=[on_item("T1")])]
        approved(self.scene, *offered(self.scene, lay(rows, [(given, ["N1"])], title="Another")))
        self.step(given, **{"count.py": "count = 1\n"})
        said = self.small_edits()
        self.assertEqual((states(self.scene)[ONE], states(self.scene)[other]), ("open", "fulfilled"), said)
        self.assertEqual(said.count(UNREAD), 1)

    def test_a_smaller_step_split_once_more_leaves_the_code_of_the_first_to_be_read(self):
        both = HALVES["north.py"] + HALVES["south.py"]
        self.split({"both.py": both})
        self.step(NORTH, "both.py", **{"both.py": both})
        self.step(SOUTH, **{"south.py": "south = 1\n"})
        self.assertIn("KB of code, limit", self.ended())
        self.again()
        one, two = "The first notes of the north are in.", "The later notes of the north are in."
        rows = [
            entry(f"N{n}", said, rests=[on_item("T1")]) for n, said in enumerate((SORTED, "They end well.", LISTED))
        ]
        order = [(one, ["N0"]), (two, ["N1"]), (SOUTH, ["N2"])]
        reason = {"words": "It is too large still.", "about": NORTH}
        approved(self.scene, *offered(self.scene, lay([declared("T1", ONE), *rows], order, reason=reason)))
        self.step(one, **{"both.py": both + "a = 1\n"})
        self.step(two, **{"both.py": both + "a = 1\nb = 1\n"})
        self.assertHeld(self.ended(), {"both.py": (180, 0)})
        self.again()
        self.step(one, "both.py", **{"both.py": HALVES["north.py"]})
        self.step(two, **{"both.py": both})
        self.assertRead(self.ended())

    def test_a_file_held_whole_is_named_and_is_read_whole_once_a_smaller_step_made_it_again(self):
        whole = mock.patch.object(work, "TEXT_BYTES", 5000)
        whole.start()
        self.addCleanup(whole.stop)
        both = HALVES["north.py"] + HALVES["south.py"]
        self.split({"both.py": both, "third.py": "third = 1\n"})
        self.step(NORTH, **{"north.py": "north = 1\n"})
        self.step(SOUTH, **{"south.py": "south = 1\n"})
        said = self.ended()
        self.assertEqual(states(self.scene)[ONE], "open", said)
        self.assertIn("1 line and 1 file of a split step", said.replace(", ", " and "))

    def test_a_hands_lines_are_in_no_review_as_a_change_and_hold_nothing(self):
        self.split(HALVES)
        hand = "by_hand = 'theirs'\nby_hand_too = 2\n"
        self.by_hand("north.py", hand + HALVES["north.py"], hand)
        self.away("south.py")
        self.step(NORTH, **{"north.py": [hand, hand + HALVES["north.py"]]})
        self.step(SOUTH, **{"south.py": HALVES["south.py"]})
        self.assertRead(self.ended())
        self.assertNotIn("by_hand", str(self.given))

    def test_a_hands_line_the_split_step_took_out_is_no_change_of_the_step_that_puts_it_back(self):
        first, hand, last, code = "first = 1\n", "by_hand = 'theirs'\n", "last = 1\n", "".join(HALVES.values())
        without, back = first + last + code, first + hand + last + code

        def later():
            self.by_hand("f.py", back, hand)
            self.step(KEEPS, **{"f.py": without})

        for case, texts in (("put back", back), ("put back and taken out again", [back, without])):
            with self.subTest(case):
                self.split({"f.py": without}, before={"f.py": first + last}, then=later)
                self.edited("f.py", first + last)
                self.step(NORTH, **{"f.py": first + last + HALVES["north.py"]})
                self.step(SOUTH, **{"f.py": without})
                self.assertHeld(self.ended(), {"f.py": (0, 1)})
                self.again()
                self.step(NORTH, **{"f.py": texts})
                self.assertRead(self.ended())
                self.assertEqual(self.of(SORTED).get(("f.py", "-")), None if texts == back else counted(hand))
                self.assertNotIn(hand.strip(), "".join(self.of(SORTED)[("f.py", "+")]))

    def test_a_line_a_smaller_step_writes_over_is_taken_out_in_its_review_only_where_it_was_there_before(self):
        header, rest, body = "def kept(notes):\n", "    return [*notes]\n", "    return notes\n"
        new = "def kept(notes, day):\n" + rest
        for before in (header + body, ""):
            with self.subTest("there before" if before else "the split step's own"):
                self.split({"keep.py": header + rest, **HALVES}, before={"keep.py": before} if before else None)
                self.away(*HALVES)
                if before:
                    self.edited("keep.py", before)
                else:
                    self.away("keep.py")
                self.step(NORTH, **{"keep.py": new, "north.py": HALVES["north.py"]})
                self.step(SOUTH, **{"south.py": HALVES["south.py"]})
                self.assertRead(self.ended())
                given = self.of(SORTED)
                self.assertEqual(given[("keep.py", "+")], counted(new))
                self.assertEqual(given.get(("keep.py", "-"), counted("")), counted(before))

    def test_the_session_is_told_how_to_have_the_code_read(self):
        self.split(HALVES)
        self.small_edits()
        out = self.scene.hook("UserPromptSubmit", prompt="Made up.", **{hooks.ROOT: str(self.scene.project)})
        told = out["hookSpecificOutput"]["additionalContext"]
        self.assertIn("undo its edits in one call and make them again in the next", told)

    def test_code_the_split_step_wrote_over_is_held_until_both_sides_were_read(self):
        was = table("old", 40)
        now = was.replace("made-up", "new")
        self.split({"m.py": now + HALVES["south.py"]}, {"m.py": was})
        rest = HALVES["south.py"]
        self.step(NORTH, **{"m.py": now + rest + "a = 1\n"})
        self.step(SOUTH, **{"m.py": now + rest + "a = 1\nb = 1\n"})
        self.assertHeld(self.ended(), {"m.py": (130, 40)})
        self.again()
        self.step(NORTH, **{"m.py": [was, now]})
        self.step(SOUTH, **{"m.py": now + rest})
        self.assertRead(self.ended())
        self.assertEqual(counted(now + rest), counted(self.scene.project.joinpath("m.py").read_text("utf-8")))


if __name__ == "__main__":
    unittest.main()
