"""A session is told each thing when it has use of it: when to propose as it starts, and what to do with a plan once
one stands. And it keeps to one plan, where the host asks for a second one in a file."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import re
import unittest

from reviewed import FINDS, KEEPS, answers, ends, planned, work
from reviewed import told as answered
from scene import Scene, declared, entry, lay, on_item

from frameloop import hooks, machine, words


def told(answer: dict) -> str:
    return (answer.get("hookSpecificOutput") or {}).get("additionalContext", "")


def approved(scene, said: str = "Notes keep their order.") -> None:
    items = [declared("T1", said), entry("W1", f"{said} It holds in the list.", rests=[on_item("T1")])]
    ident = scene.propose(lay(items, [(f"{said} The list does it.", ["W1"])]))["id"]
    code, answer = scene.approving(ident, "--ticked", "0,1")
    assert code == 0, answer


class ToldWhenNeededTests(unittest.TestCase):
    def test_with_no_plan_a_session_is_told_when_to_propose_and_nothing_more(self):
        said = told(Scene(self).hook("SessionStart", source="startup"))
        self.assertEqual(said, "\n".join([words.PROPOSE, words.NO_FRAME.format(switch=words.OFF)]))
        self.assertLess(len(said), 1_500)

    def test_the_first_approved_plan_brings_what_to_do_with_it_once(self):
        scene = Scene(self)
        scene.hook("SessionStart", source="startup")
        self.assertNotIn(words.NEXT_ACTS_HEAD, told(scene.hook("UserPromptSubmit", prompt="Keep their order.")))
        approved(scene)
        said = told(scene.hook("UserPromptSubmit", prompt="I approved the plan."))
        self.assertIn(words.HANDLES_PIECES, said)
        self.assertEqual(said.count("\n".join(words.briefing())), 1)
        self.assertLess(said.index(words.HANDLES_PIECES), said.index(words.NEXT_ACTS_HEAD))  # its steps first
        approved(scene, "Notes can be exported.")
        again = told(scene.hook("UserPromptSubmit", prompt="I approved the plan."))
        self.assertIn(words.HANDLES_PIECES, again)
        self.assertNotIn(words.NEXT_ACTS_HEAD, again)  # told once in this session

    def test_a_session_that_starts_over_a_plan_is_told_as_it_starts_and_at_no_prompt_after(self):
        scene = planned(self)
        for source in ("startup", "resume", "clear", "compact"):  # what it read before may be gone from its context
            with self.subTest(source=source):
                said = told(scene.hook("SessionStart", source=source))
                self.assertTrue(said.startswith(words.PROPOSE) and said.endswith("\n".join(words.briefing())))
                self.assertNotIn(words.NEXT_ACTS_HEAD, told(scene.hook("UserPromptSubmit", prompt="Go on.")))

    def test_a_plan_that_comes_by_a_pull_brings_it_too(self):
        scene = planned(self)
        frame = scene.project / ".frame" / "frame.json"
        text = frame.read_bytes()
        frame.unlink()
        self.assertNotIn(words.NEXT_ACTS_HEAD, told(scene.hook("SessionStart", source="startup")))
        frame.write_bytes(text)
        self.assertIn(words.NEXT_ACTS_HEAD, told(scene.hook("UserPromptSubmit", prompt="I pulled.")))

    def test_a_plan_file_left_out_as_it_is_read_is_one_to_be_told_of(self):
        scene = Scene(self)
        scene.write(".frame/frame.json", "{\n")
        said = told(scene.hook("SessionStart", source="startup"))
        self.assertIn(words.NEXT_ACTS_HEAD, said)  # the table says to mend the file

    def test_a_risk_they_took_is_no_step_to_mark(self):
        scene = Scene(self)
        items = [
            declared("T1", "Notes keep their order."),
            entry("W1", "The list sorts by date.", rests=[on_item("T1")]),
            entry("U1", "Nobody tried it on Linux.", None, [], "unknown", "unverified", "unknown", "uncertainty"),
        ]
        ident = scene.propose(lay(items, [("The list is in order.", ["W1"]), ("Linux stays untried.", ["U1"])]))["id"]
        code, answer = scene.approving(ident, "--ticked", "0,1,2")
        self.assertEqual(code, 0, answer)
        said = told(scene.hook("UserPromptSubmit", prompt="Go."))
        self.assertIn("The list is in order.", said)
        self.assertNotIn("Linux stays untried.", said)  # closed as they approved it: no marker is owed for it

    def test_another_session_is_told_for_itself(self):
        scene = Scene(self)
        scene.hook("SessionStart", source="startup")
        scene.hook("SessionStart", source="startup", session_id="other")
        approved(scene)
        self.assertIn(words.NEXT_ACTS_HEAD, told(scene.hook("UserPromptSubmit", prompt="Go.")))
        self.assertIn(words.NEXT_ACTS_HEAD, told(scene.hook("UserPromptSubmit", prompt="Go.", session_id="other")))
        briefed = [row["session"] for row in machine.tail(scene.where) if row.get("event") == "briefed"]
        self.assertEqual(sorted(briefed), sorted({*briefed}))  # a row each, and no more


def banded(scene) -> dict:
    """What the band adds to each event it passes on: the folder the session works in."""
    return {hooks.ROOT: str(scene.project)}


def asked(said: str) -> list[str]:
    """The states whose act stands in what a session is told."""
    return re.findall(r"(?m)^  (.*) → ", said)


class ActWithItsStateTests(unittest.TestCase):
    """Sixteen acts were told at once as a plan was approved, of which a session met one or two."""

    def met(self, scene, state, once=True):
        """What the session is told at its next prompt and at its next start: the act of that state alone."""
        states = [each for each, _ in words.NEXT_ACTS]
        (state,) = [each for each in states if each.startswith(state)]
        said = told(scene.hook("UserPromptSubmit", prompt="Made up.", **banded(scene)))
        self.assertEqual(asked(said), [state], said)
        self.assertEqual(asked(told(scene.hook("UserPromptSubmit", prompt="Again.", **banded(scene)))), [])
        if once:
            again = told(scene.hook("SessionStart", source="resume", **banded(scene)))
            self.assertEqual(asked(again), [state], again)
            self.assertTrue(again.endswith("\n".join([words.CARRY, words.SETTLE])))

    def test_an_approved_plan_brings_the_markers_and_the_close_and_no_act(self):
        scene = Scene(self)
        scene.hook("SessionStart", source="startup", **banded(scene))
        approved(scene)
        said = told(scene.hook("UserPromptSubmit", prompt="I approved the plan.", **banded(scene)))
        self.assertIn("\n".join([words.CARRY, words.SETTLE]), said)
        self.assertNotIn(words.NEXT_ACTS_HEAD, said)
        self.assertNotIn(words.NEXT_ACTS_HEAD, told(scene.hook("SessionStart", source="resume", **banded(scene))))

    def test_a_no_of_the_review(self):
        scene = planned(self)
        answers(scene, answered(("yes",), ("no", "The line drops the last note.")))
        work(scene, KEEPS, "notes = []\n")
        ends(scene)
        self.met(scene, "failed, «what the reviewer said»")

    def test_a_command_that_failed(self):
        scene = planned(self, command="exit 3")
        work(scene, KEEPS, "notes = []\n")
        ends(scene)
        self.met(scene, "command failed")

    def test_a_path_rule_broken(self):
        scene = planned(self, rule=("kept.txt",), files={"kept.txt": "a\n"})
        scene.declare("", KEEPS)
        scene.write("kept.txt", "b\n")
        ends(scene)
        self.met(scene, "failed, touched")

    def test_a_step_opened_again(self):
        scene = planned(self)
        work(scene, KEEPS, "notes = []\n")
        ends(scene)
        scene.hook("UserPromptSubmit", prompt="Made up.", **banded(scene))
        scene.declare("", FINDS)
        scene.write("keep.py", "notes = [1]\n")
        ends(scene)
        self.met(scene, "open again")

    def test_a_line_held_back(self):
        scene = planned(self)
        work(scene, KEEPS, 'key = "gh' + "p_" + "a1B2" * 9 + '"\n')
        ends(scene)
        self.met(scene, "not reviewed, line held back")

    def test_a_step_done_with_nothing_changed(self):
        scene = planned(self)
        scene.declare("", KEEPS)
        scene.done(KEEPS)
        ends(scene)
        self.met(scene, "not reviewed, no lines changed")

    def test_a_review_that_gave_no_answer(self):
        scene = planned(self)
        answers(scene, "maybe")
        work(scene, KEEPS, "notes = []\n")
        ends(scene)
        self.met(scene, "not reviewed, <why>")

    def test_a_step_too_large_to_review(self):
        scene = planned(self)
        work(scene, KEEPS, "".join(f"note_{n} = 'a made up line long enough to count'\n" for n in range(7000)))
        ends(scene)
        self.met(scene, "open, past the KB limit")

    def test_work_with_no_step_carried_says_so_in_its_own_line(self):
        scene = planned(self)
        scene.write("other.py", "a = 1\n")
        ends(scene)
        said = told(scene.hook("UserPromptSubmit", prompt="Made up.", **banded(scene)))
        self.assertIn(words.UNDECLARED_HOW, said)
        self.assertNotIn(words.NEXT_ACTS_HEAD, said)

    def test_a_plan_file_left_out(self):
        scene = Scene(self)
        scene.write(".frame/frame.json", "{\n")
        said = told(scene.hook("SessionStart", source="startup", **banded(scene)))
        self.assertEqual(asked(said), ["`.frame/frame.json`, left out"])

    def test_a_check_that_wakes_the_session_brings_the_act_with_its_report(self):
        scene = planned(self)
        answers(scene, answered(("no", "The line drops the last note."), ("yes",)))
        work(scene, KEEPS, "notes = []\n")
        way = ends(scene)[0]["reason"]
        said = told(scene.hook("UserPromptSubmit", prompt=f"Stop hook feedback:\n{way}", **banded(scene)))
        self.assertEqual(asked(said), ["failed, «what the reviewer said»"])

    def test_every_state_but_the_one_its_own_line_tells_has_a_sign(self):
        self.assertEqual(len(words.ACT_SIGNS), len(words.NEXT_ACTS))
        without = [state for (state, _), sign in zip(words.NEXT_ACTS, words.ACT_SIGNS) if sign is None]
        self.assertEqual(without, [words.NOT_CARRIED])


class SignTests(unittest.TestCase):
    """The states no turn above makes, each by the line that tells it."""

    def test_each_line_brings_its_act(self):
        for line, state in (
            (words.approved_apart(".frame/frame.json", 1), "approved elsewhere, waiting"),
            (words.UNLIKE.format(file=".frame/frame.json"), "not as approved"),
            ("- not read: Notes keep their order. · " + words.NO_REVIEW_KEPT, f"not done, or {words.NO_REVIEW_KEPT}"),
            ("- not read: Notes keep their order. · " + words.BLOCK_DUE, f"{words.BLOCK_TO_RUN}, or {words.BLOCK_DUE}"),
            ("  ✗ failed  3  Extra: A list of tags.", "extra, work that serves none of their tasks"),
        ):
            with self.subTest(line=line):
                self.assertEqual(asked("\n".join(words.acts(line))), [state])

    def test_what_passed_asks_nothing(self):
        for line in (
            "frame-loop checked «Notes keep their order.»: passed",
            "frame-loop · Security · " + words.LENS_NONE,
            "- not read: A search gives each note. · not done",
            "frame-loop: this turn changed the work · 1 step, 1 passed",
        ):
            with self.subTest(line=line):
                self.assertEqual(words.acts(line), [])


class OnePlanTests(unittest.TestCase):
    """The host adds a note of its own to a message that speaks of a plan: put it in a file, for the person's comments
    beside the chat. Two of three new sessions then wrote the plan twice."""

    def test_the_picker_is_said_to_meet_a_note_that_asks_for_a_file(self):
        self.assertIn("a request to plan is met by it", words.PROPOSE)
        self.assertIn("so is a note that asks you to put the plan in a file or a sidebar", words.PROPOSE)

    def test_a_second_plan_waits_for_the_person_to_ask_for_one(self):
        self.assertIn("only where the person asks for it outside the picker", words.PROPOSE)


if __name__ == "__main__":
    unittest.main()
