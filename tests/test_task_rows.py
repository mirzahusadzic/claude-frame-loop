"""A task is a plain row the agent writes for what the person asked, and their yes in the picker approves it: a task
worded apart from the request is kept, and the prompt asks for each task so."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

from scene import Scene, declared, entry, lay, on_item

from frameloop import ledger, words

ASKED = "pls keep my notes in order, they jump around"  # a request as a person types it
TASK = "Notes are listed in the order they came."  # the task as the agent words it


def draft() -> dict:
    items = [declared("UP1", TASK), entry("IM1", "The list shows notes as they came.", rests=[on_item("UP1")])]
    return lay(items, [("The list keeps the order notes came in.", ["IM1"])], asked=ASKED)


class TaskRowTests(unittest.TestCase):
    def test_a_task_in_words_of_its_own_is_kept(self):
        self.assertEqual(ledger.draft_faults(draft()), [])  # no longer sent back for words the request lacks
        kept = Scene(self).propose(draft())
        self.assertIsNotNone(kept["id"], kept)
        self.assertNotIn(words.EXPECTED["asked"], " ".join(kept["faults"]))

    def test_a_task_goes_back_for_no_length_and_only_where_it_breaks_its_line(self):
        long = "Notes are listed in the order they came, " + "and each keeps its place " * 4 + "on every screen."
        for said, holds in ((long, True), (long.replace(", ", ",\n"), False)):
            items = [declared("UP1", said), entry("IM1", "The list shows notes as they came.", rests=[on_item("UP1")])]
            draft = lay(items, [("The list keeps the order notes came in.", ["IM1"])], asked=ASKED)
            with self.subTest(said=said):
                found = ledger.draft_faults(draft)
                self.assertEqual(not any("ledger.items[0].words" in fault for fault in found), holds, found)


if __name__ == "__main__":
    unittest.main()
