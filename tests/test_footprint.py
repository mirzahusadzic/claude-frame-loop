"""A piece's footprint and address, from the chain: the files its turns changed, the turns that declared it or its
end; its address, its rows and those files as they stand, kept with the turn that declares it done; and the turn's end
that tells a piece open again where a later change touched its files, and the files two pieces changed."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import hashlib
import itertools
import shlex
import unittest
from types import SimpleNamespace
from unittest import mock

import link
from scene import STEP, Scene, alert, never_finished, shown
from test_pieces import CHECK, P, one, piece

from frameloop import claims, hooks, machine, proposal, steps, words, work
from frameloop import piece as pieces

Q = "Each note keeps the time it was added."
CID, QID = claims.claim_id("", P), claims.claim_id("", Q)


def row_id(scene, said, place=""):
    frame = claims.load(scene.project).frames[place]
    row = next(each for each in frame["claims"] if each["words"] == said)
    return claims.row_id(place, row)


def handle_for(scene, said, place=""):
    return steps.handles(claims.load(scene.project))[(place, row_id(scene, said, place))]


def approved(test, *more):
    """A scene with the piece P approved at its root, and each piece of `more` after it; the handle of each."""
    scene = Scene(test)
    scene.picked(piece(), "--ticked", "0")
    for n, said in enumerate(more):
        scene.picked(
            one(said, f"Q{n}", {"words": f"The checks of {said}", "command": CHECK["command"]}), "--ticked", "0"
        )
    handles = steps.handles(claims.load(scene.project))
    return scene, {said: handles[("", row_id(scene, said))] for said in (P, *more)}


def work_on(scene, files, *markers):
    """A turn that makes each `carries` marker's shell call, writes each file, then makes each other marker's; what
    its end told the session. A file is written while the pieces it carries are carried, so its lines are theirs."""

    def change():
        ordered = [*(each for each in markers if each.startswith("carries ")), None]
        ordered += [each for each in markers if not each.startswith("carries ")]
        for n, marker in enumerate(ordered):
            if marker is None:
                for path, text in files.items():
                    scene.write(path, text)
            else:
                scene.shell(f": frame-loop {marker}", call=f"marker-{n}-{marker.replace(' ', '-')}")

    return scene.turn(change).splitlines()


def chain(scene):
    return work.chain(scene.project, scene.where)


def footprint(scene, cid=None):
    if cid is None:
        cid = row_id(scene, P)
    return pieces.footprint(scene.project, scene.where, chain(scene), cid)


def address(scene, cid=None):
    if cid is None:
        cid = row_id(scene, P)
    held, tree = chain(scene), claims.load(scene.project)
    found = pieces.of(tree)[("", cid)]
    return pieces.address(scene.project, scene.where, held.snaps[-1].tree, "", found, footprint(scene, cid))


class FootprintTests(unittest.TestCase):
    def test_a_piece_is_its_rows_its_own_first_and_the_commands_that_name_it(self):
        scene, _ = approved(self, Q)
        found = pieces.of(claims.load(scene.project))
        self.assertEqual(sorted(found), sorted([("", row_id(scene, P)), ("", row_id(scene, Q))]))
        self.assertEqual(
            [each["words"] for each in found[("", row_id(scene, P))]["rows"]],
            [P],
        )
        self.assertEqual([each["words"] for each in found[("", row_id(scene, P))]["holds"]], [CHECK["words"]])
        self.assertEqual([each["words"] for each in found[("", row_id(scene, Q))]["rows"]], [Q])
        self.assertEqual(pieces.of(claims.load(Scene(self).project)), {})  # no frame holds no piece

    def test_its_footprint_is_the_files_its_turns_changed_and_the_turn_that_declares_it_done(self):
        scene, handle = approved(self)
        work_on(scene, {"list.py": "notes = sorted(notes)\n"}, f"carries {handle[P]}")
        self.assertEqual(footprint(scene), ["list.py"])
        work_on(scene, {"other.py": "more of it\n"})  # a turn that declares nothing: the carry before stands
        self.assertEqual(footprint(scene), ["list.py", "other.py"])
        work_on(scene, {"empty.py": "print()\n"}, f"done {handle[P]}")  # the turn that ends it is its own too
        self.assertEqual(footprint(scene), ["empty.py", "list.py", "other.py"])
        self.assertEqual(
            pieces.turns(chain(scene), row_id(scene, P)),
            [n for n, snap in enumerate(chain(scene).snaps) if row_id(scene, P) in snap.carries + snap.done],
        )

    def test_a_turn_with_no_prompt_in_the_chain_is_read_from_the_snapshot_before_it(self):
        scene, handle = approved(self)
        work_on(scene, {"list.py": "notes = sorted(notes)\n"}, f"carries {handle[P]}")
        held = chain(scene)
        n = len(held.snaps) - 1
        cut = work.Chain([*held.snaps[:-1], held.snaps[-1]._replace(began="0" * 40)], held.cut, held.lost)
        self.assertEqual(
            pieces.turn_paths(scene.project, scene.where, cut, "0" * 40, held.snaps[n].tree, n), ["list.py"]
        )
        alone = work.Chain([held.snaps[-1]], held.cut, held.lost)  # the first snapshot of a chain: nothing before it
        self.assertEqual(pieces.turn_paths(scene.project, scene.where, alone, "0" * 40, held.snaps[n].tree, 0), [])

    def test_its_address_is_its_rows_and_its_files_as_they_stand(self):
        scene, handle = approved(self)
        work_on(scene, {"list.py": "notes = sorted(notes)\n"}, f"carries {handle[P]}", f"done {handle[P]}")
        first = address(scene)  # done: no work waits for it, so what follows is outside the plan
        work_on(scene, {"other.py": "unrelated\n"})
        self.assertEqual(address(scene), first)  # a file outside its footprint moves nothing
        work_on(scene, {"list.py": "notes = reversed(notes)\n"})
        moved = address(scene)
        self.assertNotEqual(moved, first)
        work_on(scene, {"list.py": "notes = sorted(notes)\n"}, f"carries {handle[P]}")  # made again in its window
        self.assertEqual(address(scene), first)  # the same content under the same question: the same address
        held, tree = chain(scene), claims.load(scene.project)
        found = pieces.of(tree)[("", row_id(scene, P))]
        stepped = {**found, "rows": [{**found["rows"][0], "step": STEP}, *found["rows"][1:]]}
        again = pieces.address(scene.project, scene.where, held.snaps[-1].tree, "", stepped, footprint(scene))
        self.assertNotEqual(again, first)  # a row's step is part of its question

    def test_a_link_in_its_footprint_holds_no_work_of_its_own(self):
        scene, handle = approved(self)
        scene.write("today.md", "today\n")
        scene.write("tomorrow.md", "tomorrow\n")

        def change():
            scene.write("list.py", "notes = sorted(notes)\n")
            link.make(self, scene.project / "notes.md", "today.md")
            scene.shell(f": frame-loop carries {handle[P]}", call="carries")

        scene.turn(change)
        self.assertIn("notes.md", footprint(scene))
        first = address(scene)
        (scene.project / "notes.md").unlink()  # the test's own link, made again to another file
        link.make(self, scene.project / "notes.md", "tomorrow.md")
        self.assertEqual(address(scene), first)  # a link is no work: its work lies where it points

    def test_a_link_made_in_its_window_and_pointed_elsewhere_after_its_done_opens_nothing(self):
        from test_checked import counted, passing

        scene = Scene(self)
        scene.write("one.py", "one = 1\n")
        scene.write("two.py", "two = 2\n")
        handle, _ = counted(scene, on=True)
        passing(scene)
        scene.fakes()
        scene.hook("UserPromptSubmit", prompt="Go.")
        scene.shell(f": frame-loop carries {handle}", call="carry")
        link.make(self, scene.project / "link.py", "one.py")
        scene.shell(f": frame-loop done {handle}", call="done")
        scene.hook("Stop", stop_hook_active=False)
        first = address(scene)
        (scene.project / "link.py").unlink()  # the test's own link, made again to another file
        link.make(self, scene.project / "link.py", "two.py")
        said = scene.turn(lambda: None)
        self.assertNotIn("link.py", said)  # a link is no work of the piece's: its text is where it points
        self.assertEqual(address(scene), first)

    def test_the_turn_that_declares_it_done_keeps_its_address_in_the_chain(self):
        scene, handle = approved(self)
        work_on(scene, {"list.py": "notes = sorted(notes)\n"}, f"carries {handle[P]}", f"done {handle[P]}")
        last = chain(scene).snaps[-1]
        self.assertEqual(dict(last.addresses), {row_id(scene, P): address(scene)})
        self.assertEqual(
            pieces.last_done(chain(scene), row_id(scene, P)), (len(chain(scene).snaps) - 1, address(scene))
        )
        self.assertIsNone(pieces.last_done(chain(scene), QID))

    def test_a_piece_done_is_open_again_where_a_later_change_touches_its_files(self):
        scene, handle = approved(self)
        said = work_on(scene, {"list.py": "notes = sorted(notes)\n"}, f"carries {handle[P]}", f"done {handle[P]}")
        reopened = words.piece_reopened(P, []).split(",")[0]
        self.assertFalse(any(line.startswith(reopened) for line in said))  # done just now
        said = work_on(scene, {"other.py": "unrelated\n"})
        self.assertNotIn(words.piece_reopened(P, ["list.py"]), said)
        said = work_on(scene, {"list.py": "notes = reversed(notes)\n"})  # undeclared, and it touched its file
        self.assertIn(words.piece_reopened(P, ["list.py"]), said)
        said = work_on(scene, {"list.py": "notes = sorted(notes)\n"}, f"carries {handle[P]}")  # as it was when done
        self.assertNotIn(words.piece_reopened(P, ["list.py"]), said)  # the same address

    def test_a_build_output_rebuilt_in_each_pieces_window_opens_no_piece_done_before(self):
        never_finished(self)
        T = "Each note can be found by a word."
        scene, handle = windows(
            self, (T, "T1", "third")
        )  # pieces of their own plans, every command holding, one output all build
        overlap = words.PIECES_OVERLAP.split("{")[0]
        done = []
        for n, said in enumerate((P, Q, T)):  # an edit, then the output built again, a file that is not text
            told = windowed(
                scene,
                f"carries {handle[said]}",
                (f"part{n}.py", f"part = {n}\n"),
                ("paper.bin", f"%PDF {n}\0\n"),
                f"done {handle[said]}",
            )
            for before in done:  # passed on to the piece that built it last: each done before stays where it was
                self.assertNotIn(words.piece_reopened(before, ["paper.bin"]), told)
            self.assertFalse(any(line.startswith(overlap) or "failed" in line for line in told), told)
            done.append(said)
        owners = pieces.owners_at(scene.project, scene.where, chain(scene).snaps[-1].tree)
        self.assertEqual(owners["paper.bin"].by, row_id(scene, T))  # one owner: the window that last changed it
        told = windowed(scene, ("paper.bin", "%PDF by hand\0\n"))  # no piece carried: none opens, told outside
        for said in (P, Q, T):
            self.assertNotIn(words.piece_reopened(said, ["paper.bin"]), told)
        self.assertIn(words.not_linked(1), told)
        told = windowed(scene, f"carries {handle[Q]}", ("paper.bin", "%PDF again\0\n"))
        self.assertIn(words.piece_reopened(Q, ["paper.bin"]), told)  # its own window moved what it left: open again
        self.assertNotIn(words.piece_reopened(P, ["paper.bin"]), told)
        self.assertNotIn(words.piece_reopened(T, ["paper.bin"]), told)

    def test_nothing_is_told_of_pieces_where_there_is_none_or_no_change(self):
        rows = Scene(self)  # no frame, so no piece
        held = chain(rows)
        self.assertEqual(pieces.moved(rows.project, rows.where, claims.load(rows.project), held, ["a.py"]), ([], []))
        scene, _ = approved(self)
        tree = claims.load(scene.project)
        self.assertEqual(pieces.moved(scene.project, scene.where, tree, chain(scene), []), ([], []))
        nothing = work.Chain([], False, False)
        self.assertEqual(pieces.moved(scene.project, scene.where, tree, nothing, ["a.py"]), ([], []))


CALLS = itertools.count()


def windows(test, *more, before=None):
    """A scene with the pieces P and Q approved at its root, and each piece of `more` after them, each checked by a
    command that holds while its file in the folder beside the project stands; the handle of each. The files of
    `before` are committed first, so no window changed their lines."""
    scene = Scene(test)
    for path, text in (before or {}).items():
        scene.write(path, text)
    if before:
        scene.commit()
    for said, ident, which in ((P, "P1", "first"), (Q, "Q1", "second"), *more):
        ok = scene.outside / f"ok-{ident}"
        ok.write_text("yes\n", "utf-8")
        check = {"words": f"The {which} check holds.", "command": f"test -f {shlex.quote(str(ok))}"}
        if len(claims.plans(claims.load(scene.project).frames.get("") or {})) < proposal.OPEN_PLANS:
            scene.picked(one(said, ident, check), "--ticked", "0")
        else:  # a third plan no proposal brings in now: as a frame from before the limit holds one
            older_plan(scene, said, ident, check)
    handles = steps.handles(claims.load(scene.project))
    return scene, {said: handles[("", row_id(scene, said))] for said in (P, Q, *(each[0] for each in more))}


def older_plan(scene, said, ident, check):
    """A plan of one piece and its command written beside the plans in the frame and ticked by hand, as a frame from
    before the limit of `proposal.OPEN_PLANS` holds one."""
    frame, plan = scene.framed(), hashlib.sha256(said.encode("utf-8")).hexdigest()[:16]
    labels = {"layer": "implementation", "role": "implementation", "provenance": "proposed", "status": "proposed"}
    frame["claims"].append(
        {
            "words": said,
            "of": said,
            "narrows": None,
            "owner": "work",
            "step": None,
            "predicts": "fulfilled",
            "state": "open",
            "ledger": {"step": 1, "rests": [], "parts": []},
            "plan": plan,
        }
    )
    frame["holds"].append({**check, "piece": said, "ledger": {"id": ident, **labels, "rests": []}, "plan": plan})
    scene.frame(frame)
    scene.approve("")


def windowed(scene, *steps):
    """A turn of steps in order, as a worker works piece by piece: a file written, as (path, text), or a marker's own
    shell call; what its end told the session, line by line."""

    def change():
        for step in steps:
            if isinstance(step, tuple):
                scene.write(*step)
            else:
                scene.shell(f": frame-loop {step}", call=f"window-{next(CALLS)}")

    return scene.turn(change).splitlines()


def kept(scene, said):
    """The key the chain keeps the result of the piece's command by, at its address now."""
    found = pieces.of(claims.load(scene.project))[("", row_id(scene, said))]
    return claims.digest("checked", claims.hold_tick("", found["holds"][0]), address(scene, row_id(scene, said)))


