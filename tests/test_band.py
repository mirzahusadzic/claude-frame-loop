"""The band's line: at each event the hooks write live/<session id>.json, with one sentence from words.py, the
tension counted, and the time; the band only reads it."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)
import json
import re
import unittest
from pathlib import Path
from unittest import mock

from reviewed import KEEPS, ONE, TWO, ends, planned, work
from scene import C, D, Scene, passing, shop, texts, unmade
from test_footprint import handle_for, work_on
from test_judged import TASK, judging, tasked

from frameloop import __main__ as command
from frameloop import hooks, machine, words

BAND_FORM = re.compile(r"\d+ of \d+ ")  # the band's count of the whole tree, "1 of 6 fulfilled"
DRAWN = ("tension", "flags", "alert", "now")  # what of the live file the band draws, beside the sentence it keeps


def line(scene, session=None):
    return machine.live(scene.where, session or scene.session)


class BandTests(unittest.TestCase):
    def test_each_hook_event_writes_the_bands_line_and_only_a_turns_end_its_sentence(self):
        scene = shop(Scene(self), holds=passing(C))
        scene.turn(lambda: scene.done(C))
        tension = {
            "open": 1,
            "fulfilled": 1,
            "rest": 0,
            "unreviewed": 0,
            "skipped": 0,
        }  # C done and passed, D not done: open
        ended = line(scene)["line"]  # the last turn's own line, which the events after it leave as it was
        self.assertTrue(ended)
        steps = [
            (lambda: scene.hook("SessionStart"), ended),
            (lambda: scene.hook("UserPromptSubmit", prompt="Made up."), ended),
            (lambda: scene.hook("PreToolUse", tool_name="Bash", tool_use_id="c", tool_input={}), ended),
            (lambda: scene.hook("PostToolUse", tool_name="Bash", tool_use_id="c"), ended),
            (lambda: scene.hook("Stop"), words.STILL),
        ]
        at = 0.0
        for step, said in steps:
            step()
            held = line(scene)
            self.assertEqual((held["line"], held["tension"]), (said, tension))
            self.assertGreaterEqual(held["at"], at)
            at = held["at"]
        scene.hook("UserPromptSubmit", prompt="Made up.")
        scene.write("web/page.py", "changed\n")
        told = scene.ended()
        self.assertEqual(line(scene)["line"], told.split("\n")[0])  # the turn's own line; each row's follows it
        self.assertEqual(unmade(told), [])

    def test_a_turns_end_with_a_review_puts_its_own_line_alone_on_the_bands_line(self):
        scene, handle = judging(self)
        told = work_on(scene, {"list.py": "notes = sorted(notes)\n"}, f"carries {handle}", f"done {handle}")
        self.assertGreater(len(told), 1)  # the turn's line, and a line for each row after it
        own = [piece for piece in told[0].split(words.SEP) if piece != words.READY]  # never the word ready
        self.assertEqual(line(scene)["line"], words.SEP.join(own))
        self.assertTrue(told[0].startswith(words.TURN))

    def test_a_call_that_changes_what_the_tool_decides_by_raises_what_the_watch_told_as_the_alert(self):
        scene = shop(Scene(self), on=False)
        told = "\n".join(texts(scene.call(lambda: machine.set_switch(scene.where, True))))
        self.assertTrue(line(scene)["alert"])
        self.assertEqual(line(scene)["alert"], told.split("\n")[0])
        self.assertEqual(line(scene)["line"], "")  # no turn has ended in this session: no sentence of an event's

    def test_a_hook_that_fails_puts_its_failure_on_the_line(self):
        scene = shop(Scene(self), on=False)
        scene.hook("SessionStart")
        with mock.patch.object(hooks.watch, "look", side_effect=OSError()):
            scene.hook("PreToolUse", tool_name="Bash", tool_use_id="c", tool_input={})
        self.assertEqual(line(scene)["line"], words.failed("OSError"))

    def test_a_session_id_names_its_line_only_inside_the_live_folder(self):
        scene = shop(Scene(self), on=False)
        scene.session = "../../a-made-up-session"
        scene.hook("SessionStart")
        (written,) = (scene.where / machine.LIVE).iterdir()
        self.assertEqual(len(written.stem), 32)
        self.assertEqual(line(scene, scene.session)["line"], "")  # no turn has ended in this session yet

    def test_a_watched_call_that_changed_nothing_leaves_what_the_band_draws_as_it_was(self):
        scene = shop(Scene(self), on=False)
        scene.hook("SessionStart")

        def drawn():
            return {key: line(scene).get(key) for key in DRAWN}

        before = drawn()
        scene.call(lambda: None, call="quiet")
        self.assertEqual(line(scene)["line"], "")  # a call's own sentence is never kept
        self.assertEqual(drawn(), before)
        scene.call(lambda: machine.set_switch(scene.where, True), call="changed")  # another hand, in the call
        changed = line(scene)["alert"]
        self.assertTrue(changed)
        scene.call(lambda: None, call="quiet-again")
        self.assertEqual(line(scene)["alert"], changed)  # a quiet call leaves it as it was
        scene.hook("UserPromptSubmit", prompt="Next.")
        self.assertNotIn("alert", line(scene))
        with mock.patch.object(hooks.watch, "look", side_effect=OSError()):
            scene.hook("PreToolUse", tool_name="Bash", tool_use_id="broken", tool_input={})
        self.assertEqual(line(scene)["alert"], words.failed("OSError"))


class CountTests(unittest.TestCase):
    """Every count the tool shows says what it counts and adds up: the turn's, of the claims its change bears on,
    never in the form of the band's count of the whole tree; and each claim not read is counted with why."""

    def pieces(self, told):
        first = told.split("\n")[0].split(words.SEP)
        self.assertEqual([piece for piece in first if BAND_FORM.match(piece)], [])  # never the band's form
        counted = re.compile(
            re.escape(words.COUNTED)
            .replace(re.escape("{n}"), r"(\d+)")
            .replace(re.escape("{s}"), "s?")
            .replace(re.escape("{counts}"), "(.+)")
        )
        (count,) = [counted.fullmatch(piece) for piece in first if counted.fullmatch(piece)]
        self.assertEqual(sum(int(each.split(" ", 1)[0]) for each in count.group(2).split(", ")), int(count.group(1)))
        return first

    def test_the_turns_count_says_what_it_is_of_adds_up_and_never_takes_the_bands_form(self):
        for on, said in ((True, "yes"), (True, "no"), (False, "yes")):
            with self.subTest(on=on, said=said):
                scene, handle = judging(self)
                machine.set_switch(scene.where, on)
                scene.fakes(claude={"reviews": [said]})
                markers = (f"carries {handle}", f"done {handle}")
                first = self.pieces("\n".join(work_on(scene, {"list.py": "notes = sorted(notes)\n"}, *markers)))
                tension = {"yes": "fulfilled", "no": "open"}[said] if on else "skipped"
                self.assertIn(words.counted({tension: 1}), first)
                self.assertNotIn(words.not_read("off", 1), first)  # done with the check off: skipped, never open

    def test_the_live_file_counts_what_needs_the_persons_eye_for_the_band(self):
        holds = [{"words": "The build is clean.", "command": "exit 1", "piece": C}]
        scene = shop(Scene(self), holds=holds, on=False)
        scene.turn(lambda: (scene.declare("", C), scene.write("limits/count.py", "changed\n"), scene.done(C, D)))
        held = line(scene)
        self.assertEqual(
            held["flags"],
            {
                "off": 1,
                "opened": 0,
                "outside": 0,
                "unplanned": 0,
                "failing": 1,
                "leftout": 0,
                "unlike": 0,
                "unlinked": 0,
            },
        )  # D done and waiting on the switch to be read; C's command did not hold
        self.assertEqual(scene.by_hand("line", scene.session)[1]["flags"], held["flags"])

    def test_the_check_off_counts_each_piece_done_that_waits_on_the_switch_once_apart_from_the_open(self):
        scene, handle = tasked(self, second="Notes are kept in a file.")  # two tasks of theirs, one piece under both
        scene.by_hand("switch", "off")
        scene.hook("UserPromptSubmit", prompt="Go on.")
        self.assertEqual(line(scene)["flags"]["off"], 0)  # a piece not done yet waits for its done, not the switch
        self.assertEqual(line(scene)["parts"]["pieces"], 1)
        work_on(scene, {"list.py": "notes = sorted(notes)\n"}, f"carries {handle}", f"done {handle}")
        held = line(scene)
        self.assertEqual(sum(held["tension"].values()), 2)
        self.assertEqual(held["flags"]["off"], 1)  # the one piece under both tasks waits on the switch, once
        self.assertEqual((held["parts"]["passed"], held["parts"]["pieces"]), (0, 0))  # and is not counted open too

    def test_the_line_drops_the_check_off_once_the_switch_reads_on(self):
        scene, handle = tasked(self)
        scene.by_hand("switch", "off")
        work_on(scene, {"list.py": "notes = sorted(notes)\n"}, f"carries {handle}", f"done {handle}")
        self.assertGreater(line(scene)["flags"]["off"], 0)  # as the hooks last wrote it
        scene.by_hand("switch", "on")  # no hook has run since
        self.assertEqual(scene.by_hand("line", scene.session)[1]["flags"]["off"], 0)

    def test_the_line_says_whether_the_check_is_on_where_there_is_no_plan_yet(self):
        scene = Scene(self)
        scene.hook("SessionStart", source="startup")
        code, said = scene.by_hand("line", scene.session)
        self.assertEqual((code, said["check"], sum(said["tension"].values())), (0, False, 0))  # off until turned on
        scene.by_hand("switch", "on")
        self.assertIs(scene.by_hand("line", scene.session)[1]["check"], True)  # as the person said, at once
        scene.by_hand("switch", "off")
        self.assertIs(scene.by_hand("line", scene.session)[1]["check"], False)


