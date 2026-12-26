"""What the picker asks where a plan was once sent back: a third open plan, a task no work serves, work with no check,
Git filters nobody trusted, and a changed check whose plan has moved. Each is the person's own answer, and a no writes
nothing."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import shlex
import unittest

from scene import Scene, declared, entry, lay, on_item
from test_amend import amending, approved, holds
from test_judged import tasked
from test_pieces import R, S
from test_plans import PA, PB, A, B, D, F, approve, command_plan, finished_frame

from frameloop import claims, hooks, ledger, machine, piece, steps, words

THIRD = "Notes can be found by a word."
FOURTH = "Notes can be printed."


class ThirdPlanTests(unittest.TestCase):
    """A plan past the two open ones is asked, and written at the person's yes, given as how many stand open beside."""

    def two_open(self) -> Scene:
        scene = Scene(self)
        approve(scene, command_plan("Count", PA, "A1", "The command passes."))
        approve(scene, command_plan("Export", PB, "B1", F))
        return scene

    def beside(self, scene: Scene, ident: str) -> list:
        code, said = scene.by_hand("show", ident)
        self.assertEqual(code, 0, said)
        self.assertNotIn("closes", said["proposal"])  # none is offered to close
        return said["beside"]

    def test_a_third_plan_is_written_beside_the_two_at_a_yes(self):
        scene = self.two_open()
        third = scene.propose(command_plan("Search", THIRD, "C1", D))
        self.assertEqual(self.beside(scene, third["id"]), [PA, PB])  # each open plan by its first task
        before = (scene.project / claims.file_of("")).read_bytes()
        code, said = scene.approving(third["id"], "--ticked", "0")
        self.assertEqual((code, said["said"]), (1, words.frame_full(2)))  # never asked: no yes
        self.assertEqual((scene.project / claims.file_of("")).read_bytes(), before)
        code, said = scene.approving(third["id"], "--ticked", "0", "--beside", "2")
        self.assertEqual(code, 0, said)
        self.assertEqual(len(claims.plans(scene.framed())), 3)
        reason = {"words": "The search misses a word.", "about": THIRD}  # laid out again, it is no plan more
        again = scene.propose({**command_plan("Search", THIRD, "C2", B), "reason": reason})
        self.assertEqual(self.beside(scene, again["id"]), [])

    def test_a_plan_that_lost_its_room_since_is_asked_again(self):
        scene = Scene(self)
        approve(scene, command_plan("Count", PA, "A1", "The command passes."))
        second = scene.propose(command_plan("Export", PB, "B1", F))
        third = scene.propose(command_plan("Search", THIRD, "C1", D))
        self.assertEqual(self.beside(scene, third["id"]), [])  # one plan is open: nothing to ask
        self.assertEqual(scene.approving(second["id"], "--ticked", "0")[0], 0)
        code, said = scene.approving(third["id"], "--ticked", "0")
        self.assertEqual((code, said["said"]), (1, words.frame_full(2)))
        self.assertEqual(self.beside(scene, third["id"]), [PA, PB])  # and now it is asked
        fourth = scene.propose(command_plan("Print", FOURTH, "E1", "The print passes."))
        self.assertEqual(scene.approving(third["id"], "--ticked", "0", "--beside", "2")[0], 0)
        code, said = scene.approving(fourth["id"], "--ticked", "0", "--beside", "2")  # three are open now, not two
        self.assertEqual((code, said["said"]), (1, words.frame_full(3)))
        self.assertEqual(self.beside(scene, fourth["id"]), [PA, PB, THIRD])

    def test_a_plan_brought_back_after_it_left_asks_as_a_new_one(self):
        scene = self.two_open()
        reason = {"words": "Count them twice.", "about": PA}
        again = scene.propose({**command_plan("Count", PA, "A2", "The count passes twice."), "reason": reason})
        self.assertEqual(self.beside(scene, again["id"]), [])  # its plan stands: it is no plan more
        close = scene.propose({"title": "Close", "reason": {"words": "No longer wanted.", "about": PA}})
        self.assertEqual(scene.approving(close["id"], "--ticked", "0")[0], 0)
        third = scene.propose(command_plan("Search", THIRD, "C1", D))
        self.assertEqual(scene.approving(third["id"], "--ticked", "0")[0], 0)  # and the closed one leaves
        self.assertEqual(self.beside(scene, again["id"]), [PB, THIRD])
        self.assertEqual(scene.approving(again["id"], "--ticked", "0", "--beside", "2")[0], 0)
        self.assertEqual(len(claims.plans(scene.framed())), 3)

    def test_a_plan_finished_since_takes_the_question_away(self):
        scene = Scene(self)
        scene.frame(finished_frame(A))  # finished: it leaves at the next approval, and counts toward nothing
        scene.write("README.md")
        scene.commit()
        scene.approve("")
        approve(scene, command_plan("Export", PB, "B1", F))
        third = scene.propose(command_plan("Search", THIRD, "C1", D))
        self.assertEqual(self.beside(scene, third["id"]), [])
        self.assertEqual(scene.approving(third["id"], "--ticked", "0")[0], 0)


