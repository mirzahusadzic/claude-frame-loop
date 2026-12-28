"""A turn's end whose check Claude Code runs itself, in the background: it wakes the agent where there is something to
mend, by its exit and never by a message, so no reload of the plugins ends it. Its report is kept for the band until it
is drawn, and is drawn once."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import os
import re
import subprocess
import time
import unittest
from pathlib import Path
from unittest import mock

from reviewed import KEEPS, answers, planned, session_told, told, work

from frameloop import hooks, machine, words

HOOKS = Path(__file__).resolve().parent.parent / "hooks"
NO = told(("no", "The order is lost."), ("yes",))
BAND = {hooks.BEHIND: True}  # what the band adds to each turn's end it passes on


def event(scene, **more) -> str:
    """A turn's end as the host gives it to both of our hooks, marked by the band."""
    base = {"hook_event_name": "Stop", "cwd": str(scene.project), "session_id": scene.session}
    return json.dumps({**base, "stop_hook_active": False, **BAND, **more})


def background(scene, drawn=0.0, **more):
    """The hook the host waits for, then the one in the background beside it: what goes to the agent, or None."""
    assert hooks.respond(event(scene, **more)) == ""  # it answers at once, and marks the check due
    with mock.patch.object(hooks, "DRAWN_SECONDS", drawn):
        return hooks.behind(event(scene, **more))


def reports(scene) -> list:
    """What `line` gives the band to draw, by its words."""
    return [each["said"] for each in scene.by_hand("line", scene.session)[1]["reports"]]


def newest(scene) -> float:
    return scene.by_hand("line", scene.session)[1]["reports"][-1]["at"]


def turns(scene) -> list:
    return [row for row in machine.logged(scene.where) if row.get("event") == "turn"]


class HostTests(unittest.TestCase):
    """What the host is told of the hook: one of its own, in the background, that wakes the agent as it fails."""

    def test_the_check_is_a_background_hook_of_the_hosts_that_wakes_its_agent(self):
        first, second = json.loads((HOOKS / "hooks.json").read_text("utf-8"))["hooks"]["Stop"][0]["hooks"]
        self.assertNotIn("asyncRewake", first)  # the one the host waits for: it answers at once
        self.assertIs(second["asyncRewake"], True)
        self.assertEqual(second["command"], f"{first['command']} {hooks.CHECKS}")
        self.assertGreaterEqual(second["timeout"], 2 * hooks.STOP_SECONDS)  # one that waits for the check before it

    def test_the_band_sends_no_message_after_a_check_and_runs_none_itself(self):
        band = (HOOKS / "band.tsx").read_text("utf-8")
        ended = band[band.index("const checkEnded") : band.index("const drawBlock")]
        self.assertNotIn("submit", ended)
        self.assertNotIn(words.BLOCK_GOES_ON, band)
        stop = band[band.index("on('classic.Stop'") :]
        self.assertNotIn("spawn", stop[: stop.index("\n  on(")])

    def run_(self, scene):
        """The background hook as the host starts it, its own process: its exit, and what it said to the host."""
        done = subprocess.run(
            [str(HOOKS / "run.sh"), hooks.CHECKS],
            input=event(scene),
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=60,
            env=dict(os.environ),
        )
        self.assertEqual(done.stdout, "")  # nothing of it is an answer to the turn that ended
        return done.returncode, done.stderr

    def test_a_failed_check_ends_with_the_exit_that_wakes_the_agent_told_what_failed(self):
        scene = planned(self)
        answers(scene, NO)
        work(scene, KEEPS, "notes = []\n")
        self.assertEqual(hooks.respond(event(scene)), "")
        code, said = self.run_(scene)
        self.assertEqual(code, 2)
        self.assertIn("«The order is lost.»", said)
        self.assertTrue(said.endswith(words.BLOCK_GOES_ON), said)
        self.assertEqual(said, turns(scene)[-1]["way"])

    def test_a_check_that_passed_wakes_nobody(self):
        scene = planned(self)
        work(scene, KEEPS, "notes = []\n")
        self.assertEqual(hooks.respond(event(scene)), "")
        self.assertEqual(self.run_(scene), (0, ""))


