"""What a session is told first: in plain words what frame-loop is and when to propose a plan, before the plan as it
stands. A session that never met the tool, in a project with no plan, reads these words and nothing else of it."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import sys
import unittest
from pathlib import Path

from reviewed import planned
from scene import Scene

from frameloop import words

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import told  # noqa: E402  (the band's words, read as the page made of them reads them)


def first(scene, source="startup") -> str:
    return scene.hook("SessionStart", source=source)["hookSpecificOutput"]["additionalContext"]


class FirstWordsTests(unittest.TestCase):
    def test_a_session_with_no_plan_reads_what_it_is_and_when_to_propose_before_all_else(self):
        said = first(Scene(self))
        self.assertTrue(said.startswith("frame-loop is on in this project."), said[:200])
        opening = said.split("\nframe-loop · ", 1)[0]
        self.assertIn("a plan of the work", opening)
        self.assertIn("mcp__frame-loop__propose", opening)
        self.assertIn("before your first edit", opening)
        self.assertLess(said.index("before your first edit"), said.index("frame-loop · no plan"))

    def test_it_says_so_of_small_changes_too_and_never_of_a_question(self):
        self.assertIn("for a small change too", words.PROPOSE)
        self.assertIn("without asking whether to", words.PROPOSE)
        self.assertRegex(words.PROPOSE, r"A question needs no plan")

    def test_a_plan_goes_to_the_picker_alone(self):
        self.assertIn("The picker is the person's plan for review", words.PROPOSE)
        self.assertIn("Write a second one only where the person asks for it", words.PROPOSE)

    def test_a_session_that_starts_over_a_plan_reads_it_first_too_and_once(self):
        scene = planned(self)
        for source in ("startup", "resume", "clear", "compact"):
            with self.subTest(source=source):
                said = first(scene, source)
                self.assertTrue(said.startswith(words.PROPOSE), said[:200])
                self.assertEqual(said.count("mcp__frame-loop__propose"), 1)

    def test_it_is_written_in_sentences_as_a_person_would_write_it(self):
        self.assertNotIn(" · ", words.PROPOSE)
        self.assertNotIn("→", words.PROPOSE)
        for line in words.PROPOSE.split("\n"):
            with self.subTest(line=line[:40]):
                self.assertRegex(line, r"\.$")

    def test_the_status_the_person_asks_for_holds_none_of_it(self):
        scene = Scene(self)
        self.assertNotIn(words.PROPOSE, scene.by_hand("status")[1])

    def test_the_tool_itself_says_it_of_small_work_too(self):
        labels = told.block(told.LABELS.read_text("utf-8"), "LABELS")
        self.assertIn("however small", labels)


if __name__ == "__main__":
    unittest.main()