SORTS, TAGGED, SHOWN = (
    "The list sorts notes by date.",
    "Every note is stored with its tags.",
    "The list shows each tag.",
)
SORTED, KEPT = "Notes are sorted.", "Tags are kept."  # the steps


class LaterTests(unittest.TestCase):
    """A task no work of a plan serves is asked of the person, and left for later at their yes: kept among what was
    found as their words, so it holds no plan open, until work is laid out under it."""

    def plan(self, items, order, reason=None) -> dict:
        return lay(items, order, reason=reason, asked=f"{PA} {PB}")

    def two_tasks(self) -> Scene:
        """A plan approved with a step under each of two tasks."""
        scene = Scene(self)
        rows = [declared("T1", PA), declared("T2", PB), entry("S1", SORTS, rests=[on_item("T1")])]
        rows.append(entry("G1", TAGGED, rests=[on_item("T2")]))
        approve(scene, self.plan(rows, [(SORTED, ["S1"]), (KEPT, ["G1"])]), "0,1,2,3")
        return scene

    def shown(self, scene: Scene, said: dict) -> dict:
        self.assertIsNotNone(said["id"], said)
        return scene.by_hand("show", said["id"])[1]

    def approved(self, scene: Scene, said: dict) -> dict:
        """The frame once every row of a plan is approved: its tasks, and what of it the person left for later."""
        rows = ",".join(str(n) for n in range(len(self.shown(scene, said)["proposal"]["items"])))
        code, answer = scene.approving(said["id"], "--ticked", rows)
        self.assertEqual(code, 0, answer)
        frame = scene.framed()
        tasks = [each["words"] for each in frame["claims"] if each["owner"] == "parts"]
        return {"tasks": tasks, "later": [each["words"] for each in self.later(frame)], "frame": frame}

    def later(self, held: dict) -> list:
        return [each for each in held["found"] if each["provenance"] == "declared"]

    def test_a_task_no_work_serves_is_asked_and_left_for_later(self):
        scene = Scene(self)
        rows = [declared("T1", PA), declared("T2", PB), entry("S1", SORTS, rests=[on_item("T1")])]
        said = scene.propose(self.plan(rows, [(SORTED, ["S1"])]))
        self.assertEqual(said["said"].split("\n")[1:], [words.mended(PB, "unserved")])
        held = self.shown(scene, said)["proposal"]
        self.assertEqual([each["words"] for each in held["items"]], [PA, SORTED])
        self.assertEqual([(each["id"], each["words"]) for each in self.later(held)], [("T2", PB)])
        after = self.approved(scene, said)
        self.assertEqual((after["tasks"], after["later"]), ([PA], [PB]))

    def test_a_task_a_step_was_moved_from_is_asked_too(self):
        scene = self.two_tasks()
        reason = {"words": "Sorting is for the tags.", "about": SORTED}
        for about in (SORTED, PA):  # the step named, or the task it is taken from
            with self.subTest(about=about):
                rows = [declared("T2", PB), entry("S1", SORTS, rests=[on_item("T2")])]
                rows.append(entry("G1", TAGGED, rests=[on_item("T2")]))
                sent = self.plan(rows, [(SORTED, ["S1"]), (KEPT, ["G1"])], {**reason, "about": about})
                said = scene.propose(sent)
                shown = self.shown(scene, said)
                self.assertEqual([each["words"] for each in self.later(shown["proposal"])], [PA])
                self.assertEqual(shown["leaves"], [])  # asked once, as a task for later, never as a row left out too
                self.assertIn(words.mended(PA, "unserved"), said["said"].split("\n"))
        after = self.approved(scene, said)
        self.assertEqual((after["tasks"], after["later"]), ([PB], [PA]))
        self.assertEqual(len(claims.plans(after["frame"])), 1)

    def test_a_thing_found_about_a_task_serves_it_with_no_work(self):
        seen = entry(
            "F1", "Tags are in a file.", None, [on_item("T2")], "evidence", "source_supported", "observed", "evidence"
        )
        rows = [declared("T1", PA), declared("T2", PB), entry("S1", SORTS, rests=[on_item("T1")]), seen]
        fresh = Scene(self)
        said = fresh.propose(self.plan(rows, [(SORTED, ["S1"])]))
        self.assertEqual(ledger.put_off(self.shown(fresh, said)["proposal"]), {"T2": PB})
        scene = self.two_tasks()  # and where the work it had is moved to another task
        rows = [declared("T1", PA), rows[2], entry("G1", TAGGED, rests=[on_item("T1")]), seen]
        sent = self.plan(rows, [(SORTED, ["S1"]), (KEPT, ["G1"])], {"words": "Tags are for the list.", "about": PA})
        after = self.approved(scene, scene.propose(sent))
        self.assertEqual((after["tasks"], after["later"]), ([PA], [PB]))  # never both, open with no work for good

    def test_a_task_listed_with_its_work_unnamed_keeps_that_work(self):
        scene = self.two_tasks()
        rows = [declared("T1", PA), declared("T2", PB), entry("G2", SHOWN, rests=[on_item("T2")])]
        said = scene.propose(self.plan(rows, [(KEPT, ["G2"])], {"words": "Tags are to be seen.", "about": PB}))
        self.assertIn(words.mended(PA, "stays"), said["said"].split("\n"))
        shown = self.shown(scene, said)
        self.assertEqual((self.later(shown["proposal"]), shown["leaves"]), ([], [TAGGED]))
        after = self.approved(scene, said)
        self.assertEqual(sorted(after["tasks"]), sorted([PA, PB]))
        self.assertIn(SORTED, [each["words"] for each in after["frame"]["claims"]])

    def test_an_approved_task_called_a_thing_found_stays_a_task(self):
        scene = self.two_tasks()
        row = entry("G2", SHOWN, rests=[on_item("T2")])
        for source in ("declared", "source_supported"):
            with self.subTest(source=source):
                thing = {**declared("T1", PA), "role": "evidence", "provenance": source, "status": "observed"}
                sent = self.plan([thing, declared("T2", PB), row], [(KEPT, ["G2"])], {"words": "Seen.", "about": PB})
                said = scene.propose(sent)
                shown = self.shown(scene, said)
                self.assertEqual((shown["proposal"]["found"], shown["leaves"]), ([], [TAGGED]))
                self.assertIn(words.mended(PA, "stays"), said["said"].split("\n"))
        self.assertIn(PA, self.approved(scene, said)["tasks"])

    def test_work_laid_out_under_a_task_left_for_later_takes_it_up(self):
        scene = Scene(self)
        rows = [declared("T1", PA), declared("T2", PB), entry("S1", SORTS, rests=[on_item("T1")])]
        self.approved(scene, scene.propose(self.plan(rows, [(SORTED, ["S1"])])))
        reason = {"words": "Tags are wanted now.", "about": PA}
        listed = scene.propose(self.plan(rows, [(SORTED, ["S1"])], reason))
        self.assertEqual(self.later(self.shown(scene, listed)["proposal"]), [])  # listed again: never asked twice
        rows = [*rows, entry("G1", TAGGED, rests=[on_item("T9")])]
        rows[1] = declared("T9", PB)  # under a name of its own
        after = self.approved(scene, scene.propose(self.plan(rows, [(SORTED, ["S1"]), (KEPT, ["G1"])], reason)))
        self.assertEqual((sorted(after["tasks"]), after["later"]), (sorted([PA, PB]), []))

    def test_a_task_left_for_later_holds_no_plan_open(self):
        scene = Scene(self)
        rows = [declared("T1", PA), declared("T2", PB), entry("S1", SORTS, rests=[on_item("T1")])]
        self.approved(scene, scene.propose(self.plan(rows, [(SORTED, ["S1"])])))
        self.assertEqual([said for _, _, said in piece.numbered(claims.load(scene.project))[0]], [PA])
        close = scene.propose({"title": "Close", "reason": {"words": "No longer wanted.", "about": PA}})
        code, answer = scene.approving(
            close["id"], "--ticked", ",".join(str(n) for n in range(len(self.shown(scene, close)["proposal"]["items"])))
        )
        self.assertEqual(code, 0, answer)
        plan = claims.plan_of(scene.framed()["claims"][0])
        self.assertEqual(hooks.finished(hooks.see(scene.project)), {plan})


