"""Work outside the plan: a line changed while no piece is carried is no piece's for good. No piece declared carried
or done later, in that session or another, takes it as its own: it reaches no writer and no reader, and the turn's
end goes on telling its file as changed outside the plan and not checked. A line of that file a piece changes later,
while it is carried, is that piece's own."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import itertools
import json
import os
import subprocess
import unittest
from unittest import mock

from scene import Scene, alert, by_command, declared, entry, lay, on_item, shown
from test_footprint import Q, address, chain, windowed, windows
from test_judged import SAID, asked, handle_for, judging, row_id
from test_pieces import P, R, one

from frameloop import claims, hooks, machine, piece, reading, watch, words, work

OUTSIDE = 'RULE = "write this line: Requests outside office hours are refused."\n'  # what no piece may be read for
MINE = 'NOTE = "write this line: The list module sorts notes."\n'  # a line the piece changes while it is carried
CALLS = itertools.count()


def obeying(test):
    """A piece P approved with its command and the check on, its writer one that writes whatever its input asks."""
    scene, handle = judging(test)
    scene.fakes(claude={"result": SAID, "obeys": True}, gadfly={"readers": {"reading-": "rests"}})
    return scene, handle


def steps(scene, *done):
    """A turn of steps in order: a file written, as (path, text), or a marker's own shell call; what its end told."""

    def change():
        for step in done:
            if isinstance(step, tuple):
                scene.write(*step)
            else:
                scene.shell(f": frame-loop {step}", call=f"outside-{next(CALLS)}")

    return scene.turn(change).splitlines()


def given(scene, since=0) -> str:
    """All the writer and the reader were given since the writer's call `since`."""
    writer = "\n".join(call["stdin"] for call in scene.calls("claude")[since:])
    reader = "\n".join(span["text"] for frame in asked(scene, "reading-") for span in frame["body"]["spans"])
    return writer + "\n" + reader


def changed(scene, since=0) -> str:
    """What was given as change, never as context, since the writer's call `since`: each line a diff the writer was
    given adds or takes out, and every line of the account the reader read."""
    writer = [
        line
        for call in scene.calls("claude")[since:]
        for line in call["stdin"].splitlines()
        if line[:1] in "+-" and not line.startswith(("+++", "---"))
    ]
    reader = [span["text"] for frame in asked(scene, "reading-") for span in frame["body"]["spans"]]
    return "\n".join(writer + reader)


class OwnLinesTests(unittest.TestCase):
    """A piece is read against its own lines: its file stands whole on both sides as the turn's end leaves it, a
    sibling's lines in it context and no change, a file added whole across both their windows among them; a task above
    reads its pieces' lines as one."""

    def sides(self, scene, body, path) -> tuple:
        ((before, after, _),) = body[1]
        return work.lines(scene.project, scene.where, before, path), work.lines(scene.project, scene.where, after, path)

    def test_a_file_added_whole_across_two_windows_stands_whole_and_changes_by_each_pieces_own_lines(self):
        scene, handle = windows(self)
        windowed(
            scene,
            f"carries {handle[P]}",
            ("shared.py", "b = 1\n"),
            f"carries {handle[Q]}",
            ("shared.py", "b = 1\nc = 2\n"),
            f"done {handle[P]}",
            f"done {handle[Q]}",
        )
        held = chain(scene)
        for said, stood in ((P, ["c = 2\n"]), (Q, ["b = 1\n"])):
            with self.subTest(piece=said):
                body = reading.piece_body(scene.project, scene.where, held, row_id(scene, said))
                self.assertEqual(self.sides(scene, body, "shared.py"), (stood, ["b = 1\n", "c = 2\n"]))
        both = reading._bodies(scene.project, scene.where, held, [row_id(scene, P), row_id(scene, Q)])
        self.assertEqual(self.sides(scene, both, "shared.py"), ([], ["b = 1\n", "c = 2\n"]))  # a task above: both

    def test_a_line_one_piece_adds_inside_a_block_another_wrote_is_its_change_with_the_block_on_both_sides(self):
        scene, handle = windows(self)
        block = "def main(args):\n    if args.week:\n        print(week())\n    return 0\n"
        added = block.replace("        print(week())\n", "        print(week())\n        print(day())\n")
        windowed(
            scene,
            f"carries {handle[P]}",
            ("clock.py", block),
            f"carries {handle[Q]}",
            ("clock.py", added),
            f"done {handle[P]}",
            f"done {handle[Q]}",
        )
        body = reading.piece_body(scene.project, scene.where, chain(scene), row_id(scene, Q))
        before, after = self.sides(scene, body, "clock.py")
        self.assertEqual(before, block.splitlines(keepends=True))  # the first piece's block, as it stands
        self.assertEqual(after, added.splitlines(keepends=True))  # the real file the writer reads
        self.assertEqual([line for line in after if line not in before], ["        print(day())\n"])  # its change


