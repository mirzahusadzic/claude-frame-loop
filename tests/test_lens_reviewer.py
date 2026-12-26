"""A reviewer of its own for a lens: chosen by the person's own hand beside Scope's, asked in a call of its own that no
other lens pays for, and never stood in for where it gives no answer."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import time
import unittest
from unittest import mock

from reviewed import KEEPS, LISTED, SORTED, answers, ends, planned, states, work
from routed import MODEL, SERVED, Router, ended, message, verdicts
from scene import Scene, told_rows
from test_review_turn import ROWS, Asked, value

from frameloop import lens, machine, review, router, screen, words

FIRST, SECOND, THIRD = lens.OFFERED
SCOPE = lens.SCOPE
DEFAULT = router.DEFAULT
NAMED = router.Named(MODEL, "high")
OTHER = router.Named("sonnet", "low")
SENTENCE = "The list is read again for each note."
FOUND = {"lines": [1], "sentence": SENTENCE}
SAID = f"«{SENTENCE}» · keep.py:1"
WHO = f"{MODEL} at high"
THEIRS = ((lens.Own(OTHER), (FIRST,)),)  # the first lens asked of a reviewer of its own


def finds(name):
    """What the stand-in router answers a request with where `name` finds something, and each other lens nothing."""

    def answer(given):
        said = json.loads(verdicts(given))
        said["lenses"][name] = FOUND
        return ended("completed", output=[message(json.dumps(said))])

    return answer


class LensChosenTests(unittest.TestCase):
    """What the person's own hand keeps for each lens."""

    def by(self, scene):
        return machine.reviewers(scene.where)

    def test_a_lens_reviews_as_scope_does_until_the_person_gives_it_one(self):
        scene = Scene(self)
        self.assertEqual(self.by(scene), {router.ROLE: DEFAULT})
        code, said = scene.by_hand("reviewer", FIRST, MODEL, "high")
        self.assertEqual(
            (code, said),
            (0, {"lens": FIRST, "reviewer": NAMED._asdict(), "once": False, "said": words.reviewer_set(NAMED, FIRST)}),
        )
        self.assertTrue(said["said"].startswith(f"frame-loop: reviewer · {FIRST} · {WHO} · code sent to made-up"), said)
        self.assertEqual(self.by(scene), {router.ROLE: DEFAULT, FIRST: NAMED})
        self.assertEqual(machine.reviewer(scene.where), DEFAULT)  # Scope's stands as it was

    def test_each_choice_stands_while_another_is_made(self):
        scene = Scene(self)
        for said in ([FIRST, MODEL, "high"], ["sonnet", "low"], [SECOND, "session"]):
            self.assertEqual(scene.by_hand("reviewer", *said)[0], 0)
        self.assertEqual(self.by(scene), {router.ROLE: OTHER, FIRST: NAMED, SECOND: None})
        code, said = scene.by_hand("reviewer", FIRST, "scope")
        self.assertEqual((code, said["reviewer"]), (0, "scope"))
        self.assertEqual(said["said"], f"frame-loop: reviewer · {FIRST} · same as Scope")
        self.assertEqual(self.by(scene), {router.ROLE: OTHER, SECOND: None})

    def test_the_settings_are_given_each_lens_with_who_reviews_it(self):
        scene = Scene(self)
        scene.by_hand("reviewer", SECOND, "claude-made-up", "low")
        code, said = scene.by_hand("reviewer")
        self.assertEqual(code, 0)
        given = [(each["name"], each["reviewer"], each["who"]) for each in said["lenses"]]
        named = router.Named("claude-made-up", "low")
        self.assertEqual(
            given,
            [
                (SCOPE, DEFAULT._asdict(), "opus at medium"),
                (FIRST, "scope", "same as Scope"),
                (SECOND, named._asdict(), "claude-made-up at low"),
                (THIRD, "scope", "same as Scope"),
            ],
        )
        self.assertEqual(
            [each["said"] for each in said["lenses"]][:2], [said["said"], words.reviewer_set("scope", FIRST)]
        )
        same = {
            "model": "scope",
            "who": "same as Scope",
            "costs": "reviewed together with Scope, in one call",
            "said": "same as Scope · reviewed together with Scope, in one call",
            "efforts": [],
        }
        self.assertEqual((said["same"], said["at"]), ({**same, "priced": False}, "{model} at {effort}"))
        self.assertIn("claude-made-up", [each["model"] for each in said["choices"]])  # one of theirs is always offered

    def test_what_is_no_choice_for_a_lens_is_refused(self):
        scene = Scene(self)
        machine.set_reviewer(scene.where, NAMED, name=FIRST)
        for said in ([FIRST], [FIRST, "large"], [FIRST, MODEL, "hard"], ["scope"], ["taste", MODEL], [FIRST, SECOND]):
            with self.subTest(said=said):
                self.assertEqual(scene.by_hand("reviewer", *said), (2, words.usage()))
        self.assertEqual(scene.by_hand("reviewer", FIRST, "scope", marked=True)[0], 1)  # inside a hook
        self.assertEqual(self.by(scene), {router.ROLE: DEFAULT, FIRST: NAMED})

    def test_one_another_hand_wrote_never_counts(self):
        scene = Scene(self)
        scene.hook("SessionStart")
        (scene.where / machine.REVIEWER).write_text(router.written(DEFAULT, {FIRST: NAMED}), "utf-8")
        self.assertEqual(self.by(scene), {router.ROLE: DEFAULT})
        self.assertEqual(scene.by_hand("reviewer", SECOND, "sonnet", "low")[0], 0)
        self.assertEqual(self.by(scene), {router.ROLE: DEFAULT, SECOND: OTHER})  # nor is it taken on by theirs

    def test_a_choice_in_no_form_is_none(self):
        held = {router.ROLE: None, FIRST: {"model": "large"}, SECOND: "opus", THIRD: OTHER._asdict()}
        self.assertEqual(router.choices(json.dumps(held).encode()), {router.ROLE: None, THIRD: OTHER})
        self.assertEqual(router.choices(b"[]"), {router.ROLE: DEFAULT})

    def test_an_answer_that_waited_gives_way_only_to_a_newer_one_for_the_same_lens(self):
        scene = Scene(self)
        scene.hook("SessionStart")
        before = str(time.time() - 60)
        self.assertEqual(scene.by_hand("reviewer", "sonnet", "low")[0], 0)
        self.assertEqual(scene.by_hand("reviewer", SECOND, "sonnet", "low")[0], 0)
        self.assertEqual(scene.by_hand("reviewer", FIRST, MODEL, "high", "--given", before)[0], 0)
        self.assertEqual(self.by(scene), {router.ROLE: OTHER, FIRST: NAMED, SECOND: OTHER})
        code, said = scene.by_hand("reviewer", SECOND, "scope", "--given", before)
        self.assertEqual((code, said["lens"], said["reviewer"]), (0, SECOND, OTHER._asdict()))  # theirs since stands
        self.assertEqual(self.by(scene)[SECOND], OTHER)

    def test_one_given_while_a_call_is_out_waits_under_its_own_name(self):
        scene = Scene(self)
        scene.hook("SessionStart")
        scene.hook("PreToolUse", tool_name="Bash", tool_use_id="one", tool_input={"command": "true"})
        code, said = scene.by_hand("reviewer", FIRST, MODEL, "high")
        self.assertEqual((code, said["busy"], said["reviewer"]), (1, True, "scope"))
        self.assertEqual(said["waits"], words.hand_waits("reviewer", f"{FIRST} · {WHO}", "Bash"))