class NoCheckTests(unittest.TestCase):
    """Work that says in no way how it is checked opens in the picker, and the person says whether reading the change
    is enough for it: at their yes its review reads the row as any other."""

    def plan(self, check, reason=None, **more) -> dict:
        row = {**entry("S1", SORTS, check, [on_item("T1")]), **more}
        rows = [declared("T1", PA), row, entry("S2", SHOWN, rests=[on_item("T1")])]
        return lay(rows, [(SORTED, ["S1", "S2"])], reason=reason)

    def parts(self, scene: Scene, said: dict) -> list:
        self.assertIsNotNone(said["id"], said)
        items = scene.by_hand("show", said["id"])[1]["proposal"]["items"]
        return [(part["words"], part["check"]["how"], part.get("ask")) for part in items[1]["ledger"]["parts"]]

    def test_work_with_no_check_is_kept_and_asks_the_person(self):
        asked = [(SORTS, "seen", words.READ_ASK), (SHOWN, "seen", None)]
        for check in (None, {}, "", {"how": None, "words": ""}, {"how": "review", "words": "Someone reads it."}):
            with self.subTest(check=check):
                scene = Scene(self)
                said = scene.propose(self.plan(check))
                self.assertEqual(self.parts(scene, said), asked)
                self.assertEqual(said["said"].split("\n")[1:], [words.mended(SORTS, "unchecked")])

    def test_what_needs_no_check_and_what_lacks_half_of_one_are_as_before(self):
        scene = Scene(self)
        for more in ({"opening": True}, {"role": "unknown"}):
            with self.subTest(more):
                said = scene.propose(self.plan(None, **more))
                self.assertNotIn(words.READ_ASK, json.dumps(scene.by_hand("show", said["id"])[1], ensure_ascii=False))
        said = scene.propose(self.plan({"how": "command", "words": "Run it."}))  # which command, only the agent knows
        self.assertEqual((said["id"], len(said["faults"])), (None, 1))

    def test_at_a_yes_the_review_reads_it_and_it_is_not_asked_again(self):
        scene = Scene(self)
        said = scene.propose(self.plan(None))
        self.assertEqual(scene.approving(said["id"], "--ticked", "0,1")[0], 0)
        step = next(each for each in scene.framed()["claims"] if each["owner"] == "work")
        self.assertEqual([each["words"] for each in steps.part_claims(step)], [SORTS, SHOWN])
        again = scene.propose(self.plan(None, {"words": "Sort it by name.", "about": PA}))
        self.assertIn([SORTS, words.READ_ASK], scene.by_hand("show", again["id"])[1]["settled"])


