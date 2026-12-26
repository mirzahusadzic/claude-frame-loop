"""The person's lens ticks: offered with a plan of work, kept for it as they approve it, by their own hand alone; and
which lenses a step's review then asks."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import unittest

from reviewed import FINDS, KEEPS, LISTED, SORTED, answers, ends, planned, states, work
from scene import Scene, declared, entry, lay, on_item, shown

from frameloop import lens, machine, proposal, words

ONE, OTHER = lens.OFFERED[:2]
SCOPE = lens.SCOPE
FOUND = {"lines": [1], "sentence": "The list is read again for each note."}
NOTHING = {"lines": [], "sentence": ""}


def draft(said="Notes can be printed.", row="A page is printed for each note.", ident="P1", reason=None):
    """A plan of one task and one step, as the session sends it."""
    items = [declared(ident, said), entry(f"{ident}W", row, rests=[on_item(ident)])]
    return lay(items, [(f"{row[:-1]} at once.", [f"{ident}W"])], title=said, reason=reason, asked=said)


def answer(rows=(), **lenses):
    """A review's whole answer: a yes for each of so many rows, and what each lens asked says."""
    held = {f"I{n}": {**FOUND, "verdict": "yes"} for n in range(1, rows + 1)} if rows else None
    return {"structured_output": {**({"items": held} if held else {}), "lenses": lenses}}


