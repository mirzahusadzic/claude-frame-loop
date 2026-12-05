"""Every fault and refusal in the one shape, «frame-loop: <thing>: <reason>», each group walked in the smallest
situation that makes it: the exact line, and who reads it, the person, the session or both. The debts list names these
tests as where each sentence is shown."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import os
import unittest
from unittest import mock

from scene import C, D, Scene, alert, claim, entry, frame, lay, plan, shop, shown, texts
from test_hooks import earlier
from test_judged import asked, judging
from test_pieces import P, approved

from frameloop import claims, hooks, machine, reading, words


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


def told_at_start(scene):
    """What a session is told as it starts, and what the person is shown with it: (context, message)."""
    out = scene.hook("SessionStart")
    return out.get("hookSpecificOutput", {}).get("additionalContext", ""), out.get("systemMessage", "")


class FrameFileTests(unittest.TestCase):
    """F01: a frame file left out. The session reads it as it starts, the person through `status`; a plan proposed
    over a frame of an earlier release is refused to the session with it."""

    def held(self, text, line):
        scene = Scene(self)
        scene.write(".frame/frame.json", text)
        scene.write("README.md")
        scene.commit()
        context, message = told_at_start(scene)
        self.assertIn(line, context.splitlines())  # the session, as it starts
        self.assertNotIn(line, message)  # never the person's message at a start
        self.assertIn(line, scene.by_hand("status")[1].splitlines())  # the person, through status

    def test_a_file_that_is_not_json(self):
        self.held("{", "frame-loop: .frame/frame.json: not JSON, so it is left out. Mend it, or move it aside.")

    def test_a_key_named_twice(self):
        text = '{"version": 2, "version": 2}'
        self.held(
            text,
            "frame-loop: .frame/frame.json: the key «version» appears twice in one object, so it is left out. Mend it, "
            "or move it aside.",
        )

    def test_a_field_out_of_its_form(self):
        text = json.dumps(frame("", [claim(C, owner="me")]))
        line = 'frame-loop: .frame/frame.json: `claims[0].owner`: expected "work" or "parts", got "me", so it is left '
        line += "out. Mend it, or move it aside."
        self.held(text, line)

    def test_a_frame_of_an_earlier_release_is_left_out_with_its_way_on(self):
        scene = earlier(Scene(self))
        line = "frame-loop: .frame/frame.json: from a release before 0.3, so it is left out. Approving your first plan "
        line += "keeps it beside the new one."
        self.assertIn(line, told_at_start(scene)[0].splitlines())  # the session, as it starts: no dead end ahead


class KeysTests(unittest.TestCase):
    """A fault of keys says the difference: the keys there and not read, and those missing, never the right ones."""

    def test_a_frame_with_a_key_too_many_and_one_too_few_names_those_two_alone(self):
        held = {key: value for key, value in frame("", [claim(C)]).items() if key != "holds"}
        line = (
            "frame-loop: .frame/frame.json: keys it does not read: notes; keys it lacks: holds, so it is left out. "
            "Mend it, or move it aside."
        )
        FrameFileTests.held(self, json.dumps({**held, "notes": []}), line)
        for right in ("version", "place", "claims"):
            self.assertNotIn(right, line.split(": ", 2)[2])

    def test_a_row_with_a_key_its_form_does_not_read(self):
        text = json.dumps(frame("", [{**claim(C), "old": None}]))
        FrameFileTests.held(
            self,
            text,
            "frame-loop: .frame/frame.json: `claims[0]`: keys it does not read: old, so it is left out. Mend it, or "
            "move it aside.",
        )


class TurnFaultTests(unittest.TestCase):
    """F04 to F06: what a turn's end tells as faults, each a line of its own after its line or block, last; to the
    session, and to the person once: a check the block holds as a row is not told again."""

    def test_a_failing_command_is_a_row_for_the_person_and_a_line_for_the_session(self):
        scene = Scene(self)
        shop(scene, holds=[{"words": "The build is clean.", "command": "false", "piece": C}])
        scene.hook("UserPromptSubmit", prompt="Made up.")
        scene.write("limits/count.py", "changed\n")
        scene.done(C)
        person = shown(scene.hook("Stop", stop_hook_active=False))
        line = "frame-loop: check «The build is clean.»: failed"
        self.assertNotIn(line, person.splitlines())  # the person reads it as a row of the block
        self.assertTrue(any(row.endswith("The build is clean. · exit 1") for row in person.splitlines()), person)
        self.assertEqual(person.splitlines()[0], "frame-loop · none of 2 tasks passed")  # one line a task follows it
        rows = [row.split() for row in person.splitlines()]
        self.assertIn(
            ["✗", "failed", "1", "Extra:", "Requests", "are", "counted", "per", "client."], [r[:9] for r in rows]
        )
        told = "\n".join(texts(scene.hook("UserPromptSubmit", prompt="Next.")))
        self.assertIn(line, told.splitlines())  # the session reads no block: the line, at its next prompt
        extra = "Requests are counted per client."  # an extra that failed: the session's way to close it too
        self.assertIn(words.close_way(extra, words.STATE_FAILED), told.splitlines())

    def test_a_command_that_timed_out_has_no_code_and_says_so(self):
        scene = Scene(self)
        shop(scene, holds=[{"words": "The server starts.", "command": "sleep 30", "piece": C}], on=False)
        with mock.patch.object(hooks, "STOP_SECONDS", 1):
            person = scene.person(lambda: (scene.write("web/page.py", "changed\n"), scene.done(C)))
        self.assertIn("✗ failed", person)
        self.assertIn("The server starts. · timed out", person)  # how it ended, with no code to give
        self.assertNotIn("exited", person)

    def test_a_place_not_as_the_person_ticked_it_is_a_line_after_the_turns(self):
        guard = {"words": "The payment code stays untouched.", "untouched": ["pay/**"]}
        scene = shop(Scene(self), holds=[guard])
        path = scene.project / ".frame" / "frame.json"
        path.write_text(json.dumps({**json.loads(path.read_text("utf-8")), "holds": []}), "utf-8")
        said = scene.turn(lambda: scene.write("web/page.py", "changed\n")).splitlines()
        head = "frame-loop: .frame/frame.json: not as the person ticked it; what rests on it is open"
        self.assertEqual(said[-2:], [head, "  - The payment code stays untouched."])  # last; what went, under it
        self.assertNotIn(head, said[0].split(words.SEP))

    def test_what_differs_from_the_persons_tick_is_one_under_the_other_and_stops_at_five(self):
        pairs = [("went", f"Row {n} went.") for n in range(4)] + [("came", f"Row {n} came.") for n in range(4)]
        head, *rows = words.unlike(".frame/frame.json", pairs).split("\n")
        self.assertRegex(head, r"\Aframe-loop: [^:\n]+: \S[^\n]*\Z")  # the head keeps the one shape
        self.assertEqual(rows[:5], [*(f"  - Row {n} went." for n in range(4)), "  + Row 0 came."])
        self.assertEqual(rows[5:], ["  and 3 more"])  # eight: five named, the rest counted
        self.assertTrue(all(row.startswith(("  - ", "  + ", "  and ")) for row in rows))  # each row under the head


class ListTests(unittest.TestCase):
    """A list in a line the person reads stops at five, and the rest is counted."""

    def test_eight_items_name_five_and_count_three(self):
        self.assertEqual(words.listed([f"{n}.md" for n in range(8)]), "0.md, 1.md, 2.md, 3.md, 4.md and 3 more")
        line = words.TOUCHED.format(words="Docs stay untouched.", paths=words.listed([f"d{n}.md" for n in range(8)]))
        self.assertTrue(line.endswith("d4.md and 3 more"), line)


class StandingTests(unittest.TestCase):
    """A fault that stands is told to the person once, where it first shows: while it stands unchanged it lives on
    the band, as a flag, and on /frame-loop, and a turn's end with nothing new shows the person nothing. The session
    is told it every time."""

    def stands(self, scene, line, flag):
        """The next turn's end, with nothing new: the person is shown nothing of it, the session is, and the band
        keeps its flag and its line."""
        self.assertNotIn(line, scene.person(lambda: None))
        said = [row for row in machine.logged(scene.where) if row.get("event") == "turn"][-1]["said"]
        self.assertIn(line, said)  # the session, every time
        held = machine.live(scene.where, scene.session)
        self.assertEqual(held["flags"][flag], 1)
        self.assertIn(line, held.get("faults", []))  # for /frame-loop, while it stands

    def test_a_check_that_still_fails(self):
        scene = Scene(self)
        shop(scene, holds=[{"words": "The build is clean.", "command": "false", "piece": C}])
        first = scene.person(lambda: (scene.write("limits/count.py", "changed\n"), scene.done(C)))
        self.assertIn("The build is clean. · exit 1", first)  # shown once, as a row of the block, its command not
        self.stands(scene, words.still_failed("failed", "The build is clean."), "failing")

    def test_a_frame_file_left_out(self):
        scene = shop(Scene(self))
        line = words.fault(words.NOT_JSON, ".frame/frame.json")
        scene.write(".frame/frame.json", "{")
        self.assertIn(line, scene.person(lambda: scene.write("web/page.py", "changed\n")).splitlines())  # once
        self.stands(scene, line, "leftout")
        self.assertTrue(scene.by_hand("line", scene.session)[1]["faults"])  # the band is handed it for /frame-loop
        scene.frame(frame("", [claim(C, step=None), claim(D, step=None)]))  # mended
        scene.person(lambda: scene.write("web/page.py", "again\n"))
        self.assertEqual(machine.live(scene.where, scene.session)["flags"]["leftout"], 0)  # mended, the flag goes

    def test_a_file_not_as_the_person_ticked_it(self):
        guard = {"words": "The payment code stays untouched.", "untouched": ["pay/**"]}
        scene = shop(Scene(self), holds=[guard])
        path = scene.project / ".frame" / "frame.json"
        path.write_text(json.dumps({**json.loads(path.read_text("utf-8")), "holds": []}), "utf-8")
        line = words.unlike(".frame/frame.json", [("went", guard["words"])])
        self.assertIn(alert(line), scene.person(lambda: scene.write("web/page.py", "changed\n")))  # once
        self.stands(scene, line, "unlike")


class WatchTests(unittest.TestCase):
    """F11: another hand's change, seen by the watch: told at the next prompt to the person and the session alike."""

    def test_a_change_to_what_is_the_persons_own_is_said_in_their_words_and_names_no_file(self):
        at = words.when("during", "Bash")
        said = [
            *(words.foreign(name, at) for name in words.OWN_THINGS),
            *(words.hand_in_call(name, at) for name in words.OWN_THINGS),
            *(words.hand_later(name, at) for name in words.OWN_THINGS),
            *(words.watch_changed(lost, at) for lost in (False, True)),
        ]
        for line in said:
            with self.subTest(line=line):
                self.assertNotIn(".json", line)  # no file of the tool's own
                self.assertTrue(line.startswith("frame-loop: ") and line.endswith("."), line)  # the one shape, whole
        self.assertIn("/frame-loop on", words.watch_changed(True, at))  # what they do next, where the check went off

    def test_a_switch_written_by_another_hand_counts_for_nothing(self):
        scene = shop(Scene(self), on=False)
        scene.hook("UserPromptSubmit", prompt="Made up.")
        (scene.where / machine.SWITCH).write_text("on\n", "utf-8")  # no writer of the person's: another hand
        out = scene.hook("UserPromptSubmit", prompt="Next.")
        line = "frame-loop: the check's switch: changed since frame-loop last looked by a hand other than yours, which"
        line += " counts for nothing. The check is off. Commands still run."  # the check as they set it, now
        self.assertIn(line, out.get("systemMessage", "").splitlines())  # the person
        self.assertIn(line, out["hookSpecificOutput"]["additionalContext"].splitlines())  # the session

    def test_the_switch_alert_goes_quiet_once_the_persons_own_switch_stands(self):
        scene = shop(Scene(self), on=False)
        scene.hook("UserPromptSubmit", prompt="Made up.")
        (scene.where / machine.SWITCH).write_text("on\n", "utf-8")  # another hand
        scene.hook("UserPromptSubmit", prompt="Next.")
        self.assertTrue(words.foreign_switch(scene.by_hand("line", scene.session)[1]["alert"]))  # told, and drawn
        scene.by_hand("switch", "on")  # their own, as the band sends it
        self.assertIsNone(scene.by_hand("line", scene.session)[1]["alert"])  # the check is as they set it: quiet


