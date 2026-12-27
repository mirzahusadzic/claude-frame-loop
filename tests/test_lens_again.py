"""One more attempt of a lens's own reviewer asked once a step: the person's own hand alone gives it, for one step, with
what it would take told beside it, and it goes out once at the next turn's end the step passes at."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import unittest
from unittest import mock

from reviewed import FILES, FINDS, KEEPS, answers, ends, planned, states, work
from routed import MODEL, Router, ended, message, priced
from scene import never_finished, told_rows

from frameloop import hooks, lens, limits, machine, once, router, words

FIRST, SECOND, THIRD = lens.OFFERED
SCOPE = lens.SCOPE
NAMED, OTHER = router.Named(MODEL, "high"), router.Named("sonnet", "low")
WHO = f"{MODEL} at high"
PRICE = {"input": 2_000_000, "output": 10_000_000}
THIN = "frame-loop: again · "


class Again(unittest.TestCase):
    """A plan whose lens is asked once a step, of a reviewer that was asked about the step KEEPS."""

    def scene(self, named=NAMED, names=(SCOPE, FIRST), **terms):
        scene = planned(self)
        self.plan = scene.framed()["claims"][0]["plan"]
        machine.set_lenses(scene.where, self.plan, names, ())
        machine.set_reviewer(scene.where, named, name=FIRST, terms=lens.Terms(once=True, **terms))
        return scene

    def done(self, scene, text, step=KEEPS):
        work(scene, step, text)
        return self.ended(scene)

    def ended(self, scene):
        """The turn's end: the person's block, its columns taken together."""
        return told_rows(ends(scene)[1])

    def kept(self, scene):
        return json.loads((scene.where / machine.ATTEMPTS).read_text("utf-8"))["attempts"]

    def name(self, scene, at=-1):
        return self.kept(scene)[at]["id"][: words.AGAIN_CHARS]

    def gives(self, scene, name=None, **more):
        return scene.by_hand("again", name or self.name(scene), "yes", **more)

    def told(self, scene):
        """What `again` tells the person, each line's own spaces taken together."""
        return [" ".join(line.split()) for line in hooks.again_told(scene.project).split("\n")]


