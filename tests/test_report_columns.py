"""The person's report at a turn's end keeps its columns: a mark, a state, a task's number, and then the words of every
line of it in one column, what a reviewer or a lens said on a line of its own under what it is about."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

from frameloop import cells, words
from frameloop.now import Spent

SPENT = Spent(seconds=47, calls=4, tokens=73_700)
SAID = "«It writes one file for them all.»"
ASTRA = "openrouter/made-up/astra at medium"
SHARES = [("The first step", 1, 3_700), ("The second step", 3, 70_000)]


def task(n, state="rests", under=(), extra=False):
    return n, extra, f"Task of number {n}.", state, None, list(under)


def lines(tasks, **more):
    """A report's lines, its head left out."""
    return words.pieces_block(SPENT, tasks, more.pop("holds", ()), read=True, **more).split("\n")[1:]


def found(*at, **more):
    return {"sentence": "It writes one file for them all.", "at": list(at), **more}


class ReportColumnsTests(unittest.TestCase):
    def test_the_words_of_every_line_start_in_one_column_whatever_the_number_and_the_state(self):
        under = [("gap", f"A row the review said no to.\n{SAID}"), ("unreviewed", "A step no review was made of.")]
        told = lines(
            [task(1), task(9), task(10, "failed", under), task(11, "open", [("undone", "A step.")], extra=True)],
            holds=[("The tests.", "held", None, (), False), ("Vendor stays.", "failed", "vendor", (), False)],
            looked=[("concurrency", found("a.py:1")), ("security", {}), ("failures", {"why": "no answer"})],
            back=[".env"],
            shares=SHARES,
            by=[ASTRA],
        )
        begins = ("Extra", "Task", "A row", "A step", "«It", "a.py", "nothing", "not reviewed · no", ".env", "checks")
        begins += ("Vendor", "The first", "The second", "openrouter")
        at = [next((cells.cells(line[: line.index(each)]) for each in begins if each in line), None) for line in told]
        self.assertEqual(len(set(at)), 1, "\n".join(told))
        self.assertEqual(len(told), 18)

    def test_the_numbers_stand_right_under_right_and_a_row_a_little_in_under_its_task(self):
        self.assertEqual(
            lines([task(9), task(10, "failed", [("gap", f"A row.\n{SAID}")])]),
            [
                "  ✓ passed   9  Task of number 9.",
                "  ✗ failed  10  Task of number 10.",
                "    ✗ failed    A row.",
                f"                {SAID}",
            ],
        )

    def test_the_open_tasks_of_the_bare_command_stand_in_the_same_columns(self):
        self.assertEqual(
            words.open_tasks(
                [(2, "A task.", "failed", None, False), (9, "Another."), (10, "A third.", "open", "no piece", True)]
            ),
            ["  ✗ failed   2  A task.", "  · open     9  Another.", "  · open    10  Extra: A third. · no piece"],
        )
        self.assertEqual(words.open_tasks([]), [])

    def test_what_each_step_took_and_who_reviewed_stand_in_the_columns_too(self):
        self.assertEqual(
            lines([task(1)], shares=SHARES, by=[f"{ASTRA} · in the place of another"]),
            [
                "  ✓ passed    1  Task of number 1.",
                "    review       The first step · 1 model call, 3.7k tokens",
                "                 The second step · 3 model calls, 70.0k tokens",
                f"    reviewer     {ASTRA} · in the place of another",
            ],
        )

    def test_a_finding_stands_in_lines_of_its_own_and_names_each_file_once(self):
        at = ["src/a.py:1", "src/a.py:4", "src/b.py:9", "src/b.py:10", "src/a.py:20", "src/a.py:30", "src/a.py:31"]
        by = {"model": "opus", "effort": "high"}
        self.assertEqual(
            lines([task(1)], looked=[("security", found(*at)), ("failures", found("d.md:1", design=True, by=by))]),
            [
                "  ✓ passed    1  Task of number 1.",
                f"  ◦ security     {SAID}",
                "                 src/a.py:1, 4, 20, src/b.py:9, 10 and 2 more",
                "  ◦ failures     design finding",
                f"                 {SAID}",
                "                 d.md:1 · opus at high",
            ],
        )

    def test_with_no_task_to_list_no_room_is_kept_for_a_number(self):
        held = [("The tests.", "held", None, (), False)]
        self.assertEqual(lines([], holds=held, by=[ASTRA]), ["  ✓ held      checks 1 of 1", f"    reviewer  {ASTRA}"])

    def test_the_session_is_told_a_finding_in_one_line_with_each_file_once(self):
        told = words.lens_told([("security", found("a.py:1", "a.py:2"))])
        self.assertEqual(told, [f"frame-loop · security · {SAID} · a.py:1, 2"])


if __name__ == "__main__":
    unittest.main()