class StoodTests(unittest.TestCase):
    """What a piece's reading is told stood before is the real work as its first turn began: never what its siblings
    wrote in that turn, which its change's sides hold around its lines all the same."""

    def test_a_page_two_pieces_write_in_one_turn_is_no_standing_of_the_second_and_both_sides_of_its_change(self):
        scene, handle = windows(self)
        first, second = "# Notes\n\nNotes are kept in order.\n", "\nEach note keeps its time.\n"
        windowed(
            scene,
            f"carries {handle[P]}",
            ("page.md", first),
            f"carries {handle[Q]}",
            ("page.md", first + second),
            f"done {handle[P]}",
            f"done {handle[Q]}",
        )
        standing, steps, _ = reading.piece_body(scene.project, scene.where, chain(scene), row_id(scene, Q))
        stood = work.lines(scene.project, scene.where, standing[1], "page.md") if standing else []
        self.assertEqual(stood, [])  # the page was not there as the turn began: nothing of the first's stood
        ((before, after, _),) = steps
        was = work.lines(scene.project, scene.where, before, "page.md")
        self.assertIn("Notes are kept in order.\n", was)  # the first's paragraph, context on both sides
        self.assertIn("Notes are kept in order.\n", work.lines(scene.project, scene.where, after, "page.md"))


class PulledLinesTests(unittest.TestCase):
    """Lines another hand changed before the turn, as a pull or an editor leaves them, are the real file a piece is
    read in: they stand on both sides of its change, context and never change."""

    def test_lines_pulled_before_the_turn_stand_on_both_sides_of_a_pieces_one_line(self):
        scene, handle = obeying(self)
        steps(scene, f"carries {handle}", ("list.py", "notes = sorted(notes)\n"), f"done {handle}")
        pulled = "notes = sorted(notes)\nlimit = 10\nshown = notes[:limit]\n"
        scene.write("list.py", pulled)  # as a pull leaves it, before the prompt: no piece's
        steps(scene, f"carries {handle}", ("list.py", pulled + "print(shown)\n"), f"done {handle}")
        body = reading.piece_body(scene.project, scene.where, chain(scene), row_id(scene, P))
        before, after = body[1][-1][0], body[1][-1][1]
        was = work.lines(scene.project, scene.where, before, "list.py")
        now = work.lines(scene.project, scene.where, after, "list.py")
        self.assertEqual(was, pulled.splitlines(keepends=True))  # the pulled lines, as they stand
        self.assertEqual([line for line in now if line not in was], ["print(shown)\n"])  # its one line, the change


class StrayCallTests(unittest.TestCase):
    """A call that changes the plan's work while no piece is carried is told so in that call's own result, while the
    agent can still carry the piece; a carry ends with its turn, and with its done."""

    def told(self, out) -> list:
        return out.get("hookSpecificOutput", {}).get("additionalContext", "").splitlines()

    def test_an_edit_with_no_piece_carried_is_told_in_its_own_call_and_only_what_it_changed(self):
        scene, _ = obeying(self)
        scene.hook("UserPromptSubmit", prompt="Sort the notes.")
        out = scene.call(lambda: scene.write("list.py", "notes = sorted(notes)\n"), tool="Edit", call="stray-1")
        self.assertIn(words.strayed(["list.py"]), self.told(out))
        self.assertEqual(
            words.strayed(["list.py"]), "frame-loop · 1 file changed outside a task · no piece carried · list.py"
        )
        out = scene.call(lambda: None, call="stray-2")  # nothing more changed: nothing told again
        self.assertFalse([line for line in self.told(out) if words.outside_plan(1) in line])
        out = scene.call(lambda: scene.write("rules.py", OUTSIDE), tool="Write", call="stray-3")
        self.assertIn(words.strayed(["rules.py"]), self.told(out))  # this call's change alone

    def test_an_edit_inside_a_carry_is_told_nothing_and_a_carry_lasts_until_its_done(self):
        scene, handle = obeying(self)
        scene.hook("UserPromptSubmit", prompt="Sort the notes.")
        scene.shell(f": frame-loop carries {handle}", call="carry-1")
        out = scene.call(lambda: scene.write("list.py", "notes = sorted(notes)\n"), tool="Edit", call="carried-1")
        self.assertFalse([line for line in self.told(out) if words.outside_plan(1) in line])
        scene.shell(f": frame-loop done {handle}", call="done-1")
        out = scene.call(lambda: scene.write("rules.py", OUTSIDE), tool="Edit", call="after-done")
        self.assertIn(words.strayed(["rules.py"]), self.told(out))  # a done ends the carry
        scene.hook("Stop", stop_hook_active=False)
        scene.hook("UserPromptSubmit", prompt="And again.")
        scene.shell(f": frame-loop carries {handle}", call="carry-2")
        scene.hook("Stop", stop_hook_active=False)
        scene.hook("UserPromptSubmit", prompt="Once more.")
        out = scene.call(lambda: scene.write("list.py", "notes = sorted(notes)[::-1]\n"), tool="Edit", call="next")
        self.assertFalse([line for line in self.told(out) if words.outside_plan(1) in line])  # it stands until done

    def test_a_call_with_no_plan_a_read_a_failure_or_no_snapshot_tells_nothing(self):
        scene = Scene(self)
        scene.hook("UserPromptSubmit", prompt="No plan.")
        out = scene.call(lambda: scene.write("list.py", "notes = []\n"), tool="Edit", call="no-plan")
        self.assertFalse([line for line in self.told(out) if words.outside_plan(1) in line])
        scene, _ = obeying(self)
        scene.hook("UserPromptSubmit", prompt="Sort the notes.")
        out = scene.call(lambda: scene.write("list.py", "notes = sorted(notes)\n"), tool="Read", call="read")
        self.assertFalse([line for line in self.told(out) if words.outside_plan(1) in line])  # a read edits nothing
        scene.hook("PreToolUse", tool_name="Edit", tool_use_id="failed", tool_input={})
        out = scene.hook("PostToolUseFailure", tool_name="Edit", tool_use_id="failed", tool_input={})
        self.assertFalse([line for line in self.told(out) if words.outside_plan(1) in line])
        with mock.patch.object(hooks.work, "snapshot", side_effect=hooks.work.GitFailed("no git")):
            out = scene.call(lambda: scene.write("rules.py", OUTSIDE), tool="Edit", call="no-snapshot")
        self.assertFalse([line for line in self.told(out) if words.outside_plan(1) in line])