class LensTicksTests(unittest.TestCase):
    def scene(self):
        scene = Scene(self)
        scene.write("README.md", "Notes.\n")
        return scene

    def offers(self, scene, ident):
        """The lenses the picker is given with a proposal, by name, each ticked or not."""
        code, said = scene.by_hand("show", str(ident))
        self.assertEqual(code, 0, said)
        return [each["name"] for each in said["lenses"] if each["on"]]

    def approve(self, scene, held, *names, ident=None):
        """A plan proposed and approved whole with these lenses ticked: what `approve` answered, and its plan's id."""
        ident = ident or scene.propose(held, current=True)["id"]
        plan, raw = proposal.read(scene.where, ident)
        given = ["--lenses", ",".join(names)] if names else []
        code, said = scene.approving(ident, "--ticked", ",".join(map(str, range(len(plan["items"])))), *given)
        self.assertEqual(code, 0, said)
        return said, plan.get("plan", proposal.shown(raw)[:16])

    def file(self, scene):
        path = scene.where / machine.LENSES
        return json.loads(path.read_text("utf-8")) if path.exists() else None

    def test_a_plan_offers_each_lens_with_its_question_and_scope_ticked(self):
        scene = self.scene()
        ident = scene.propose(draft(), current=True)["id"]
        _, said = scene.by_hand("show", ident)
        offered = [(name, words.LENS_ASKS[name]) for name in (SCOPE, *lens.OFFERED, lens.DOCUMENTS)]
        self.assertEqual([(each["name"], each["asks"]) for each in said["lenses"]], offered)
        self.assertEqual(self.offers(scene, ident), [SCOPE])

    def test_the_ticks_are_kept_for_their_plan_with_its_approval_and_the_next_plan_opens_with_them(self):
        scene = self.scene()
        _, plan = self.approve(scene, draft(), SCOPE, OTHER, ONE)
        self.assertEqual(self.file(scene), {"last": [SCOPE, ONE, OTHER], "plans": {plan: [SCOPE, ONE, OTHER]}})
        self.assertEqual(lens.ticked(machine.lenses(scene.where), plan), (SCOPE, ONE, OTHER))
        self.assertNotIn(ONE, json.dumps(scene.framed()))  # never in the frame file, so no pull ticks a lens
        ident = scene.propose(draft("Notes can be sent.", "A note is sent by mail.", "P2"), current=True)["id"]
        self.assertEqual(self.offers(scene, ident), [SCOPE, ONE, OTHER])

    def test_a_plan_with_scope_off_keeps_it_off_and_the_next_opens_with_scope_ticked(self):
        scene = self.scene()
        _, plan = self.approve(scene, draft(), ONE)
        self.assertEqual(lens.ticked(machine.lenses(scene.where), plan), (ONE,))
        ident = scene.propose(draft("Notes can be sent.", "A note is sent by mail.", "P2"), current=True)["id"]
        self.assertEqual(self.offers(scene, ident), [SCOPE, ONE])
        reason = {"words": "One page a note is too many.", "about": "Notes can be printed."}
        again = scene.propose(draft(row="Two notes are printed on a page.", reason=reason), current=True)
        self.assertEqual(self.offers(scene, again["id"]), [ONE])  # the plan laid out again opens with its own
        self.assertEqual(self.approve(scene, None, SCOPE, OTHER, ident=again["id"])[1], plan)
        self.assertEqual(self.file(scene)["plans"], {plan: [SCOPE, OTHER]})

    def test_with_scope_alone_and_never_another_nothing_is_kept(self):
        scene = self.scene()
        _, plan = self.approve(scene, draft(), SCOPE)
        self.assertIsNone(self.file(scene))
        self.assertEqual(lens.ticked(machine.lenses(scene.where), plan), (SCOPE,))

    def test_a_plan_approved_with_scope_alone_opens_so_again_after_another_had_more(self):
        scene = self.scene()
        self.approve(scene, draft(), SCOPE)
        self.approve(scene, draft("Notes can be sent.", "A note is sent by mail.", "P2"), SCOPE, ONE)
        reason = {"words": "One page a note is too many.", "about": "Notes can be printed."}
        again = scene.propose(draft(row="Two notes are printed on a page.", reason=reason), current=True)
        self.assertEqual(self.offers(scene, again["id"]), [SCOPE])

    def test_a_plan_approved_with_no_ticks_given_has_scope_alone(self):
        scene = self.scene()
        self.approve(scene, draft(), SCOPE, ONE)
        _, plan = self.approve(scene, draft("Notes can be sent.", "A note is sent by mail.", "P2"))
        self.assertEqual(lens.ticked(machine.lenses(scene.where), plan), (SCOPE,))

    def test_the_ticks_of_a_plan_no_longer_in_the_frame_leave(self):
        scene = self.scene()
        self.approve(scene, draft(), SCOPE, ONE)
        (scene.project / ".frame" / "frame.json").unlink()
        _, plan = self.approve(scene, draft("Notes can be sent.", "A note is sent by mail.", "P2"), SCOPE, OTHER)
        self.assertEqual(self.file(scene), {"last": [SCOPE, OTHER], "plans": {plan: [SCOPE, OTHER]}})

    def test_a_close_offers_no_lens_and_leaves_the_ticks_of_its_plan(self):
        scene = self.scene()
        _, plan = self.approve(scene, draft(), SCOPE, ONE)
        before = self.file(scene)
        reason = {"words": "It is not wanted any more.", "about": "Notes can be printed."}
        ident = scene.propose({"title": "Close it", "reason": reason}, current=True)["id"]
        self.assertEqual(self.offers(scene, ident), [])
        self.approve(scene, None, OTHER, ident=ident)
        self.assertEqual(self.file(scene), before)
        self.assertEqual(lens.ticked(machine.lenses(scene.where), plan), (SCOPE, ONE))

    def test_ticks_in_no_form_write_nothing(self):
        scene = self.scene()
        ident = scene.propose(draft(), current=True)["id"]
        for given in ("", "scope,taste", "scope,,security"):
            with self.subTest(given=given):
                code, _ = scene.approving(ident, "--ticked", "0,1", "--lenses", given)
                self.assertNotEqual(code, 0)
                self.assertFalse((scene.project / ".frame" / "frame.json").exists())
        code, _ = scene.approving(ident, "--ticked", "0,1", "--lenses", f"scope,{ONE}", marked=True)
        self.assertEqual((code, self.file(scene)), (1, None))  # inside a hook the hand is refused
        scene.by_hand("approve", ident, "--ticked", "0,1", "--lenses", f"scope,{ONE}", "--shown", "0" * 64)
        self.assertIsNone(self.file(scene))  # not the plan they were shown

    def test_ticks_another_hand_writes_count_for_nothing_and_are_told(self):
        scene = self.scene()
        _, plan = self.approve(scene, draft(), SCOPE, ONE)
        scene.hook("UserPromptSubmit", prompt="Made up.")
        forged = {"last": [OTHER], "plans": {plan: [OTHER]}}
        (scene.where / machine.LENSES).write_text(json.dumps(forged), "utf-8")
        self.assertEqual(lens.ticked(machine.lenses(scene.where), plan), (SCOPE,))
        out = scene.hook("UserPromptSubmit", prompt="Made up.")
        self.assertIn(words.OWN_THINGS[machine.LENSES], shown(out))
        (scene.where / machine.LENSES).write_text("{", "utf-8")
        self.assertEqual(machine.lenses(scene.where), lens.Ticks())

    def test_a_kept_text_in_no_form_ticks_nothing(self):
        for raw in (b"[]", b"{", b'{"last": ["taste"], "plans": {"a": [], "b": 3}}', b'{"plans": []}'):
            with self.subTest(raw=raw):
                self.assertEqual(lens.read(raw), lens.Ticks((SCOPE,), {}))


