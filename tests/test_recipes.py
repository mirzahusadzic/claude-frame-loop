"""The recipes the settings pane may fill in: each from the models the person's router serves now, and one that needs a
model it does not serve saying so, with nothing written by any of them."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

from scene import Scene

from frameloop import lens, machine, recipes, router, words

ASTRA, OLDER = "openrouter/openai/gpt-6.10-astra", "openrouter/openai/gpt-6.9-astra"
FLASH, OPUS = (
    "deepseek/deepseek-v4.1-flash-1214",
    "anthropic/claude-opus-5-6",
)
SERVED = [
    OLDER,
    ASTRA,
    "openrouter/openai/gpt-6.10-astra-mini",
    "deepseek/deepseek-v4.1-flash-1017",
    FLASH,
    OPUS,
]


class RecipesTests(unittest.TestCase):
    def given(self, served):
        return {each["name"]: each for each in recipes.offered(served)}

    def who(self, recipe):
        return {each["name"]: (each["model"], each["effort"]) for each in recipe["sets"]}

    def test_each_names_the_newest_of_its_family_the_router_serves(self):
        found = self.given(SERVED)
        self.assertEqual([each["needs"] for each in found.values()], [""] * 5)
        self.assertEqual(self.who(found["everyday"]), {"scope": (ASTRA, "medium")})
        self.assertEqual(self.who(found["economy"]), {"scope": (FLASH, None)})
        self.assertEqual(self.who(found["sensitive"]), {"scope": tuple(router.DEFAULT), "security": (ASTRA, "medium")})
        opus = tuple(router.DEFAULT)
        held = {"scope": (ASTRA, "medium"), "concurrency": opus, "failures": opus}
        self.assertEqual(self.who(found["infrastructure"]), held)
        self.assertEqual({each["once"] for each in found["infrastructure"]["sets"][1:]}, {True})

    def test_the_one_before_a_release_limits_each_reviewer_apart(self):
        rows, *lenses = self.given(SERVED)["release"]["sets"]
        self.assertEqual((rows["once"], rows["usd"]), (False, None))
        self.assertEqual([(each["name"], each["model"]) for each in lenses], [("security", OPUS), ("failures", OPUS)])
        for each in lenses:
            self.assertEqual({name: each[name] for name in recipes.CAPPED._fields}, recipes.CAPPED._asdict())

    def test_one_whose_reviewer_is_not_served_says_which_and_gives_nobody(self):
        found = self.given([ASTRA])
        self.assertEqual(found["release"]["needs"], "not available · the router does not offer Opus")
        self.assertEqual(
            (found["release"]["said"], found["release"]["sets"]),
            ("Pre-release · not available · the router does not offer Opus", []),
        )
        none = self.given([])["release"]
        self.assertEqual(none["needs"], "not available · the router does not offer Astra, Opus")
        self.assertEqual((found["everyday"]["needs"], found["infrastructure"]["needs"]), ("", ""))
        self.assertEqual({each["needs"] != "" for each in self.given([]).values()}, {True})

    def test_what_each_gives_is_what_the_persons_hand_takes(self):
        for recipe in recipes.offered(SERVED):
            for each in recipe["sets"]:
                with self.subTest(recipe=recipe["name"], check=each["name"]):
                    self.assertIsNotNone(router.chosen(*filter(None, (each["model"], each["effort"]))))
                    self.assertIn(each["name"], (lens.SCOPE, *lens.OFFERED))
                    terms = lens.Terms(*(each[name] for name in lens.Terms._fields))
                    said = [str(part) for item in terms.kept().items() for part in item]
                    self.assertEqual(lens.said_terms([lens.ONCE, *said[2:]] if terms.once else said), terms)

    def test_the_settings_are_given_them_and_nothing_is_written(self):
        scene = Scene(self)
        _, said = scene.by_hand("reviewer")
        self.assertEqual((said["recipe"], [each["name"] for each in said["recipes"]]), ("recipes", list(words.RECIPES)))
        self.assertEqual(
            said["recipes"][0]["needs"], "not available · the router does not offer Astra"
        )  # no router is there
        self.assertFalse((scene.where / machine.REVIEWER).exists())


if __name__ == "__main__":
    unittest.main()
