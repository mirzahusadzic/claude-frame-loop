"""A task the person declared may still say their words: the form keeps one in the request's words, in any case and
spacing, as it keeps one the agent words itself."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

from scene import declared, entry, lay, on_item

from frameloop import ledger

ASKED = "Keep my notes in the order they came."


def draft(said: str) -> dict:
    """A ledger answering ASKED, its one task declared in `said`, with the work that serves it."""
    items = [declared("UP1", said), entry("IM1", "The list shows notes as they came.", rests=[on_item("UP1")])]
    return lay(items, [("The list keeps the order notes came in.", ["IM1"])], asked=ASKED)


class YourWordsTests(unittest.TestCase):
    def test_a_task_in_the_words_of_the_request_is_kept(self):
        for said in ("Keep my notes in the order they came.", "keep my  notes in the order they came"):
            with self.subTest(said=said):
                self.assertEqual(ledger.draft_faults(draft(said)), [])


if __name__ == "__main__":
    unittest.main()