class LensReviewTests(unittest.TestCase):
    """What the review of a step is asked under the person's ticks."""

    def scene(self, *names):
        scene = planned(self)
        self.tick(scene, *names)
        return scene

    def tick(self, scene, *names):
        machine.set_lenses(scene.where, scene.framed()["claims"][0]["plan"], names, ())

    def asked(self, scene):
        return [json.loads(call["stdin"]) for call in scene.calls()]

    def ids(self, sent):
        return [each["id"] for each in sent.get("lenses", ())]

    def test_the_lenses_ticked_go_with_the_rows_in_one_call(self):
        scene = self.scene(SCOPE, ONE, OTHER)
        answers(scene, answer(2, **{ONE: FOUND, OTHER: NOTHING}))
        work(scene, KEEPS, "notes = []\n")
        ends(scene)
        (sent,) = self.asked(scene)
        self.assertEqual(([each["item"] for each in sent["items"]], self.ids(sent)), ([SORTED, LISTED], [ONE, OTHER]))
        self.assertEqual(states(scene)[KEEPS], "fulfilled")  # a finding fails nothing

    def test_with_scope_alone_no_lens_is_asked(self):
        scene = self.scene(SCOPE)
        work(scene, KEEPS, "notes = []\n")
        ends(scene)
        self.assertNotIn("lenses", self.asked(scene)[0])

    def test_a_tick_counts_from_the_next_review_and_asks_nothing_of_a_step_reviewed(self):
        scene = self.scene(SCOPE)
        work(scene, KEEPS, "notes = []\n")
        ends(scene)
        self.tick(scene, SCOPE, ONE)
        answers(scene, answer(1, **{ONE: NOTHING}))
        scene.done(KEEPS)
        work(scene, FINDS, "word = 1\n")
        ends(scene)
        self.assertEqual([self.ids(sent) for sent in self.asked(scene)], [[], [ONE]])

    def test_with_scope_off_the_lenses_are_asked_alone_and_no_row_passes(self):
        scene = self.scene(ONE)
        answers(scene, answer(**{ONE: NOTHING}))
        work(scene, KEEPS, "notes = []\n")
        out, _ = ends(scene)
        (sent,) = self.asked(scene)
        self.assertEqual((sent["context"], "items" in sent, self.ids(sent)), ([SORTED, LISTED], False, [ONE]))
        self.assertEqual(states(scene)[KEEPS], "skipped")
        self.assertNotIn("decision", out)  # it holds the turn no more than a step no review could answer for
        scene.done(KEEPS)
        ends(scene)
        self.assertEqual(len(self.asked(scene)), 1)  # answered at this address, so asked no more

    def test_a_row_answered_before_scope_went_off_keeps_its_answer(self):
        scene = self.scene(SCOPE)
        work(scene, KEEPS, "notes = []\n")
        ends(scene)
        self.tick(scene, ONE)
        answers(scene, answer(**{ONE: FOUND}))
        scene.done(KEEPS)
        ends(scene)
        self.assertEqual((len(self.asked(scene)), states(scene)[KEEPS]), (2, "fulfilled"))

    def test_a_step_skipped_is_reviewed_at_its_next_done_with_scope_on_again(self):
        scene = self.scene(ONE)
        answers(scene, answer(**{ONE: NOTHING}))
        work(scene, KEEPS, "notes = []\n")
        ends(scene)
        self.tick(scene, SCOPE, ONE)
        self.assertEqual(states(scene)[KEEPS], "unread")  # nobody answered it: its next done asks
        answers(scene, "yes")
        scene.done(KEEPS)
        ends(scene)
        sent = self.asked(scene)[-1]
        self.assertEqual((len(sent["items"]), "lenses" in sent), (2, False))  # the lens answered here already
        self.assertEqual(states(scene)[KEEPS], "fulfilled")

    def test_a_lens_whose_question_was_other_words_is_asked_anew(self):
        kept = {ONE: {"question": lens.digest(ONE)}, OTHER: {"question": "0" * 16}}
        self.assertEqual(lens.unanswered(kept, (SCOPE, ONE, OTHER)), (OTHER,))
        self.assertEqual(lens.unanswered({ONE: {"question": lens.digest(ONE), "why": "Made up."}}, (ONE,)), (ONE,))


if __name__ == "__main__":
    unittest.main()
