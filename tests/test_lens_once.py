"""The one attempt of a lens's own reviewer that is asked once a step: after the step's commands and rows have passed,
written down before it is sent, spent whatever comes of it, and never sent twice by any layer."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import time
import unittest
from unittest import mock

from reviewed import KEEPS, answers, ends, planned, states, work
from routed import MODEL, Router, ended, message

from frameloop import lens, machine, once, review, router, watch, words

FIRST, SECOND, THIRD = lens.OFFERED
SCOPE = lens.SCOPE
NAMED, OTHER = router.Named(MODEL, "high"), router.Named("sonnet", "low")
ONCE = lens.Terms(once=True)
SECRET_LINE = "kept only in the project\n"


class Once(unittest.TestCase):
    """A plan approved with lenses ticked, one or more of them asked once a step of a reviewer of its own."""

    def scene(self, *names, by=((FIRST, NAMED),), **more):
        scene = planned(self, **more)
        self.plan = scene.framed()["claims"][0]["plan"]
        machine.set_lenses(scene.where, self.plan, names or (SCOPE, FIRST), ())
        for name, named in by:
            machine.set_reviewer(scene.where, named, name=name, terms=ONCE)
        return scene

    def done(self, scene, text):
        """The step done with this text: the person's block, its columns taken together."""
        work(scene, KEEPS, text)
        self.out, block = ends(scene)
        return [" ".join(line.split()) for line in block.split("\n")]

    def sent(self, stand_in):
        """The lenses each request of the router's asked."""
        return [[each["id"] for each in json.loads(given["input"])["lenses"]] for _, _, given in stand_in.asked]

    def kept(self, scene):
        return json.loads((scene.where / machine.ATTEMPTS).read_text("utf-8"))["attempts"]


class OnceWaitsTests(Once):
    """When it goes out."""

    def test_it_goes_out_after_the_rows_passed_and_not_while_one_is_answered_no(self):
        scene, stand_in = self.scene(), Router(self)
        answers(scene, "no", "yes")
        self.done(scene, "notes = []\n")
        self.assertEqual((stand_in.asked, (scene.where / machine.ATTEMPTS).exists()), ([], False))
        block = self.done(scene, "notes = [1]\n")
        self.assertEqual(self.sent(stand_in), [[FIRST]])
        self.assertIn(f"◦ {FIRST} nothing found in this change · {MODEL} at high", block)

    def test_it_waits_for_the_commands_of_the_step(self):
        scene, stand_in = self.scene(command="test -f passes"), Router(self)
        self.done(scene, "notes = []\n")
        self.assertEqual(stand_in.asked, [])
        scene.write("passes", "\n")
        self.done(scene, "notes = [1]\n")
        self.assertEqual(self.sent(stand_in), [[FIRST]])

    def test_with_scope_off_the_commands_alone_decide(self):
        scene, stand_in = self.scene(FIRST, command="test -f passes"), Router(self)
        self.done(scene, "notes = []\n")
        self.assertEqual(stand_in.asked, [])
        scene.write("passes", "\n")
        self.done(scene, "notes = [1]\n")
        self.assertEqual((self.sent(stand_in), scene.calls()), ([[FIRST]], []))

    def test_rows_no_review_could_answer_for_have_not_passed(self):
        scene, stand_in = self.scene(), Router(self)
        answers(scene, {"is_error": True, "exit": 1})
        self.done(scene, "notes = []\n")
        self.assertEqual((states(scene)[KEEPS], stand_in.asked), ("unreviewed", []))


