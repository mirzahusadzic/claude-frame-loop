"""What a plan's work added beyond what the person approved of it is found as the plan ends, and kept in the records
alone. The reader here goes by a rule and is no model: it reports each added line that saves a query, unless an
approved description it was given says that each query is saved. So these tests hold what is asked and what is kept,
never how often a reviewer is right."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import unittest

from reviewed import approve_laid, approve_plan
from scene import SEEN, Scene, by_command, by_paths, declared, entry, lay, on_item

from frameloop import added, claims, hooks, machine

TASK = "The search finds notes by title and body."
FINDS = "Notes whose title or body holds the word are listed."
SAVES = "The search saves each query for next time."
STEP, KEEPS = "The search is written.", "Saving is there."
T = [on_item("T1")]
R = entry("R1", FINDS, rests=T)
RISK = {"role": "unknown", "provenance": "unverified", "status": "unknown", "layer": "uncertainty"}
KNOWN = {"role": "evidence", "provenance": "source_supported", "status": "observed", "layer": "evidence"}


def laid(test, items, order):
    """A scene with a plan of one task, its items and its steps approved, and the check on."""
    scene = Scene(test)
    scene.write("README.md", "A list of notes.\n")
    approve_laid(scene, lay([declared("T1", TASK), *items], order))
    machine.set_switch(scene.where, True)
    scene.fakes(claude={"reviews": ["yes"]})
    scene.hook("UserPromptSubmit", prompt="Made up.")
    return scene


def allowed(scene):
    """What counts as approved of the first plan of the frame, each by its words."""
    seen = hooks.see(scene.project)
    return [row.words for row in added.approved(seen, claims.plan_of(seen.tree.frames[""]["claims"][0]))]


def pressed(scene, items, order, reason):
    """A change to the plan, or a close of what `reason` names, proposed and approved with every question a yes."""
    kept = scene.propose(lay(items, order, reason=reason, asked=TASK))
    assert kept["id"] is not None, kept
    held = scene.by_hand("show", kept["id"])[1]["proposal"]
    code, said = scene.approving(kept["id"], "--ticked", ",".join(map(str, range(len(held["items"])))))
    assert code == 0, said


class BoundaryTests(unittest.TestCase):
    def test_what_was_said_yes_to_counts_and_what_was_only_seen_does_not(self):
        items = [
            R,
            entry("Q1", "At most 50 are listed.", {"how": "person", "words": "May it list 50 at most?"}, T),
            entry("O1", "It feels quick on a phone.", None, T, opening=True),
            entry("C1", "Its tests pass.", by_command("Run them.", "true"), T),
            entry("X1", "The last filter is kept.", SEEN),
            entry("U1", "A query may stay in the browser.", None, T, **RISK),
            entry("U2", "Old browsers may be slow.", None, T, **RISK),
            entry("F1", "Today nothing saves a query.", None, T, **KNOWN),
            entry("P1", "The export stays as it is.", by_paths("The export stays.", ["export.js"]), T),
        ]
        order = [(STEP, ["R1", "Q1", "O1", "C1", "U2"]), ("The filter stays.", ["X1"]), ("Risks.", ["U1"])]
        scene = laid(self, items, order)
        approve_plan(scene, [(KEEPS, {SAVES: "T1"})], ("Queries are kept.",), None, lead="Z")
        said = ["At most 50 are listed.", "It feels quick on a phone.", "Its tests pass.", "The filter stays."]
        self.assertEqual(sorted(allowed(scene)), sorted([TASK, STEP, FINDS, *said, "The last filter is kept."]))

    def test_a_row_another_hand_wrote_into_the_plan_is_no_approval(self):
        scene = laid(self, [R, entry("X1", "The last filter is kept.")], [(STEP, ["R1"]), (KEEPS, ["X1"])])
        path = scene.project / ".frame" / "frame.json"
        frame = json.loads(path.read_text("utf-8"))
        task = next(row for row in frame["claims"] if row["owner"] == "parts")
        frame["claims"].append({**task, "words": SAVES, "ledger": {**task["ledger"], "id": "T9"}})
        extra = next(row for row in frame["claims"] if row["words"] == KEEPS)
        extra["ledger"]["parts"][0]["words"] = "Each query is saved."
        path.write_text(claims.canonical(frame), "utf-8")
        self.assertEqual(allowed(scene), [TASK, STEP, FINDS])

    def test_a_row_taken_out_counts_no_more_and_one_closed_as_it_stands_still_does(self):
        scene = laid(self, [R, entry("R2", SAVES, rests=T)], [(STEP, ["R1", "R2"])])
        pressed(scene, [], [], {"words": "It is there.", "about": [SAVES]})
        self.assertIn(SAVES, allowed(scene))
        pressed(scene, [declared("T1", TASK), R], [(STEP, ["R1"])], {"words": "No saving after all.", "about": TASK})
        self.assertEqual(allowed(scene), [TASK, STEP, FINDS])
        pressed(scene, [], [], {"words": "Leave it so.", "about": [TASK]})
        self.assertEqual(allowed(scene), [TASK, STEP, FINDS])


if __name__ == "__main__":
    unittest.main()
