"""Who gets the code and who is billed for a review, in words that say so: the same in the settings and
in the bare command's answer, with each company's name spelled one way."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

from reviewed import planned
from routed import MODEL
from scene import Scene

from frameloop import machine, router, words

ROUTED = "billed to your router's account"
OWN = "code sent to Anthropic · on your Claude sign-in"


class BilledWordsTests(unittest.TestCase):
    def test_a_review_by_a_model_of_the_routers_is_billed_to_the_routers_account(self):
        named = router.Named(MODEL, "high")
        self.assertEqual(words.reviewer_costs(named), f"code sent to made-up · {ROUTED}")
        self.assertEqual(words.reviewer_costs(named, papers=True), f"code and documents sent to made-up · {ROUTED}")
        self.assertTrue(words.reviewer_set(named).endswith(f" · {ROUTED}"))

    def test_a_review_by_claude_itself_is_on_the_persons_sign_in(self):
        for named in (router.DEFAULT, router.Named("sonnet"), None):
            with self.subTest(named=named):
                self.assertEqual(words.reviewer_costs(named), OWN)

    def test_a_company_is_spelled_one_way_whichever_way_its_model_is_reached(self):
        for model, who in (
            ("anthropic/claude-made-up", "Anthropic"),
            ("openrouter/anthropic/claude-made-up", "Anthropic"),
            ("openrouter/openai/a-model", "OpenAI"),
            ("deepseek/a-model", "DeepSeek"),
            ("openrouter/deepseek/a-model", "DeepSeek"),
            ("openrouter/meta/a-model", "Meta"),
            ("openrouter/made-up/a-model", "made-up"),  # one nobody told of stands as its model's name has it
        ):
            with self.subTest(model=model):
                self.assertEqual(words.reviewer_costs(router.Named(model)), f"code sent to {who} · {ROUTED}")

    def test_the_picker_of_a_plan_and_the_bare_command_say_it_so(self):
        scene = Scene(self)
        scene.hook("SessionStart")
        machine.set_reviewer(scene.where, router.Named(MODEL, "high"))
        said = f"{MODEL} at high · code sent to made-up · {ROUTED}"
        self.assertEqual(scene.by_hand("line", "s1")[1]["reviewers"], [{"lenses": [], "said": said}])
        plan = planned(self)
        machine.set_reviewer(plan.where, router.Named(MODEL, "high"))
        ident = max(int(path.stem) for path in (plan.where / "proposals").glob("*.json"))
        scope = plan.by_hand("show", str(ident))[1]["lenses"][0]
        self.assertNotIn(ROUTED, scope["by"])  # the line under the lens leaves it to its details
        self.assertIn(ROUTED, scope["more"])


if __name__ == "__main__":
    unittest.main()