class OnceSpentTests(Once):
    """That it goes out once."""

    def test_the_mend_of_a_step_is_never_sent_to_it(self):
        scene, stand_in = self.scene(SCOPE, FIRST, SECOND), Router(self)
        for text in ("notes = []\n", "notes = [1]\n", "notes = [1, 2]\n"):
            self.done(scene, text)
        self.assertEqual(self.sent(stand_in), [[FIRST]])
        self.assertIn("+notes = []", json.loads(stand_in.asked[0][2]["input"])["patch"])
        self.assertEqual(len(scene.calls()), 3)  # the rows, and the lens that goes with them, at each version

    def test_two_lenses_of_one_reviewer_share_the_one_call(self):
        scene, stand_in = self.scene(SCOPE, FIRST, THIRD, by=((FIRST, NAMED), (THIRD, NAMED))), Router(self)
        self.done(scene, "notes = []\n")
        self.done(scene, "notes = [1]\n")
        self.assertEqual(self.sent(stand_in), [[FIRST, THIRD]])
        self.assertEqual([each["lenses"] for each in self.kept(scene)], [[FIRST, THIRD]])

    def test_two_lenses_of_one_reviewer_share_it_under_the_lower_of_their_limits(self):
        scene, stand_in = self.scene(SCOPE, FIRST, THIRD), Router(self)
        for name, writes, reads in ((FIRST, 32_000, None), (THIRD, 8_000, 64_000)):
            machine.set_reviewer(scene.where, NAMED, name=name, terms=lens.Terms(True, reads, writes))
        self.done(scene, "notes = []\n")
        self.assertEqual(self.sent(stand_in), [[FIRST, THIRD]])
        self.assertEqual(stand_in.asked[0][2]["max_output_tokens"], 8_000)

    def test_a_lens_given_to_another_reviewer_after_its_look_is_not_looked_at_again(self):
        scene, stand_in = self.scene(), Router(self)
        self.done(scene, "notes = []\n")
        machine.set_reviewer(scene.where, OTHER, name=FIRST, terms=ONCE)
        block = self.done(scene, "notes = [1]\n")
        self.assertEqual((len(stand_in.asked), len(scene.calls())), (1, 2))  # each version's rows alone
        self.assertIn(f"◦ {FIRST} saw an earlier version only · {MODEL} at high", block)

    def test_a_reviewer_that_was_at_a_step_never_gets_its_mend_for_another_lens(self):
        scene, stand_in = self.scene(SCOPE, FIRST, THIRD), Router(self)
        self.done(scene, "notes = []\n")
        machine.set_reviewer(scene.where, OTHER, name=FIRST, terms=ONCE)
        machine.set_reviewer(scene.where, NAMED, name=THIRD, terms=ONCE)
        block = self.done(scene, "notes = [1]\n")
        self.assertEqual((len(stand_in.asked), len(scene.calls())), (1, 2))
        self.assertIn(f"◦ {THIRD} not asked · {words.ONCE['had']} · {MODEL} at high", block)

    def test_a_lens_nobody_looked_for_is_asked_beside_one_that_had_its_look(self):
        scene, stand_in = self.scene(SCOPE, FIRST, THIRD), Router(self)
        self.done(scene, "notes = []\n")
        for name in (FIRST, THIRD):
            machine.set_reviewer(scene.where, OTHER, name=name, terms=ONCE)
        self.done(scene, "notes = [1]\n")
        self.assertEqual((len(stand_in.asked), [each["lenses"] for each in self.kept(scene)]), (1, [[FIRST], [THIRD]]))

    def test_another_step_has_an_attempt_of_its_own(self):
        from reviewed import FINDS

        scene, stand_in = self.scene(), Router(self)
        self.done(scene, "notes = []\n")
        work(scene, FINDS, "def find(): pass\n")
        ends(scene)
        self.assertEqual(self.sent(stand_in), [[FIRST], [FIRST]])

    def test_no_answer_spends_it_and_no_layer_asks_again(self):
        failed = ended("failed", error={"code": "server_error"})  # one an ordinary review is asked once more for
        for reply in (ended("completed", output=[message("{}")]), failed, b"data: {", (500, {"error": {}})):
            with self.subTest(reply=reply):
                scene, stand_in = self.scene(), Router(self, reply)
                block = self.done(scene, "notes = []\n")
                self.assertTrue([line for line in block if line.startswith(f"◦ {FIRST} not reviewed · ")], block)
                self.done(scene, "notes = [1]\n")
                self.assertEqual(len(stand_in.asked), 1)
                self.assertEqual(states(scene)[KEEPS], "fulfilled")

    def test_the_router_is_told_to_send_it_nowhere_else(self):
        scene, stand_in = self.scene(), Router(self)
        self.done(scene, "notes = []\n")
        self.assertEqual(stand_in.asked[0][1]["X-Codex-Router-Fallback"], "none")
        self.assertNotIn("X-Codex-Router-Fallback", router.headers({"model": MODEL}, "made-up"))  # as ever elsewhere

    def test_claude_code_is_told_to_ask_the_api_once(self):
        scene = self.scene(by=((FIRST, OTHER),))
        answers(scene, "yes", {"is_error": True, "exit": 1}, "yes")
        self.done(scene, "notes = []\n")
        self.done(scene, "notes = [1]\n")
        calls = [(call["argv"][call["argv"].index("--model") + 1], call["env"]) for call in scene.calls()]
        self.assertEqual(calls, [("opus", {}), ("sonnet", review.ONCE), ("opus", {})])
        self.assertEqual(review.ONCE["CLAUDE_CODE_MAX_RETRIES"], "0")

    def test_one_the_person_changes_to_every_revision_is_asked_again(self):
        scene, stand_in = self.scene(), Router(self)
        self.done(scene, "notes = []\n")
        machine.set_reviewer(scene.where, NAMED, name=FIRST)
        self.done(scene, "notes = [1]\n")
        self.assertEqual(len(stand_in.asked), 2)