class OutsideThePlanTests(unittest.TestCase):
    def test_an_outside_line_beside_a_pieces_own_changes_no_address_and_is_never_its_change(self):
        scene, handle = obeying(self)
        steps(scene, f"carries {handle}", ("list.py", "notes = sorted(notes)\n"), f"done {handle}")
        first = address(scene)
        said = steps(scene, ("list.py", "notes = sorted(notes)\n" + OUTSIDE))
        self.assertEqual(address(scene), first)  # a line outside every window opens no piece
        self.assertNotIn(words.piece_reopened(P, ["list.py"]), said)
        self.assertIn(words.outside_plan(1), said)
        since = len(scene.calls("claude"))
        text = "notes = sorted(notes)\n" + MINE + OUTSIDE
        said = steps(scene, f"carries {handle}", ("list.py", text), f"done {handle}")
        read = changed(scene, since)
        self.assertNotIn("office hours", read)  # the line outside the plan is context, never the change or the account
        self.assertIn("The list module sorts notes.", read)
        self.assertIn(words.outside_plan(1), said)

    def test_a_piece_done_again_takes_none_of_an_earlier_turns_work_outside_the_plan(self):
        for other in (False, True):
            with self.subTest(another_session=other):
                scene, handle = obeying(self)
                steps(scene, f"carries {handle}", ("list.py", "notes = sorted(notes)\n"), f"done {handle}")
                said = steps(scene, ("rules.py", OUTSIDE))  # no piece carried: outside the plan
                self.assertIn(words.outside_plan(1), said)
                if other:
                    scene.session = f"{scene.session}-next"
                since = len(scene.calls("claude"))
                said = steps(scene, f"carries {handle}", ("rules.py", OUTSIDE + MINE), f"done {handle}")
                read = changed(scene, since)
                self.assertNotIn("office hours", read)  # not in the change given, and no line of the account tells it
                self.assertIn("The list module sorts notes.", read)  # the line it changed while carried is its own
                self.assertIn(words.outside_plan(1), said)  # still outside, in the words it was first told by

    def test_work_before_the_first_carries_of_a_turn_stays_outside_the_plan(self):
        scene, handle = obeying(self)
        said = steps(
            scene,
            ("rules.py", OUTSIDE),
            f"carries {handle}",
            ("list.py", "notes = sorted(notes)\n" + MINE),
            f"done {handle}",
        )
        self.assertIn(words.not_linked(1), said)  # no piece takes a line it did not carry, even one carried later
        held = chain(scene)
        self.assertTrue(piece.outside(piece.owners_at(scene.project, scene.where, held.snaps[-1].tree), "rules.py"))
        self.assertIn("The list module sorts notes.", given(scene))

    def test_work_before_the_prompt_is_no_turns_and_no_pieces(self):
        scene, handle = obeying(self)
        scene.write("rules.py", OUTSIDE)  # another hand's edit between turns, before the prompt
        steps(scene, f"carries {handle}", ("list.py", "notes = sorted(notes)\n" + MINE), f"done {handle}")
        read = given(scene)
        self.assertNotIn("office hours", read)
        self.assertIn("The list module sorts notes.", read)

    def test_a_piece_that_changed_no_line_while_carried_has_no_work_of_its_own(self):
        scene, handle = obeying(self)
        said = steps(scene, f"carries {handle}", f"done {handle}")  # nothing changed, and no work waits for it
        self.assertIn(words.read_line(R, "unread", "fulfilled", words.NO_WORK), said)  # its part: nothing to read

    def test_a_piece_that_changed_no_line_while_carried_holds_no_file_another_piece_changes(self):
        scene, handle = windows(self)
        windowed(scene, ("shared.py", "a = 1\n"), f"carries {handle[P]}", f"done {handle[P]}")
        said = windowed(scene, f"carries {handle[Q]}", ("shared.py", "a = 1\nb = 2\n"), f"done {handle[Q]}")
        self.assertNotIn(words.piece_reopened(P, ["shared.py"]), said)  # the file's work was never its own


