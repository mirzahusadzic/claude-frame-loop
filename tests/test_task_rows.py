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

    def test_a_task_is_still_held_to_a_row_a_person_reads(self):
        long = "Notes are listed in the order they came, " + "and each keeps its place " * 4 + "on every screen."
        items = [declared("UP1", long), entry("IM1", "The list shows notes as they came.", rests=[on_item("UP1")])]
        found = ledger.draft_faults(lay(items, [("The list keeps the order notes came in.", ["IM1"])], asked=ASKED))
        self.assertTrue(any("ledger.items[0].words" in fault for fault in found), found)  # past a row's length

    def test_the_prompt_asks_for_tasks_as_plain_rows(self):
        self.assertIn("Write each thing they asked for as a task in words of your own", words.LAY_ANSWER)
        self.assertNotIn("Their own words stay as they said them", words.LAY_ANSWER)


if __name__ == "__main__":
    unittest.main()
