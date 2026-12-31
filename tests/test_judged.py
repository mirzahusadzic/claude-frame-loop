"""A piece is judged once: at the turn's end that declares it done, and only where its commands held, one review answers
for every row of it, over the piece's own work. The judgment is kept by the piece's address, so the same content under
the same rows is judged once, and a piece is never read turn by turn. A task above the pieces passes with them."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import itertools
import json
import shlex
import unittest
from unittest import mock

from reviewed import asked, locked_out, tasks_asked
from scene import Scene, by_command, claim, declared, entry, lay, never_finished, on_item, shown, told_rows
from test_checked import counted, passing
from test_footprint import Q, chain, windowed, work_on
from test_pieces import P, R, S

from frameloop import claims, hooks, ledger, machine, recoil, review, steps, words
from frameloop import piece as pieces
from frameloop import proposal as writer


def row_id(scene, said, place=""):
    frame = claims.load(scene.project).frames[place]
    row = next(each for each in frame["claims"] if each["words"] == said)
    return claims.row_id(place, row)


def handle_for(scene, said, place=""):
    return steps.handles(claims.load(scene.project))[(place, row_id(scene, said, place))]


def plan_of(scene, said, place=""):
    frame = claims.load(scene.project).frames[place]
    row = next(each for each in frame["claims"] if each["words"] == said)
    return claims.plan_of(row)


WHY = "The line changes the work."  # the stand-in reviewer's sentence for every row


MEANT = "A note added twice means the same words added two times."


def judging(test, passes=True, stood=()):
    """A piece P approved with its command, the check on, and the stand-in reviewer saying yes to every row.
    Each file of `stood` is written before the plan, as work that stands before the piece."""
    scene = Scene(test)
    scene.write("README.md", "A list of notes.\n")  # work that stands before the piece
    for path, text in dict(stood).items():
        scene.write(path, text)
    handle, command = counted(scene, on=True)
    passing(scene, passes)
    machine.set_switch(scene.where, True)
    scene.fakes()
    return scene, handle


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
        writer = "\n".join(call["stdin"] for call in scene.calls())
        self.assertIn("FIRST = 1", writer)
        self.assertNotIn(words.outside_plan(1).split("{")[0], json.dumps(out))

    def test_every_row_is_asked_in_one_review_as_the_piece_is_done_and_at_no_other_turn(self):
        scene, handle = judging(self, stood={"list.py": "notes = []\n"})  # its file, as it stands before the piece
        work_on(scene, {"list.py": "notes = sorted(notes)\n"}, f"carries {handle}")
        self.assertEqual(asked(scene), [])  # a turn of its work asks nothing
        said = work_on(scene, {"list.py": "notes = sorted(notes, key=added)\n"}, f"carries {handle}", f"done {handle}")
        self.assertEqual(asked(scene), [[R, S]])
        address = dict(chain(scene).snaps[-1].addresses)[row_id(scene, P)]
        kept = review.kept(scene.where, plan_of(scene, P), address)
        self.assertEqual({row: review.said(kept, row)[0] for row in (R, S)}, {R: "rests", S: "rests"})
        self.assertTrue(any(line.startswith(words.READ.split("«")[0]) and P in line for line in said), said)
        work_on(scene, {"other.py": "unrelated\n"})
        self.assertEqual(len(asked(scene)), 1)  # no turn after it asks again

    def test_a_judgment_kept_at_the_pieces_address_is_its_judgment_again(self):
        never_finished(self)
        scene, handle = judging(self)
        work_on(scene, {"list.py": "notes = sorted(notes)\n"}, f"carries {handle}", f"done {handle}")
        self.assertEqual(len(asked(scene)), 1)
        work_on(scene, {"list.py": "notes = reversed(notes)\n"})  # open again
        said = work_on(scene, {"list.py": "notes = sorted(notes)\n"}, f"carries {handle}", f"done {handle}")  # as done
        self.assertEqual(len(asked(scene)), 1)  # the same content under the same rows: judged once
        self.assertTrue(any(P in line for line in said), said)
        work_on(scene, {"list.py": "notes = list(notes)\n"}, f"carries {handle}", f"done {handle}")
        self.assertEqual(len(asked(scene)), 2)

    def test_a_piece_done_with_the_check_off_is_read_at_the_first_turns_end_with_it_on(self):
        scene, handle = judging(self)
        scene.by_hand("switch", "off")
        work_on(scene, {"list.py": "notes = sorted(notes)\n"}, f"carries {handle}", f"done {handle}")
        self.assertEqual(asked(scene), [])  # nothing asked with the check off
        scene.by_hand("switch", "on")
        work_on(scene, {})  # a turn that changes nothing: the piece is judged as it was done
        self.assertEqual(len(asked(scene)), 1)
        self.assertEqual(scene.standing("", P).tension, "fulfilled")

    def test_the_reach_of_a_frame_is_built_once_however_many_tasks_it_holds(self):
        scene, _ = tasked(self, also=("Notes can be exported.", "Notes can be shared."))
        seen = hooks.see(scene.project)
        with mock.patch.object(ledger, "reach", wraps=ledger.reach) as reach:
            shown = recoil.standings(seen.tree, seen.ticks, True, seen.sets, pieces=seen.pieces)
        self.assertEqual(len([key for key in shown if key[1] in {row_id(scene, TASK)}]), 1)
        self.assertEqual(reach.call_count, 1)  # once for the frame, not once a task

    def test_the_bands_line_carries_the_count_the_block_told_under_a_task_given_new_words_too(self):
        scene, handle = tasked(self)
        person = shown(done_turn(scene, handle))
        self.assertTrue(person.startswith("frame-loop · 1 of 1 task passed"), person)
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
        person = shown(scene.hook("Stop", stop_hook_active=False))  # no change: its new words are asked about alone
        self.assertTrue(person.startswith("frame-loop · 1 of 1 task passed"), person)
        self.assertEqual((asked(scene), tasks_asked(scene)), ([[R, S]], [[TASK], [worded]]))
        code, drawn = scene.by_hand("line", scene.session)
        self.assertEqual((code, drawn["tension"].get("fulfilled")), (0, 1), drawn["tension"])  # as the block counted

    def test_a_piece_whose_commands_did_not_hold_is_not_judged(self):
        scene, handle = judging(self, passes=False)
        said = work_on(scene, {"list.py": "notes = sorted(notes)\n"}, f"carries {handle}", f"done {handle}")
        self.assertEqual(asked(scene), [])
        self.assertIn(words.piece_unjudged(P), said)

    def test_a_piece_that_could_not_be_judged_says_why_and_is_judged_at_the_next_turns_end(self):
        scene, handle = judging(self)
        with locked_out():
            said = work_on(scene, {"list.py": "notes = sorted(notes)\n"}, f"carries {handle}", f"done {handle}")
        self.assertIn(words.check_failed(1, words.READING_LOCKED), said[1:])  # a fault line, after the turn's own
        self.assertEqual(asked(scene), [])
        said = work_on(scene, {})  # owed, and the piece as it was done
        self.assertEqual(asked(scene), [[R, S]])
        self.assertTrue(any(P in line for line in said), said)

    def test_work_done_before_a_piece_is_carried_is_no_pieces(self):
        scene, handle = judging(self)
        work_on(scene, {"early.py": "made = 'before any piece was worked'\n"})  # work declared for no piece
        work_on(scene, {"list.py": "notes = sorted(notes)\n"}, f"carries {handle}", f"done {handle}")
        (call,) = scene.calls()
        self.assertIn("list.py", call["stdin"])
        self.assertNotIn("early.py", call["stdin"])  # a piece carried later takes none of it

    def test_a_piece_is_judged_by_its_own_code_alone(self):
        scene, handle = judging(self)

        def change():
            scene.shell(f": frame-loop carries {handle}", call="mine-0")
            scene.write("list.py", "notes = sorted(notes)\n")
            scene.write("notes.md", "The notes page tells how notes are sorted.\n")
            scene.shell(f": frame-loop done {handle}", call="mine-1")
            scene.write("other.py", 'HOURS = "Requests outside office hours are refused."\n')  # no piece's, after it
            scene.write("other.md", "The other page tells the weather.\n")

        scene.turn(change)
        (call,) = scene.calls()
        self.assertIn("notes = sorted(notes)", call["stdin"])
        for other in ("how notes are sorted", "office hours", "the weather"):
            self.assertNotIn(other, call["stdin"])

    def test_a_mark_that_hides_text_in_the_reviewers_sentence_never_reaches_the_person(self):
        scene, handle = tasked(self)
        hidden = "\u200b\u202e\u061c\u00ad\U000e0041"  # zero-width, turning, the Arabic letter mark, soft hyphen, a tag
        no = {"lines": [1], "sentence": f"The value {hidden[:2]}is shown{hidden[2:]}.", "verdict": "no"}
        scene.fakes(claude={"reviews": [{"structured_output": {"items": {"I1": no, "I2": no}}}]})
        block = shown(done_turn(scene, handle))
        self.assertIn("The value ", block)
        self.assertFalse(set(hidden) & set(block))

    def test_a_pieces_context_grows_with_its_change_and_never_with_the_project(self):
        scene, handle = judging(self)
        for n in range(30):  # work that stands beside the piece
            scene.write(f"shelf/item{n}.py", f"def item{n}():\n    return {n!r} * 1\n" + "x = 1\n" * 120)
        work_on(scene, {"list.py": "notes = []\n"})  # the shelf, as it stands before the piece
        before = len(scene.calls())
        work_on(scene, {"list.py": "notes = sorted(notes)\n"}, f"carries {handle}", f"done {handle}")
        calls = scene.calls()[before:]
        self.assertEqual(len(calls), 1)
        self.assertNotIn("def item", calls[0]["stdin"])  # nothing of the work the piece left alone

    def test_an_owed_piece_that_moved_since_its_done_waits_for_its_next_done(self):
        scene, handle = judging(self)
        with locked_out():
            work_on(scene, {"list.py": "notes = sorted(notes)\n"}, f"carries {handle}", f"done {handle}")
        work_on(scene, {"list.py": "notes = reversed(notes)\n"})  # its files changed: it is open again, not judged
        self.assertEqual(asked(scene), [])

    def test_a_piece_done_with_no_work_of_its_own_is_told_so_for_each_row(self):
        scene, handle = judging(self)
        said = work_on(scene, {}, f"done {handle}")
        self.assertEqual(asked(scene), [])
        self.assertIn(words.read_line(P, "unreviewed", "fulfilled", words.NO_WORK), said)

    def test_only_the_persons_open_rows_of_a_piece_are_judged(self):
        scene, _ = judging(self)
        tree, ticks = claims.load(scene.project), hooks.see(scene.project).ticks
        judge = {("", row_id(scene, P)): "an-address"}
        self.assertEqual([claim["words"] for _, claim, *_ in steps._to_judge(tree, ticks, judge)], [P])
        self.assertEqual(steps._to_judge(tree, set(), judge), [])


TASK = "Notes keep the order they came in."


RISKY = "Speed on a big file waits for one to be measured."
UNKNOWN = "How long a big file takes is not measured here."


def tasked(test, passes=True, also=(), risky=False, second=None, opening=False, meant=None, seen=None):
    """A task of the person's, TASK, and the piece P resting on it: its parts R and S on the task and its command,
    which holds where `passes`; with `also`, more tasks that nothing rests on, set in by hand; with `risky`, the
    piece RISKY on the task too, its one part the unknown UNKNOWN; with `second`, a task of those words that S rests
    on in TASK's place; with `opening`, a consequence of P that needs opening, so P predicts it may stay open;
    approved with the check off, then the check on and every row answered yes; with `meant`, a meaning the person
    settles, a part of P that R rests on; with `seen`, the words of R's check, where they are not R's own.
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
        opening = risky == "opening"  # sent as one to be opened into rows, which is taken as a risk all the same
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
    scene.fakes()
    return scene, handle_for(scene, P)


