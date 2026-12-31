"""A task done in documents alone is counted in the report a turn's end gives, and listed there as not reviewed: never
passed, never left out as if there were no such task. A plan of two tasks counts two."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import unittest

from scene import Scene, by_command, declared, entry, lay, on_item
from test_documents import STEP as PAGE_STEP
from test_documents import TASK as PAGES
from test_documents import done_with, planned
from test_judged import handle_for, plan_of

from frameloop import hooks, machine, now, words

SORTED = "The list sorts its notes."
SORTING = "The list keeps its notes sorted"
SPENT = now.Spent(0, 0, 0)


def both(test, on=True):
    """A plan of two tasks, one a step of code serves and one a step of a page does, approved, the check `on` and the
    stand-in reviewer saying yes to every row. The scene, and the handle of each step."""
    scene = Scene(test)
    scene.write("list.py", "notes = []\n")
    items = [
        declared("UP1", SORTED),
        declared("UP2", PAGES),
        entry("R1", "The list sorts each note as it comes.", rests=[on_item("UP1")]),
        entry("R2", "The guide names the order of the list.", rests=[on_item("UP2")]),
        entry("C2", "The guide's check passes.", by_command("Run it.", "true"), [on_item("UP2")]),
    ]
    ident = scene.propose(lay(items, [(SORTING, ["R1"]), (PAGE_STEP, ["R2", "C2"])]))["id"]
    code, said = scene.approving(ident, "--ticked", "0,1,2,3")
    test.assertEqual(code, 0, said)
    machine.set_switch(scene.where, on)
    scene.hook("UserPromptSubmit", prompt="On.")
    scene.fakes()
    return scene, handle_for(scene, SORTING), handle_for(scene, PAGE_STEP)


def head(tasks):
    """The report's first line for tasks that stand as `tasks` names, each a state of the block, after its name."""
    rows = [(n, False, f"Task {n}.", state, None, []) for n, state in enumerate(tasks, 1)]
    return words.pieces_block(SPENT, rows).split("\n")[0].partition(" · ")[2]


def listed(person):
    """The report's lines, each with its runs of spaces as one."""
    return [" ".join(line.split()) for line in person.splitlines()]


class ReportTests(unittest.TestCase):
    def test_a_task_of_pages_is_listed_as_not_reviewed(self):
        scene, handle = planned(self, "true")
        person = done_with(scene, handle, {"guide.md": "Notes are sorted by the day they were added.\n"})
        lines = listed(person)
        self.assertEqual(lines[0], "frame-loop · 1 of 1 task of documents alone")
        self.assertIn(f"– documents, not reviewed 1 {PAGES}", lines)
        self.assertNotIn(words.FULFILLED, person)  # its command held, and that is no pass of the pages
        self.assertEqual(scene.calls(), [])  # and no model was asked to say so
        self.assertEqual(hooks.finished(hooks.see(scene.project)), {plan_of(scene, PAGE_STEP)})

    def test_it_is_counted_beside_a_task_that_passed(self):
        """Which waits for the step of pages, though that one is read by no review: it may change code too."""
        scene, code, page = both(self)
        # a step of code that changes a page too passes on its code, and is no task of pages
        person = done_with(scene, code, {"list.py": "notes = sorted(notes)\n", "notes.md": "Sorted by day.\n"})
        self.assertIn(f"· open 1 {SORTED} · {words.BLOCK_TO_RUN}", listed(person))
        self.assertNotIn("documents", person)
        lines = listed(done_with(scene, page, {"guide.md": "Notes are sorted by the day they were added.\n"}))
        self.assertTrue(lines[0].startswith("frame-loop · 1 of 2 tasks passed · 1 of documents alone · "), lines[0])
        self.assertIn(f"– documents, not reviewed 2 {PAGES}", lines)
        self.assertIn(f"✓ passed 1 {SORTED}", lines)  # by the one call of this turn's end, which read no page
        (call,) = [json.loads(call["stdin"]) for call in scene.calls()[1:]]
        self.assertEqual(([each["item"] for each in call["items"]], "guide.md" in call["patch"]), ([SORTED], False))

    def test_with_the_check_off_it_is_told_the_same(self):
        scene, _, page = both(self, on=False)
        lines = listed(done_with(scene, page, {"guide.md": "Notes are sorted by the day they were added.\n"}))
        self.assertEqual(lines[0], "frame-loop · 1 of 2 tasks open · 1 of documents alone · check off")
        self.assertIn(f"– documents, not reviewed 2 {PAGES}", lines)  # not skipped, as no switch reads a page
        counts = machine.live(scene.where, scene.session)["tension"]
        self.assertEqual((counts["open"], counts["skipped"]), (1, 0))  # nor open, for /frame-loop
        self.assertEqual(scene.calls(), [])


class HeadTests(unittest.TestCase):
    def test_each_state_beside_it_keeps_its_own_count(self):
        for tasks, said in (
            (["documents", "documents"], "2 of 2 tasks of documents alone"),
            (["rests", "documents"], "1 of 2 tasks passed · 1 of documents alone"),
            (["open", "documents"], "1 of 2 tasks open · 1 of documents alone"),
            (["failed", "documents"], "none of 2 tasks passed · 1 of documents alone"),
            (["unreviewed", "documents"], "none of 2 tasks passed · 1 not reviewed · 1 of documents alone"),
            (["skipped", "documents"], "none of 2 tasks passed · 1 skipped · 1 of documents alone"),
            (
                ["rests", "rest", "documents"],
                "3 of 3 tasks settled · 1 passed · 1 closed by you · 1 of documents alone",
            ),
            (["rest", "documents"], "2 of 2 tasks settled · 1 closed by you · 1 of documents alone"),
        ):
            with self.subTest(tasks=tasks):
                self.assertEqual(head(tasks), said)

    def test_a_plan_with_no_such_task_reads_as_before(self):
        for tasks, said in (
            (["rests", "open"], "1 of 2 tasks passed"),
            (["rests", "rest"], "2 of 2 tasks settled · 1 passed · 1 closed by you"),
            (["unreviewed", "unreviewed"], "2 of 2 tasks not reviewed"),
        ):
            with self.subTest(tasks=tasks):
                self.assertEqual(head(tasks), said)


if __name__ == "__main__":
    unittest.main()
