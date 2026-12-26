"""The page on checking tells what can be typed after /frame-loop, held to the band's own list of it."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LABELS = (ROOT / "hooks" / "band" / "labels.ts").read_text("utf-8")
PAGE = (ROOT / "docs" / "checking.md").read_text("utf-8")


class CommandToldTests(unittest.TestCase):
    def setUp(self):
        self.words = re.findall(r"'/frame-loop (\w+)  ", LABELS)  # as the list the prompt completes from holds them
        section = PAGE.split("\n#### What `/frame-loop` shows\n", 1)[1].split("\n#### ", 1)[0]
        self.bullets = [" ".join(each.split()) for each in section.split("\n- ")[1:]]

    def told(self, lead: str) -> str:
        found = [each for each in self.bullets if each.startswith(f"**{lead}")]
        self.assertEqual(len(found), 1, lead)
        return found[0]

    def test_it_tells_that_tab_completes_a_word(self):
        told = self.told("Tab completes the word")
        shown = re.findall(r"`(\w+)` to `(\w+)`", told)
        self.assertGreater(len(shown), 1)
        for typed, word in shown:
            with self.subTest(typed=typed):  # one word alone fits what is typed there, so tab gives it
                self.assertEqual([each for each in self.words if each.startswith(typed)], [word])
        self.assertIn("with what it does", told)

    def test_it_tells_where_each_word_is_listed(self):
        self.assertIn("each word you can type after it, with what it does", self.told("With no plan yet"))

    def test_the_hint_after_the_command_names_the_same_words(self):
        self.assertEqual(len(self.words), 4)
        band = (ROOT / "hooks" / "band.tsx").read_text("utf-8")
        self.assertIn(f"argumentHint: '[{'|'.join(self.words)}]'", band)


if __name__ == "__main__":
    unittest.main()