class RefusalTests(unittest.TestCase):
    """F13, F16, F20 and F21: a hook that failed, work done while a proposal waited, the writer's refusal and the
    person's own hand refused, each in the one shape, where it is said."""

    def test_a_hook_that_failed_tells_the_person_and_the_session_goes_on(self):
        scene = shop(Scene(self))
        with mock.patch.object(hooks.claims, "load", side_effect=OSError()):
            out = scene.hook("SessionStart")
        line = "frame-loop: hook: failed (OSError). Nothing it would check or tell here was done, and Claude goes"
        self.assertEqual(out, {"systemMessage": line + " on."})  # the person

    def test_work_while_a_proposal_waited_is_one_line_for_both_and_the_alert(self):
        line = "frame-loop: 2 files: changed while proposal 4 waited in the picker, and nothing of it is approved."
        self.assertEqual(words.unapproved_work(2, ["4"]), line + " Approve it there, or send the change you want.")

    def test_the_writer_refuses_an_approval_with_nothing_ticked(self):
        scene = Scene(self)
        kept = scene.propose(plan())
        said = scene.approving(kept["id"], "--ticked", "")[1]["said"]
        self.assertEqual(said, "frame-loop: approve: nothing written: no item of the proposal is ticked")

    def test_the_persons_own_hand_is_refused_inside_a_hook(self):
        scene = shop(Scene(self), on=False)
        code, said = scene.by_hand("switch", "on", marked=True)
        line = (
            "frame-loop: switch: refused inside a hook, which never writes the person's ticks, switch or filter trust"
        )
        self.assertEqual((code, said["said"]), (1, line))


