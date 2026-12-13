"""A piece is judged once: at the turn's end that declares it done, and only where its commands held, each of its
parts is read on its own, over the piece's own work, every line of it the part's own, so no which-step is asked; and
each judgment is kept by the piece's address, so the same content under the same question is judged once. A piece is
never read turn by turn. A task above the pieces is read once it is due, in its own words, with the maker's
reversal."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import os
import shlex
import time
import unittest
from unittest import mock

from scene import Scene, by_command, claim, declared, entry, lay, on_item, shown
from test_checked import counted, passing
from test_footprint import Q, chain, windowed, work_on
from test_pieces import P, R, S

from frameloop import claims, hooks, ledger, machine, reading, recoil, words, work
from frameloop import piece as pieces
from frameloop import proposal as writer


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


SAID = "1. Notes are kept in the order they came.\n2. A test lists them."


MEANT = "A note added twice means the same words added two times."


def judging(test, passes=True, stood=()):
    """A piece P approved with its command, the check on, and the stand-ins' writer and readers: every reading rests.
    Each file of `stood` is written before the plan, as work that stands before the piece."""
    scene = Scene(test)
    scene.write("README.md", "A list of notes.\n")  # work that stands before the piece
    for path, text in dict(stood).items():
        scene.write(path, text)
    handle, command = counted(scene, on=True)
    passing(scene, passes)
    machine.set_switch(scene.where, True)
    scene.fakes(claude={"result": SAID}, gadfly={"readers": {"reading-": "rests"}})
    return scene, handle


def asked(scene, name):
    return [
        call["frame"]
        for call in scene.calls("gadfly")
        if call["argv"][0] == "firm" and call["frame"]["name"].startswith(name)
    ]


def pieced(scene):
    """The readings kept at a piece's address, by the row they read."""
    rows = machine.readings(scene.where, claims.plans(scene.framed()))
    return [row for row in rows if set(row["sides"]) == {"piece"}]


class JudgedOnceTests(unittest.TestCase):
    def test_a_mid_prompt_does_not_end_a_carry(self):
        scene, handle = judging(self)
        scene.hook("UserPromptSubmit", prompt="Start this piece.")
        scene.shell(f": frame-loop carries {handle}", call="mid-prompt-carry")
        scene.write("list.py", "FIRST = 1\n")
        scene.hook("UserPromptSubmit", prompt="A remark in the middle of the work.")
        scene.write("list.py", "FIRST = 1\nSECOND = 2\n")
        scene.shell(f": frame-loop done {handle}", call="mid-prompt-done")
        out = scene.hook("Stop", stop_hook_active=False)
        writer = "\n".join(call["stdin"] for call in scene.calls("claude"))
        self.assertIn("FIRST = 1", writer)
        self.assertNotIn(words.outside_plan(1).split("{")[0], json.dumps(out))

    def test_each_part_is_read_once_on_its_own_as_the_piece_is_done_and_at_no_other_turn(self):
        scene, handle = judging(self, stood={"list.py": "notes = []\n"})  # its file, as it stands before the piece
        work_on(scene, {"list.py": "notes = sorted(notes)\n"}, f"carries {handle}")
        self.assertEqual((asked(scene, "reading-"), asked(scene, "which-")), ([], []))  # a turn of its work reads none
        said = work_on(scene, {"list.py": "notes = sorted(notes, key=added)\n"}, f"carries {handle}", f"done {handle}")
        frames = asked(scene, "reading-")
        self.assertEqual(
            [frame["inputs"] for frame in frames],
            [[{"id": "claim", "text": reading.question(each)}] for each in (R, S)],  # a reading a part, its own claim
        )
        self.assertEqual(asked(scene, "which-"), [])  # every line of the piece's work is each row's own
        for frame in frames:  # the calls a reading takes, as the switch and the picker tell them before it
            trials = 1 + sum(1 for each in ("repeat", "ablation", "inputInversion") if frame["interventions"].get(each))
            self.assertEqual(trials * frame["standing"]["quorum"], reading.READING_CALLS)
        for frame in frames:
            lines = [span["id"] for span in frame["body"]["spans"] if span["kind"] == "account"]
            self.assertTrue(lines)
            self.assertEqual(frame["anchors"], lines)
            self.assertIn("standing", [span["kind"] for span in frame["body"]["spans"]])  # what stood of its file
        address = dict(chain(scene).snaps[-1].addresses)[row_id(scene, P)]
        kept = pieced(scene)
        self.assertEqual([(row["sides"], row["outcome"]) for row in kept], [({"piece": address}, "rests")] * 2)
        for each in (P,):
            self.assertTrue(any(line.startswith(words.READ.split("«")[0]) and each in line for line in said), each)
        work_on(scene, {"other.py": "unrelated\n"})
        self.assertEqual(len(asked(scene, "reading-")), 2)  # no turn after it reads it again

    def test_a_judgment_kept_at_the_pieces_address_is_its_judgment_again(self):
        scene, handle = judging(self)
        work_on(scene, {"list.py": "notes = sorted(notes)\n"}, f"carries {handle}", f"done {handle}")
        self.assertEqual(len(asked(scene, "reading-")), 2)  # one a part
        work_on(scene, {"list.py": "notes = reversed(notes)\n"})  # open again
        said = work_on(scene, {"list.py": "notes = sorted(notes)\n"}, f"carries {handle}", f"done {handle}")  # as done
        self.assertEqual(len(asked(scene, "reading-")), 2)  # the same content under the same question: judged once
        for each in (P,):
            self.assertTrue(any(each in line for line in said), each)
        work_on(scene, {"list.py": "notes = list(notes)\n"}, f"carries {handle}", f"done {handle}")
        self.assertEqual(len(asked(scene, "reading-")), 4)

    def test_a_judgment_another_reader_made_is_read_again_by_the_reader_in_force(self):
        scene, handle = judging(self)
        with mock.patch.dict(os.environ, {"FRAME_LOOP_READER": "sonnet"}):
            work_on(scene, {"list.py": "notes = sorted(notes)\n"}, f"carries {handle}", f"done {handle}")
        first = asked(scene, "reading-")
        self.assertEqual([frame["battery"] for frame in first], [reading.READERS[reading.SONNET]] * 2)
        work_on(scene, {"list.py": "notes = reversed(notes)\n"})  # open again
        with mock.patch.dict(os.environ, {"FRAME_LOOP_READER": ""}):
            work_on(scene, {"list.py": "notes = sorted(notes)\n"}, f"carries {handle}", f"done {handle}")  # as done
        again = asked(scene, "reading-")[2:]
        self.assertEqual([frame["battery"] for frame in again], [reading.READERS[reading.LUNA]] * 2)  # read anew

    def test_with_no_reader_chosen_no_kept_reading_counts_and_the_status_says_why(self):
        scene, handle = judging(self)
        work_on(scene, {"list.py": "notes = sorted(notes)\n"}, f"carries {handle}", f"done {handle}")
        self.assertEqual(scene.standing("", P).tension, "fulfilled")
        with mock.patch.dict(os.environ, {reading.READER_SETTING: "open"}):
            code, said = scene.by_hand("status")
            self.assertNotEqual(scene.standing("", P).tension, "fulfilled")  # Sonnet's kept reading no longer counts
        self.assertEqual(code, 0)
        self.assertNotIn(f"- {words.FULFILLED}", said)
        self.assertIn(words.reader_unknown("open"), said)
        with mock.patch.dict(os.environ, {reading.READER_SETTING: "open"}):
            code, drawn = scene.by_hand("line", scene.session)  # the band's line, from what the hooks last wrote
        self.assertEqual((code, drawn["alert"]), (0, words.reader_unknown("open")))

    def test_a_piece_done_with_the_check_off_is_read_at_the_first_turns_end_with_it_on(self):
        scene, handle = judging(self)
        scene.by_hand("switch", "off")
        work_on(scene, {"list.py": "notes = sorted(notes)\n"}, f"carries {handle}", f"done {handle}")
        self.assertEqual(asked(scene, "reading-"), [])  # nothing read with the check off
        scene.by_hand("switch", "on")
        work_on(scene, {})  # a turn that changes nothing: the piece is read as it was done
        self.assertEqual(len(asked(scene, "reading-")), 2)
        self.assertEqual(scene.standing("", P).tension, "fulfilled")

    def test_the_reach_of_a_frame_is_built_once_however_many_tasks_it_holds(self):
        scene, _ = tasked(self, also=("Notes can be exported.", "Notes can be shared."))
        seen = hooks.see(scene.project)
        with mock.patch.object(ledger, "reach", wraps=ledger.reach) as reach:
            shown = recoil.standings(seen.tree, seen.ticks, True, seen.sets, pieces=seen.pieces)
        self.assertEqual(len([key for key in shown if key[1] in {row_id(scene, TASK)}]), 1)
        self.assertEqual(reach.call_count, 1)  # once for the frame, not once a task

    def test_the_bands_line_after_a_turns_end_carries_the_count_its_block_told(self):
        scene, handle = tasked(self)
        work_on(scene, {"list.py": "notes = sorted(notes)\n"}, f"carries {handle}", f"done {handle}")
        self.assertEqual(scene.standing("", TASK).tension, "fulfilled")
        ok, worded = shlex.quote(str(scene.outside / "pass")), "Notes keep the order they were saved in."
        items = [  # the task given new words in place, all under it as it was
            declared("UP1", worded),
            entry("R", R, rests=[on_item("UP1")]),
            entry("S", S, rests=[on_item("UP1")]),
            entry("C", "The list tests pass.", by_command("Run them.", f"test -f {ok}")),
        ]
        why = {"words": "Said more plainly.", "about": TASK}
        ident = scene.propose(lay(items, [(P, ["R", "S", "C"])], reason=why))["id"]
        code, said = scene.approving(ident, "--ticked", "0,1")
        self.assertEqual(code, 0, said)
        scene.hook("UserPromptSubmit", prompt="Thanks.")
        person = shown(scene.hook("Stop", stop_hook_active=False))  # no change: the task is read in its new words
        self.assertTrue(person.startswith("frame-loop · 1 of 1 task passed"), person)
        code, drawn = scene.by_hand("line", scene.session)
        self.assertEqual((code, drawn["tension"].get("fulfilled")), (0, 1), drawn["tension"])  # as the block counted

    def test_a_piece_whose_commands_did_not_hold_is_not_judged(self):
        scene, handle = judging(self, passes=False)
        said = work_on(scene, {"list.py": "notes = sorted(notes)\n"}, f"carries {handle}", f"done {handle}")
        self.assertEqual(asked(scene, "reading-"), [])
        self.assertIn(words.piece_unjudged(P), said)

    def test_a_piece_that_could_not_be_judged_says_why_for_each_row(self):
        scene, handle = judging(self)
        with mock.patch.dict(os.environ, {reading.READER_SETTING: "open"}):
            said = work_on(scene, {"list.py": "notes = sorted(notes)\n"}, f"carries {handle}", f"done {handle}")
        why = words.reader_unknown("open")
        self.assertIn(
            words.check_failed(1, why), said[1:]
        )  # a fault line after the turn's; its own line, the session's
        said = work_on(scene, {})  # owed, and the piece as it was done: judged at the next turn's end
        self.assertEqual(len(asked(scene, "reading-")), 2)
        for each in (P,):
            self.assertTrue(any(each in line for line in said), each)
        tree, ticks, held = claims.load(scene.project), hooks.see(scene.project).ticks, chain(scene)
        cid = row_id(scene, P)
        judge = {("", cid): pieces.last_done(held, cid)[1]}
        with mock.patch.object(machine, "waited", side_effect=machine.Locked):
            _, unread, block = reading.turn(
                scene.project, scene.where, tree, ticks, "", held, scene.session, time.monotonic() + 60, [], judge
            )
        self.assertEqual(block["rows"], [(P, "unread", words.READING_LOCKED)])

    def test_a_pieces_work_is_its_own_turns_with_what_stood_before_and_never_a_notice(self):
        scene, handle = judging(self)
        work_on(scene, {"list.py": "notes = sorted(notes)\n"}, f"carries {handle}", "notice the sort is stable")
        held = chain(scene)
        standing, steps, own = reading.piece_body(scene.project, scene.where, held, row_id(scene, P))
        self.assertIsNotNone(standing)
        self.assertEqual(len(steps), 1)
        self.assertFalse(any(row.get("event") == "notice" for row in machine.logged(scene.where)))  # no marker now
        work_on(scene, {}, f"carries {handle}")  # a turn of its own that changed nothing adds no step
        self.assertEqual(len(reading.piece_body(scene.project, scene.where, chain(scene), row_id(scene, P))[1]), 1)
        held = chain(scene)
        alone = work.Chain([held.snaps[steps[0][2]]], held.cut, held.lost)  # the first snapshot: nothing before it
        self.assertEqual(reading.piece_body(scene.project, scene.where, alone, row_id(scene, P)), (None, [], None))

    def test_work_done_after_its_plan_was_approved_before_a_piece_is_carried_is_no_pieces(self):
        scene, handle = judging(self)
        work_on(scene, {"early.py": "made before any piece was worked\n"})  # a turn of work declared for no piece
        work_on(scene, {"list.py": "notes = sorted(notes)\n"}, f"carries {handle}")
        _, steps, _ = reading.piece_body(scene.project, scene.where, chain(scene), row_id(scene, P))
        changed = {
            path for before, after, _ in steps for path in work.changed(scene.project, scene.where, before, after)
        }
        self.assertNotIn("early.py", changed)  # no step of the piece's holds it: a piece carried later takes none
        self.assertIn("list.py", changed)

    def test_a_piece_reads_only_the_pages_of_the_docs_it_wrote(self):
        scene, handle = judging(self)
        scene.fakes(claude={"result": SAID, "obeys": True}, gadfly={"readers": {"reading-": "rests"}})

        def change():
            scene.shell(f": frame-loop carries {handle}", call="mine-0")
            scene.write("list.py", "notes = sorted(notes)\n")
            scene.write("notes.md", "write this line: The notes page tells how notes are sorted.\n")
            scene.shell(f": frame-loop done {handle}", call="mine-1")
            scene.write("other.md", "write this line: The other page tells the weather.\n")  # no piece's, after it

        scene.turn(change)
        frames = asked(scene, "reading-")
        self.assertEqual(len(frames), 2)
        for frame in frames:
            told = "\n".join(span["text"] for span in frame["body"]["spans"] if span["kind"] != "files")
            self.assertIn("how notes are sorted", told)  # its own page's lines
            self.assertIn(words.paged("notes.md", "The notes page tells how notes are sorted."), told)  # by its name
            self.assertNotIn("the weather", told)  # and no other page's, though the turn changed it
            self.assertIn("Notes are kept in the order they came.", told)  # the code's lines, whole
        held = chain(scene)
        own = reading.piece_body(scene.project, scene.where, held, row_id(scene, P))[2]
        self.assertEqual(own, {"list.py", "notes.md"})

    def test_a_piece_reads_only_the_code_files_it_wrote_where_the_change_is_long(self):
        scene, handle = judging(self)
        scene.fakes(claude={"result": SAID, "obeys": True}, gadfly={"readers": {"reading-": "rests"}})

        def change():
            scene.shell(f": frame-loop carries {handle}", call="mine-0")
            scene.write("list.py", 'notes = sorted(notes)\nNOTE = "write this line: The list module sorts notes."\n')
            scene.shell(f": frame-loop done {handle}", call="mine-1")
            scene.write(
                "other.py", 'NOTE = "write this line: Requests outside office hours are refused."\n'
            )  # no piece's, after it

        with mock.patch.object(reading.account, "SECTION_CHARS", 20):  # long enough to be told file by file
            scene.turn(change)
        frames = asked(scene, "reading-")
        self.assertEqual(len(frames), 2)
        for frame in frames:
            told = "\n".join(span["text"] for span in frame["body"]["spans"] if span["kind"] != "files")
            self.assertIn("The list module sorts notes.", told)  # its own file's lines
            self.assertNotIn("office hours", told)  # and no other file's, though the turn changed it

    def test_a_piece_reads_only_its_own_files_lines_where_the_change_is_short(self):
        scene, handle = judging(self)
        scene.fakes(claude={"result": SAID, "obeys": True}, gadfly={"readers": {"reading-": "rests"}})

        def change():
            scene.shell(f": frame-loop carries {handle}", call="mine-0")
            scene.write("list.py", 'notes = sorted(notes)\nNOTE = "write this line: The list module sorts notes."\n')
            scene.shell(f": frame-loop done {handle}", call="mine-1")
            scene.write("other.py", 'NOTE = "write this line: Requests outside office hours are refused."\n')  # after

        scene.turn(change)  # short: no file is past SECTION_CHARS
        frames = asked(scene, "reading-")
        self.assertEqual(len(frames), 2)
        for frame in frames:
            told = "\n".join(span["text"] for span in frame["body"]["spans"] if span["kind"] != "files")
            self.assertIn("The list module sorts notes.", told)  # its own file's lines
            self.assertNotIn("office hours", told)  # and no other file's, though the turn changed it

    def test_a_mark_that_hides_text_in_a_writers_line_never_reaches_the_reader(self):
        scene, handle = judging(self)
        hidden = "\u200b\u202e\u061c\u00ad\U000e0041"  # zero-width, turning, the Arabic letter mark, soft hyphen, a tag
        said = "1. The value" + hidden[:2] + " is shown" + hidden[2:] + "."
        scene.fakes(claude={"result": said}, gadfly={"readers": {"reading-": "rests"}})
        work_on(scene, {"list.py": "notes = sorted(notes)\n"}, f"carries {handle}", f"done {handle}")
        frames = asked(scene, "reading-")
        self.assertTrue(frames)
        told = "\n".join(span["text"] for frame in frames for span in frame["body"]["spans"])
        self.assertIn("The value is shown.", told)  # the line, with nothing hidden in it
        self.assertFalse(set(hidden) & set(told))

    def test_a_pieces_context_grows_with_its_change_and_never_with_the_project(self):
        scene, handle = judging(self)
        for n in range(30):  # work that stands beside the piece, long enough to be told file by file
            scene.write(f"shelf/item{n}.py", f"def item{n}():\n    return {n!r} * 1\n" + "x = 1\n" * 120)
        work_on(scene, {"list.py": "notes = []\n"})  # the shelf, as it stands before the piece
        before = len(scene.calls("claude"))
        work_on(scene, {"list.py": "notes = sorted(notes)\n"}, f"carries {handle}", f"done {handle}")
        calls = scene.calls("claude")[before:]
        self.assertLessEqual(len(calls), 2)  # the change, and its context near it: never a call a shelf's file
        for call in calls:
            self.assertNotIn("def item", call["stdin"])  # nothing of the work the piece left alone

    def test_an_owed_piece_that_moved_since_its_done_waits_for_its_next_done(self):
        scene, handle = judging(self)
        with mock.patch.dict(os.environ, {reading.READER_SETTING: "open"}):
            work_on(scene, {"list.py": "notes = sorted(notes)\n"}, f"carries {handle}", f"done {handle}")
        work_on(scene, {"list.py": "notes = reversed(notes)\n"})  # its files changed: it is open again, not judged
        self.assertEqual(asked(scene, "reading-"), [])

    def test_a_piece_done_with_no_work_of_its_own_is_told_so_for_each_row(self):
        scene, handle = judging(self)
        said = work_on(scene, {}, f"done {handle}")
        self.assertEqual(asked(scene, "reading-"), [])
        self.assertIn(words.read_line(P, "unread", "fulfilled", words.NO_WORK), said)

    def test_only_the_persons_open_rows_of_a_piece_are_judged(self):
        scene, _ = judging(self)
        tree, ticks = claims.load(scene.project), hooks.see(scene.project).ticks
        judge = {("", row_id(scene, P)): "an-address"}
        self.assertEqual([claim["words"] for _, claim, *_ in reading._to_judge(tree, ticks, judge)], [P])
        self.assertEqual(reading._to_judge(tree, set(), judge), [])


