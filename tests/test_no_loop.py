"""No workflow holds the person or the session in a loop. A turn holds open only for what it did itself, a carry left
standing from before being no act; a turn the way on started is held no more, even where the band could not mark it;
the person's prompt waits for the work to be committed and never for a reader; and a change to tests alone leaves a
piece where its done left it, its commands run again and nothing read."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import os
import subprocess
import unittest
import uuid
from pathlib import Path
from unittest import mock

from test_judged import RISKY, P, done_turn, handle_for, tasked

from frameloop import claims, hold, hooks, ledger, machine, steps, words

RUN = Path(__file__).resolve().parent.parent / "hooks" / "run.sh"  # a hook as the host starts it, its own process
RAN = "The list tests pass."  # P's command, as the block names it
SECONDS = 30  # a prompt that waited for a reader would wait minutes: past this, it waited


def held(out: dict) -> bool:
    return out.get("decision") == "block"


def standing(scene, said):
    seen = hooks.see(scene.project)
    row = next(each for each in seen.tree.frames[""]["claims"] if each["words"] == said)
    return seen.shown[("", claims.row_id("", row))].tension


def said_in(scene, handle, change=None, prompt="Go on.", **more) -> dict:
    """A turn of the session's: its prompt, a carry of `handle` where one is named, `change`, and its end."""
    scene.hook("UserPromptSubmit", prompt=prompt)
    if handle:
        scene.shell(f": frame-loop carries {handle}", call=f"c-{uuid.uuid4().hex[:8]}")
    if change:
        change()
    return scene.hook("Stop", stop_hook_active=False, **more)


def moved(scene, n):
    """A change to P's own file, `list.py`, the n-th of its kind."""
    return lambda: scene.write("list.py", f"notes = sorted(notes, reverse={n % 2 == 0})  # {n}\n")


def opened(test):
    """P done and passed, then its file changed under the carry of the other piece, RISKY, which stands from then on:
    P is open again and not carried, so the turn is held. The scene, RISKY's handle and the way on."""
    scene, handle = tasked(test, risky="commanded")
    assert not held(done_turn(scene, handle))
    other = handle_for(scene, RISKY)
    out = said_in(scene, other, moved(scene, 1))
    assert held(out), out
    return scene, other, out["reason"]


def apart(scene, name, session=None, **more):
    """A hook as the host starts it: its own process through the launcher, given at most SECONDS."""
    event = {"hook_event_name": name, "cwd": str(scene.project), "session_id": session or scene.session, **more}
    done = subprocess.run(
        [str(RUN)], input=json.dumps(event), capture_output=True, text=True, timeout=SECONDS, env=dict(os.environ)
    )
    assert done.returncode == 0, done.stderr
    return json.loads(done.stdout) if done.stdout.strip() else {}


class StandingCarryTests(unittest.TestCase):
    """A carry left standing from an earlier turn is no act of the turn: only what the turn did holds it open."""

    def test_a_turn_that_changes_nothing_is_held_by_nothing_under_a_carry_left_standing(self):
        scene, _, _ = opened(self)
        for prompt in ("Thanks.", "What is left?", "Go on."):
            with self.subTest(prompt=prompt):
                self.assertFalse(held(said_in(scene, None, prompt=prompt)))  # P open again all the while

    def test_a_turn_that_changes_the_work_under_a_carry_left_standing_is_held_still(self):
        scene, _, _ = opened(self)
        self.assertTrue(held(said_in(scene, None, moved(scene, 2), prompt="Change it again.")))

    def test_a_carry_said_in_a_turn_that_changes_nothing_is_no_act_either(self):
        scene, other, _ = opened(self)
        self.assertFalse(held(said_in(scene, other, prompt="Carry on.")))

    def test_the_turns_after_a_done_are_held_by_nothing_while_nothing_is_open(self):
        scene, handle = tasked(self)
        self.assertFalse(held(done_turn(scene, handle)))
        for n in range(3):
            self.assertFalse(held(said_in(scene, None, prompt=f"Question {n}?")))


