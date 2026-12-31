"""What the person reads about who reviews: the report at a turn's end names the model they chose, and says why another
answered in its place; the picker is given who reviews each lens, and the bare command each reviewer they chose."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import unittest

from reviewed import FINDS, KEEPS, answers, ends, planned, work
from routed import MODEL, Router
from scene import Scene, told_rows

from frameloop import lens, machine, router, words

NAMED = router.Named(MODEL, "high")
SERVED = "a-made-up-model"  # who the stand-in `claude` says answered
GONE = {"is_error": True, "exit": 1, "api_error_status": 404}
ON = "set in /frame-loop settings"  # where they pick another, last
CHOSEN = "the provider the router selects"


def told(shown):
    """The lines of a turn's end that say who reviewed."""
    return [line for line in told_rows(shown) if line.startswith("reviewer ")]


class ReviewerToldTests(unittest.TestCase):
    def after(self, *steps, named=NAMED, claude=("yes",), stand_in=("yes",)):
        """What the person reads once the steps named are done, with that reviewer chosen."""
        self.scene = scene = planned(self)
        self.router = Router(self, *stand_in)
        if named is not router.DEFAULT:
            machine.set_reviewer(scene.where, named)
        answers(scene, *claude)
        for step in steps:
            work(scene, step, "notes = [2]\n")
        return ends(scene, model="a-session-model")[1]

    def test_the_report_names_the_model_they_chose_where_it_reviewed(self):
        shown = self.after(KEEPS, FINDS)
        self.assertEqual(told(shown), [f"reviewer {MODEL} at high"])  # one line for both steps and the tasks
        self.assertEqual(len(self.router.asked), 3)
        self.assertEqual(told(self.after(KEEPS, named=router.Named("sonnet"))), ["reviewer Sonnet"])
        self.assertEqual(told(self.after(KEEPS, named=None)), ["reviewer this session's own model"])

    def test_who_reviewed_is_told_where_they_chose_nobody_too_by_the_version_that_answered(self):
        shown = self.after(KEEPS, named=router.DEFAULT)
        self.assertIn("1 model call", shown)
        self.assertEqual(told(shown), ["reviewer Opus at medium"])  # the stand-in's answer names no version
        rows = {name: {"lines": [1], "sentence": "It does.", "verdict": "yes"} for name in ("I1", "I2")}
        for named, said in ((router.DEFAULT, "Opus 5.6 at medium"), (None, f"{words.REVIEWERS['session']} · Opus 5.6")):
            answer = {"structured_output": {"items": rows}, "modelUsage": {"claude-opus-5-6[1m]": {}}}
            with self.subTest(named=named):
                self.assertEqual(told(self.after(KEEPS, named=named, claude=(answer,))), [f"reviewer {said}"])

    def test_the_report_says_why_claude_reviewed_in_place_of_theirs(self):
        shown = self.after(KEEPS, stand_in=[(401, {"error": {"code": "made_up"}})])
        why = words.routed("refused", "401 made_up")
        self.assertEqual(told(shown), [f"reviewer {SERVED} in place of {MODEL} · {why} · {ON}"])
        shown = self.after(KEEPS, named=router.DEFAULT, claude=(GONE, "yes"))  # their sign-in has no Opus
        self.assertEqual(told(shown), [f"reviewer {SERVED} in place of Opus · {words.UNSERVED} · {ON}"])

    def test_each_reviewer_of_a_turn_has_its_line(self):
        shown = self.after(KEEPS, FINDS, stand_in=["yes", (401, {"error": {"code": "made_up"}})])
        why = words.routed("refused", "401 made_up")
        self.assertEqual(
            told(shown), [f"reviewer {MODEL} at high", f"reviewer {SERVED} in place of {MODEL} · {why} · {ON}"]
        )

    def test_who_gets_the_code_is_a_company_the_name_gives_or_the_routers_choice(self):
        for model, who in (
            ("openrouter/openai/a-model", "OpenAI"),
            ("openrouter/made-up/a-model", "made-up"),
            ("anthropic/claude-made-up", "Anthropic"),
            ("deepseek/a-model", "DeepSeek"),
            ("a-road/deepseek-made-up", CHOSEN),  # the road's own name, and no company
            ("openrouter/a-model", CHOSEN),
            ("a-road/made-up/a-model", CHOSEN),
        ):
            with self.subTest(model=model):
                named = router.chosen(model)
                costs = f"code sent to {who} · billed to your router's account"
                self.assertEqual(words.reviewer_offered(named), f"{model} · {costs}")
                self.assertTrue(words.reviewer_set(named).endswith(f" · {costs}"))

    def test_the_line_under_a_lens_names_the_model_and_who_gets_the_code_and_no_more(self):
        cases = {
            router.Named("openrouter/openai/gpt-6.3-astra", "medium"): "gpt-6.3-astra · code sent to OpenAI",
            router.Named("openrouter/made-up/large"): "large · code sent to made-up",
            router.Named("sonnet", "high"): "Sonnet · code sent to Anthropic",
            router.Named(
                "a-road/large"
            ): f"large · code sent to {CHOSEN}",  # the name gives a road of the router's alone
            None: f"{words.REVIEWERS['session']} · code sent to Anthropic",
        }
        for named, said in cases.items():
            with self.subTest(named=named):
                self.assertEqual(words.lens_reviewer(named), said)

    def test_a_step_nobody_could_review_names_no_reviewer(self):
        shown = self.after(KEEPS, stand_in=[(401, {"error": {"code": "made_up"}})], claude=({"exit": 1}, {"exit": 1}))
        self.assertIn(words.REVIEW_SILENT, shown)
        self.assertEqual(told(shown), [])

    def test_with_the_turn_held_open_the_line_stands_before_claude_goes_on(self):
        shown = told_rows(self.after(KEEPS, stand_in=["no"]))
        self.assertEqual(shown[-2:], [f"reviewer {MODEL} at high", words.BLOCK_GOES_ON])

    def test_the_picker_and_the_bare_command_are_given_the_one_they_chose(self):
        scene = Scene(self)
        scene.hook("SessionStart")
        self.assertEqual(scene.by_hand("line", "s1")[1]["reviewers"], [])
        for named in (NAMED, router.Named("sonnet"), None):
            machine.set_reviewer(scene.where, named)
            told_ = [{"lenses": [], "said": words.reviewer(named)}]
            self.assertEqual(scene.by_hand("line", "s1")[1]["reviewers"], told_)
        planned_ = planned(self)
        ident = max(int(path.stem) for path in (planned_.where / "proposals").glob("*.json"))
        scope = planned_.by_hand("show", str(ident))[1]["lenses"][0]
        self.assertEqual(scope["by"], "Opus · code sent to Anthropic")  # in the tab Lenses, the default too
        machine.set_reviewer(planned_.where, NAMED)
        scope = planned_.by_hand("show", str(ident))[1]["lenses"][0]
        self.assertEqual(scope["by"], f"{MODEL.rpartition('/')[2]} · code sent to made-up")
        self.assertNotIn(
            "reviewer", json.dumps(planned_.by_hand("show", str(ident))[1]["proposal"])
        )  # none of its bytes