class LensAskedTests(unittest.TestCase):
    """The calls a finished step makes, and what the person reads of them."""

    def scene(self, *names, **by):
        """A plan approved with these lenses ticked, each of `by` with a reviewer of its own."""
        scene = planned(self)
        machine.set_lenses(scene.where, scene.framed()["claims"][0]["plan"], names, ())
        for name, named in by.items():
            machine.set_reviewer(scene.where, named, name=name)
        return scene

    def done(self, scene, *replies, **more):
        """The step done: what Claude was sent, what the router was, and the block with its columns taken together."""
        stand_in = Router(self, *replies, **more)
        work(scene, KEEPS, "notes = []\n")
        out, block = ends(scene)
        self.out = out
        calls = scene.calls()
        self.models = [value(call["argv"], "--model") for call in calls]
        routed = [json.loads(each[2]["input"]) for each in stand_in.asked]
        return [json.loads(call["stdin"]) for call in calls], routed, told_rows(block)

    def ids(self, sent):
        return [each["id"] for each in sent.get("lenses", ())]

    def held(self, scene):
        (path,) = (scene.where / machine.REVIEWS).glob("*/*.json")
        return json.loads(path.read_text("utf-8"))

    def test_a_lens_with_its_own_reviewer_is_asked_in_a_call_of_its_own(self):
        scene = self.scene(SCOPE, FIRST, SECOND, **{FIRST: NAMED})
        claude, routed, block = self.done(scene, finds(FIRST))
        self.assertEqual([self.ids(each) for each in claude], [[SECOND]])  # what goes as Scope goes with the rows
        self.assertEqual([self.ids(each) for each in routed], [[FIRST]])
        self.assertNotIn("items", routed[0])
        self.assertEqual(routed[0]["context"], [SORTED, LISTED])
        self.assertEqual(routed[0]["patch"], claude[0]["patch"])
        self.assertIn(f"◦ {FIRST} {SAID} · {WHO}", block)
        self.assertIn(f"◦ {SECOND} nothing found in this change", block)
        self.assertIn("2 model calls", block[0])
        self.assertEqual(states(scene)[KEEPS], "fulfilled")

    def test_lenses_with_one_reviewer_share_a_call_and_another_makes_one_more(self):
        scene = self.scene(SCOPE, FIRST, SECOND, THIRD, **{FIRST: NAMED, SECOND: OTHER, THIRD: NAMED})
        claude, routed, _ = self.done(scene)
        self.assertEqual([self.ids(each) for each in claude], [[], [SECOND]])
        self.assertEqual(self.models, ["opus", "sonnet"])
        self.assertEqual([self.ids(each) for each in routed], [[FIRST, THIRD]])

    def test_a_lens_given_the_reviewer_scope_has_goes_with_the_rows(self):
        scene = self.scene(SCOPE, FIRST, **{FIRST: DEFAULT})
        claude, routed, block = self.done(scene)
        self.assertEqual(([self.ids(each) for each in claude], routed), ([[FIRST]], []))
        self.assertIn(f"◦ {FIRST} nothing found in this change", block)

    def test_a_reviewer_of_its_own_that_gives_no_answer_is_told_and_nobody_stands_in(self):
        for why, replies, more in (
            (words.routed("missing"), (), {"held": None}),
            (words.REVIEW_UNANSWERED, (ended("completed", output=[message("{}")]),), {}),
        ):
            with self.subTest(why=why):
                scene = self.scene(SCOPE, FIRST, **{FIRST: NAMED})
                claude, _, block = self.done(scene, *replies, **more)
                self.assertEqual([self.ids(each) for each in claude], [[]])  # the rows alone, and no call for the lens
                self.assertIn(f"◦ {FIRST} not reviewed · {why} · {WHO}", block)
                self.assertEqual(states(scene)[KEEPS], "fulfilled")
                self.assertNotEqual(self.out.get("decision"), "block")

    def test_a_claude_model_their_account_lacks_is_not_stood_in_for_either(self):
        scene = self.scene(SCOPE, FIRST, **{FIRST: OTHER})
        gone = {"is_error": True, "exit": 1, "api_error_status": 404}
        answers(scene, "yes", gone)
        _, _, block = self.done(scene)
        self.assertEqual(self.models, ["opus", "sonnet"])
        self.assertIn(f"◦ {FIRST} not reviewed · {words.UNSERVED} · sonnet at low", block)

    def test_a_lens_answers_though_the_review_of_the_rows_failed(self):
        scene = self.scene(SCOPE, FIRST, **{FIRST: NAMED})
        answers(scene, {"is_error": True, "exit": 1})
        _, _, block = self.done(scene, finds(FIRST))
        self.assertIn(f"◦ {FIRST} {SAID} · {WHO}", block)
        self.assertEqual(states(scene)[KEEPS], "unreviewed")

    def test_with_scope_off_only_the_reviewer_of_its_own_is_asked(self):
        scene = self.scene(FIRST, **{FIRST: NAMED})
        machine.set_reviewer(scene.where, OTHER)
        claude, routed, block = self.done(scene)
        self.assertEqual((claude, [self.ids(each) for each in routed]), ([], [[FIRST]]))
        self.assertIn(f"◦ {FIRST} nothing found in this change · {WHO}", block)
        self.assertNotIn("reviewer · sonnet at low", block)  # it was asked nothing

    def test_the_sessions_own_model_may_review_a_lens(self):
        scene = self.scene(SCOPE, FIRST, **{FIRST: None})
        work(scene, KEEPS, "notes = []\n")
        _, block = ends(scene, model="a-session-model", effort={"level": "high"})
        self.assertEqual([value(call["argv"], "--model") for call in scene.calls()], ["opus", "a-session-model"])
        self.assertIn(f"nothing found in this change · {words.reviewer(None)}", block)

    def test_the_record_keeps_who_answered_the_lens_and_what_both_calls_took(self):
        scene = self.scene(SCOPE, FIRST, **{FIRST: NAMED})
        self.done(scene, finds(FIRST))
        held = self.held(scene)
        self.assertEqual((held["model"], held["tries"], sum(held["tokens"].values())), ("opus", 2, 220))
        self.assertEqual(round(held["cost_usd"], 4), 0.03)
        said = held["lenses"][FIRST]
        self.assertEqual(said["by"], {"model": MODEL, "effort": "high", "served": SERVED})
        self.assertEqual((said["sentence"], said["at"]), (SENTENCE, ["keep.py:1"]))

    def test_the_picker_is_given_who_reviews_each_lens_and_which_makes_a_call_more(self):
        scene = self.scene(SCOPE, **{FIRST: NAMED, SECOND: DEFAULT})
        kept = sorted((scene.where / "proposals").glob("*.json"))[0].stem
        lenses = [each for each in scene.by_hand("show", kept)[1]["lenses"] if "by" in each]
        same = "same as Scope"
        said = {SCOPE: words.lens_reviewer(DEFAULT), FIRST: words.lens_reviewer(NAMED), SECOND: same, THIRD: same}
        self.assertEqual({each["name"]: each["by"] for each in lenses}, said)
        self.assertEqual([each["name"] for each in lenses if each["apart"]], [FIRST])


