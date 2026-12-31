"""One line about each finished plan in Crossings, the plugin that keeps what was said in a project. The hook of the
first message after a plan finished leaves the request for it to the band, once, which passes it on to Claude only while
Crossings keeps what is said in that very project (`tests/band.test.tsx`). Nothing of Crossings is read or written here,
no turn is begun for it, and none is held open."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import os
import unittest
from unittest import mock

from desk import Desk
from reviewed import FINDS, HITS, KEEPS, LISTED, ONE, SORTED, TWO, answers, ends, planned, work
from scene import SEEN, Scene, by_command, declared, entry, lay, on_item
from test_finished_stays_closed import COUNTED, COUNTS, FIND_PY, KEEP_PY, THREE, close, next_plan
from test_settled_by_you import SILENT, answered

from frameloop import finish, hooks, ledger, machine, proposal, words

NAME = "Crossings"


def asked(scene, began=None) -> list:
    """What the next message leaves for the band to pass on to the session where Crossings is on, a line a plan; the
    session began in the folder `began`. Neither the session nor the person is told any of it by the hook."""
    with mock.patch.dict(os.environ, {hooks.HOST_PROJECT: str(began or scene.project)}):
        out = scene.hook("UserPromptSubmit", prompt="Go on.", **{hooks.ROOT: str(scene.project)})
    assert NAME not in json.dumps(out), out
    return left(scene)


def left(scene) -> list:
    said = scene.by_hand("line", scene.session)[1].get("keeps")
    return said.split("\n") if said else []


def finished(test, waits=None, **plan):
    """A plan of two steps finished in one turn, whose end says nothing of Crossings and holds nothing open; with
    another that `waits` in the picker since before, whose rows the person approves right after."""
    scene = planned(test, **plan)
    kept = scene.propose(waits, current=True)["id"] if waits else None
    answers(scene, "yes")
    work(scene, KEEPS, KEEP_PY)
    work(scene, FINDS, FIND_PY)
    out, _ = ends(scene)
    test.assertNotIn("decision", out)
    test.assertNotIn(NAME, json.dumps(out))
    if kept:
        every = range(len(scene.by_hand("show", kept)[1]["proposal"]["items"]))
        code, said = scene.approving(kept, "--ticked", ",".join(map(str, every)))
        test.assertEqual(code, 0, said)
    return scene


class OnceTests(unittest.TestCase):
    def test_the_first_message_after_a_plan_finished_asks_for_one_line_and_no_later_one_does(self):
        scene = finished(self)
        (said,) = asked(scene)
        self.assertEqual(said, words.plan_ended([[ONE, "rests"], [TWO, "rests"]], []))
        self.assertIn(f"the plan of «{ONE}» · 2 of 2 tasks passed", said)
        self.assertNotIn(SORTED, said)  # no other row of the plan, and none of its code
        self.assertNotIn(KEEP_PY.strip(), said)
        self.assertEqual(asked(scene), [])  # and the line the band reads holds it no more
        scene.write("keep.py", "nothing = None\n")
        self.assertNotIn(NAME, json.dumps(ends(scene)[0]))
        self.assertEqual(asked(scene), [])
        scene.hook("SessionEnd", reason="other")
        scene.session = f"{scene.session}-next"
        self.assertNotIn(NAME, json.dumps(scene.hook("SessionStart", source="startup")))
        self.assertEqual(asked(scene), [])

    def test_no_line_is_asked_for_while_a_step_is_still_to_do(self):
        scene = planned(self)
        answers(scene, "yes")
        work(scene, KEEPS, KEEP_PY)
        ends(scene)
        self.assertEqual(asked(scene), [])

    def test_the_next_event_of_the_turn_takes_it_out_of_the_line_again(self):
        scene = finished(self)
        self.assertEqual(len(asked(scene)), 1)
        scene.call(lambda: None)
        self.assertEqual(left(scene), [])  # so a message whose hook failed finds none left from before

    def test_a_first_task_of_any_length_leaves_the_request_whole(self):
        long = "Notes stay in the order that they came in, " * 60 + "always."
        (said,) = asked(finished(self, tasks=(long, TWO)))
        self.assertLess(len(said), len(words.PLAN_ENDED) + 100)
        self.assertIn("the plan of «Notes stay in the order that they came in, Notes stay", said)
        self.assertIn("…» · 2 of 2 tasks passed", said)
        self.assertTrue(said.endswith(words.PLAN_ENDED.split("{tasks}")[1]), said)

    def test_a_session_that_began_in_another_project_is_asked_nothing(self):
        scene, other = finished(self), planned(self)
        self.assertEqual(asked(scene, began=other.project), [])  # its door would keep the line in the other's home
        self.assertEqual(asked(scene), [])
        scene = finished(self)
        (scene.project / "docs").mkdir()
        self.assertEqual(len(asked(scene, began=scene.project / "docs")), 1)  # a folder of the same project

    def test_a_message_kept_with_no_snapshot_leaves_it_to_the_next(self):
        scene = finished(self)
        with mock.patch.object(hooks.work, "snapshot", side_effect=hooks.work.Filters()):
            self.assertEqual(asked(scene), [])
        self.assertEqual(len(asked(scene)), 1)


class HowItEndedTests(unittest.TestCase):
    def test_tasks_passed_closed_and_not_reviewed_are_told_apart(self):
        steps = [(KEEPS, {SORTED: "T1", LISTED: "T1"}), (FINDS, {HITS: "T2"}), (COUNTS, {COUNTED: "T3"})]
        scene = planned(self, steps=steps, tasks=(ONE, TWO, THREE))
        close(scene, THREE)
        asked(scene)
        answers(scene, "yes", SILENT)
        work(scene, KEEPS, KEEP_PY)
        work(scene, FINDS, FIND_PY)
        ends(scene)
        self.assertEqual(asked(scene), [])  # its second step waits for the person
        ends(scene)
        answered(scene, 0)
        (said,) = asked(scene)  # with the very message that says what they answered, as that finished it
        self.assertIn("2 of 3 tasks settled · 1 passed · 1 closed by the person · 1 not reviewed", said)
        self.assertEqual(asked(scene), [])

    def test_a_plan_finished_with_the_check_off_is_never_told_as_passed(self):
        (said,) = asked(finished(self, on=False))
        self.assertIn("2 of 2 tasks skipped", said)
        self.assertNotIn("of 2 tasks passed", said)

    def test_a_plan_with_no_task_left_in_it_asks_for_nothing(self):
        self.assertEqual(
            asked(finished(self, tasks=(), steps=[(KEEPS, {SORTED: "U"}), (FINDS, {HITS: "U"})], rule=("a",)))[1:], []
        )

    def test_a_plan_that_left_before_the_message_is_told_all_the_same(self):
        scene = finished(self, waits=next_plan())  # its approval takes the finished one out of the plan file
        self.assertNotIn(ONE, json.dumps(scene.framed(), ensure_ascii=False))
        (said,) = asked(scene)
        self.assertIn(ONE, said)
        self.assertNotIn(THREE, said)

    def test_a_plan_opened_again_before_the_message_waits_until_it_finishes(self):
        reason = {"words": "Count them as well.", "about": ONE}
        items = [
            declared("T1", ONE),
            entry("R11", SORTED, rests=[on_item("T1")]),
            entry("R19", COUNTED, rests=[on_item("T1")]),
        ]
        scene = finished(self, waits={**lay(items, [(KEEPS, ["R11", "R19"])]), "reason": reason})
        self.assertEqual(asked(scene), [])
        work(scene, KEEPS, KEEP_PY + "count = len(notes)\n")
        ends(scene)
        self.assertEqual(len(asked(scene)), 1)
        self.assertEqual(asked(scene), [])


class ExtraTests(unittest.TestCase):
    def test_an_extra_is_counted_as_it_ended_and_breaks_no_message(self):
        for on, ended in ((True, "passed"), (False, "skipped")):
            for check in (SEEN, by_command("Run them.", "true")):
                for beside in (False, True):
                    with self.subTest(on=on, check=check["how"], beside=beside):
                        scene = self._finished(on, check, beside)
                        said = asked(scene)
                        self.assertNotIn("broke", [row.get("event") for row in hooks._recorded(scene.where)])
                        total = "2 of 2 tasks" if beside else "1 of 1 task"
                        self.assertEqual([f"{total} {ended}" in each for each in said], [True], said)
                        self.assertEqual(asked(scene), [])

    def test_one_that_an_earlier_build_noted_as_unread_is_told_as_skipped(self):
        scene = self._finished(False, SEEN, False)
        rows = json.loads(json.dumps(hooks._recorded(scene.where)))
        (noted,) = (row for row in rows if row.get("event") == finish.NOTED)
        noted["plans"] = {plan: [[FINDS, "unread"]] for plan in noted["plans"]}  # as that build logged it
        self.assertEqual(
            finish.brought_up(hooks.see(scene.project), scene.session, rows, {}), [([[FINDS, "skipped"]], [])]
        )

    def _finished(self, on, check, beside):
        """A plan of one extra, alone or `beside` a task, that finished in one turn with the check on or off."""
        items, order = [entry("W1", HITS, check)], [(FINDS, ["W1"])]
        if beside:
            items = [declared("T1", ONE), entry("R1", SORTED, rests=[on_item("T1")]), *items]
            order = [(KEEPS, ["R1"]), *order]
        scene = Scene(self)
        scene.write("README.md", "A list of notes.\n")
        plan = ledger.proposal_of(lay(items, order))
        ident, path = proposal.keep(scene.where, plan)
        scene.ticked(ident, range(len(plan["items"])), proposal.shown(path.read_bytes()))
        machine.set_switch(scene.where, on)
        scene.hook("UserPromptSubmit", prompt="Made up.")
        answers(scene, "yes")
        for step, text in ((KEEPS, KEEP_PY), (FINDS, FIND_PY))[not beside :]:
            work(scene, step, text)
        ends(scene)
        return scene


class WhoseTests(unittest.TestCase):
    def test_another_session_at_work_is_not_asked_until_the_one_that_finished_it_has_ended(self):
        desk = Desk(self)
        scene = desk.by("s1")
        answers(scene, "yes")
        work(scene, KEEPS, KEEP_PY)
        work(scene, FINDS, FIND_PY)
        ends(scene)
        self.assertEqual(asked(desk.by("s1-other")), [])
        desk.by("s1").hook("SessionEnd", reason="other")
        self.assertEqual(len(asked(desk.by("s1-other"))), 1)
        self.assertEqual(asked(desk.by("s1-other")), [])

    def test_two_sessions_that_read_the_log_before_either_took_it_up_do_not_both_ask(self):
        desk = Desk(self, sessions=("s1-third", "s1-other", "s1"))
        scene = desk.by("s1")
        answers(scene, "yes")
        work(scene, KEEPS, KEEP_PY)
        work(scene, FINDS, FIND_PY)
        ends(scene)
        scene.hook("SessionEnd", reason="other")
        seen, rows = hooks.see(scene.project), hooks._recorded(scene.where)  # as both read them at once
        took = [finish.brought_up(seen, session, rows, {}) for session in ("s1-other", "s1-third")]
        self.assertEqual(took, [[([[ONE, "rests"], [TWO, "rests"]], [])], []])
        self.assertEqual([len(row["plans"]) for row in self._rows(scene)], [1])

    def test_nothing_is_asked_for_that_cannot_be_noted_as_asked(self):
        for raised in (machine.Locked(), OSError(28, "No space left on device"), machine.Linked("a link")):
            with self.subTest(raised=type(raised).__name__):
                scene = finished(self)
                seen, rows = hooks.see(scene.project), hooks._recorded(scene.where)
                where = {"side_effect": raised}
                with mock.patch.object(finish.watch.machine, "_locked", **where):
                    self.assertEqual(finish.brought_up(seen, scene.session, rows, {}), [])
                self.assertEqual(self._rows(scene), [])
                self.assertEqual(len(asked(scene)), 1)  # the next message has it

    def test_the_last_plan_is_asked_about_once_it_has_left_the_plan_file(self):
        scene = finished(self)
        (scene.project / ".frame" / "frame.json").unlink()  # as another client leaves it once its last plan is finished
        self.assertEqual(len(asked(scene)), 1)
        self.assertEqual(asked(scene), [])

    @staticmethod
    def _rows(scene) -> list:
        return [row for row in machine.logged(scene.where) if row.get("event") == finish.BROUGHT]

    def test_a_row_another_hand_wrote_asks_for_nothing(self):
        scene = planned(self)
        row = {"event": finish.NOTED, "session": scene.session, "plans": {"0" * 64: [[ONE, "rests"]]}}
        machine.log(scene.where, row)
        self.assertEqual(asked(scene), [])

    def test_one_the_record_could_not_keep_is_asked_about_once_it_is_kept(self):
        with mock.patch.object(finish.watch, "kept", side_effect=self._no_record(finish.watch.kept)):
            scene = finished(self)
        self.assertEqual(len(asked(scene)), 1)
        self.assertEqual(asked(scene), [])

    @staticmethod
    def _no_record(kept):
        def held(where, names, *rest, **more):
            return False if machine.FINISHED in names else kept(where, names, *rest, **more)

        return held


if __name__ == "__main__":
    unittest.main()