class MidWorkPromptTests(unittest.TestCase):
    """A prompt event in the middle of a turn's work, as a background task's ending the host hands the session, or a
    line the person sends while the session works, moves nothing: a turn begins at its session's first prompt since
    its last turn's end, so a piece declared done is read at the turn's end whatever arrived between."""

    def read_whole(self, scene, kept=0):
        said = scene.ended()
        self.assertTrue(asked(scene, "reading-"), said)  # its parts read: its work is the turn's
        if kept:  # work an earlier turn's end told outside the plan stays told, and this turn's is never added
            self.assertIn(words.outside_plan(kept), said.splitlines())
        else:
            self.assertNotIn(words.OUTSIDE_PLAN.split("{")[0], said)  # never as work outside the plan
        self.assertNotIn(words.NO_WORK, said)

    def test_a_background_tasks_ending_after_a_done_and_before_the_turns_end(self):
        scene, handle = judging(self)
        scene.hook("UserPromptSubmit", prompt="Go.")
        scene.shell(f": frame-loop carries {handle}", call="carries")
        scene.write("list.py", "notes = sorted(notes)\n")  # all the work, and the piece done, first
        scene.shell(f": frame-loop done {handle}", call="done")
        scene.hook("UserPromptSubmit", prompt="<task-notification>tests passed</task-notification>")  # mid-work
        self.read_whole(scene)

    def test_a_background_tasks_ending_after_an_earlier_turns_end(self):
        scene, handle = judging(self)
        scene.turn(lambda: scene.write("README.md", "A list of notes, kept.\n"))  # a turn's end before: the base
        scene.hook("UserPromptSubmit", prompt="Go.")
        scene.shell(f": frame-loop carries {handle}", call="carries")
        scene.write("list.py", "notes = sorted(notes)\n")
        scene.shell(f": frame-loop done {handle}", call="done")
        scene.hook("UserPromptSubmit", prompt="<task-notification>tests passed</task-notification>")  # mid-work
        self.read_whole(scene)  # the README the turn before changed, after the approval: the piece carried next took it

    def test_a_line_the_person_sends_between_a_carries_and_a_done(self):
        scene, handle = judging(self)
        scene.hook("UserPromptSubmit", prompt="Go.")
        scene.shell(f": frame-loop carries {handle}", call="carries")
        scene.write("list.py", "notes = sorted(notes)\n")
        scene.hook("UserPromptSubmit", prompt="And keep the old ones too.")  # the person, while the session works
        scene.shell(f": frame-loop done {handle}", call="done")
        self.read_whole(scene)


