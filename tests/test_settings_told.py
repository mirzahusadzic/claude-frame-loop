"""The pages tell the settings pane as it stands: a tab for each lens and one for the recipes, the rows of a tab by the
names they bear, its lists, Save and its last line, each word read from the code. And nothing of the pane before it."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import re
import unittest
from pathlib import Path

from frameloop import lens, words

ROOT = Path(__file__).resolve().parent.parent
LABELS = (ROOT / "hooks" / "band" / "labels.ts").read_text("utf-8")


def page(name: str) -> str:
    return " ".join((ROOT / name).read_text("utf-8").split())


def part(name: str, title: str) -> str:
    """One `####` part of a page, on one line."""
    text = (ROOT / name).read_text("utf-8").split(f"\n#### {title}\n", 1)[1]
    return " ".join(re.split(r"\n(?:####? |---\n)", text, maxsplit=1)[0].split())


def begun(said: str) -> str:
    """A word as a line of the pane begins with it."""
    return said[0].upper() + said[1:]


class SettingsToldTests(unittest.TestCase):
    pane = part("docs/setup.md", "In the settings pane")
    often = part("docs/setup.md", "How often, and at what limits")
    recipes = part("docs/setup.md", "Recipes")

    def test_a_tab_for_each_lens_and_one_for_the_recipes_by_their_digits(self):
        self.assertIn("a tab for each lens", self.pane)
        tabs = len((lens.SCOPE, *lens.OFFERED)) + 1
        self.assertIn(f"`1` to `{tabs}`", self.pane)
        for name in (lens.SCOPE, *lens.OFFERED):
            self.assertIn(begun(name), self.pane)
        self.assertRegex(self.pane, r"one for the \[recipes\]")

    def test_the_rows_of_a_tab_by_the_names_they_bear(self):
        for name in ("Reviewer", begun(words.REVIEWERS["thinks"])):
            self.assertIn(f"**{name}**", self.pane)
        for name in (words.REVIEWERS["asked"], "limits"):
            self.assertIn(f"**{begun(name)}**", self.often)
        for said in (words.REVIEWERS["every"], words.REVIEWERS["once"], words.LIMITS["none"]):
            self.assertIn(f"«{said}»", self.often)
        self.assertIn(re.search(r"left: '([^']+)'", LABELS)[1], self.pane)  # an effort nobody picked

    def test_each_limit_by_the_name_its_list_gives_it(self):
        for name in ("in", "out", "money"):
            self.assertIn(f"**{begun(words.LIMITS[name])}.**", self.often)

    def test_a_list_closes_and_goes_by_pages_and_save_counts(self):
        for said in ("esc", "page", "under its row"):
            self.assertIn(said, self.pane)
        self.assertIn("«Save 3 changes»", self.pane)
        self.assertRegex(LABELS, r"save: '[^']*Save \{n\} change")

    def test_the_last_line_without_the_keyboard_as_it_stands(self):
        said = re.search(r"takeKeys: '([^']+)'", LABELS)[1]
        self.assertIn(f"«{said}»", self.pane)

    def test_each_recipe_by_who_reviews_every_revision_and_who_once_per_step(self):
        for title, does in words.RECIPES.values():
            row = re.search(rf"\| {title} \| ([^|]+) \| ([^|]+) \|", self.recipes)
            first = re.match(r"(\w+) reviews every revision", does)[1]
            self.assertTrue(row[1].startswith(first), title)
            once = re.search(r"; (\w+) reviews (.+) once per step", does)
            self.assertEqual(row[2].split(",")[0], once[1] if once else "nobody", title)
            for name in re.findall(r"\w+", once[2]) if once else ():
                self.assertTrue(name == "and" or begun(name) in row[2], (title, name))

    def test_the_readme_and_its_picture_tell_the_tabs(self):
        readme = page("README.md")
        text = (ROOT / "README.md").read_text("utf-8").split("\n### Who reviews\n")[1]
        section = " ".join(text.split("\n---\n")[0].split())
        self.assertIn("a tab for each lens", section)
        told = re.search(r'docs/images/settings\.gif"[^>]* alt="([^"]*)"', readme)[1]
        self.assertIn("tab", told)
        self.assertIn("Recipes", told)

    def test_nothing_is_left_of_the_pane_before(self):
        before = ("lenses above the models", "pane's second list", "scrolls through the rest", "as Scope.", "who pays")
        before += ("Who pays", "Tokens in.", "Tokens out.", "Money for a plan", "each with its question")
        for name in ("README.md", "docs/setup.md", "docs/proposing.md", "docs/checking.md", "docs/words.md"):
            for gone in before:
                with self.subTest(page=name, gone=gone):
                    self.assertNotIn(gone, page(name))


if __name__ == "__main__":
    unittest.main()