class LensTimeTests(Asked):
    """What a call that could not be made, or was told no price, leaves of a step's review."""

    def made(self, scope, seconds=600, apart=THEIRS, rows=ROWS):
        asked = review.Step(self.plan, KEEPS, "made-up", ROWS, scope=scope, shown=rows, apart=apart)
        until = time.monotonic() + seconds
        who, scene = ("a-session-model", "low"), self.scene
        (scene.where / review.name_of(asked)).unlink(missing_ok=True)
        (scene.outside / "calls.jsonl").unlink(missing_ok=True)
        return review.step(scene.project, scene.where, self.held, self.cid, asked, who, until)

    def test_a_lens_asked_alone_with_no_time_left_is_owed(self):
        self.scene.fakes(claude={"reviews": ["yes"]})
        self.assertEqual(self.made(False, seconds=0), (None, words.NO_TIME, (0, 0)))
        self.assertEqual(self.scene.calls(), [])

    def test_the_rows_stand_where_no_time_is_left_for_the_lens(self):
        self.scene.fakes(claude={"reviews": ["yes"]})
        real = review._asked

        def late(where, asked, who, deadline, named=None, alone=False, *more):
            return real(where, asked, who, time.monotonic() if alone else deadline, named, alone, *more)

        with mock.patch.object(review, "_asked", late):
            held, why, took = self.made(True)
        self.assertEqual(([row["verdict"] for row in held["rows"]], why, took[0]), (["yes", "yes"], None, 1))
        self.assertEqual(held["lenses"][FIRST]["why"], words.NO_TIME)

    def test_a_price_one_call_was_not_told_leaves_the_whole_unknown(self):
        whole = {"structured_output": {"lenses": {FIRST: {"lines": [], "sentence": ""}}}}
        self.scene.fakes(claude={"reviews": ["yes", whole]})
        held = self.made(True)[0]
        self.assertEqual((held["cost_usd"], held["tries"]), (None, 2))

    def test_a_secret_in_what_was_asked_for_keeps_that_call_from_being_made(self):
        self.scene.fakes(claude={"reviews": ["yes"]})
        key = "AKIA" + "ABCDEFGHIJKLMNOP"
        held = self.made(True, rows=(f"Its key is {key}.",))[0]
        self.assertEqual(len(self.scene.calls()), 1)
        self.assertEqual(held["lenses"][FIRST]["why"], words.secret(screen.secret_in(key)))
        self.assertEqual([row["verdict"] for row in held["rows"]], ["yes", "yes"])


if __name__ == "__main__":
    unittest.main()
