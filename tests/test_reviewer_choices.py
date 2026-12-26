"""What the settings pane is given to show: who reviews now, and every model that could, the person's own Claude models
first and then their router's, each with who pays for it, who gets the code and how hard it may be told to think."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import contextlib
import io
import json
import os
import unittest
from unittest import mock

from routed import CLAUDE, FIT, MODEL, TOKEN, Router, priced
from scene import Scene

from frameloop import __main__ as command
from frameloop import lens, machine, router, words

OWN = ["opus", "sonnet", "fable", None]  # the last is the session's own model
SERVED = [{"id": name, "training": "endpoint"} for name in (MODEL, CLAUDE)]


class ReviewerChoicesTests(unittest.TestCase):
    def shown(self, scene):
        """What the verb answers with no words, asked in this process, where a stand-in router can be."""
        out, back = io.StringIO(), os.getcwd()
        self.addCleanup(os.chdir, back)
        os.chdir(scene.project)
        with contextlib.redirect_stdout(out):
            self.assertEqual(command.main(["reviewer"]), 0)
        os.chdir(back)
        return json.loads(out.getvalue())

    def test_the_persons_own_models_come_first_and_then_their_routers(self):
        stand_in = Router(self, models=SERVED)
        said = self.shown(Scene(self))
        self.assertEqual([each["model"] for each in said["choices"]], [*OWN, MODEL, CLAUDE])
        self.assertEqual((said["said"], said["router"]), (words.reviewer_set(router.DEFAULT), None))
        self.assertIn(("/v1/models", TOKEN), stand_in.paths)
        self.assertEqual(stand_in.asked, [])  # looked at, and asked no review

    def test_each_choice_says_who_pays_and_who_gets_the_code(self):
        Router(self, models=SERVED)
        said = {each["model"]: each["said"] for each in self.shown(Scene(self))["choices"]}
        own = "code sent to Anthropic · on your Claude sign-in"
        self.assertEqual(said["opus"], f"opus · {own}")
        self.assertEqual(said[None], f"this session's own model · {own}")
        self.assertEqual(said[MODEL], f"{MODEL} · code sent to made-up · billed to your router's account")
        self.assertEqual(said[CLAUDE], f"{CLAUDE} · code sent to Anthropic · billed to your router's account")

    def test_the_pane_is_told_what_its_rows_are_called(self):
        said = self.shown(Scene(self))
        self.assertEqual((said["often"]["asked"], said["limited"], said["recipe"]), ("frequency", "limits", "recipes"))
        asks = {name: words.LENS_ASKS[name] for name in (lens.SCOPE, *lens.OFFERED)}
        self.assertEqual({each["name"]: each["asks"] for each in said["lenses"]}, asks)  # what each tab tells of it
        self.assertEqual(
            [each["asked"] for each in said["limits"]],
            ["input tokens per call", "output tokens per call", "cost per plan"],
        )

    def test_only_a_model_whose_price_bounds_a_call_can_be_held_to_money(self):
        price = {"input": 1, "output": 2}
        for prices, held in (([priced(MODEL, price), priced(CLAUDE, price, basis="endpoint")], [MODEL]), (None, [])):
            with self.subTest(prices=prices):
                Router(self, models=SERVED, prices=prices)
                said = self.shown(Scene(self))
                self.assertEqual([each["model"] for each in said["choices"] if each["priced"]], held)
                self.assertFalse(said["same"]["priced"])

    def test_each_choice_says_how_hard_it_may_be_told_to_think(self):
        Router(self, models=SERVED)
        efforts = {each["model"]: each["efforts"] for each in self.shown(Scene(self))["choices"]}
        self.assertEqual(efforts["opus"], ["low", "medium", "high", "xhigh", "max"])
        self.assertEqual(efforts[MODEL], list(router.EFFORTS))
        self.assertEqual(efforts[None], [])  # the session's own goes with it
        for model, each in efforts.items():
            for effort in each:
                self.assertIsNotNone(router.chosen(model, effort))

    def test_with_no_router_it_says_so_and_offers_their_own_models_alone(self):
        scene = Scene(self)
        machine.set_reviewer(scene.where, router.Named(MODEL, "high"))
        said = self.shown(scene)  # no file of a router's in this home
        self.assertEqual([each["model"] for each in said["choices"]], OWN)
        self.assertEqual(said["router"], words.routed("missing"))
        self.assertEqual(said["reviewer"], {"model": MODEL, "effort": "high"})  # and theirs still stands
        for why, more in (("unfit", {"health": {**FIT, "clientAuth": False}}), ("away", {"health": b"no JSON"})):
            with self.subTest(why=why):
                Router(self, models=SERVED, **more)
                said = self.shown(scene)
                self.assertEqual((len(said["choices"]), said["router"]), (len(OWN), words.routed(why)))

    def test_only_what_a_review_may_be_asked_of_is_offered(self):
        kinds = ("declared-training", "unknown", "made-up", None)
        kept_off = [{"id": f"openrouter/made-up/{n}", "training": kind} for n, kind in enumerate(kinds)]
        out_of_form = [{"id": "gpt-made-up", "training": "endpoint"}, {"id": 3, "training": "endpoint"}, "text", {}]
        Router(self, models=[*kept_off, *out_of_form, {"id": MODEL, "training": "provider-terms"}, SERVED[0]])
        self.assertEqual([each["model"] for each in self.shown(Scene(self))["choices"]], [*OWN, MODEL])

    def test_a_list_nobody_can_read_reads_as_a_router_away(self):
        for listed in (b"no JSON", b"[]", b'{"data": 3}'):
            with self.subTest(listed=listed):
                stand_in = Router(self)
                stand_in.listed = listed
                said = self.shown(Scene(self))
                self.assertEqual((len(said["choices"]), said["router"]), (len(OWN), words.routed("away")))
        Router(self)  # one that lists none
        self.assertEqual(self.shown(Scene(self))["router"], words.routed("failed"))
        with mock.patch.object(router, "unready", return_value=None):  # gone between the two looks
            stand_in.file.unlink()
            self.assertEqual(self.shown(Scene(self))["router"], words.routed("missing"))

    def test_a_token_the_router_does_not_take_is_told_with_what_to_do(self):
        stand_in = Router(self, models=SERVED)
        stand_in.token = "cd" * 32  # the file holds another: the router was set up again
        said = self.shown(Scene(self))
        self.assertEqual((len(said["choices"]), said["router"]), (len(OWN), words.routed("denied")))
        self.assertIn("installer", said["router"])

    def test_a_claude_model_they_chose_by_its_version_stands_among_them(self):
        scene = Scene(self)
        machine.set_reviewer(scene.where, router.Named("claude-made-up-1", "low"))
        self.assertEqual([each["model"] for each in self.shown(scene)["choices"]], ["claude-made-up-1", *OWN])


if __name__ == "__main__":
    unittest.main()
