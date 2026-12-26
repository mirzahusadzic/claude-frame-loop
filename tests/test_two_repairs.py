"""How often a turn's end sends the agent back by itself: twice for a message of the person's, over every cause,
the second time only where the first changed something, and once for what a lens finds. Only a message of theirs begins
a new count, never one nobody sent by hand, nor the way on the band sends itself."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

from reviewed import FINDS, KEEPS, answers, ends, planned, session_told, told, work
from test_lens_told import FIRST, FOUND, NOTHING, SCOPE, YES, answer, ticked

from frameloop import claims, hooks, ledger, machine, words

NO = [("no", "The order is lost."), ("yes",)]
WAY = f"frame-loop · none of 1 task passed\n  ✗ failed    1  The page.\n{words.BLOCK_GOES_ON}"


def held(out: dict) -> bool:
    return out.get("decision") == "block"


def failing(scene) -> None:
    answers(scene, told(*NO))


def tries(scene, n: int, **event) -> bool:
    """A turn's work on the step, its n-th version, declared done, and the turn's end: whether it was sent back."""
    work(scene, KEEPS, f"notes = []  # {n}\n")
    return held(ends(scene, **event)[0])


class CountedTests(unittest.TestCase):
    def test_a_step_that_goes_on_failing_is_sent_back_twice_and_then_no_more(self):
        scene = planned(self)
        failing(scene)
        found = [tries(scene, 1), *(tries(scene, n, stop_hook_active=True) for n in range(2, 6))]
        self.assertEqual(found, [True, True, False, False, False])

    def test_the_same_where_the_band_sends_the_way_on_as_its_own_message(self):
        scene = planned(self)
        failing(scene)
        found = [tries(scene, 1)]
        for n in range(2, 6):
            scene.hook("UserPromptSubmit", prompt=words.BLOCK_GOES_ON)
            found.append(tries(scene, n, stop_hook_active=n % 2 == 0))  # marked by the band, or not
        self.assertEqual(found, [True, True, False, False, False])

    def test_the_block_says_that_claude_goes_on_only_where_it_does(self):
        scene = planned(self)
        failing(scene)
        for n, goes_on in ((1, True), (2, True), (3, False)):
            work(scene, KEEPS, f"notes = []  # {n}\n")
            block = ends(scene, stop_hook_active=n > 1)[1]
            self.assertEqual(block.endswith(words.BLOCK_GOES_ON), goes_on, block)
            self.assertIn("«The order is lost.»", block)

    def test_the_count_is_over_every_cause_together(self):
        scene = ticked(self, SCOPE, FIRST)
        answers(
            scene,
            answer(YES, **{FIRST: FOUND}),
            answer(NO, **{FIRST: NOTHING}),
            answer(YES, **{FIRST: NOTHING}),
            told(("no", "No note is found.")),
        )
        self.assertTrue(tries(scene, 1))  # what a lens found
        self.assertTrue(tries(scene, 2, stop_hook_active=True))  # a no
        self.assertFalse(tries(scene, 3, stop_hook_active=True))  # it passes
        work(scene, FINDS, "found = []\n")
        self.assertFalse(held(ends(scene, stop_hook_active=True)[0]))  # another step's no: the third

    def test_a_message_of_theirs_begins_a_new_count(self):
        scene = planned(self)
        failing(scene)
        self.assertEqual([tries(scene, n, stop_hook_active=n > 1) for n in (1, 2, 3)], [True, True, False])
        scene.hook("UserPromptSubmit", prompt="Try it another way.")
        self.assertEqual([tries(scene, n, stop_hook_active=n > 4) for n in (4, 5, 6)], [True, True, False])

    def test_a_message_nobody_sent_by_hand_begins_none(self):
        scene = planned(self)
        failing(scene)
        found = [tries(scene, 1), tries(scene, 2, stop_hook_active=True)]
        for n in (3, 4):
            scene.hook("UserPromptSubmit", prompt="A command ended.", **{hooks.AUTOMATIC: True})
            found.append(tries(scene, n))
        self.assertEqual(found, [True, True, False, False])


class ChangedTests(unittest.TestCase):
    def test_a_repair_that_changed_nothing_is_the_last(self):
        scene = planned(self)
        failing(scene)
        self.assertTrue(tries(scene, 1))
        scene.done(KEEPS)  # declared done once more, as it was
        out, block = ends(scene, stop_hook_active=True)
        self.assertFalse(held(out), block)
        self.assertIn("«The order is lost.»", block)  # the person reads that it stands

    def test_a_repair_after_which_something_else_is_wrong_is_followed_by_another(self):
        scene = planned(self)
        work(scene, KEEPS, "notes = []\n")
        self.assertFalse(held(ends(scene)[0]))  # passed
        scene.hook("UserPromptSubmit", prompt="Tidy it.")
        scene.declare("", KEEPS)
        scene.write("keep.py", "notes = list()\n")
        self.assertTrue(held(ends(scene)[0]))  # open again
        failing(scene)
        scene.done(KEEPS)  # no file changed, but it is reviewed now, and the answer is a no
        self.assertTrue(held(ends(scene, stop_hook_active=True)[0]))


class LensTests(unittest.TestCase):
    def test_what_a_lens_finds_is_sent_back_once_however_the_work_changes(self):
        scene = ticked(self, SCOPE, FIRST)
        answers(scene, answer(YES, **{FIRST: FOUND}))
        self.assertTrue(tries(scene, 1))
        self.assertFalse(tries(scene, 2, stop_hook_active=True))
        self.assertIn("The list is read again for each note.", session_told(scene))  # told at the next message instead

    def test_one_that_finds_something_after_a_no_is_still_sent_back(self):
        scene = ticked(self, SCOPE, FIRST)
        answers(scene, answer(NO, **{FIRST: NOTHING}), answer(YES, **{FIRST: FOUND}))
        self.assertTrue(tries(scene, 1))
        self.assertTrue(tries(scene, 2, stop_hook_active=True))
        self.assertFalse(tries(scene, 3, stop_hook_active=True))

    def test_beside_a_no_the_second_time_is_for_the_no_alone(self):
        scene = ticked(self, SCOPE, FIRST)
        answers(scene, answer(NO, **{FIRST: FOUND}))
        self.assertTrue(tries(scene, 1))
        self.assertTrue(tries(scene, 2, stop_hook_active=True))
        kinds = [{kind for kind, _ in row["sent"]} for row in hooks._sent(scene.where, scene.session)]
        self.assertEqual(kinds, [{hooks.LENS, "gap"}, {"gap"}])


class NeverWithoutEndTests(unittest.TestCase):
    """Whatever the log lost or another hand wrote, a turn is never sent back without end."""

    def test_a_turn_another_plugin_sent_on_is_sent_back_by_none(self):
        scene = planned(self)
        failing(scene)
        self.assertFalse(tries(scene, 1, stop_hook_active=True))

    def test_the_turns_sent_back_are_those_since_the_newest_message_of_theirs(self):
        me = "s-me"
        way = {"event": "turn", "session": me, "way": WAY}
        on = {"event": "prompt", "session": me, "asked": ledger.asked_digest(ledger.folded(words.BLOCK_GOES_ON))}
        own = {"event": "prompt", "session": me, "asked": ledger.asked_digest("Fix it.")}
        cases = {
            "none": ([own], 0),
            "one": ([own, way], 1),
            "the way on": ([own, way, on], 1),
            "two": ([own, way, on, way], 2),
            "their own after it": ([own, way, own], 0),
            "a prompt with no words": ([own, way, {"event": "prompt", "session": me}], 0),
            "one nobody sent by hand": ([own, way, {**own, "automatic": True}], 1),
            "a turn not sent back": ([own, way, {"event": "turn", "session": me}], 1),
            "another session's": ([own, way, {**own, "session": "s-them"}, {**way, "session": "s-them"}], 1),
            "the way on with none before it": ([way, own, own, on], 0),
        }
        for name, (rows, count) in cases.items():
            with self.subTest(name):
                scene = planned(self)
                for each in rows:
                    hooks.watch.kept(scene.where, (), rows=(each,))
                self.assertEqual(len(hooks._sent(scene.where, me)), count)

    def test_a_row_the_watch_never_recorded_counts_and_a_message_it_never_recorded_does_not(self):
        scene = planned(self)
        machine.log(scene.where, {"event": "turn", "session": scene.session, "way": WAY, "sent": 5})
        self.assertEqual(hooks._sent(scene.where, scene.session), [{}])  # nothing else of it is taken
        machine.log(scene.where, {"event": "prompt", "session": scene.session, "asked": claims.digest("asked", "x")})
        self.assertEqual(hooks._sent(scene.where, scene.session), [{}])


if __name__ == "__main__":
    unittest.main()