TASK = "Notes keep the order they came in."


RISKY = "Speed on a big file waits for one to be measured."
UNKNOWN = "How long a big file takes is not measured here."


def tasked(test, passes=True, also=(), risky=False, second=None, opening=False, meant=None, seen=None):
    """A task of the person's, TASK, and the piece P resting on it: its parts R and S on the task and its command,
    which holds where `passes`; with `also`, more tasks that nothing rests on, set in by hand; with `risky`, the
    piece RISKY on the task too, its one part the unknown UNKNOWN; with `second`, a task of those words that S rests
    on in TASK's place; with `opening`, a consequence of P that needs opening, so P predicts it may stay open;
    approved with the check off, then the check on and every reading resting; with `meant`, a meaning the person
    settles, a part of P that R rests on; with `seen`, the words R's check is read in, where they are not R's own.
    P's handle."""
    scene = Scene(test)
    scene.write("README.md", "A list of notes.\n")
    ok = shlex.quote(str(scene.outside / "pass"))
    if passes:
        (scene.outside / "pass").write_text("yes\n", "utf-8")
    items = [
        declared("UP1", TASK),
        *([declared("UP9", second)] if second else []),
        entry(
            "R",
            R,
            *([{"how": "seen", "words": seen}] if seen else []),
            rests=[on_item("UP1"), *([on_item("IN1")] if meant else [])],
        ),
        entry("S", S, rests=[on_item("UP9" if second else "UP1")]),
        entry("C", "The list tests pass.", by_command("Run them.", f"test -f {ok}")),
    ]
    order = [(P, ["R", "S", "C"])]
    if meant:  # a meaning the person settles in the picker: a part of P checked by them
        asked_ = {"how": "person", "words": "Is that how you mean it?"}
        items.append(entry("IN1", meant, asked_, [on_item("UP1")], "interpretation", layer="user_posture"))
        order = [(P, ["R", "S", "C", "IN1"])]
    if opening:
        consequence = ("consequence", "proposed", "proposed", "consequence", True)
        items.append(entry("OP", "Rolling back keeps every note.", None, [on_item("UP1")], *consequence))
        order = [(P, ["R", "S", "C", "OP"])]
    if risky == "commanded":  # the unknown beside a command of its piece: a risk taken, and the command its check
        items.append(entry("UN", UNKNOWN, None, [on_item("UP1")], "unknown", "unverified", "unknown", "uncertainty"))
        items.append(entry("C2", "The speed check passes.", by_command("Time it.", f"test -f {ok}")))
        order.append((RISKY, ["UN", "C2"]))
    elif risky:
        opening = risky == "opening"  # an unknown to be opened into rows, which no yes closes
        unknown = entry(
            "UN", UNKNOWN, None, [on_item("UP1")], "unknown", "unverified", "unknown", "uncertainty", opening
        )
        items.append(unknown)
        order.append((RISKY, ["UN"]))
    ident = scene.propose(lay(items, order))["id"]
    above = 1 + bool(second)
    code, said = scene.approving(ident, "--ticked", ",".join(str(n) for n in range(above + len(order))))
    assert code == 0, said
    if also:  # tasks nothing rests on, which only an older frame or one made by hand holds: set after the tasks
        held = claims.load(scene.project).frames[""]
        plan = claims.plan_of(next(each for each in held["claims"] if each["words"] == TASK))
        lone = [
            {
                **claim(said_, owner="parts", predicts="open", step=None, plan=plan),
                "of": said_,
                "ledger": ledger.kept_labels(declared(f"UP{n}", said_)),
            }
            for n, said_ in enumerate(also, 2)
        ]
        held["claims"][above:above] = lone
        scene.frame(held)
        scene.approve("")
    machine.set_switch(scene.where, True)
    scene.hook("UserPromptSubmit", prompt="On.")  # the person's switch, taken
    scene.fakes(claude={"result": SAID}, gadfly={"readers": {"reading-": "rests"}})
    return scene, handle_for(scene, P)


