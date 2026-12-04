"""Work done while a proposal waits in the picker: through the public hook and the band's command line, the look
names the waiting proposal and a later turn's file is a failure on the turn's line and as the band's alert."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import unittest

import launch
from scene import ROOT, Scene, plan, unmade

from frameloop import words

LAUNCHER = ROOT / "hooks" / "hand.sh"


def by_hand(scene: Scene, *argv, given: str = ""):
    """A command line call through the band's launcher, with its JSON answer read back."""
    done = launch.run(LAUNCHER, *argv, cwd=scene.project, capture_output=True, text=True, input=given)
    return done.returncode, json.loads(done.stdout)


class UnrulyWaitingTests(unittest.TestCase):
    def test_work_while_a_proposal_waits_is_a_failure_on_the_turns_line_and_the_bands_alert(self):
        """The waiting contract, end to end through the public command line: a look keeps the proposal waiting,
        a later turn's file is told as unapproved work after the turn's first line, and `line` reports the same
        alert with its file and proposal counts."""
        scene = Scene(self)
        scene.write("README.md")
        scene.commit()
        scene.hook("UserPromptSubmit", prompt="Just build it.")
        ident = scene.propose(plan())["id"]
        code, said = by_hand(
            scene, "look", "--session", scene.session, "--waiting", ident, given=json.dumps(scene.word)
        )
        self.assertEqual(code, 0, said)
        self.assertNotIn("waited in the picker", scene.ended())
        scene.hook("UserPromptSubmit", prompt="Now add one more.")
        scene.write("jot.py", "print('notes')\n")
        code, said = by_hand(
            scene, "look", "--session", scene.session, "--waiting", ident, given=json.dumps(scene.word)
        )
        self.assertEqual(code, 0, said)
        told = scene.ended()
        failed = words.unapproved_work(1, [ident])
        self.assertIn(failed, told.splitlines()[1:])
        self.assertEqual(unmade(told), [])
        code, line = by_hand(scene, "line", scene.session)
        self.assertEqual(code, 0, line)
        self.assertEqual(line["alert"], failed)
        self.assertEqual(line["unapproved"], {"said": failed, "files": 1, "proposals": [ident]})
        self.assertNotIn(failed, line["line"])


if __name__ == "__main__":
    unittest.main()