ALONE = "Notes can be exported."  # a task no work rests on, set in by hand


class ListedTests(unittest.TestCase):
    def test_the_bare_command_lists_each_open_task_by_its_number_and_words_and_none_that_passed(self):
        scene, handle = tasked(self, also=(ALONE,))
        scene.turn(lambda: None)
        code, said = scene.by_hand("line", scene.session)
        self.assertEqual(
            (code, said["tasks"]),
            (0, [words.open_task(1, TASK), words.open_task(2, ALONE, "open", words.BLOCK_NO_PIECE)]),
        )
        self.assertEqual(said["tasks"][0], "  · open  1  Notes keep the order they came in.")  # as the block's row
        self.assertTrue(said["tasks"][1].endswith(f"{ALONE} · {words.BLOCK_NO_PIECE}"))  # no piece rests on it
        work_on(scene, {"list.py": "notes = sorted(notes)\n"}, f"carries {handle}", f"done {handle}")
        code, said = scene.by_hand("line", scene.session)
        self.assertEqual(
            said["tasks"], [words.open_task(2, ALONE, "open", words.BLOCK_NO_PIECE)]
        )  # the one passed: gone

    def test_a_session_with_no_line_written_yet_is_told_what_is_open_as_it_stands(self):
        scene, _ = tasked(self, also=(ALONE,))
        code, said = scene.by_hand("line", "a-session-starting")  # its start hook has written nothing yet
        self.assertEqual(
            (code, said["tasks"]),
            (0, [words.open_task(1, TASK), words.open_task(2, ALONE, "open", words.BLOCK_NO_PIECE)]),
        )
        self.assertFalse(machine._live(scene.where, "a-session-starting").exists())  # and the asking wrote nothing