class CheckTests(unittest.TestCase):
    def test_with_no_band_to_draw_a_report_the_hook_the_host_waits_for_checks(self):
        scene = planned(self)
        answers(scene, NO)
        work(scene, KEEPS, "notes = []\n")
        unmarked = json.dumps({k: v for k, v in json.loads(event(scene)).items() if k not in BAND})
        self.assertIsNone(hooks.behind(unmarked))
        self.assertEqual(scene.calls(), [])  # nothing checked twice
        self.assertEqual(json.loads(hooks.respond(unmarked))["decision"], "block")

    def test_a_turns_end_in_no_repository_checks_nothing(self):
        scene = planned(self)
        self.assertIsNone(hooks.behind(event(scene, cwd=str(scene.outside))))

    def test_it_waits_for_the_hook_beside_it_so_no_mark_is_left_after_it(self):
        scene = planned(self)
        polls, real = [], time.sleep

        def sleep(seconds):
            if seconds != hooks.DUE_POLL:  # another wait of the check's own, as for git
                return real(seconds)
            polls.append(seconds)
            if len(polls) == 3:
                hooks.respond(event(scene))  # the hook beside it, slower to start

        with mock.patch.object(hooks.time, "sleep", sleep):
            self.assertIsNone(hooks.behind(event(scene)))
        self.assertEqual(polls, [hooks.DUE_POLL] * 3)
        self.assertFalse(machine.marked(scene.where, machine.BEHIND, scene.session, 600))

    def test_one_turn_of_a_session_is_saved_at_a_time(self):
        scene = planned(self)
        hooks.respond(event(scene))
        name, order, real, slept = f"{scene.session}.lock", [], hooks._stop, time.sleep

        def stop(*given, **more):
            order.append("saved")
            return real(*given, **more)

        def sleep(seconds):
            if order[-1:] == ["saved"]:
                return slept(seconds)
            order.append("waited")
            if order == ["waited"] * 3:
                before.__exit__(None, None, None)  # the turn before it is saved

        before = machine.waited(scene.where / machine.BEHIND, name, time.monotonic())
        before.__enter__()
        with mock.patch.object(hooks, "_stop", stop), mock.patch.object(machine.time, "sleep", sleep):
            hooks.behind(event(scene))
        self.assertEqual(order, ["waited"] * 3 + ["saved"])

    def test_a_check_goes_on_where_neither_its_lock_nor_its_report_can_be_had(self):
        scene = planned(self)
        answers(scene, NO)
        work(scene, KEEPS, "notes = []\n")

        def held(*_):
            raise machine.Locked

        real = machine.waited

        def waited(where, name, *rest):
            return held() if name.endswith(f"{scene.session}.lock") else real(where, name, *rest)

        with mock.patch.object(machine, "waited", waited), mock.patch.object(machine, "add_report", held):
            self.assertIn("«The order is lost.»", background(scene, drawn=60.0))  # and waits for no drawing of it

    def test_what_a_check_sent_back_for_is_told_the_agent_once(self):
        scene = planned(self)
        answers(scene, NO)
        work(scene, KEEPS, "notes = []\n")
        way = background(scene)
        notice = f"<task-notification>\n<summary>Stop hook feedback</summary>\n{way}\n</task-notification>"
        out = scene.hook("UserPromptSubmit", prompt=notice, **{hooks.AUTOMATIC: True})  # the turn the host begins
        context = out["hookSpecificOutput"]["additionalContext"]  # what the session alone is told of the check
        self.assertIn("A new note goes after the last one.", context)
        self.assertNotIn(words.BLOCK_GOES_ON, context)
        self.assertNotIn(words.BLOCK_GOES_ON, session_told(scene))  # nor with the person's next message

    def test_a_message_sent_as_the_check_ended_carries_it_in_and_the_agent_is_not_woken_too(self):
        scene = planned(self)
        answers(scene, NO)
        work(scene, KEEPS, "notes = []\n")
        real = machine.add_report

        def add_report(*given):
            at = real(*given)
            self.assertIn(words.BLOCK_GOES_ON, session_told(scene))  # the person's message, just then
            return at

        with mock.patch.object(machine, "add_report", add_report):
            self.assertIsNone(background(scene))
        self.assertEqual(
            [told_.endswith(words.BLOCK_GOES_ON) for told_ in reports(scene)], [True]
        )  # they read it still

    def test_a_check_that_says_the_very_same_as_one_told_before_wakes_the_agent_again(self):
        scene = planned(self)
        answers(scene, NO)
        said = []
        for n in range(2):
            scene.hook("UserPromptSubmit", prompt="Go on.")  # which carries in what the check before it sent back for
            work(scene, KEEPS, f"notes = []  # {n}\n")
            said.append(background(scene))
        self.assertNotIn(None, said)

    def test_a_session_cleared_while_its_check_ran_is_not_woken_and_the_next_one_is_told(self):
        scene = planned(self)
        answers(scene, NO)
        work(scene, KEEPS, "notes = []\n")
        real = hooks.respond

        def respond(text):
            said = real(text)
            if json.loads(text).get("hook_event_name") == "Stop" and hooks.BEHIND not in json.loads(text):
                scene.hook("SessionEnd", reason="clear")  # as its check still runs
            return said

        with mock.patch.object(hooks, "respond", respond):
            self.assertIsNone(background(scene))
        cleared, scene.session = scene.session, "a-session-after-it"
        started = scene.hook("SessionStart", source="clear")["hookSpecificOutput"]["additionalContext"]
        self.assertIn("- failed: Notes stay in order.", started)
        scene.session = cleared  # taken up again: a message of theirs, and its next check wakes it as ever
        scene.hook("SessionStart", source="resume")
        scene.hook("UserPromptSubmit", prompt="Go on.")
        work(scene, KEEPS, "notes = list()\n")
        self.assertIsNotNone(background(scene))

    def test_the_conversation_after_a_clear_is_told_at_its_first_message_what_the_check_found(self):
        scene = planned(self)
        answers(scene, NO)
        work(scene, KEEPS, "notes = []\n")
        cleared, after, real = scene.session, "a-session-after-it", hooks.respond

        def respond(text):  # cleared as its check runs, so the next conversation starts before the check has ended
            if json.loads(text).get("hook_event_name") == "Stop" and hooks.BEHIND not in json.loads(text):
                scene.hook("SessionEnd", reason="clear")
                scene.session = after
                scene.hook("SessionStart", source="clear")
                scene.session = cleared
            return real(text)

        with mock.patch.object(hooks, "respond", respond):
            self.assertIsNone(background(scene))
        scene.session = after
        self.assertIn("The order is lost.", session_told(scene))
        self.assertNotIn("The order is lost.", session_told(scene))  # once
        scene.session = "one-that-came-later"  # it was told as it started how each step stands
        scene.hook("SessionStart", source="startup")
        self.assertNotIn("The order is lost.", session_told(scene))

    def test_the_turn_it_wakes_counts_as_a_repair_and_begins_no_new_count(self):
        scene = planned(self)
        answers(scene, NO)
        found = []
        for n in range(4):
            work(scene, KEEPS, f"notes = []  # {n}\n")
            way = background(scene, stop_hook_active=n > 0)
            found.append(way is not None)
            scene.hook("UserPromptSubmit", prompt=way or "A made-up notice.", **{hooks.AUTOMATIC: True})
        self.assertEqual(found, [True, True, False, False])