class WindowTests(unittest.TestCase):
    """A piece's own lines are those its windows changed, from its `carries` to its next marker: a sibling's window
    that changes other lines of a shared file leaves it where it was, and so does a change
    outside every window; a change to its own lines, or a line put between two of them, opens it."""

    def test_a_fix_in_one_pieces_window_opens_no_sibling_whose_lines_it_left(self):
        never_finished(self)
        scene, handle = windows(self)
        windowed(
            scene,
            f"carries {handle[P]}",
            ("shared.py", "a = 1\n"),
            f"done {handle[P]}",
            f"carries {handle[Q]}",
            ("shared.py", "a = 1\nb = 2\n"),
            f"done {handle[Q]}",
        )
        self.assertEqual(
            dict(chain(scene).snaps[-1].owners)["shared.py"],
            ((row_id(scene, P), 1), (row_id(scene, Q), 1)),
        )
        first = address(scene)
        said = windowed(scene, f"carries {handle[Q]}", ("shared.py", "a = 1\nb = 3\n"), f"done {handle[Q]}")
        self.assertNotIn(words.piece_reopened(P, ["shared.py"]), said)
        overlap = words.PIECES_OVERLAP.split("{")[0]
        self.assertFalse(any(line.startswith(overlap) for line in said), said)  # their own lines: no overlap to tell
        self.assertEqual(address(scene), first)
        self.assertIsNone(dict(chain(scene).snaps[-1].checked).get(kept(scene, P)))  # nor does its command run again
        said = windowed(scene, f"carries {handle[Q]}", ("shared.py", "a = 9\nb = 3\n"))
        self.assertIn(words.piece_reopened(P, ["shared.py"]), said)  # its own line, by a step not done: open again

    def test_a_line_put_between_two_of_its_own_opens_it_and_one_beside_them_does_not(self):
        never_finished(self)
        scene, handle = windows(self)
        windowed(scene, f"carries {handle[P]}", ("shared.py", "a = 1\nc = 3\n"), f"done {handle[P]}")
        said = windowed(scene, f"carries {handle[Q]}", ("shared.py", "a = 1\nc = 3\nd = 4\n"), f"done {handle[Q]}")
        self.assertNotIn(words.piece_reopened(P, ["shared.py"]), said)
        said = windowed(
            scene, f"carries {handle[Q]}", ("shared.py", "a = 1\nb = 2\nc = 3\nd = 4\n")
        )  # by a step not done yet
        self.assertIn(words.piece_reopened(P, ["shared.py"]), said)

    def test_a_deletion_in_a_file_no_piece_owns_leaves_each_piece_done_where_it_was(self):
        scene, handle = windows(self, before={"timer.rs": "keep one\nremove me\nkeep two\n"})
        machine.set_switch(scene.where, True)
        scene.hook("UserPromptSubmit", prompt="On.")  # the person's switch, taken: a piece passes on its command
        windowed(
            scene,
            f"carries {handle[P]}",
            ("shared.py", "a = 1\n"),
            ("timer.rs", "keep one\nkeep two\n"),  # a line deleted: what stays is no piece's, as before the turn
            f"done {handle[P]}",
            f"carries {handle[Q]}",
            ("other.py", "b = 2\n"),
            f"done {handle[Q]}",
        )
        for said in (P, Q):  # both done in the turn, its every file in their footprints
            with self.subTest(said=said):
                cid = row_id(scene, said)
                self.assertIn("timer.rs", footprint(scene, cid))
                self.assertEqual(address(scene, cid), pieces.last_done(chain(scene), cid)[1])
                self.assertEqual(scene.standing("", said).tension, "fulfilled")
        scene.hook("UserPromptSubmit", prompt="Go on.")  # the next prompt reads the owners back from the chain
        for said in (P, Q):
            with self.subTest(said=said, at="prompt"):
                self.assertEqual(scene.standing("", said).tension, "fulfilled")
        turn = next(snap for snap in reversed(chain(scene).snaps) if snap.kind == "turn")
        self.assertEqual(dict(turn.owners).get("timer.rs"), ((None, 2),))  # kept, so it reads back as it was left

    def test_a_change_outside_every_window_opens_only_the_piece_whose_own_lines_it_touches(self):
        never_finished(self)
        scene, handle = windows(self)
        windowed(
            scene,
            f"carries {handle[P]}",
            ("shared.py", "a = 1\n"),
            f"done {handle[P]}",
            f"carries {handle[Q]}",
            ("shared.py", "a = 1\nb = 2\n"),
            f"done {handle[Q]}",
        )
        first = {said: address(scene, row_id(scene, said)) for said in (P, Q)}
        said = windowed(scene, ("shared.py", "# notes\na = 1\nb = 2\n"))  # no piece's window, and no piece's line
        self.assertFalse(any(words.BLOCK_REOPENED.split("{")[0] in line for line in said), said)
        self.assertEqual({said: address(scene, row_id(scene, said)) for said in (P, Q)}, first)
        self.assertEqual([dict(chain(scene).snaps[-1].checked).get(kept(scene, said)) for said in (P, Q)], [None] * 2)
        said = windowed(scene, ("shared.py", "# notes\na = 1\nb = 5\n"))  # Q's own line, in no piece's window
        self.assertNotIn(words.piece_reopened(P, ["shared.py"]), said)
        self.assertIn(words.piece_reopened(Q, ["shared.py"]), said)

    def test_a_sibling_whose_plan_has_ended_is_not_tested_again(self):
        scene, handle = windows(self)
        windowed(
            scene,
            f"carries {handle[P]}",
            ("shared.py", "a = 1\n"),
            f"done {handle[P]}",
            f"carries {handle[Q]}",
            ("shared.py", "a = 1\nb = 2\n"),
            f"done {handle[Q]}",
        )
        (scene.outside / "ok-P1").unlink()  # P's check no longer holds, though nothing of its own changed
        windowed(scene, f"carries {handle[Q]}", ("shared.py", "a = 1\nb = 3\n"), f"done {handle[Q]}")
        self.assertIsNone(dict(chain(scene).snaps[-1].checked).get(kept(scene, P)))
        self.assertEqual(address(scene, row_id(scene, P)), pieces.last_done(chain(scene), row_id(scene, P))[1])

    def test_a_marker_refused_or_of_another_kind_bounds_no_window(self):
        scene, handle = windows(self)
        project, where, session = scene.project, scene.where, scene.session
        self.assertEqual(hooks._window(project, where, session, "examine", "noted"), {})
        self.assertEqual(hooks._window(project, where, session, "carries", "noted"), {})  # none noted yet
        scene.shell(f": frame-loop carries {handle[P]}", call="window-carries")
        self.assertEqual(hooks._window(project, where, session, "carries", "refused"), {})
        noted = words.carries_noted(P)
        with mock.patch.object(work, "snapshot", side_effect=work.GitFailed):
            self.assertEqual(hooks._window(project, where, session, "carries", noted), {})
        self.assertEqual(hooks._window(project, where, session, "carries", noted)["claim"], row_id(scene, P))


