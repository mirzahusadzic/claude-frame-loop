"""What the picker is given of the lenses' own reviewers before a plan is approved: who gets what and how often, the
most a call can cost, what is left of a limit, and what it says of a plan laid out again or approved elsewhere."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import contextlib
import io
import json
import os
import unittest

from reviewed import KEEPS
from routed import MODEL, Router, priced
from scene import Scene, declared, entry, lay, on_item
from test_elsewhere import approved_there, ordered, taken

from frameloop import __main__ as command
from frameloop import lens, limits, machine, once, router, words

FIRST, SECOND, _ = lens.OFFERED
SCOPE = lens.SCOPE
NAMED = router.Named(MODEL, "high")
PRICE = {"input": 2_000_000, "cacheWrite": 3_000_000, "output": 10_000_000}  # $2, $3 and $10 a million tokens
TASK, STEP = "Notes can be printed.", "A page is printed for each note."


def draft(*steps, reason=None):
    items = [declared("P1", TASK)] + [
        entry(f"W{n}", f"{said[:-1]} by hand.", rests=[on_item("P1")]) for n, said in enumerate(steps, 1)
    ]
    order = [(said, [f"W{n}"]) for n, said in enumerate(steps, 1)]
    return lay(items, order, title="Print", reason=reason, asked=TASK)


class Shown(unittest.TestCase):
    def scene(self, **terms):
        """A project whose first lens has a reviewer of its own, held to these terms."""
        scene = Scene(self)
        scene.write("README.md", "Notes.\n")
        scene.hook("SessionStart")
        machine.set_reviewer(scene.where, NAMED, name=FIRST, terms=lens.Terms(**terms))
        return scene

    def show(self, scene, held):
        """What `show` answers of a proposal, asked in this process, where a stand-in router can be."""
        ident = held if isinstance(held, str) else scene.propose(held, current=True)["id"]
        out, back = io.StringIO(), os.getcwd()
        self.addCleanup(os.chdir, back)
        os.chdir(scene.project)
        with contextlib.redirect_stdout(out):
            self.assertEqual(command.main(["show", ident]), 0)
        os.chdir(back)
        return json.loads(out.getvalue())

    def lens(self, said, name=FIRST):
        return next(each for each in said["lenses"] if each["name"] == name)

    def approve(self, scene, held):
        ident = scene.propose(held, current=True)["id"]
        rows = self.show(scene, ident)["proposal"]["items"]
        code, said = scene.approving(
            ident, "--ticked", ",".join(map(str, range(len(rows)))), "--lenses", f"scope,{FIRST}"
        )
        self.assertEqual(code, 0, said)
        return scene.framed()["claims"][0]["plan"]


class WhoTests(Shown):
    def test_who_is_asked_once_is_named_with_what_goes_to_them_and_what_goes_with_the_documents(self):
        said = self.lens(self.show(self.scene(once=True), draft(STEP)))
        self.assertEqual((said["once"], said["who"]), (True, f"{MODEL} high"))
        self.assertEqual(said["by"], "large · once per step · code sent to made-up")
        self.assertEqual(said["more"], [f"{MODEL} at high", "billed to your router's account"])
        self.assertIn("code and documents sent to ", said["papers"])
        self.assertEqual(said["papers"].replace("code and documents", "code"), said["by"])

    def test_one_that_goes_with_the_rows_is_told_apart_from_nobody_who_reviews_them(self):
        said = self.show(self.scene(once=True), draft(STEP))
        rows, other = self.lens(said, SCOPE), self.lens(said, SECOND)
        self.assertEqual((rows["who"], rows["once"], rows["apart"]), (" ".join(router.DEFAULT), False, False))
        self.assertEqual((rows["by"], rows["papers"]), ("opus · code sent to Anthropic",) * 2)  # never documents
        self.assertEqual((other["who"], other["by"], other["apart"]), (rows["who"], "same as Scope", False))
        self.assertEqual(other["papers"], "same as Scope · code and documents sent to Anthropic")
        self.assertTrue(self.lens(said)["apart"])


class CostTests(Shown):
    def test_the_most_a_call_can_cost_is_told_where_its_limits_and_the_price_bound_it(self):
        Router(self, prices=[priced(MODEL, PRICE)])
        said = self.lens(self.show(self.scene(once=True, reads=16_000, writes=8_000, usd=2), draft(STEP)))
        most = (16_000 * limits.BYTES_A_TOKEN * PRICE["cacheWrite"] + 8_000 * PRICE["output"]) / limits.PICO
        self.assertAlmostEqual(most, 0.176)
        self.assertTrue(said["more"][1].endswith(" · up to $0.18 per call"), said["more"])
        self.assertNotIn("$", said["by"])

    def test_with_no_price_or_no_limit_of_what_it_reads_none_is_told(self):
        for prices, terms in ((None, {"reads": 16_000}), ([priced(MODEL, PRICE)], {"usd": 2})):
            with self.subTest(terms=terms):
                Router(self, prices=prices)
                said = self.lens(self.show(self.scene(once=True, **terms), draft(STEP)))
                self.assertNotIn(" per call", " ".join(said["more"]))

    def test_a_plan_laid_out_again_tells_what_is_left_of_its_money(self):
        scene = self.scene(once=True, usd=2)
        plan = self.approve(scene, draft(STEP))
        again = draft(STEP, reason={"words": "Not so.", "about": TASK})
        self.assertNotIn(" left", " ".join(self.lens(self.show(scene, again))["more"]))  # none of it is spent
        call = once.Attempt(plan, "made-up", KEEPS, *NAMED[:2], (FIRST,), "", "", True, limits.PICO // 2)
        once.begin(scene.where, call, 1.0, {plan})
        self.assertTrue(self.lens(self.show(scene, again))["more"][1].endswith(" · $1.50 left"))


class PlanTests(Shown):
    def test_a_new_plan_is_told_its_calls_and_nothing_of_other_plans(self):
        said = self.show(self.scene(once=True), draft(STEP))["ticked"]
        self.assertEqual(said, {name: words.TICKED[name] for name in ("plan", "again", "papers", "later")})

    def test_a_step_laid_out_again_in_other_words_is_told_as_one_look_more(self):
        scene = self.scene(once=True)
        self.approve(scene, draft(STEP, "A page has a title."))
        reason = {"words": "Not so.", "about": TASK}
        self.assertNotIn("fresh", self.show(scene, draft(STEP, "A page has a title.", reason=reason))["ticked"])
        moved = self.show(scene, draft(STEP, "A page has a title at its top.", reason=reason))["ticked"]
        self.assertEqual(moved["fresh"], words.TICKED["fresh"].format(n=1))

    def test_a_close_offers_no_lens_and_says_nothing_of_calls(self):
        scene = self.scene(once=True)
        self.approve(scene, draft(STEP))
        said = self.show(scene, lay([], [], title="Close it", reason={"words": "It is not needed.", "about": TASK}))
        self.assertEqual((said["lenses"], said["ticked"]), ([], {}))


class ElsewhereTests(Shown):
    def test_a_plan_approved_elsewhere_asks_and_keeps_the_ticks_the_person_gives_it(self):
        scene = ordered(self)
        plan = approved_there(self, scene)
        machine.set_reviewer(scene.where, NAMED, name=FIRST, terms=lens.Terms(once=True))
        kept, said = taken(scene)
        self.assertEqual(said["ticked"]["elsewhere"], words.TICKED["elsewhere"])
        self.assertTrue(self.lens(said)["once"])
        self.assertEqual(lens.ticked(machine.lenses(scene.where), plan), (SCOPE,))  # nobody is asked before that
        rows = ",".join(map(str, range(len(said["proposal"]["items"]))))
        code, answer = scene.approving(kept["id"], "--ticked", rows, "--lenses", f"scope,{FIRST}")
        self.assertEqual(code, 0, answer)
        self.assertEqual(lens.ticked(machine.lenses(scene.where), plan), (SCOPE, FIRST))


if __name__ == "__main__":
    unittest.main()
