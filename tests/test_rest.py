"""At rest: a row of a piece stands with its piece. It passes where its piece is done, checked and judged at the
address it has now, and the frame rests once every row does; a later change to the piece's files opens it again, a
command of a piece that fails opens that piece alone, and a piece open again is a row of the person's block."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import shlex
import types
import unittest

from scene import STEP, Scene, by_command, declared, entry, lay, on_item, shown
from test_footprint import work_on
from test_judged import SAID, judging
from test_pieces import P, R, S

from frameloop import claims, hooks, machine, reading, recoil, words
from frameloop.now import Spent


def row_id(scene, said, place=""):
    frame = claims.load(scene.project).frames[place]
    row = next(each for each in frame["claims"] if each["words"] == said)
    return claims.row_id(place, row)


def handle_for(scene, said, place=""):
    return reading.handles(claims.load(scene.project))[(place, row_id(scene, said, place))]


def plan_of(scene, said, place=""):
    frame = claims.load(scene.project).frames[place]
    row = next(each for each in frame["claims"] if each["words"] == said)
    return claims.plan_of(row)


Q = "Each note keeps the time it was added."
TASK_ONE, TASK_TWO = "Notes keep their order.", "Each note shows when it was added."
ROWS = (P,)  # the piece's own row: its parts are its lines, no rows of their own


def tensions(scene, said=ROWS):
    return [scene.standing("", each, plan_of(scene, each)).tension for each in said]


def second(scene, passes=True):
    """A second piece Q, a part of its own to read and one command that holds where `passes`; its handle."""
    ok = shlex.quote(str(scene.outside / ("q-pass" if passes else "q-never")))
    if passes:
        (scene.outside / "q-pass").write_text("yes\n", "utf-8")
    items = [
        entry("Q2", "Each note shows the time it was added."),
        entry("Q1", "The time tests pass.", by_command("Run them.", f"test -f {ok}")),
    ]
    ident = scene.propose(lay(items, [(Q, ["Q2", "Q1"])]))["id"]
    code, said = scene.approving(ident, "--ticked", "0")
    assert code == 0, said
    return handle_for(scene, Q)


class RestTests(unittest.TestCase):
    def test_a_piece_done_checked_and_judged_passes_and_the_frame_rests(self):
        scene, handle = judging(self)
        said = work_on(scene, {"list.py": "notes = sorted(notes)\n"}, f"carries {handle}")
        self.assertEqual(tensions(scene), ["unread"])
        self.assertIn(words.not_read("undone", 1), said[0].split(words.SEP))  # it waits for its done
        said = work_on(scene, {}, f"done {handle}")
        self.assertEqual(tensions(scene), ["fulfilled"])
        self.assertEqual(machine.live(scene.where, scene.session)["tension"]["fulfilled"], 1)
        self.assertTrue(
            recoil.ready(*(lambda s: (s.tree, s.ticks, s.shown, s.sets, s.failing))(hooks.see(scene.project)))
        )
        said = work_on(scene, {"other.py": "unrelated\n"})  # undeclared, and not its files: it stays passed
        self.assertEqual(tensions(scene), ["fulfilled"])
        self.assertIn(words.outside_plan(1), said)
        work_on(scene, {"more.py": "more\n"}, f"carries {handle}")  # more work of its own: open again, to be done
        self.assertEqual(tensions(scene), ["opened"])
        work_on(scene, {}, f"done {handle}")
        self.assertEqual(tensions(scene), ["fulfilled"])
        work_on(scene, {"list.py": "notes = reversed(notes)\n"})  # its file: open again
        self.assertEqual(tensions(scene), ["opened"])
        self.assertEqual(machine.live(scene.where, scene.session)["flags"]["opened"], 1)

    def test_a_command_that_fails_opens_its_own_piece_and_no_other(self):
        scene, handle = judging(self)
        other = second(scene, passes=False)
        work_on(scene, {"list.py": "notes = sorted(notes)\n"}, f"carries {handle}", f"done {handle}")
        work_on(scene, {"time.py": "added = now()\n"}, f"carries {other}", f"done {other}")
        self.assertEqual(tensions(scene), ["fulfilled"])  # the other piece's failure is its own
        self.assertEqual(tensions(scene, (Q,)), ["open"])
        self.assertEqual(machine.live(scene.where, scene.session)["flags"]["failing"], 1)

    def test_a_piece_open_again_is_a_row_of_the_persons_block(self):
        scene, handle = judging(self)
        other = second(scene)
        work_on(scene, {"list.py": "notes = sorted(notes)\n"}, f"carries {handle}", f"done {handle}")
        scene.hook("UserPromptSubmit", prompt="Made up.")
        scene.shell(f": frame-loop carries {other}", call="q-0")
        scene.write("list.py", "notes = sorted(notes, key=added)\n")
        scene.shell(f": frame-loop done {other}", call="q-1")
        person = shown(scene.hook("Stop", stop_hook_active=False)).splitlines()
        row = next(line for line in person if P in line)
        self.assertTrue(
            row.endswith(f"{words.BLOCK_EXTRA_TASK.format(n=1, words=P)}{words.SEP}{words.STATE_OPEN_AGAIN}")
        )
        self.assertTrue(row.lstrip().startswith(f"· {words.OPEN}"), row)  # on its task's line, an extra's own
        self.assertNotIn(words.piece_reopened(P, ["list.py"]), person)  # a row, not a sentence under the block
        turn = [row for row in machine.logged(scene.where) if row.get("event") == "turn"][-1]
        self.assertIn(words.piece_reopened(P, ["list.py"]), turn["said"])  # the session is told it in full

    def test_the_block_tells_each_task_on_one_line_and_under_it_each_row_that_did_not_hold(self):
        spent = Spent(seconds=100, writer=0, records=3, tokens=None)
        export = [("gap", "An export writes one file a note."), ("reopened", "Notes leave as files.")]
        tasks = [
            (1, False, "Notes come in order.", "rests", None, []),
            (2, False, "Notes export.", "failed", None, export),
            (3, False, "Notes are searched.", "doubt", None, [("doubt", "A search finds a word.")]),
            (4, False, "Notes are shared.", "open", None, []),
            (5, False, "Notes are tagged.", "rest", None, []),
        ]
        block = words.pieces_block(spent, tasks, read=True, held_open=True).splitlines()
        counted = "2 of 5 tasks settled · 1 passed · 1 closed by you"  # passed, never the closed
        self.assertEqual(block[0], words.SEP.join(["frame-loop", counted, words.duration(100), words.spend(spent)]))
        marks = [line.lstrip()[:1] for line in block[1:-1]]
        self.assertEqual(marks, ["✓", "✗", "✗", "~", "?", "?", "·", "–"])  # every state by its mark and its word
        self.assertTrue(block[3].strip().endswith("An export writes one file a note."), block[3])  # under its task
        self.assertTrue(block[2].endswith(words.BLOCK_TASK.format(n=2, words="Notes export.")), block[2])
        self.assertEqual(block[-1], words.BLOCK_GOES_ON)  # a turn held open says so, last
        self.assertNotIn(words.BLOCK_GOES_ON, words.pieces_block(spent, tasks))
        self.assertEqual(words.pieces_block(spent, tasks).splitlines()[0], f"frame-loop · {counted}")

    def test_a_closed_task_is_one_line_and_what_else_is_told_stands_under_the_tasks_without_the_name(self):
        """What the person read before: a closed task with its rows still under it, and an alert with the name in it."""
        spent = Spent(seconds=3, writer=0, records=0, tokens=None)
        tasks = [
            (1, False, "The marker file exists.", "rest", None, [("failed", "A marker sits in the folder.")]),
            (2, False, "Notes are listed.", "failed", None, [("gap", "The list is sorted.")]),
        ]
        block = words.pieces_block(spent, tasks, held_open=True)
        told = words.alerted(block, [words.outside_plan(1)]).splitlines()
        self.assertEqual(len([line for line in told if "The marker file exists." in line]), 1)
        self.assertNotIn("A marker sits in the folder.", "\n".join(told))  # closed by the person: nothing under it
        self.assertIn("The list is sorted.", "\n".join(told))  # under a task still open, what did not hold
        self.assertEqual([line for line in told if line.lstrip().startswith(words.BLOCK_NAME)], told[:1])  # once
        self.assertEqual(told[-2:], [f"  {words.outside_plan(1).split(words.SEP, 1)[1]}", words.BLOCK_GOES_ON])
        listed = words.pieces_block(spent, tasks, listed={2}).splitlines()
        self.assertTrue(listed[0].endswith("1 of 2 tasks settled · 1 closed by you"), listed[0])  # the head counts all
        self.assertFalse(any("The marker file exists." in line for line in listed))  # the list, those listed alone
        self.assertEqual(words.alerted(told[0], ["No name before it."]), f"{told[0]}\n  No name before it.")

    def test_where_the_person_closed_any_task_the_head_leads_with_those_settled_then_each_part_once(self):
        spent = Spent(seconds=3, writer=0, records=0, tokens=None)
        again = [("reopened", "The clock tells UTC when asked.")]

        def task(n, state, under=()):
            return (n, False, f"Task {n} holds.", state, None, list(under))

        for tasks, head in (
            (
                [*(task(n, "rests") for n in range(1, 5)), *(task(n, "rest") for n in range(5, 9))],
                "8 of 8 tasks settled · 4 passed · 4 closed by you",
            ),
            (
                [task(1, "rests"), task(2, "failed"), task(3, "rest")],
                "2 of 3 tasks settled · 1 passed · 1 closed by you",
            ),
            ([task(1, "failed"), task(2, "rest")], "1 of 2 tasks settled · 1 closed by you"),  # no naught passed
            (
                [task(1, "open", again), task(2, "open", again), task(3, "rest")],
                "1 of 3 tasks settled · 1 closed by you · 2 tasks open again",
            ),
            (
                [task(1, "off"), task(2, "rest")],
                "1 of 2 tasks settled · 1 closed by you · 1 task open · the check is off",
            ),
            ([task(1, "rests"), task(2, "open"), task(3, "open")], "1 of 3 tasks passed"),  # none closed: as before
        ):
            with self.subTest(head=head):
                self.assertEqual(words.pieces_block(spent, tasks).splitlines()[0], f"frame-loop · {head}")

    def test_where_none_passed_and_none_failed_the_head_says_what_is_open(self):
        spent = Spent(seconds=3, writer=0, records=0, tokens=None)
        again = [("reopened", "The clock tells UTC when asked.")]
        head = {
            "open again": [(1, False, "The clock prints UTC.", "open", None, again)],
            "open": [(1, False, "The clock prints UTC.", "open", None, [("undone", "The clock tells UTC.")])],
            "some open": [
                (1, False, "The clock prints UTC.", "open", None, again),
                (2, False, "The clock prints local time.", "off", None, []),
            ],
            "one failed": [
                (1, False, "The clock prints UTC.", "open", None, again),
                (2, False, "The clock prints local time.", "failed", None, [("gap", "It prints the zone.")]),
            ],
        }
        said = {name: words.pieces_block(spent, tasks).splitlines()[0] for name, tasks in head.items()}
        self.assertEqual(
            said,
            {
                "open again": "frame-loop · 1 task open again",  # opened again after its done: no failure
                "open": "frame-loop · 1 task open",
                "some open": "frame-loop · 2 tasks open · the check is off",  # a skipped one is open, as the band says
                "one failed": "frame-loop · none of 2 tasks passed",  # a failure keeps the count of what passed
            },
        )
        held = words.pieces_block(spent, head["open again"], held_open=True).splitlines()
        self.assertEqual(held[-1], "Claude goes on with these.")  # one closing line for every state

    def test_a_task_failed_or_not_sure_at_a_turns_end_says_the_persons_way_on_where_the_turn_ends_on_it(self):
        spent = Spent(seconds=3, writer=0, records=0, tokens=None)
        tasks = [
            (1, False, "The clock prints UTC.", "rests", None, []),
            (2, False, "The new flag has a test.", "doubt", None, []),
            (3, False, "The clock prints the zone.", "failed", None, [("gap", "It names the zone.")]),
            (4, False, "The clock prints local time.", "open", None, []),
        ]
        ended = words.pieces_block(spent, tasks).splitlines()
        ways = [line for line in ended if line.endswith(f"{words.SEP}ask Claude to fix it or close it")]
        self.assertEqual(len(ways), 2, ended)  # the task not sure and the one failed, on their own lines
        self.assertTrue(ways[0].endswith("The new flag has a test. · ask Claude to fix it or close it"), ways[0])
        held = words.pieces_block(spent, tasks, held_open=True)
        self.assertNotIn(words.BLOCK_SETTLE, held)  # Claude goes on with them: the person has nothing to do yet

    def test_the_persons_block_tells_each_task_and_under_it_each_piece_whose_check_failed(self):
        scene = Scene(self)
        scene.write("README.md", "A list of notes.\n")
        never = shlex.quote(str(scene.outside / "never"))
        items = [
            declared("UP1", TASK_ONE),
            declared("UP2", TASK_TWO),
            entry("R", R, rests=[on_item("UP1")]),
            entry("C", "The list tests pass.", by_command("Run them.", "true")),
            entry("Q2", "Each note shows the time it was added.", rests=[on_item("UP1"), on_item("UP2")]),
            entry("Q1", "The time tests pass.", by_command("Run them.", f"test -f {never}")),
        ]
        ident = scene.propose(lay(items, [(P, ["R", "C"]), (Q, ["Q2", "Q1"])]))["id"]
        code, said = scene.approving(ident, "--ticked", "0,1,2,3")
        self.assertEqual(code, 0, said)
        machine.set_switch(scene.where, True)
        scene.fakes(claude={"result": SAID}, gadfly={"readers": {"reading-": "rests"}})
        handles = reading.handles(claims.load(scene.project))
        mine, other = (handles[("", row_id(scene, said))] for said in (P, Q))
        scene.hook("UserPromptSubmit", prompt="Made up.")
        scene.shell(f": frame-loop carries {mine}", call="t-0")
        scene.write("list.py", "notes = sorted(notes, key=added)\n")
        for n, marker in enumerate((f"done {mine}", f"carries {other}", f"done {other}"), 1):
            scene.shell(f": frame-loop {marker}", call=f"t-{n}")
        person = shown(scene.hook("Stop", stop_hook_active=False)).splitlines()
        self.assertTrue(person[0].startswith("frame-loop · none of 2 tasks passed"), person[0])  # their tasks, counted
        for task, n in ((TASK_ONE, 1), (TASK_TWO, 2)):  # each on its line, failed, as a piece under it failed its check
            at = next(k for k, line in enumerate(person) if line.endswith(words.BLOCK_TASK.format(n=n, words=task)))
            self.assertTrue(person[at].lstrip().startswith(f"✗ {words.STATE_FAILED}"), person[at])
            self.assertTrue(person[at + 1].strip().endswith(Q), person[at + 1])
        self.assertFalse(any(line.strip().endswith(P) for line in person))  # the piece that passed is no row
        self.assertTrue(any(line.endswith(words.BLOCK_CHECKS.format(n=1, m=2)) for line in person), person)
        self.assertTrue(any("The time tests pass." in line and words.STATE_FAILED in line for line in person))
        tension = machine.live(scene.where, scene.session)["tension"]
        self.assertEqual(sum(tension.values()), 2)  # the band counts the same two rows
        self.assertEqual(tension["open"], 2)

    def test_a_part_that_did_not_pass_is_named_under_its_piece(self):
        scene, handle = judging(self)
        part = claims.claim_id("", R, plan_of(scene, P))
        scene.fakes(claude={"result": SAID}, gadfly={"readers": {"reading-": "rests", f"reading-{part[:16]}": "gap"}})
        scene.hook("UserPromptSubmit", prompt="Go.")
        scene.shell(f": frame-loop carries {handle}", call="p-0")
        scene.write("list.py", "notes = sorted(notes)\n")
        scene.shell(f": frame-loop done {handle}", call="p-1")
        person = shown(scene.hook("Stop", stop_hook_active=False)).splitlines()
        self.assertEqual(tensions(scene), ["open"])  # one part short keeps its piece open
        at = next(n for n, line in enumerate(person) if P in line)
        self.assertTrue(person[at].lstrip().startswith(f"✗ {words.STATE_FAILED}"), person[at])  # its task, one line
        self.assertTrue(person[at + 1].strip().startswith(f"✗ {words.STATE_MISSING}"), person[at + 1])
        self.assertTrue(person[at + 1].endswith(R), person[at + 1])  # in its own words, under its task
        self.assertFalse(any(words.BLOCK_GAP in line for line in person))  # why is the session's, never a row's
        self.assertFalse(any(S in line for line in person))  # the part that passed is no row

    def test_with_the_check_off_no_row_of_a_piece_passes(self):
        scene, handle = judging(self)
        work_on(scene, {"list.py": "notes = sorted(notes)\n"}, f"carries {handle}", f"done {handle}")
        machine.set_switch(scene.where, False)
        scene.hook("UserPromptSubmit", prompt="Off.")
        self.assertEqual(tensions(scene), ["unread"])
        work_on(scene, {"list.py": "notes = reversed(notes)\n"})
        self.assertEqual(tensions(scene), ["opened"])

    def test_how_a_row_of_a_piece_stands_by_its_piece(self):
        rests, gap = {"outcome": "rests"}, {"outcome": "gap"}
        claim, commands = {"predicts": "fulfilled", "step": STEP}, {"predicts": "fulfilled", "step": None}
        cases = {
            "a command failing": (recoil.Piece(True, False, True, True, rests, True), True, ("open", False)),
            "moved since its done": (recoil.Piece(True, True, True, False, rests, True), True, ("opened", False)),
            "not done": (recoil.Piece(False, False, True, False, None, False), True, ("unread", False)),
            "done, not checked": (recoil.Piece(True, False, False, False, rests, True), True, ("unread", False)),
            "done, not judged": (recoil.Piece(True, False, True, False, None, False), True, ("unread", False)),
            "judged, not read": (
                recoil.Piece(True, False, True, False, {"outcome": "unread"}, True),
                True,
                ("unread", False),
            ),
            "the check off": (recoil.Piece(True, False, True, False, rests, True), False, ("unread", False)),
            "passed": (recoil.Piece(True, False, True, False, rests, True), True, ("fulfilled", False)),
            "judged missing": (recoil.Piece(True, False, True, False, gap, True), True, ("open", True)),
        }
        for case, (now, on, said) in cases.items():
            with self.subTest(case=case):
                self.assertEqual(tuple(recoil.piece_standing(now, claim, on)), said)
        shown_by_commands = {  # a piece its commands alone show: no reading, it passes as they hold at its done
            "done and checked": (
                recoil.Piece(True, False, True, False, None, False, held=(("The tests pass.", True),)),
                True,
                ("fulfilled", False),
            ),
            # a piece with no command at all shows nothing, so it never passes by its commands
            "done, with no command": (recoil.Piece(True, False, True, False, None, False), True, ("unread", False)),
            "not done": (recoil.Piece(False, False, True, False, None, False), True, ("unread", False)),
            "done, not checked": (recoil.Piece(True, False, False, False, None, False), True, ("unread", False)),
            "the check off": (recoil.Piece(True, False, True, False, None, False), False, ("unread", False)),
            "a command failing": (recoil.Piece(True, False, True, True, None, False), True, ("open", False)),
            "moved since its done": (recoil.Piece(True, True, True, False, None, False), True, ("opened", False)),
        }
        for case, (now, on, said) in shown_by_commands.items():
            with self.subTest(case=f"by its commands: {case}"):
                self.assertEqual(tuple(recoil.piece_standing(now, commands, on)), said)

    def test_a_row_above_the_pieces_passes_once_the_piece_resting_on_it_passes_and_the_frame_rests(self):
        scene = Scene(self)
        ok = shlex.quote(str(scene.outside / "ok"))
        (scene.outside / "ok").write_text("yes\n", "utf-8")
        asked = "Notes are kept in the order they came."
        items = [
            declared("UP1", asked),
            entry("R", R, rests=[on_item("UP1")]),
            entry("C", "The list tests pass.", by_command("Run them.", f"test -f {ok}"), [on_item("R")]),
        ]
        ident = scene.propose(lay(items, [(P, ["R", "C"])]))["id"]
        machine.set_switch(scene.where, True)
        scene.hook("UserPromptSubmit", prompt="On.")  # the switch as the person set it, taken by the watch
        code, said = scene.approving(ident, "--ticked", "0,1")
        self.assertEqual(code, 0, said)
        scene.fakes(claude={"result": SAID}, gadfly={"readers": {"reading-": "rests"}})
        handle = handle_for(scene, P)
        work_on(scene, {"list.py": "notes = sorted(notes)\n"}, f"carries {handle}")
        self.assertEqual(tensions(scene, (asked, P)), ["open", "unread"])  # it waits for its piece
        work_on(scene, {}, f"done {handle}")
        self.assertEqual(tensions(scene, (asked, P)), ["fulfilled"] * 2)
        self.assertTrue(
            recoil.ready(*(lambda s: (s.tree, s.ticks, s.shown, s.sets, s.failing))(hooks.see(scene.project)))
        )
        work_on(scene, {"list.py": "notes = reversed(notes)\n"})  # its piece open again, and so is the row above
        self.assertEqual(tensions(scene, (asked, P)), ["open", "opened"])

    def test_a_frame_with_no_piece_asks_nothing_of_pieces(self):
        scene = Scene(self)  # no frame, so no piece
        tree = claims.load(scene.project)
        self.assertEqual(reading.pieces_now(scene.project, scene.where, tree, "", [], set(), True, 0.0), {})
        self.assertEqual(hooks.see(scene.project).pieces, {})


class PieceStateTests(unittest.TestCase):
    def test_how_a_piece_stands_for_the_persons_block(self):
        key = ("", claims.claim_id("", P))
        done = recoil.Piece(True, False, True, False, None, True)

        def state(tension="open", now=done, judged=None, reopened=None):
            tree = claims.Tree(frames={"": {"claims": [{"words": P}]}})
            seen = types.SimpleNamespace(
                shown={key: recoil.Standing(tension, False)},
                pieces={key: now} if now else {},
                tree=tree,
            )
            return hooks._piece_state(seen, P, judged or {}, reopened or {})

        cases = {
            "passed": (state("fulfilled"), None),
            "open again this turn": (
                state(reopened={P: ["list.py"]}),
                ("reopened", words.BLOCK_REOPENED.format(files="list.py")),
            ),
            "open again in six files": (
                state(reopened={P: [f"f{n}.py" for n in range(6)]}),
                ("reopened", words.BLOCK_REOPENED.format(files="f0.py, f1.py, f2.py, f3.py, f4.py and 1 more")),
            ),
            "a check failed": (state(now=done._replace(failing=True)), ("failed", words.BLOCK_PIECE_FAILED)),
            "moved before": (state(now=done._replace(moved=True)), ("reopened", words.BLOCK_MOVED)),
            "read this turn": (state(judged={P: ("doubt", None)}), ("doubt", words.BLOCK_DOUBT)),
            "read and not seen": (state(judged={P: ("silent", None)}), ("silent", None)),
            "not known": (state(now=None), ("undone", None)),
            "not done": (state(now=done._replace(done=False)), ("undone", None)),
            "read before": (state(now=done._replace(reading={"outcome": "gap"})), ("gap", words.BLOCK_GAP)),
            "not read": (state(), ("unread", None)),
        }
        for name, (found, expected) in cases.items():
            with self.subTest(name):
                self.assertEqual(found, expected)

    def test_a_check_that_touched_paths_left_a_child_or_never_started_says_so_after_its_words(self):
        spent = type("Spent", (), {"seconds": 5, "tokens": 0, "writer": 0, "maker": 0, "records": 0})()
        holds = [
            ("Nothing under vendor.", "failed", "vendor", ("vendor/a.py", "vendor/b.py"), False),
            ("The list tests pass.", "held", "make test", (), True),
            ("The docs build.", "unstarted", "make docs", (), False),
        ]
        block = words.pieces_block(spent, [(1, False, TASK_ONE, "rests", None, [])], holds).splitlines()
        self.assertEqual(
            block[2:],
            [
                "  ✗ failed   Nothing under vendor. · vendor · touched: vendor/a.py, vendor/b.py",
                "  ✓ holds    The list tests pass. · make test · it left something it started still running",
                "  ! not run  The docs build. · make docs · not started",
            ],
        )

    def test_with_the_check_off_and_nothing_failed_the_head_says_what_the_band_says(self):
        spent = type("Spent", (), {"seconds": 5, "tokens": 0, "writer": 0, "maker": 0, "records": 0})()
        tasks = [(1, False, TASK_ONE, "off", words.BLOCK_SKIPPED, []), (2, True, Q, "off", words.BLOCK_SKIPPED, [])]
        holds = [("The list tests pass.", "held", "make test", (), False)]
        head = words.pieces_block(spent, tasks, holds).splitlines()[0]
        open_ = words.BLOCK_OPEN_HEAD.format(count=2, tasks=words.TASKS)
        self.assertEqual(head, words.SEP.join([words.BLOCK_NAME, open_, words.BLOCK_SKIPPED]))  # never «none passed»

    def test_a_check_that_touched_six_paths_names_five_and_counts_the_rest(self):
        spent = type("Spent", (), {"seconds": 5, "tokens": 0, "writer": 0, "maker": 0, "records": 0})()
        touched = tuple(f"vendor/{n}.py" for n in range(6))
        holds = [("Nothing under vendor.", "failed", "vendor", touched, False)]
        block = words.pieces_block(spent, [(1, False, TASK_ONE, "rests", None, [])], holds).splitlines()
        self.assertEqual(
            block[2:],
            [
                "  ✗ failed  Nothing under vendor. · vendor · touched: "
                + words.MORE.format(paths=", ".join(touched[: words.SHOWN]), n=1)
            ],
        )

    def test_the_block_of_pieces_tells_an_extra_and_each_check_not_held(self):
        spent = type("Spent", (), {"seconds": 5, "tokens": 0, "writer": 0, "maker": 0, "records": 0})()
        tasks = [(1, False, TASK_ONE, "rests", None, []), (2, True, Q, "open", None, [])]
        holds = [
            ("The list tests pass.", "late", "make test", (), False),
            ("Nothing under vendor.", "held", "vendor", (), False),
        ]
        block = words.pieces_block(spent, tasks, holds).splitlines()
        self.assertEqual(block[0], "frame-loop · 1 of 2 tasks passed")
        self.assertTrue(block[2].endswith(words.BLOCK_EXTRA_TASK.format(n=2, words=Q)), block[2])
        self.assertIn(words.OPEN, block[2])
        self.assertTrue(block[3].endswith(words.BLOCK_CHECKS.format(n=1, m=2)), block[3])
        self.assertIn(words.STATE_FAILED, block[4])
        self.assertTrue(block[4].endswith(words.SEP + words.WHY_TIMED_OUT), block[4])  # its reason after its words
        self.assertEqual(len(block), 5)
        self.assertEqual(words.joined([1, 2, 3]), "1, 2 and 3")
        self.assertEqual(words.joined([4]), "4")


if __name__ == "__main__":
    unittest.main()