class ReplacedTests(unittest.TestCase):
    """A file held whole that another piece's window replaces leaves each passed piece that held it where it was, so
    none opens and none is read again: the turn's end tells the person and the session how many of each."""

    def test_a_file_held_whole_replaced_in_another_window_is_told_and_opens_no_passed_piece(self):
        self.assertEqual(words.whole_replaced(1, 15), "frame-loop · 1 file replaced · 15 passed steps not read again")
        self.assertEqual(words.whole_replaced(2, 1), "frame-loop · 2 files replaced · 1 passed step not read again")
        scene, handle = windows(self)
        machine.set_switch(scene.where, True)
        scene.hook("UserPromptSubmit", prompt="On.")  # the person's switch, taken
        windowed(scene, f"carries {handle[P]}", ("paper.bin", "%PDF 0\0\n"), f"done {handle[P]}")
        self.assertEqual(scene.standing("", P).tension, "fulfilled")  # passed on its command, the file held whole
        scene.hook("UserPromptSubmit", prompt="Build it again.")
        scene.shell(f": frame-loop carries {handle[Q]}", call="replace-carries")
        scene.write("paper.bin", "%PDF 1\0\n")  # the second piece's window replaces it
        out = scene.hook("Stop", stop_hook_active=False)
        turn = [row for row in machine.logged(scene.where) if row.get("event") == "turn"][-1]
        line = words.whole_replaced(1, 1)
        self.assertIn(alert(line), shown(out).splitlines())  # the person's block, under its tasks
        self.assertIn(line, turn["said"].splitlines())  # and the session's
        self.assertNotIn(words.piece_reopened(P, ["paper.bin"]), turn["said"].splitlines())
        self.assertEqual(scene.standing("", P).tension, "fulfilled")  # not opened