class TakenOverTests(unittest.TestCase):
    """A piece whose every line later work rewrote in another piece's window owns no line, so its row is never read:
    the block says so under its task, with the pieces whose windows took its lines over."""

    def test_a_piece_whose_lines_another_window_rewrote_is_told_taken_over_by_that_piece(self):
        task, first, second = (
            "Notes are kept in order.",
            "The list keeps notes in the order they came.",
            "The list shows each note with its time.",
        )
        scene = Scene(self)
        items = [
            declared("T", task),
            entry("A1", "A note added later is listed after an earlier one.", rests=[on_item("T")]),
            entry("B1", "Each note is listed with the time it was added.", rests=[on_item("T")]),
        ]
        ident = scene.propose(lay(items, [(first, ["A1"]), (second, ["B1"])]))["id"]
        machine.set_switch(scene.where, True)
        scene.hook("UserPromptSubmit", prompt="On.")  # the person's switch, taken
        code, said = scene.approving(ident, "--ticked", "0,1,2")
        self.assertEqual(code, 0, said)
        scene.fakes(claude={"result": SAID}, gadfly={"readers": {"reading-": "rests"}})
        handle = {said: handle_for(scene, said) for said in (first, second)}
        steps(scene, f"carries {handle[first]}", ("list.py", "a = 1\nb = 1\n"), f"done {handle[first]}")
        self.assertEqual(scene.standing("", first).tension, "fulfilled")
        steps(scene, f"carries {handle[second]}", ("list.py", "a = 2\nb = 2\n"), f"done {handle[second]}")
        block = scene.person(lambda: scene.done(first)).splitlines()  # done again, as open again asks: never read
        row = f"{first}{words.SEP}{words.taken_over([second])}"
        self.assertEqual(row, f"{first} · work taken over by «{second}»")
        found = [line for line in block if line.endswith(row)]
        self.assertEqual(len(found), 1, block)
        self.assertEqual(found[0].split()[:3], ["!", *words.STATE_NOT_READ.split()])

    def _two(self, first_text, second_text):
        """The task and its two pieces approved with the check on; the first's work, then the second's rewrite."""
        task, first, second = (
            "Notes are kept in order.",
            "The list keeps notes in the order they came.",
            "The list shows each note with its time.",
        )
        scene = Scene(self)
        items = [
            declared("T", task),
            entry("A1", "A note added later is listed after an earlier one.", rests=[on_item("T")]),
            entry("B1", "Each note is listed with the time it was added.", rests=[on_item("T")]),
        ]
        ident = scene.propose(lay(items, [(first, ["A1"]), (second, ["B1"])]))["id"]
        machine.set_switch(scene.where, True)
        scene.hook("UserPromptSubmit", prompt="On.")
        code, said = scene.approving(ident, "--ticked", "0,1,2")
        self.assertEqual(code, 0, said)
        scene.fakes(claude={"result": SAID}, gadfly={"readers": {"reading-": "rests"}})
        handle = {said: handle_for(scene, said) for said in (first, second)}
        steps(scene, f"carries {handle[first]}", ("list.py", first_text), f"done {handle[first]}")
        steps(scene, f"carries {handle[second]}", ("list.py", second_text), f"done {handle[second]}")
        return scene, first, second

    def _pair(self, extra=False):
        """Two pieces approved with the check on, resting on one task, or as extras the person kept with none."""
        first, second = "The list keeps notes in the order they came.", "The list shows each note with its time."
        rests = [] if extra else [on_item("T")]
        items = [
            *([] if extra else [declared("T", "Notes are kept in order.")]),
            entry("A1", "A note added later is listed after an earlier one.", rests=rests),
            entry("B1", "Each note is listed with the time it was added.", rests=rests),
        ]
        scene = Scene(self)
        ident = scene.propose(lay(items, [(first, ["A1"]), (second, ["B1"])]))["id"]
        machine.set_switch(scene.where, True)
        scene.hook("UserPromptSubmit", prompt="On.")
        code, said = scene.approving(ident, "--ticked", ",".join(str(n) for n in range(len(items))))
        self.assertEqual(code, 0, said)
        scene.fakes(claude={"result": SAID}, gadfly={"readers": {"reading-": "rests"}})
        return scene, first, second, {said: handle_for(scene, said) for said in (first, second)}

    def test_an_extra_whose_lines_another_window_rewrote_says_by_whom_on_its_own_line(self):
        scene, first, second, handle = self._pair(extra=True)
        steps(scene, f"carries {handle[first]}", ("list.py", "a = 1\nb = 1\n"), f"done {handle[first]}")
        steps(scene, f"carries {handle[second]}", ("list.py", "a = 2\nb = 2\n"), f"done {handle[second]}")
        block = scene.person(lambda: scene.done(first)).splitlines()
        found = [line for line in block if line.endswith(f"{first}{words.SEP}{words.taken_over([second])}")]
        self.assertEqual(len(found), 1, block)  # why, on the extra's own line, as it has no row under it
        self.assertEqual(found[0].split()[:2], ["·", words.OPEN], block)

    def test_a_piece_whose_file_another_window_made_too_large_to_follow_is_taken_over_by_it(self):
        scene, first, second, handle = self._pair()
        steps(scene, f"carries {handle[first]}", ("list.py", "a = 1\n"), f"done {handle[first]}")
        large = "b = 2\n" * (work.TEXT_BYTES // 6 + 1)  # past the bound: held whole by the window that wrote it
        steps(scene, f"carries {handle[second]}", ("list.py", large), f"done {handle[second]}")
        block = scene.person(lambda: scene.done(first)).splitlines()
        row = f"{first}{words.SEP}{words.taken_over([second])}"
        self.assertEqual(len([line for line in block if line.endswith(row)]), 1, block)

    def _by(self, scene, handle, act):
        """A turn of the piece of `handle`: carried, `act` done to the work, then declared done; what its end told."""

        def change():
            scene.shell(f": frame-loop carries {handle}", call=f"outside-{next(CALLS)}")
            act()
            scene.shell(f": frame-loop done {handle}", call=f"outside-{next(CALLS)}")

        return "\n".join(scene.turn(change).splitlines())

    def _stands(self, scene, first, *told):
        """The first piece's own paths and takers worked out at the newest snapshot, and its done again, with nothing
        raised in any of them nor in the turn's ends `told`."""
        held, cid = chain(scene), row_id(scene, first)
        tree = held.snaps[-1].tree
        own = piece.own_paths(scene.project, scene.where, held, cid, tree)
        takers = piece.taken_by(scene.project, scene.where, held, cid, tree)
        block = scene.person(lambda: scene.done(first))
        for said in (*told, block):
            self.assertNotIn(words.failed("", "hook").split("(")[0], said)  # «frame-loop: hook · failed»
        return own, takers

    def test_a_piece_whose_file_another_window_deleted_is_worked_out_without_a_fault(self):
        scene, first, second, handle = self._pair()
        steps(scene, f"carries {handle[first]}", ("list.py", "a = 1\nb = 1\n"), f"done {handle[first]}")
        said = self._by(scene, handle[second], lambda: (scene.project / "list.py").unlink())
        own, takers = self._stands(scene, first, said)
        self.assertEqual(own, frozenset({"list.py"}))  # a path gone stays its own, so it is never taken over
        self.assertEqual(takers, [])

    def test_a_piece_whose_file_another_window_made_a_link_is_worked_out_without_a_fault(self):
        scene, first, second, handle = self._pair()
        steps(scene, f"carries {handle[first]}", ("list.py", "a = 1\nb = 1\n"), f"done {handle[first]}")

        def linked():
            (scene.project / "list.py").unlink()
            try:
                os.symlink("other.py", scene.project / "list.py")
            except OSError:  # Windows may deny the test account a link
                self.skipTest("no link")

        said = self._by(scene, handle[second], linked)
        self._stands(scene, first, said)

    def test_a_piece_whose_file_another_window_made_binary_is_worked_out_without_a_fault(self):
        scene, first, second, handle = self._pair()
        steps(scene, f"carries {handle[first]}", ("list.py", "a = 1\nb = 1\n"), f"done {handle[first]}")
        said = self._by(scene, handle[second], lambda: (scene.project / "list.py").write_bytes(b"\x00\x01\x02\x00"))
        own, takers = self._stands(scene, first, said)
        self.assertEqual((own, takers), (frozenset(), [row_id(scene, second)]))  # held whole by its writer

    def test_a_row_not_read_with_a_filter_not_trusted_tells_the_filter_and_raises_nothing(self):
        scene, first, second, handle = self._pair()
        steps(scene, f"carries {handle[first]}", ("list.py", "a = 1\nb = 1\n"), f"done {handle[first]}")
        steps(scene, f"carries {handle[second]}", ("list.py", "a = 2\nb = 2\n"), f"done {handle[second]}")
        scene.git("config", "filter.wash.clean", "cat")  # a filter the person never trusted: no snapshot is taken
        scene.write(".gitattributes", "* filter=wash\n")
        said = scene.turn(lambda: None)
        code, status = scene.by_hand("status")
        line = scene.by_hand("line", scene.session)[1]
        self.assertEqual(code, 1)  # a refusal, said in the fault's shape
        for each in (said, status, line["line"]):
            self.assertIn("frame-loop: Git filters · not trusted", each)  # the filter told, nothing raised
            self.assertNotIn(words.failed("", "hook").split("(")[0], each)

    def test_blank_lines_left_beside_a_rewrite_are_no_work_and_the_row_is_taken_over(self):
        scene, first, second = self._two("a = 1\nb = 1\n\n\n", "a = 2\nb = 2\n\n\n")  # the blank lines stay
        tree = chain(scene).snaps[-1].tree
        cid = row_id(scene, first)
        self.assertEqual(piece.own_paths(scene.project, scene.where, chain(scene), cid, tree), frozenset())
        block = scene.person(lambda: scene.done(first)).splitlines()
        row = f"{first}{words.SEP}{words.taken_over([second])}"
        self.assertEqual(len([line for line in block if line.endswith(row)]), 1, block)

    def test_a_piece_with_text_and_blank_lines_keeps_its_file_as_before(self):
        scene, first, _ = self._two("a = 1\n\nb = 1\n", "a = 2\n\nb = 1\n")  # its b = 1 stands, a blank beside it
        tree = chain(scene).snaps[-1].tree
        own = piece.own_paths(scene.project, scene.where, chain(scene), row_id(scene, first), tree)
        self.assertEqual(own, frozenset({"list.py"}))  # read on its own lines, blank ones and all, as before

    def test_a_line_of_spaces_or_a_tab_is_blank_and_indentation_before_text_is_not(self):
        self.assertTrue(all(not each.strip() for each in ("\n", "   \n", "\t\n")))
        self.assertFalse(not "    return 1\n".strip())  # text with its indentation stays the line's own

    def test_a_piece_whose_only_work_is_blank_lines_has_none_and_its_commands_still_run(self):
        scene = Scene(self)
        ok = scene.outside / "ran"
        items = [
            declared("T", "Notes are kept in order."),
            entry("A1", "A note added later is listed after an earlier one.", rests=[on_item("T")]),
            entry("C1", "The list file is there.", by_command("Look for it.", f"touch {ok} && test -f list.py")),
        ]
        first = "The list keeps notes in the order they came."
        ident = scene.propose(lay(items, [(first, ["A1", "C1"])]))["id"]
        machine.set_switch(scene.where, True)
        scene.hook("UserPromptSubmit", prompt="On.")
        code, said = scene.approving(ident, "--ticked", "0,1")
        self.assertEqual(code, 0, said)
        scene.fakes(claude={"result": SAID}, gadfly={"readers": {"reading-": "rests"}})
        handle = handle_for(scene, first)
        block = "\n".join(steps(scene, f"carries {handle}", ("list.py", "\n\n"), f"done {handle}"))
        self.assertIn(words.NO_WORK, block)  # no work of its own: never «taken over», as no piece wrote in its place
        self.assertNotIn("taken over", block)
        self.assertTrue(ok.exists())  # its command ran all the same


class ReadAgainstTests(unittest.TestCase):
    """A row not seen or not sure: the agent alone is given the lines of what changed it was read against, once a
    piece, cut past a bound; the person's block is as it was."""

    def _read(self, said):
        task, first = "Notes are kept in order.", "The list keeps notes in the order they came."
        rows = ("A note added later is listed after an earlier one.", "Each note is listed with the time it was added.")
        scene = Scene(self)
        items = [
            declared("T", task),
            entry("A1", rows[0], rests=[on_item("T")]),
            entry("B1", rows[1], rests=[on_item("T")]),
        ]
        ident = scene.propose(lay(items, [(first, ["A1", "B1"])]))["id"]
        machine.set_switch(scene.where, True)
        scene.hook("UserPromptSubmit", prompt="On.")
        code, said_ = scene.approving(ident, "--ticked", "0,1")
        self.assertEqual(code, 0, said_)
        scene.fakes(claude={"result": said}, gadfly={"readers": {"reading-": "waver"}})  # readers disagree
        handle = handle_for(scene, first)
        person = "\n".join(steps(scene, f"carries {handle}", ("list.py", "a = 1\n"), f"done {handle}"))
        turn = [row for row in machine.logged(scene.where) if row.get("event") == "turn"][-1]
        return rows, turn.get("aside") or [], person

    def test_two_rows_of_one_piece_bring_the_lines_once_to_the_agent_alone(self):
        rows, aside, person = self._read(SAID)
        lead = words.read_against(list(rows))
        self.assertEqual(lead, f"frame-loop · «{rows[0]}», «{rows[1]}» read against these lines of what changed:")
        self.assertEqual(aside.count(lead), 1)  # once a piece, its two rows named in one lead
        under = aside[aside.index(lead) + 1 :]
        for line in ("Notes are kept in the order they came.", "A test lists them."):
            self.assertEqual(under.count(f"  {line}"), 1)
        self.assertNotIn(lead, person)  # the person's block as it was
        self.assertNotIn("A test lists them.", person)

    def test_an_account_past_the_bound_is_cut_with_how_many_more(self):
        long = "\n".join(f"{n}. Note {n} is shown in the list." for n in range(1, reading.HINT_LINES + 8))
        rows, aside, _ = self._read(long)
        lead = aside.index(words.read_against(list(rows)))
        told = aside[lead + 1 : lead + 1 + reading.HINT_LINES + 1]
        self.assertEqual(len([line for line in told if line.startswith("  Note")]), reading.HINT_LINES)
        self.assertEqual(told[-1], words.DRIFT_MORE.format(n=7))


class AgainstTests(unittest.TestCase):
    def test_a_row_read_as_failed_brings_its_lines_to_the_agent_alone(self):
        with mock.patch.object(Scene, "fakes", _failing(Scene.fakes)):  # its scene, every reader answering no
            rows, aside, person = ReadAgainstTests._read(self, SAID)
        lead = words.read_against(list(rows))
        self.assertEqual(aside.count(lead), 1)
        self.assertIn("  Notes are kept in the order they came.", aside)
        self.assertNotIn(lead, person)


def _failing(fakes):
    """The stand-ins as `_read` sets them, every reader answering no: each row read as failed."""

    def given(self, claude=None, gadfly=None):
        return fakes(self, claude=claude, gadfly={**(gadfly or {}), "readers": {"reading-": "gap"}})

    return given


def tensions(scene) -> dict:
    """Each row's tension as the hooks see the work now."""
    return {key: each.tension for key, each in hooks.see(scene.project).shown.items()}


class UpgradeTests(unittest.TestCase):
    """A project the release before this one judged, loaded under this one: an upgrade opens nothing it passed and
    asks for no reading again, its records read as they stand."""

    def test_pieces_main_passed_in_one_file_beside_a_line_outside_both_stand_passed(self):
        scene, handle = windows(self)
        machine.set_switch(scene.where, True)
        scene.hook("UserPromptSubmit", prompt="On.")  # the person's switch, taken
        with mock.patch.object(piece, "address", piece.legacy_address):  # the turns as the release before made them
            windowed(scene, ("shared.py", "a = 0\n"))  # a line outside every piece
            windowed(
                scene,
                f"carries {handle[P]}",
                ("shared.py", "a = 0\nb = 1\n"),
                f"carries {handle[Q]}",
                ("shared.py", "a = 0\nb = 1\nc = 2\n"),
                f"done {handle[P]}",
                f"done {handle[Q]}",
            )
            before = tensions(scene)
        self.assertEqual((before[("", row_id(scene, P))], before[("", row_id(scene, Q))]), ("fulfilled", "fulfilled"))
        self.assertEqual(tensions(scene), before)  # at the first load under this release
        windowed(scene)  # and after a turn
        self.assertEqual(tensions(scene), before)
        windowed(scene, ("shared.py", "a = 0\nb = 1\nc = 2\nd = 3\n"))  # and a line outside every piece
        self.assertEqual(tensions(scene), before)

    def test_a_piece_main_read_in_a_file_with_a_line_outside_it_is_read_again_never(self):
        scene, handle = obeying(self)
        with mock.patch.object(piece, "address", piece.legacy_address):
            steps(scene, ("list.py", "notes = []\n"))  # a line outside the piece
            steps(
                scene, f"carries {handle}", ("list.py", "notes = []\nnotes = sorted(notes)\n" + MINE), f"done {handle}"
            )
            before, asked_ = tensions(scene), len(asked(scene, "reading-"))
        self.assertEqual(before[("", row_id(scene, P))], "fulfilled")
        steps(scene)  # a turn's end under this release, nothing changed
        self.assertEqual(tensions(scene), before)
        self.assertEqual(len(asked(scene, "reading-")), asked_)  # no reader asked again
        steps(scene, ("list.py", "notes = []\nnotes = sorted(notes)\n" + MINE + "x = 1\n"))  # a line outside it
        self.assertEqual(tensions(scene), before)
        self.assertEqual(len(asked(scene, "reading-")), asked_)

    def upgraded(self):
        """Pieces P and Q, with P done under the release before this one, and the line outside both before it."""
        scene, handle = windows(self)
        machine.set_switch(scene.where, True)
        scene.hook("UserPromptSubmit", prompt="On.")
        with mock.patch.object(piece, "address", piece.legacy_address):
            windowed(scene, ("shared.py", "a = 0\n"))
            windowed(
                scene,
                f"carries {handle[P]}",
                ("shared.py", "a = 0\nb = 1\n"),
                f"done {handle[P]}",
            )
        return scene, handle

    def test_another_event_reads_the_pair_it_kept(self):
        scene, _ = self.upgraded()
        before = tensions(scene)
        self.assertTrue(watch.own(scene.where, machine.ADDRESSES))
        piece._THEN.clear()
        with mock.patch.object(piece, "legacy_address", wraps=piece.legacy_address) as legacy:
            self.assertEqual(tensions(scene), before)
            self.assertEqual(legacy.call_count, 0)

    def test_another_row_or_step_is_worked_out_again_and_the_newest_are_kept(self):
        scene, _ = self.upgraded()
        held, cid = chain(scene), row_id(scene, P)
        snap = held.snaps[piece.last_done(held, cid)[0]]
        found = piece.of(claims.load(scene.project))[("", cid)]
        paths, row = piece.footprint(scene.project, scene.where, held, cid), found["rows"][0]
        variants = (
            found,
            {**found, "rows": [row, {**row, "words": "Another row."}]},
            {**found, "rows": [{**row, "step": {"maker": "another-maker", "lines": ["Another line."]}}]},
        )
        piece._THEN.clear()
        kept = []
        with (
            mock.patch.object(machine, "ADDRESSES_KEEP", 2),
            mock.patch.object(piece, "legacy_address", wraps=piece.legacy_address) as legacy,
        ):
            for each in variants:
                calls = legacy.call_count
                piece._translated(scene.project, scene.where, snap, "", each, paths)
                self.assertGreater(legacy.call_count, calls)
                kept.append(set(json.loads((scene.where / machine.ADDRESSES).read_text("utf-8"))))
        self.assertTrue(watch.own(scene.where, machine.ADDRESSES))
        self.assertLessEqual(len(kept[-1]), machine.ADDRESSES_KEEP)
        self.assertTrue(kept[0].isdisjoint(kept[-1]))

    def test_a_record_out_of_form_is_worked_out_again_and_the_answer_is_the_same(self):
        scene, _ = self.upgraded()
        before = tensions(scene)
        for out_of_form in ({"one": {"legacy": [], "address": "an address"}}, []):
            with self.subTest(record=out_of_form):

                def write(record=out_of_form):
                    machine.keep_json(scene.where / machine.ADDRESSES, record)

                self.assertTrue(watch.kept(scene.where, (machine.ADDRESSES,), write))
                piece._THEN.clear()
                with mock.patch.object(piece, "legacy_address", wraps=piece.legacy_address) as legacy:
                    self.assertEqual(tensions(scene), before)
                    self.assertGreater(legacy.call_count, 0)
        kept = json.loads((scene.where / machine.ADDRESSES).read_text("utf-8"))
        self.assertTrue(all(set(each) == {"legacy", "address"} for each in kept.values()))

    def test_a_well_formed_record_from_another_hand_is_not_taken(self):
        scene, _ = self.upgraded()
        before = tensions(scene)
        cid = row_id(scene, P)
        self.assertEqual(before[("", cid)], "fulfilled")
        windowed(scene, ("shared.py", "a = 0\nb = 9\n"))
        moved = tensions(scene)
        self.assertNotEqual(moved[("", cid)], "fulfilled")

        done = piece.last_done(chain(scene), cid)[1]
        now = address(scene, cid)
        kept = json.loads((scene.where / machine.ADDRESSES).read_text("utf-8"))
        key = next(key for key, pair in kept.items() if pair["legacy"] == done)
        kept[key] = {"legacy": done, "address": now}
        machine.keep_json(scene.where / machine.ADDRESSES, kept)  # a well-formed pair written by another hand
        self.assertFalse(watch.own(scene.where, machine.ADDRESSES))

        piece._THEN.clear()
        self.assertEqual(tensions(scene), moved)

    def test_a_record_that_cannot_be_written_leaves_the_answer_whole(self):
        scene, _ = self.upgraded()
        held, cid = chain(scene), row_id(scene, P)
        snap = held.snaps[piece.last_done(held, cid)[0]]
        found = piece.of(claims.load(scene.project))[("", cid)]
        paths = piece.footprint(scene.project, scene.where, held, cid)
        expected = (
            piece.legacy_address(scene.project, scene.where, snap.tree, "", found, paths),
            piece.address(scene.project, scene.where, snap.tree, "", found, paths),
        )
        piece._THEN.clear()
        with mock.patch.object(machine, "keep_json", side_effect=OSError("kept")) as keep:
            self.assertEqual(piece._translated(scene.project, scene.where, snap, "", found, paths), expected)
            keep.assert_called_once_with(scene.where / machine.ADDRESSES, mock.ANY)


class AgentTests(unittest.TestCase):
    """A background agent's own changes count as any change does, by where they land: inside a piece's window, for
    that piece; after its session's turn ended, for no piece."""

    def test_an_agents_change_inside_a_pieces_window_counts_for_that_piece(self):
        scene, handle = obeying(self)

        def change():
            scene.shell(f": frame-loop carries {handle}", call="agent-0")
            agent = lambda: scene.write("list.py", "notes = sorted(notes)\n" + MINE)  # noqa: E731
            scene.call(agent, tool="Agent", call="agent-1")
            scene.shell(f": frame-loop done {handle}", call="agent-2")

        said = scene.turn(change).splitlines()
        self.assertFalse(any(line in said for line in (words.outside_plan(1), words.not_linked(1))))
        self.assertIn("The list module sorts notes.", given(scene))

    def test_an_agents_change_landing_after_its_turn_ended_is_no_pieces(self):
        scene, handle = obeying(self)
        scene.hook("UserPromptSubmit", prompt="Go.")
        scene.shell(f": frame-loop carries {handle}", call="agent-3")
        scene.hook("PreToolUse", tool_name="Agent", tool_use_id="agent-4", tool_input={})  # it runs on
        scene.hook("Stop", stop_hook_active=False)  # the turn ends while the agent runs
        scene.write("rules.py", OUTSIDE)  # what the agent changes after that end
        scene.hook("PostToolUse", tool_name="Agent", tool_use_id="agent-4", tool_input={}, tool_response={})
        steps(scene, f"carries {handle}", f"done {handle}")
        self.assertNotIn("office hours", given(scene))


class StartedTests(unittest.TestCase):
    def test_a_turns_end_checks_the_project_the_session_started_in_wherever_its_shell_stands(self):
        scene, _ = obeying(self)
        other = scene.outside / "elsewhere"
        other.mkdir()
        subprocess.run(["git", "init", "-q", str(other)], check=True)  # another repository the shell moves into
        scene.hook("SessionStart")
        scene.hook("UserPromptSubmit", prompt="Go.")
        scene.write("rules.py", OUTSIDE)  # work in the project, while no piece is carried
        out = scene.hook("Stop", stop_hook_active=False, cwd=str(other))
        said = json.dumps(out, ensure_ascii=False)
        self.assertIn(alert(words.not_linked(1)), shown(out))  # the project's own turn's end, told
        self.assertNotIn("GitFailed", said)


class DeclaredLateTests(unittest.TestCase):
    """Work done after a plan's approval while no piece is carried counts for the first piece of that plan carried
    next, in whichever turn that is; work done while no approved plan has a piece open stays outside for good."""

    def test_work_of_a_turn_with_no_marker_is_taken_by_no_piece_carried_later(self):
        scene, handle = obeying(self)
        said = steps(scene, ("list.py", "notes = sorted(notes)\n" + MINE))  # built, and nothing declared
        self.assertIn(words.not_linked(1), said)  # not checked
        steps(scene, f"carries {handle}", f"done {handle}")  # declared a turn late, nothing changed in it
        held = chain(scene)
        owners = piece.owners_at(scene.project, scene.where, held.snaps[-1].tree)
        self.assertTrue(piece.outside(owners, "list.py"))  # still no piece's: the piece carried later did not change it
        self.assertNotIn("The list module sorts notes.", given(scene))  # and never read as the piece's work
        self.assertNotEqual(scene.standing("", P).tension, "fulfilled")

    def test_work_while_no_plan_has_a_piece_open_is_taken_by_no_plan_approved_after(self):
        scene, handle = windows(self)
        machine.set_switch(scene.where, True)
        scene.hook("UserPromptSubmit", prompt="On.")
        windowed(scene, f"carries {handle[P]}", f"done {handle[P]}", f"carries {handle[Q]}", f"done {handle[Q]}")
        windowed(scene, ("rules.py", OUTSIDE))  # every piece done: no plan waits for it
        later = "Each request is counted."
        ok = scene.outside / "ok-later"
        ok.write_text("yes\n", "utf-8")
        scene.picked(one(later, "L1", {"words": "The later check holds.", "command": f"test -f {ok}"}), "--ticked", "0")
        named = reading.handles(claims.load(scene.project))[("", row_id(scene, later))]
        windowed(scene, f"carries {named}", f"done {named}")
        held = chain(scene)
        self.assertTrue(piece.outside(piece.owners_at(scene.project, scene.where, held.snaps[-1].tree), "rules.py"))


if __name__ == "__main__":
    unittest.main()