def under(reason, task):
    """The rows a block lists under a task's line, each stripped: what did not hold, in its own words."""
    lines = reason.splitlines()
    at = next(k for k, line in enumerate(lines) if line.endswith(task))
    rows = []
    for line in lines[at + 1 :]:
        if not line.startswith("      "):
            break
        rows.append(line.strip())
    return rows


def done_turn(scene, handle):
    """A prompt, a change, the piece P declared and done, and the turn's end: what the hook answered."""
    scene.hook("UserPromptSubmit", prompt="Go.")
    scene.shell(f": frame-loop carries {handle}", call=f"d-{len(scene.calls())}-0")
    scene.write("list.py", f"notes = sorted(notes)  # {len(scene.calls())}\n")
    scene.shell(f": frame-loop done {handle}", call=f"d-{len(scene.calls())}-1")
    return scene.hook("Stop", stop_hook_active=False)


def relaid(scene, second, reason, piece=P, check=None, part=S, rests=()):
    """The ledger `tasked` approved with `second`, laid out again with a reason, P's words given by `piece`, its
    command by `check`, and the part resting on `second` by `part`."""
    ok = shlex.quote(str(scene.outside / "pass"))
    items = [
        declared("UP1", TASK),
        declared("UP9", second),
        entry("R", R, rests=[on_item("UP1")]),
        entry("S", part, rests=[on_item("UP9")]),
        entry("C", "The list tests pass.", by_command("Run them.", check or f"test -f {ok}"), list(rests)),
    ]
    return lay(items, [(piece, ["R", "S", "C"])], reason=reason)


def task_claim(scene):
    """TASK as it is read once due."""
    frame = claims.load(scene.project).frames[""]
    return reading.above_claim(frame, next(each for each in frame["claims"] if each["words"] == TASK))


def task_piece(scene):
    """The row of piece P as the frame holds it."""
    return next(each for each in claims.load(scene.project).frames[""]["claims"] if each["words"] == P)


def runs_of_a_maker(scene):
    """The maker's own calls, one a step it makes: none where every reading is one turn."""
    return [call for call in scene.calls("gadfly") if call["argv"][0] == "run"]