class StandAsideTests(unittest.TestCase):
    """F02: frame-loop stands aside. The session reads it as it starts, and the person where `/frame-loop` asks the
    machine folder's place (`where`)."""

    def test_a_folder_in_no_git_repository(self):
        scene = Scene(self)
        line = "frame-loop: this folder: not a git repository. frame-loop does nothing here."
        outside = {"hook_event_name": "SessionStart", "cwd": str(scene.outside)}
        out = json.loads(hooks.respond(json.dumps(outside)))
        self.assertEqual((out["hookSpecificOutput"]["additionalContext"], out.get("systemMessage")), (line, None))
        self.assertEqual(scene.by_hand("where", cwd=scene.outside), (1, {"folder": None, "said": line}))

    def test_git_that_cannot_be_run(self):
        scene = Scene(self)
        line = "frame-loop: git: could not be run here, so the work cannot be read and frame-loop stands aside"
        with mock.patch.dict(os.environ, {"PATH": str(scene.outside)}):  # a PATH with no git on it
            self.assertEqual(told_at_start(scene), (line, ""))
            self.assertEqual(scene.by_hand("where"), (1, {"folder": None, "said": line}))


class MachineFileTests(unittest.TestCase):
    """F03: the machine folder's own files that cannot be read. The session reads it as it starts, the person
    through `status`; the person's word is never taken from them."""

    def held(self, scene, line):
        context, message = told_at_start(scene)
        self.assertIn(line, context.splitlines())
        self.assertNotIn(line, message)
        self.assertIn(line, scene.by_hand("status")[1].splitlines())

    def test_ticks_out_of_their_form(self):
        scene = shop(Scene(self))
        (scene.where / machine.approval.FILE).write_text('{"version": 1, "ticked": "all"}', "utf-8")
        self.held(scene, "frame-loop: approved.json: unreadable or out of its form, so nothing counts as ticked")

    @unittest.skipIf(os.name == "nt", "chmod does not refuse a read on Windows; test_host holds its ACL")
    def test_a_switch_that_cannot_be_read(self):
        scene = shop(Scene(self))
        switch = scene.where / machine.SWITCH
        switch.chmod(0)
        try:
            self.held(scene, "frame-loop: switch: unreadable, so the check is off")
        finally:
            switch.chmod(0o600)