class OwnersTests(unittest.TestCase):
    """The owner of each line, followed from snapshot to snapshot and kept by the chain in its form."""

    def test_a_file_is_read_by_its_lines_only_where_it_is_text_within_its_bound(self):
        scene, handle = windows(self)
        windowed(scene, ("text.py", "a = 1\n"), ("nul.bin", "a\0b\n"), ("bad.bin", ""))
        (scene.project / "bad.bin").write_bytes(b"\xff\xfe")
        windowed(scene, ("big.py", "x" * 64 + "\n"))
        tree = chain(scene).snaps[-1].tree
        read = lambda path: work.lines(scene.project, scene.where, tree, path)  # noqa: E731
        self.assertEqual(read("text.py"), ["a = 1\n"])
        self.assertEqual(read("absent.py"), [])
        self.assertEqual((read("nul.bin"), read("bad.bin")), (work.UNREAD, work.UNREAD))
        with mock.patch.object(work, "TEXT_BYTES", 8):
            self.assertEqual(read("big.py"), work.UNREAD)
        with mock.patch.object(work, "git", side_effect=["5\n", None]):
            self.assertEqual(read("text.py"), work.UNREAD)  # its size known, its bytes not read

    def test_the_chain_keeps_owners_only_in_their_form(self):
        self.assertIsNone(work._owners(None))
        self.assertEqual(work._owners({"a.py": work.UNREAD}), (("a.py", work.UNREAD),))
        self.assertEqual(work._owners({"a.py": [["x", 2], [None, 1]]}), (("a.py", (("x", 2), (None, 1))),))
        for bad in ([["x", 0]], [["x", True]], [[1, 2]], [["x"]], "runs"):
            with self.subTest(bad=bad):
                self.assertIsNone(work._owners({"a.py": bad}))
        self.assertEqual(  # lines no window changed are kept too, so they read back as no piece's, never not known
            pieces.stored({"a.py": [None, None], "b.py": work.UNREAD, "c.py": []}),
            {"a.py": [[None, 2]], "b.py": work.UNREAD},
        )

    def test_a_file_held_whole_is_kept_in_its_form_and_is_its_one_owners(self):
        whole = work.Whole("x", (("w", None), ("x", "o")))
        kept = {"a.pdf": {"by": "x", "left": [["x", "o"], ["w", None]]}}
        self.assertEqual(work._owners(kept), (("a.pdf", whole),))
        self.assertEqual(work._owners(pieces.stored({"a.pdf": whole})), (("a.pdf", whole),))
        for bad in (
            {"by": "x"},
            {"by": 1, "left": []},
            {"by": "x", "left": "o"},
            {"by": "x", "left": [["x"]]},
            {"by": "x", "left": [[1, "o"]]},
            {"by": "x", "left": [["x", 2]]},
            {"by": "x", "left": [["x", "o"], ["x", "p"]]},
            {"by": "x", "left": [], "more": 1},
        ):
            with self.subTest(bad=bad):
                self.assertIsNone(work._owners({"a.pdf": bad}))
        self.assertEqual(work._owners({"a.pdf": {"by": None, "left": []}}), (("a.pdf", work.Whole(None, ())),))
        self.assertTrue(pieces.owned(work.Whole("x")))  # a piece's window changed it last
        self.assertFalse(pieces.owned(work.Whole(pieces.UNSAID, (("x", "o"),))))
        self.assertFalse(pieces.owned(work.Whole(None)))
        self.assertTrue(pieces.outside({"a.pdf": work.Whole(pieces.UNSAID)}, "a.pdf"))
        self.assertFalse(pieces.outside({"a.pdf": work.Whole("x")}, "a.pdf"))
        held = {"a.pdf": work.Whole(CID), "b.pdf": work.Whole("x", ((CID, "o"),)), "c.py": [CID], "d.py": ["x"]}
        held = pieces.Owners(held)
        cut = work.Cut(0, 0, CID, True, "tree", 0, 1, "s")
        held.taken = {"f.py": (cut._replace(by="x"),), "g.py": (cut,), "h.py": (cut._replace(alone=False, said=""),)}
        paths = ["a.pdf", "b.pdf", "c.py", "d.py", "e.py", "f.py", "g.py", "h.py"]
        mine = ["a.pdf", "c.py", "e.py", "g.py", "h.py"]  # gone: whose window took it, its own where none did
        self.assertEqual(pieces._own(held, CID, paths), mine)
        self.assertEqual(pieces._whole(held, CID, ["a.pdf", "b.pdf"]), [])  # its owner known: no overlap to tell
        self.assertEqual(pieces._tags(held, "a.pdf", ["%PDF\n"]), work.UNREAD)  # the change's whole, for a reading
        self.assertEqual(pieces._passed(None, pieces.UNSAID, "o"), work.Whole(pieces.UNSAID, ()))  # a new file
        self.assertEqual(pieces._passed(None, "y", "o", "w"), work.Whole("y", ((work.UNREAD, "w"), ("y", "o"))))
        self.assertEqual(pieces._passed(["x"], "y", "o", "w"), work.Whole("y", (("y", "o"),)))  # its lines' owners
        self.assertEqual(
            pieces._passed(work.Whole("x", (("x", "o"),)), "y", "p"), work.Whole("y", (("x", "o"), ("y", "p")))
        )

    def test_owners_are_followed_through_a_change_each_path_on_its_own(self):
        scene, _ = windows(self)
        windowed(scene, ("keep.py", "a\n"), ("gone.py", "a\n"), ("odd.py", "a\n"), ("big.py", "a\n"))
        before = chain(scene).snaps[-1].tree
        (scene.project / "gone.py").unlink()
        windowed(scene, ("keep.py", "a\nb\n"), ("odd.py", "a\nb\n"), ("big.py", "a\nb\n"), ("new.py", "n\n"))
        after = chain(scene).snaps[-1].tree
        start = pieces.Owners({"keep.py": ["x"], "gone.py": ["x"], "odd.py": ["x", "x"], "big.py": work.UNREAD})
        found = pieces._follow(scene.project, scene.where, start, before, after, "y")
        self.assertEqual(found["keep.py"], ["x", "y"])
        self.assertNotIn("gone.py", found)
        objects = work.trees(scene.project, scene.where, after, ["odd.py", "big.py"])
        was = work.trees(scene.project, scene.where, before, ["big.py"])["big.py"]
        self.assertEqual(found["odd.py"], work.Whole("y", (("y", objects["odd.py"]),)))  # out of step: whole, y's
        self.assertEqual(found["big.py"], work.Whole("y", ((work.UNREAD, was), ("y", objects["big.py"]))))
        back = pieces._follow(scene.project, scene.where, found, after, before, pieces.UNSAID)
        self.assertEqual(back["big.py"], work.Whole(pieces.UNSAID, found["big.py"].left))  # what each left, kept
        self.assertEqual(found["new.py"], ["y"])
        self.assertEqual(pieces._follow(scene.project, scene.where, start, after, after, "y"), start)

    def test_owners_past_a_tree_gone_from_the_store_are_no_longer_followed(self):
        scene, _ = windows(self)
        windowed(scene, ("keep.py", "a\n"))
        after = chain(scene).snaps[-1].tree
        start = pieces.Owners({"keep.py": ["x"], "other.py": ["x", "x"]})
        found = pieces._follow(scene.project, scene.where, start, "e" * 40, after, "y")  # as when the chain began again
        self.assertEqual(found, {"keep.py": work.UNREAD, "other.py": work.UNREAD})  # a turn's end goes on, unfollowed

    def test_owners_come_from_the_newest_turns_end_that_kept_any(self):
        scene, handle = windows(self)
        self.assertIsNone(pieces.owners_at(scene.project, scene.where, "0" * 40))  # no turn's end kept any
        self.assertEqual(pieces._kept_owners(work.Chain([], False, False), 0), (None, {}))
        prompt = work.Snap("c" * 40, "t" * 40, "prompt", "s", None, ())
        self.assertEqual(pieces._kept_owners(work.Chain([prompt], False, False), 1), ("t" * 40, {}))
        old = prompt._replace(kind="turn", tree="u" * 40)  # a turn's end of a release that kept no owners
        self.assertEqual(pieces._kept_owners(work.Chain([prompt, old], False, False), 2), ("u" * 40, {}))
        no_chain = work.Chain([], False, False)
        self.assertEqual(pieces.turn_owners(scene.project, scene.where, no_chain, [], "s", "t"), ({}, frozenset()))
        windowed(scene, f"carries {handle[P]}", ("shared.py", "a = 1\n"), f"done {handle[P]}")
        tree = chain(scene).snaps[-1].tree
        here = pieces.owners_at(scene.project, scene.where, tree)
        self.assertEqual(here["shared.py"], [row_id(scene, P)])
        self.assertIs(pieces.owners_at(scene.project, scene.where, tree), here)  # asked once a process
        scene.write("shared.py", "a = 2\n")  # by another hand since: no piece's line
        now = work.snapshot(scene.project, scene.where)
        self.assertEqual(pieces.owners_at(scene.project, scene.where, now)["shared.py"], [pieces.UNSAID])

    def test_a_path_not_followed_is_its_object_in_the_address(self):
        scene, handle = windows(self)
        windowed(scene, f"carries {handle[P]}", ("shared.py", "a = 1\n"), ("other.py", "b\n"), f"done {handle[P]}")
        held, tree = chain(scene), claims.load(scene.project)
        found, now = pieces.of(tree)[("", row_id(scene, P))], held.snaps[-1].tree
        prints = footprint(scene)
        owners = pieces.owners_at(scene.project, scene.where, now)

        def with_other(tags):
            return pieces.Owners({**owners, "other.py": tags})

        not_known = pieces.Owners(dict.fromkeys(owners, work.UNREAD))
        lined = pieces.address(scene.project, scene.where, now, "", found, prints, owners)
        whole = pieces.address(scene.project, scene.where, now, "", found, prints, pieces.Owners())  # no line
        self.assertNotEqual(lined, whole)
        unread = pieces.address(scene.project, scene.where, now, "", found, prints, with_other(work.UNREAD))
        self.assertNotEqual(unread, lined)
        short = pieces.address(scene.project, scene.where, now, "", found, prints, with_other(["x", "y"]))
        self.assertEqual(short, unread)  # out of step with the file: its object, as a path not followed
        cid, there = row_id(scene, P), work.trees(scene.project, scene.where, now, ["other.py"])["other.py"]
        passed = with_other(work.Whole("x", ((cid, there), ("x", "o"))))
        self.assertEqual(pieces.address(scene.project, scene.where, now, "", found, prints, passed), unread)  # as left
        never = with_other(work.Whole("x", (("x", "o"),)))
        none = pieces.address(scene.project, scene.where, now, "", found, prints, with_other(["x"]))
        self.assertEqual(pieces.address(scene.project, scene.where, now, "", found, prints, never), none)
        self.assertEqual(
            pieces.legacy_address(scene.project, scene.where, now, "", found, prints, passed),
            pieces.legacy_address(scene.project, scene.where, now, "", found, prints, with_other(work.UNREAD)),
        )  # the release before held it whole by no owner
        with mock.patch.object(work, "lines", return_value=work.UNREAD):
            self.assertEqual(
                pieces.address(scene.project, scene.where, now, "", found, prints, owners),
                pieces.address(scene.project, scene.where, now, "", found, prints, not_known),
            )
        self.assertEqual(pieces._texts(["a\n", "b\n", "c\n"], [CID, "x", CID], CID), ["a\n", "c\n"])
        self.assertEqual(pieces._whole(None, CID, ["a.py", "b.py"]), ["a.py", "b.py"])  # owning no line: whole
        self.assertEqual(pieces._whole({"a.py": [CID], "b.py": work.UNREAD}, CID, ["a.py", "b.py"]), ["b.py"])

    def test_a_file_held_with_no_owner_known_opens_none_of_its_holders_at_its_next_change(self):
        scene, handle = windows(self)
        windowed(scene, f"carries {handle[P]}", ("paper.bin", "%PDF 0\0\n"), f"done {handle[P]}")
        held, tree = chain(scene), claims.load(scene.project)
        found, before = pieces.of(tree)[("", row_id(scene, P))], held.snaps[-1].tree
        prints = footprint(scene)
        kept = pieces.owners_at(scene.project, scene.where, before)
        earlier = pieces.Owners({**kept, "paper.bin": work.UNREAD})  # as main kept it
        then = pieces.address(scene.project, scene.where, before, "", found, prints, earlier)
        windowed(scene, f"carries {handle[Q]}", ("paper.bin", "%PDF 1\0\n"))
        after = chain(scene).snaps[-1].tree
        now = pieces._follow(scene.project, scene.where, earlier, before, after, row_id(scene, Q))
        self.assertEqual(now["paper.bin"].by, row_id(scene, Q))
        self.assertEqual(pieces.address(scene.project, scene.where, after, "", found, prints, now), then)

    def test_a_piece_unmoved_with_no_command_or_done_now_is_not_run_again(self):
        scene, handle = windows(self)
        windowed(scene, f"carries {handle[P]}", ("shared.py", "a = 1\n"), f"done {handle[P]}")
        held, tree = chain(scene), claims.load(scene.project)
        now = held.snaps[-1].tree
        owners = pieces.owners_at(scene.project, scene.where, now)
        args = (scene.project, scene.where, tree, held, ["shared.py"], now, owners)
        self.assertEqual(
            pieces.unmoved(*args, {}), {row_id(scene, P): dict(held.snaps[-1].addresses)[row_id(scene, P)]}
        )
        self.assertEqual(pieces.unmoved(*args, {("", row_id(scene, P)): P}), {})  # done again now: run as any done
        bare = {**pieces.of(tree)[("", row_id(scene, P))], "holds": []}
        with mock.patch.object(pieces, "of", return_value={("", row_id(scene, P)): bare}):
            self.assertEqual(pieces.unmoved(*args, {}), {})