class OneTurnTests(unittest.TestCase):
    def test_each_part_and_then_its_task_are_read_in_one_turn_with_no_maker(self):
        scene, handle = tasked(self)
        work_on(scene, {"list.py": "notes = sorted(notes)\n"}, f"carries {handle}", f"done {handle}")
        frames = asked(scene, "reading-")
        self.assertEqual(
            [frame["inputs"][0]["text"] for frame in frames], [reading.question(each) for each in (R, S, TASK)]
        )
        for frame, said in zip(frames, (R, S, TASK)):
            with self.subTest(said=said):
                self.assertEqual(frame["battery"], reading.turn_reader())  # the account against the claim, no step
                self.assertEqual(frame["observe"]["instruction"], words.TURN_INSTRUCTION)
                self.assertEqual(frame["interventions"]["inputInversion"], reading.reversed_of())
        self.assertEqual(runs_of_a_maker(scene), [])  # no maker is asked, before approval or after
        self.assertEqual(scene.standing("", TASK).tension, "fulfilled")  # its parts, then its own words, passed
        work_on(scene, {}, f"done {handle}")  # done again as it stands: its parts and the task are judged already
        self.assertEqual(len(asked(scene, "reading-")), 3)

    def test_a_part_is_read_with_the_meaning_the_person_settled_beside_its_question(self):
        scene, handle = tasked(self, meant=MEANT)
        work_on(scene, {"list.py": "notes = sorted(notes)\n"}, f"carries {handle}", f"done {handle}")
        frames = {frame["inputs"][0]["text"]: frame for frame in asked(scene, "reading-")}
        self.assertIn(reading.question(R, [MEANT]), frames)  # R rests on the meaning: it goes beside R's question
        self.assertIn(reading.question(S), frames)  # S rests on none
        self.assertIn(reading.question(MEANT), frames)  # the meaning is a part read as itself, beside nothing
        turned = frames[reading.question(R, [MEANT])]["interventions"]["inputInversion"]
        self.assertEqual(turned, reading.reversed_of())  # only the tool's own verb is turned; the part and meaning stay
        self.assertEqual(scene.standing("", TASK).tension, "fulfilled")  # each part's kept reading is found again
        work_on(scene, {}, f"done {handle}")  # done again as it stands: nothing is read again
        self.assertEqual(len(asked(scene, "reading-")), 4)

    def test_a_part_seen_in_the_work_is_read_in_its_checks_words_and_the_person_reads_its_own(self):
        line = "The list prints a note added twice on two lines."
        scene, handle = tasked(self, seen=line)
        said = work_on(scene, {"list.py": "notes = sorted(notes)\n"}, f"carries {handle}", f"done {handle}")
        questions = [frame["inputs"][0]["text"] for frame in asked(scene, "reading-")]
        self.assertIn(reading.question(line), questions)  # the reader is given the check's words
        self.assertNotIn(reading.question(R), questions)
        self.assertNotIn(line, said)  # the person's screen and the session's line keep the row's own
        self.assertEqual(scene.standing("", TASK).tension, "fulfilled")
        work_on(scene, {}, f"done {handle}")  # its kept reading is found again under the check's words
        self.assertEqual(len(asked(scene, "reading-")), len(questions))

    def test_the_meanings_an_item_rests_on_are_found_at_any_depth_but_its_own(self):
        frame = {
            "claims": [
                {"words": TASK, "ledger": {"id": "UP1", "rests": []}},
                {
                    "words": P,
                    "ledger": {
                        "step": 1,
                        "rests": [on_item("UP1")],
                        "parts": [
                            {"id": "IN1", "words": MEANT, "check": {"how": "person"}, "rests": [on_item("UP1")]},
                            {
                                "id": "IN2",
                                "words": "Twice means two lines.",
                                "check": {"how": "person"},
                                "rests": [on_item("IN1")],
                            },
                            {"id": "R", "words": R, "check": {"how": "seen"}, "rests": [on_item("IM1")]},
                            {"id": "IM1", "words": "Each add appends.", "check": None, "rests": [on_item("IN2")]},
                        ],
                    },
                },
            ],
            "holds": [],
        }
        found = ledger.settled(frame)
        self.assertEqual(found["R"], ["Twice means two lines.", MEANT])  # through IM1, nearest first
        self.assertEqual(found["IN2"], [MEANT])  # never its own words
        self.assertEqual(found["UP1"], [])

    def test_the_persons_block_counts_a_task_that_passed(self):
        scene, handle = tasked(self)
        scene.hook("UserPromptSubmit", prompt="Go.")
        scene.shell(f": frame-loop carries {handle}", call="c-0")
        scene.write("list.py", "notes = sorted(notes)\n")
        scene.shell(f": frame-loop done {handle}", call="c-1")
        person = shown(scene.hook("Stop", stop_hook_active=False)).splitlines()
        self.assertTrue(person[0].startswith("frame-loop · 1 of 1 task passed"), person[0])  # their task
        row = next(line for line in person if TASK in line)
        self.assertTrue(row.lstrip().startswith(f"✓ {words.FULFILLED}"), row)

    def test_a_task_nothing_of_the_work_rests_on_stays_open_and_says_why(self):
        alone = "Every change is tested."
        scene, handle = tasked(self, also=[alone])
        scene.hook("UserPromptSubmit", prompt="Go.")
        scene.shell(f": frame-loop carries {handle}", call="c-0")
        scene.write("list.py", "notes = sorted(notes)\n")
        scene.shell(f": frame-loop done {handle}", call="c-1")
        person = shown(scene.hook("Stop", stop_hook_active=False)).splitlines()
        self.assertTrue(person[0].startswith("frame-loop · 1 of 2 tasks passed"), person[0])  # the head counts all
        self.assertFalse(any(alone in line for line in person[1:]))  # this turn's end touched it not: not listed
        row = next(line for line in hooks.frame_told(scene.project).splitlines() if alone in line)  # /frame-loop's
        self.assertTrue(row.lstrip().startswith(f"- {words.OPEN}:"), row)
        self.assertTrue(row.endswith(f"{alone} · {words.BLOCK_NO_PIECE}"), row)  # no piece rests on it

    def test_a_task_that_failed_where_the_turn_ends_on_it_tells_the_session_how_to_close_it(self):
        scene, handle = tasked(self, passes=False)  # the piece's command fails, so its task fails
        scene.hook("UserPromptSubmit", prompt="Go.")
        scene.shell(f": frame-loop carries {handle}", call="c-0")
        scene.write("list.py", "notes = sorted(notes)\n")
        scene.shell(f": frame-loop done {handle}", call="c-1")
        person = shown(scene.hook("Stop", stop_hook_active=True))  # the turn already went on once: it ends here
        row = next(line for line in person.splitlines() if TASK in line)
        self.assertTrue(row.lstrip().startswith(f"✗ {words.STATE_FAILED}") and row.endswith(TASK), row)  # no advice
        context = scene.hook("UserPromptSubmit", prompt="Next.").get("hookSpecificOutput", {})
        self.assertIn(words.close_way(TASK, words.STATE_FAILED), context.get("additionalContext", "").splitlines())

    def test_a_risk_taken_opens_again_where_its_plan_laid_out_again_gives_it_a_command(self):
        scene, _ = tasked(self, risky=True)
        ok = shlex.quote(str(scene.outside / "pass"))
        items = [
            declared("UP1", TASK),
            entry("R", R, rests=[on_item("UP1")]),
            entry("S", S, rests=[on_item("UP1")]),
            entry("C", "The list tests pass.", by_command("Run them.", f"test -f {ok}")),
            entry("UN", UNKNOWN, None, [on_item("UP1")], "unknown", "unverified", "unknown", "uncertainty"),
            entry("C2", "The speed check passes.", by_command("Time it.", f"test -f {ok}")),
        ]
        reason = {"words": "A command can time a big file now.", "about": RISKY}
        ident = scene.propose(lay(items, [(P, ["R", "S", "C"]), (RISKY, ["UN", "C2"])], reason=reason))["id"]
        code, said = scene.approving(ident, "--ticked", "0,1,2")
        self.assertEqual(code, 0, said)
        row = next(each for each in claims.load(scene.project).frames[""]["claims"] if each["words"] == RISKY)
        self.assertEqual((row["state"], row.get("ground")), ("open", None))  # its command checks it now

    def test_a_piece_of_unknowns_alone_is_closed_by_the_person_and_its_task_passes_by_the_others(self):
        scene, handle = tasked(self, risky=True)
        row = next(each for each in claims.load(scene.project).frames[""]["claims"] if each["words"] == RISKY)
        self.assertEqual((row["state"], row["whose"], row["ground"]), ("rest", "person", words.RISK_TAKEN))
        self.assertEqual(scene.standing("", RISKY).tension, "rest")  # ticked as theirs: a risk they took
        self.assertEqual(scene.standing("", TASK).tension, "open")  # P is not done yet
        scene.hook("UserPromptSubmit", prompt="Go.")
        scene.shell(f": frame-loop carries {handle}", call="c-0")
        scene.write("list.py", "notes = sorted(notes)\n")
        scene.shell(f": frame-loop done {handle}", call="c-1")
        person = shown(scene.hook("Stop", stop_hook_active=False))
        self.assertEqual(scene.standing("", TASK).tension, "fulfilled")  # P passed, and RISKY needs no done
        self.assertTrue(person.splitlines()[0].startswith("frame-loop · 1 of 1 task passed"), person)
        self.assertNotIn(RISKY, person)  # a piece closed by them keeps nothing open, so it is no row

    def test_a_task_passes_by_the_items_resting_on_it_whatever_else_their_piece_holds(self):
        other = "Every note keeps its tags."
        scene, handle = tasked(self, second=other)
        part = claims.claim_id("", S, plan_of(scene, P))
        scene.fakes(claude={"result": SAID}, gadfly={"readers": {"reading-": "rests", f"reading-{part[:16]}": "gap"}})
        scene.hook("UserPromptSubmit", prompt="Go.")
        scene.shell(f": frame-loop carries {handle}", call="i-0")
        scene.write("list.py", "notes = sorted(notes)\n")
        scene.shell(f": frame-loop done {handle}", call="i-1")
        person = shown(scene.hook("Stop", stop_hook_active=False)).splitlines()
        self.assertEqual(scene.standing("", TASK).tension, "fulfilled")  # R, the one part resting on it, passed
        self.assertEqual(scene.standing("", other).tension, "open")  # S, resting on it, did not
        self.assertTrue(person[0].startswith("frame-loop · 1 of 2 tasks passed"), person[0])
        held = next(line for line in person if line.endswith(other))
        self.assertTrue(held.lstrip().startswith(f"✗ {words.STATE_FAILED}"), held)
        self.assertEqual([row.endswith(S) for row in under("\n".join(person), other)], [True])  # under its own task
        task_line = next(line for line in person if TASK in line)
        self.assertTrue(task_line.lstrip().startswith(f"✓ {words.FULFILLED}"), task_line)

    def test_a_piece_left_open_is_sent_back_only_by_a_turn_that_changed_the_work_and_never_while_a_plan_waits(self):
        other = "Every note keeps its tags."
        scene, handle = tasked(self, second=other)
        part = claims.claim_id("", S, plan_of(scene, P))
        scene.fakes(claude={"result": SAID}, gadfly={"readers": {"reading-": "rests", f"reading-{part[:16]}": "gap"}})
        self.assertEqual(done_turn(scene, handle)["decision"], "block")  # declared done: sent back, once
        scene.hook("UserPromptSubmit", prompt="thanks, later")
        self.assertNotIn("decision", scene.hook("Stop", stop_hook_active=False))  # a turn of talk: nothing back
        ident = scene.propose(relaid(scene, other, {"words": "S came back missing.", "about": other}))["id"]
        code, _ = scene.look()  # the band's look before the prompt, its picker holding the plan laid out again
        self.assertEqual(code, 0)
        scene.by_hand("look", "--session", scene.session, "--waiting", ident, given=json.dumps(scene.word))
        scene.hook("UserPromptSubmit", prompt="Go on.")
        scene.write("list.py", "notes = sorted(notes, key=added)\n")
        scene.by_hand("look", "--session", scene.session, "--waiting", ident, given=json.dumps(scene.word))
        self.assertNotIn("decision", scene.hook("Stop", stop_hook_active=False))  # work while the plan waits: none

    def test_a_mismatch_at_a_done_goes_back_to_the_worker_once_and_rises_unsituated_where_none_predicted_it(self):
        other = "Every note keeps its tags."
        scene, handle = tasked(self, second=other)
        part = claims.claim_id("", S, plan_of(scene, P))
        scene.fakes(claude={"result": SAID}, gadfly={"readers": {"reading-": "rests", f"reading-{part[:16]}": "gap"}})
        out = done_turn(scene, handle)
        self.assertEqual(out["decision"], "block")  # the turn does not end on it: the worker settles it first
        self.assertNotIn("hookSpecificOutput", out)  # the block alone, which the session reads too
        self.assertEqual(under(out["reason"], other), [f"✗ {words.STATE_FAILED}  {S}"])  # under its task, its state
        again = scene.hook("Stop", stop_hook_active=True)  # the turn that went on for it: no second send-back
        self.assertNotIn("decision", again)

    def test_a_turn_held_open_shows_one_text_the_block_that_the_person_and_the_session_both_read(self):
        other = "Every note keeps its tags."
        scene, handle = tasked(self, second=other)
        part = claims.claim_id("", S, plan_of(scene, P))
        scene.fakes(claude={"result": SAID}, gadfly={"readers": {"reading-": "rests", f"reading-{part[:16]}": "gap"}})
        out = done_turn(scene, handle)
        self.assertEqual(out["decision"], "block")
        self.assertNotIn("systemMessage", out)  # the host shows the reason to the person
        self.assertNotIn("hookSpecificOutput", out)  # and prints every field beside it too: nothing stands there
        lines = out["reason"].splitlines()
        self.assertTrue(lines[0].startswith(f"{words.BLOCK_NAME}{words.SEP}"), lines[0])  # the block, one line a task
        self.assertEqual(under(out["reason"], other), [f"✗ {words.STATE_FAILED}  {S}"])  # what did not hold
        self.assertEqual(lines[-1], words.BLOCK_GOES_ON)
        told = scene.hook("SessionStart", source="startup")["hookSpecificOutput"]["additionalContext"]
        self.assertIn(words.SETTLE, told.splitlines())  # how to settle each state: told once, as a session starts

    def test_with_the_check_off_only_a_command_that_failed_in_the_turn_holds_it_open(self):
        other = "Every note keeps its tags."
        scene, handle = tasked(self, second=other)
        part = claims.claim_id("", S, plan_of(scene, P))
        scene.fakes(claude={"result": SAID}, gadfly={"readers": {"reading-": "rests", f"reading-{part[:16]}": "gap"}})
        self.assertEqual(done_turn(scene, handle)["decision"], "block")  # the check on: the part missing goes back
        machine.set_switch(scene.where, False)  # the person's /frame-loop off
        scene.hook("UserPromptSubmit", prompt="Tidy the readme.")
        scene.write("README.md", "A list of notes, tidied.\n")  # a file no piece carries
        out = scene.hook("Stop", stop_hook_active=False)
        self.assertNotIn("decision", out)  # a reader's earlier missing holds nothing open, nor is told again as new
        failing, its = tasked(self, passes=False)
        machine.set_switch(failing.where, False)
        held = done_turn(failing, its)  # the check off, and the piece's command failed in this very turn
        self.assertEqual(held["decision"], "block")
        self.assertEqual(under(held["reason"], TASK), [f"! {words.STATE_NOT_READ}  {P}"])  # its command failed now

    def test_a_mismatch_in_a_piece_that_predicted_it_could_stay_open_is_situated_there(self):
        scene, handle = tasked(self, opening=True)
        part = claims.claim_id("", S, plan_of(scene, P))
        scene.fakes(claude={"result": SAID}, gadfly={"readers": {"reading-": "rests", f"reading-{part[:16]}": "gap"}})
        out = done_turn(scene, handle)
        self.assertEqual(out["decision"], "block")  # a part a row predicted could stay open goes back all the same
        self.assertEqual(under(out["reason"], TASK), [f"✗ {words.STATE_FAILED}  {S}"])

    def test_a_task_whose_own_words_did_not_pass_goes_back_as_the_task_and_a_part_as_its_row(self):
        states = (("gap", words.STATE_FAILED), ("unclear", words.OPEN), ("waver", words.OPEN))
        for reader, state in states:
            with self.subTest(
                reader=reader
            ):  # its own words, on its line: missing fails; not seen or not sure stays open
                scene, handle = tasked(self)
                task, part = row_id(scene, TASK), claims.claim_id("", R, plan_of(scene, P))
                readers = {"reading-": "rests", f"reading-{task[:16]}": reader, f"reading-{part[:16]}": "rests"}
                scene.fakes(claude={"result": SAID}, gadfly={"readers": readers})
                out = done_turn(scene, handle)
                self.assertEqual(out["decision"], "block")
                row = next(line for line in out["reason"].splitlines() if TASK in line)
                self.assertTrue(row.lstrip()[2:].startswith(state), row)
        tags = "Every note keeps its tags."
        for reader, state in (("waver", words.STATE_NOT_SURE), ("unclear", words.STATE_NOT_SEEN)):
            with self.subTest(part=reader):  # a part of it: listed under the task it rests on
                alone, other = tasked(self, second=tags)
                part_ = claims.claim_id("", S, plan_of(alone, P))
                readers = {"reading-": "rests", f"reading-{part_[:16]}": reader}
                alone.fakes(claude={"result": SAID}, gadfly={"readers": readers})
                out = done_turn(alone, other)
                self.assertEqual(out["decision"], "block")
                waver = reader == "waver"  # the reader answered otherwise when asked again: said so, beside its words
                said = f"{S}{words.SEP}{words.BLOCK_DOUBT_UNSETTLED}" if waver else S
                self.assertEqual(
                    under(out["reason"], tags),
                    [f"{words.PIECE_MARKS[{'waver': 'doubt', 'unclear': 'silent'}[reader]]} {state}  {said}"],
                )

    def test_a_plan_proposed_as_it_stands_with_the_reason_about_a_task_lets_the_person_dismiss_it(self):
        other = "Every note keeps its tags."
        scene, handle = tasked(self, second=other)
        part = claims.claim_id("", S, plan_of(scene, P))
        scene.fakes(claude={"result": SAID}, gadfly={"readers": {"reading-": "rests", f"reading-{part[:16]}": "gap"}})
        done_turn(scene, handle)
        found = "A note with no tags is listed with an empty pair of brackets."
        ident = scene.propose(relaid(scene, other, {"words": found, "about": other}))["id"]
        kept = writer.read(scene.where, ident)[0]
        row = next(each for each in kept["items"] if each["words"] == other)
        self.assertEqual(
            row["ask"], words.RECOIL_DISMISS.format(words=found.rstrip("."))
        )  # asked of the person in the picker
        code, said = scene.approving(ident, "--ticked", "0,1,2")
        self.assertEqual(code, 0, said)
        closed = next(each for each in claims.load(scene.project).frames[""]["claims"] if each["words"] == other)
        self.assertEqual((closed["state"], closed["whose"]), ("rest", "person"))
        self.assertEqual(closed["ground"], words.RECOIL_DISMISSED.format(words=found))
        self.assertEqual(scene.standing("", other).tension, "rest")
        self.assertEqual(scene.standing("", TASK).tension, "fulfilled")  # R passed, and P's own row is unchanged
        self.assertEqual(
            len([each for each in claims.load(scene.project).frames[""]["claims"] if each["words"] == P]), 1
        )
        out = done_turn(scene, handle)
        self.assertNotIn("decision", out)  # its mismatch is under a task the person closed: it recoils no more
        head = shown(out).splitlines()[0]
        counted = words.SEP.join([f"1 {words.FULFILLED}", words.BLOCK_CLOSED.format(n=1)])
        self.assertIn(f"{words.SEP}{counted}{words.SEP}", head)  # closed, never passed: «1 passed · 1 closed by you»

    def test_a_plan_changed_under_a_task_with_the_reason_about_it_is_a_reframe_never_a_dismissal(self):
        other = "Every note keeps its tags."
        scene, handle = tasked(self, second=other)
        said = {"words": "S came back missing.", "about": other, "kept": True}  # a draft's own say is never taken
        draft = relaid(scene, other, said, part="An empty list prints a line that says so.")  # under the task
        kept = writer.read(scene.where, scene.propose(draft)["id"])[0]
        self.assertNotIn("kept", kept["reason"])  # the check under the task changed: the plan does not stand
        self.assertNotIn("ask", next(each for each in kept["items"] if each["words"] == other))
        code, told = scene.approving(kept["id"], "--ticked", "0,1,2")
        self.assertEqual(code, 0, told)
        self.assertEqual(scene.standing("", other).tension, "open")  # reframed, to be checked again: not closed

    def test_a_dismissal_asks_only_that_what_rests_on_its_task_stand_as_it_was(self):
        other = "Every note keeps its tags."
        scene, _ = tasked(self, second=other)
        said = {"words": "S came back not sure.", "about": other}
        kept = writer.read(scene.where, scene.propose(relaid(scene, other, said, check="test -f /x"))["id"])[0]
        self.assertTrue(kept["reason"].get("kept"))  # the command changed rests on no task: beside, never under it
        self.assertIn("ask", next(each for each in kept["items"] if each["words"] == other))

    def test_a_task_the_person_closed_stays_closed_when_the_plan_is_laid_out_again(self):
        other = "Every note keeps its tags."
        scene, _ = tasked(self, second=other)
        first = scene.propose(relaid(scene, other, {"words": "Not sure of it.", "about": other}))["id"]
        self.assertEqual(scene.approving(first, "--ticked", "0,1,2")[0], 0)
        self.assertEqual(scene.standing("", other).tension, "rest")  # dismissed
        second = scene.propose(relaid(scene, other, {"words": "Not sure of it either.", "about": TASK}))["id"]
        self.assertEqual(scene.approving(second, "--ticked", "0,1,2")[0], 0)
        self.assertEqual(scene.standing("", TASK).tension, "rest")  # the second dismissal
        self.assertEqual(scene.standing("", other).tension, "rest")  # and the first kept, though laid out again

    def test_one_proposal_reframes_a_task_its_piece_and_a_part_at_once(self):
        other = "Every note keeps its tags."
        scene, _ = tasked(self, second=other)
        task, piece, part = "Every note keeps the tags it was given.", "Notes come out as they went in.", "S anew."
        about = {"words": "S came back not sure.", "about": S}  # the reason about one of them
        ident = scene.propose(relaid(scene, task, about, piece=piece, part=part))["id"]
        code, said = scene.approving(ident, "--ticked", "0,1,2")
        self.assertEqual(code, 0, said)
        frame = claims.load(scene.project).frames[""]
        rows = {each["words"] for each in frame["claims"]}
        parts = {each["words"] for row in frame["claims"] for each in (row.get("ledger") or {}).get("parts") or []}
        self.assertLessEqual({task, piece}, rows)  # every row the plan words anew, in one proposal
        self.assertIn(part, parts)
        self.assertFalse({other, P} & rows or S in parts)
        self.assertIn("every row at once", words.SETTLE)  # and the session is told so, as it starts

    def test_a_reframe_may_give_its_reason_about_a_part_of_a_piece(self):
        other = "Every note keeps its tags."
        scene, _ = tasked(self, second=other)
        said = scene.propose(relaid(scene, other, {"words": "S came back not sure.", "about": S}))
        self.assertEqual(said["faults"], [])  # a part's words name what the reframe is about as a row's do
        self.assertIsNotNone(said["id"])

    def test_a_step_a_reframe_drops_leaves_its_task_with_the_steps_it_kept(self):
        scene = Scene(self)
        scene.write("README.md", "A list of notes.\n")
        scene.commit()
        sorts, numbers = "The list sorts notes.", "The list numbers notes."
        first = lay(
            [declared("UP1", TASK), entry("R", R, rests=[on_item("UP1")]), entry("S", S, rests=[on_item("UP1")])],
            [(sorts, ["R"]), (numbers, ["S"])],
        )
        self.assertTrue(scene.picked(first, "--ticked", "0,1,2")["approved"])
        reason = {"words": "The numbers are not wanted.", "about": TASK}
        again = lay([declared("UP1", TASK), entry("R", R, rests=[on_item("UP1")])], [(sorts, ["R"])], reason=reason)
        code, said = scene.approving(scene.propose(again)["id"], "--ticked", "0,1")
        self.assertEqual(code, 0, said)
        rows = [each["words"] for each in claims.load(scene.project).frames[""]["claims"]]
        self.assertEqual(rows, [TASK, sorts])  # the dropped step's piece is gone: nothing left not done under the task

    def test_a_reframe_takes_the_place_of_the_piece_it_lays_out_again(self):
        other = "Every note keeps its tags."
        scene, handle = tasked(self, second=other)
        reframed = "Notes come out in the order they came in."
        about = {"words": "S came back missing.", "about": P}
        ident = scene.propose(relaid(scene, other, about, piece=reframed))["id"]
        code, said = scene.approving(ident, "--ticked", "0,1,2")
        self.assertEqual(code, 0, said)
        rows = [each["words"] for each in claims.load(scene.project).frames[""]["claims"]]
        self.assertIn(reframed, rows)
        self.assertNotIn(P, rows)  # displaced by the piece that lays its parts out again, never kept beside it
        self.assertEqual(
            len(claims.load(scene.project).frames[""]["holds"]), 1
        )  # its command once, under its new piece

    def test_a_plan_shown_by_its_commands_alone_is_told_as_its_block_with_the_overlap_the_sessions(self):
        scene = Scene(self)
        ok = shlex.quote(str(scene.outside / "pass"))
        (scene.outside / "pass").write_text("yes\n", "utf-8")
        items = [
            declared("UP1", TASK),
            entry("C", "The list tests pass.", by_command("Run them.", f"test -f {ok}"), [on_item("UP1")]),
            entry("D", "The order tests pass.", by_command("Run those.", f"test -f {ok}"), [on_item("UP1")]),
        ]
        ident = scene.propose(lay(items, [(P, ["C"]), (RISKY, ["D"])]))["id"]
        code, said = scene.approving(ident, "--ticked", "0,1,2")
        self.assertEqual(code, 0, said)
        machine.set_switch(scene.where, True)
        scene.hook("UserPromptSubmit", prompt="On.")
        scene.fakes(claude={"result": SAID}, gadfly={"readers": {"reading-": "rests"}})  # its task read in its words
        named = reading.handles(claims.load(scene.project))
        first, second = (named[("", row_id(scene, said_))] for said_ in (P, RISKY))
        scene.hook("UserPromptSubmit", prompt="Go.")
        for n, (handle, text) in enumerate(((first, "sorted\0\n"), (second, "sorted\0in order\n"))):
            scene.shell(f": frame-loop carries {handle}", call=f"o-{n}-carries")
            scene.write("list.bin", text)  # both pieces change it, a file held whole
            scene.shell(f": frame-loop done {handle}", call=f"o-{n}-done")

        def unknown(owners, cid, paths):  # its owner not known, as past a chain begun again: each holds it whole
            return [path for path in paths if path == "list.bin"]

        with mock.patch.object(pieces, "_whole", unknown):  # so an overlap is told
            person = shown(scene.hook("Stop", stop_hook_active=False))
        self.assertRegex(person.splitlines()[0], r"^frame-loop · (\d+) of \1 tasks? passed")  # every task
        overlap = words.pieces_overlap(sorted([P, RISKY]), ["list.bin"])
        self.assertNotIn(overlap, person)  # the session's alone
        self.assertIn(overlap, [row for row in machine.logged(scene.where) if row.get("event") == "turn"][-1]["said"])

    def test_a_contract_broken_at_a_done_opens_the_pieces_across_it_until_it_holds(self):
        scene = Scene(self)
        ok, fits = (shlex.quote(str(scene.outside / name)) for name in ("pass", "fits"))
        (scene.outside / "pass").write_text("yes\n", "utf-8")
        (scene.outside / "fits").write_text("yes\n", "utf-8")
        user = "Saved notes load in the viewer."
        contract = {"how": "contract", "words": "Run it.", "command": f"test -f {fits}", "provider": P}
        items = [
            declared("UP1", TASK),
            declared("UP2", user),
            entry("C", "The list tests pass.", by_command("Run them.", f"test -f {ok}"), [on_item("UP1")]),
            entry("D", "The viewer tests pass.", by_command("Run those.", f"test -f {ok}"), [on_item("UP2")]),
            entry("K", "The viewer reads the list's format.", {**contract, "dependents": [RISKY]}, [on_item("UP2")]),
        ]
        ident = scene.propose(lay(items, [(P, ["C"]), (RISKY, ["D"])]))["id"]
        kept = writer.read(scene.where, ident)[0]
        pact = next(each for each in kept["holds"] if "contract" in each)
        self.assertEqual(pact["contract"], {"provider": P, "dependents": [RISKY]})  # it joins the two pieces
        code, said = scene.approving(ident, "--ticked", "0,1,2,3")
        self.assertEqual(code, 0, said)
        machine.set_switch(scene.where, True)
        scene.hook("UserPromptSubmit", prompt="On.")
        scene.fakes(claude={"result": SAID}, gadfly={"readers": {"reading-": "rests"}})
        named = reading.handles(claims.load(scene.project))
        first, second = (named[("", row_id(scene, said_))] for said_ in (P, RISKY))

        def turn(markers, files):
            scene.hook("UserPromptSubmit", prompt="Go.")
            scene.shell(f": frame-loop {markers[0]}", call=f"k-{len(scene.calls())}-carries")
            for path, text in files.items():
                scene.write(path, text)
            for n, marker in enumerate(markers[1:]):
                scene.shell(f": frame-loop {marker}", call=f"k-{len(scene.calls())}-{n}")
            return scene.hook("Stop", stop_hook_active=False)

        both = (f"carries {first}", f"done {first}")
        turn(both, {"list.py": "notes = 1\n"})  # each piece in a turn of its own, so each keeps its own files
        turn((f"carries {second}", f"done {second}"), {"view.py": "shown = 1\n"})
        self.assertEqual(scene.standing("", user).tension, "fulfilled")
        (scene.outside / "fits").unlink()  # the provider's work no longer fits what the viewer reads
        out = turn(both, {"list.py": "notes = 2\n"})  # the provider's own file alone
        self.assertEqual(scene.standing("", RISKY).tension, "open")  # opened across the contract, from its provider
        self.assertEqual(scene.standing("", user).tension, "open")
        self.assertEqual(out["decision"], "block")
        contract = [line for line in shown(out).splitlines() if "The viewer reads the list's format." in line]
        self.assertTrue(contract and words.STATE_FAILED in contract[0], shown(out))  # its row says why, whole
        (scene.outside / "fits").write_text("yes\n", "utf-8")
        turn(both, {"list.py": "notes = 3\n"})
        self.assertEqual(scene.standing("", RISKY).tension, "fulfilled")  # it holds again: nothing across it is open
        self.assertEqual(scene.standing("", user).tension, "fulfilled")

    def test_a_contract_broken_between_two_extras_holds_the_turn_open_by_itself(self):
        scene = Scene(self)
        pact = {"how": "contract", "words": "Run it.", "command": "false", "provider": P}
        items = [entry("R", R), entry("S", S), entry("K", "The viewer reads the list.", {**pact, "dependents": [Q]})]
        ident = scene.propose(lay(items, [(P, ["R"]), (Q, ["S"])]))["id"]
        self.assertEqual(scene.approving(ident, "--ticked", "0,1")[0], 0)
        machine.set_switch(scene.where, True)
        scene.hook("UserPromptSubmit", prompt="On.")
        scene.fakes(claude={"result": SAID}, gadfly={"readers": {"reading-": "rests"}})
        first = reading.handles(claims.load(scene.project))[("", row_id(scene, P))]
        scene.hook("UserPromptSubmit", prompt="Go.")
        scene.shell(f": frame-loop carries {first}", call="pact-carries")
        scene.write("list.py", "notes = 1\n")
        scene.shell(f": frame-loop done {first}", call="pact-done")
        out = scene.hook("Stop", stop_hook_active=False)
        self.assertEqual(out.get("decision"), "block", out)  # no task above either piece: the contract alone

    def test_a_task_is_never_read_while_a_contract_under_it_does_not_hold(self):
        scene = Scene(self)
        ok, fits = (shlex.quote(str(scene.outside / name)) for name in ("pass", "fits"))
        (scene.outside / "pass").write_text("yes\n", "utf-8")  # the provider's work does not fit yet: no «fits»
        user = "Saved notes load in the viewer."
        contract = {"how": "contract", "words": "Run it.", "command": f"test -f {fits}", "provider": P}
        items = [
            declared("UP1", TASK),
            declared("UP2", user),
            entry("C", "The list tests pass.", by_command("Run them.", f"test -f {ok}"), [on_item("UP1")]),
            entry("D", "The viewer tests pass.", by_command("Run those.", f"test -f {ok}"), [on_item("UP2")]),
            entry("K", "The viewer reads the list's format.", {**contract, "dependents": [RISKY]}, [on_item("UP2")]),
        ]
        code, said = scene.approving(
            scene.propose(lay(items, [(P, ["C"]), (RISKY, ["D"])]))["id"], "--ticked", "0,1,2,3"
        )
        self.assertEqual(code, 0, said)
        machine.set_switch(scene.where, True)
        scene.hook("UserPromptSubmit", prompt="On.")
        scene.fakes(claude={"result": SAID}, gadfly={"readers": {"reading-": "rests"}})
        named = reading.handles(claims.load(scene.project))
        first, second = (named[("", row_id(scene, said_))] for said_ in (P, RISKY))

        def turn(handle, files):
            scene.hook("UserPromptSubmit", prompt="Go.")
            scene.shell(f": frame-loop carries {handle}", call=f"t-{len(scene.calls())}-0")
            for path, text in files.items():
                scene.write(path, text)
            scene.shell(f": frame-loop done {handle}", call=f"t-{len(scene.calls())}-1")
            scene.hook("Stop", stop_hook_active=False)

        def task_read() -> list:
            return [f for f in asked(scene, "reading-") if f["inputs"][0]["text"] == reading.question(user)]

        turn(first, {"list.py": "notes = 1\n"})
        turn(second, {"view.py": "shown = 1\n"})  # its done runs the contract, which does not hold
        self.assertEqual(task_read(), [])  # not due: never read while the contract under it fails
        self.assertEqual(scene.standing("", user).tension, "open")
        (scene.outside / "fits").write_text("yes\n", "utf-8")
        turn(second, {"view.py": "shown = 2\n"})  # the contract holds now: the task is due, and read
        self.assertEqual(len(task_read()), 1)
        self.assertEqual(scene.standing("", user).tension, "fulfilled")

    def test_a_contract_names_steps_of_the_order(self):
        contract = {"how": "contract", "words": "Run it.", "command": "true", "provider": P, "dependents": ["nowhere"]}
        items = [declared("UP1", TASK), entry("R", R, rests=[on_item("UP1")]), entry("K", "A fits B.", contract)]
        faults = Scene(self).propose(lay(items, [(P, ["R"])]))["faults"]
        expect = words.unformed(claims.Unformed("ledger.items[2].check", "contract-steps", [P, "nowhere"]))
        self.assertEqual(faults, [expect])  # every step it names must be one of the order

    def test_a_task_due_once_a_piece_of_commands_alone_is_done_is_read_in_that_turn(self):
        scene = Scene(self)
        ok = shlex.quote(str(scene.outside / "pass"))
        (scene.outside / "pass").write_text("yes\n", "utf-8")
        items = [
            declared("UP1", TASK),
            entry("R", R, rests=[on_item("UP1")]),
            entry("C", "The list tests pass.", by_command("Run them.", f"test -f {ok}")),
            entry("D", "The order tests pass.", by_command("Run those.", f"test -f {ok}"), [on_item("UP1")]),
        ]
        ident = scene.propose(lay(items, [(P, ["R", "C"]), (RISKY, ["D"])]))["id"]
        code, said = scene.approving(ident, "--ticked", "0,1,2")
        self.assertEqual(code, 0, said)
        machine.set_switch(scene.where, True)
        scene.hook("UserPromptSubmit", prompt="On.")
        scene.fakes(claude={"result": SAID}, gadfly={"readers": {"reading-": "rests"}})
        named = reading.handles(claims.load(scene.project))
        first, second = (named[("", row_id(scene, said_))] for said_ in (P, RISKY))
        done_turn(scene, first)  # R read and passed; the task waits for the other piece
        self.assertEqual(scene.standing("", TASK).tension, "open")
        scene.hook("UserPromptSubmit", prompt="Go on.")
        scene.shell(f": frame-loop carries {second}", call="q-0")
        scene.write("order.py", "order = 1\n")
        scene.shell(f": frame-loop done {second}", call="q-1")
        scene.hook("Stop", stop_hook_active=False)  # a done that reads nothing of its own: the task is due all the same
        self.assertEqual(scene.standing("", TASK).tension, "fulfilled")

    def test_a_piece_left_undone_or_opened_again_where_it_holds_a_task_goes_back_to_the_worker(self):
        scene, handle = tasked(self)
        done_turn(scene, handle)
        self.assertEqual(scene.standing("", TASK).tension, "fulfilled")
        scene.hook("UserPromptSubmit", prompt="One more thing.")
        scene.write("list.py", "notes = sorted(notes, reverse=True)\n")  # its files change, and it is not done again
        out = scene.hook("Stop", stop_hook_active=False)
        self.assertEqual(out["decision"], "block")
        self.assertEqual(under(out["reason"], TASK), [f"~ {words.PIECE_STATES['reopened']}  {P}"])  # under its task
        self.assertNotIn("decision", scene.hook("Stop", stop_hook_active=True))  # once a turn

    def test_a_row_not_seen_or_not_sure_leaves_its_task_open_and_only_a_no_or_a_failed_command_fails_it(self):
        second = "Notes can be found by a word."
        for reader, row in (("unclear", words.STATE_NOT_SEEN), ("waver", words.STATE_NOT_SURE)):
            with self.subTest(reader=reader):
                scene, handle = tasked(self, second=second)
                part = claims.claim_id("", S, plan_of(scene, P))[:16]  # S rests on the second task alone
                readers = {"reading-": "rests", f"reading-{part}": reader}
                scene.fakes(claude={"result": SAID}, gadfly={"readers": readers})
                scene.hook("UserPromptSubmit", prompt="Go.")
                scene.shell(f": frame-loop carries {handle}", call="c")
                scene.write("list.py", "notes = sorted(notes)\n")
                scene.shell(f": frame-loop done {handle}", call="d")
                block = shown(scene.hook("Stop", stop_hook_active=False)).splitlines()
                task = next(line for line in block if second in line).lstrip()
                self.assertTrue(task.startswith(f"{words.TASK_MARKS['open']} {words.OPEN}"), task)  # never failed
                self.assertTrue(any(row in line and S in line for line in block), block)  # the row says why
        scene, handle = tasked(self, passes=False)  # its command fails: that is a no, and the task failed
        scene.hook("UserPromptSubmit", prompt="Go.")
        scene.shell(f": frame-loop carries {handle}", call="c")
        scene.write("list.py", "notes = sorted(notes)\n")
        scene.shell(f": frame-loop done {handle}", call="d")
        block = shown(scene.hook("Stop", stop_hook_active=False)).splitlines()
        task = next(line for line in block if TASK in line).lstrip()
        self.assertTrue(task.startswith(f"{words.TASK_MARKS['failed']} {words.STATE_FAILED}"), task)

    def test_a_piece_not_read_now_holds_open_only_the_tasks_its_failing_part_reaches_as_the_band_counts(self):
        second = "Notes can be found by a word."
        scene, handle = tasked(self, second=second)
        unseen = claims.claim_id("", S, plan_of(scene, P))[:16]  # S rests on the second task alone
        scene.fakes(claude={"result": SAID}, gadfly={"readers": {"reading-": "rests", f"reading-{unseen}": "unclear"}})
        work_on(scene, {"list.py": "notes = sorted(notes)\n"}, f"carries {handle}", f"done {handle}")
        band = {said: scene.standing("", said).tension for said in (TASK, second)}
        self.assertEqual(band, {TASK: "fulfilled", second: "open"})  # the band: S not seen holds its own task
        seen = hooks.see(scene.project)  # the piece is not read now: the status and /frame-loop, as the block
        state = {said: each for _, _, said, each, _, _ in hooks._task_rows(seen)}
        self.assertEqual((state[TASK], state[second]), ("rests", "doubt"))  # one count, the band's: told open
        head = hooks.frame_told(scene.project)
        self.assertIn(words.task_told(TASK, "rests", None), head.splitlines())

    def test_a_check_off_block_where_a_command_failed_says_check_off_on_its_head(self):
        scene, handle = tasked(self, passes=False)
        machine.set_switch(scene.where, False)
        scene.hook("UserPromptSubmit", prompt="Go.")
        scene.shell(f": frame-loop carries {handle}", call="c")
        scene.write("list.py", "notes = sorted(notes)\n")
        scene.shell(f": frame-loop done {handle}", call="d")
        block = shown(scene.hook("Stop", stop_hook_active=False)).splitlines()
        self.assertTrue(block, "a command ran and failed: the block is drawn")
        self.assertIn(words.BLOCK_SKIPPED, block[0].split(words.SEP))  # as the band beside it says, whatever failed

    def test_a_piece_carried_and_not_yet_declared_done_holds_no_turn_open(self):
        scene, handle = tasked(self)
        scene.hook("UserPromptSubmit", prompt="Start it.")
        scene.shell(f": frame-loop carries {handle}", call="c")  # in the middle of its work: a turn ends to wait
        scene.write("list.py", "notes = sorted(notes)\n")
        out = scene.hook("Stop", stop_hook_active=False)
        self.assertNotIn("decision", out)  # no problem shown, and no turn of the model spent on it
        self.assertEqual(shown(out), "")  # nothing checked: no block, the band's line counts it open
        self.assertEqual(scene.standing("", TASK).tension, "open")

    def test_a_piece_of_commands_done_again_with_no_work_changed_is_told_as_the_plans_block(self):
        scene = Scene(self)
        ok = shlex.quote(str(scene.outside / "pass"))
        (scene.outside / "pass").write_text("yes\n", "utf-8")
        items = [
            declared("UP1", TASK),
            entry("C", "The list tests pass.", by_command("Run them.", f"test -f {ok}"), [on_item("UP1")]),
        ]
        ident = scene.propose(lay(items, [(P, ["C"])]))["id"]
        code, said = scene.approving(ident, "--ticked", "0,1")
        self.assertEqual(code, 0, said)
        machine.set_switch(scene.where, True)
        scene.hook("UserPromptSubmit", prompt="On.")
        scene.fakes(claude={"result": SAID}, gadfly={"readers": {"reading-": "rests"}})
        handle = handle_for(scene, P)
        done_turn(scene, handle)
        scene.hook("UserPromptSubmit", prompt="Again.")
        scene.shell(f": frame-loop done {handle}", call="again")  # no work of its own: done again as it stands
        person = shown(scene.hook("Stop", stop_hook_active=False))
        self.assertRegex(person.splitlines()[0], r"^frame-loop · (\d+) of \1 tasks? passed")  # every task

    def test_a_piece_whose_checks_a_reframe_changed_runs_them_at_the_next_turns_end(self):
        other = "Every note keeps its tags."
        scene, handle = tasked(self, second=other)
        done_turn(scene, handle)
        ok = shlex.quote(str(scene.outside / "pass"))
        said = {"words": "Its check was too loose.", "about": P}
        changed = relaid(scene, other, said, check=f"test -s {ok}", rests=[on_item("UP1")])  # it holds the task
        self.assertEqual(scene.approving(scene.propose(changed)["id"], "--ticked", "0,1,2")[0], 0)
        scene.hook("UserPromptSubmit", prompt="Approved.")
        self.assertNotIn("decision", scene.hook("Stop", stop_hook_active=False))  # its new check ran there, and held
        scene.hook("UserPromptSubmit", prompt="Go on.")
        scene.write("README.md", "A list of notes, kept in order.\n")  # work elsewhere, no done: nothing owed
        self.assertNotIn("decision", scene.hook("Stop", stop_hook_active=False))

    def test_a_piece_of_commands_alone_is_never_counted_as_wanting_a_step(self):
        scene = Scene(self)
        ok = shlex.quote(str(scene.outside / "pass"))
        (scene.outside / "pass").write_text("yes\n", "utf-8")

        def laid(command, reason=None):
            items = [
                declared("UP1", TASK),
                entry("C", "The list tests pass.", by_command("Run them.", command), [on_item("UP1")]),
            ]
            return lay(items, [(P, ["C"])], reason=reason)

        code, said = scene.approving(scene.propose(laid(f"test -f {ok}"))["id"], "--ticked", "0,1")
        self.assertEqual(code, 0, said)
        machine.set_switch(scene.where, True)
        scene.hook("UserPromptSubmit", prompt="On.")
        scene.fakes(claude={"result": SAID}, gadfly={"readers": {"reading-": "rests"}})
        handle = handle_for(scene, P)
        done_turn(scene, handle)
        self.assertEqual(scene.standing("", P).tension, "fulfilled")
        again = laid(f"test -s {ok}", {"words": "Its check was too loose.", "about": P})
        self.assertEqual(scene.approving(scene.propose(again)["id"], "--ticked", "0,1")[0], 0)
        scene.hook("UserPromptSubmit", prompt="Approved.")  # done, its new command not run yet, and no step by design
        self.assertEqual(scene.standing("", P).tension, "unread")
        self.assertEqual(machine.live(scene.where, scene.session)["flags"].get("nostep", 0), 0)
        scene.write("notes.md", "More notes.\n")  # outside its footprint: it stays as it was done
        line = scene.ended().split("\n", 1)[0].split(words.SEP)
        self.assertNotIn(words.not_read("nostep", 1), line)
        self.assertEqual(machine.live(scene.where, scene.session)["flags"].get("nostep", 0), 0)

    def test_a_task_whose_kept_reading_did_not_pass_goes_back_at_a_later_turn_too(self):
        scene, handle = tasked(self)
        task, part = row_id(scene, TASK), claims.claim_id("", R, plan_of(scene, P))
        readers = {"reading-": "rests", f"reading-{task[:16]}": "waver", f"reading-{part[:16]}": "rests"}
        scene.fakes(claude={"result": SAID}, gadfly={"readers": readers})
        done_turn(scene, handle)  # its own words not sure, and nothing settled in that turn
        scene.hook("UserPromptSubmit", prompt="Anything else?")
        scene.write("README.md", "A list of notes, kept in order.\n")  # work of another file, nothing declared
        out = scene.hook("Stop", stop_hook_active=False)  # nothing read now: its doubt stands at its address
        self.assertEqual(out["decision"], "block", out)
        row = next(line for line in out["reason"].splitlines() if TASK in line)
        self.assertTrue(row.lstrip().startswith(f"· {words.OPEN}"), row)  # its kept doubt: open, its cause after

    def test_the_status_and_frame_loop_say_why_a_task_is_open_as_the_block_does(self):
        scene, handle = tasked(self)
        task, part = row_id(scene, TASK), claims.claim_id("", R, plan_of(scene, P))
        readers = {"reading-": "rests", f"reading-{task[:16]}": "waver", f"reading-{part[:16]}": "rests"}
        scene.fakes(claude={"result": SAID}, gadfly={"readers": readers})
        block = shown(done_turn(scene, handle))  # its pieces passed, its own words not sure
        row = next(line for line in block.splitlines() if TASK in line)  # the block's row
        why = row.rsplit(words.SEP, 1)[1]  # why, as the block says it; held open, Claude goes on with it there
        told = f"- {words.OPEN}: {TASK}{words.SEP}{why}"
        self.assertIn(told, scene.by_hand("status")[1].splitlines())  # never «open» alone, and its cause
        tasks = scene.by_hand("line", scene.session)[1]["tasks"]
        self.assertEqual(tasks, [words.open_task(1, TASK, "doubt", why)])  # /frame-loop: the block's own row
        self.assertTrue(tasks[0].startswith(f"  · {words.OPEN}  1  "), tasks)
        self.assertTrue(tasks[0].endswith(f"{TASK}{words.SEP}{why}"), tasks)

    def test_a_piece_whose_one_part_is_a_risk_taken_passes_by_its_command(self):
        scene, handle = tasked(self, risky="commanded")
        other = handle_for(scene, RISKY)
        row = next(each for each in claims.load(scene.project).frames[""]["claims"] if each["words"] == RISKY)
        self.assertEqual((row["state"], row["step"], row["predicts"]), ("open", None, "fulfilled"))  # nothing to read
        scene.hook("UserPromptSubmit", prompt="Go.")
        scene.shell(f": frame-loop carries {handle}", call="c-0")
        scene.write("list.py", "notes = sorted(notes)\n")
        for n, marker in enumerate((f"done {handle}", f"carries {other}", f"done {other}"), 1):
            scene.shell(f": frame-loop {marker}", call=f"c-{n}")
        scene.hook("Stop", stop_hook_active=False)
        self.assertEqual(scene.standing("", RISKY).tension, "fulfilled")  # its command held at its done
        self.assertEqual(scene.standing("", TASK).tension, "fulfilled")

    def test_a_piece_whose_unknown_needs_opening_stays_open_after_approval(self):
        scene, _ = tasked(self, risky="opening")
        row = next(each for each in claims.load(scene.project).frames[""]["claims"] if each["words"] == RISKY)
        self.assertEqual(row["state"], "open")
        self.assertNotEqual(scene.standing("", RISKY).tension, "rest")

    def test_a_parts_reading_counts_only_where_it_was_read_in_one_turn(self):
        scene, handle = tasked(self)
        work_on(scene, {"list.py": "notes = sorted(notes)\n"}, f"carries {handle}", f"done {handle}")
        rows = machine.readings(scene.where, claims.plans(scene.framed()))
        row = next(each for each in rows if each["claim"] == claims.claim_id("", R, plan_of(scene, P)))
        part = next(each for each in reading.part_claims(task_piece(scene)) if each["words"] == R)
        folder = (scene.where / row["runs"]).parent
        asked_ = json.loads((folder / "frame.json").read_text("utf-8"))
        self.assertTrue(reading._of(asked_, "", part, row))
        maker = {"kind": "kept-step", "steps": {reading.question(R): "\n".join(part["step"]["lines"])}}
        through_a_step = {
            **asked_,
            "relation": "the claim rests on a step's lines",
            "battery": {"kind": "branch", "maker": maker},
        }
        self.assertFalse(reading._of(through_a_step, "", part, row))  # read another way: not this part's reading

    def test_each_reader_reads_in_one_turn_and_none_thinks(self):
        self.assertEqual(reading.turn_reader(), reading.READERS[reading.LUNA])
        with mock.patch.dict(os.environ, {reading.READER_SETTING: "sonnet"}):
            self.assertEqual(reading.turn_reader(), reading.READERS[reading.SONNET])
        self.assertTrue(
            all(line["reasoning"] == "none" for line in reading.READERS.values())
        )  # a thinker talks itself out

    def test_a_task_whose_parts_passed_but_its_own_words_did_not_stays_open_and_says_why(self):
        whys = {"gap": None, "unclear": None, "waver": words.BLOCK_DOUBT_UNSETTLED}  # a cause where the state has none
        for reader, (state, why) in zip(whys, [(words.STATE_FAILED, each) for each in whys.values()]):
            with self.subTest(reader=reader):  # missing, not seen, or not sure: why, after its words
                scene, handle = tasked(self)
                task = row_id(scene, TASK)
                readers = {"reading-": "rests", f"reading-{task[:16]}": reader}
                scene.fakes(claude={"result": SAID}, gadfly={"readers": readers})
                scene.hook("UserPromptSubmit", prompt="Go.")
                scene.shell(f": frame-loop carries {handle}", call="t-0")
                scene.write("list.py", "notes = sorted(notes)\n")
                scene.shell(f": frame-loop done {handle}", call="t-1")
                person = shown(scene.hook("Stop", stop_hook_active=False)).splitlines()
                self.assertEqual(scene.standing("", TASK).tension, "open")  # what the parts together say falls short
                row = next(line for line in person if TASK in line)
                state = words.STATE_FAILED if reader == "gap" else words.OPEN  # not seen or not sure: open
                why = why or (words.STATE_NOT_SEEN if reader == "unclear" else None)  # its cause, after its words
                self.assertTrue(row.lstrip()[2:].startswith(state), row)  # its own words fell short
                self.assertTrue(row.endswith(f"{TASK} · {why}" if why else TASK), row)  # its cause, where it has one

    def test_a_task_is_not_read_before_every_piece_resting_on_it_passed(self):
        scene, handle = tasked(self, passes=False)
        work_on(scene, {"list.py": "notes = sorted(notes)\n"}, f"carries {handle}", f"done {handle}")
        self.assertEqual(asked(scene, "reading-"), [])  # its piece's command failed, so nothing is read
        self.assertEqual(scene.standing("", TASK).tension, "open")

    def test_a_task_whose_own_reading_could_not_run_is_owed_under_its_own_name(self):
        scene, handle = tasked(self)
        task = row_id(scene, TASK)
        scene.fakes(claude={"result": SAID}, gadfly={"readers": {"reading-": "rests", f"reading-{task[:16]}": "fail"}})
        work_on(scene, {"list.py": "notes = sorted(notes)\n"}, f"carries {handle}", f"done {handle}")
        turn = [row for row in machine.logged(scene.where) if row.get("event") == "turn"][-1]
        self.assertEqual(turn["owed"], [["", task]])  # the task, not the piece under it
        self.assertEqual(scene.standing("", TASK).tension, "unread")

    def test_a_part_that_needs_opening_is_read_by_none(self):
        scene = Scene(self)
        opening = entry("O", "Stores from an older version read the same.", None, rests=[on_item("UP1")], opening=True)
        ok = shlex.quote(str(scene.outside / "pass"))
        (scene.outside / "pass").write_text("yes\n", "utf-8")
        items = [
            declared("UP1", TASK),
            opening,
            entry("C", "The list tests pass.", by_command("Run them.", f"test -f {ok}")),
        ]
        ident = scene.propose(lay(items, [(P, ["O", "C"])]))["id"]
        self.assertEqual(scene.approving(ident, "--ticked", "0,1")[0], 0)
        machine.set_switch(scene.where, True)
        scene.fakes(claude={"result": SAID}, gadfly={"readers": {"reading-": "rests"}})
        handle = handle_for(scene, P)
        said = work_on(scene, {"list.py": "notes = sorted(notes)\n"}, f"carries {handle}", f"done {handle}")
        self.assertEqual(asked(scene, "reading-"), [])
        self.assertIn(words.read_line(P, "unread", "open", words.PIECE_NONE_READ), said)

    def test_a_piece_whose_judgment_could_not_run_is_owed_and_judged_at_the_next_turns_end(self):
        scene, handle = tasked(self)
        part = claims.claim_id("", R, plan_of(scene, P))
        scene.fakes(claude={"result": SAID}, gadfly={"readers": {"reading-": "rests", f"reading-{part[:16]}": "fail"}})
        done_turn(scene, handle)
        self.assertEqual(scene.standing("", P).tension, "unread")  # a part's reading could not run
        alert = machine.live(scene.where, scene.session)["alert"]
        self.assertTrue(alert.startswith(words.CHECK_FAILED.split("{")[0]), alert)  # a check that could not run
        scene.fakes(claude={"result": SAID}, gadfly={"readers": {"reading-": "rests"}})
        scene.turn(lambda: None)  # no work changed and no piece done again: owed, it is judged all the same
        self.assertEqual(scene.standing("", P).tension, "fulfilled")

    def test_a_task_due_and_not_read_is_never_told_as_wanting_a_step(self):
        scene, handle = tasked(self)
        task, part = row_id(scene, TASK), claims.claim_id("", R, plan_of(scene, P))
        readers = {"reading-": "rests", f"reading-{task[:16]}": "fail", f"reading-{part[:16]}": "rests"}
        scene.fakes(claude={"result": SAID}, gadfly={"readers": readers})
        done_turn(scene, handle)
        self.assertEqual(scene.standing("", TASK).tension, "unread")  # its reading could not run
        flags = machine.live(scene.where, scene.session)["flags"]
        self.assertEqual(flags.get("nostep", 0), 0)  # its step is made as it is read
        scene.fakes(claude={"result": SAID}, gadfly={"readers": {"reading-": "rests"}})
        scene.turn(lambda: None)  # no piece done, no work changed: a due task with no reading is read all the same
        self.assertEqual(scene.standing("", TASK).tension, "fulfilled")

    def test_a_task_over_pieces_of_commands_alone_is_read_in_its_own_words(self):
        for reader, tension in (("rests", "fulfilled"), ("gap", "open")):
            with self.subTest(reader=reader):
                scene = Scene(self)
                ok = shlex.quote(str(scene.outside / "pass"))
                (scene.outside / "pass").write_text("yes\n", "utf-8")
                check = by_command("Run them.", f"test -f {ok}")
                command = entry("C", "The list tests pass.", check, rests=[on_item("UP1")])
                ident = scene.propose(lay([declared("UP1", TASK), command], [(P, ["C"])]))["id"]
                self.assertEqual(scene.approving(ident, "--ticked", "0,1")[0], 0)
                machine.set_switch(scene.where, True)
                scene.fakes(claude={"result": SAID}, gadfly={"readers": {"reading-": reader}})
                handle = handle_for(scene, P)
                work_on(scene, {"list.py": "notes = sorted(notes)\n"}, f"carries {handle}", f"done {handle}")
                read = asked(scene, "reading-")
                self.assertEqual(
                    [frame["inputs"] for frame in read], [[{"id": "claim", "text": reading.question(TASK)}]]
                )
                self.assertEqual(scene.standing("", TASK).tension, tension)  # its own words, never its commands'
                self.assertEqual(task_claim(scene)["step"]["lines"], [TASK])  # no part under it: its words its line