class WayOnTests(unittest.TestCase):
    """The way on, whose last line the band sends as its own message, starts a turn the host does not mark: its end
    holds nothing."""

    def test_the_last_line_of_a_held_turns_block_is_what_the_band_sends(self):
        self.assertEqual(opened(self)[2].rpartition("\n")[2], words.BLOCK_GOES_ON)

    def test_the_turn_the_way_on_started_holds_nothing_though_it_changed_the_work(self):
        scene, _, _ = opened(self)
        self.assertFalse(held(said_in(scene, None, moved(scene, 2), prompt=words.BLOCK_GOES_ON)))

    def test_the_persons_own_prompt_after_a_held_turn_is_held_again_where_the_turn_acts(self):
        scene, _, _ = opened(self)
        self.assertTrue(held(said_in(scene, None, moved(scene, 2), prompt="Fix it.")))

    def test_a_way_on_sent_after_a_turn_that_held_nothing_is_held_once_too(self):
        scene, _, _ = opened(self)
        self.assertFalse(held(said_in(scene, None, prompt="And now?")))  # no act: no hold, the way on still unsent
        self.assertFalse(held(said_in(scene, None, moved(scene, 2), prompt=words.BLOCK_GOES_ON)))  # sent late

    def test_a_prompt_as_the_way_on_of_an_older_hold_than_the_last_is_held_once_and_no_more(self):
        scene, other, _ = opened(self)
        self.assertFalse(held(said_in(scene, None, moved(scene, 2), prompt=words.BLOCK_GOES_ON)))
        later = said_in(scene, None, moved(scene, 3), prompt="Try again.")
        self.assertTrue(held(later))
        self.assertFalse(held(said_in(scene, other, moved(scene, 4), prompt=words.BLOCK_GOES_ON)))

    def test_another_sessions_way_on_holds_nothing_back_in_this_one(self):
        scene, other, _ = opened(self)
        session = f"other-{uuid.uuid4().hex[:8]}"
        scene.hook("UserPromptSubmit", prompt=words.BLOCK_GOES_ON, session_id=session)  # in another session
        call = {"command": f": frame-loop carries {other}"}
        scene.hook("PreToolUse", tool_name="Bash", tool_use_id="o-1", tool_input=call, session_id=session)
        scene.hook(
            "PostToolUse", tool_name="Bash", tool_use_id="o-1", tool_input=call, tool_response={}, session_id=session
        )
        moved(scene, 2)()
        self.assertTrue(held(scene.hook("Stop", stop_hook_active=False, session_id=session)))

    def test_the_turn_the_way_on_started_is_held_no_more_however_many_times_it_comes(self):
        scene, _, _ = opened(self)
        holds = [held(said_in(scene, None, moved(scene, n), prompt=words.BLOCK_GOES_ON)) for n in range(2, 6)]
        self.assertEqual(holds, [False] * 4)


