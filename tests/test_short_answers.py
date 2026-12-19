"""Laying a plan out in one call: a whole answer is built at once with no title call first, a fault comes back with
the prompt the session was not shown, and that prompt states every rule the form holds an answer to. A short answer
is set out in full by the tool, and an id another plan holds is renamed."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import unittest

from scene import Scene, by_command, entry, lay
from test_plans import PA, command_plan

from frameloop import ledger, machine, words


class ShortAnswerTests(unittest.TestCase):
    def test_an_answer_in_form_is_kept_in_one_call(self):
        scene = Scene(self)
        draft = dict(command_plan("Count", PA, "A1", "The command passes."), laid=None)  # no title call came first
        kept = scene.propose(draft)
        self.assertIsNotNone(kept["id"], kept)
        self.assertEqual(kept["faults"], [])
        self.assertNotIn("rules", kept)  # nothing to learn from an answer kept

    def test_a_fault_comes_back_with_the_rules(self):
        scene = Scene(self)
        long = "The list keeps every note in the order it came, the oldest first, with the time it was added to it."
        draft = dict(lay([entry("A1", long, by_command("Run it.", "true"))], [(PA, ["A1"])]), laid=None)
        said = scene.propose(draft)
        self.assertIsNone(said["id"])
        self.assertTrue(said["faults"], said)
        self.assertEqual(said["rules"], words.lay_out(draft["asked"]) + "\n\n" + words.LAY_ANSWER)
        self.assertEqual(said["laid"], ledger.laid_of(draft["asked"]))
        again = scene.propose(dict(draft, laid=said["laid"]))  # the prompt now seen: the faults alone, once
        self.assertTrue(again["faults"])
        self.assertNotIn("rules", again)

    def test_the_rules_state_the_command_rule(self):
        rule = "- A command or a path rule is checked in one go, so its opening is false."
        self.assertIn(rule, words.LAY_ANSWER)
        scene = Scene(self)
        draft = command_plan("Count", PA, "A1", "The command passes.")
        draft["items"][0]["opening"] = True
        said = scene.propose(dict(draft, laid=None))
        self.assertTrue(any("opening" in fault for fault in said["faults"]), said)  # refused, and the rule beside it
        self.assertIn(rule, said["rules"])

    def test_a_short_answer_is_set_out_in_full(self):
        scene = Scene(self)
        seen = {"how": "seen", "words": "The list shows notes in the order they came."}
        run = {"how": "command", "words": "Run the order test.", "command": "true"}
        short = {
            "title": "Notes in order",
            "items": [
                {"id": "T1", "words": "Notes are listed in the order they came.", "check": seen},
                {
                    "id": "W1",
                    "words": "The order test passes.",
                    "kind": "work",
                    "check": run,
                    "rests": [{"kind": "item", "id": "T1"}],
                },
                {
                    "id": "F1",
                    "words": "The list is kept in one file.",
                    "kind": "found",
                    "rests": [{"kind": "external", "words": "the notes file"}],
                },
            ],
            "asked": "Keep the notes in the order they came, and check it all.",
        }
        said = scene.propose(short)
        self.assertEqual(said["faults"], [], said)
        kept = json.loads((scene.where / machine.PROPOSALS / f"{said['id']}.json").read_text("utf-8"))["ledger"]
        labels = [
            (item["layer"], item["role"], item["provenance"], item["status"], item["opening"]) for item in kept["items"]
        ]
        self.assertEqual(
            labels,
            [
                ("user_posture", "commitment", "declared", "established", False),
                ("implementation", "implementation", "proposed", "proposed", False),
                ("evidence", "evidence", "source_supported", "observed", False),
            ],
        )
        self.assertEqual(
            kept["order"], [{"words": "Notes in order.", "carries": ["T1", "W1"]}]
        )  # one step, the title's

    def test_ids_never_clash_with_another_plan(self):
        scene = Scene(self)
        first = scene.propose(command_plan("Count", PA, "A1", "The command passes."))
        self.assertEqual(scene.approving(first["id"], "--ticked", "0")[0], 0)
        task = {"id": "A1", "words": "Notes can be found by a word.", "check": None}
        work = {
            "id": "W1",
            "words": "The search test passes.",
            "kind": "work",
            "rests": [{"kind": "item", "id": "A1"}],
            "check": {"how": "command", "words": "Run the search test.", "command": "true"},
        }
        said = scene.propose(
            {
                "title": "Search",
                "items": [task, work],
                "order": [{"words": "A word finds its notes.", "carries": ["W1"]}],
                "asked": "Let me find notes by a word.",
            }
        )
        self.assertEqual(said["faults"], [], said)
        kept = json.loads((scene.where / machine.PROPOSALS / f"{said['id']}.json").read_text("utf-8"))["ledger"]
        self.assertEqual([item["id"] for item in kept["items"]], ["A1.2", "W1"])
        self.assertEqual(kept["items"][1]["rests"], [{"kind": "item", "id": "A1.2"}])  # the rest follows its id


if __name__ == "__main__":
    unittest.main()