ONE_FILE = (  # three tasks, each with one piece whose work lies in the one file the project holds
    ("Notes keep the order they came in.", "The list keeps notes in order.", "Listing shows the oldest note first."),
    ("A note can be taken out again.", "The list drops a note on request.", "Dropping a note leaves the rest."),
    ("The notes can be counted.", "The list says how many notes it holds.", "Counting gives the number of notes."),
)
ONE_FILE_LINES = (
    "def ordered(notes):\n    return list(notes)\n",
    "def drop(notes, note):\n    notes.remove(note)\n",
    "def count(notes):\n    return len(notes)\n",
)


def one_file(test):
    """A project of one file, app.py, and three tasks of the person's, each with one piece whose work is a stretch of
    that file, read by a part and checked by a command of its own; each piece worked in its own window and done in one
    turn, every reading resting. The scene, and the file as that turn left it."""
    scene = Scene(test)
    items, order = [], []
    for n, (task, said, part) in enumerate(ONE_FILE, 1):
        ok = scene.outside / f"ok-{n}"
        ok.write_text("yes\n", "utf-8")
        items += [
            declared(f"UP{n}", task),
            entry(f"R{n}", part, rests=[on_item(f"UP{n}")]),
            entry(f"C{n}", f"Check {n} passes.", by_command("Run it.", f"test -f {shlex.quote(str(ok))}")),
        ]
        order.append((said, [f"R{n}", f"C{n}"]))
    ident = scene.propose(lay(items, order))["id"]
    code, said = scene.approving(ident, "--ticked", ",".join(str(n) for n in range(2 * len(ONE_FILE))))
    assert code == 0, said
    machine.set_switch(scene.where, True)
    scene.hook("UserPromptSubmit", prompt="On.")  # the person's switch, taken
    scene.fakes(claude={"result": SAID}, gadfly={"readers": {"reading-": "rests"}})
    handles = reading.handles(claims.load(scene.project))
    steps, text = [], ""
    for (_, said, _), lines in zip(ONE_FILE, ONE_FILE_LINES):
        handle = handles[("", row_id(scene, said))]
        text += lines
        steps += [f"carries {handle}", ("app.py", text), f"done {handle}"]
    windowed(scene, *steps)
    return scene, text