class FilterTests(unittest.TestCase):
    """Git filters nobody trusted: the person's message is kept, the plan opens, and the picker asks once whether they
    may run. Only the person's own press trusts them, and at a no the plan is written and no snapshot runs them."""

    def filtered(self, scene: Scene):
        """A clean filter that copies each trace file it cleans beside the project, so the copy shows it ran."""
        marker = scene.outside / "clean-ran.txt"
        scene.git("config", "filter.trace.clean", f"tee {shlex.quote(str(marker))}")
        scene.write(".gitattributes", "*.trace filter=trace\n")
        scene.write("kept.trace", "as it was\n")
        scene.commit("A filter for trace files")
        marker.unlink(missing_ok=True)
        return marker

    def test_with_nobody_asked_yet_the_person_is_told_once_a_session(self):
        scene = Scene(self)
        self.filtered(scene)
        self.assertNotIn("systemMessage", scene.hook("SessionStart") or {})
        first = scene.hook("UserPromptSubmit", prompt="Keep my notes in order.")
        self.assertEqual(first["systemMessage"], words.FILTERS_ASKED)
        scene.write("notes.py", "first = 1\n")
        self.assertEqual(scene.hook("Stop", stop_hook_active=False) or {}, {})  # nor beside the answer
        again = scene.hook("UserPromptSubmit", prompt="Go on.")
        self.assertNotIn("systemMessage", again)
        self.assertIn(words.FILTERS_ASKED, again["hookSpecificOutput"]["additionalContext"])  # the session, as ever
        live = machine.live(scene.where, scene.session)
        self.assertEqual(
            (live.get("alert"), live["faults"]), (None, [words.FILTERS_ASKED])
        )  # `/frame-loop` tells it still

    def asked(self, scene: Scene, ident: str) -> list:
        code, said = scene.by_hand("show", ident)
        self.assertEqual(code, 0, said)
        return said["filters"]

    def yes(self, scene: Scene, ident: str) -> str:
        """A yes as the band sends it: the very commands the picker showed."""
        return json.dumps(self.asked(scene, ident))

    def test_the_message_is_kept_and_the_plan_opens_asking_once(self):
        scene = Scene(self)
        marker = self.filtered(scene)
        told = scene.hook("UserPromptSubmit", prompt="Keep my notes in order.")
        self.assertEqual(told["systemMessage"], words.FILTERS_ASKED)
        self.assertEqual(len(hooks.prompts(scene.where)), 1)  # the request a plan is laid out for
        said = scene.propose(command_plan("Count", PA, "A1", "The command passes."), current=True)
        self.assertIsNotNone(said["id"], said)
        self.assertEqual(self.asked(scene, said["id"]), [f"filter.trace.clean tee {marker}"])
        self.assertFalse(marker.exists())  # asking runs nothing

    def test_at_a_yes_the_filters_run_and_are_not_asked_about_again(self):
        scene = Scene(self)
        marker = self.filtered(scene)
        scene.hook("UserPromptSubmit", prompt="Keep my notes in order.")
        said = scene.propose(command_plan("Count", PA, "A1", "The command passes."), current=True)
        code, answer = scene.approving(said["id"], "--ticked", "0", "--filters", self.yes(scene, said["id"]))
        self.assertEqual(answer["said"].splitlines()[-1], words.FILTERS_TRUSTED)  # done, not asked
        self.assertEqual(code, 0, answer)
        self.assertTrue(machine.filters_on(scene.where))
        scene.declare("", PA)
        scene.write("notes.trace", "first\n")
        scene.done(PA)
        self.assertNotIn(words.FILTERS_UNTRUSTED, scene.ended())
        self.assertEqual(marker.read_text("utf-8"), "first\n")
        again = scene.propose(command_plan("Export", PB, "B1", F))
        self.assertEqual(self.asked(scene, again["id"]), [])

    def test_at_a_no_the_plan_is_written_and_no_snapshot_runs_them(self):
        scene = Scene(self)
        marker = self.filtered(scene)
        machine.set_switch(scene.where, True)  # the check on, so an approval looks at the work
        scene.hook("UserPromptSubmit", prompt="Keep my notes in order.")
        said = scene.propose(command_plan("Count", PA, "A1", "The command passes."), current=True)
        code, answer = scene.approving(said["id"], "--ticked", "0", "--filters", "off")
        self.assertEqual(code, 0, answer)
        self.assertEqual(len(claims.plans(scene.framed())), 1)
        scene.person(lambda: scene.write("notes.trace", "first\n"))
        self.assertFalse(marker.exists())
        self.assertFalse(machine.filters_on(scene.where))
        again = scene.propose(command_plan("Export", PB, "B1", F))  # over an open plan, its work never looked at
        self.assertIsNotNone(again["id"], again)
        self.assertEqual(self.asked(scene, again["id"]), [])  # answered: asked once

    def test_only_the_persons_own_press_trusts_them(self):
        scene = Scene(self)
        self.filtered(scene)
        scene.hook("UserPromptSubmit", prompt="Keep my notes in order.")
        said = scene.propose(command_plan("Count", PA, "A1", "The command passes."), current=True)
        yes = self.yes(scene, said["id"])
        code, _ = scene.approving(said["id"], "--ticked", "0", "--filters", yes, marked=True)  # as a hook's child
        self.assertEqual((code, machine.filters_on(scene.where)), (1, False))
        code, answer = scene.approving(said["id"], "--ticked", "0")  # a press that answers nothing of them
        self.assertEqual((code, machine.filters_on(scene.where)), (0, False), answer)
        again = scene.propose(command_plan("Export", PB, "B1", F))
        for said in ("on\n", "off\n"):  # another hand's word, a yes or a no: no answer of theirs
            (scene.where / machine.FILTERS).write_text(said, "utf-8")
            self.assertEqual(len(self.asked(scene, again["id"])), 1, said)

    def test_a_yes_trusts_only_the_commands_it_was_shown(self):
        scene = Scene(self)
        self.filtered(scene)
        scene.hook("UserPromptSubmit", prompt="Keep my notes in order.")
        said = scene.propose(command_plan("Count", PA, "A1", "The command passes."), current=True)
        yes = self.yes(scene, said["id"])
        code, _ = scene.by_hand("approve", said["id"], "--ticked", "0", "--shown", "0" * 64, "--filters", yes)
        self.assertEqual((code, machine.filters_on(scene.where)), (1, False))  # another plan than the one shown
        other = scene.outside / "other.txt"
        scene.git("config", "filter.trace.clean", f"tee {shlex.quote(str(other))}")  # changed since it was shown
        code, answer = scene.approving(said["id"], "--ticked", "0", "--filters", yes)
        self.assertEqual((code, answer["written"], machine.filters_on(scene.where)), (1, [], False), answer)
        self.assertNotEqual(scene.approving(said["id"], "--ticked", "0", "--filters", "null")[0], 0)  # no answer at all
        scene.write("notes.trace", "first\n")
        scene.hook("UserPromptSubmit", prompt="Go on.")
        self.assertFalse(other.exists())
        self.assertEqual(self.asked(scene, said["id"]), [f"filter.trace.clean tee {other}"])  # asked of it as it is now

    def test_after_a_no_a_new_session_is_told_with_the_check_off_too(self):
        scene = Scene(self)
        self.filtered(scene)
        scene.hook("UserPromptSubmit", prompt="Keep my notes in order.")
        said = scene.propose(command_plan("Count", PA, "A1", "The command passes."), current=True)
        self.assertEqual(scene.approving(said["id"], "--ticked", "0", "--filters", "off")[0], 0)
        scene.session = "a-new-one"  # whose band line counts the frame anew, and a count takes a snapshot too
        self.assertEqual(scene.by_hand("line", scene.session), (0, {"line": None}))  # none to give before its prompt
        told = scene.hook("UserPromptSubmit", prompt="Go on.")
        self.assertIn(words.FILTERS_UNTRUSTED, told["hookSpecificOutput"]["additionalContext"])
        self.assertEqual(machine.live(scene.where, scene.session)["alert"], words.FILTERS_UNTRUSTED)

    def test_after_a_no_the_person_is_told_only_where_a_step_was_declared_done(self):
        scene = Scene(self)
        self.filtered(scene)
        machine.set_switch(scene.where, True)
        scene.hook("UserPromptSubmit", prompt="Keep my notes in order.")
        said = scene.propose(command_plan("Count", PA, "A1", "The command passes."), current=True)
        code, answer = scene.approving(said["id"], "--ticked", "0", "--filters", "off")
        self.assertEqual((code, words.FILTERS_TRUSTED in answer["said"]), (0, False))

        def untold(name: str, **more) -> dict:
            told = scene.hook(name, **more) or {}
            self.assertNotIn(words.FILTERS_UNTRUSTED, told.get("systemMessage", ""), name)
            self.assertEqual(machine.live(scene.where, scene.session)["alert"], words.FILTERS_UNTRUSTED)  # on the band
            return told

        told = untold("UserPromptSubmit", prompt="Go on.")
        self.assertIn(words.FILTERS_UNTRUSTED, told["hookSpecificOutput"]["additionalContext"])  # the session, as ever
        scene.write("notes.py", "first = 1\n")
        untold("Stop", stop_hook_active=False)
        untold("UserPromptSubmit", prompt="Finish it.")
        scene.declare("", PA)
        scene.write("notes.py", "second = 2\n")
        scene.done(PA)
        self.assertEqual(scene.hook("Stop", stop_hook_active=False), {"systemMessage": words.FILTERS_UNTRUSTED})
        untold("UserPromptSubmit", prompt="And now?")
        untold("Stop", stop_hook_active=False)  # said at that turn's end alone


