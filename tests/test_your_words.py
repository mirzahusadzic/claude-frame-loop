"""A task the person declared keeps their words: the form sends back one whose words the request does not hold, in any
case and spacing, and keeps one that says them."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

from scene import declared, entry, lay, on_item

from frameloop import claims, ledger, words

ASKED = "Keep my notes in the order they came."


def draft(said: str) -> dict:
    """A ledger answering ASKED, its one task declared in `said`, with the work that serves it."""
    items = [declared("UP1", said), entry("IM1", "The list shows notes as they came.", rests=[on_item("UP1")])]
    return lay(items, [("The list keeps the order notes came in.", ["IM1"])], asked=ASKED)


class YourWordsTests(unittest.TestCase):
    def test_a_task_in_other_words_than_the_request_comes_back_from_the_form(self):
        said = "Notes are listed in the order they came."
        found = ledger.draft_faults(draft(said))
        self.assertEqual(found, [words.unformed(claims.Unformed("ledger.items[0].words", "asked", said))])
        self.assertIn(words.EXPECTED["asked"], found[0])  # told as what the request holds

    def test_a_task_in_the_words_of_the_request_is_kept(self):
        for said in ("Keep my notes in the order they came.", "keep my  notes in the order they came"):
            with self.subTest(said=said):
                self.assertEqual(ledger.draft_faults(draft(said)), [])


if __name__ == "__main__":
    unittest.main()
