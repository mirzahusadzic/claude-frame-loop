"""A check mended after its step was done: the next turn's end runs it while the step's work is as it was done, with no
done declared again, and judges the step as at that done."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

from test_judged import SAID, TASK, P, done_turn, relaid, tasked

from frameloop import claims, hooks

SECOND = "Every note keeps its tags."
REASON = {"words": "The command looked for a file that is never made.", "about": TASK}


def standing(scene, said):
    seen = hooks.see(scene.project)
    row = next(each for each in seen.tree.frames[""]["claims"] if each["words"] == said)
    return seen.shown[("", claims.row_id("", row))].tension


class MendedTests(unittest.TestCase):
    def test_a_mended_check_runs_at_the_next_turns_end_with_no_done_declared_again(self):
        scene, handle = tasked(self, passes=False, second=SECOND)  # its command fails: the file is never made
        scene.fakes(claude={"result": SAID}, gadfly={"readers": {"reading-": "rests"}})
        done_turn(scene, handle)
        self.assertNotEqual(standing(scene, P), "fulfilled")
        kept = scene.propose(relaid(scene, SECOND, REASON, check="true"))  # the command mended, nothing else
        self.assertIsNotNone(kept["id"], kept)
        code, shown = scene.by_hand("show", kept["id"])
        ticked = ",".join(str(n) for n in range(len(shown["proposal"]["items"])))
        self.assertEqual(scene.approving(kept["id"], "--ticked", ticked)[0], 0)
        scene.hook("UserPromptSubmit", prompt="Go on.")
        scene.hook("Stop", stop_hook_active=False)  # a turn's end with no done declared
        self.assertEqual(standing(scene, P), "fulfilled")
        self.assertNotEqual(standing(scene, TASK), "open")

    def test_a_held_check_of_a_step_done_before_is_not_run_again(self):
        scene, handle = tasked(self, second=SECOND)
        scene.fakes(claude={"result": SAID}, gadfly={"readers": {"reading-": "rests"}})
        done_turn(scene, handle)
        before = len(scene.calls())
        scene.hook("UserPromptSubmit", prompt="Go on.")
        scene.hook("Stop", stop_hook_active=False)
        self.assertEqual(scene.calls()[before:], [])  # nothing run, nothing read


if __name__ == "__main__":
    unittest.main()
