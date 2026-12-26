"""Text measured in a terminal's cells, as the band measures it: where a line is padded or cut, a wide character
takes two cells, and a cut never falls inside a character."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import re
import unicodedata
import unittest
from pathlib import Path

from frameloop import cells, claims, words

BAND = Path(__file__).resolve().parent.parent / "hooks" / "band" / "cells.ts"


class CellsTests(unittest.TestCase):
    def test_the_table_of_wide_characters_is_the_bands(self):
        source = BAND.read_text("utf-8").split("export const WIDE_RANGES = [", 1)[1].split("]", 1)[0]
        self.assertEqual(",".join(re.findall(r"'([^']*)'", source)), cells.WIDE_RANGES)

    def test_every_wide_or_fullwidth_character_this_python_knows_takes_two_cells_but_a_mark(self):
        known = ((chr(point), unicodedata.category(chr(point))) for point in range(0x110000))
        wide = [one for one, kind in known if unicodedata.east_asian_width(one) in "WF" and kind[0] not in "CM"]
        self.assertEqual([f"U+{ord(one):04X}" for one in wide if cells.cells(one) != 2], [])

    def test_wide_characters_and_emoji_take_two_cells_and_marks_joiners_and_selectors_none(self):
        for text, width in (
            ("notes", 5), ("标签", 4), ("ノート", 6), ("메모", 4), ("Ａ", 2), ("ｱ", 1), ("\u3000", 2), ("😀", 2),
            ("e\u0301", 1), ("\u0301", 0), ("\u200d", 0), ("\ufe0f", 0), ("\u1112\u1161\u11ab", 2), ("a\u0308b", 2),
            ("é", 1), ("\x07", 0),
        ):  # fmt: skip
            with self.subTest(text=text.encode("unicode_escape")):
                self.assertEqual(cells.cells(text), width)

    def test_an_emoji_sequence_is_one_character_of_two_cells(self):
        for text in ("👍🏽", "❤️", "🇸🇪", "👨\u200d👩\u200d👧", "🧑\u200d⚕️", "🏳️\u200d🌈", "1️⃣"):
            with self.subTest(text=text.encode("unicode_escape")):
                self.assertEqual((cells.chars(text), cells.cells(text)), ([text], 2))
        self.assertEqual(cells.chars("a👍🏽b🇸🇪🇳🇴c"), ["a", "👍🏽", "b", "🇸🇪", "🇳🇴", "c"])
        self.assertEqual(cells.chars("a\u200db🇸"), ["a\u200d", "b", "🇸"])  # a joiner joins only pictographs
        self.assertEqual(cells.cells("🇸"), 1)

    def test_a_cut_falls_between_characters_and_fits_its_cells(self):
        self.assertEqual(cells.head_in("标签区分", 5), "标签")
        self.assertEqual(cells.head_in("a👍🏽b", 2), "a")
        self.assertEqual(cells.head_in("a👍🏽b", 3), "a👍🏽")
        self.assertEqual(cells.head_in("cafe\u0301 au lait", 4), "cafe\u0301")
        self.assertEqual(cells.head_in("标签", 4), "标签")


class WordsTests(unittest.TestCase):
    def test_the_blocks_words_stand_in_one_column_of_cells_after_a_wide_state(self):
        laid = words._laid("head", [("✗", "通过", "", "first", []), ("✓", "passed", "", "second", [])])
        rows = laid.split("\n")[1:]
        self.assertEqual([cells.cells(row.split("first")[0].split("second")[0]) for row in rows], [12, 12])

    def test_what_a_fault_got_is_cut_to_its_cells_between_characters(self):
        for value in ("标签" * 40, "👍🏽" * 40, "e\u0301" * 80):
            with self.subTest(value=value[:2]):
                said = words.unformed(claims.Unformed("title", "line", value))
                got = said.split(" · got ", 1)[1]
                self.assertTrue(got.endswith("…"))
                self.assertLessEqual(cells.cells(got[:-1]), words.GOT_CELLS)
                cut = got[1:-1]  # whole characters: no tone, accent or half of one left over
                self.assertEqual(cut, "".join(cells.chars(value)[: len(cells.chars(cut))]))


if __name__ == "__main__":
    unittest.main()
