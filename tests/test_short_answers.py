"""What a plan may leave out, and what is taken as it comes. A short answer is set out in full by the tool, but for its
labels, an id another plan holds is renamed, and the tool's fields state each rule the form holds a row to."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import importlib.util
import json
import re
import unittest
from pathlib import Path

from scene import ROOT, Scene, by_command, declared, entry, lay, on_item
from test_plans import PA, command_plan

from frameloop import ledger, machine, words

_SPEC = importlib.util.spec_from_file_location("told", ROOT / "scripts" / "told.py")  # by its path: no package
told = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(told)


def described(field: str, after: str = "") -> str:
    """The description the propose tool's schema gives a field, its pieces joined, as the session reads it; with
    `after`, the field of that name first found past those words."""
    block = told.block((ROOT / "hooks" / "band" / "labels.ts").read_text("utf-8"), "SCHEMA")
    block = block[block.index(after) :] if after else block
    return told.joined(re.search(rf"(?:\n\s*|{{ ){field}: {{[^{{}}]*?description:\s*({told.JOINED})", block).group(1))


def sorted_as(*labels) -> dict:
    """The four labels of a row, as the agent gives them."""
    return dict(zip(ledger.LISTS, labels))


THEIRS = sorted_as("user_posture", "commitment", "declared", "established")
WORK = sorted_as("implementation", "implementation", "proposed", "proposed")
FOUND = sorted_as("evidence", "evidence", "source_supported", "observed")


class ShortAnswerTests(unittest.TestCase):
    def test_a_command_sent_as_needing_opening_is_kept_and_told(self):
        scene = Scene(self)
        draft = command_plan("Count", PA, "A1", "The command passes.")
        draft["items"][0]["opening"] = True
        said = scene.propose(draft)
        self.assertEqual(said["faults"], [])
        self.assertIn(words.mended(draft["items"][0]["words"], "one-go"), said["said"].split("\n"))

    def test_a_short_answer_is_set_out_in_full(self):
        scene = Scene(self)
        seen = {"how": "seen", "words": "The list shows notes in the order they came."}
        run = {"how": "command", "words": "Run the order test.", "command": "true"}
        asked = "Keep the notes in the order they came, and check it all."
        short = {
            "title": "Notes in order",
            "items": [
                {"id": "T1", "words": "Notes are listed in the order they came.", **THEIRS, "check": seen},
                {
                    "id": "W1",
                    "words": "The order test passes.",
                    **WORK,
                    "check": run,
                    "rests": [{"kind": "item", "id": "T1"}],
                },
                {
                    "id": "F1",
                    "words": "The list is kept in one file.",
                    **FOUND,
                    "rests": [{"kind": "external", "words": "the notes file"}],
                },
            ],
            "asked": asked,
            "laid": ledger.laid_of(asked),
        }
        said = scene.propose(short)
        self.assertEqual(said["faults"], [], said)
        kept = json.loads((scene.where / machine.PROPOSALS / f"{said['id']}.json").read_text("utf-8"))["ledger"]
        filled = [(item["rests"], item["check"] and item["check"]["how"], item["opening"]) for item in kept["items"]]
        self.assertEqual(
            filled,
            [
                ([], "seen", False),
                ([{"kind": "item", "id": "T1"}], "command", False),
                ([{"kind": "external", "words": "the notes file"}], None, False),
            ],
        )
        self.assertEqual(
            kept["order"], [{"words": "Notes in order.", "carries": ["T1", "W1"]}]
        )  # one step, the title's

    def test_ids_never_clash_with_another_plan(self):
        scene = Scene(self)
        first = scene.propose(command_plan("Count", PA, "A1", "The command passes."))
        self.assertEqual(scene.approving(first["id"], "--ticked", "0")[0], 0)
        task = {"id": "A1", "words": "Notes can be found by a word.", **THEIRS, "check": None}
        work = {
            "id": "W1",
            "words": "The search test passes.",
            **WORK,
            "rests": [{"kind": "item", "id": "A1"}],
            "check": {"how": "command", "words": "Run the search test.", "command": "true"},
        }
        said = scene.propose(
            {
                "title": "Search",
                "items": [task, work],
                "order": [{"words": "A word finds its notes.", "carries": ["W1"]}],
                "asked": "Let me find notes by a word.",
                "laid": ledger.laid_of("Let me find notes by a word."),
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
        self.assertIn("best about 80 characters", said)  # asked for, and no longer one is sent back
        self.assertNotIn("at most", said)
        self.assertIn("one plain sentence", said)
        self.assertIn("never a path, a flag or an id", said)
        self.assertIn('never about "the person"', said)
        self.assertIn("none of frame-loop's own words for a plan, as ledger, item, claim or provenance", said)
        self.assertIn("copied whole from their request", said)  # the words spared
        self.assertEqual(described("words", after="order: {"), "held to the same rules as the words of an item")
        question = described("words", after="how: {")  # a check's words, a question to the person among them
        self.assertIn("ending on its one question mark", question)
        served = "Work rests on the task it serves, and a task on none of the work"
        self.assertIn(served, described("rests"))


if __name__ == "__main__":
    unittest.main()
