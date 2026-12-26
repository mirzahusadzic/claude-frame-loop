"""The words the settings pane is given, by the verb it asks: standard terms for how hard a reviewer thinks, how often
they are asked and what they may use; who gets the code and who is billed; and each recipe in one sentence."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

from scene import Scene

from frameloop import lens, recipes, router, words

RECIPES = [
    "Everyday · Astra reviews every revision, with all lenses in one call",
    "Sensitive data · Opus reviews every revision; Astra reviews security once per step",
    "Infrastructure · Astra reviews every revision; Opus reviews concurrency and failures once per step",
    "Economy · Flash reviews every revision, with all lenses in one call",
    "Pre-release · Astra reviews every revision; Opus reviews security and failures once per step",
]
ROUTED = router.Named("openrouter/openai/gpt-1", None)


class SettingsWordsTests(unittest.TestCase):
    def asked(self):
        code, said = Scene(self).by_hand("reviewer")
        self.assertEqual(code, 0, said)
        return said

    def test_each_row_and_limit_has_its_standard_name(self):
        said = self.asked()
        self.assertEqual((said["thinks"], said["limited"], said["recipe"]), ("effort", "limits", "recipes"))
        self.assertEqual(said["often"], {"asked": "frequency", "every": "every revision", "once": "once per step"})
        named = [each["asked"] for each in said["limits"]]
        self.assertEqual(named, ["input tokens per call", "output tokens per call", "cost per plan"])
        whole = [each["offers"][0]["whole"] for each in said["limits"]]
        self.assertEqual(whole, ["up to 16,000 input tokens", "up to 8,000 output tokens", "up to $0.50 per plan"])

    def test_who_gets_the_code_and_who_is_billed(self):
        self.assertEqual(words.reviewer_costs(None), "code sent to Anthropic · on your Claude sign-in")
        self.assertEqual(words.reviewer_costs(ROUTED), "code sent to OpenAI · billed to your router's account")
        self.assertEqual(
            words.reviewer_costs(ROUTED, papers=True),
            "code and documents sent to OpenAI · billed to your router's account",
        )
        nobody = router.Named("made-up-lead/one-2", None)
        self.assertIn("sent to the provider the router selects · ", words.reviewer_costs(nobody))

    def test_a_lens_with_no_reviewer_of_its_own_says_it_shares_the_call(self):
        same = self.asked()["same"]
        self.assertEqual((same["who"], same["costs"]), ("same as Scope", "reviewed together with Scope, in one call"))
        self.assertEqual(
            words.reviewer_set(router.AS_SCOPE, "security"), "frame-loop: reviewer · security · same as Scope"
        )

    def test_what_a_reviewer_may_use_is_told_in_the_same_terms_wherever_it_is(self):
        terms = lens.Terms(True, 32_000, 16_000, 2)
        said = words.reviewer(ROUTED, None, terms)
        limits = "up to 32,000 input tokens · up to 16,000 output tokens · up to $2.00 per plan"
        self.assertEqual(said, f"openrouter/openai/gpt-1 · once per step · {limits}")
        self.assertIn(" · up to $0.15 per call · $1.50 left · ", words.reviewer_asked(ROUTED, terms, False, 0.15, 1.5))

    def test_each_recipe_says_who_reviews_what_and_one_that_lacks_a_model_says_so(self):
        self.assertEqual([words.recipe(name, [])[0] for name in recipes.RECIPES], RECIPES)
        for said in RECIPES:  # who has the rows is told by how often too, never the second reviewer alone
            self.assertRegex(said, r" · (Astra|Opus|Flash) reviews every revision[;,] ")
        lacks = words.recipe("release", ["Astra", "Opus"])
        self.assertEqual(lacks[0], "Pre-release · not available · the router does not offer Astra, Opus")


if __name__ == "__main__":
    unittest.main()
