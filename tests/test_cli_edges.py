"""The command line's refusals, and the inputs it cannot use."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import io
import json
import time
import unittest
from unittest import mock

from scene import C, Scene, entry, lay, plan

from frameloop import __main__ as command
from frameloop import claims, hooks, host, ledger, machine, proposal, watch, words, work


def _called(func, *args, tty=False, **given):
    """A command function called as its verb calls it, with its printed answer read back as JSON; `tty`, typed at a
    terminal, where it is what the person reads."""
    with mock.patch.object(command.sys, "stdout", io.StringIO()) as out:
        out.isatty = lambda: tty
        code = func(*args, **given)
    return code, out.getvalue() if tty else json.loads(out.getvalue())


def paused(during):
    """Every pause of an answer that waits at a terminal is `during` in its place; any other of the process, as the
    wait for a git child to end, stays a pause."""
    kept = time.sleep
    return mock.patch.object(time, "sleep", lambda s: during() if s == command.HAND_SECONDS else kept(s))


class CliEdgeTests(unittest.TestCase):
    def test_line_as_it_stands_has_nothing_where_filters_are_untrusted(self):
        scene = Scene(self)
        with (
            mock.patch.object(command, "_project", return_value=(scene.project, None)),
            mock.patch.object(hooks, "see", side_effect=work.Filters()),
        ):
            self.assertEqual(_called(command.line, "a-session-starting"), (0, {"line": None}))

    def test_propose_outside_a_repository_stands_aside(self):
        scene = Scene(self)
        draft = scene.outside / "draft.json"
        draft.write_text(json.dumps(plan()), "utf-8")
        self.assertEqual(
            scene.by_hand("propose", str(draft), cwd=scene.outside),
            (1, {"id": None, "path": None, "faults": [], "said": words.NOT_GIT}),
        )

    def test_a_plan_not_kept_says_why_at_a_terminal(self):
        scene = Scene(self)
        draft = scene.project / "draft.json"
        draft.write_text("{", "utf-8")
        with mock.patch.object(command, "_project", return_value=(scene.project, None)):
            code, told = _called(command.propose, draft, tty=True)
        self.assertEqual((code, told), (1, f"{words.NOT_PROPOSED}\n{words.proposal_not_json(str(draft))}\n"))

    def test_approve_where_nothing_can_be_written_writes_nothing(self):
        scene = Scene(self)
        held = scene.propose(plan())["id"]
        shown = scene.by_hand("show", held)[1]["shown"]
        with (
            mock.patch.object(command, "_project", return_value=(scene.project, None)),
            mock.patch.object(command, "_out", return_value=None),
            mock.patch.object(proposal, "tick", side_effect=OSError()),
        ):
            self.assertEqual(
                _called(command.approve, held, [0], shown),
                (1, {"written": [], "approved": 0, "said": words.UNWRITTEN}),
            )
        self.assertFalse((scene.project / ".frame").exists())

    def test_switch_where_the_lock_is_held_keeps_the_switch(self):
        scene = Scene(self)
        with (
            mock.patch.object(command, "_project", return_value=(scene.project, None)),
            mock.patch.object(command, "_out", return_value=None),
            mock.patch.object(machine, "set_switch", side_effect=machine.Locked()),
        ):
            waits = "frame-loop: switch on · waits for a check to end"
            self.assertEqual(
                _called(command.switch, True),
                (1, {"switch": "off", "said": words.hand_locked("switch"), "busy": True, "waits": waits}),
            )
        self.assertFalse(machine.reading_on(scene.where))

    def test_filters_where_the_lock_is_held_keeps_the_filter_trust(self):
        scene = Scene(self)
        with (
            mock.patch.object(command, "_project", return_value=(scene.project, None)),
            mock.patch.object(command, "_out", return_value=None),
            mock.patch.object(machine, "set_filters", side_effect=machine.Locked()),
        ):
            waits = "frame-loop: filters on · waits for a check to end"
            self.assertEqual(
                _called(command.filters, True),
                (1, {"filters": "off", "said": words.hand_locked("filters"), "busy": True, "waits": waits}),
            )
        self.assertFalse(machine.filters_on(scene.where))

    def test_an_answer_typed_at_a_terminal_waits_there_until_the_call_has_ended(self):
        scene = Scene(self)
        call = {"tool_name": "Bash", "tool_use_id": "out", "tool_input": {}}
        for verb, write, stands in (
            ("filters", command.filters, machine.filters_on),
            ("switch", command.switch, machine.reading_on),
        ):
            scene.hook("PreToolUse", **call)
            said, pauses = io.StringIO(), iter([lambda: None, lambda: scene.hook("PostToolUse", **call)])
            with (
                self.subTest(verb),
                mock.patch.object(command, "_project", return_value=(scene.project, None)),
                mock.patch.object(command.sys, "stderr", said),
                paused(lambda: next(pauses)()),  # noqa: B023
            ):
                code, answer = _called(write, True, tty=True)
                self.assertEqual(
                    (code, answer), (0, f"{getattr(words, 'switched' if verb == 'switch' else 'filters')(True)}\n")
                )
                self.assertEqual(said.getvalue(), f"frame-loop: {verb} on · waits for a Bash call to end\n")  # once
                self.assertTrue(stands(scene.where))
            scene.hook("PreToolUse", **call)
            with (
                mock.patch.object(command, "_project", return_value=(scene.project, None)),
                mock.patch.object(command.sys, "stderr", io.StringIO()),
                paused(mock.Mock(side_effect=KeyboardInterrupt)),  # they let it go
            ):
                code, answer = _called(write, False, tty=True)
                self.assertEqual((code, answer), (1, f"{words.during_call(verb, 'Bash')}\n"))
            scene.hook("PostToolUse", **call)

    def test_a_verb_typed_at_a_terminal_prints_what_a_person_reads_and_none_of_its_json(self):
        scene = Scene(self)
        with mock.patch.object(command, "_project", return_value=(scene.project, None)):
            self.assertEqual(_called(command.switch, True, tty=True), (0, f"{words.switched(True)}\n"))
            self.assertEqual(_called(command.where, tty=True), (0, f"{scene.where}\n"))
            code, said = _called(command.reviewer_named, tty=True)
            told = _called(command.reviewer_named)[1]
        self.assertEqual(code, 0)
        self.assertEqual(
            said.splitlines(),
            [*(each["said"] for each in told["lenses"]), "", *(each["said"] for each in told["choices"])],
        )

    def test_an_older_answer_that_waited_never_undoes_a_newer_one_from_another_window(self):
        call = {"tool_name": "Bash", "tool_use_id": "out", "tool_input": {}}
        for verb, stands in (("switch", machine.reading_on), ("filters", machine.filters_written)):
            scene = Scene(self)
            typed = time.time()
            scene.hook("PreToolUse", **call)
            self.assertTrue(scene.by_hand(verb, "on")[1]["busy"])  # one window's on waits for the call
            scene.hook("PostToolUse", **call)
            self.assertEqual(scene.by_hand(verb, "off")[0], 0)  # the other's off, given after it
            code, said = scene.by_hand(verb, "on", "--given", str(typed))
            with self.subTest(verb):
                off = words.switched(False) if verb == "switch" else words.filters(False)
                self.assertEqual((code, said), (0, {verb: "off", "said": off}))  # how it stands, and no word to keep
                self.assertFalse(stands(scene.where))

    def test_the_newer_of_two_answers_that_both_waited_stands_whichever_is_written_first(self):
        scene = Scene(self)
        older, newer = time.time() - 9, time.time() - 5
        self.assertEqual(scene.by_hand("switch", "on", "--given", str(older))[1]["switch"], "on")
        self.assertEqual(scene.by_hand("switch", "off", "--given", str(newer))[1]["switch"], "off")
        self.assertEqual(scene.by_hand("switch", "on", "--given", str(older))[1]["switch"], "off")
        self.assertFalse(machine.reading_on(scene.where))
        self.assertEqual(scene.by_hand("switch", "on")[1]["switch"], "on")  # typed now, it is the newest

    def test_an_answer_with_no_moment_that_reads_is_no_answer(self):
        scene = Scene(self)
        for given in (["--given"], ["--given", "soon"], ["--given", "nan"], ["--at", "5"]):
            with self.subTest(given):
                self.assertEqual(scene.by_hand("switch", "on", *given)[0], 2)
        self.assertFalse(machine.reading_on(scene.where))

    @unittest.skipIf(host.WINDOWS, "a link stands for a lock nobody can open")
    def test_a_lock_that_cannot_be_opened_is_told_and_nothing_waits_for_it(self):
        scene = Scene(self)
        held = scene.propose(plan())["id"]
        lock = scene.where / machine.LOCK
        lock.unlink(missing_ok=True)
        lock.symlink_to(scene.where / "elsewhere")
        why = "refused · watch.lock cannot be opened for writing"
        for verb in ("switch", "filters"):
            with self.subTest(verb):
                said = {verb: "off", "said": f"frame-loop: {verb} · {why}"}
                self.assertEqual(scene.by_hand(verb, "on"), (1, said))
        code, said = scene.approving(held, "--ticked", "0")
        self.assertEqual((code, said), (1, {"written": [], "approved": 0, "said": f"frame-loop: approve · {why}"}))

    def test_propose_keeps_a_plan_where_a_filter_is_not_trusted(self):
        scene = Scene(self)
        draft = scene.outside / "draft.json"
        draft.write_text(json.dumps(plan()), "utf-8")
        scene.sent(plan()["asked"])  # the person's request, which the plan is laid out for
        with (
            mock.patch.object(command, "_project", return_value=(scene.project, None)),
            mock.patch.object(work, "snapshot", side_effect=work.Filters()),
        ):
            code, said = _called(command.propose, draft)
        self.assertEqual((code, said["id"], said["said"]), (0, "1", words.proposed("1")))  # the picker asks of them

    def test_a_ledger_past_the_frames_bound_is_sent_back_before_any_work_on_its_form(self):
        scene = Scene(self)
        draft = scene.outside / "draft.json"
        rows = [entry(f"Y{n}", f"Row {n} is shown in the list.") for n in range(40)]
        asked = "Keep my notes in the order they came. " * 300  # a long request: no part of what the frame holds
        draft.write_text(json.dumps(lay(rows, [(C, [f"Y{n}" for n in range(40)])], asked=asked)), "utf-8")
        scene.sent(asked)  # the person's request, so the answer is the bound's
        too_large = words.ledger_left_out(words.TOO_LARGE.format(n=600))
        with (
            mock.patch.object(command, "_project", return_value=(scene.project, None)),
            mock.patch.object(claims, "FRAME_BYTES", 600),
            mock.patch.object(ledger, "draft_faults", wraps=ledger.draft_faults) as form,
        ):
            code, said = _called(command.propose, draft)
        self.assertEqual((code, said["faults"], form.call_count), (1, [too_large], 0))  # no form work done on it

    def test_a_long_request_alone_never_sends_a_ledger_back_for_size(self):
        scene = Scene(self)
        draft = scene.outside / "draft.json"
        draft.write_text(
            json.dumps(lay([entry("Y", "Row one is shown.")], [(C, ["Y"])], asked="Keep it. " * 9000)), "utf-8"
        )
        scene.sent("Keep it. " * 9000)  # the person's long request, as they sent it
        with mock.patch.object(command, "_project", return_value=(scene.project, None)):
            code, said = _called(command.propose, draft)
        self.assertEqual((code, said["faults"]), (0, []))

    def test_a_request_that_would_put_the_proposal_past_its_read_bound_is_not_kept(self):
        scene = Scene(self)
        asked = "Keep this line whole. " + "a" * 1_100_000
        said = scene.propose(lay([entry("Y", "The list is shown.")], [(C, ["Y"])], asked=asked))
        self.assertEqual((said["id"], said["said"]), (None, words.NOT_PROPOSED))
        self.assertEqual(said["faults"], [words.ledger_left_out(words.TOO_LARGE.format(n=proposal.PROPOSAL_BYTES))])
        folder = scene.where / machine.PROPOSALS
        self.assertFalse(folder.exists() and any(folder.iterdir()))

    def test_line_outside_a_repository_stands_aside(self):
        scene = Scene(self)
        self.assertEqual(
            scene.by_hand("line", scene.session, cwd=scene.outside),
            (1, {"line": None, "said": words.NOT_GIT}),
        )

    def test_look_at_a_word_out_of_its_form_sets_it_aside_and_puts_nothing_back(self):
        scene = Scene(self)
        before = machine.copies(scene.where)
        with mock.patch.object(command, "_project", return_value=(scene.project, None)):
            self.assertEqual(
                _called(command.look, "not json {"),
                (0, {"restored": [], "dropped": True, "said": words.WORD_SET_ASIDE}),
            )
        self.assertEqual(machine.copies(scene.where), before)

    def test_look_where_the_lock_is_held_puts_nothing_back(self):
        scene = Scene(self)
        given = json.dumps({"approved.json": None, "switch": None})
        with (
            mock.patch.object(command, "_project", return_value=(scene.project, None)),
            mock.patch.object(watch, "witness", side_effect=machine.Locked()),
        ):
            self.assertEqual(
                _called(command.look, given),
                (1, {"restored": [], "locked": True, "said": words.hand_locked("look")}),  # asked again by the band
            )

    def test_approve_with_no_numbers_is_answered_with_how_to_use_it(self):
        scene = Scene(self)
        for argv in (
            ("approve", "1", "--ticked", "x", "--shown", "a:b"),
            ("approve", "1", "--ticked", "0", "--pick", "x", "--shown", "a:b"),  # a pick no plan takes
        ):
            with self.subTest(argv=argv):
                self.assertEqual(scene.by_hand(*argv), (2, words.usage()))


if __name__ == "__main__":
    unittest.main()
