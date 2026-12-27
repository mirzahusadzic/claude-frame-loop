"""A session that does not declare its work as the guide asks: late, never, or badly. The hooks still tell the person
what stands, keep undeclared lines outside the plan, and send the session a way on for each declaration they refuse."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import re
import shlex
import unittest

from scene import Scene, alert, shown, texts
from test_judged import TASK, tasked
from test_pieces import one

from frameloop import claims, machine, steps, words

WAY_ON = re.compile(
    r"(?:^|[.!?;:]\s+)(?:ask|choose|declare|name|propose|run|send|use)\b",
    re.IGNORECASE,
)
UNKNOWN = "0123456789"


def handle_for(scene, said: str) -> str:
    """The handle of a piece at the root, by its words."""
    tree = claims.load(scene.project)
    row = next(each for each in tree.frames[""]["claims"] if each["words"] == said)
    return steps.handles(tree)[("", claims.row_id("", row))]


def turn_end(scene) -> str:
    """A turn's end as the person reads it."""
    return shown(scene.hook("Stop", stop_hook_active=False))


class LateTests(unittest.TestCase):
    def test_work_left_undeclared_for_one_turn_stays_outside_the_plan_when_a_piece_is_carried_next(self):
        scene, handle = tasked(self)
        scene.hook("UserPromptSubmit", prompt="Go.")
        scene.write("outside.py", "outside = 1\n")
        first = turn_end(scene)
        self.assertIn(alert(words.not_linked(1)), first.splitlines()[1:])
        self.assertFalse(any(TASK in line for line in first.splitlines()[1:]))  # its piece not touched: not listed
        self.assertIn(words.UNDECLARED_HOW, "\n".join(texts(scene.hook("UserPromptSubmit", prompt="Next."))))

        scene.hook("UserPromptSubmit", prompt="I will declare it now.")
        scene.shell(f": frame-loop carries {handle}", call="late-carries")
        scene.write("inside.py", "inside = 1\n")
        scene.shell(f": frame-loop done {handle}", call="late-done")
        second = turn_end(scene)
        self.assertIn(alert(words.not_linked(1)), second.splitlines())  # still no piece's, told again
        self.assertIn(words.BLOCK_STATES["rests"], second)

        given = "\n".join(call.get("stdin", "") for call in scene.calls())
        self.assertIn("inside.py", given)
        self.assertNotIn("outside.py", given)  # no writer or reader is given work no piece carried


class NeverTests(unittest.TestCase):
    def test_three_turns_with_no_marker_keep_the_work_outside_and_tell_the_session_how_to_declare(self):
        scene, _ = tasked(self)
        for n in range(3):
            with self.subTest(turn=n + 1):
                scene.hook("UserPromptSubmit", prompt=f"Go on turn {n + 1}.")
                scene.write("list.py", f"notes = {n}\n")
                told = turn_end(scene)
                self.assertIn(alert(words.not_linked(1)), told)  # new work outside the plan each turn: told each
                self.assertFalse(any(TASK in line for line in told.splitlines()[1:]))  # its piece not touched
                line = scene.by_hand("line", scene.session)[1]
                self.assertEqual(line["flags"]["unlinked"], 1)
                self.assertEqual(line["alert"], words.not_linked(1))
                self.assertIn(
                    words.UNDECLARED_HOW,
                    "\n".join(texts(scene.hook("UserPromptSubmit", prompt="What next?"))),
                )
        self.assertEqual(scene.calls(), [])
        self.assertEqual(scene.calls(), [])


