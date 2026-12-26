"""The recipes on a router anyone may run: none waits for a model that is given only under an agreement, and Security
still goes to another company's model than the one that has the plan's rows."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

from frameloop import lens, recipes, router, words

ASTRA, FLASH, OPUS = (
    "openrouter/openai/gpt-6.3-astra",
    "deepseek/deepseek-v4.1-flash-1214",
    "anthropic/claude-opus-5-6",
)
SERVED = [ASTRA, "deepseek/deepseek-v4.1-flash-1017", FLASH, OPUS]


class RecipesOpenTests(unittest.TestCase):
    def setUp(self):
        self.found = {each["name"]: each for each in recipes.offered(SERVED)}

    def sets(self, name):
        return {each["name"]: each for each in self.found[name]["sets"]}

    def test_each_can_be_filled_in_with_no_model_of_an_agreement(self):
        self.assertEqual({name: each["needs"] for name, each in self.found.items()}, dict.fromkeys(words.RECIPES, ""))
        self.assertTrue(all(each["sets"] for each in self.found.values()))

    def test_no_words_name_one(self):
        for each in self.found.values():
            with self.subTest(recipe=each["name"]):
                self.assertNotIn("cyber", each["said"].lower())

    def test_sensitive_data_gives_security_to_astra_once_per_step(self):
        held = self.sets("sensitive")
        self.assertEqual((held["scope"]["model"], held["scope"]["effort"]), tuple(router.DEFAULT))
        security = held["security"]
        self.assertEqual((security["model"], security["effort"], security["once"]), (ASTRA, "medium", True))
        self.assertEqual({security[name] for name in ("reads", "writes", "usd")}, {None})
        self.assertIn("Astra reviews security once per step", self.found["sensitive"]["said"])

    def test_before_a_release_one_call_to_opus_looks_at_security_and_failures_under_limits(self):
        held = self.sets("release")
        self.assertEqual((held["scope"]["model"], held["scope"]["effort"]), (ASTRA, "medium"))
        choices, asked = {router.ROLE: router.Named(ASTRA, "medium")}, {}
        for name in ("security", "failures"):
            each = held[name]
            self.assertEqual((each["model"], each["effort"]), (OPUS, "medium"))
            asked[name] = lens.Terms(*(each[part] for part in lens.Terms._fields))
            choices[name] = router.Named(each["model"], each["effort"])
        self.assertEqual(set(asked.values()), {recipes.CAPPED})
        self.assertEqual(len(lens.apart(tuple(asked), choices, asked)), 1)
        self.assertIn("Opus reviews security and failures once per step, with limits", self.found["release"]["said"])

    def test_economy_takes_the_newest_flash(self):
        self.assertEqual(self.sets("economy")["scope"]["model"], FLASH)


if __name__ == "__main__":
    unittest.main()
