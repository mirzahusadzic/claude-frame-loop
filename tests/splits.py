"""A step too large to review, split into two smaller ones: a desk that makes them so, and counts line by line what the
smaller steps' reviews were given of what the large one changed, by step, file and sign."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import re
import unittest
from collections import Counter
from unittest import mock

from reviewed import KEEPS, LISTED, ONE, SORTED, ends, planned, states
from test_footprint import handle_for
from test_passage import begun, edit, mark, over, prompted
from test_unreviewed import approved, offered, split_plan, table

from frameloop import review

LIMIT = 5000  # what a review reads here of a step's change, so that a hundred lines are too many
LINES = 90  # of each half of the large step
HALVES = {"north.py": table("north", LINES), "south.py": table("south", LINES)}


def counted(text: str) -> Counter:
    """Each line of a text that is not blank, by how often it stands there."""
    return Counter(line for line in text.split("\n") if line.strip())


class Split(unittest.TestCase):
    """The step KEEPS writes the files `made` over those `before`, or takes some away, does what comes `then`, is too
    large, and is split into NORTH and SOUTH."""

    maxDiff = None

    def split(self, made, before=None, plan=split_plan, gone=(), then=lambda: None):
        small = mock.patch.object(review, "LIMIT_BYTES", LIMIT)
        small.start()
        self.addCleanup(small.stop)
        self.scene = planned(self, [(KEEPS, {SORTED: "T1", LISTED: "T1"})], (ONE,), files=before)
        self.before = {
            **dict.fromkeys(made, Counter()),
            **{name: counted(text) for name, text in (before or {}).items()},
        }
        self.given: dict = {}
        self.step(KEEPS, *gone, **made)
        then()
        self.assertIn("KB of code, limit", ends(self.scene)[1])
        prompted(self.scene)
        approved(self.scene, *offered(self.scene, plan()))
        self.sent = len(self.scene.calls())

    def away(self, *names):
        """Files taken away in a call of their own, no step named yet."""
        begun(self.scene, "aside")
        for name in names:
            (self.scene.project / name).unlink()
        over(self.scene, "aside")

    def edited(self, name, text):
        """A file written over in a call of its own, no step named yet."""
        begun(self.scene, "aside")
        self.scene.write(name, text)
        over(self.scene, "aside")

    def step(self, said, *gone, **made):
        """A step's files taken away and written, under its carry, and the step declared done."""
        handle = handle_for(self.scene, said)
        mark(self.scene, f"carries {handle}")
        if gone:
            self.away(*gone)
        for name, texts in made.items():
            for text in [texts] if isinstance(texts, str) else texts:
                edit(self.scene, name, text)
        mark(self.scene, f"done {handle}")

    def by_hand(self, name, text, added=""):
        """The person's own change between two turns, `added` the lines they put in."""
        self.scene.hook("Stop", stop_hook_active=False)
        self.scene.write(name, text)
        self.before[name] = self.before.get(name, Counter()) + counted(added)
        prompted(self.scene)

    def ended(self) -> str:
        """The turn's end as the person reads it; each review of it is kept, a step's newest alone."""
        said = ends(self.scene)[1]
        for call in self.scene.calls()[self.sent :]:
            sent = json.loads(call["stdin"])
            path, signs = "", {}
            for line in sent["patch"].split("\n"):
                path = line.split(" b/", 1)[1] if line.startswith("diff --git") else path
                changed = re.match(r"\[\d+\] ([+-])(.*)", line)
                if changed and changed[2].strip():
                    signs.setdefault((path, changed[1]), Counter())[changed[2]] += 1
            self.given[str(sent["items"])] = signs
        self.sent = len(self.scene.calls())
        return said

    def of(self, row) -> dict:
        """What the review of the step with a row was given, by file and sign."""
        return next(signs for items, signs in self.given.items() if row in items)

    def again(self):
        """The next message, once a turn's end held the task open."""
        prompted(self.scene)

    def unread(self) -> dict:
        """By file, how many lines the work has more and how many less than before the large step and by hand, that no
        step's newest review was given."""
        found = {}
        for name in {*self.before, *(path for signs in self.given.values() for path, _ in signs), *HALVES}:
            file = self.scene.project / name
            now, was = counted(file.read_text("utf-8") if file.exists() else ""), self.before.get(name, Counter())
            put, took = (
                sum((signs.get((name, by), Counter()) for signs in self.given.values()), Counter()) for by in "+-"
            )
            left = sum((now - was - put).values()), sum((was - now - took).values())
            found.update({name: left} if any(left) else {})
        return found

    def assertHeld(self, said, unread):
        self.assertEqual(self.unread(), unread)
        self.assertEqual(states(self.scene)[ONE], "open", said)
        self.assertIn("of a split step, read by no review", said)

    def assertRead(self, said):
        self.assertEqual(self.unread(), {})
        self.assertEqual(states(self.scene)[ONE], "fulfilled", said)
        self.assertNotIn("of a split step", said)
