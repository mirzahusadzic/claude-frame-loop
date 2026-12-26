"""The page on proposing tells the picker as it is drawn now: its headings, tabs, keys and marks are the band's own
words, and the storyboards, which the kit holds to what the band draws, show them where the page says they stand."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import re
import unittest
from pathlib import Path

from frameloop import words

ROOT = Path(__file__).resolve().parent.parent
LABELS = (ROOT / "hooks" / "band" / "labels.ts").read_text("utf-8")
PAGE = (ROOT / "docs" / "proposing.md").read_text("utf-8")
SETUP = (ROOT / "docs" / "setup.md").read_text("utf-8")
DRAWN = (ROOT / "tests" / "journeys" / "the-groups.txt").read_text(
    "utf-8"
)  # each tab of one plan, as the band draws it


def label(name):
    """A fixed word of the band, by its name in labels.ts."""
    return re.search(rf"^  {name}: '((?:[^'\\]|\\.)*)'", LABELS, re.M)[1].replace("\\'", "'")


def part(page, heading):
    """What stands under a heading of a page, up to the next of the same or a higher level, on one line a paragraph."""
    level = heading.split(" ")[0]
    after = page[page.index(f"\n{heading}\n") + len(heading) + 2 :]
    ends = re.search(rf"^#{{1,{len(level)}}} ", after, re.M)
    return re.sub(r"\n(?=\S)(?!- |\|)", " ", after[: ends.start()] if ends else after).replace("\n  ", " ")


PICKER = part(PAGE, "### The picker")


class PickerPageTests(unittest.TestCase):
    def test_the_header_holds_the_project_and_the_lenses_and_the_page_says_nothing_else_does(self):
        lead = PICKER.strip().split("\n\n")[0]
        self.assertIn("your project at the left", lead)
        self.assertIn(f"`{label('lensesOn')}Scope, Security`", lead)
        head = next(line for line in DRAWN.splitlines() if line.startswith("you see")).split("you see", 1)[1].split()
        self.assertEqual(" ".join(head), f"{label('name')} · shop {label('lensesOn')}Scope")
        for gone in ("· pick ·", "the line under the header names", "right above OK", "Asked again because"):
            self.assertNotIn(gone, re.sub(r"\s+", " ", PAGE))

    def test_each_heading_is_told_in_the_words_the_picker_draws(self):
        for name in ("decideAsks", "decideRisks", "decideLeaves"):
            self.assertIn(f"under {label(name)}".lower(), PICKER.lower())
        self.assertIn(f"«{label('again')}»", PICKER)
        self.assertIn(f"«{label('again')}»", part(PAGE, "### When the check finds a mismatch"))
        self.assertIn(f"under {label('decideLeaves')}", part(PAGE, "#### Questions about the plan itself"))
        for name in ("decideAsks", "decideRisks"):
            self.assertRegex(DRAWN, rf"(?m)^ {{15}}{re.escape(label(name))}$")

    def test_ok_says_how_many_are_left_as_the_page_has_it(self):
        said = label("ok") + label("okLeft")
        self.assertIn(f"«{said.format(n=3)}»", re.sub(r"\s+", " ", PICKER))
        self.assertIn(said.format(n=2), DRAWN)

    def test_a_key_is_written_as_the_last_line_writes_it(self):
        self.assertIn("`y: yes`", PICKER)
        last = [line.strip() for line in DRAWN.splitlines() if line.endswith(("esc: close", "h: help · esc"))]
        self.assertGreater(len(last), 5)
        for line in last:
            for key in line.split(" · "):
                self.assertRegex(key, r"^\S+(: \S+)?$")  # «y: yes», or a key alone where there is no room for more

    def test_who_reviews_a_lens_is_told_as_the_tab_lenses_says_it(self):
        lenses = re.sub(r"\s+", " ", part(PAGE, "#### What a review looks for"))
        shown = re.search(r"as «([^»]+)»", lenses[lenses.index("**Who reviews each**") :])[1].split(" · ")
        self.assertEqual(shown[1:], [words.REVIEWERS["once"], "code sent to OpenAI"])
        self.assertIn(f"«{words.REVIEWERS['scope']}»", lenses)
        self.assertIn("in its tab Lenses", re.sub(r"\s+", " ", part(SETUP, "#### In the settings pane")))

    def test_what_a_plan_laid_out_again_changes_is_told_in_the_words_of_its_heading(self):
        said = re.search(r"beside that what it adds, revises and keeps, as «([^»]+)»", re.sub(r"\s+", " ", PICKER))[1]
        found = re.findall(r"(\w+)(?: ·|$)", said)
        self.assertEqual(found, re.findall(r"'(\w+)'", re.search(r"revision: \{([^}]*)\}", LABELS)[1])[:3])


if __name__ == "__main__":
    unittest.main()
