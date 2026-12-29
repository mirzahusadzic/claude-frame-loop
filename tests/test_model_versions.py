"""A Claude model of the person's sign-in stands with its version wherever a reviewer is named, as «Opus 5.6». Claude
Code tells which that is in the list of its models it gives whoever starts it, so no model is asked for it, nothing of
the project goes out with it, and an answer that did not come changes nothing."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import os
import unittest
from unittest import mock

from routed import CLAUDE, MODEL
from scene import Scene

from frameloop import lens, machine, models, review, router, words

NOW = {
    "opus": "claude-opus-5-6",
    "sonnet": "claude-sonnet-5-6",
    "fable": "claude-fable-5-2",
    "haiku": "claude-haiku-5-5",
}
OPUS = router.Named("opus", "medium")


class ModelVersionsTests(unittest.TestCase):
    def setUp(self):
        self.scene = Scene(self)
        self.addCleanup(self.empty)

    def empty(self):
        """The home is every test's: none of the others finds a version kept."""
        (models.root() / models.FILE).unlink(missing_ok=True)

    def told(self, **claude):
        self.scene.fakes(claude)
        return self.scene.by_hand("models")

    def test_claude_code_is_asked_for_its_list_alone_and_no_model_runs(self):
        self.assertEqual(self.told(), (0, {"changed": True}))
        self.assertEqual(models.known(), NOW)
        self.assertEqual(self.told(), (0, {"changed": False}))  # the same as was kept
        asked = [json.loads(line) for line in (self.scene.outside / "calls.jsonl.models").read_text().splitlines()]
        self.assertEqual(self.scene.calls(), [])  # a review is a call of its own
        self.assertEqual(json.loads(asked[0]["stdin"])["request"], {"subtype": "initialize"})  # and nothing after it
        self.assertEqual(asked[0]["argv"], ["-p", *models.STREAMS, *review.APART])
        self.assertEqual(os.path.basename(asked[0]["cwd"]), review.RUNS_IN)
        for apart in ("--safe-mode", "--no-session-persistence", "--strict-mcp-config"):
            self.assertIn(apart, review.APART)

    def test_each_place_that_names_a_reviewer_shows_it(self):
        self.told()
        said = self.scene.by_hand("reviewer")[1]
        self.assertEqual(said["said"], "frame-loop: reviewer · Opus 5.6 at medium")
        who = {each["model"]: each["who"] for each in said["choices"]}
        shown = ("Opus 5.6", "Sonnet 5.6", "Fable 5.2", "this session's own model")
        self.assertEqual(tuple(who[name] for name in ("opus", "sonnet", "fable", None)), shown)
        self.assertTrue(all(each["said"].startswith(each["who"]) for each in said["choices"]))
        code, said = self.scene.by_hand("reviewer", "sonnet", "high")
        self.assertEqual((code, said["said"]), (0, "frame-loop: reviewer · Sonnet 5.6 at high"))
        self.assertEqual(machine.reviewer(self.scene.where), router.Named("sonnet", "high"))  # kept by its name
        self.scene.hook("SessionStart")
        self.assertEqual(
            self.scene.by_hand("line", "s1")[1]["reviewers"], [{"lenses": [], "said": "Sonnet 5.6 at high"}]
        )
        self.assertEqual(words.lens_reviewer(OPUS), "Opus 5.6 · code sent to Anthropic")
        self.assertEqual(words.lens_details(OPUS)[0], "Opus 5.6 at medium")

    def test_one_named_by_its_whole_id_and_one_of_the_routers_stand_as_they_were_named(self):
        self.told()
        for named in (
            router.Named("claude-opus-5-6", "high"),
            router.Named(MODEL, "high"),
            router.Named(CLAUDE, "high"),
        ):
            with self.subTest(named=named):
                self.assertEqual(words.reviewer(named), f"{named.model} at high")
                self.assertEqual(words.answered_by(named, "claude-opus-5-6"), f"{named.model} at high")

    def test_with_no_answer_what_was_kept_stands_and_with_none_kept_no_version_is_shown(self):
        silent = (
            {"exit": 1},
            {"models": ""},
            {"models": "no JSON"},
            {"models": '{"type": "result"}'},
            {"models": "[]"},
        )
        for claude in silent:
            with self.subTest(claude=claude):
                self.assertEqual(self.told(**claude), (0, {"changed": False}))
                self.assertEqual((models.known(), words.reviewer(OPUS)), ({}, "Opus at medium"))
        self.told()
        for claude in silent:
            with self.subTest(claude=claude, kept=True):
                self.assertEqual(self.told(**claude), (0, {"changed": False}))
                self.assertEqual(models.known(), NOW)

    def test_a_list_that_tells_no_version_leaves_none(self):
        self.told()
        self.assertEqual(self.told(models={"opus": None, "sonnet": ""}), (0, {"changed": True}))
        self.assertEqual((models.known(), words.reviewer(OPUS)), ({}, "Opus at medium"))

    def test_a_name_of_its_own_and_a_version_nobody_could_read_are_left_out(self):
        told = {
            "opus": "claude-opus-6",
            "sonnet": "a\nb",
            "fable": "x" * 200,
            "opus[1m]": "claude-opus-6",
            "default": "x",
        }
        self.told(models=told)
        self.assertEqual(models.known(), {"opus": "claude-opus-6"})
        self.assertEqual(words.reviewer(OPUS), "Opus 6 at medium")

    def test_a_file_in_no_form_or_past_a_link_shows_no_version(self):
        self.told()
        kept = models.root() / models.FILE
        for text in ("", "[]", '{"opus": 5}', '{"opus": "a\\nb"}', "{" + " " * models.FILE_BYTES + "}"):
            with self.subTest(text=text[:20]):
                kept.write_text(text, "utf-8")
                self.assertEqual(models.known(), {})
        self.empty()
        other = self.scene.outside / "other.json"
        other.write_text(json.dumps(NOW), "utf-8")
        kept.symlink_to(other)
        self.assertEqual(models.known(), {})

    def test_with_no_claude_or_no_project_nothing_is_asked(self):
        with mock.patch.object(models.shutil, "which", return_value=None), mock.patch.object(models.work, "ask") as ask:
            self.assertFalse(models.ask(self.scene.where))
        ask.assert_not_called()
        code, said = self.scene.by_hand("models", cwd=self.scene.outside)
        self.assertEqual((code, said["changed"], bool(said["said"])), (1, False, True))

    def test_a_whole_id_reads_as_a_name_and_its_version(self):
        for model, said in (
            ("claude-opus-5-6", "Opus 5.6"),
            ("claude-opus-5-6[1m]", "Opus 5.6"),
            ("claude-haiku-4-5-20251001", "Haiku 4.5"),
            ("claude-sonnet-5", "Sonnet 5"),
            ("claude-opus-5-20270101", "Opus 5"),
            ("us.anthropic.claude-opus-5-6-v1:0", "us.anthropic.claude-opus-5-6-v1:0"),
            ("a\nb", r"a\u000ab"),
        ):
            with self.subTest(model=model):
                self.assertEqual(words.version_said(model), said)


