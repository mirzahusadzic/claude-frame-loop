"""The report the page on checking shows is the one the tool draws, line for line, and the page tells where each thing
of it stands."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

from test_pages import DOCS

from frameloop import words
from frameloop.now import Spent

PAGE = (DOCS / "checking.md").read_text("utf-8")
SHARES = [("The list keeps the order notes came in.", 1, 6_100), ("Notes leave as files.", 1, 6_200)]
ROWS = [("gap", "The export writes one file per note.\n«The changed lines write every note into one file.»")]
TASKS = [
    (1, False, "Notes are listed in the order they came.", "open", words.BLOCK_TO_RUN, []),
    (2, False, "Notes can be exported.", "failed", None, ROWS),
    (3, False, "Notes can be searched.", "open", None, [("undone", "A search finds a note by its words.")]),
]
FOUND = {"sentence": "Two exports at once write over each other's file.", "at": ["notes.py:37", "notes.py:41"]}


def shown():
    """The page's own words on the block, its sample first."""
    return PAGE.partition("#### Your block\n")[2].partition("#### When a check cannot run")[0]


class ReportPageTests(unittest.TestCase):
    def test_the_report_on_the_page_is_the_one_the_tool_draws(self):
        drawn = words.pieces_block(
            Spent(seconds=100, calls=2, tokens=12_300),
            TASKS,
            [("The tests pass.", "held", None, (), False)],
            read=True,
            held_open=True,
            looked=[("concurrency", FOUND), ("security", {})],
            shares=SHARES,
            by=["Opus 5.6 at medium"],
        )
        self.assertEqual(shown().partition("```text\n")[2].partition("```")[0], f"{drawn}\n")

    def test_the_page_says_where_each_thing_stands_and_how_a_long_line_goes_on(self):
        said = " ".join(shown().split())
        for each in (
            "The reviewer's sentence stands on a line of its own",  # under its row
            "the file and its lines under it",  # of a finding
            f"under «{words.WHO['review']}»",  # what each piece took
            "goes on under its own words",  # a long line
        ):
            with self.subTest(each):
                self.assertIn(each, said)


if __name__ == "__main__":
    unittest.main()