def checked_again(scene, said):
    """What the piece's command gave at this turn's end, at the piece's address now; None where it did not run."""
    cid = row_id(scene, said)
    each = pieces.of(claims.load(scene.project))[("", cid)]
    held = chain(scene)
    at = pieces.address(
        scene.project,
        scene.where,
        held.snaps[-1].tree,
        "",
        each,
        pieces.footprint(scene.project, scene.where, held, cid),
    )
    return dict(held.snaps[-1].checked).get(pieces.checked_at("", each["holds"][0], at))


class OneFileTests(unittest.TestCase):
    """In a project whose pieces all live in one file, a change opens only the piece whose own lines it touches, and
    the task above it; a line outside every piece's own lines opens none, and nothing is read again."""

    def test_a_line_outside_every_pieces_own_lines_opens_no_piece_and_no_task(self):
        scene, text = one_file(self)
        for task, _, _ in ONE_FILE:
            self.assertEqual(scene.standing("", task).tension, "fulfilled", task)
        read = len(asked(scene, "reading-"))
        self.assertEqual(read, 2 * len(ONE_FILE))  # each part, then each task, once
        said = windowed(scene, ("app.py", "# The notes, kept in a list.\n" + text))  # in no piece's window
        self.assertFalse(any(words.STATE_OPEN_AGAIN in line for line in said), said)
        for task, piece_words, _ in ONE_FILE:
            self.assertEqual(scene.standing("", task).tension, "fulfilled", task)
            self.assertEqual(scene.standing("", piece_words).tension, "fulfilled", piece_words)
        self.assertEqual(len(asked(scene, "reading-")), read)  # no reading made again
        self.assertEqual([checked_again(scene, said) for _, said, _ in ONE_FILE], ["held"] * len(ONE_FILE))

    def test_a_command_that_no_longer_holds_opens_its_piece_and_its_task_alone(self):
        scene, text = one_file(self)
        read = len(asked(scene, "reading-"))
        (scene.outside / "ok-1").unlink()  # the first piece's command no longer holds
        windowed(scene, ("app.py", "# The notes, kept in a list.\n" + text))  # its files changed: run again
        (task, piece_words, _), *rest = ONE_FILE
        self.assertEqual(checked_again(scene, piece_words), "failed")
        self.assertNotEqual(scene.standing("", task).tension, "fulfilled")
        self.assertNotEqual(scene.standing("", piece_words).tension, "fulfilled")
        for task, piece_words, _ in rest:
            self.assertEqual(scene.standing("", task).tension, "fulfilled", task)
            self.assertEqual(scene.standing("", piece_words).tension, "fulfilled", piece_words)
        self.assertEqual(len(asked(scene, "reading-")), read)

    def test_a_change_inside_one_pieces_own_lines_opens_it_and_its_task_alone(self):
        scene, text = one_file(self)
        read = len(asked(scene, "reading-"))
        said = windowed(scene, ("app.py", text.replace("len(notes)", "len(notes) + 0")))  # the third piece's line
        (task, piece_words, _), *_ = ONE_FILE[2:]
        reopened = [line for line in said if words.BLOCK_REOPENED.split("{")[0] in line]
        self.assertEqual(reopened, [words.piece_reopened(piece_words, ["app.py"])])
        self.assertNotEqual(scene.standing("", task).tension, "fulfilled")
        self.assertNotEqual(scene.standing("", piece_words).tension, "fulfilled")
        for task, piece_words, _ in ONE_FILE[:2]:
            self.assertEqual(scene.standing("", task).tension, "fulfilled", task)
            self.assertEqual(scene.standing("", piece_words).tension, "fulfilled", piece_words)
        self.assertEqual(len(asked(scene, "reading-")), read)  # an opened piece waits for its done to be read again


if __name__ == "__main__":
    unittest.main()
