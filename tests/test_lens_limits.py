"""What a lens's own reviewer may use, where the person set a limit: tokens in, tokens out, and money for a plan. Each
holds before a request leaves, so one past it is not sent and spends nothing, and it keeps no plan from its end."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import unittest

from reviewed import FINDS, KEEPS, ONE, TWO, answers, ends, planned, states, work
from routed import MODEL, Router, ended, message, priced
from scene import Scene

from frameloop import hooks, lens, limits, machine, once, proposal, recoil, review, router, words

FIRST, SECOND, THIRD = lens.OFFERED
SCOPE = lens.SCOPE
NAMED, OTHER = router.Named(MODEL, "high"), router.Named("sonnet", "low")
WHO = f"{MODEL} at high"
PRICE = {"input": 2_000_000, "cacheWrite": 3_000_000, "output": 10_000_000}  # $2, $3 and $10 a million tokens
DOLLAR = limits.PICO
LONG = "".join(f"notes_{n} = []\n" for n in range(200))  # a change that takes more than the least limit there is


class Limited(unittest.TestCase):
    """A plan approved with one lens ticked beside Scope, its own reviewer held to what the terms say."""

    def scene(self, named=NAMED, names=(SCOPE, FIRST), **terms):
        scene = planned(self)
        self.plan = scene.framed()["claims"][0]["plan"]
        machine.set_lenses(scene.where, self.plan, names, ())
        self.terms(scene, named, **terms)
        return scene

    def terms(self, scene, named=NAMED, **terms):
        machine.set_reviewer(scene.where, named, name=FIRST, terms=lens.Terms(**terms))

    def done(self, scene, text, step=KEEPS):
        """The step done with this text: the person's block, its columns taken together."""
        work(scene, step, text)
        return [" ".join(line.split()) for line in ends(scene)[1].split("\n")]

    def kept(self, scene):
        path = scene.where / machine.ATTEMPTS
        return json.loads(path.read_text("utf-8"))["attempts"] if path.exists() else []

    def sent(self, stand_in):
        """The bytes of each request the router got, as a limit counts them."""
        given = [each for _, _, each in stand_in.asked]
        forms = [json.dumps(each["text"]["format"]["schema"], separators=(",", ":")) for each in given]
        return [
            sum(len(text.encode("utf-8")) for text in (each["instructions"], each["input"], form))
            for each, form in zip(given, forms)
        ]


class ReadLimitTests(Limited):
    """The tokens one request may hold."""

    def test_a_request_past_it_is_not_sent_and_says_what_it_needs_and_what_is_allowed(self):
        for often in (True, False):
            with self.subTest(once=often):
                scene, stand_in = self.scene(once=often, reads=1_000), Router(self)
                block = self.done(scene, LONG)
                (line,) = [each for each in block if each.startswith(f"◦ {FIRST} ")]
                self.assertRegex(line, rf"^◦ {FIRST} not reviewed · needs about \d,\d00 tokens, 1,000 allowed · {WHO}$")
                self.assertEqual((stand_in.asked, self.kept(scene)), ([], []))
                self.terms(scene, once=often, reads=64_000)
                self.done(scene, f"{LONG}notes = [1]\n")
                self.assertEqual(len(stand_in.asked), 1)  # nothing was spent, and no word of it is left out

    def test_all_of_a_request_is_counted_a_token_for_every_two_bytes(self):
        scene, stand_in = self.scene(once=True), Router(self)
        self.done(scene, "notes = ['čaj', '茶']\n")
        ((_, _, given),), (whole,) = stand_in.asked, self.sent(stand_in)
        form = given["text"]["format"]["schema"]
        asked = {"instructions": given["instructions"], "prompt": given["input"], "schema": form}
        self.assertEqual(limits.size(asked), whole)
        needs = (whole + 1) // 2
        named = router.Named(MODEL)
        self.assertIsNone(limits.over(asked, lens.Terms(reads=needs), named))
        self.assertIsNotNone(limits.over(asked, lens.Terms(reads=needs - 1), named))
        self.assertIsNone(limits.over(asked, lens.AS_EVER, named))

    def test_what_claude_code_adds_counts_where_it_makes_the_call(self):
        asked = {"instructions": "i" * 1_000, "prompt": "p" * 2_000, "schema": {}}
        by_router = limits.about(asked, router.Named(MODEL))
        for named in (router.DEFAULT, None):  # one of the person's own sign-in, and the session's own model
            with self.subTest(named=named):
                self.assertEqual(limits.about(asked, named), by_router + limits.CLAUDE_CODE)
                self.assertIsNotNone(limits.over(asked, lens.Terms(reads=by_router), named))
        scene = self.scene(OTHER, reads=2_000)
        block = self.done(scene, "notes = []\n")
        (line,) = [each for each in block if each.startswith(f"◦ {FIRST} ")]
        self.assertRegex(line, r"needs about \d,\d00 tokens, 2,000 allowed")
        self.assertEqual(len(scene.calls()), 1)  # the rows alone

    def test_the_rows_are_asked_as_ever(self):
        scene = self.scene(reads=1_000)
        Router(self)
        self.done(scene, LONG)
        self.assertEqual((len(scene.calls()), states(scene)[KEEPS]), (1, "fulfilled"))


