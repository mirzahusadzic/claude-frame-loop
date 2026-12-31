"""A plan holds rows and commands, and no pairs of facts: none is asked for, and none sent is kept. A plan the release
before saved with pairs still opens: its frame file keeps its bytes and its approval, its steps are reviewed by their
rows, its pairs are shown nowhere, and its saved proposal is approved and amended as any."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import re
import unittest
from pathlib import Path

from reviewed import KEEPS, LISTED, ONE, SORTED, asked, ends, states, work
from scene import Scene, declared, entry, lay, on_item

from frameloop import approval, claims, machine, proposal, steps, words

ROOT = Path(__file__).resolve().parent.parent
SAVED = ROOT / "tests" / "records" / "with-pairs"  # as the release before wrote them: a frame, its proposal, its ticks
FACTS = (
    "The list ends with the newest note.",
    "The list begins with the newest note.",
    "The second note stands below the first.",
    "The second note stands above the first.",
    "Two notes came one after the other.",
    "A note added once is shown once.",
    "A note added once is shown twice.",
)
PAIRS = [{"target": "R1", "support": FACTS[0], "contrary": FACTS[1]}]


def saved(name):
    return (SAVED / name).read_bytes()


def parts_of(rows):
    return [part for row in rows for part in (row.get("ledger") or {}).get("parts") or []]


def opened(test, approve=True):
    """A project whose plan the release before saved, with its proposal, and approved unless asked otherwise."""
    scene = Scene(test)
    scene.write("README.md", "A list of notes.\n")
    scene.hook("UserPromptSubmit", prompt=ONE)
    ident, path = proposal.keep(scene.where, json.loads(saved("proposal.json")))
    if approve:
        frame = json.loads(saved("frame.json"))
        scene.write(".frame/frame.json", saved("frame.json").decode("utf-8"))
        machine.approve(scene.where, set(json.loads(saved("ticked.json"))), {"": approval.set_of(frame)})
    machine.set_switch(scene.where, True)
    scene.fakes(claude={"reviews": ["yes"]})
    scene.hook("UserPromptSubmit", prompt="Made up.")
    return scene, ident, path


class NewPlanTests(unittest.TestCase):
    def test_no_plan_asks_for_pairs(self):
        band = (ROOT / "hooks" / "band" / "labels.ts").read_text("utf-8")
        asked = [band, words.lay_out(ONE), words.LAY_ANSWER]
        for text in asked:
            self.assertIsNone(
                re.search(r"observations|\bpairs? of (exclusive )?facts\b|\bcontrary\b|for pointing", text)
            )

    def test_pairs_sent_all_the_same_are_left_out_and_refuse_nothing(self):
        items = [declared("T1", ONE), entry("R1", SORTED, rests=[on_item("T1")])]
        for pairs in (PAIRS, "none", [{"target": "R9"}]):  # in their form or not: nothing of them is read
            with self.subTest(pairs=pairs):
                scene = Scene(self)
                kept = scene.propose({**lay(items, [(KEEPS, ["R1"])], asked=ONE), "observations": pairs})
                self.assertEqual(kept["faults"], [])
                held = scene.by_hand("show", kept["id"])[1]["proposal"]
                self.assertNotIn("observations", held["ledger"])
                self.assertEqual([part["words"] for part in parts_of(held["items"])], [SORTED])
                self.assertNotIn("pointing", json.dumps(held))


class SavedPlanTests(unittest.TestCase):
    def test_a_saved_plan_with_pairs_keeps_its_bytes_and_its_approval(self):
        scene, _, _ = opened(self)
        file = scene.project / ".frame" / "frame.json"
        frame = claims.load(scene.project).frames[""]
        self.assertEqual(claims.canonical(frame).encode("utf-8"), saved("frame.json"))
        self.assertEqual(sorted(claims.ticks("", frame)), json.loads(saved("ticked.json")))
        self.assertEqual(states(scene)[KEEPS], "unread")  # approved, and to be done
        work(scene, KEEPS, "notes = [*notes, new]\n")
        _, block = ends(scene)
        self.assertEqual((states(scene)[KEEPS], states(scene)[ONE]), ("fulfilled", "fulfilled"))
        self.assertEqual(file.read_bytes(), saved("frame.json"))
        calls = [call["stdin"] for call in scene.calls()]
        self.assertEqual(len(asked(scene)), 1)
        self.assertIn(LISTED, calls[0])
        for fact in FACTS:
            for text in (*calls, block, scene.by_hand("status")[1]):
                self.assertNotIn(fact, text)

    def test_pairs_out_of_the_form_they_were_kept_in_leave_the_frame_out_as_before(self):
        frame = json.loads(saved("frame.json"))
        [first, *_] = parts_of(frame["claims"])
        held = first["pointing"]
        for bad in (
            {**held, "version": 2},
            {**held, "labels": {"x": FACTS[0]}},
            {**held, "pairs": []},
            {**held, "pairs": [{"support": "x", "contrary": "y"}]},
            {**held, "pairs": [{"support": held["pairs"][0]["support"]}]},
            {**held, "pairs": [dict.fromkeys(("support", "contrary"), held["pairs"][0]["support"])]},
            {**held, "pairs": held["pairs"][1:]},  # an example alone, with no pair that stands by itself
            {**held, "pairs": held["pairs"] * 3},
            {**held, "labels": []},
            [],
            None,
        ):
            with self.subTest(bad=bad):
                first["pointing"] = bad
                fault = claims.contract_fault(claims.canonical(frame).encode("utf-8"))
                self.assertIn("pointing", fault or "")

    def test_its_saved_proposal_opens_and_is_approved_as_it_was_shown(self):
        scene, ident, path = opened(self, approve=False)
        code, shown = scene.by_hand("show", ident)
        self.assertEqual(
            (code, shown.get("proposal", {}).get("items")), (0, json.loads(saved("proposal.json"))["items"])
        )
        self.assertEqual(path.read_bytes(), saved("proposal.json"))
        every = ",".join(str(n) for n in range(len(shown["proposal"]["items"])))
        code, answer = scene.approving(ident, "--ticked", every)
        self.assertEqual(code, 0, answer)
        self.assertEqual(claims.load(scene.project).frames[""], json.loads(saved("frame.json")))

    def test_a_check_of_it_is_amended_and_only_that_row_changes(self):
        scene, _, _ = opened(self)
        root = claims.load(scene.project).frames[""]
        plan = claims.plan_of(next(row for row in root["claims"] if row["words"] == KEEPS))
        ident = next(part["id"] for part in parts_of(root["claims"]) if part["words"] == SORTED)
        held = proposal.approved_of(scene.where, root, plan, ident)
        self.assertEqual([part["words"] for part in parts_of(held["items"])], [SORTED, LISTED])
        handles = steps.check_handles(claims.load(scene.project)).items()
        target = next(handle for handle, check in handles if check.words == SORTED)
        given = {"target": target, "ends_review": True, "reason": "A run shows it.", "command": "true"}
        (scene.outside / "amend.json").write_text(json.dumps(given), "utf-8")
        code, said = scene.by_hand("amend", str(scene.outside / "amend.json"))
        self.assertEqual(code, 0, said)
        count = len(proposal.read(scene.where, said["id"])[0]["items"])
        code, answer = scene.approving(said["id"], "--ticked", ",".join(str(n) for n in range(count)))
        self.assertEqual(code, 0, answer)
        root = claims.load(scene.project).frames[""]
        self.assertEqual([part["words"] for part in parts_of(root["claims"])], [LISTED])
        self.assertIn((SORTED, "true"), [(hold["words"], hold["command"]) for hold in root["holds"]])
        self.assertNotIn("pointing", json.dumps(root))  # laid out again, it holds none


if __name__ == "__main__":
    unittest.main()
