"""The words a session reads of the workflow: one name for a step of the plan, one act for a state, and each word that
the plan's rows or the block use told where the session first meets it."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import re
import unittest

from scene import ROOT, Scene, texts
from test_judged import RISKY, judging, tasked
from test_propose_text import FIELDS, FRONT

from frameloop import machine, watch, words

# Where "piece" still stands: the words no row of a plan holds, a value of the plan file, and the two faults of that
# file whose words the shared cases fix for every client (`contract/`).
SPARED = {FIELDS["words"], '"piece" or "close"', words.PUT_WITH_NONE, words.CHECK_WITH_NONE}


def bare(said: str) -> str:
    """A text less its slots, which a code name fills in and nobody reads."""
    return re.sub(r"\{[a-z]+\}", "", said)


class NameTests(unittest.TestCase):
    def test_a_step_has_one_name_in_every_text(self):
        told = (ROOT / "docs" / "told.md").read_text("utf-8")
        blocks = re.findall(r"````text\n(.*?)\n````", told, re.S)
        lines = [line for block in blocks for line in block.splitlines() if line not in SPARED]
        self.assertGreater(len(lines), 400)
        self.assertEqual([line for line in lines if re.search(r"\bpieces?\b", bare(line))], [])


class ActTests(unittest.TestCase):
    states = [state for state, _ in words.NEXT_ACTS]

    def test_no_state_stands_beside_two_acts(self):
        self.assertEqual(len(self.states), len(set(self.states)))
        self.assertEqual([state for state in self.states if state.startswith(words.STATE_NOT_READ)], [])
        acts = dict(words.NEXT_ACTS)
        self.assertEqual(acts[f"not done, or {words.NO_REVIEW_KEPT}"], "declare the step done")
        self.assertTrue(acts[f"{words.BLOCK_TO_RUN}, or {words.BLOCK_DUE}"].startswith("nothing: "))

    def test_a_lens_and_an_extra_say_what_they_are(self):
        self.assertTrue(
            any(
                state.startswith("◦ a lens, one more question the person has each review answer")
                for state in self.states
            )
        )
        self.assertIn("extra, work that serves none of their tasks", self.states)


class FirstWordsTests(unittest.TestCase):
    def test_a_session_knows_when_the_review_reads_and_what_no_review_means(self):
        for said in (
            "a review reads the code each finished step changed, once your turn ends",  # and no page or command
            "never between two steps, so finish them all first",  # or a session ends its turn at each done
            "say in your last message that the review of the code is still to come",
            "off, until the person types `/frame-loop on`, no review comes and each step reads «skipped»",
            "Plan in the same way, and say there that no review read the work",
            "nor does measuring, a try that leaves the project's files as they were, or pushing",
        ):
            with self.subTest(said=said):
                self.assertIn(said, words.PROPOSE)
        self.assertIn("With the check on, one review reads each finished step’s code change", FRONT)

    def test_the_turn_s_line_says_what_is_ready(self):
        self.assertTrue(words.READY.endswith("nothing left to do"))

    def test_the_markers_say_when_what_they_take_and_what_the_new_folder_is(self):
        carry, done = words.CARRY.index("carries <handle>"), words.CARRY.index("done <handle>")
        self.assertLess(words.CARRY.index("before the first edit of a step"), carry)
        self.assertLess(carry, words.CARRY.index("once it is finished"))
        self.assertLess(words.CARRY.index("once it is finished"), done)
        self.assertIn("`.frame/` holds the approved plan", words.CARRY)
        self.assertIn("one or more, a line each", words.CARRY)  # two joined by a semicolon are refused
        self.assertIn("to change a step after its done, carry it and declare it done again", words.CARRY)

    def test_what_a_review_found_is_said_to_come_by_itself(self):
        self.assertIn("It wakes you where something is yours to mend", words.PROPOSE)

    def test_what_a_picker_that_opened_asks_leaves_room_for_work_half_built(self):
        told = (ROOT / "docs" / "told.md").read_text("utf-8")
        self.assertIn("point to the picker in one sentence", told)
        self.assertIn("say what stands half-built", told)

    def test_a_reason_says_how_to_reword_and_when_work_dropped_is_taken_out(self):
        self.assertIn("To reword a task or a row, send its id with the new words", FIELDS["reason"])
        self.assertIn("take work they dropped out of the project first", FIELDS["reason"])

    def test_a_small_change_a_step_needs_asks_for_no_plan_of_its_own(self):
        self.assertIn("An edit that a step turns out to need for its rows to hold", words.PROPOSE)

    def test_a_question_and_a_risk_say_what_becomes_of_them(self):
        self.assertIn("ask them as they approve", FRONT)
        self.assertIn("nothing is done for it", FIELDS["check"])


class DoneTests(unittest.TestCase):
    def done(self, scene: Scene, handle: str) -> str:
        scene.hook("UserPromptSubmit", prompt="Made up.")
        scene.write("list.py", "notes = sorted(notes)\n")
        return texts(scene.shell(f": frame-loop done {handle}", call="done"))[0]

    def test_a_done_says_its_check_is_still_to_come(self):
        said = self.done(*judging(self))
        self.assertTrue(said.endswith(words.SEP + words.REVIEW_COMES), said)

    def test_a_done_with_the_check_off_says_nobody_reads_it(self):
        scene, handle = judging(self)
        machine.set_switch(scene.where, False)
        said = self.done(scene, handle)
        self.assertTrue(said.endswith(words.SEP + words.NOT_READ_STATES["off"]), said)

    def test_a_carry_promises_no_check(self):
        scene, handle = judging(self)
        self.assertNotIn(words.REVIEW_COMES, texts(scene.shell(f": frame-loop carries {handle}", call="carries"))[0])


class SwitchTests(unittest.TestCase):
    """The start tells the switch as it stood, and the person may set it before their first message."""

    def test_a_switch_set_since_the_start_is_told_with_the_next_message_and_once(self):
        scene = Scene(self)
        self.assertIn("check off", words.NO_FRAME.format(switch=words.OFF))
        scene.hook("SessionStart", source="startup")
        self.assertEqual(texts(scene.hook("UserPromptSubmit", prompt="Made up.")), [])
        now = "frame-loop: check now "  # or it reads as one more line beside the start's «check off»
        for setting, said in (("on", f"{now}on"), ("off", words.SWITCHED_OFF.replace("frame-loop: check ", now))):
            with self.subTest(setting=setting):
                scene.pressed("switch", setting)
                self.assertEqual(texts(scene.hook("UserPromptSubmit", prompt="Made up.")), [said])
                self.assertEqual(texts(scene.hook("UserPromptSubmit", prompt="Made up again.")), [])

    def test_only_the_persons_own_switch_since_that_session_was_told_counts(self):
        scene = Scene(self)
        scene.hook("SessionStart", source="startup")
        scene.pressed("switch", "on")
        scene.hook("SessionStart", source="startup", session_id="other")  # which tells it as it stands
        self.assertEqual(texts(scene.hook("UserPromptSubmit", prompt="Made up.", session_id="other")), [])
        self.assertTrue(watch.switched_untold(scene.where, scene.session))
        (scene.where / watch.WATCH).write_text("{}", "utf-8")
        self.assertFalse(watch.switched_untold(scene.where, scene.session))


class ReportTests(unittest.TestCase):
    """What a session is told of its own turn, in words that need nothing explained."""

    def test_the_line_counts_the_steps(self):
        self.assertEqual(words.counted({"fulfilled": 1}), "1 step, 1 passed")
        self.assertEqual(words.counted({"fulfilled": 1, "open": 1}), "2 steps, 1 passed, 1 open")

    def test_a_risk_the_person_took_is_no_step_of_the_line_and_closed_by_them(self):
        """A session read «2 steps, 1 passed, 1 closed by you» of a plan of one step, and took «you» for itself."""
        scene, handle = tasked(self, risky=True)
        started = "\n".join(texts(scene.hook("SessionStart", source="startup")))
        self.assertIn(f"- closed by the person ({words.RISK_TAKEN}): {RISKY}", started)
        self.assertNotIn(words.REST, started)
        scene.hook("UserPromptSubmit", prompt="Go.")
        scene.shell(f": frame-loop carries {handle}", call="r-0")
        scene.write("list.py", "notes = sorted(notes)\n")
        scene.shell(f": frame-loop done {handle}", call="r-1")
        scene.hook("Stop", stop_hook_active=False)
        told = "\n".join(texts(scene.hook("UserPromptSubmit", prompt="And now?")))
        self.assertIn("1 step, 1 passed", told)
        self.assertIn("its report shown to the person", told)  # so nobody asks whether to pass it on

    def test_the_words_of_a_row_stay_as_the_person_approved_them(self):
        said = "- passed: A step closed by you leaves the list."
        self.assertEqual(words.to_session(said), said)

    def test_no_line_of_a_turn_or_a_marker_names_a_place(self):
        for said in (words.TURN, words.CARRIES_NOTED, words.AGAINST, words.AGAINST_PREDICTION):
            self.assertNotRegex(said, r"root|\{place|prediction")


class PlanTests(unittest.TestCase):
    """What sessions asked after building with a plan: each answer stands where the question comes up."""

    def test_the_tool_says_what_its_checks_leave_out(self):
        self.assertIn("A limit they accept in code you leave as it is shows in no change, so it is a risk", FRONT)
        self.assertIn("or a limit they accept, is a `risk`", FIELDS["check"])
        self.assertIn("Tests you add unasked need no item", FRONT)
        self.assertIn(
            "Leave `.frame/`, where frame-loop writes the plan, out of a check of every file", FIELDS["command"]
        )
        self.assertNotIn("only to time it", FIELDS["command"])
        self.assertIn("an untouched rule, a contract and a risk need no step", FIELDS["order"])

    def test_a_plan_brought_back_says_what_becomes_of_a_row_left_out(self):
        for said in (
            "each task it is about and every row under that task, those that stay too; a task left out stays as it is",
            "The reason alone, no items, closes each task, step or row it names as it stands",
            "once the person says yes, and never as passed",
        ):
            with self.subTest(said=said):
                self.assertIn(said, FIELDS["reason"])  # where a plan is changed, not in every session's start
        self.assertEqual(words.briefing(whole=False), [words.CARRY])

    def test_a_command_says_who_runs_it(self):
        self.assertIn("run as the person from the top of the project", FIELDS["command"])

    def test_the_guide_never_asks_for_labels_and_says_to_leave_them_out(self):
        self.assertIn("Leave out each item's layer, role, provenance and status, though the brief", words.LAY_ANSWER)

    def test_the_plan_file_is_named(self):
        self.assertIn("`.frame/frame.json`, left out", dict(words.NEXT_ACTS))


if __name__ == "__main__":
    unittest.main()
