"""A finished step's review asked of a model the person named, through the router on their own computer: what is sent
and where, when it is asked again, and when the session's own Claude is asked instead. A stand-in router answers."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import re
import socket
import threading
import time
import unittest
from unittest import mock

import routed
from reviewed import KEEPS, SORTED
from routed import CLAUDE, MODEL, SERVED, Router, ended, message, verdicts
from test_review_turn import ROWS, Asked, value

from frameloop import machine, review, router, words

NAMED = router.Named(MODEL, "high")
CUT = b'data: {"type": "response.created"}\n\n'  # a stream that broke off before its end


class Routed(Asked):
    def routed(self, *answers, named=NAMED, seconds=600, claude=("yes",), **more):
        """The step's review with a model named: what the router was asked, the calls Claude got, the record given
        back, why it is owed, and what it took."""
        scene, stand_in = self.scene, Router(self, *answers, **more)
        asked = review.Step(self.plan, KEEPS, "made-up", ROWS)
        (scene.where / review.name_of(asked)).unlink(missing_ok=True)
        (scene.outside / "calls.jsonl").unlink(missing_ok=True)
        scene.fakes(claude={"reviews": list(claude)})
        until = time.monotonic() + seconds
        who = ("a-session-model", "low")
        held, why, took = review.step(scene.project, scene.where, self.held, self.cid, asked, who, until, named)
        self.stand_in = stand_in
        return stand_in.asked, scene.calls(), held, why, took

    def instead(self, why, *answers, tries=1, **more):
        """A review the model named gave none of: asked `tries` times, and then the session's own Claude's."""
        asked, calls, held, owed, took = self.routed(*answers, **more)
        self.assertEqual((len(asked), len(calls), owed), (tries, 1, None))
        self.assertEqual((held["instead"], held["why"]), ((MODEL, why), None))
        self.assertEqual([row["verdict"] for row in held["rows"]], ["yes", "yes"])
        self.assertEqual((held["model"], held["effort"], held["served"]), ("a-session-model", "low", "a-made-up-model"))
        self.assertEqual(value(calls[0]["argv"], "--model"), "a-session-model")
        self.assertNotIn("instead", review.kept(self.scene.where, self.plan, "made-up"))  # told now, and never kept
        return held, took


class RouterReviewTests(Routed):
    def test_the_model_named_gets_the_very_request_claude_gets(self):
        path, _, sent = self.routed()[0][0]
        calls = self.routed(named=None)[1]
        self.assertEqual(path, "/v1/responses")
        self.assertEqual(sent["input"].encode("utf-8"), calls[0]["stdin"].encode("utf-8"))
        self.assertEqual(sent["instructions"], value(calls[0]["argv"], "--system-prompt"))
        form = sent["text"]["format"]
        self.assertEqual(form["schema"], json.loads(value(calls[0]["argv"], "--json-schema")))
        self.assertEqual((form["type"], form["strict"]), ("json_schema", True))
        self.assertEqual((sent["model"], sent["reasoning"]), (MODEL, {"effort": "high"}))
        self.assertEqual((sent["store"], sent["stream"]), (False, True))

    def test_a_model_left_to_itself_is_told_no_effort(self):
        asked = self.routed(named=router.Named(MODEL))[0]
        self.assertNotIn("reasoning", asked[0][2])

    def test_every_call_keeps_the_code_off_models_that_train_and_a_claude_model_where_it_is(self):
        for named, stays in ((MODEL, None), (CLAUDE, "none"), ("openrouter/anthropic/claude-made-up", None)):
            with self.subTest(named=named):
                asked = self.routed(CUT, "yes", named=router.Named(named))[0]
                self.assertEqual(len(asked), 2)
                for _, headers, _ in asked:
                    self.assertEqual(headers["X-Codex-Router-Data-Policy"], "deny")
                    self.assertEqual(headers.get("X-Codex-Router-Fallback"), stays)
                    self.assertEqual(headers["X-Codex-Router-Prompt-Cache"], "none")
                    self.assertEqual(headers["X-Codex-Router-Token"], routed.TOKEN)
                self.assertNotEqual(asked[0][2]["prompt_cache_key"], asked[1][2]["prompt_cache_key"])

    def test_it_goes_to_this_computer_alone_whatever_proxy_the_shell_names(self):
        self.assertEqual((router.HOST, router.PORT), ("127.0.0.1", 18766))
        away = {name: "http://192.0.2.1:9" for name in ("http_proxy", "HTTP_PROXY", "all_proxy", "ALL_PROXY")}
        with mock.patch.dict("os.environ", away):
            asked, calls, held, _, _ = self.routed()
        self.assertEqual((len(asked), calls, held["served"]), (1, [], SERVED))
        self.instead(words.routed("refused", "302"), (302, b""))  # sent elsewhere by a reply, it does not follow

    def test_its_answer_stands_as_claudes_would_with_what_it_took(self):
        asked, calls, held, why, took = self.routed("no")
        self.assertEqual((len(asked), calls, why, took), (1, [], None, (1, 110)))
        self.assertEqual((held["model"], held["effort"], held["served"], held["tries"]), (MODEL, "high", SERVED, 1))
        self.assertEqual((held["cost_usd"], held["tokens"]["cache_read_input_tokens"]), (0.02, 40))
        self.assertEqual(review.said(held, SORTED), ("gap", words.sentence("The line changes the work.")))
        self.assertNotIn("instead", held)
        self.assertEqual(review.kept(self.scene.where, self.plan, "made-up"), held)

    def test_the_token_is_kept_nowhere_and_no_other_line_of_its_file_is_read(self):
        self.routed(CUT, "yes")
        kept = [path for path in self.scene.where.rglob("*") if path.is_file()]
        self.assertTrue(kept)
        self.assertEqual([path for path in kept if routed.TOKEN.encode() in path.read_bytes()], [])
        given = router.order(pinned_home.HOME, NAMED, review.request(KEEPS, ROWS, ""), 5)
        self.assertNotIn(routed.TOKEN.encode(), given)  # the child reads it itself
        self.stand_in.file.write_text(f"X=CODEX_ROUTER_TOKEN={routed.TOKEN}\nCODEX_ROUTER_TOKEN=short\n", "utf-8")
        self.assertIsNone(router.token(pinned_home.HOME))

    def test_what_asking_again_may_mend_is_asked_once_more(self):
        misshapen = ended("completed", output=[message("yes")])
        failed = ended("failed", error={"code": "schema_enforcement_failed"})
        for first in (CUT, b"", misshapen, ended("incomplete"), failed, (502, b""), (529, {"error": {"type": "busy"}})):
            with self.subTest(first=first):
                asked, calls, held, _, _ = self.routed(first, "no")
                self.assertEqual((len(asked), calls, held["tries"], held["served"]), (2, [], 2, SERVED))
                self.assertEqual([row["verdict"] for row in held["rows"]], ["no", "no"])

    def test_a_price_the_router_does_not_tell_is_kept_as_unknown_and_never_as_nothing(self):
        untold = {name: n for name, n in routed.USED.items() if name != "cost"}  # as on Anthropic's own API

        def answer(given):
            return ended("completed", output=[message(verdicts(given))], usage=untold)

        _, _, held, _, _ = self.routed(answer)
        self.assertEqual((held["tries"], held["cost_usd"]), (1, None))
        _, _, held, _, _ = self.routed(CUT, "yes")  # one call of two that told none leaves the whole unknown
        self.assertEqual((held["tries"], held["cost_usd"]), (2, None))

    def test_after_two_failed_tries_the_sessions_own_claude_reviews(self):
        held, took = self.instead(words.routed("cut"), CUT, tries=2)
        self.assertEqual((held["tries"], took), (3, (3, 110)))
        self.instead(words.REVIEW_UNANSWERED, ended("completed", output=[message('{"items": {}}')]), tries=2)
        self.instead(words.routed("failed", "502"), (502, b"no JSON"), tries=2)
        self.instead(words.routed("failed", "server_error"), ended("failed", error={"code": "server_error"}), tries=2)

    def test_an_answer_past_its_limit_would_be_again_and_goes_to_claude_at_once(self):
        long = ended("incomplete", incomplete_details={"reason": "max_output_tokens"})
        self.instead(words.routed("failed", "max_output_tokens"), long)

    def test_a_refusal_asking_again_cannot_mend_goes_to_claude_at_once(self):
        gone = {"X_Codex_Router_Diagnostic": "model-retired"}
        spent = {"error": {"code": "anthropic_refused", "reason": "insufficient_quota"}}
        for why, said in (
            (words.routed("refused", "model-retired"), gone),
            (words.routed("refused", "502 insufficient_quota"), (502, spent)),
            (words.routed("refused", "409 data_policy"), (409, {"error": {"code": "data_policy"}})),
            (words.routed("denied"), (401, routed.DENIED)),
            (
                words.routed("refused", "401 made_up"),
                (401, {"error": {"code": "made_up"}}),
            ),  # a provider's, not the router's
            (words.routed("refused", "503"), (503, {"error": "none"})),
            (words.routed("refused", "429 rate_limit_error"), (429, {"error": {"type": "rate_limit_error"}})),
            (words.routed("refused", "rate_limit_exceeded"), ended("failed", error={"code": "rate_limit_exceeded"})),
            (words.routed("refused"), ended("completed", output=[message("Hm."), message("[router diagnostic] No.")])),
        ):
            with self.subTest(why=why):
                self.instead(why, said)

    def test_where_the_router_cannot_be_asked_nothing_is_sent_and_claude_reviews(self):
        for why, more in (
            (words.routed("missing"), {"held": ""}),
            (words.routed("unfit"), {"health": {**routed.FIT, "capabilities": {"dataPolicies": []}}}),
            (words.routed("unfit"), {"health": []}),
            (words.routed("away"), {"health": b"no JSON"}),
        ):
            with self.subTest(more=more):
                held, took = self.instead(why, tries=0, **more)
                self.assertEqual((held["tries"], took), (1, (1, 110)))
        free = socket.create_server(("127.0.0.1", 0))
        port = free.getsockname()[1]
        free.close()  # nothing listens there now
        stand_in = Router(self)
        with mock.patch.object(router, "PORT", port):
            self.assertEqual(router.unready(pinned_home.HOME), "away")
            given = json.loads(router.order(pinned_home.HOME, NAMED, review.request(KEEPS, ROWS, ""), 5))
            self.assertEqual(router.ask(given)["why"], "away")
        with mock.patch.object(router, "_got", side_effect=router.Denied):  # some other program holds its port
            self.assertEqual(router.unready(pinned_home.HOME), "away")
        stand_in.file.unlink()
        self.assertEqual(router.ask(given)["why"], "missing")

    def test_an_answer_that_does_not_come_in_time_goes_to_claude_at_once(self):
        with mock.patch.object(router, "CALL_SECONDS", 0.5):
            self.instead(words.routed("late"), lambda _: time.sleep(1.5) or "yes")

    def test_a_turn_with_no_time_left_owes_the_review_and_asks_no_other(self):
        asked, calls, held, why, _ = self.routed(lambda _: time.sleep(1.5) or "yes", seconds=0.6)
        self.assertEqual((len(asked), calls, held, why), (1, [], None, words.NO_TIME))
        asked, calls, held, why, _ = self.routed(seconds=0)
        self.assertEqual((asked, calls, held, why), ([], [], None, words.NO_TIME))

    def test_the_call_ends_by_itself_where_nothing_ends_it_and_the_stream_goes_on(self):
        def trickle(given):
            for _ in range(60):
                yield b": still here\n\n"
                time.sleep(0.05)

        Router(self, trickle)
        given = json.loads(router.order(pinned_home.HOME, NAMED, review.request(KEEPS, ROWS, ""), 0.2))
        began = time.monotonic()
        with mock.patch.object(router, "READY_SECONDS", 0.2):
            self.assertEqual(router.ask(given)["why"], "cut")
        self.assertLess(time.monotonic() - began, 1.5)

    def test_the_check_switched_off_stops_a_review_under_way_at_the_router(self):
        under_way, let_go = threading.Event(), threading.Event()

        def slow(given):
            under_way.set()
            let_go.wait(20)
            return ended("completed", output=[message(verdicts(given))])

        self.addCleanup(let_go.set)
        scene = self.scene
        machine.set_switch(scene.where, True)
        self.addCleanup(machine.set_switch, scene.where, False)

        def off():
            under_way.wait(20)
            machine.set_switch(scene.where, False)

        threading.Thread(target=off, daemon=True).start()
        began = time.monotonic()
        with review.running.running(scene.where, scene.session, "made up", 60, began):
            asked, calls, held, why, _ = self.routed(slow)
        self.assertLess(time.monotonic() - began, 10)
        self.assertEqual((len(asked), calls, held), (1, [], None))
        self.assertIn(why, (words.STOPPED, words.STOPPED_OTHER))

    def test_each_reason_the_call_gives_has_its_words(self):
        source = (pinned_home.TESTS.parent / "frameloop" / "router.py").read_text("utf-8")
        given = set(re.findall(r'_none\("(\w+)"', source)) | set(re.findall(r'return "(\w+)"', source))
        given |= set(re.findall(r'"(failed|refused)" if', source)) | {"unfit", "late", "failed", "refused"}
        self.assertEqual(given, set(words.ROUTED))


if __name__ == "__main__":
    unittest.main()
