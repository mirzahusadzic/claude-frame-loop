"""What propose answers where it keeps nothing, and what it takes as said: a plan over a frame file already left out
is refused before the picker, as the writer would refuse its approval; a draft with no reason is one no mismatch
brought."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import unittest

from scene import Scene, lay
from test_plans import PA, PB, F, approve, command_plan

from frameloop import claims, words


def dangling(scene) -> str:
    """The frame file given a check that rests on an id its plan does not hold, as another writer left one: left out,
    and the fault it is left out with."""
    path = scene.project / claims.file_of("")
    frame = json.loads(path.read_text(encoding="utf-8"))
    hold = dict(frame["holds"][0], words="A check that rests on nothing here.")
    hold["ledger"] = dict(hold["ledger"], id="dangling", rests=[{"kind": "item", "id": "choice"}])
    frame["holds"].append(hold)
    path.write_text(json.dumps(frame, indent=1) + "\n", encoding="utf-8")
    return claims.load(scene.project).faults[""]


class ProposeAnswerTests(unittest.TestCase):
    def test_a_plan_over_a_left_out_frame_is_refused_at_propose(self):
        scene = Scene(self)
        approve(scene, command_plan("Count", PA, "A1", "The command passes."))
        fault = dangling(scene)
        self.assertIn("rests on choice, nothing here", fault)
        kept = scene.propose(command_plan("Export", PB, "B1", F))
        self.assertIsNone(kept["id"], kept)  # never put in the picker, where OK could only be refused
        self.assertEqual(kept["faults"], [words.ledger_left_out(fault)])
        self.assertEqual(
            kept["faults"][0],
            "frame-loop: propose · .frame/frame.json · «A check that rests on nothing here.»"
            " rests on choice, nothing here · left out",
        )

    def test_a_proposal_with_no_reason_is_read_as_no_mismatch(self):
        scene = Scene(self)
        draft = command_plan("Count", PA, "A1", "The command passes.")
        self.assertIsNone(draft.pop("reason"))
        kept = scene.propose(draft)
        self.assertIsNotNone(kept["id"], kept)  # kept as a new plan, never «missing keys reason»
        self.assertEqual(kept["faults"], [])

    def test_the_own_word_refusal_names_the_word(self):
        scene = Scene(self)
        said = "A check reads only the lines the worker committed for its piece in each window it was carried."
        kept = scene.propose(command_plan("Count", said[:80].rsplit(" ", 1)[0] + ".", "A1", "The command passes."))
        self.assertIsNone(kept["id"], kept)
        own = [each for each in kept["faults"] if "this ledger's own words" in each]
        self.assertEqual(len(own), 1, kept["faults"])
        self.assertIn("none of this ledger's own words, as «piece» · got", own[0])  # named whole, though the row is cut

    def test_a_title_call_alone_gets_the_prompt_with_no_why(self):
        scene = Scene(self)
        said = scene.propose(lay([], [], laid=False))
        self.assertIsNone(said["id"])
        self.assertEqual(said["said"], words.LAY_ANSWER)


if __name__ == "__main__":
    unittest.main()