class ReviewedByTests(unittest.TestCase):
    """The version a report names is the one that answered, as the review's own record holds it."""

    def by(self, named, served, **more):
        return words.reviewed_by({"why": None, "served": served, **more}, named)

    def test_the_report_names_who_answered_by_its_version_where_nobody_was_chosen_too(self):
        self.assertEqual(self.by(router.DEFAULT, "claude-opus-5-6"), "Opus 5.6 at medium")
        self.assertEqual(self.by(router.Named("sonnet"), "claude-sonnet-5-6"), "Sonnet 5.6")
        self.assertEqual(self.by(None, "claude-opus-5-6"), "this session's own model · Opus 5.6")
        self.assertIsNone(words.reviewed_by({"why": words.NO_TIME, "served": "claude-opus-5-6"}, router.DEFAULT))
        self.assertIsNone(words.reviewed_by(None, router.DEFAULT))

    def test_of_more_that_answered_it_names_the_one_they_named(self):
        both = "claude-haiku-5-5,claude-opus-5-6"
        self.assertEqual(self.by(router.DEFAULT, both), "Opus 5.6 at medium")
        self.assertEqual(self.by(None, both), "this session's own model · Haiku 5.5, Opus 5.6")
        self.assertEqual(
            self.by(router.DEFAULT, "claude-sonnet-5-6"), "Sonnet 5.6 at medium"
        )  # who it was, not who was asked

    def test_an_answer_that_names_no_version_shows_none(self):
        for served in (None, "", "a-made-up-model", "us.anthropic.claude-opus-5-6-v1:0"):
            with self.subTest(served=served):
                self.assertEqual(self.by(router.DEFAULT, served), "Opus at medium")
                self.assertEqual(self.by(None, served), "this session's own model")

    def test_one_that_stood_in_is_named_by_its_version(self):
        said = self.by(router.Named(MODEL, "low"), "claude-opus-5-6", instead=(MODEL, words.UNSERVED))
        self.assertTrue(said.startswith(f"Opus 5.6 in place of {MODEL} · {words.UNSERVED}"), said)
        none = self.by(router.DEFAULT, None, instead=("opus", words.UNSERVED))
        self.assertTrue(none.startswith("this session's own model in place of Opus · "), none)

    def test_a_lens_with_a_reviewer_of_its_own_names_it_so(self):
        by = {"model": "opus", "effort": "high", "served": "claude-opus-5-6"}
        for more, said in (({}, "Opus 5.6 at high"), ({"served": None}, "Opus at high"), ({"model": None}, None)):
            with self.subTest(more=more):
                (line,) = words.lens_lines([(lens.OFFERED[0], {"by": {**by, **more}})])
                self.assertEqual(line[2], [said or "this session's own model · Opus 5.6"])


if __name__ == "__main__":
    unittest.main()
