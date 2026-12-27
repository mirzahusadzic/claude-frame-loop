"""The pages tell how a step the agent cannot clear ends as the tool ends it: sent back twice at most, asked of the
person in the picker, its plan kept until they answered, and a step that passed kept so once finished ones wrote over
it."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import re
import unittest
from pathlib import Path

from frameloop import hooks, words

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
PEOPLE = [ROOT / "README.md", *sorted(path for path in DOCS.glob("*.md") if path.name != "told.md")]
TIMES = {1: "once", 2: "twice", 3: "three times"}


def flat(path) -> str:
    return " ".join(path.read_text("utf-8").split())


def part(page: str, title: str) -> str:
    """The text of a page under one of its headings, up to the next heading or rule."""
    text = (DOCS / page).read_text("utf-8").split(f"#### {title}\n", 1)[1]
    return " ".join(re.split(r"\n(?:#{3,4} |---\n)", text)[0].split())


def label(name: str) -> str:
    """A fixed word of the band."""
    text = (ROOT / "hooks" / "band" / "labels.ts").read_text("utf-8")
    return re.search(rf"^  {name}: '([^']+)'", text, re.M).group(1)


class RepairTests(unittest.TestCase):
    def test_the_pages_say_how_often_the_agent_is_sent_back(self):
        back = part("checking.md", "Back to the agent")
        self.assertIn(f"sent back at most {TIMES[hooks.REPAIRS]} for each message you send", back)
        self.assertIn(f"by itself, {TIMES[hooks.REPAIRS]} at most", flat(ROOT / "README.md"))
        self.assertIn("goes back the same way, once", back)  # what a lens found

    def test_no_page_says_it_is_sent_back_once(self):
        for path in PEOPLE:
            with self.subTest(page=path.name):
                self.assertNotRegex(flat(path), r"(?i)sent back once|what did not hold, once|told once a turn")


class AskedTests(unittest.TestCase):
    def test_the_page_tells_both_questions_as_the_picker_asks_them(self):
        asked = part("checking.md", "What the picker asks by itself")
        for question in (words.ACCEPT_ASK, words.CLOSE_ASK):
            self.assertIn(f"«{question}»", asked)
        self.assertIn(f"«{label('asks')}»", asked)

    def test_no_page_says_that_a_step_not_reviewed_holds_nothing(self):
        for path in PEOPLE:
            with self.subTest(page=path.name):
                self.assertNotRegex(flat(path), r"(?i)not reviewed\W+(?:with the reason, and )?holds nothing")

    def test_each_page_that_names_it_leads_there(self):
        there = "checking.md#what-the-picker-asks-by-itself"
        self.assertIn(there, part("proposing.md", "A new request over an earlier plan"))
        guide = (ROOT / "AGENTS.md").read_text("utf-8")
        for title in ("What the person is asked by itself", "The question the picker opens by itself"):
            self.assertIn(there, guide.split(f"#### {title}\n", 1)[1].split("\n- ", 1)[0])


class PlanTests(unittest.TestCase):
    def test_the_page_says_what_a_finished_plan_is_and_what_keeps_one(self):
        plans = part("proposing.md", "A new request over an earlier plan")
        finished = plans.split("**A finished plan is retired whole.**", 1)[1].split("**", 1)[0]
        self.assertIn("accepted or closed by you", finished)
        self.assertNotIn("not reviewed", finished)
        self.assertIn("**A step nobody reviewed keeps its plan.**", plans)
        self.assertIn("The plan stays, and counts as open, until you answer for that step", plans)

    def test_the_page_says_what_becomes_of_lines_later_steps_replaced(self):
        taken = part("working.md", "Lines taken over")
        for lead in ("A piece that passed keeps its pass", "Only finished pieces count.", "It counts as settled."):
            self.assertIn(f"**{lead}**", taken)


if __name__ == "__main__":
    unittest.main()
