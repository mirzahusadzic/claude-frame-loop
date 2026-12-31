"""What a plan's work added beyond what the person approved is told in the plan's report beside its tasks, for as long
as it holds, and left to the person. The reader goes by a rule and is no model (`test_added.by_rule`), so these tests
hold what is told of a finding, never how often a reviewer is right."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import unittest
from unittest import mock

from reviewed import answers, ends, states, told
from scene import SEEN, by_command, entry
from test_added import CLEAN, HALF, KEEPS, NEWLY, SAVING, STEP, TASK, R, T, by_rule, laid
from test_added_more import locked
from test_whole_task import made

from frameloop import added, machine, review, words

SAVED = f"«{NEWLY}» | search.js:2"
RUNS = entry("C1", "The second file loads.", by_command("Run it.", "true"), T)


def ended(test, text, *tasks):
    """A plan of one search ended with `text` as its code, and what the person reads of that; `tasks` are the reviewer's
    answers to the task in its own words, a yes where none is given."""
    scene = laid(test, [R], [(STEP, ["R1"])])
    if tasks:
        answers(scene, "yes", tasks=tasks)
    made(scene, (STEP, "search.js", text))
    return scene, ends(scene)[1]


def beyond(block):
    """The rows of a report that tell what the work added, each with the lines under its words."""
    lines, found = block.split("\n"), []
    for n, line in enumerate(lines):
        if line.startswith("  ◦ addition "):
            under = lines[n + 1] if "«" in line else ""
            found.append(" | ".join(filter(None, [line[len("  ◦ addition ") :].strip(), under.strip()])))
    return found


class ReportTests(unittest.TestCase):
    def test_a_done_search_one_that_saves_and_half_a_search_that_saves_get_three_reports(self):
        by_rule(self)
        scene, plain = ended(self, CLEAN)
        self.assertRegex(plain, r"^frame-loop · 1 of 1 task passed · \d+ s · ")
        self.assertEqual((beyond(plain), states(scene)[TASK]), (["none found"], "fulfilled"))
        scene, more = ended(self, SAVING)
        self.assertRegex(more, r"^frame-loop · 1 of 1 task passed · 1 addition · \d+ s · ")
        self.assertEqual((beyond(more), states(scene)[TASK]), ([SAVED], "fulfilled"))
        no = "The lines look in the title alone."
        scene, half = ended(self, HALF, told(("no", no)))
        self.assertRegex(half, r"^frame-loop · none of 1 task passed · 1 addition · \d+ s · ")
        self.assertIn(f"✗ failed    1  {TASK}\n                 «{no}»", half)
        self.assertTrue(beyond(half)[0].startswith(SAVED))
        self.assertEqual(states(scene)[TASK], "open")


class Case(unittest.TestCase):
    def setUp(self):
        by_rule(self)

    def ends(self, items, order, *work, files=()):
        """What the person reads as a plan of these items ends with this work, and what else its first step wrote."""
        scene = laid(self, items, order)
        scene.declare("", order[0][0])
        for path, text in files:
            scene.write(path, text)
        made(scene, *work)
        return ends(scene)[1]


class RowTests(Case):
    def test_half_a_search_reads_the_same_with_an_addition_and_without(self):
        read = []
        for text in (HALF, HALF.replace("  localStorage.setItem('queries', word);\n", "")):
            scene, half = ended(self, text, told(("no", "It looks in the title alone.")))
            task = half[half.index("  ✗ ") : half.index("  ◦ ")]
            read.append((task, half.split("\n")[-1], states(scene)[TASK]))
        self.assertEqual(read[0], read[1])
        self.assertEqual(read[0][1:], (words.BLOCK_GOES_ON, "open"))

    def test_an_agreed_extra_is_a_task_and_an_addition_a_row_of_its_own(self):
        items = [R, entry("X1", "The last filter is kept.", SEEN)]
        work = (STEP, "search.js", SAVING), ("The filter stays.", "filter.js", "export const kept = 1;\n")
        block = self.ends(items, [(STEP, ["R1"]), ("The filter stays.", ["X1"])], *work)
        self.assertIn("· 2 of 2 tasks passed · 1 addition ·", block)
        self.assertIn("✓ passed    2  Extra: The filter stays.", block)
        self.assertEqual(beyond(block), [SAVED])

    def test_beside_words_that_were_not_sent_an_addition_is_a_possible_one(self):
        items = [R, entry("C1", "Saving is shown by test -n here.", by_command("Run it.", "test -n here"), T)]
        block = self.ends(items, [(STEP, ["R1", "C1"])], (STEP, "search.js", SAVING))
        self.assertIn("· 1 of 1 task passed · 1 possible addition ·", block)
        self.assertEqual(beyond(block), [f"{SAVED} · not certain"])

    def test_a_step_that_commands_alone_check_is_named_and_the_rest_told(self):
        order, theirs = [(STEP, ["R1"]), (KEEPS, ["C1"])], (KEEPS, "keep.js", "x;\n")
        part = f"not reviewed · {KEEPS} · checked by commands alone"
        for text, said in ((CLEAN, "none found in what was reviewed"), (SAVING, SAVED)):
            block = self.ends([R, RUNS], order, (STEP, "search.js", text), theirs)
            self.assertEqual(beyond(block), [said, part])

    def test_a_plan_that_commands_alone_check_never_reads_none_found(self):
        block = self.ends([RUNS], [(STEP, ["C1"])], (STEP, "search.js", SAVING))
        self.assertEqual(beyond(block), [f"not reviewed · {STEP} · checked by commands alone"])
        self.assertIn("frame-loop · 1 of 1 task passed\n", block)

    def test_tests_and_documents_are_named_nowhere_and_a_file_held_back_once(self):
        files = (("a.key", "x"), ("test_a.py", "a = 1\n"), ("b.md", "One.\n"), ("yarn.lock", "x\n"), ("p.bin", "\0\1"))
        block = self.ends([R], [(STEP, ["R1"])], (STEP, "search.js", CLEAN), files=files)
        self.assertEqual([block.count(name) for name in ("a.key", "test_a.py", "b.md")], [1, 0, 0])
        self.assertEqual(beyond(block)[0], "none found in what was reviewed")
        self.assertIn("not reviewed · p.bin · no line to show", beyond(block))
        block = self.ends([R], [(STEP, ["R1"])], (STEP, "search.js", CLEAN), files=files[1:3])
        self.assertEqual(beyond(block), ["none found"])

    def test_with_no_answer_the_report_says_why_and_never_none_found(self):
        def fails(where, asked, *rest):
            return (1, {}) if "approved" in json.loads(asked["prompt"]) else asks(where, asked, *rest)

        def uncited(where, asked, *rest):
            answer = {"structured_output": {"lenses": {"added": [{"lines": [], "sentence": "It saves."}]}}, "usage": {}}
            return (0, answer) if "approved" in json.loads(asked["prompt"]) else asks(where, asked, *rest)

        asks = review._call
        for patch, why in (
            (mock.patch.object(review, "_call", fails), words.REVIEW_SILENT),
            (mock.patch.object(review, "_call", uncited), words.ADDED_UNNAMED),
            (mock.patch.object(added, "ask", side_effect=locked), "check still to come"),
        ):
            with patch:
                block = self.ends([R], [(STEP, ["R1"])], (STEP, "search.js", SAVING))
            self.assertEqual(beyond(block), [f"not reviewed · {why}"])
            self.assertIn("· 1 of 1 task passed · ", block)
            self.assertNotIn("1 addition", block)

    def test_with_the_check_off_or_scope_off_nothing_is_said_of_additions(self):
        for off in (True, False):
            scene = laid(self, [R], [(STEP, ["R1"])])
            if off:
                machine.set_switch(scene.where, False)
                scene.hook("UserPromptSubmit", prompt="Go on.")
            else:
                patch = mock.patch.object(added.lens, "ticked", return_value=("security",))
                patch.start()
                self.addCleanup(patch.stop)
            made(scene, (STEP, "search.js", SAVING))
            self.assertNotIn("addition", ends(scene)[1])


if __name__ == "__main__":
    unittest.main()