class MissingOwnersTests(unittest.TestCase):
    def test_a_chain_with_no_owners_gives_a_piece_all_its_work(self):
        scene = Scene(self)
        with (
            mock.patch.object(pieces, "owners_at", return_value=None),
            mock.patch.object(pieces, "footprint", return_value=[]),
        ):
            self.assertIsNone(pieces.own_paths(scene.project, scene.where, object(), CID, "tree"))
        self.assertEqual(pieces._own(None, CID, ["a.py"]), ["a.py"])
        held = SimpleNamespace(snaps=[SimpleNamespace(tree="before"), SimpleNamespace(tree="after", owners=None)])
        self.assertEqual(
            pieces.own_step(scene.project, scene.where, held, 0, 1, frozenset(), frozenset({CID})), ("before", "after")
        )

    def test_a_path_gone_from_a_turn_is_taken_out_of_its_step(self):
        scene = Scene(self)
        kept = {"carries": (CID,), "done": (), "owners": {}, "windows": None}  # as an earlier release kept a turn
        kept.update(began=None, adopted=())
        first, last = SimpleNamespace(kind="prompt", tree="before"), SimpleNamespace(kind="turn", tree="after", **kept)
        held = SimpleNamespace(snaps=[first, last], index=lambda commit: None)
        with (
            mock.patch.object(pieces, "owners_of", return_value={}),
            mock.patch.object(pieces, "_tags", return_value=[CID]),
            mock.patch.object(pieces, "_mine", return_value=(["one\n"], [])),
            mock.patch.object(work, "entries", side_effect=[{"gone.py": ("100644", "old")}, {}]),
            mock.patch.object(work, "lines", side_effect=[["one\n"], []]),
            mock.patch.object(work, "rewritten", return_value="made"),
        ):
            self.assertEqual(
                pieces.own_step(scene.project, scene.where, held, 0, 1, frozenset({"gone.py"}), frozenset({CID})),
                ("made", "made"),
            )


if __name__ == "__main__":
    unittest.main()
