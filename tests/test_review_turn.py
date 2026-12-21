"""How a finished step's review is asked: once, by the session's own model, with the measured request alone, asked once
more where it fails; and what is kept of it, against what is owed to the next turn's end."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import os
import time
import types
import unittest
from unittest import mock

from reviewed import KEEPS, LISTED, ONE, SORTED, planned, work
from test_footprint import chain, row_id

from frameloop import claims, machine, review, words
from frameloop import work as git

MODEL, EFFORT = "claude-made-up-1[1m]", "xhigh"
ROWS = (SORTED, LISTED)


def value(argv, flag):
    return argv[argv.index(flag) + 1] if flag in argv else None


class Asked(unittest.TestCase):
    """One step's work in the chain, and its review asked for by itself."""

    @classmethod
    def setUpClass(cls):
        test = types.SimpleNamespace(addCleanup=cls.addClassCleanup)
        cls.scene = scene = planned(test, steps=[(KEEPS, {SORTED: "T1", LISTED: "T1"})], tasks=(ONE,), on=False)
        work(scene, KEEPS, "notes = [2]\n")
        scene.hook("Stop", stop_hook_active=False)
        cls.held, cls.cid = chain(scene), row_id(scene, KEEPS)
        cls.plan = claims.plan_of(scene.row("", KEEPS))
        logged = mock.patch.dict(os.environ, {"FAKE_LOG": str(scene.outside / "calls.jsonl")})
        logged.start()
        cls.addClassCleanup(logged.stop)

    def review(self, *answers, event=None, seconds=600, rows=ROWS, afresh=True):
        """The step's review made with the stand-in's answers: its calls, its record, why it is owed, what it took."""
        scene = self.scene
        asked = review.Step(self.plan, KEEPS, "made-up", tuple(rows))
        if afresh:  # no review kept and no call made: what the test before left of either is gone
            (scene.where / review.name_of(asked)).unlink(missing_ok=True)
            (scene.outside / "calls.jsonl").unlink(missing_ok=True)
        scene.fakes(claude={"reviews": list(answers)} if answers else {})
        until = time.monotonic() + seconds
        who = review.reviewer(event or {})
        held, why, took = review.step(scene.project, scene.where, self.held, self.cid, asked, who, until)
        self.assertEqual(review.kept(scene.where, self.plan, "made-up"), held)
        return scene.calls(), held, why, took


