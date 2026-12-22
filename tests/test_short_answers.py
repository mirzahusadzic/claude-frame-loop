"""Laying a plan out in one call: a whole answer is built at once with no title call first, a fault comes back with
the prompt the session was not shown, and that prompt states every rule the form holds an answer to. A short answer
is set out in full by the tool, and an id another plan holds is renamed."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import importlib.util
import json
import re
import unittest
from pathlib import Path

from scene import ROOT, Scene, by_command, declared, entry, lay, on_item
from test_plans import PA, approve, command_plan

from frameloop import claims, ledger, machine, words

_SPEC = importlib.util.spec_from_file_location("told", ROOT / "scripts" / "told.py")  # by its path: no package
told = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(told)


def described(field: str, after: str = "") -> str:
    """The description the propose tool's schema gives a field, its pieces joined, as the session reads it; with
    `after`, the field of that name first found past those words."""
    block = told.block((ROOT / "hooks" / "band" / "labels.ts").read_text("utf-8"), "SCHEMA")
    block = block[block.index(after) :] if after else block
    return told.joined(re.search(rf"(?:\n\s*|{{ ){field}: {{[^{{}}]*?description:\s*({told.JOINED})", block).group(1))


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
        self.assertEqual(said["faults"], [])  # the rule kept for it, and told
        self.assertIn(words.mended(draft["items"][0]["words"], "one-go"), said["said"].split("\n"))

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

    def test_a_plan_sent_again_after_a_no_is_kept(self):
        scene = Scene(self)
        kept = scene.propose(command_plan("Count", PA, "A1", "The command passes."), current=True)
        self.assertIsNotNone(kept["id"], kept)
        # the person said no to a row in the picker and approved nothing: the plan comes back with a reason about it
        again = command_plan("Count", PA, "A1", "The count command passes.")
        again["reason"] = {"words": "No to these rows: «The command passes.»", "about": "The command passes."}
        said = scene.propose(again, current=True)
        self.assertIsNotNone(said["id"], said)  # kept on its first send
        self.assertIsNone(json.loads(Path(said["path"]).read_text("utf-8"))["reason"])  # read as a fresh plan
        typo = dict(again, reason={"words": "A row.", "about": "Words no plan offered."})
        self.assertIsNone(scene.propose(typo, current=True)["id"])  # about nothing offered: refused as before

    def test_a_task_resting_on_proposed_work_is_kept(self):
        scene = Scene(self)
        task = "Notes keep the order they came in."
        items = [
            declared("T1", task, rests=[on_item("W1")]),  # the task rests on the work that serves it
            entry("W1", "The order test passes.", by_command("Run it.", "true"), rests=[on_item("T1")]),
        ]
        said = scene.propose(lay(items, [(PA, ["W1"])]), current=True)
        self.assertIsNotNone(said["id"], said)  # kept on its first send
        self.assertIn(words.mended(task, "served", id="W1"), said["said"])  # and the session told what was mended
        held = json.loads(Path(said["path"]).read_text("utf-8"))
        self.assertEqual(next(i for i in held["ledger"]["items"] if i["id"] == "T1")["rests"], [])

    def test_a_row_that_may_say_several_things_is_kept_at_once(self):
        scene = Scene(self)
        row = "The list sorts, filters and pages the notes."
        said = scene.propose(command_plan("Count", PA, "A1", row), current=True)
        self.assertIsNotNone(said["id"], said)  # no second send asked for

    def test_a_task_one_command_shows_is_kept_at_once(self):
        scene = Scene(self)
        task = "One second is named in the singular."
        items = [
            declared("T1", task),
            entry("C1", "A count of one is named 1 second.", by_command("Run it.", "true"), [on_item("T1")]),
        ]
        said = scene.propose(lay(items, [("The clock names one second.", ["C1"])]), current=True)
        self.assertIsNotNone(said["id"], said)  # kept as written, its task read in its own words
        self.assertEqual(said["faults"], [])

    def test_the_tool_tells_each_row_rule_up_front(self):
        said = described("words")  # an item's words, as the picker shows them
        self.assertIn(f"at most {ledger.ROW_CHARS} characters", said)
        self.assertIn("one plain sentence", said)
        self.assertIn("never a path, a flag or an id", said)
        for word in ("layer", "role", "provenance", "ledger", "item", "piece", "part", "claim", "account"):
            self.assertIn(word, said)
        self.assertIn("standing whole in their request", said)  # the words spared
        self.assertEqual(described("words", after="order: {"), "held to the same rules as the words of an item")
        question = described("words", after="how: {")  # a check's words, a question to the person among them
        self.assertIn(f"at most {ledger.ROW_CHARS} characters, ending on its one question mark", question)
        served = "Work rests on the declared task it serves, and a declared task on nothing proposed"
        self.assertIn(served, described("rests"))

    def test_the_tool_asks_for_fast_checks(self):
        for said in (words.LAY_ANSWER, described("command")):
            with self.subTest(said=said[:40]):
                self.assertIn("5 seconds", said)
                self.assertIn("within 10", said)
                self.assertIn("apart, after approval", said)

    def test_a_third_plan_asks_to_close_an_open_one(self):
        scene = Scene(self)
        approve(scene, command_plan("Count", PA, "A1", "The count passes."))
        approve(scene, command_plan("Tags", "Every note keeps its tags.", "B1", "The tags pass."))
        first, second = list(dict.fromkeys(claims.plan_of(row) for row in scene.framed("")["claims"]))
        said = scene.propose(
            command_plan("Search", "The list can be searched.", "C1", "The search passes."), current=True
        )
        self.assertIsNotNone(said["id"], said)  # kept, never refused for a full frame
        offered = json.loads(Path(said["path"]).read_text("utf-8"))["closes"]
        self.assertEqual(
            offered, [{"plan": first, "words": PA}, {"plan": second, "words": "Every note keeps its tags."}]
        )
        code, refused = scene.approving(said["id"], "--ticked", "0")  # no close said yes to: no room, nothing written
        self.assertEqual((code, refused["said"]), (1, words.frame_full(2)))
        code, answer = scene.approving(said["id"], "--ticked", "0", "--closes", first)
        self.assertEqual(code, 0, answer)
        plans = set(claims.plan_of(row) for row in scene.framed("")["claims"])
        self.assertNotIn(first, plans)  # closed as it stood, and retired beside the frame
        self.assertIn(second, plans)
        self.assertEqual(len(plans), 2)
        retired = list((scene.project / claims.FRAME / claims.RETIRED).glob("*.json"))
        self.assertTrue(any(json.loads(path.read_text("utf-8"))["plan"] == first for path in retired))


if __name__ == "__main__":
    unittest.main()