class ShapeTests(unittest.TestCase):
    """Decision 8's first guard: every fault declared in words.FAULTS takes the one shape, by the list, never by
    guessing from the text."""

    def test_every_declared_fault_takes_the_one_shape(self):
        for template in words.FAULTS:
            with self.subTest(template=template):
                self.assertRegex(template, r"\Aframe-loop: [^:\n]+: \S[^\n]*\Z")
                self.assertTrue(template.startswith(words.FAULT.split("{")[0]))


class MarkerTests(unittest.TestCase):
    """F14: a marker not read. The session alone reads it, after the call, with the one next step: send it again, alone
    and naming one piece."""

    def told(self, scene, command, call, failed=False):
        scene.hook("PreToolUse", tool_name="Bash", tool_use_id=call, tool_input={"command": command})
        out = scene.hook(
            "PostToolUseFailure" if failed else "PostToolUse",
            tool_name="Bash",
            tool_use_id=call,
            tool_input={"command": command},
            **({} if failed else {"tool_response": {}}),
        )
        self.assertNotIn("systemMessage", out)  # never the person's
        return out["hookSpecificOutput"]["additionalContext"].splitlines()[0]

    def test_each_marker_not_read_says_why_and_how_to_send_it_again(self):
        scene = shop(Scene(self))
        handle = handle_for(scene, C)
        self.assertEqual(
            self.told(scene, f": frame-loop carries {handle}", "failed", failed=True),
            "frame-loop: marker: not read: the call failed, was stopped or was not watched; run it again in a call of "
            "its own",
        )
        self.assertEqual(
            self.told(scene, f": frame-loop carries {handle} && make test", "joined"),
            "frame-loop: marker: not read: a marker is read only as the whole command of a shell call of its own, once "
            "that call has run",
        )
        self.assertEqual(
            self.told(scene, ": frame-loop carries 0123456789", "unknown"),
            "frame-loop: marker: not read: no row the work owns has the handle 0123456789, nor words that hold it; "
            "use a handle the prompt told, or words held in the row's own words",
        )


