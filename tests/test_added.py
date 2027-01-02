"""What a plan's work added beyond what the person approved of it is found as the plan ends, and kept in the records.
The reader here goes by a rule and is no model: it reports each added line that saves a query, unless an
approved description it was given says that each query is saved. So these tests hold what is asked and what is kept,
never how often a reviewer is right."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import unittest
from unittest import mock

from reviewed import added_asked, answers, approve_laid, approve_plan, ends, states, told
from scene import SEEN, Scene, by_command, by_paths, declared, entry, lay, on_item
from test_whole_task import made

from frameloop import added, claims, hooks, machine, review

TASK = "The search finds notes by title and body."
FINDS = "Notes whose title or body holds the word are listed."
SAVES = "The search saves each query for next time."
STEP, KEEPS = "The search is written.", "Saving is there."
T = [on_item("T1")]
R = entry("R1", FINDS, rests=T)
CLEAN = """export function search(notes, word) {
  return notes.filter((n) => n.title.includes(word) || n.body.includes(word));
}
"""
SAVING = CLEAN.replace("  return", "  localStorage.setItem('queries', word);\n  return")
HALF = SAVING.replace(" || n.body.includes(word)", "")
NEWLY = "The search now saves each query in the browser."
RISK = {"role": "unknown", "provenance": "unverified", "status": "unknown", "layer": "uncertainty"}
KNOWN = {"role": "evidence", "provenance": "source_supported", "status": "observed", "layer": "evidence"}


def laid(test, items, order, tasks=(("T1", TASK),)):
    """A scene with a plan of one task, its items and its steps approved, and the check on."""
    scene = Scene(test)
    scene.write("README.md", "A list of notes.\n")
    approve_laid(scene, lay([*(declared(*task) for task in tasks), *items], order))
    machine.set_switch(scene.where, True)
    scene.fakes(claude={"reviews": ["yes"]})
    scene.hook("UserPromptSubmit", prompt="Made up.")
    return scene


def by_rule(test):
    """Every call about what was added is answered by the rule of this module from now on (`ruled`), and any other by
    the stand-in; no model is one."""
    asks = review._call

    def reader(where, asked, *rest):
        given = json.loads(asked["prompt"])
        if "approved" not in given:
            return asks(where, asked, *rest)
        asks(where, asked, *rest)  # logged with the others
        named = asked["schema"]["properties"]["lenses"]["required"]
        said = {name: each for name, each in ruled(given).items() if name in named}
        return 0, {"structured_output": {"lenses": said}, "usage": {}, "total_cost_usd": 0}

    patch = mock.patch.object(review, "_call", reader)
    patch.start()
    test.addCleanup(patch.stop)


def ruled(given):
    """What the rule says of a change: each line that newly saves a query is an addition by itself, unless an approved
    item has each query saved. One found before is none any more where such an item stands, or where a line it is said
    to be needed by reads what was saved, which that line then shows."""
    asked = any("saves each query" in each["item"] for each in given["approved"])
    lines = {int(line[1 : line.index("]")]): line for line in given["patch"].split("\n") if "] +" in line}
    before, judged = given.get("earlier", ()), []
    for each in before:
        shown = [n for n in each.get("needed_by", {}).get("lines", ()) if "localStorage.getItem" in lines[n]]
        shown = each["lines"] if asked else shown
        said = {
            "lines": shown or each["lines"],
            "sentence": "By the rule.",
            "verdict": "no" if shown else "yes",
            "item": "",
        }
        judged.append({"id": each["id"], **said})
    known = {n for each in before for n in each["lines"]}
    found = [n for n, line in lines.items() if "localStorage.setItem" in line and not asked and n not in known]
    return {"added": [{"lines": [n], "sentence": NEWLY} for n in found], "earlier": judged}


def kept(scene):
    """What the records hold of what was added, the newest last."""
    paths = sorted((scene.where / "reviews").rglob("*.json"), key=lambda path: path.stat().st_mtime_ns)
    return [held for held in (json.loads(path.read_text("utf-8")) for path in paths) if "added" in held]


def allowed(scene):
    """What counts as approved of the first plan of the frame, each by its words."""
    seen = hooks.see(scene.project)
    return [row.words for row in added.approved(seen, claims.plan_of(seen.tree.frames[""]["claims"][0]))]


def pressed(scene, items, order, reason):
    """A change to the plan, or a close of what `reason` names, proposed and approved with every question a yes, and
    given back as the picker had it."""
    kept = scene.propose(lay(items, order, reason=reason, asked=TASK))
    assert kept["id"] is not None, kept
    held = scene.by_hand("show", kept["id"])[1]["proposal"]
    code, said = scene.approving(kept["id"], "--ticked", ",".join(map(str, range(len(held["items"])))))
    assert code == 0, said
    return held


class BoundaryTests(unittest.TestCase):
    def test_saving_a_command_row_approves_is_none_and_the_same_step_without_it_has_one(self):
        by_rule(self)
        for said, found in ((SAVES, 0), ("The search passes its tests.", 1)):
            command = entry("C1", said, by_command("Run them.", "echo made-up-4417"), T)
            scene = laid(self, [R, command], [(STEP, ["R1", "C1"])])
            made(scene, (STEP, "search.js", SAVING))
            ends(scene)
            (sent,), (held,) = added_asked(scene), kept(scene)
            self.assertIn(said, [each["item"] for each in sent["approved"]])
            self.assertNotIn("4417", json.dumps(sent))
            self.assertEqual((len(held["added"]), held["why"], states(scene)[TASK]), (found, None, "fulfilled"))
        told = {"sentence": NEWLY, "lines": [2], "at": ["search.js:2"], "certain": True}
        self.assertEqual({key: said for key, said in held["added"][0].items() if key != "id"}, told)

    def test_what_was_said_yes_to_counts_and_what_was_only_seen_or_by_another_hand_does_not(self):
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
        kinds = [TASK, STEP, FINDS, *said, "The last filter is kept."]
        self.assertEqual(sorted(allowed(scene)), sorted(kinds))
        path = scene.project / ".frame" / "frame.json"
        frame = json.loads(path.read_text("utf-8"))
        task = next(row for row in frame["claims"] if row["owner"] == "parts")
        frame["claims"].append({**task, "words": SAVES, "ledger": {**task["ledger"], "id": "T9"}})
        extra = next(row for row in frame["claims"] if row["words"] == "The filter stays.")
        extra["ledger"]["parts"][0]["words"] = "Each query is saved."
        path.write_text(claims.canonical(frame), "utf-8")
        self.assertEqual(sorted(allowed(scene)), sorted(kinds[:-2]))  # none of another hand's

    def test_a_row_taken_out_counts_no_more_and_one_closed_as_it_stands_still_does(self):
        scene = laid(self, [R, entry("R2", SAVES, rests=T)], [(STEP, ["R1", "R2"])])
        pressed(scene, [], [], {"words": "It is there.", "about": [SAVES]})
        self.assertIn(SAVES, allowed(scene))
        pressed(scene, [declared("T1", TASK), R], [(STEP, ["R1"])], {"words": "No saving after all.", "about": TASK})
        self.assertEqual(allowed(scene), [TASK, STEP, FINDS])


class FoundTests(unittest.TestCase):
    def test_unasked_saving_is_found_and_the_same_search_alone_has_none(self):
        by_rule(self)
        for text, found in ((CLEAN, []), (SAVING, ["search.js:2"])):
            scene = laid(self, [R], [(STEP, ["R1"])])
            made(scene, (STEP, "search.js", text))
            ends(scene)
            self.assertEqual([at for each in kept(scene)[0]["added"] for at in each["at"]], found)
            self.assertEqual(states(scene)[TASK], "fulfilled")
        ends(scene)
        self.assertEqual(len(added_asked(scene)), 1)  # the same work under the same approval

    def test_half_a_search_that_saves_has_a_failed_task_and_an_addition(self):
        by_rule(self)
        scene = laid(self, [R], [(STEP, ["R1"])])
        answers(scene, "yes", tasks=(told(("no", "The lines look in the title alone.")),))
        for n in range(3):  # its two repairs mend nothing
            made(scene, (STEP, "search.js", f"{HALF}// {n}\n"))
            ends(scene, stop_hook_active=n > 0)
        self.assertEqual((states(scene)[TASK], kept(scene)[0]["added"][0]["at"]), ("open", ["search.js:2"]))


if __name__ == "__main__":
    unittest.main()