class OnceWrittenTests(Once):
    """What is written down, and when."""

    def test_it_is_written_down_before_it_is_sent_and_holds_no_code(self):
        scene, held = self.scene(), []

        def answer(given):
            held.append((scene.where / machine.ATTEMPTS).read_text("utf-8"))
            return "yes"

        Router(self, answer)
        self.done(scene, SECRET_LINE)
        (first,) = json.loads(held[0])["attempts"]
        self.assertEqual((first["plan"], first["model"], first["lenses"]), (self.plan, MODEL, [FIRST]))
        self.assertAlmostEqual(first["at"], time.time(), delta=60)
        self.assertNotIn("answers", first)
        self.assertNotIn(SECRET_LINE.strip(), (scene.where / machine.ATTEMPTS).read_text("utf-8"))
        self.assertEqual(self.kept(scene)[0]["answers"], {FIRST: {}})

    def test_one_cut_off_after_it_was_written_down_is_spent(self):
        scene, stand_in = self.scene(), Router(self)
        with mock.patch.object(review, "_asked", side_effect=KeyboardInterrupt), self.assertRaises(KeyboardInterrupt):
            with mock.patch.object(review, "step", return_value=({"rows": [], "why": None}, None, (0, 0))):
                with mock.patch.object(review, "said", return_value=("rests", None)):
                    self.done(scene, "notes = []\n")
        self.assertNotIn("answers", self.kept(scene)[0])
        self.done(scene, "notes = [1]\n")
        self.assertEqual(stand_in.asked, [])

    def test_nothing_is_sent_where_the_record_is_not_as_it_was_left(self):
        def other(path):
            path.write_text(json.dumps({"version": 1, "attempts": []}), "utf-8")

        def gone(path):
            path.unlink()

        for hand in (other, gone):
            with self.subTest(hand=hand.__name__):
                scene, stand_in = self.scene(), Router(self)
                self.done(scene, "notes = []\n")
                hand(scene.where / machine.ATTEMPTS)
                block = self.done(scene, "notes = [1]\n")
                self.assertEqual(len(stand_in.asked), 1)
                self.assertIn(f"◦ {FIRST} not reviewed · {words.ONCE['unsure']} · {MODEL} at high", block)

    def test_nothing_is_sent_where_it_cannot_be_written(self):
        scene, stand_in, kept = self.scene(), Router(self), watch.kept

        def locked(where, names, *rest, **more):
            return False if machine.ATTEMPTS in names else kept(where, names, *rest, **more)

        with mock.patch.object(watch, "kept", locked):
            self.done(scene, "notes = []\n")
        self.assertEqual((stand_in.asked, (scene.where / machine.ATTEMPTS).exists()), ([], False))
        self.done(scene, "notes = [1]\n")
        self.assertEqual(len(stand_in.asked), 1)  # nothing was spent

    def test_what_keeps_it_from_leaving_spends_nothing(self):
        def away(_):
            return {"is_error": True, "why": "away", "what": "", "again": False}

        scene = self.scene()
        block = self.done(scene, "notes = []\n")  # no router is there
        self.assertIn(f"◦ {FIRST} not reviewed · {words.routed('missing')} · {MODEL} at high", block)
        stand_in = Router(self)
        with mock.patch.object(review, "_route", lambda *_: (0, away(0))):  # it went away since it was looked at
            self.done(scene, "notes = [1]\n")
        self.assertEqual(self.kept(scene), [])
        with mock.patch.object(router, "CALL_SECONDS", 10_000):  # less than its whole time is left
            block = self.done(scene, "notes = [1, 2]\n")
        self.assertIn(f"◦ {FIRST} not reviewed · {words.NO_TIME} · {MODEL} at high", block)
        self.done(scene, "notes = [1, 2, 3]\n")
        self.assertEqual((len(stand_in.asked), len(self.kept(scene))), (1, 1))

    def test_a_secret_in_the_step_s_words_sends_and_spends_nothing(self):
        scene, stand_in = self.scene(), Router(self)
        with mock.patch.object(review.screen, "secret_in", return_value="made-up"):
            with mock.patch.object(words, "secret", return_value="held back"):
                self.done(scene, "notes = []\n")
        self.assertEqual((stand_in.asked, (scene.where / machine.ATTEMPTS).exists()), ([], False))


class OnceKeptTests(unittest.TestCase):
    """How long an attempt is kept."""

    def attempt(self, plan, step):
        return once.Attempt(plan, step, KEEPS, MODEL, "high", (FIRST,), "made-up", "made-up")

    def test_the_oldest_of_plans_no_longer_open_go_and_none_of_an_open_one(self):
        from scene import Scene

        scene = Scene(self)
        scene.hook("SessionStart")
        with mock.patch.object(once, "KEEP", 2):
            once.begin(scene.where, self.attempt("open", "a"), 1.0, {"open"})
            for n in range(4):
                once.begin(scene.where, self.attempt("old", f"{n}"), 2.0 + n, {"open"})
        self.assertEqual([each["step"] for each in once.kept(scene.where)], ["a", "1", "2", "3"])
        with self.assertRaises(once.Unsure):  # one it had meanwhile, from another session
            once.begin(scene.where, self.attempt("open", "a"), 9.0, {"open"})


if __name__ == "__main__":
    unittest.main()