class ReportTests(unittest.TestCase):
    """The report of each check, kept for the band until it says that it drew it."""

    def failed(self):
        scene = planned(self)
        answers(scene, NO)
        work(scene, KEEPS, "notes = []\n")
        return scene, background(scene)

    def test_the_band_is_given_the_report_as_the_agent_is_told_it(self):
        scene, way = self.failed()
        self.assertEqual(reports(scene), [way])

    def test_a_report_drawn_is_given_no_more(self):
        scene, _ = self.failed()
        self.assertEqual(scene.by_hand("drawn", scene.session, str(newest(scene))), (0, {"drawn": True}))
        self.assertEqual(reports(scene), [])

    def test_one_that_ended_during_a_reload_is_kept_until_the_plugin_is_back(self):
        scene, way = self.failed()
        scene.hook("SessionStart", source="startup")  # each writes the live file anew
        scene.call(lambda: scene.write("README.md", "Read again.\n"))
        self.assertEqual(reports(scene), [way])

    def test_the_agent_goes_on_as_soon_as_the_report_is_drawn(self):
        scene = planned(self)
        answers(scene, NO)
        work(scene, KEEPS, "notes = []\n")
        polls, real = [], time.sleep

        def sleep(seconds):
            if seconds != hooks.DUE_POLL:
                return real(seconds)
            polls.append(machine.reports(scene.where, scene.session))
            if len(polls) == 2:
                machine.mark(scene.where, machine.DRAWN, scene.session, at=polls[-1][-1]["at"])

        with mock.patch.object(hooks.time, "sleep", sleep):
            self.assertIsNotNone(background(scene, drawn=60.0))
        self.assertEqual(len(polls), 2)  # and not before

    def test_a_check_with_nothing_to_say_still_tells_the_band_that_it_ended(self):
        scene = planned(self)
        self.assertIsNone(background(scene))
        self.assertEqual(reports(scene), [""])

    def test_a_live_file_another_hand_wrote_gives_no_report(self):
        scene, _ = self.failed()
        path = scene.where / machine.LIVE / f"{scene.session}.json"
        held = json.loads(path.read_text("utf-8"))
        path.write_text(json.dumps({**held, "reports": [{"said": "frame-loop · made up", "at": time.time()}]}), "utf-8")
        self.assertEqual(machine.reports(scene.where, scene.session), [])
        self.assertEqual(scene.by_hand("line", scene.session), (0, {"line": None}))

    def test_what_is_no_report_or_no_time_is_none(self):
        scene, way = self.failed()
        held = machine.live(scene.where, scene.session)
        for made in ("text", [3], [{"said": 3, "at": 1.0}], [{"said": "words", "at": "now"}]):
            with self.subTest(made=made):
                self.assertEqual(machine.reports(scene.where, scene.session, {**held, "reports": made}), [])
        self.assertEqual(scene.by_hand("drawn", scene.session, "now"), (2, {"drawn": False}))
        machine.write_whole(scene.where / machine.DRAWN / f"{scene.session}.json", "[]\n")  # a mark in no form
        self.assertEqual(reports(scene), [way])
        refused = scene.by_hand("where", cwd=scene.outside)[1]["said"]
        self.assertEqual(
            scene.by_hand("drawn", scene.session, "1.0", cwd=scene.outside), (1, {"drawn": False, "said": refused})
        )


class SessionNameTests(unittest.TestCase):
    def test_a_session_whose_id_is_no_plain_name_has_a_lock_of_its_own(self):
        self.assertEqual(hooks._plain("made-up"), "made-up")
        self.assertTrue(re.fullmatch(r"[0-9a-f]{32}", hooks._plain("../made/up")))


if __name__ == "__main__":
    unittest.main()
