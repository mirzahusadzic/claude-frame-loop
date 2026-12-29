"""A reviewer is written as a name, «Sonnet at medium», wherever the person reads it, and /frame-loop names who reviews
and no more: who gets the code and who is billed stand where they choose it, in the settings."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

from routed import MODEL
from scene import Scene

from frameloop import machine, router, words

NAMED = router.Named("sonnet", "medium")


class ReviewerNamesTests(unittest.TestCase):
    def setUp(self):
        self.scene = Scene(self)
        self.scene.hook("SessionStart")

    def test_a_model_a_word_names_has_a_capital_and_any_other_stands_as_it_is_served(self):
        for named, said in (
            (NAMED, "Sonnet at medium"),
            (router.Named("opus"), "Opus"),
            (router.Named("claude-opus-5-6", "high"), "claude-opus-5-6 at high"),
            (router.Named(MODEL, "low"), f"{MODEL} at low"),
        ):
            with self.subTest(said=said):
                self.assertEqual(words.reviewer(named), said)
                self.assertTrue(words.reviewer_offered(named).startswith(f"{said} · code sent to "))
        self.assertEqual(words.lens_reviewer(NAMED), "Sonnet · code sent to Anthropic")
        self.assertEqual(words.lens_reviewer(router.Named("openrouter/made-up/large")), "large · code sent to made-up")

    def test_the_report_names_it_so(self):
        self.assertEqual(words.reviewed_by({"why": None, "served": None}, NAMED), "Sonnet at medium")
        self.assertEqual(words.reviewed_by({"why": None, "served": None}, router.DEFAULT), "Opus at medium")
        stood_in = {"why": None, "served": "claude-made-up", "instead": ("opus", words.UNSERVED)}
        self.assertIn("claude-made-up in place of Opus · ", words.reviewed_by(stood_in, router.DEFAULT))

    def test_the_settings_offer_it_so_with_who_gets_the_code(self):
        said = self.scene.by_hand("reviewer")[1]
        shown = {each["model"]: (each["who"], each["costs"]) for each in said["choices"] if each["model"]}
        own = "code sent to Anthropic · on your Claude sign-in"
        self.assertEqual(shown["sonnet"], ("Sonnet", own))
        self.assertEqual(shown["opus"], ("Opus", own))

    def test_the_bare_command_names_the_reviewer_and_no_more(self):
        machine.set_reviewer(self.scene.where, NAMED)
        told = self.scene.by_hand("line", "s1")[1]["reviewers"]
        self.assertEqual(told, [{"lenses": [], "said": "Sonnet at medium"}])

    def test_a_name_typed_as_it_reads_is_taken_and_kept_as_the_command_takes_it(self):
        for typed in ("Sonnet", "SONNET", "sonnet"):
            with self.subTest(typed=typed):
                code, said = self.scene.by_hand("reviewer", typed, "medium")
                self.assertEqual(
                    (code, said["reviewer"], said["said"]),
                    (0, NAMED._asdict(), "frame-loop: reviewer · Sonnet at medium"),
                )
                self.assertEqual(machine.reviewer(self.scene.where), NAMED)


if __name__ == "__main__":
    unittest.main()