class GivenTests(Again):
    """That one is given, and by whom."""

    def test_it_goes_out_once_at_the_next_turns_end_with_the_step_as_it_stands(self):
        scene, stand_in = self.scene(), Router(self)
        self.done(scene, "notes = []\n")
        self.done(scene, "notes = [1]\n")
        self.assertEqual(len(stand_in.asked), 1)
        code, said = self.gives(scene)
        self.assertEqual(code, 0)
        when = words.AGAIN["when"]
        self.assertEqual(said["said"], f"{THIN}one more attempt · {FIRST} · {KEEPS} · {when}")
        self.assertEqual(len(stand_in.asked), 1)  # the press sends nothing by itself
        block = self.ended(scene)  # a turn that changed nothing
        self.assertEqual(len(stand_in.asked), 2)
        self.assertIn("+notes = [1]", json.loads(stand_in.asked[1][2]["input"])["patch"])
        self.assertIn(f"◦ {FIRST} nothing found in this change · {WHO}", block)
        self.assertEqual(len(scene.calls()), 2)  # its rows, answered at this version, are not asked again
        self.done(scene, "notes = [1, 2]\n")
        self.ended(scene)
        self.assertEqual(len(stand_in.asked), 2)

    def test_it_is_for_one_step_alone(self):
        never_finished(self)
        scene, stand_in = self.scene(), Router(self)
        self.done(scene, "notes = []\n")
        self.done(scene, "def find(): pass\n", FINDS)
        self.gives(scene, self.name(scene, 0))
        self.done(scene, "notes = [1]\n")
        self.done(scene, "def find(word): pass\n", FINDS)
        steps = [each["words"] for each in self.kept(scene)]
        self.assertEqual((steps, len(stand_in.asked)), ([KEEPS, FINDS, KEEPS], 3))

    def test_what_one_finds_at_a_step_of_a_finished_plan_can_be_mended_in_the_next_turn(self):
        def found(sentence, *lines):
            said = {"lenses": {FIRST: {"lines": list(lines), "sentence": sentence}}}
            return ended("completed", output=[message(json.dumps(said))])

        scene, stand_in = self.scene(), Router(self, found(""), found(""), found("It is read twice.", 1))
        self.done(scene, "notes = []\n")
        self.done(scene, "def find(): pass\n", FINDS)
        self.assertEqual(list(hooks.see(scene.project).tree.over), [self.plan])
        self.gives(scene, self.name(scene, 0))
        self.assertIn("It is read twice.", "\n".join(self.ended(scene)))
        self.assertEqual(len(stand_in.asked), 3)
        self.assertEqual(hooks.see(scene.project).tree.over, {})  # open for its mend
        self.done(scene, "notes = [1]\n")
        self.assertEqual(states(scene)[KEEPS], "fulfilled")
        self.assertEqual(list(hooks.see(scene.project).tree.over), [self.plan])

    def test_a_step_that_moved_since_is_asked_about_at_its_next_done(self):
        scene, stand_in = self.scene(), Router(self)
        self.done(scene, "notes = []\n")
        self.gives(scene)
        scene.declare("", KEEPS)
        scene.write("keep.py", "notes = [1]\n")  # not declared done
        self.ended(scene)
        self.assertEqual(len(stand_in.asked), 1)
        self.done(scene, "notes = [1, 2]\n")
        self.assertEqual(len(stand_in.asked), 2)

    def test_it_waits_for_the_rows_as_the_first_did(self):
        scene, stand_in = self.scene(), Router(self)
        self.done(scene, "notes = []\n")
        self.gives(scene)
        answers(scene, "no", "yes")
        self.done(scene, "notes = [1]\n")
        self.assertEqual(len(stand_in.asked), 1)
        self.done(scene, "notes = [1, 2]\n")
        self.assertEqual(len(stand_in.asked), 2)

    def test_a_step_of_documents_alone_is_looked_at_again_too(self):
        scene, stand_in = self.scene(), Router(self)
        machine.set_lenses(scene.where, self.plan, (SCOPE, FIRST, lens.DOCUMENTS), ())
        with mock.patch.dict(FILES, {KEEPS: "docs/keep.md"}):
            self.done(scene, "Notes are kept in order.\n")
        self.assertEqual(len(stand_in.asked), 1)
        self.gives(scene)
        self.ended(scene)
        self.assertEqual((len(stand_in.asked), scene.calls()), (2, []))

    def test_nobody_else_gives_one(self):
        scene, stand_in = self.scene(), Router(self)
        self.done(scene, "notes = []\n")
        self.assertEqual(self.gives(scene, marked=True)[0], 1)  # inside a hook
        scene.hook("PreToolUse", tool_name="Bash", tool_input={"command": "true"}, tool_use_id="out")
        code, said = self.gives(scene)  # while a call of the agent's is out, as one that would give it to itself is
        self.assertEqual((code, said["busy"]), (1, True))
        scene.hook("PostToolUse", tool_name="Bash", tool_input={"command": "true"}, tool_use_id="out", tool_response={})
        held = json.loads((scene.where / machine.ATTEMPTS).read_text("utf-8"))
        held["attempts"][0]["again"] = True
        (scene.where / machine.ATTEMPTS).write_text(json.dumps(held), "utf-8")
        block = self.done(scene, "notes = [1]\n")
        self.assertEqual(len(stand_in.asked), 1)
        self.assertIn(f"◦ {FIRST} not reviewed · {words.ONCE['unsure']} · {WHO}", block)

    def test_a_larger_budget_gives_none(self):
        scene = self.scene(usd=5)
        stand_in = Router(self, prices=[priced(MODEL, PRICE)])
        self.done(scene, "notes = []\n")
        machine.set_reviewer(scene.where, NAMED, name=FIRST, terms=lens.Terms(once=True, usd=100))
        self.done(scene, "notes = [1]\n")
        self.assertEqual(len(stand_in.asked), 1)

    def test_one_that_could_not_be_sent_is_kept_and_told_once(self):
        scene, stand_in = self.scene(), Router(self)
        self.done(scene, "notes = []\n")
        self.gives(scene)
        machine.set_reviewer(scene.where, NAMED, name=FIRST, terms=lens.Terms(once=True, usd=5))  # no price is told
        said = f"◦ {FIRST} not reviewed · {words.LIMITS['unpriced']} · {WHO}"
        self.assertIn(said, self.ended(scene))
        self.assertNotIn(said, self.ended(scene))
        machine.set_reviewer(scene.where, NAMED, name=FIRST, terms=lens.Terms(once=True))
        self.done(scene, "notes = [1]\n")
        self.assertEqual(len(stand_in.asked), 2)

    def test_a_name_that_is_no_attempts_gives_nothing(self):
        scene = self.scene()
        Router(self)
        self.done(scene, "notes = []\n")
        self.assertEqual(self.gives(scene, "0" * 32), (1, {"said": words.again_unknown()}))
        for name in ("", "0", "yes", "ALL"):
            told = self.gives(scene, name or " ")
            self.assertEqual(told, (1, {"said": words.again_unknown()}))  # never the shell's usage
        self.assertEqual(self.gives(scene)[0], 0)
        self.assertEqual(self.gives(scene)[0], 1)  # given before

    def test_a_later_version_is_told_as_seen_no_more_by_it(self):
        found = {FIRST: {"lines": [1], "sentence": "It keeps a key."}}
        reply = ended("completed", output=[message(json.dumps({"lenses": found}))])
        scene, _ = self.scene(), Router(self, reply)
        self.done(scene, "notes = []\n")
        self.assertTrue([line for line in self.done(scene, "notes = [1]\n") if words.ONCE["saw"] in line])
        self.gives(scene)
        self.done(scene, "notes = [1, 2]\n")
        block = self.done(scene, "notes = [1, 2, 3]\n")
        self.assertTrue([line for line in block if words.ONCE["saw"] in line], block)