class AmendAgainTests(unittest.TestCase):
    """A changed check whose plan moved since: built again on the plan as it stands at the person's press, and shown
    again, never refused for it; nothing is written until they answer the one built anew."""

    def test_a_changed_check_is_built_again_on_the_plan_as_it_stands(self):
        scene, _ = tasked(self)
        first, second = amending(scene)[1], amending(scene, said=S, command="test -n s")[1]
        self.assertEqual(approved(scene, second["id"])[0], 0)  # the plan moved under the first
        code, said = approved(scene, first["id"])
        self.assertEqual((code, said["faults"]), (1, []), said)  # no approval: the one built again is shown
        self.assertNotIn(said["id"], (first["id"], second["id"]))
        self.assertNotIn(R, [hold["words"] for hold in holds(scene)])  # nothing written: the new one waits for a yes
        before, now = (scene.by_hand("show", each)[1]["proposal"] for each in (first["id"], said["id"]))
        same = ("target", "replaces", "by", "piece")
        self.assertEqual([now["amend"][key] for key in same], [before["amend"][key] for key in same])
        self.assertEqual(now["reason"]["words"], before["reason"]["words"])
        self.assertEqual(approved(scene, said["id"])[0], 0)
        ours = {hold["words"]: hold["command"] for hold in holds(scene) if hold["words"] in (R, S)}
        self.assertEqual(ours, {R: "true", S: "test -n s"})  # and the other change stands

    def test_a_check_no_longer_there_is_told_so_and_writes_nothing(self):
        scene, _ = tasked(self)
        first, other = amending(scene)[1], amending(scene, command="test -n r")[1]
        self.assertEqual(approved(scene, other["id"])[0], 0)  # the same check, changed already
        before = scene.framed()
        code, said = approved(scene, first["id"])
        self.assertEqual((code, said["said"], said["written"]), (1, words.AMEND_STALE, []))
        self.assertIn("no longer in the plan", said["said"])
        self.assertEqual(scene.framed(), before)


if __name__ == "__main__":
    unittest.main()
