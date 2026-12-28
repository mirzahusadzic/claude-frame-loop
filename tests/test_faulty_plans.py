"""The plans the live walk `propose-faults` sends to be refused are each refused, and a long row alone is no fault: a
plan that became sound since would open the picker in that walk, where none is looked for."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import unittest
from pathlib import Path

from scene import Scene

PLANS = Path(__file__).resolve().parent / "live" / "plans"
ASKED = "Notes are listed in the order they came. Notes can be exported."  # what that walk asks for


class FaultyTests(unittest.TestCase):
    def sent(self, scene, plan):
        """What a plan is answered where the lists to sort its request on were given before."""
        return scene.propose({**plan, "asked": ASKED, "laid": "none yet"})

    def test_each_plan_of_the_walk_is_refused(self):
        scene = Scene(self)
        plans = json.loads((PLANS / "every-fault.json").read_text("utf-8").replace("{project}", str(scene.project)))
        self.assertEqual(plans.pop("no items")["items"], [])  # a title alone, which asks for the lists
        self.assertGreater(len(plans), 10)
        for name, plan in plans.items():
            with self.subTest(name):
                said = self.sent(scene, plan)
                self.assertIsNone(said["id"], said["said"])
                self.assertTrue(said["faults"])

    def test_a_plan_with_a_long_row_is_kept(self):
        plan = json.loads((PLANS / "long-rows.json").read_text("utf-8"))
        self.assertGreater(max(len(item["words"]) for item in plan["items"]), 300)
        said = self.sent(Scene(self), plan)
        self.assertEqual((said["id"], said["faults"]), ("1", []))


if __name__ == "__main__":
    unittest.main()