class BadTests(unittest.TestCase):
    def test_a_piece_done_twice_in_one_turn_runs_its_check_once(self):
        scene = Scene(self)
        ran = scene.outside / "ran"
        check = {"words": "The once check holds.", "command": f"printf 'run\\n' >> {shlex.quote(str(ran))}"}
        scene.picked(one("The list keeps its order.", "C1", check), "--ticked", "0")
        machine.set_switch(scene.where, True)
        scene.hook("UserPromptSubmit", prompt="On.")
        handle = handle_for(scene, "The list keeps its order.")
        scene.hook("UserPromptSubmit", prompt="Go.")
        scene.write("list.py", "notes = []\n")
        scene.shell(f": frame-loop carries {handle}", call="carries")
        first = scene.shell(f": frame-loop done {handle}", call="done-first")
        second = scene.shell(f": frame-loop done {handle}", call="done-second")
        self.assertEqual(texts(first)[0], words.check_comes(words.done_noted("The list keeps its order."), True))
        self.assertEqual(texts(second)[0], words.check_comes(words.done_noted("The list keeps its order."), True))
        told = turn_end(scene)
        self.assertIn(words.BLOCK_STATES["rests"], told)
        self.assertEqual(ran.read_text("utf-8").splitlines(), ["run"])

    def test_a_piece_of_another_plan_never_closes_the_piece_this_turn_carried(self):
        scene = Scene(self)
        carried = "The list keeps its order."
        other = "Notes leave as a file."
        scene.picked(one(carried, "C1", {"words": "The list tests pass.", "command": "true"}), "--ticked", "0")
        scene.picked(one(other, "E1", {"words": "The export tests pass.", "command": "true"}), "--ticked", "0")
        machine.set_switch(scene.where, True)
        scene.hook("UserPromptSubmit", prompt="On.")
        carried_handle, other_handle = handle_for(scene, carried), handle_for(scene, other)
        scene.hook("UserPromptSubmit", prompt="Go.")
        scene.shell(f": frame-loop carries {carried_handle}", call="carries-list")
        scene.write("list.py", "notes = []\n")
        done = scene.shell(f": frame-loop done {other_handle}", call="done-export")
        self.assertEqual(texts(done)[0], words.check_comes(words.done_noted(other), True))
        told = turn_end(scene).splitlines()
        self.assertTrue(any(other in line and words.FULFILLED in line for line in told), told)  # the one done, passed
        self.assertFalse(any(carried in line for line in told[1:]), told)  # carried, not done: not touched, not listed
        self.assertNotEqual(scene.standing("", carried).tension, "fulfilled")  # never closed by the other's done

    def test_a_handle_that_matches_nothing_says_so_and_advises_nothing(self):
        scene = Scene(self)
        scene.picked(
            one("The list keeps its order.", "C1", {"words": "The list tests pass.", "command": "true"}),
            "--ticked",
            "0",
        )
        machine.set_switch(scene.where, True)
        scene.hook("UserPromptSubmit", prompt="On.")
        scene.hook("UserPromptSubmit", prompt="Go.")
        scene.write("list.py", "notes = []\n")
        out = scene.shell(f": frame-loop done {UNKNOWN}", call="unknown")
        answer = texts(out)[0]
        self.assertIn(scene.unknown(UNKNOWN), answer)
        self.assertNotRegex(answer, WAY_ON)  # what it found, never what to do
        told = turn_end(scene)
        self.assertIn(alert(words.not_linked(1)), told)

    def test_a_marker_inside_a_longer_shell_command_is_refused_with_the_way_to_run_it(self):
        scene = Scene(self)
        scene.picked(
            one("The list keeps its order.", "C1", {"words": "The list tests pass.", "command": "true"}),
            "--ticked",
            "0",
        )
        machine.set_switch(scene.where, True)
        scene.hook("UserPromptSubmit", prompt="On.")
        handle = handle_for(scene, "The list keeps its order.")
        scene.hook("UserPromptSubmit", prompt="Go.")
        given = {
            "tool_name": "Bash",
            "tool_use_id": "not-alone",
            "tool_input": {"command": f": frame-loop done {handle} && echo ok"},
        }
        scene.hook("PreToolUse", **given)
        scene.write("list.py", "notes = []\n")
        out = scene.hook("PostToolUse", **given)
        said = texts(out)[0].splitlines()
        self.assertEqual(said[0], words.MARKER_NOT_ALONE)
        self.assertIn(words.strayed(["list.py"]), said)  # and the change made with no piece carried, in the same call
        told = turn_end(scene)
        self.assertIn(alert(words.not_linked(1)), told)


if __name__ == "__main__":
    unittest.main()
