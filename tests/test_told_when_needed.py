"""A session is told each thing when it has use of it: when to propose as it starts, and what to do with a plan once
one stands. And it keeps to one plan, where the host asks for a second one in a file."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

from reviewed import planned
from scene import Scene, declared, entry, lay, on_item

from frameloop import machine, words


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
