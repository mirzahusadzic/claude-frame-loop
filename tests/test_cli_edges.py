"""The command line's refusals, and the inputs it cannot use."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import io
import json
import unittest
from unittest import mock

from scene import C, Scene, entry, lay, plan

from frameloop import __main__ as command
from frameloop import claims, hooks, ledger, machine, proposal, watch, words, work


def _called(func, *args, **given):
    """A command function called as its verb calls it, with its printed answer read back as JSON."""
    with mock.patch.object(command.sys, "stdout", io.StringIO()) as out:
        code = func(*args, **given)
    return code, json.loads(out.getvalue())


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

    def test_approve_where_nothing_can_be_written_writes_nothing(self):
        scene = Scene(self)
        held = scene.propose(plan())["id"]
        with (
            mock.patch.object(command, "_project", return_value=(scene.project, None)),
            mock.patch.object(command, "_out", return_value=None),
            mock.patch.object(proposal, "tick", side_effect=OSError()),
        ):
            self.assertEqual(
                _called(command.approve, held, [0], "dead:beef"),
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
            self.assertEqual(
                _called(command.switch, True),
                (1, {"switch": "off", "said": words.hand_locked("switch")}),
            )
        self.assertFalse(machine.reading_on(scene.where))

    def test_filters_where_the_lock_is_held_keeps_the_filter_trust(self):
        scene = Scene(self)
        with (
            mock.patch.object(command, "_project", return_value=(scene.project, None)),
            mock.patch.object(command, "_out", return_value=None),
            mock.patch.object(machine, "set_filters", side_effect=machine.Locked()),
        ):
            self.assertEqual(
                _called(command.filters, True), (1, {"filters": "off", "said": words.hand_locked("filters")})
            )
        self.assertFalse(machine.filters_on(scene.where))

    def test_propose_refuses_when_a_filter_is_not_trusted(self):
        scene = Scene(self)
        draft = scene.outside / "draft.json"
        draft.write_text(json.dumps(plan()), "utf-8")
        scene.sent(plan()["asked"])  # the person's request, so the refusal is the filters'
        with (
            mock.patch.object(command, "_project", return_value=(scene.project, None)),
            mock.patch.object(work, "snapshot", side_effect=work.Filters()),
        ):
            self.assertEqual(
                _called(command.propose, draft),
                (1, {"id": None, "path": None, "faults": [], "said": words.FILTERS_UNTRUSTED}),
            )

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
