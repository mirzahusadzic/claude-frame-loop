"""Work outside the plan: a line changed while no piece is carried is no piece's for good. No piece declared carried
or done later, in that session or another, takes it as its own: it reaches no writer and no reader, and the turn's
end goes on telling its file as changed outside the plan and not checked. A line of that file a piece changes later,
while it is carried, is that piece's own."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import itertools
import json
import subprocess
import unittest
from unittest import mock

from test_footprint import Q, address, chain, windowed, windows
from test_judged import SAID, asked, judging, row_id
from test_pieces import P, R, one

from frameloop import claims, hooks, machine, piece, reading, words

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


class OutsideThePlanTests(unittest.TestCase):
    def test_an_outside_line_beside_a_pieces_own_changes_no_address_and_reaches_no_model(self):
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
        read = given(scene, since)
        self.assertNotIn("office hours", read)  # no writer and no reader is given the line outside the plan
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
                read = given(scene, since)
                self.assertNotIn("office hours", read)  # no writer and no reader is given the line outside the plan
                self.assertIn("The list module sorts notes.", read)  # the line it changed while carried is its own
                self.assertIn(words.outside_plan(1), said)  # its file still holds work outside the plan

    def test_work_before_the_first_carries_of_a_turn_counts_for_that_piece(self):
        scene, handle = obeying(self)
        said = steps(
            scene,
            ("rules.py", OUTSIDE),
            f"carries {handle}",
            ("list.py", "notes = sorted(notes)\n" + MINE),
            f"done {handle}",
        )
        self.assertNotIn(words.outside_plan(1), said)  # the turn's own work, declared late
        read = given(scene)
        self.assertIn("office hours", read)
        self.assertIn("The list module sorts notes.", read)
        body = reading.piece_body(scene.project, scene.where, chain(scene), row_id(scene, P))[2]
        self.assertEqual(body, {"list.py", "rules.py"})

    def test_work_before_the_prompt_is_no_turns_and_no_pieces(self):
        scene, handle = obeying(self)
        scene.write("rules.py", OUTSIDE)  # another hand's edit between turns, before the prompt
        steps(scene, ("list.py", "notes = sorted(notes)\n" + MINE), f"carries {handle}", f"done {handle}")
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
        self.assertNotIn(words.outside_plan(1), said)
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
        said = json.dumps(scene.hook("Stop", stop_hook_active=False, cwd=str(other)), ensure_ascii=False)
        self.assertIn(words.outside_plan(1), said)  # the project's own turn's end, told
        self.assertNotIn("GitFailed", said)


class DeclaredLateTests(unittest.TestCase):
    """Work done after a plan's approval while no piece is carried counts for the first piece of that plan carried
    next, in whichever turn that is; work done while no approved plan has a piece open stays outside for good."""

    def test_work_of_a_turn_with_no_marker_counts_for_the_plans_next_piece_carried(self):
        scene, handle = obeying(self)
        said = steps(scene, ("list.py", "notes = sorted(notes)\n" + MINE))  # built, and nothing declared
        self.assertIn(words.outside_plan(1), said)  # not checked yet
        said = steps(scene, f"carries {handle}", f"done {handle}")  # declared a turn late, nothing changed in it
        self.assertNotIn(words.outside_plan(1), said)  # taken by the piece
        self.assertIn("The list module sorts notes.", given(scene))  # and read
        self.assertEqual(scene.standing("", P).tension, "fulfilled")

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
