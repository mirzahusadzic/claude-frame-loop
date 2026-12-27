"""Who reviews where the person chose nothing, and a Claude model of their own sign-in they chose: asked by the
`claude` command, never by a router, and answered by the session's own model where their sign-in lacks the one asked."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import time
import unittest

from reviewed import KEEPS, ends, planned, work
from routed import MODEL, Router
from scene import Scene
from test_review_turn import ROWS, Asked, value

from frameloop import machine, review, router, words

DEFAULT = router.Named("opus", "medium")
SESSION = {"model": "a-session-model", "effort": {"level": "high"}}
GONE = {"is_error": True, "exit": 1, "api_error_status": 404}


def named(call):
    """The model and the effort one call to Claude names."""
    return tuple(value(call["argv"], flag) for flag in ("--model", "--effort"))


class ReviewerDefaultTests(Asked):
    def after(self, *said):
        """A step done in a new plan once the person chose `said`, if anything: what each call to Claude names, and
        what the router was asked."""
        scene, stand_in = planned(self), Router(self)
        if said:
            self.assertEqual(scene.by_hand("reviewer", *said)[0], 0)
        work(scene, KEEPS, "notes = [2]\n")
        ends(scene, **SESSION)
        return [named(call) for call in scene.calls()], len(stand_in.asked)

    def chosen(self, *answers, who=("a-session-model", "high"), named_=DEFAULT, seconds=600):
        """A step's review with a Claude model chosen: what each call names, the record given back, and what it took."""
        scene = self.scene
        asked = review.Step(self.plan, KEEPS, "made-up", ROWS)
        (scene.where / review.name_of(asked)).unlink(missing_ok=True)
        (scene.outside / "calls.jsonl").unlink(missing_ok=True)
        scene.fakes(claude={"reviews": list(answers)})
        until = time.monotonic() + seconds
        held, why, took = review.step(scene.project, scene.where, self.held, self.cid, asked, who, until, named_)
        self.assertIsNone(why)
        return [named(call) for call in scene.calls()], held, took

    def test_opus_at_medium_reviews_until_the_person_chooses(self):
        self.assertEqual(self.after(), ([("opus", "medium")], 0))
        self.assertEqual(machine.reviewer(Scene(self).where), DEFAULT)

    def test_the_sessions_own_model_reviews_only_where_they_chose_it(self):
        self.assertEqual(self.after("session"), ([("a-session-model", "high")], 0))

    def test_a_claude_model_they_chose_is_asked_by_their_own_sign_in(self):
        self.assertEqual(self.after("sonnet", "low"), ([("sonnet", "low")], 0))
        self.assertEqual(self.after("claude-made-up-1"), ([("claude-made-up-1", None)], 0))  # its effort left to it
        self.assertEqual(self.after(MODEL), ([], 1))  # and one of the router's by the router, as before

    def test_a_choice_another_hand_wrote_leaves_the_default(self):
        for text in (router.written(None), router.written(router.Named("sonnet")), "[]"):
            scene = Scene(self)
            scene.hook("SessionStart")
            (scene.where / machine.REVIEWER).write_text(text, "utf-8")
            self.assertEqual(machine.reviewer(scene.where), DEFAULT)

    def test_a_sign_in_without_the_model_is_answered_by_the_sessions_own(self):
        calls, held, took = self.chosen(GONE, "yes")
        self.assertEqual(calls, [("opus", "medium"), ("a-session-model", "high")])
        self.assertEqual((held["why"], held["model"], held["effort"]), (None, "a-session-model", "high"))
        self.assertEqual((held["instead"], took[0]), (("opus", words.UNSERVED), 2))
        self.assertNotIn("instead", review.kept(self.scene.where, self.plan, "made-up"))
        calls = self.chosen(GONE, {"exit": 1}, "yes")[0]  # and that one is asked twice at most, as it always was
        self.assertEqual(calls, [("opus", "medium"), ("a-session-model", "high"), ("a-session-model", "high")])
        calls, held, _ = self.chosen(GONE, GONE, "yes")
        self.assertEqual((calls[-1], held["why"]), ((None, "high"), None))
        calls, held, _ = self.chosen(GONE, "yes", who=("opus", "high"))  # the session's own is the very one
        self.assertEqual((calls, "instead" in held), ([("opus", "medium"), (None, "medium")], False))

    def test_one_that_fails_is_asked_once_more_and_no_other_in_its_place(self):
        calls, held, took = self.chosen({"exit": 1}, {"exit": 1}, "yes")
        self.assertEqual((calls, took[0]), ([("opus", "medium")] * 2, 2))
        self.assertEqual((held["why"], "instead" in held), (words.REVIEW_SILENT, False))

    def test_a_claude_model_is_taken_by_its_name_with_an_effort_it_has(self):
        scene = Scene(self)
        for model in ("opus", "sonnet", "fable", "haiku", "claude-opus-5-6"):
            for effort in ((), ("low",), ("medium",), ("high",), ("xhigh",), ("max",)):
                with self.subTest(model=model, effort=effort):
                    self.assertEqual(router.chosen(model, *effort), router.Named(model, *effort))
        for said in (["opus", "none"], ["opus", "minimal"], ["claude-"], ["claude"], ["Claude-opus"], ["opus[1m]"]):
            self.assertEqual(scene.by_hand("reviewer", *said), (2, words.usage()))
        said = scene.by_hand("reviewer", "sonnet", "low")[1]["said"]
        self.assertEqual(said, words.REVIEWER_SET.format(who="Sonnet at low"))  # the router gets nothing of theirs
        self.assertIn("code sent to made-up", words.reviewer_set(router.Named(MODEL)))


if __name__ == "__main__":
    unittest.main()
