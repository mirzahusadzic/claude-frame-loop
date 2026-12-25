"""What the agent is told of a file held back from a review, where the turn is not held open: its name, as the person's
block gives it, whichever lenses they ticked."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

from reviewed import KEEPS, answers, ends, session_told
from test_lens_told import SCOPE, ticked


def held_back(said):
    """The lines of what the session is told that name a file held back."""
    return [line for line in said.split("\n") if "held back" in line]


class HeldBackSessionTests(unittest.TestCase):
    def test_a_file_held_back_is_named_to_the_agent_and_once(self):
        scene = ticked(self, SCOPE)
        answers(scene, "yes")
        scene.declare("", KEEPS)
        scene.write("keep.py", "notes = []\n")
        scene.write(".env.py", "word = 1\n")
        scene.done(KEEPS)
        self.assertNotIn("decision", ends(scene)[0])  # it is told, and nothing is asked of the agent
        told = session_told(scene)
        self.assertIn(f"«{KEEPS}»: passed", told)
        self.assertEqual(held_back(told), ["frame-loop · review · held back · .env.py"])
        self.assertEqual(held_back(session_told(scene)), [])

    def test_with_no_file_held_back_none_is_told(self):
        scene = ticked(self, SCOPE)
        answers(scene, "yes")
        scene.declare("", KEEPS)
        scene.write("keep.py", "notes = []\n")
        scene.done(KEEPS)
        ends(scene)
        self.assertEqual(held_back(session_told(scene)), [])


if __name__ == "__main__":
    unittest.main()