class BehindTests(unittest.TestCase):
    """A turn's end run behind the prompt lets a waiting prompt go as its work is committed, before any reader."""

    def behind(self, handle, change="notes = sorted(notes)  # behind\n"):
        """P's turn: carried, changed and done, its end marked due behind the prompt as the band's Stop marks it."""
        scene = self.scene
        scene.hook("UserPromptSubmit", prompt="Go.")
        scene.shell(f": frame-loop carries {handle}", call=f"b-{uuid.uuid4().hex[:8]}")
        scene.write("list.py", change)
        scene.shell(f": frame-loop done {handle}", call=f"b-{uuid.uuid4().hex[:8]}")
        self.assertEqual(scene.hook("Stop", stop_hook_active=False, **{hooks.BEHIND: True}), {})

    def marks(self):
        return machine.marked(self.scene.where, machine.BEHIND, self.scene.session, hooks.STOP_SECONDS + 60)

    def test_the_mark_stands_while_the_commands_run_and_is_gone_before_any_review_is_asked(self):
        self.scene, handle = tasked(self)
        self.behind(handle)
        seen, real_done, real_turn = {}, hold.done, steps.turn

        def done(*a, **k):
            seen["commands"] = self.marks()
            return real_done(*a, **k)

        def turn(*a, **k):
            seen["reviews"] = self.marks()
            return real_turn(*a, **k)

        with mock.patch.object(hold, "done", done), mock.patch.object(steps, "turn", turn):
            self.scene.hook("Stop", stop_hook_active=False)  # the band's child
        self.assertEqual(seen, {"commands": True, "reviews": False})
        self.assertFalse(self.marks())

    def test_a_prompt_sent_while_the_check_reviews_goes_on_at_once_in_its_own_process(self):
        self.scene, handle = tasked(self)
        self.behind(handle)
        answered, real_turn = {}, steps.turn

        def turn(*a, **k):
            answered["prompt"] = apart(self.scene, "UserPromptSubmit", prompt="Next one.")  # raises past SECONDS
            return real_turn(*a, **k)

        with mock.patch.object(steps, "turn", turn):
            self.scene.hook("Stop", stop_hook_active=False)
        self.assertIn("prompt", answered)

    def test_what_the_next_turn_says_and_changes_while_the_last_one_is_reviewed_is_its_own(self):
        self.scene, handle = tasked(self)
        self.behind(handle)
        scene, real_turn = self.scene, steps.turn

        def turn(*a, **k):  # the session's next turn begins while this one is reviewed: its prompt, its carry, its edit
            apart(scene, "UserPromptSubmit", prompt="Next one.")
            call = {"command": f": frame-loop carries {handle}"}
            apart(scene, "PreToolUse", tool_name="Bash", tool_use_id="n-1", tool_input=call)
            apart(scene, "PostToolUse", tool_name="Bash", tool_use_id="n-1", tool_input=call, tool_response={})
            scene.write("list.py", "notes = sorted(notes)  # the next turn's\n")
            return real_turn(*a, **k)

        with mock.patch.object(steps, "turn", turn):
            scene.hook("Stop", stop_hook_active=False)
        rows = machine.logged(scene.where)
        self.assertEqual(list(steps.declared(rows, scene.session).values()), [P])  # the late row hid none of it
        told = scene.ended()  # the next turn's end: its edit is the carried piece's, never outside the plan
        self.assertFalse(any(line in told for line in (words.outside_plan(1), words.not_linked(1))))
        self.assertNotIn("no piece carried", told)

    def test_the_rows_say_where_each_turns_end_began(self):
        self.scene, handle = tasked(self)
        self.behind(handle)
        self.scene.hook("Stop", stop_hook_active=False)
        rows = machine.logged(self.scene.where)
        ends = [row for row in rows if row.get("event") in ("ended", "turn")][-2:]
        self.assertEqual([row["event"] for row in ends], ["ended", "turn"])
        self.assertTrue(ends[1]["ended"])  # no turn starts at the late row
        self.assertEqual(machine.turn_start(rows, self.scene.session), rows.index(ends[0]))

    def test_the_persons_off_while_the_check_reviews_stops_it_as_theirs_and_owes_nothing(self):
        self.scene, handle = tasked(self)
        self.behind(handle)
        scene, real_turn = self.scene, steps.turn

        def turn(*a, **k):
            code, off = scene.by_hand("switch", "off")  # the band asks stop first: no mark, as nothing touches work
            assert code == 0, off
            return real_turn(*a, **k)

        with mock.patch.object(steps, "turn", turn):
            scene.hook("Stop", stop_hook_active=False)
        turn_row = [row for row in machine.logged(scene.where) if row.get("event") == "turn"][-1]
        self.assertIn(words.read_line(P, "unread", "fulfilled", words.STOPPED), turn_row["aside"])
        self.assertNotIn("owed", turn_row)  # the person's own off: nothing is owed to the next turn's end


class StartTests(unittest.TestCase):
    """Where a turn's end began, by the rows alone, in each shape a log may hold."""

    def test_where_a_turn_began_in_each_shape_of_the_log(self):
        me, them = "s-me", "s-them"
        cases = {
            "none": ([], -1),
            "an earlier release's turn row": ([{"event": "turn", "session": me}], 0),
            "a late turn row after its start": (
                [
                    {"event": "ended", "session": me},
                    {"event": "carries", "session": me},
                    {"event": "turn", "session": me, "ended": True},
                ],
                0,
            ),
            "a turn's end cut short before it": (
                [{"event": "ended", "session": me}, {"event": "turn", "session": me}],
                1,
            ),
            "another session's alone": ([{"event": "ended", "session": them}, {"event": "turn", "session": them}], -1),
            "interleaved": (
                [
                    {"event": "ended", "session": me},
                    {"event": "ended", "session": them},
                    {"event": "turn", "session": them, "ended": True},
                    {"event": "turn", "session": me, "ended": True},
                ],
                0,
            ),
        }
        for name, (rows, at) in cases.items():
            with self.subTest(name):
                self.assertEqual(machine.turn_start(rows, me), at)


class GoesOnTests(unittest.TestCase):
    """Whether a turn's prompt is the band's own way on, by the session's log alone, in each shape it may hold."""

    def test_a_prompt_is_the_way_on_only_where_it_is_the_last_held_turns_of_its_own_session(self):
        me, them = "s-me", "s-them"
        way = f"frame-loop · none of 1 task passed\n  ✗ failed    1  The page.\n{words.BLOCK_GOES_ON}"
        asked = {"asked": ledger.asked_digest(ledger.folded(words.BLOCK_GOES_ON))}  # what the band sends of it
        cases = {
            "no prompt": ([{"event": "turn", "session": me, "way": way}], False),
            "no turn held before it": ([{"event": "prompt", "session": me, **asked}], False),
            "a prompt with no words": (
                [{"event": "turn", "session": me, "way": way}, {"event": "prompt", "session": me}],
                False,
            ),
            "the way on": (
                [{"event": "turn", "session": me, "way": way}, {"event": "prompt", "session": me, **asked}],
                True,
            ),
            "another session's way on": (
                [{"event": "turn", "session": them, "way": way}, {"event": "prompt", "session": me, **asked}],
                False,
            ),
            "a held turn after the prompt": (
                [{"event": "prompt", "session": me, **asked}, {"event": "turn", "session": me, "way": way}],
                False,
            ),
            "other words": (
                [
                    {"event": "turn", "session": me, "way": way},
                    {"event": "prompt", "session": me, "asked": ledger.asked_digest("Fix it.")},
                ],
                False,
            ),
        }
        for name, (rows, goes_on) in cases.items():
            with self.subTest(name):
                self.assertIs(hooks._goes_on(rows, me), goes_on)