class DrawnTests(unittest.TestCase):
    """The band's line is the tool's: the hooks write it as their own write, which the watch records, `line` answers
    it only as recorded, and it never carries the word ready."""

    def test_the_line_is_drawn_only_as_the_hooks_wrote_it_and_another_hands_is_told(self):
        scene = shop(Scene(self), on=False)
        scene.turn(lambda: (scene.declare("", C), scene.write("web/page.py", "changed\n")))
        code, said = scene.by_hand("line", scene.session)
        self.assertEqual(
            (code, said),
            (
                0,
                {
                    "line": line(scene)["line"],
                    "tension": line(scene)["tension"],
                    "flags": line(scene)["flags"],
                    "alert": None,
                    "now": None,
                    "spent": "",  # said by words, nothing where naught
                    "units": words.TIME_UNITS,  # the band counts seconds in these, and words no time itself
                    "unapproved": None,
                    "parts": line(scene).get("parts"),
                    "faults": [],  # no fault stands
                    # each as the block lists it: two extras, neither done
                    "tasks": [words.open_task(n, said, "open", None, True) for n, said in ((1, C), (2, D))],
                    "added": [],  # no plan ended whose work added anything
                    "asks": None,  # nothing is left for the person to settle
                    "check": None,  # said only where there is no row yet
                    "reports": [],  # no check ended whose report the band has not drawn
                    "reviewers": [],  # the default reviews: named only where the person chose one
                },
            ),
        )
        path = scene.where / machine.LIVE / f"{scene.session}.json"
        forged = {
            **line(scene),
            "line": "frame-loop: ready: nothing under the frame is open",
            "tension": {"open": 0, "fulfilled": 9, "rest": 0},
        }
        path.write_text(json.dumps(forged) + "\n", "utf-8")  # a job after the turn's end
        self.assertEqual(scene.by_hand("line", scene.session), (0, {"line": None}))
        told = "\n".join(texts(scene.hook("UserPromptSubmit", prompt="Next.")))
        self.assertIn(words.foreign(f"{machine.LIVE}/{scene.session}.json", words.WHEN_SINCE), told)
        self.assertEqual(scene.by_hand("line", scene.session)[1]["line"], "")  # the hooks' own again, not the other's

    def test_once_the_person_switches_the_check_on_the_line_tells_no_task_skipped(self):
        scene = shop(Scene(self), on=False)
        scene.turn(lambda: (scene.declare("", C), scene.write("web/page.py", "changed\n"), scene.done(C)))
        self.assertIn(words.STATE_SKIPPED, scene.by_hand("line", scene.session)[1]["tasks"][0])
        code, said = scene.by_hand("switch", "on")
        self.assertEqual(code, 0, said)
        code, said = scene.by_hand("line", scene.session)  # the hooks have written nothing since the switch
        self.assertEqual(code, 0, said)
        self.assertEqual(
            said["tasks"],
            [words.open_task(1, C, "open", words.BLOCK_DUE, True), words.open_task(2, D, "open", None, True)],
        )
        self.assertFalse(said["flags"].get("off"))
        drawn = [*said["tasks"], *said["faults"], said["alert"] or ""]  # what the band and /frame-loop show of it
        self.assertNotIn(words.BLOCK_SKIPPED, "\n".join(drawn))

    def test_the_line_never_says_ready_though_the_turn_does(self):
        scene = shop(Scene(self), on=False)
        with mock.patch.object(hooks.recoil, "ready", lambda *args: True):
            said = scene.turn(lambda: (scene.declare("", D), scene.write("web/page.py", "changed\n"), scene.done(D)))
        self.assertIn(words.READY, said.splitlines()[0].split(words.SEP))
        self.assertNotIn(words.READY, line(scene)["line"].split(words.SEP))


