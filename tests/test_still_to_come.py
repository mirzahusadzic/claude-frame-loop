"""What the picker is told of the steps a plan laid out again keeps as they stand: how many of them a review can still
be asked about, so the count of calls under the lenses holds them too."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest
from unittest import mock

from reviewed import FINDS, HITS, KEEPS, LISTED, ONE, SORTED, TWO, answers, ends, planned, states, told
from scene import declared, entry, lay, on_item
from test_closed_row import closed

from frameloop import lens, machine, review, router

THIRD, SAID = "Each note shows its day.", "The day stands before the note."
PLAN = [(KEEPS, {SORTED: "T1", LISTED: "T1"}), (FINDS, {HITS: "T2"}), (THIRD, {SAID: "T2"})]
FIRST = lens.OFFERED[0]


class KeptTests(unittest.TestCase):
    def again(self, scene, *named):
        """What the picker is told of the calls, for the plan laid out again with one task and its step more, and those
        of `named` listed again as they were."""
        plan = scene.framed()["claims"][0].get("plan")
        items = [declared("T3", "Notes can be moved."), entry("N1", "A note goes up.", rests=[on_item("T3")])]
        order = [("A note goes one place up.", ["N1"])]
        tasks = {task for said in named for task in dict(PLAN)[said].values()}
        items += [declared(each, {"T1": ONE, "T2": TWO}[each]) for each in sorted(tasks)]
        for n, said in enumerate(named, 1):
            rows = dict(PLAN)[said]
            items += [entry(f"R{n}{m}", row, rests=[on_item(task)]) for m, (row, task) in enumerate(rows.items(), 1)]
            order.append((said, [f"R{n}{m}" for m, _ in enumerate(rows, 1)]))
        held = lay(items, order, title="Move them", reason={"words": "One is missing.", "about": ONE})
        kept = scene.propose(held, current=True)
        code, shown = scene.by_hand("show", kept["id"])
        self.assertEqual(code, 0, kept)
        self.assertEqual(shown["proposal"].get("plan"), plan)
        return {name: shown["ticked"].get(name) for name in ("kept", "looks")}

    def done(self, scene, said, text="notes = []\n"):
        scene.declare("", said)
        scene.write({KEEPS: "keep.py", FINDS: "find.py"}[said], text)
        scene.done(said)
        ends(scene)
        scene.hook("UserPromptSubmit", prompt="Made up.")

    def test_a_step_kept_as_it_was_counts_until_it_is_done_and_passed(self):
        scene = planned(self, steps=PLAN, command=None)
        self.assertEqual(self.again(scene), {"kept": "3", "looks": None})
        self.done(scene, KEEPS)
        self.assertEqual(self.again(scene), {"kept": "2", "looks": None})
        answers(scene, told(("no", "It is not there.")))
        self.done(scene, FINDS)  # done, and to be mended: its next done is reviewed again
        self.assertEqual(self.again(scene), {"kept": "2", "looks": None})
        scene.write("keep.py", "notes = [1]\n")  # and one that passed opens as its lines change
        self.assertEqual(self.again(scene), {"kept": "3", "looks": None})

    def test_a_step_the_plan_lists_is_counted_there_and_not_as_kept(self):
        scene = planned(self, steps=PLAN, command=None)
        self.assertEqual(self.again(scene, KEEPS), {"kept": "2", "looks": None})
        self.assertEqual(self.again(scene, KEEPS, FINDS, THIRD), {"kept": None, "looks": None})

    def test_a_step_the_person_closed_is_asked_about_no_more(self):
        scene = planned(self, steps=PLAN, command=None)
        answers(scene, told(("no", "It is not there."), ("no", "It is not there.")))
        self.done(scene, KEEPS)
        closed(scene, {"words": "Leave it.", "about": [SORTED, LISTED]})
        scene.hook("UserPromptSubmit", prompt="Made up.")
        self.assertEqual(self.again(scene), {"kept": "2", "looks": None})

    def test_a_step_accepted_without_a_review_is_asked_about_no_more(self):
        scene = planned(self, steps=PLAN, command=None)
        with mock.patch.object(review, "LIMIT_BYTES", 10):
            self.done(scene, KEEPS)
        closed(scene, {"words": "It has no smaller step.", "about": KEEPS})
        scene.hook("UserPromptSubmit", prompt="Made up.")
        self.assertEqual(states(scene)[KEEPS], "unreviewed")
        self.assertEqual(self.again(scene), {"kept": "2", "looks": None})

    def test_a_step_that_passed_counts_a_look_while_a_reviewer_asked_once_had_none_there(self):
        scene = planned(self, steps=PLAN, command=None)
        self.done(scene, KEEPS)
        named = router.Named("claude-sonnet-5-6", "low")
        machine.set_reviewer(scene.where, named, name=FIRST, terms=lens.Terms(once=True))
        self.assertEqual(self.again(scene), {"kept": "2", "looks": "1"})
        plan = scene.framed()["claims"][0].get("plan") or ""
        machine.set_lenses(scene.where, plan, (lens.SCOPE, FIRST), ())
        answers(scene, "yes", {"structured_output": {"lenses": {FIRST: {"lines": [], "sentence": ""}}}})
        self.done(scene, KEEPS, "notes = [1]\n")  # its look there is spent
        self.assertEqual(self.again(scene), {"kept": "2", "looks": None})

    def test_a_new_plan_keeps_no_step_of_another(self):
        scene = planned(self, steps=PLAN, command=None)
        items = [declared("T9", "Notes can be printed."), entry("W9", "A page is printed.", rests=[on_item("T9")])]
        ident = scene.propose(lay(items, [("A page is printed for each.", ["W9"])], title="Print"), current=True)["id"]
        self.assertNotIn("kept", scene.by_hand("show", ident)[1]["ticked"])


if __name__ == "__main__":
    unittest.main()
