"""The person sees every check: a line on the band from a check's commands to its last review, an alert that
stands until their next prompt, a message that waits for the commands told as waiting, and a check that passed nothing
told with what it spent."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import os
import unittest
import uuid
from unittest import mock

from test_judged import TASK, R, S, done_turn, missing, tasked

from frameloop import hold, hooks, machine, review, steps, words


def live(scene) -> dict:
    return machine.live(scene.where, scene.session)


def behind_done(scene, handle):
    """A turn of P's, done, its end marked due behind the prompt as the band's Stop marks it."""
    scene.hook("UserPromptSubmit", prompt="Go.")
    scene.shell(f": frame-loop carries {handle}", call=f"s-{uuid.uuid4().hex[:8]}")
    scene.write("list.py", f"notes = sorted(notes)  # {uuid.uuid4().hex[:6]}\n")
    scene.shell(f": frame-loop done {handle}", call=f"s-{uuid.uuid4().hex[:8]}")
    scene.hook("Stop", stop_hook_active=False, **{hooks.BEHIND: True})


class RunLineTests(unittest.TestCase):
    """While a check runs its commands and while it reviews, the band's line says so, with no gap between them."""

    def test_the_line_says_the_commands_then_the_check_from_its_first_moment(self):
        scene, handle = tasked(self)
        behind_done(scene, handle)
        seen, real_done, real_step = {}, hold.done, review.step

        def done(*a, **k):
            out = real_done(*a, **k)
            seen["commands"] = (live(scene).get("now") or {}).get("said")  # as its commands ran
            return out

        def step(*a, **k):
            seen["review"] = (live(scene).get("now") or {}).get("said")  # before its call is made
            return real_step(*a, **k)

        with mock.patch.object(hold, "done", done), mock.patch.object(review, "step", step):
            scene.hook("Stop", stop_hook_active=False)  # the band's child
        self.assertEqual(seen, {"commands": words.now_commands(1), "review": words.NOW_TURN})
        self.assertIsNone(live(scene).get("now"))  # taken out as it ended

    def test_a_turns_end_with_nothing_to_review_draws_no_check(self):
        scene, _ = tasked(self)
        seen, real_turn = {}, steps.turn

        def turn(*a, **k):
            seen["check"] = live(scene).get("now")
            return real_turn(*a, **k)

        scene.hook("UserPromptSubmit", prompt="Look.")
        with mock.patch.object(steps, "turn", turn):
            scene.hook("Stop", stop_hook_active=False)
        self.assertEqual(seen, {"check": None})


class AlertTests(unittest.TestCase):
    """An alert a turn's end sets stands until a prompt sets the alert anew, whatever turn's end comes first."""

    def alerted(self):
        scene, _ = tasked(self)
        scene.hook("UserPromptSubmit", prompt="Change something.")
        scene.write("other.py", "x = 1\n")  # work no piece was carried for
        scene.hook("Stop", stop_hook_active=False)
        said = live(scene).get("alert")
        self.assertTrue(said)
        return scene, said

    def test_a_turns_end_with_no_alert_of_its_own_leaves_the_last_one_standing(self):
        scene, said = self.alerted()
        scene.hook("Stop", stop_hook_active=False)  # the next turn's end, before any prompt: nothing of its own
        self.assertEqual(live(scene).get("alert"), said)

    def test_a_prompt_sets_the_alert_anew(self):
        scene, said = self.alerted()
        scene.hook("UserPromptSubmit", prompt="Thanks.")
        self.assertNotEqual(live(scene).get("alert"), said)


class WaitingTests(unittest.TestCase):
    """While a prompt of the session waits for its check's commands, the run's line says the message goes in after."""

    def test_the_line_says_a_message_waits_only_while_one_does(self):
        scene, handle = tasked(self)
        behind_done(scene, handle)
        seen, real_done = {}, hold.done

        def done(*a, **k):
            out = real_done(*a, **k)  # its commands ran, and the run's line stands
            seen["alone"] = scene.by_hand("line", scene.session)[1]["now"]["said"]
            machine.mark(scene.where, machine.WAITING, scene.session, os.getpid())  # a prompt sent meanwhile
            seen["waiting"] = scene.by_hand("line", scene.session)[1]["now"]["said"]
            machine.unmark(scene.where, machine.WAITING, scene.session)
            return out

        with mock.patch.object(hold, "done", done):
            scene.hook("Stop", stop_hook_active=False)
        self.assertEqual(seen["alone"], words.now_commands(1))
        self.assertEqual(seen["waiting"], words.SEP.join([words.now_commands(1), words.NOW_MESSAGE_WAITS]))


class SpentTests(unittest.TestCase):
    """A check that read and passed nothing says so after its spend; one where a row passed does not."""

    def head(self, *rows) -> str:
        """The first line of the block of a check that says no to these rows."""
        scene, handle = tasked(self)
        missing(scene, *rows)
        out = done_turn(scene, handle)
        self.assertEqual(scene.standing("", TASK).tension, "open" if rows else "fulfilled")
        return (out.get("reason") or out.get("systemMessage") or "").splitlines()[0]

    def test_a_check_that_passed_nothing_says_its_spend_bought_no_pass(self):
        head = self.head(R, S)
        self.assertTrue(head.endswith(words.SEP + words.NOTHING_BOUGHT), head)

    def test_a_check_where_rows_passed_says_nothing_of_it(self):
        self.assertNotIn(words.NOTHING_BOUGHT, self.head())

    def test_a_row_that_passed_beside_one_that_did_not_says_nothing_of_it(self):
        self.assertNotIn(words.NOTHING_BOUGHT, self.head(S))  # the step did not pass, and yet a row of it did


if __name__ == "__main__":
    unittest.main()