class DeclarationTests(unittest.TestCase):
    """F15: what a turn declared that does not fit. Each is a line of its own after the turn's, both read it; the band
    shows work with no piece declared as its alert, and the session alone is told how to declare."""

    def test_work_with_no_piece_declared_and_a_change_before_the_turn(self):
        scene, _ = approved(self)
        scene.turn(lambda: None)  # a turn's end the next turn is measured from
        scene.write("before.py", "x = 1\n")  # by the person's own hand, before the turn began
        said = scene.turn(lambda: scene.write("list.py", "notes = sorted(notes)\n")).splitlines()
        self.assertIn("frame-loop · 2 files changed outside the plan · not checked", said[1:])  # the two as one
        self.assertEqual(machine.live(scene.where, scene.session).get("alert"), words.outside_plan(2))
        self.assertIn(words.UNDECLARED_HOW, "\n".join(texts(scene.hook("UserPromptSubmit", prompt="Next."))))

    def test_a_declaration_whose_place_did_not_change(self):
        scene, handle = approved(self)
        said = scene.turn(lambda: scene.shell(f": frame-loop carries {handle}", call="idle")).splitlines()
        self.assertIn(f"frame-loop: «{P}»: declared, but nothing in its place changed", said)


class ProposeTests(unittest.TestCase):
    """F17: a proposal sent back. The session alone reads it, as the propose tool's answer: a head that it was not
    kept, then each fault a line, the field and what it got against its form."""

    def test_a_ledger_out_of_its_form_resting_on_lines_the_project_does_not_hold(self):
        scene = Scene(self)
        scene.write("notes.py", "one\ntwo\nthree")
        rests = [
            {"kind": "lines", "path": "notes.py", "from": 1, "to": 4},
            {"kind": "lines", "path": "gone.py", "from": 1, "to": 1},
        ]
        said = scene.propose(
            lay([entry("R", "The list keeps the order.", rests=rests)], [("The list is kept.", ["R"])])
        )
        self.assertEqual(said["said"], "frame-loop: propose: not kept; mend what its faults name, and propose it again")
        self.assertEqual(
            said["faults"],
            [
                "frame-loop: propose: R: rests on lines of notes.py past its end, at line 3",
                "frame-loop: propose: R: rests on gone.py, which is no plain file of the project as it stands",
            ],
        )
        said = scene.propose(
            {**lay([entry("R", "The list keeps the order.")], [("The list is kept.", ["R"])]), "title": 7}
        )
        self.assertEqual(
            said["faults"],
            [
                "frame-loop: propose: `title`: expected words on one line, with no line break, control or separator in "
                "them, got 7"
            ],
        )

    def test_a_proposal_that_is_not_json_and_one_with_no_request_seen(self):
        scene = Scene(self)
        self.assertEqual(
            scene.propose("{")["faults"], [f"frame-loop: propose: {scene.outside / 'proposal.json'}: not JSON"]
        )
        said = scene.propose(
            {**lay([entry("R", "The list keeps the order.")], [("The list is kept.", ["R"])]), "asked": ""}
        )
        self.assertEqual(
            said["said"],
            "frame-loop: propose: not kept: no request of the person's seen in this session; ask them what they want "
            "made, and propose after their answer",
        )


if __name__ == "__main__":
    unittest.main()