class ReviewTests(Asked):
    def test_it_is_asked_with_the_request_alone_by_the_persons_own_claude(self):
        calls, held, why, took = self.review()
        sent = json.loads(calls[0]["stdin"])
        self.assertEqual((sent["task"], [each["item"] for each in sent["items"]]), (KEEPS, [SORTED, LISTED]))
        self.assertIn("[1] +notes = [2]", sent["patch"])
        argv = calls[0]["argv"]
        form = json.dumps(review.request(KEEPS, ROWS, sent["patch"])["schema"], separators=(",", ":"))
        self.assertEqual(argv, ["-p", *review.bare(words.REVIEW_INSTRUCTION), "--json-schema", form])  # none named
        self.assertEqual((held["why"], held["tries"], why, took), (None, 1, None, (1, 110)))

    def test_what_names_no_model_or_effort_is_never_given_to_the_call(self):
        for event in ({}, {"model": "--resume", "effort": {"level": ""}}, {"model": 3, "effort": "high"}):
            self.assertEqual(review.reviewer(event), (None, None))

    def test_a_call_that_fails_is_made_once_more_for_the_whole_step_and_no_more(self):
        calls, held, why, took = self.review({"is_error": True}, "yes")
        self.assertEqual((len(calls), held["why"], held["rows"][1]["verdict"], took[0]), (2, None, "yes", 2))
        self.assertEqual(calls[0]["stdin"], calls[1]["stdin"])  # every row again, never one
        calls, held, why, _ = self.review({"exit": 1}, {"structured_output": {"items": {}}})
        self.assertEqual((len(calls), held["why"], held["tries"], why), (2, words.REVIEW_UNANSWERED, 2, None))
        self.assertEqual(review.said(held, SORTED), ("unreviewed", words.REVIEW_UNANSWERED))
        calls, held, _, _ = self.review({"structured_output": None}, {"exit": 1})
        self.assertEqual((len(calls), held["why"]), (2, words.REVIEW_SILENT))

    def test_an_answer_lacks_a_row_where_any_is_out_of_its_form(self):
        asked = review.request(KEEPS, ROWS, "")
        good = {"lines": [1, 2], "sentence": "Made up.", "verdict": "no"}
        self.assertEqual(review._answers({"items": {"I2": good, "I1": good}}, asked), [good, good])
        out = [
            {**good, **more}
            for more in ({"verdict": "maybe"}, {"lines": [True]}, {"lines": [-1]}, {"lines": 1}, {"sentence": 1})
        ]
        out += [{**good, "more": 1}, {"verdict": "yes"}, "yes"]
        for said in ({}, None, {"items": {"I1": good}}, {"items": [good, good]}, {"items": {}, "more": 1}):
            self.assertIsNone(review._answers(said, asked))
        for each in out:
            with self.subTest(each=each):
                self.assertIsNone(review._answers({"items": {"I1": good, "I2": each}}, asked))
        for told in (b"", b"[]", b"no JSON"):
            self.assertEqual(review._said(told), {})

    def test_the_default_model_answers_where_the_sessions_is_missing(self):
        gone = {"is_error": True, "exit": 1, "api_error_status": 404}
        calls, held, _, _ = self.review(gone, "no", event={"model": MODEL, "effort": {"level": EFFORT}})
        self.assertEqual([value(call["argv"], "--model") for call in calls], [MODEL, None])
        self.assertEqual([value(call["argv"], "--effort") for call in calls], [EFFORT, EFFORT])
        self.assertEqual((held["model"], held["served"], held["why"]), (MODEL, "a-made-up-model", None))

    def test_the_answers_already_given_at_the_same_work_stay_beside_the_new_ones(self):
        self.review("no", rows=[SORTED])
        calls, held, _, _ = self.review("yes", rows=[LISTED], afresh=False)
        self.assertEqual([each["item"] for each in json.loads(calls[-1]["stdin"])["items"]], [LISTED])
        self.assertEqual([(row["words"], row["verdict"]) for row in held["rows"]], [(SORTED, "no"), (LISTED, "yes")])
        _, held, _, _ = self.review({"exit": 1}, rows=[LISTED], afresh=False)  # one that fails takes none away
        self.assertEqual([review.said(held, row)[0] for row in ROWS], ["gap", "unreviewed"])

    def test_a_change_that_cannot_be_sent_makes_no_call_and_says_why(self):
        large, secret = review.LIMIT_BYTES + 1, mock.Mock(secret_in=mock.Mock(return_value="aws-key"))
        lines = "diff --git a/a.py b/a.py\n@@ -1 +1 @@\n-one\n+two\n"
        broke = words.REVIEW_BROKEN.format(error="KeyError")
        cases = (
            ({"spans": mock.Mock(side_effect=KeyError("made up"))}, broke, "unreviewed"),
            ({"change": mock.Mock(side_effect=review.Large(large))}, words.review_too_large(large, large - 1), "large"),
            ({"_diff": mock.Mock(return_value=None)}, words.GIT_UNSHOWN, "unreviewed"),
            ({"change": mock.Mock(return_value=("", {"t.py": "test"}))}, words.REVIEW_NO_CODE, "unreviewed"),
            ({"change": mock.Mock(return_value=(lines, {})), "screen": secret}, words.secret("aws-key"), "unreviewed"),
        )
        for broken, why, outcome in cases:
            with self.subTest(why=why), mock.patch.multiple(review, **broken):
                calls, held, owed, took = self.review()
                self.assertEqual((calls, held["why"], owed, took), ([], why, None, (0, 0)))
                self.assertEqual(review.said(held, SORTED), (outcome, why))

    def test_what_could_not_be_asked_in_time_is_owed_and_keeps_no_record(self):
        self.assertEqual(self.review(seconds=0), ([], None, words.NO_TIME, (0, 0)))
        with mock.patch.object(git, "ask", return_value=(None, b"")):
            self.assertEqual(self.review(seconds=5)[1:3], (None, words.NO_TIME))  # cut short by the turn's own end
            self.assertEqual(self.review()[1]["why"], words.REVIEW_LATE)  # and by its own bound, twice
        off = {"halted": mock.Mock(return_value=True), "stopped_why": mock.Mock(return_value=words.STOPPED)}
        with mock.patch.multiple(review.running, **off):
            self.assertEqual(self.review()[1:3], (None, words.STOPPED))
        with mock.patch.object(review.watch, "kept", return_value=False):  # the watch's lock held by another
            self.assertEqual(self.review()[1:3], (None, words.READING_LOCKED))
        with mock.patch.object(machine, "folders", side_effect=machine.Linked("made up")):  # found before any call
            self.assertEqual(self.review(), ([], None, words.MACHINE_LINKED, (0, 0)))

    def test_with_no_claude_on_the_path_the_step_is_not_reviewed(self):
        with mock.patch.object(review.shutil, "which", return_value=None):
            calls, held, why, _ = self.review()
        self.assertEqual((calls, held["why"], why), ([], words.NO_CLAUDE, None))


if __name__ == "__main__":
    unittest.main()