def missing(scene, *rows):
    """From now on the stand-in reviewer says no to these rows, and yes to every other."""
    scene.fakes(claude={"no": list(rows)})


def failed(said):
    """The line of a row that was answered no, under its task."""
    return f"✗ {words.STATE_FAILED} {said}{words.SEP}«{WHY}»"


def under(reason, task):
    """The rows a block lists under a task's line, each single-spaced: what did not hold, in its own words."""
    lines = reason.split("\n")
    at = next(k for k, line in enumerate(lines) if line.endswith(task))
    more = itertools.takewhile(lambda line: line.startswith("    "), lines[at + 1 :])
    return told_rows("\n".join(more))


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


class OneTurnTests(unittest.TestCase):
    def test_a_row_is_judged_in_the_words_the_person_reads_and_never_in_its_checks(self):
        line = "The list prints a note added twice on two lines."
        scene, handle = tasked(self, seen=line)
        said = work_on(scene, {"list.py": "notes = sorted(notes)\n"}, f"carries {handle}", f"done {handle}")
        self.assertEqual(asked(scene), [[R, S]])
        self.assertNotIn(line, scene.calls()[0]["stdin"])
        self.assertNotIn(line, "\n".join(said))
        self.assertEqual(scene.standing("", TASK).tension, "fulfilled")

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

    def test_a_risk_no_task_needs_is_no_task_of_the_plan(self):
        """It was asked once, among the risks: the approval counts no task for it, and no report has a row of it."""
        scene, _ = tasked(self)
        items = [
            declared("UP2", "Notes can be exported."),
            entry("E", "A note is written to a file.", rests=[on_item("UP2")]),
            entry("UN", UNKNOWN, None, [], "unknown", "unverified", "unknown", "uncertainty"),
        ]
        ident = scene.propose(lay(items, [("Notes are written out.", ["E"]), (RISKY, ["UN"])]))["id"]
        code, said = scene.approving(ident, "--ticked", "0,1,2")
        self.assertEqual(code, 0, said)
        self.assertTrue(said["said"].startswith("I approved the plan: 1 task."), said["said"])
        self.assertNotIn(RISKY, said["said"])
        told = [each[1] for each in pieces.numbered(claims.load(scene.project))[0]]
        self.assertEqual(told, [False, False])  # the two tasks, and no extra beside them

    def test_a_task_fails_by_the_items_resting_on_it_and_by_nothing_else_their_piece_holds(self):
        other = "Every note keeps its tags."
        scene, handle = tasked(self, second=other)
        missing(scene, S)
        scene.hook("UserPromptSubmit", prompt="Go.")
        scene.shell(f": frame-loop carries {handle}", call="i-0")
        scene.write("list.py", "notes = sorted(notes)\n")
        scene.shell(f": frame-loop done {handle}", call="i-1")
        person = shown(scene.hook("Stop", stop_hook_active=False)).splitlines()
        # R, the one part resting on it, passed, and its own review waits until the plan has nothing left to do
        self.assertEqual((scene.standing("", TASK).tension, tasks_asked(scene)), ("open", []))
        self.assertIn(f"{TASK} · {words.BLOCK_TO_RUN}", "\n".join(person))
        self.assertEqual(scene.standing("", other).tension, "open")  # S, resting on it, did not
        self.assertTrue(person[0].startswith("frame-loop · none of 2 tasks passed"), person[0])
        held = next(line for line in person if line.endswith(other))
        self.assertTrue(held.lstrip().startswith(f"✗ {words.STATE_FAILED}"), held)
        self.assertEqual(under("\n".join(person), other), [failed(S)])  # under its own task
        task_line = next(line for line in person if TASK in line)
        self.assertTrue(task_line.lstrip().startswith(f"· {words.OPEN}"), task_line)

    def test_a_piece_left_open_is_sent_back_only_by_a_turn_that_changed_the_work_and_never_while_a_plan_waits(self):
        other = "Every note keeps its tags."
        scene, handle = tasked(self, second=other)
        missing(scene, S)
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
        missing(scene, S)
        out = done_turn(scene, handle)
        self.assertEqual(out["decision"], "block")  # the turn does not end on it: the worker settles it first
        self.assertNotIn("hookSpecificOutput", out)  # the block alone, which the session reads too
        self.assertEqual(under(out["reason"], other), [failed(S)])  # under its task, its state
        again = scene.hook("Stop", stop_hook_active=True)  # the turn that went on for it: no second send-back
        self.assertNotIn("decision", again)

    def test_a_turn_held_open_shows_one_text_the_block_that_the_person_and_the_session_both_read(self):
        other = "Every note keeps its tags."
        scene, handle = tasked(self, second=other)
        missing(scene, S)
        out = done_turn(scene, handle)
        self.assertEqual(out["decision"], "block")
        self.assertNotIn("systemMessage", out)  # the host shows the reason to the person
        self.assertNotIn("hookSpecificOutput", out)  # and prints every field beside it too: nothing stands there
        lines = out["reason"].splitlines()
        self.assertTrue(lines[0].startswith(f"{words.BLOCK_NAME}{words.SEP}"), lines[0])  # the block, one line a task
        self.assertEqual(under(out["reason"], other), [failed(S)])  # what did not hold
        self.assertEqual(lines[-1], words.BLOCK_GOES_ON)
        told = scene.hook("SessionStart", source="startup")["hookSpecificOutput"]["additionalContext"]
        self.assertIn(words.CARRY, told.splitlines())  # the markers, told once, as a session starts

    def test_with_the_check_off_only_a_command_that_failed_in_the_turn_holds_it_open(self):
        other = "Every note keeps its tags."
        scene, handle = tasked(self, second=other)
        missing(scene, S)
        self.assertEqual(done_turn(scene, handle)["decision"], "block")  # the check on: the part missing goes back
        machine.set_switch(scene.where, False)  # the person's /frame-loop off
        scene.hook("UserPromptSubmit", prompt="Tidy the readme.")
        scene.write("README.md", "A list of notes, tidied.\n")  # a file no piece carries
        out = scene.hook("Stop", stop_hook_active=False)
        self.assertNotIn("decision", out)  # an earlier no holds nothing open, nor is told again as new
        failing, its = tasked(self, passes=False)
        machine.set_switch(failing.where, False)
        held = done_turn(failing, its)  # the check off, and the piece's command failed in this very turn
        self.assertEqual(held["decision"], "block")
        self.assertEqual(under(held["reason"], TASK), [f"! {words.STATE_NOT_READ} {P}"])  # its command failed now

    def test_a_mismatch_in_a_piece_that_predicted_it_could_stay_open_is_situated_there(self):
        scene, handle = tasked(self, opening=True)
        missing(scene, S)
        out = done_turn(scene, handle)
        self.assertEqual(out["decision"], "block")  # a part a row predicted could stay open goes back all the same
        self.assertEqual(under(out["reason"], TASK), [failed(S)])

    def test_a_plan_proposed_as_it_stands_with_the_reason_about_a_task_lets_the_person_dismiss_it(self):
        other = "Every note keeps its tags."
        scene, handle = tasked(self, second=other)
        missing(scene, S)
        done_turn(scene, handle)
        found = "A note with no tags is listed with an empty pair of brackets."
        ident = scene.propose(relaid(scene, other, {"words": found, "about": other}))["id"]
        kept = writer.read(scene.where, ident)[0]
        row = next(each for each in kept["items"] if each["words"] == other)
        self.assertEqual(
            row["ask"], words.RECOIL_DISMISS.format(words=found.rstrip("."))
        )  # asked of the person in the picker
        self.assertNotIn(TASK, [each["words"] for each in kept["items"]])  # finished, so nothing is asked of it
        code, said = scene.approving(ident, "--ticked", "0,1")
        self.assertEqual(code, 0, said)
        closed = next(each for each in claims.load(scene.project).frames[""]["claims"] if each["words"] == other)
        self.assertEqual((closed["state"], closed["whose"]), ("rest", "person"))
        self.assertEqual(closed["ground"], words.RECOIL_DISMISSED.format(words=found))
        self.assertEqual(scene.standing("", other).tension, "rest")
        self.assertEqual(scene.standing("", TASK).tension, "open")  # R passed, and nothing is left but its own review
        scene.hook("UserPromptSubmit", prompt="I approved the plan.")
        scene.hook("Stop", stop_hook_active=False)
        self.assertEqual((scene.standing("", TASK).tension, tasks_asked(scene)), ("fulfilled", [[TASK]]))
        self.assertEqual(
            len([each for each in claims.load(scene.project).frames[""]["claims"] if each["words"] == P]), 1
        )
        out = done_turn(scene, handle)
        self.assertNotIn("decision", out)  # its mismatch is under a task the person closed: it recoils no more
        head = shown(out).splitlines()[0]
        counted = words.SEP.join([f"1 {words.FULFILLED}", words.BLOCK_CLOSED.format(n=1)])
        self.assertTrue(head.endswith(f"{words.SEP}{counted}"), head)  # closed, never passed, and nothing asked now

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
        why, said = {"words": "Not sure of it either.", "about": TASK}, "A note with no tags has a dash."
        second = scene.propose(relaid(scene, other, why, part=said))["id"]  # a row of its own brings that task back too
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
        scene.fakes()  # its task read in its words
        named = steps.handles(claims.load(scene.project))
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
        never_finished(self)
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
        scene.fakes()
        named = steps.handles(claims.load(scene.project))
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
        scene.fakes()
        first = steps.handles(claims.load(scene.project))[("", row_id(scene, P))]
        scene.hook("UserPromptSubmit", prompt="Go.")
        scene.shell(f": frame-loop carries {first}", call="pact-carries")
        scene.write("list.py", "notes = 1\n")
        scene.shell(f": frame-loop done {first}", call="pact-done")
        out = scene.hook("Stop", stop_hook_active=False)
        self.assertEqual(out.get("decision"), "block", out)  # no task above either piece: the contract alone

    def test_a_task_stays_open_while_a_contract_under_it_does_not_hold(self):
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
        scene.fakes()
        named = steps.handles(claims.load(scene.project))
        first, second = (named[("", row_id(scene, said_))] for said_ in (P, RISKY))

        def turn(handle, files):
            scene.hook("UserPromptSubmit", prompt="Go.")
            scene.shell(f": frame-loop carries {handle}", call=f"t-{len(scene.calls())}-0")
            for path, text in files.items():
                scene.write(path, text)
            scene.shell(f": frame-loop done {handle}", call=f"t-{len(scene.calls())}-1")
            scene.hook("Stop", stop_hook_active=False)

        turn(first, {"list.py": "notes = 1\n"})
        turn(second, {"view.py": "shown = 1\n"})  # its done runs the contract, which does not hold
        self.assertEqual(scene.standing("", user).tension, "open")
        (scene.outside / "fits").write_text("yes\n", "utf-8")
        turn(second, {"view.py": "shown = 2\n"})  # the contract holds now
        self.assertEqual(scene.standing("", user).tension, "fulfilled")

    def test_a_contract_names_steps_of_the_order(self):
        contract = {"how": "contract", "words": "Run it.", "command": "true", "provider": P, "dependents": ["nowhere"]}
        items = [declared("UP1", TASK), entry("R", R, rests=[on_item("UP1")]), entry("K", "A fits B.", contract)]
        faults = Scene(self).propose(lay(items, [(P, ["R"])]))["faults"]
        expect = words.unformed(claims.Unformed("ledger.items[2].check", "contract-steps", [P, "nowhere"]))
        self.assertEqual(faults, [expect])  # every step it names must be one of the order

    def test_a_task_passes_in_the_turn_its_last_piece_a_piece_of_commands_alone_is_done(self):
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
        scene.fakes()
        named = steps.handles(claims.load(scene.project))
        first, second = (named[("", row_id(scene, said_))] for said_ in (P, RISKY))
        done_turn(scene, first)  # R passed; the task waits for the other piece
        self.assertEqual(scene.standing("", TASK).tension, "open")
        scene.hook("UserPromptSubmit", prompt="Go on.")
        scene.shell(f": frame-loop carries {second}", call="q-0")
        scene.write("order.py", "order = 1\n")
        scene.shell(f": frame-loop done {second}", call="q-1")
        scene.hook("Stop", stop_hook_active=False)  # a done that asks nothing
        self.assertEqual(scene.standing("", TASK).tension, "fulfilled")

    def test_a_piece_left_undone_or_opened_again_where_it_holds_a_task_goes_back_to_the_worker(self):
        never_finished(self)
        scene, handle = tasked(self)
        done_turn(scene, handle)
        self.assertEqual(scene.standing("", TASK).tension, "fulfilled")
        scene.hook("UserPromptSubmit", prompt="One more thing.")
        scene.write("list.py", "notes = sorted(notes, reverse=True)\n")  # its files change, and it is not done again
        out = scene.hook("Stop", stop_hook_active=False)
        self.assertEqual(out["decision"], "block")
        self.assertEqual(under(out["reason"], TASK), [f"~ {words.PIECE_STATES['reopened']} {P}"])  # under its task
        self.assertNotIn("decision", scene.hook("Stop", stop_hook_active=True))  # once a turn

    def test_a_command_that_failed_fails_its_task(self):
        scene, handle = tasked(self, passes=False)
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
        missing(scene, S)  # it rests on the second task alone
        work_on(scene, {"list.py": "notes = sorted(notes)\n"}, f"carries {handle}", f"done {handle}")
        band = {said: scene.standing("", said).tension for said in (TASK, second)}
        self.assertEqual(band, {TASK: "open", second: "open"})  # the band: S missing holds its own task, and the plan
        seen = hooks.see(scene.project)  # the piece is not read now: the status and /frame-loop, as the block
        state = {said: each for _, _, said, each, _, _ in hooks._task_rows(seen)}
        self.assertEqual((state[TASK], state[second]), ("open", "failed"))  # one count, the band's
        head = hooks.frame_told(scene.project)
        self.assertIn(words.task_told(TASK, "open", words.BLOCK_TO_RUN), head.splitlines())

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
        never_finished(self)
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
        scene.fakes()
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
        scene.fakes()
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

    def test_a_row_answered_no_goes_back_at_a_later_turn_that_changed_the_work_too(self):
        scene, handle = tasked(self)
        missing(scene, S)
        done_turn(scene, handle)
        scene.hook("UserPromptSubmit", prompt="Anything else?")
        scene.write("README.md", "A list of notes, kept in order.\n")  # work of another file, nothing declared
        out = scene.hook("Stop", stop_hook_active=False)  # nothing asked now: its no stands at its address
        self.assertEqual((out["decision"], len(asked(scene))), ("block", 1))
        self.assertEqual(under(out["reason"], TASK), [failed(S)])

    def test_the_status_and_frame_loop_say_how_a_task_stands_as_the_block_does(self):
        scene, handle = tasked(self)
        missing(scene, S)
        row = next(line for line in shown(done_turn(scene, handle)).splitlines() if TASK in line)
        self.assertTrue(row.lstrip().startswith(f"✗ {words.STATE_FAILED}") and row.endswith(TASK), row)
        self.assertIn(f"- {words.STATE_FAILED}: {TASK}", scene.by_hand("status")[1].splitlines())
        tasks = scene.by_hand("line", scene.session)[1]["tasks"]
        self.assertEqual(tasks, [words.open_task(1, TASK, "failed", None)])  # /frame-loop: the block's own row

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

    def test_an_unknown_sent_as_needing_opening_is_a_risk_settled_by_the_approval(self):
        scene, _ = tasked(self, risky="opening")
        row = next(each for each in claims.load(scene.project).frames[""]["claims"] if each["words"] == RISKY)
        self.assertEqual((row["state"], row["ground"]), ("rest", words.RISK_TAKEN))
        self.assertEqual(scene.standing("", RISKY).tension, "rest")

    def test_a_task_is_not_read_before_every_piece_resting_on_it_passed(self):
        scene, handle = tasked(self, passes=False)
        work_on(scene, {"list.py": "notes = sorted(notes)\n"}, f"carries {handle}", f"done {handle}")
        self.assertEqual(asked(scene), [])  # its piece's command failed, so nothing is read
        self.assertEqual(scene.standing("", TASK).tension, "open")

    def test_a_row_that_needs_opening_is_asked_of_none_and_keeps_its_task_open(self):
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
        scene.fakes()
        handle = handle_for(scene, P)
        said = work_on(scene, {"list.py": "notes = sorted(notes)\n"}, f"carries {handle}", f"done {handle}")
        self.assertEqual(asked(scene), [])
        self.assertFalse(any(words.FULFILLED in line for line in said), said)  # never told as passed
        self.assertEqual((scene.standing("", P).tension, scene.standing("", TASK).tension), ("open", "open"))

    def test_a_piece_whose_judgment_could_not_run_is_owed_and_judged_at_the_next_turns_end(self):
        scene, handle = tasked(self)
        with locked_out():
            done_turn(scene, handle)
        self.assertEqual(scene.standing("", P).tension, "unread")  # its review could not run
        alert = machine.live(scene.where, scene.session)["alert"]
        self.assertTrue(alert.startswith(words.CHECK_FAILED.split("{")[0]), alert)  # a check that could not run
        scene.turn(lambda: None)  # no work changed and no piece done again: owed, it is judged all the same
        self.assertEqual(scene.standing("", P).tension, "fulfilled")

    def test_a_task_over_pieces_of_commands_alone_passes_by_them_with_no_call(self):
        scene = Scene(self)
        ok = shlex.quote(str(scene.outside / "pass"))
        (scene.outside / "pass").write_text("yes\n", "utf-8")
        command = entry("C", "The list tests pass.", by_command("Run them.", f"test -f {ok}"), rests=[on_item("UP1")])
        ident = scene.propose(lay([declared("UP1", TASK), command], [(P, ["C"])]))["id"]
        self.assertEqual(scene.approving(ident, "--ticked", "0,1")[0], 0)
        machine.set_switch(scene.where, True)
        scene.fakes()
        handle = handle_for(scene, P)
        work_on(scene, {"list.py": "notes = sorted(notes)\n"}, f"carries {handle}", f"done {handle}")
        self.assertEqual((scene.standing("", TASK).tension, asked(scene)), ("fulfilled", []))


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
    turn, every row answered yes. The scene, and the file as that turn left it."""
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
    scene.fakes()
    handles = steps.handles(claims.load(scene.project))
    moves, text = [], ""
    for (_, said, _), lines in zip(ONE_FILE, ONE_FILE_LINES):
        handle = handles[("", row_id(scene, said))]
        text += lines
        moves += [f"carries {handle}", ("app.py", text), f"done {handle}"]
    windowed(scene, *moves)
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
    """In a project whose pieces all live in one file, a change opens only the piece whose own lines it touches; a line
    outside every piece's own lines opens none, and nothing is read again. While one is open the plan has not ended, so
    each task of it waits for the review of its own words."""

    def test_a_line_outside_every_pieces_own_lines_opens_no_piece_and_no_task(self):
        scene, text = one_file(self)
        for task, _, _ in ONE_FILE:
            self.assertEqual(scene.standing("", task).tension, "fulfilled", task)
        read = asked(scene)
        self.assertEqual(sorted(read), sorted([part] for _, _, part in ONE_FILE))  # each piece once
        said = windowed(scene, ("app.py", "# The notes, kept in a list.\n" + text))  # in no piece's window
        self.assertFalse(any(words.STATE_OPEN_AGAIN in line for line in said), said)
        for task, piece_words, _ in ONE_FILE:
            self.assertEqual(scene.standing("", task).tension, "fulfilled", task)
            self.assertEqual(scene.standing("", piece_words).tension, "fulfilled", piece_words)
        self.assertEqual(asked(scene), read)  # none asked again
        self.assertEqual([checked_again(scene, said) for _, said, _ in ONE_FILE], [None] * len(ONE_FILE))  # nor run

    def test_a_command_that_no_longer_holds_opens_its_piece_alone(self):
        never_finished(self)
        scene, text = one_file(self)
        read = asked(scene)
        (scene.outside / "ok-1").unlink()  # the first piece's command no longer holds
        (task, piece_words, _), *rest = ONE_FILE
        last = steps.handles(claims.load(scene.project))[("", row_id(scene, rest[-1][1]))]
        text = text.replace("len(notes)", "len(list(notes))")
        windowed(scene, f"carries {last}", ("app.py", text), f"done {last}")  # the plan ends again: each runs again
        self.assertEqual(checked_again(scene, piece_words), "failed")
        self.assertNotEqual(scene.standing("", task).tension, "fulfilled")
        self.assertNotEqual(scene.standing("", piece_words).tension, "fulfilled")
        for task, piece_words, _ in rest:
            self.assertEqual(self.waits(scene, task), (words.BLOCK_TO_RUN, "open"), task)
            self.assertEqual(scene.standing("", piece_words).tension, "fulfilled", piece_words)
        self.assertEqual(asked(scene), [*read, [rest[-1][2]]])  # the step done again alone
        self.assertEqual(len(tasks_asked(scene)), 1)  # as the plan first ended

    @staticmethod
    def waits(scene, task):
        """How a task whose own review is still to come stands, with why."""
        seen = hooks.see(scene.project)
        [(why, _)] = [each[4:] for each in hooks._task_rows(seen) if each[2] == task]
        return why, scene.standing("", task).tension

    def test_a_change_inside_one_pieces_own_lines_opens_it_alone(self):
        never_finished(self)
        scene, text = one_file(self)
        read = asked(scene)
        said = windowed(scene, ("app.py", text.replace("len(notes)", "len(notes) + 0")))  # the third piece's line
        (task, piece_words, _), *_ = ONE_FILE[2:]
        reopened = [line for line in said if words.BLOCK_REOPENED.split("{")[0] in line]
        self.assertEqual(reopened, [words.piece_reopened(piece_words, ["app.py"])])
        self.assertNotEqual(scene.standing("", task).tension, "fulfilled")
        self.assertNotEqual(scene.standing("", piece_words).tension, "fulfilled")
        for task, piece_words, _ in ONE_FILE[:2]:
            self.assertEqual(self.waits(scene, task), (words.BLOCK_TO_RUN, "open"), task)
            self.assertEqual(scene.standing("", piece_words).tension, "fulfilled", piece_words)
        self.assertEqual(asked(scene), read)  # an opened piece waits for its done to be asked about again


if __name__ == "__main__":
    unittest.main()