class ToldTests(Again):
    """What stands beside the choice."""

    def test_what_it_can_cost_and_what_is_left_stand_beside_it(self):
        scene = self.scene(usd=5)
        Router(self, prices=[priced(MODEL, PRICE)])
        self.done(scene, "notes = []\n")
        head, step, takes = self.told(scene)
        self.assertEqual(head, f"{THIN}{words.AGAIN['how']}")
        self.assertEqual(step, f"{self.name(scene)} · {FIRST} · {KEEPS}")
        self.assertRegex(takes, rf"^{WHO} · needs about \d00 tokens · costs up to \$0\.\d\d, \$4\.98 left of \$5\.00$")

    def test_what_bounds_no_price_says_so_and_who_pays(self):
        for named, prices, last in (
            (NAMED, [priced(MODEL, PRICE)], r"costs up to \$0\.\d\d"),
            (NAMED, [], "its maximum cost is unknown · code sent to made-up · billed to your router's account"),
            (OTHER, None, "its maximum cost is unknown · code sent to Anthropic · on your Claude sign-in"),
        ):
            with self.subTest(named=named, prices=prices):
                scene = self.scene(named)
                Router(self, prices=prices)
                self.done(scene, "notes = []\n")
                self.assertRegex(self.told(scene)[2], rf"needs about (\d,)?\d00 tokens · {last}$")

    def test_what_would_keep_it_from_being_sent_is_told_before_it_is_given(self):
        scene = self.scene()
        Router(self)
        self.done(scene, "".join(f"notes_{n} = []\n" for n in range(200)))
        machine.set_reviewer(scene.where, NAMED, name=FIRST, terms=lens.Terms(once=True, reads=1_000))
        self.assertRegex(self.told(scene)[2], rf"^{WHO} · needs about \d,\d00 tokens, 1,000 allowed$")

    def test_with_none_asked_yet_it_says_so(self):
        scene = self.scene()
        self.assertEqual(self.told(scene), [f"{THIN}{words.AGAIN['none']}"])
        self.assertEqual(scene.by_hand("again"), (0, {"said": f"{THIN}{words.AGAIN['none']}"}))

    def test_nothing_is_asked_by_looking(self):
        scene = self.scene()
        stand_in = Router(self, prices=[priced(MODEL, PRICE)])
        self.done(scene, "notes = []\n")
        self.told(scene)
        self.assertEqual((len(stand_in.asked), len(self.kept(scene))), (1, 1))


class RecordTests(Again):
    """The way on where the record can no longer be trusted."""

    def test_the_person_begins_it_again_and_nobody_is_asked_before(self):
        scene, stand_in = self.scene(), Router(self)
        self.done(scene, "notes = []\n")
        self.assertEqual(self.gives(scene, once.ANEW)[0], 1)  # it stands as it was left: there is nothing to begin
        (scene.where / machine.ATTEMPTS).write_text("{}", "utf-8")
        self.done(scene, "notes = [1]\n")
        self.assertEqual(self.told(scene), [f"{THIN}{words.ONCE['unsure']} · {words.AGAIN['anew']}"])
        self.assertEqual(self.gives(scene, "0" * 32), (1, {"said": words.again_unsure()}))
        self.assertEqual(self.gives(scene, once.ANEW), (0, {"said": f"{THIN}a new record"}))
        self.done(scene, "notes = [1, 2]\n")
        self.assertEqual((len(stand_in.asked), len(self.kept(scene))), (2, 1))

    def test_the_money_of_every_call_counts_in_what_is_left(self):
        scene = self.scene(usd=5)
        Router(self, prices=[priced(MODEL, PRICE)])
        self.done(scene, "notes = []\n")
        self.gives(scene)
        self.ended(scene)
        self.assertEqual([each["cost"] for each in self.kept(scene)], [limits.PICO // 50] * 2)
        self.assertIn("$4.96 left of $5.00", self.told(scene)[2])


if __name__ == "__main__":
    unittest.main()