class EachLensTests(unittest.TestCase):
    """The answer to /frame-loop names who reviews every lens, not Scope alone."""

    def setUp(self):
        self.scene = Scene(self)
        self.scene.hook("SessionStart")

    def told(self):
        return [(each["lenses"], each["said"]) for each in self.scene.by_hand("line", "s1")[1]["reviewers"]]

    def test_a_lens_with_a_reviewer_of_its_own_has_a_line_of_its_own(self):
        machine.set_reviewer(self.scene.where, NAMED, name="security")
        self.assertEqual(
            self.told(),
            [
                (["scope", "concurrency", "failures"], "Opus at medium"),  # Scope's too, though nobody chose it
                (["security"], f"{MODEL} at high"),
            ],
        )

    def test_each_such_lens_has_its_own_and_every_lens_stands_once(self):
        once = lens.Terms(True, 64_000)
        machine.set_reviewer(self.scene.where, router.Named("sonnet"))
        machine.set_reviewer(self.scene.where, NAMED, name="failures", terms=once)
        machine.set_reviewer(self.scene.where, NAMED, name="security")
        self.assertEqual([names for names, _ in self.told()], [["scope", "concurrency"], ["security"], ["failures"]])
        self.assertEqual(self.told()[2][1], f"{MODEL} at high")  # how often and at what limits stands in the settings

    def test_a_lens_given_back_to_scopes_reviewer_has_no_line_any_more(self):
        machine.set_reviewer(self.scene.where, NAMED, name="security")
        machine.set_reviewer(self.scene.where, router.AS_SCOPE, name="security")
        self.assertEqual(self.told(), [])  # and nothing is told of the default nobody chose


if __name__ == "__main__":
    unittest.main()