class WriteLimitTests(Limited):
    """The length of an answer."""

    def test_it_goes_to_the_router_with_the_request(self):
        for terms, sent in (({"writes": 8_000}, 8_000), ({}, router.OUTPUT_TOKENS)):
            with self.subTest(terms=terms):
                scene, stand_in = self.scene(**terms), Router(self)
                self.done(scene, "notes = []\n")
                self.assertEqual(stand_in.asked[0][2]["max_output_tokens"], sent)

    def test_claude_code_is_told_a_quarter_as_it_may_go_on_three_times(self):
        scene = self.scene(OTHER, writes=8_000)
        self.done(scene, "notes = []\n")
        self.assertEqual([call["env"] for call in scene.calls()], [{}, {"CLAUDE_CODE_MAX_OUTPUT_TOKENS": "2000"}])


class MoneyTests(Limited):
    """The money a reviewer may cost for a plan."""

    def most(self, whole, writes=router.OUTPUT_TOKENS):
        return whole * PRICE["cacheWrite"] + writes * PRICE["output"]

    def test_the_most_a_call_can_cost_is_set_aside_before_it_and_settled_after_it(self):
        scene, held = self.scene(once=True, usd=5), []

        def answer(_):
            held.extend(self.kept(scene))
            return "yes"

        stand_in = Router(self, answer, prices=[priced(MODEL, PRICE)])
        self.done(scene, "notes = []\n")
        self.assertEqual([each["most"] for each in held], [self.most(self.sent(stand_in)[0])])
        self.assertNotIn("cost", held[0])
        self.assertEqual(self.kept(scene)[0]["cost"], DOLLAR // 50)  # $0.02, as its answer told
        self.assertEqual(stand_in.asked[0][1]["X-Codex-Router-Fallback"], "none")  # else its price bounds nothing

    def test_a_call_that_may_cost_more_than_is_left_is_not_sent(self):
        scene = self.scene(usd=0.5)  # at every version, and each is written down for the money's sake
        stand_in = Router(self, prices=[priced(MODEL, PRICE)])
        self.done(scene, "notes = []\n")
        self.assertEqual([(each["once"], each["cost"]) for each in self.kept(scene)], [(False, DOLLAR // 50)])
        self.terms(scene, usd=0.18)
        block = self.done(scene, "notes = [1]\n")
        (line,) = [each for each in block if each.startswith(f"◦ {FIRST} ")]
        self.assertRegex(line, rf"^◦ {FIRST} not reviewed · costs up to \$0\.\d\d, \$0\.16 left of \$0\.18 · {WHO}$")
        self.assertEqual((len(stand_in.asked), len(self.kept(scene))), (1, 1))
        self.terms(scene, usd=5)
        self.done(scene, "notes = [1, 2]\n")
        self.assertEqual(len(stand_in.asked), 2)

    def test_a_lens_given_to_another_reviewer_has_no_money_of_its_own_again(self):
        other = router.Named("openrouter/made-up/other", "high")
        scene = self.scene(usd=0.5)
        stand_in = Router(self, models=(MODEL, other.model), prices=[priced(MODEL, PRICE), priced(other.model, PRICE)])
        self.done(scene, "notes = []\n")
        self.terms(scene, other, usd=0.18)
        block = self.done(scene, "notes = [1]\n")
        self.assertTrue([line for line in block if "$0.16 left of $0.18" in line], block)
        self.assertEqual(len(stand_in.asked), 1)

    def test_with_no_answer_it_stays_set_aside_and_nothing_is_asked_twice(self):
        for reply in ((500, {"error": {}}), b"data: {", {"X-Codex-Router-Diagnostic": "made-up"}):
            with self.subTest(reply=reply):
                scene = self.scene(usd=5)
                stand_in = Router(self, reply, prices=[priced(MODEL, PRICE)])
                self.done(scene, "notes = []\n")
                ((kept,), (whole,)) = self.kept(scene), self.sent(stand_in)
                self.assertEqual((kept["most"], "cost" in kept), (self.most(whole), False))
                call = once.Attempt(self.plan, "made-up", "", *NAMED[:2], (FIRST,), "", "", False, 0)
                self.assertEqual(once.left([kept], call, DOLLAR), DOLLAR - self.most(whole))

    def test_a_call_whose_most_is_not_known_is_not_sent(self):
        said = f"◦ {FIRST} not reviewed · {words.LIMITS['unpriced']} · "
        elsewhere = priced(MODEL, PRICE, basis="endpoint")  # its price is one of many
        beside = priced(MODEL, PRICE, outputLimit="most-providers")  # it may think past its answer's limit
        untold = priced(MODEL, "unknown", basis="unknown")
        odd = priced(MODEL, {**PRICE, "output": "10"})
        for prices in ([elsewhere], [beside], [untold], [odd], [], None):
            with self.subTest(prices=prices):
                scene, stand_in = self.scene(once=True, usd=5), Router(self, prices=prices)
                self.assertIn(said + WHO, self.done(scene, "notes = []\n"))
                self.assertEqual((stand_in.asked, self.kept(scene)), ([], []))
        scene = self.scene(OTHER, usd=5)  # no price is told on the person's own sign-in
        self.assertIn(f"{said}sonnet at low", self.done(scene, "notes = []\n"))
        self.assertEqual(len(scene.calls()), 1)

    def test_a_router_that_is_away_is_the_reason_told(self):
        scene = self.scene(usd=5)
        self.assertIn(f"◦ {FIRST} not reviewed · {words.routed('missing')} · {WHO}", self.done(scene, "notes = []\n"))

    def test_a_long_request_is_counted_at_its_own_price(self):
        longer = {"fromInputTokens": 1_000, "input": 4_000_000, "output": 20_000_000}
        asked = {"instructions": "x" * 600, "prompt": "x" * 398, "schema": {}}
        price = {**PRICE, "request": 7, "longPrompts": [longer]}
        self.assertEqual(limits.size(asked), 1_000)
        terms = lens.Terms(writes=4_000)
        self.assertEqual(limits.most(asked, terms, NAMED, price), 1_000 * 4_000_000 + 4_000 * 20_000_000 + 7)
        short = {**asked, "prompt": "x" * 397}
        self.assertEqual(limits.most(short, terms, NAMED, price), 999 * 3_000_000 + 4_000 * 10_000_000 + 7)

    def test_a_call_that_told_no_price_costs_its_tokens_at_the_prices_listed(self):
        price = {**PRICE, "cachedInput": 200_000}
        reply = ended("completed", output=[message(json.dumps({"lenses": {FIRST: {"lines": [], "sentence": ""}}}))])
        reply = reply.replace(b', "cost": 0.02', b"")
        scene = self.scene(once=True, usd=5)
        Router(self, reply, prices=[priced(MODEL, price)])
        self.done(scene, "notes = []\n")
        self.assertEqual(self.kept(scene)[0]["cost"], 60 * 3_000_000 + 40 * 200_000 + 10 * 10_000_000)
        took = {"cost_usd": None, "tokens": dict.fromkeys(review.USAGE, 0)}
        self.assertIsNone(limits.paid(took, price))

    def test_two_sessions_never_set_the_same_money_aside(self):
        scene = Scene(self)
        scene.hook("SessionStart")
        call = once.Attempt("made-up", "a", "", MODEL, "high", (FIRST,), "", "", True, 6)
        once.begin(scene.where, call, 1.0, limit=10)
        for more in ({"lenses": (SECOND,)}, {"model": "made-up"}):  # the same reviewer's, or about the same lens
            with self.assertRaises(once.Over) as over:
                once.begin(scene.where, call._replace(step="b", **more), 2.0, limit=10)
            self.assertEqual(over.exception.args, (4,))
        once.begin(scene.where, call._replace(step="b", lenses=(SECOND,), model="made-up"), 2.0, limit=10)
        once.begin(scene.where, call._replace(plan="another"), 2.0, limit=10)
        self.assertEqual(len(once.kept(scene.where)), 3)


class EndTests(Limited):
    """That a limit keeps no plan from its end."""

    def test_a_plan_is_whole_with_no_lens_paid_for(self):
        for terms in ({"once": True, "reads": 1_000}, {"reads": 1_000}, {"once": True, "usd": 0.01}):
            with self.subTest(terms=terms):
                scene = self.scene(**terms)
                stand_in = Router(self, prices=[priced(MODEL, PRICE)])
                answers(scene, "yes")
                self.done(scene, LONG)
                work(scene, FINDS, LONG)
                out, _ = ends(scene)
                self.assertNotIn("decision", out)  # nothing goes back to the agent for it
                self.assertEqual(({*states(scene).values()}, stand_in.asked), ({"fulfilled"}, []))
                seen = hooks.see(scene.project)
                self.assertTrue(recoil.ready(seen.tree, seen.ticks, seen.shown, seen.sets, seen.failing))
                self.assertEqual(hooks.finished(seen), {self.plan})

    def test_a_step_with_scope_off_ends_too(self):
        scene, stand_in = self.scene(names=(FIRST,), once=True, reads=1_000), Router(self)
        self.done(scene, LONG)
        work(scene, FINDS, LONG)
        ends(scene)
        self.assertEqual((stand_in.asked, hooks.finished(hooks.see(scene.project))), ([], {self.plan}))

    def test_a_plan_is_closed_with_no_lens_paid_for(self):
        for looked in (False, True):  # before its lens was ever wanted, and after a call that did not go out
            with self.subTest(looked=looked):
                scene, stand_in = self.scene(once=True, reads=1_000), Router(self)
                if looked:
                    self.done(scene, LONG)
                self.assertEqual(hooks.finished(hooks.see(scene.project)), set())
                reason = {"words": "They are not wanted any more.", "about": [ONE, TWO]}
                ident = scene.propose({"title": "Close them", "reason": reason}, current=True)["id"]
                rows = range(len(proposal.read(scene.where, ident)[0]["items"]))
                code, said = scene.approving(ident, "--ticked", ",".join(map(str, rows)))
                self.assertEqual(code, 0, said)
                self.assertEqual(hooks.finished(hooks.see(scene.project)), {self.plan})
                ends(scene)
                self.assertEqual((stand_in.asked, self.kept(scene)), ([], []))


class ChosenTests(unittest.TestCase):
    """What the person's own hand keeps of the limits, and what the settings offer."""

    def test_each_is_said_after_its_name_and_kept_beside_the_reviewer(self):
        scene = Scene(self)
        said = (FIRST, MODEL, "high", "once", "reads", "16000", "writes", "8000", "usd", "2.5")
        code, answer = scene.by_hand("reviewer", *said)
        terms = lens.Terms(True, 16_000, 8_000, 2.5)
        self.assertEqual((code, machine.arranged(scene.where)[1]), (0, {FIRST: terms}))
        self.assertEqual({name: answer[name] for name in terms._fields}, terms._asdict())
        held = "up to 16,000 input tokens · up to 8,000 output tokens · up to $2.50 per plan"
        self.assertIn(f"{FIRST} · {WHO} · once per step · {held} · code sent to", answer["said"])
        scene.by_hand("reviewer", FIRST, "sonnet", "reads", "2000")  # with no effort, and at every version
        self.assertEqual(machine.arranged(scene.where)[1], {FIRST: lens.Terms(reads=2_000)})

    def test_what_is_no_limit_is_refused(self):
        scene = Scene(self)
        for more in (
            ("reads",),
            ("reads", "999"),
            ("reads", "many"),
            ("reads", "2000.5"),
            ("reads", "2000", "reads", "3000"),
            ("reads", "2000", "once"),
            ("writes", "1000000"),
            ("usd", "0"),
            ("usd", "nan"),
            ("calls", "3"),
        ):
            with self.subTest(more=more):
                self.assertEqual(scene.by_hand("reviewer", FIRST, MODEL, *more), (2, words.usage()))
        for whole in ([FIRST, "sonnet", "usd", "2"], [FIRST, "session", "usd", "2"], [MODEL, "reads", "2000"]):
            with self.subTest(whole=whole):  # no price is told there, and the plan's rows have none of these
                self.assertEqual(scene.by_hand("reviewer", *whole), (2, words.usage()))
        self.assertEqual(machine.arranged(scene.where), ({router.ROLE: router.DEFAULT}, {}))

    def test_a_kept_text_out_of_its_form_limits_nothing(self):
        held = {FIRST: {"model": MODEL, "effort": None, "reads": "2000", "writes": 1, "usd": True}}
        self.assertEqual(lens.terms(json.dumps(held).encode()), {})

    def test_the_settings_are_given_what_each_limit_may_be(self):
        scene = Scene(self)
        scene.by_hand("reviewer", FIRST, "sonnet", "reads", "2000")
        scene.by_hand("reviewer", SECOND, "sonnet", "reads", "1000000")
        _, said = scene.by_hand("reviewer")
        reads, writes, usd = said["limits"]
        self.assertEqual(
            [each["asked"] for each in said["limits"]],
            ["input tokens per call", "output tokens per call", "cost per plan"],
        )
        self.assertEqual([each["none"] for each in said["limits"]], ["no limit"] * 3)
        mine = {"value": "2000", "said": "2,000", "whole": "up to 2,000 input tokens"}  # set by hand, so offered too
        self.assertEqual((reads["offers"][0], reads["offers"][-1]["value"]), (mine, "1000000"))
        self.assertEqual(writes["offers"][0]["value"], "8000")
        self.assertEqual(usd["offers"][0], {"value": "0.5", "said": "$0.50", "whole": "up to $0.50 per plan"})
        look = said["lenses"][1]
        self.assertEqual((look["reads"], look["who"]), (2_000, "sonnet · up to 2,000 input tokens"))


if __name__ == "__main__":
    unittest.main()