class SwitchedTests(unittest.TestCase):
    """Once the person switched the check on, a task skipped for the switch waits for the next turn's end. The hooks
    write nothing till then, so the first line of /frame-loop and its rows are told anew from what they last wrote."""

    def told(self, scene):
        """How many tasks the first line counts open and skipped, how many rows say so, and the rows."""
        code, said = scene.by_hand("line", scene.session)
        self.assertEqual(code, 0, said)
        states = [row.split()[1] for row in said["tasks"]]
        counted = (said["tension"]["open"], said["tension"]["skipped"])
        return counted, (states.count(words.OPEN), states.count(words.STATE_SKIPPED)), said["tasks"]

    def switch(self, scene, to):
        code, said = scene.by_hand("switch", to)
        self.assertEqual(code, 0, said)

    def test_a_task_skipped_for_the_switch_counts_as_open_as_its_row_says(self):
        scene = planned(self, on=False)
        work(scene, KEEPS, "notes = []\n")
        ends(scene)
        self.assertEqual(self.told(scene)[:2], ((1, 1), (1, 1)))  # with the check off: one skipped, one still to do
        self.switch(scene, "on")
        due = [words.open_task(1, ONE, "open", words.BLOCK_DUE), words.open_task(2, TWO)]
        self.assertEqual(self.told(scene), ((2, 0), (2, 0), due))
        self.switch(scene, "off")
        self.assertEqual(self.told(scene)[:2], ((1, 1), (1, 1)))  # as the hooks wrote it, which stands again

    def test_a_step_changed_since_the_last_count_is_open_in_both(self):
        """A marker writes the rows anew and leaves the counts to the turn's end, so the two are of two moments."""
        scene = planned(self, on=False)
        work(scene, KEEPS, "notes = []\n")
        ends(scene)
        scene.hook("UserPromptSubmit", prompt="Sort them too.")
        scene.shell(f": frame-loop carries {handle_for(scene, KEEPS)}", call="carried")
        scene.write("keep.py", "notes = sorted([])\n")
        scene.shell(f": frame-loop done {handle_for(scene, KEEPS)}", call="done")
        self.assertEqual(self.told(scene)[1], (2, 0))  # changed since its done, which the turn's end is yet to take
        self.switch(scene, "on")
        self.assertEqual(self.told(scene)[:2], ((2, 0), (2, 0)))

    def test_a_task_skipped_with_scope_off_stays_skipped(self):
        """Written as the hooks write it: no switch has a row that nobody is to review checked."""
        scene = planned(self, on=False)
        tasks = [[1, ONE, "off", None, False], [2, TWO, "skipped", words.SCOPE_OFF, False]]
        counts = {"open": 0, "fulfilled": 3, "rest": 0, "unreviewed": 0, "skipped": 2}
        machine.set_live(scene.where, scene.session, "", counts, 1.0, tasks=tasks)
        self.assertEqual(self.told(scene)[:2], ((0, 2), (0, 2)))
        self.switch(scene, "on")
        self.assertEqual(self.told(scene)[:2], ((1, 1), (1, 1)))
        self.assertEqual(scene.by_hand("line", scene.session)[1]["tension"]["fulfilled"], 3)  # the rest stands


class DrawingNameTests(unittest.TestCase):
    def test_no_variable_of_the_bands_module_hides_the_drawing_function(self):
        """JSX compiles to calls of the global `h`: a parameter or a variable named `h` in the module that draws
        would be called in its place, and the hook that draws would throw, as the help list did in a live pane."""
        source = (Path(__file__).resolve().parent.parent / "hooks" / "band.tsx").read_text("utf-8")
        hidden = re.findall(r"\(\s*h\s*[,):]|\bh\s*=>|\b(?:const|let|var)\s+h\b", source)
        self.assertEqual(hidden, [])


class TaskFormTests(unittest.TestCase):
    def test_a_task_line_out_of_form_is_not_listed(self):
        """The helper is called directly: it keeps the live file's open tasks in the forms the hooks wrote."""
        for each in ([1, "Notes are listed."], [1, "Notes are listed.", "open", None, False]):
            with self.subTest(each=each):
                self.assertTrue(command._task_in_form(each))
        for each in ([1], ["1", "Notes are listed."], [1, 2], [1, "Notes.", "open"], [1, "Notes.", "made up", None, 0]):
            with self.subTest(each=each):
                self.assertFalse(command._task_in_form(each))


if __name__ == "__main__":
    unittest.main()