class TestsAloneTests(unittest.TestCase):
    """A change to a done piece's tests alone: it stands where its done left it, its commands run
    again, and no review is made."""

    def setUp(self):
        self.scene, self.handle = tasked(self)
        scene = self.scene
        scene.hook("UserPromptSubmit", prompt="Go.")
        scene.shell(f": frame-loop carries {self.handle}", call="t-0")
        scene.write("list.py", "notes = sorted(notes)\n")
        scene.write("tests/test_list.py", "assert sorted([2, 1]) == [1, 2]\n")
        scene.shell(f": frame-loop done {self.handle}", call="t-1")
        self.assertFalse(held(scene.hook("Stop", stop_hook_active=False)))
        self.assertEqual(standing(scene, P), "fulfilled")
        self.before = len(scene.calls())

    def test_a_change_to_its_tests_alone_asks_nothing_and_holds_nothing(self):
        out = said_in(self.scene, self.handle, lambda: self.scene.write("tests/test_list.py", "assert [] == []\n"))
        self.assertFalse(held(out), out)
        self.assertEqual(self.scene.calls()[self.before :], [])
        self.assertEqual(standing(self.scene, P), "fulfilled")
        self.assertFalse(held(said_in(self.scene, None, prompt="And then?")))  # nor any turn after it

    def test_its_commands_run_again_and_a_test_that_breaks_them_fails_it(self):
        (self.scene.outside / "pass").unlink()  # the command fails from here on: only a run of it can tell
        out = said_in(self.scene, self.handle, lambda: self.scene.write("tests/test_list.py", "assert [] == [1]\n"))
        self.assertIn(f"{RAN} · exit 1", out.get("reason", ""))  # run again at its done's address, and failed
        self.assertNotEqual(standing(self.scene, P), "fulfilled")
        self.assertEqual(self.scene.calls()[self.before :], [])

    def test_a_new_test_file_under_its_carry_runs_its_commands_in_that_turn(self):
        (self.scene.outside / "pass").unlink()
        out = said_in(self.scene, self.handle, lambda: self.scene.write("tests/test_more.py", "assert True\n"))
        self.assertIn(f"{RAN} · exit 1", out.get("reason", ""))  # its commands ran in this turn, not one later

    def test_a_change_to_its_code_with_its_tests_opens_it(self):
        def both():
            self.scene.write("tests/test_list.py", "assert [] == []\n")
            self.scene.write("list.py", "notes = sorted(notes, key=len)\n")

        said_in(self.scene, self.handle, both)
        self.assertNotEqual(standing(self.scene, P), "fulfilled")

    def test_a_change_to_its_tests_without_a_carry_still_counts_as_tests_alone(self):
        self.scene.hook("UserPromptSubmit", prompt="Tidy the test.")
        self.scene.write("tests/test_list.py", "assert [] == []\n")
        self.scene.hook("Stop", stop_hook_active=False)
        self.assertEqual(self.scene.calls()[self.before :], [])
        self.assertEqual(standing(self.scene, P), "fulfilled")


class EleventhTests(unittest.TestCase):
    """The case that was seen: a passed piece opened by work, then a turn of the band's and the person's own turns
    that change nothing. The turn is held once, and never again until the work changes."""

    def test_the_turn_is_held_once_and_no_turn_after_it_is_held_until_the_work_changes(self):
        scene, other, _ = opened(self)  # held once, by the change
        holds = [
            held(said_in(scene, None, prompt=words.BLOCK_GOES_ON)),  # the band's own message
            held(said_in(scene, None, prompt="this was very slow, why?")),
            held(said_in(scene, None, prompt="propose a design draft")),
            held(said_in(scene, other, prompt="I thought we solved this very case?")),  # a carry said, no change
        ]
        self.assertEqual(holds, [False] * 4)
        self.assertTrue(held(said_in(scene, None, moved(scene, 2), prompt="Change it.")))  # the work moved: held


if __name__ == "__main__":
    unittest.main()
