"""What the person reads about who reviews: the report at a turn's end names the model they chose, and says why another
answered in its place; and the picker and the bare command are given its name. The default is never told."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import unittest

from reviewed import FINDS, KEEPS, answers, ends, planned, work
from routed import MODEL, Router
from scene import Scene

from frameloop import machine, router, words

NAMED = router.Named(MODEL, "high")
SERVED = "a-made-up-model"  # who the stand-in `claude` says answered
GONE = {"is_error": True, "exit": 1, "api_error_status": 404}
ON = "set in /frame-loop settings"  # where they pick another, last
CHOSEN = "the provider the router selects"


def told(shown):
    """The lines of a turn's end that say who reviewed."""
    return [line for line in shown.split("\n") if line.startswith("  reviewer · ")]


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
        self.assertEqual(told(shown), [f"  reviewer · {MODEL} at high"])  # one line for both steps
        self.assertEqual(len(self.router.asked), 2)
        self.assertEqual(told(self.after(KEEPS, named=router.Named("sonnet"))), ["  reviewer · sonnet"])
        self.assertEqual(told(self.after(KEEPS, named=None)), ["  reviewer · this session's own model"])

    def test_the_default_is_not_told(self):
        shown = self.after(KEEPS, named=router.DEFAULT)
        self.assertIn("1 model call", shown)
        self.assertEqual(told(shown), [])

    def test_the_report_says_why_claude_reviewed_in_place_of_theirs(self):
        shown = self.after(KEEPS, stand_in=[(401, {"error": {"code": "made_up"}})])
        why = words.routed("refused", "401 made_up")
        self.assertEqual(told(shown), [f"  reviewer · {SERVED} in place of {MODEL} · {why} · {ON}"])
        shown = self.after(KEEPS, named=router.DEFAULT, claude=(GONE, "yes"))  # their sign-in has no Opus
        self.assertEqual(told(shown), [f"  reviewer · {SERVED} in place of opus · {words.UNSERVED} · {ON}"])

    def test_each_reviewer_of_a_turn_has_its_line(self):
        shown = self.after(KEEPS, FINDS, stand_in=["yes", (401, {"error": {"code": "made_up"}})])
        why = words.routed("refused", "401 made_up")
        self.assertEqual(
            told(shown), [f"  reviewer · {MODEL} at high", f"  reviewer · {SERVED} in place of {MODEL} · {why} · {ON}"]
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

    def test_a_step_nobody_could_review_names_no_reviewer(self):
        shown = self.after(KEEPS, stand_in=[(401, {"error": {"code": "made_up"}})], claude=({"exit": 1}, {"exit": 1}))
        self.assertIn(words.REVIEW_SILENT, shown)
        self.assertEqual(told(shown), [])

    def test_with_the_turn_held_open_the_line_stands_before_claude_goes_on(self):
        shown = self.after(KEEPS, stand_in=["no"]).split("\n")
        self.assertEqual(shown[-2:], [f"  reviewer · {MODEL} at high", words.BLOCK_GOES_ON])

    def test_the_picker_and_the_bare_command_are_given_the_one_they_chose(self):
        scene = Scene(self)
        scene.hook("SessionStart")
        self.assertIsNone(scene.by_hand("line", "s1")[1]["reviewer"])
        for named in (NAMED, router.Named("sonnet"), None):
            machine.set_reviewer(scene.where, named)
            self.assertEqual(scene.by_hand("line", "s1")[1]["reviewer"], words.reviewer_offered(named))
        planned_ = planned(self)
        ident = max(int(path.stem) for path in (planned_.where / "proposals").glob("*.json"))
        self.assertIsNone(planned_.by_hand("show", str(ident))[1]["reviewer"])
        machine.set_reviewer(planned_.where, NAMED)
        said = planned_.by_hand("show", str(ident))[1]["reviewer"]
        self.assertEqual(said, f"{MODEL} at high · code sent to made-up · billed to your router's account")
        self.assertNotIn(
            "reviewer", json.dumps(planned_.by_hand("show", str(ident))[1]["proposal"])
        )  # none of its bytes


if __name__ == "__main__":
    unittest.main()
