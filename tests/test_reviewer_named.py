"""The person's own choice of who reviews: kept for the project by their own hand, counted from the next review in any
plan, and by nobody else's writing."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import time
import unittest
from unittest import mock

from reviewed import FINDS, KEEPS, planned, work
from routed import MODEL, Router
from scene import Scene, shown

from frameloop import machine, router, watch, words

NAMED = router.Named(MODEL, "high")
DEFAULT = router.DEFAULT
SECOND = "anthropic/claude-made-up"


def stands(named):
    """Who reviews, as the verb answers it."""
    return {"reviewer": named and named._asdict()}


class ReviewerNamedTests(unittest.TestCase):
    def now(self, scene):
        """Who reviews, as the verb with no words answers it."""
        code, said = scene.by_hand("reviewer")
        self.assertEqual(code, 0)
        return said["reviewer"]

    def test_the_persons_own_hand_names_a_model_and_brings_the_sessions_back(self):
        scene = Scene(self)
        self.assertEqual(self.now(scene), DEFAULT._asdict())
        self.assertEqual(
            scene.by_hand("reviewer", MODEL, "high"), (0, {**stands(NAMED), "said": words.reviewer_set(NAMED)})
        )
        self.assertEqual((machine.reviewer(scene.where), self.now(scene)), (NAMED, NAMED._asdict()))
        plain = router.Named(SECOND)
        self.assertEqual(scene.by_hand("reviewer", SECOND)[1], {**stands(plain), "said": words.reviewer_set(plain)})
        self.assertEqual(scene.by_hand("reviewer", "session"), (0, {**stands(None), "said": words.reviewer_set(None)}))
        self.assertEqual((machine.reviewer(scene.where), self.now(scene)), (None, None))
        self.assertIn("this session's own model", words.reviewer_set(None))

    def test_what_is_no_choice_is_refused_and_the_one_before_stands(self):
        scene = Scene(self)
        machine.set_reviewer(scene.where, NAMED)
        for said in (
            ["--resume"],
            ["large"],
            [f"{MODEL} high"],
            [MODEL, "hard"],
            [MODEL, "low", "more"],
            [f"a/{'b' * 128}"],
        ):
            with self.subTest(said=said):
                self.assertEqual(scene.by_hand("reviewer", *said), (2, words.usage()))
        self.assertEqual(scene.by_hand("reviewer", "session", "--given", "soon")[0], 2)
        self.assertEqual(machine.reviewer(scene.where), NAMED)

    def test_one_another_hand_wrote_never_counts_and_the_person_is_told(self):
        scene = Scene(self)
        scene.hook("SessionStart")
        (scene.where / machine.REVIEWER).write_text(router.written(NAMED), "utf-8")
        self.assertEqual(machine.reviewer(scene.where), DEFAULT)
        told = shown(scene.hook("UserPromptSubmit", prompt="Made up."))
        self.assertIn(words.foreign(machine.REVIEWER, words.when("since", "")), told)
        machine.set_reviewer(scene.where, NAMED)
        self.assertEqual(machine.reviewer(scene.where), NAMED)
        self.assertEqual(shown(scene.hook("UserPromptSubmit", prompt="Made up.")), "")  # their own is no news
        (scene.where / machine.REVIEWER).write_text(router.written(router.Named(SECOND)), "utf-8")
        self.assertEqual(machine.reviewer(scene.where), DEFAULT)

    def test_it_is_refused_inside_a_hook_and_while_a_call_is_out(self):
        scene = Scene(self)
        scene.hook("SessionStart")
        self.assertEqual(
            scene.by_hand("reviewer", MODEL, marked=True), (1, {**stands(DEFAULT), "said": words.in_hook("reviewer")})
        )
        scene.hook("PreToolUse", tool_name="Bash", tool_use_id="one", tool_input={"command": "true"})
        code, said = scene.by_hand("reviewer", MODEL, "high")
        self.assertEqual(
            (code, said["reviewer"], said["said"]),
            (1, stands(DEFAULT)["reviewer"], words.during_call("reviewer", "Bash")),
        )
        self.assertTrue(said["busy"])
        self.assertEqual(said["waits"], words.hand_waits("reviewer", f"{MODEL} at high", "Bash"))
        self.assertEqual(machine.reviewer(scene.where), DEFAULT)

    def test_an_answer_that_waited_never_undoes_a_newer_one(self):
        scene = Scene(self)
        scene.hook("SessionStart")
        before = time.time() - 60
        self.assertEqual(scene.by_hand("reviewer", MODEL, "high")[0], 0)
        code, said = scene.by_hand("reviewer", "session", "--given", str(before))
        self.assertEqual((code, said), (0, {**stands(NAMED), "said": words.reviewer_set(NAMED)}))
        self.assertEqual(machine.reviewer(scene.where), NAMED)
        self.assertEqual(scene.by_hand("switch", "on", "--given", str(before))[1]["switch"], "on")  # another answer

    def test_what_is_kept_in_no_form_names_nobody(self):
        for raw in (b"", b"[]", b'{"review": "large"}', b'{"review": {"model": "large"}}', b'{"other": {}}'):
            self.assertEqual(router.read(raw), DEFAULT)
        self.assertIsNone(router.read(router.written(None).encode()))
        self.assertEqual(router.read(router.written(NAMED).encode()), NAMED)
        more = json.dumps({**json.loads(router.written(NAMED)), "security": {"model": SECOND}})  # a later check's own
        self.assertEqual(router.read(more.encode()), NAMED)

    def test_outside_a_project_there_is_none_to_name(self):
        scene = Scene(self)
        for said in ([], [MODEL]):
            self.assertEqual(
                scene.by_hand("reviewer", *said, cwd=scene.outside), (1, {**stands(None), "said": words.NOT_GIT})
            )

    def test_one_named_counts_from_the_next_review_in_a_plan_already_open(self):
        scene = planned(self)
        router_ = Router(self)
        work(scene, KEEPS, "notes = [2]\n")
        scene.hook("Stop", stop_hook_active=False)
        self.assertEqual((len(scene.calls()), len(router_.asked)), (1, 0))  # the plan began with Claude
        machine.set_reviewer(scene.where, NAMED)
        scene.hook("UserPromptSubmit", prompt="Made up.")
        work(scene, FINDS, "found = 1\n")
        scene.hook("Stop", stop_hook_active=False)
        self.assertEqual((len(scene.calls()), len(router_.asked)), (1, 3))  # the step, then the two as the plan ends
        self.assertEqual({asked[2]["model"] for asked in router_.asked}, {MODEL})

    def test_one_named_while_a_turns_end_reviews_counts_from_its_next_step(self):
        scene = planned(self)
        router_ = Router(self)
        work(scene, KEEPS, "notes = [2]\n")
        work(scene, FINDS, "found = 1\n")
        real, made = watch.kept, []

        def kept(where, names, *more, **others):
            done = real(where, names, *more, **others)
            if any(name.startswith(f"{machine.REVIEWS}/") for name in names) and not made:
                made.append(machine.set_reviewer(where, NAMED))  # the person's own, as the first review is kept
            return done

        with mock.patch.object(watch, "kept", kept):
            scene.hook("Stop", stop_hook_active=False)
        self.assertEqual((len(scene.calls()), len(router_.asked)), (1, 3))  # the next step, and then the two as the plan ends


if __name__ == "__main__":
    unittest.main()
