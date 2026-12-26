"""What was found stays in a plan laid out again in part while work the plan keeps rests on it. Taken out with the task
laid out again, it left that work resting on nothing, and the whole plan was refused for a row it never named."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

from scene import Scene, declared, entry, lay, on_item
from test_amend import approved

from frameloop import claims

LIST, COUNT = "The list shows every note.", "The page counts the notes."
SHOWS, COUNTS = "The list is drawn from the notes.", "The count is drawn on the page."
PLACED, SCREEN, DRAWN = "The count's place was chosen.", "The page has one column.", "The list is long."


def seen_there(ident, said, rests=()):
    return entry(ident, said, None, rests, "evidence", "source_supported", "observed", "evidence")


class FoundStaysTests(unittest.TestCase):
    def test_it_stays_while_kept_work_rests_on_it(self):
        scene = Scene(self)
        scene.write("README.md", "A list of notes.\n")
        items = [
            declared("T1", LIST),
            declared("T2", COUNT),
            entry("A1", SHOWS, rests=[on_item("T1"), on_item("F3")]),
            entry("B1", COUNTS, rests=[on_item("T2"), on_item("F1")]),
            seen_there("F1", PLACED, [on_item("F2")]),
            seen_there("F2", SCREEN),
            seen_there("F3", DRAWN),
        ]
        order = [("The list is built", ["A1"]), ("The count is built", ["B1"])]
        self.assertEqual(approved(scene, scene.propose(lay(items, order))["id"])[0], 0)
        items = [declared("T1", LIST), entry("A1", "The list is drawn anew.", rests=[on_item("T1")])]
        reason = {"words": "The list was too long.", "about": LIST}
        given = scene.propose(lay(items, [("The list is built", ["A1"])], reason=reason))
        self.assertEqual(given["faults"], [])
        self.assertEqual(approved(scene, given["id"])[0], 0)
        found = [each["words"] for each in claims.load(scene.project).frames[""][claims.FOUND]]
        self.assertEqual(found, [PLACED, SCREEN])  # what kept work rests on, at any depth, and no other


if __name__ == "__main__":
    unittest.main()
