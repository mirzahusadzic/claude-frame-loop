"""A plan brought back: what it leaves alone stays as it was, a finished task asks nothing and stays finished, and what
a step it left out had built is reviewed with the step that takes its place."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import unittest
from unittest import mock

from reviewed import (
    FINDS,
    HITS,
    KEEPS,
    LISTED,
    ONE,
    PLAN,
    RULE,
    SORTED,
    TWO,
    answers,
    asked,
    ends,
    planned,
    states,
    tasks_asked,
    told,
    work,
)
from scene import by_command, by_paths, declared, entry, lay, never_finished, on_item
from test_amend import amending
from test_other_steps import by_lines, sent
from test_passage import begun, edit, over

from frameloop import claims, machine, review, watch, wider, words

ANY = "A word in any case gives the notes."  # the row a plan brought back adds
CASE = "The case is left aside."  # the step it adds
WHY = {"words": "The case is to be left aside.", "about": TWO}
SHARED = [(KEEPS, {SORTED: "T1", LISTED: "T2"}), (FINDS, {HITS: "T2"})]  # a first step that serves both tasks
KEPT = "The tests of step 1 pass."  # the command of the first step, which serves the first task


def tested(n: int, task: str) -> dict:
    return entry(f"C{n}", f"The tests of step {n} pass.", by_command("Run them.", "true"), [on_item(task)])


def otherwise(items: list, said: str, command: str) -> list:
    """The same rows, with another command under the words of one."""
    return [{**each, "check": by_command("Run them.", command)} if each["words"] == said else each for each in items]


def row(ident: str, said: str, task: str) -> dict:
    return entry(ident, said, rests=[on_item(task)])


class BroughtBackTests(unittest.TestCase):
    def begun(self, steps=PLAN, **plan):
        """The first step done and passed, which is all the first task needs; the second step still to do."""
        scene = planned(self, steps=steps, **plan)
        work(scene, KEEPS, "def kept(notes):\n    return notes\n")
        ends(scene)
        scene.hook("UserPromptSubmit", prompt="Leave the case aside.")
        self.assertEqual((states(scene)[KEEPS], states(scene)[FINDS]), ("fulfilled", "unread"))
        return scene

    def stands(self, scene):
        """The first task's step stands as passed, and the task waits for the last step of its plan alone."""
        self.assertEqual((states(scene)[KEEPS], states(scene)[ONE]), ("fulfilled", "open"))

    def back(self, scene, items, order, why=WHY):
        """The plan brought back, as the picker shows it."""
        kept = scene.propose(lay(items, order, reason=why))
        self.assertEqual(kept["faults"], [])
        return kept, scene.by_hand("show", kept["id"])[1]

    def approve(self, scene, kept, shown):
        every = ",".join(map(str, range(len(shown["proposal"]["items"]))))
        self.assertTrue(scene.approving(kept["id"], "--ticked", every)[1]["written"])
        scene.hook("UserPromptSubmit", prompt="Go on.")

    def step(self, scene, said):
        """A step of the plan file: the words of its rows, and of its commands."""
        frame = json.loads((scene.project / ".frame" / "frame.json").read_text("utf-8"))
        parts = next(each["ledger"]["parts"] for each in frame["claims"] if each["words"] == said)
        return [each["words"] for each in parts], [h["words"] for h in frame["holds"] if h.get("piece") == said]

    def whole(self, *less, more=()):
        """Both tasks sent again with all their work, but what is named, and a new row for the second."""
        rows = [row("R11", SORTED, "T1"), row("R12", LISTED, "T1"), tested(1, "T1")]
        rows += [row("R21", HITS, "T2"), tested(2, "T2"), row("R22", ANY, "T2"), *more]
        rows = [each for each in rows if each["words"] not in less]
        ids = [each["id"] for each in rows]
        steps = [(KEEPS, ("R11", "R12", "C1", "R13")), (FINDS, ("R21", "C2", "R22"))]
        order = [(said, [each for each in carries if each in ids]) for said, carries in steps]
        return [declared("T1", ONE), declared("T2", TWO), *rows], order

    def test_a_finished_task_sent_again_stays_as_it_is_whatever_the_plan_forgot_of_it(self):
        scene = self.begun()
        kept, shown = self.back(scene, *self.whole(LISTED, KEPT))
        self.assertIn(words.mended(ONE, "stays"), kept["said"])
        self.assertEqual(shown["leaves"], [])  # nothing of it leaves, so nothing is asked
        self.assertNotIn(ONE, [each["words"] for each in shown["proposal"]["items"]])
        self.assertEqual(shown["revision"]["counts"]["carried"], [1, 2])
        self.approve(scene, kept, shown)
        self.assertEqual(self.step(scene, KEEPS), ([SORTED, LISTED], [KEPT]))
        self.stands(scene)
        work(scene, FINDS, "def find(notes, word):\n    return [each for each in notes if word in each]\n")
        ends(scene)
        self.assertEqual({states(scene)[each] for each in (ONE, TWO, KEEPS, FINDS)}, {"fulfilled"})

    def test_a_finished_task_stays_beside_a_path_rule_and_a_row_that_rests_on_it_twice(self):
        scene = self.begun(rule=("README.md",))
        items, order = self.whole()
        items = [{**each, "rests": [on_item("R11"), on_item("T1")]} if each["id"] == "R12" else each for each in items]
        self.assertEqual(self.back(scene, items, order)[1]["leaves"], [RULE])  # a rule of no task, forgotten: asked
        kept, shown = self.back(scene, [*items, entry("U", RULE, by_paths(RULE, ("README.md",)))], order)
        self.assertEqual((shown["leaves"], words.mended(ONE, "stays") in kept["said"]), ([], True))
        self.approve(scene, kept, shown)
        self.assertIn(RULE, [each["words"] for each in claims.load(scene.project).frames[""]["holds"]])
        self.stands(scene)

    def test_a_finished_task_the_plan_changes_is_laid_out_and_asked_about(self):
        scene = self.begun()
        dated = "Each note has its date."
        about = {"words": "The date is to be kept.", "about": ONE}
        for case, more, why in (
            ("a new row under it", [row("R13", dated, "T1")], WHY),
            ("the reason is about it", [], about),
            ("the reason is about a row of it", [], {**about, "about": SORTED}),
        ):
            with self.subTest(case):
                kept, shown = self.back(scene, *self.whole(LISTED, more=more), why)
                self.assertNotIn(words.mended(ONE, "stays"), kept["said"])
                self.assertEqual(shown["leaves"], [LISTED])
                self.assertIn(ONE, [each["words"] for each in shown["proposal"]["items"]])

    def test_a_step_laid_out_again_keeps_its_row_and_command_for_the_task_left_alone(self):
        scene = self.begun(SHARED)
        items = [declared("T2", TWO), row("R12", LISTED, "T2"), row("R22", ANY, "T2")]
        kept, shown = self.back(scene, items, [(KEEPS, ["R12", "R22"])])
        self.assertEqual(shown["leaves"], [FINDS, "The tests of step 2 pass."])
        self.assertNotIn(words.mended(ONE, "unserved"), kept["said"])  # never asked whether to leave it for later
        self.approve(scene, kept, shown)
        self.assertEqual(self.step(scene, KEEPS), ([SORTED, LISTED, ANY], [KEPT]))
        self.assertEqual(states(scene)[KEEPS], "opened")  # it has a row more to build
        work(scene, KEEPS, "def kept(notes):\n    return [each.lower() for each in notes]\n")
        ends(scene)
        self.assertEqual({states(scene)[each] for each in (ONE, TWO, KEEPS)}, {"fulfilled"})

    def test_a_shared_step_that_only_loses_a_row_stays_passed_with_no_new_review(self):
        scene = self.begun(SHARED)
        made = len(asked(scene))
        kept, shown = self.back(scene, [declared("T2", TWO), row("R22", ANY, "T2")], [(CASE, ["R22"])])
        self.assertEqual(shown["leaves"], [FINDS, LISTED, "The tests of step 2 pass."])
        self.approve(scene, kept, shown)
        self.assertEqual(self.step(scene, KEEPS), ([SORTED], [KEPT]))
        self.stands(scene)
        work(scene, CASE, "def case(notes):\n    return notes\n")
        self.assertNotIn(words.TENSIONS["opened"], ends(scene)[1])
        self.assertEqual(asked(scene)[made:], [[ANY]])  # the step the plan added, and nothing of the one it kept
        self.assertEqual((tasks_asked(scene), states(scene)[TWO]), ([[ONE, TWO]], "fulfilled"))

    def test_a_step_that_loses_a_row_is_opened_where_a_command_of_its_words_runs_something_else(self):
        for case, command, stands in (("the same command", "true", "fulfilled"), ("another", "test -d .", "opened")):
            with self.subTest(case):
                scene = self.begun()
                items, order = self.whole(LISTED, more=[row("R13", "Each note has its date.", "T1")])
                order = [(KEEPS, ["R11", "C1"]), (CASE, ["R13"]), (FINDS, ["R21", "C2", "R22"])]
                kept, shown = self.back(scene, otherwise(items, KEPT, command), order)
                self.approve(scene, kept, shown)
                self.assertEqual(self.step(scene, KEEPS), ([SORTED], [KEPT]))
                self.assertEqual((states(scene)[KEEPS], states(scene)[ONE]), (stands, "open"))

    def test_a_row_of_a_shared_step_given_a_command_leaves_the_other_task_its_own(self):
        scene = self.begun(SHARED)
        kept = amending(scene, LISTED, "test -f keep.py", "A run shows it.")[1]
        self.assertEqual(kept["faults"], [])
        shown = scene.by_hand("show", kept["id"])[1]
        self.approve(scene, kept, shown)
        rows, commands = self.step(scene, KEEPS)
        self.assertEqual((rows, sorted(commands)), ([SORTED], sorted([KEPT, LISTED])))  # once, as a command alone
        self.assertNotEqual(states(scene)[KEEPS], "fulfilled")  # its new command has still to run
        made = len(scene.calls())
        scene.done(KEEPS)
        ends(scene)
        self.assertEqual((states(scene)[KEEPS], states(scene)[ONE], states(scene)[TWO]), ("fulfilled", "open", "open"))
        self.assertLessEqual(len(scene.calls()) - made, 1)

    def off(self, scene):
        machine.set_switch(scene.where, False)
        scene.hook("UserPromptSubmit", prompt="Leave the case aside.")
        self.assertNotIn("fulfilled", states(scene).values())  # nothing reads as passed with the check off

    def test_a_finished_task_stays_as_it_is_with_the_check_off_too(self):
        scene = self.begun()
        self.off(scene)
        made = len(scene.calls())
        kept, shown = self.back(scene, *self.whole(LISTED, KEPT))
        self.assertIn(words.mended(ONE, "stays"), kept["said"])
        self.assertEqual(shown["leaves"], [])
        self.assertNotIn(ONE, [each["words"] for each in shown["proposal"]["items"]])
        self.approve(scene, kept, shown)
        self.assertEqual(self.step(scene, KEEPS), ([SORTED, LISTED], [KEPT]))
        self.assertNotIn("fulfilled", states(scene).values())  # and it still passes nothing
        ends(scene)
        self.assertEqual(len(scene.calls()), made)  # no review for any of it
        machine.set_switch(scene.where, True)
        scene.hook("UserPromptSubmit", prompt="Go on.")
        self.stands(scene)

    def test_a_task_no_review_passed_or_whose_work_changed_since_is_asked_about_with_the_check_off(self):
        def never_read(scene):  # the second step, done with the check off alone
            self.off(scene)
            work(scene, FINDS, "def find(notes, word):\n    return [each for each in notes if word in each]\n")
            ends(scene)

        def changed(scene):
            self.off(scene)
            scene.write("keep.py", "def kept(notes):\n    return sorted(notes)\n")
            ends(scene)

        for case, happens, task, less in (("done unread", never_read, TWO, HITS), ("changed", changed, ONE, LISTED)):
            with self.subTest(case):
                scene = self.begun()
                happens(scene)
                made = len(scene.calls())
                about = {"words": "The case is to be left aside.", "about": ONE if task == TWO else TWO}
                items, order = self.whole(less, ANY)
                items = [*items, row("R13", "Each note has its date.", "T1" if task == TWO else "T2")]
                kept, shown = self.back(scene, items, [*order, (CASE, ["R13"])], about)
                self.assertNotIn(words.mended(task, "stays"), kept["said"])
                self.assertIn(task, [each["words"] for each in shown["proposal"]["items"]])
                self.assertEqual(shown["leaves"], [less])
                self.assertEqual(len(scene.calls()), made)


DATED = "Each note is kept with its day."  # the row the plan brought back adds under the first task
DAYS = "Keeping writes each note and its day."  # the step it lays in the place of the first
LATER = {"words": "The day is to be kept too.", "about": ONE}
OLD = "def kept(notes):\n    return [*notes]\n"  # what the step it leaves out built
NEW = "def kept(notes, day):\n    return [*notes]\n"  # what the new one makes of it: its own change is the first line
STILL = "+    return [*notes]"  # the line of the old one that still stands
OWN = "It only adds a day."
NO = told(("no", OWN), ("yes", "So."))  # the new step's own review: the old row's code is not in its change


def rows_of(calls):
    """The rows each review was asked."""
    return [[each["item"] for each in sent(call)["items"]] for call in calls]


class ReplacedTests(unittest.TestCase):
    """The step a plan laid out again left out had built something: what of it stands is shown with the new step."""

    def built(self, done=False, steps=PLAN, text=OLD, files=None):
        scene = planned(self, steps=steps, files=files)
        scene.declare("", KEEPS)
        scene.write("keep.py", text)
        if done:
            scene.done(KEEPS)
        ends(scene)
        scene.hook("UserPromptSubmit", prompt="Keep the day too.")
        return scene

    def offered(self, scene, items, order, why=LATER):
        kept = scene.propose(lay(items, order, reason=why))
        self.assertEqual(kept["faults"], [])
        return kept

    def approved(self, scene, kept):
        every = ",".join(map(str, range(len(scene.by_hand("show", kept["id"])[1]["proposal"]["items"]))))
        self.assertTrue(scene.approving(kept["id"], "--ticked", every)[1]["written"])
        scene.hook("UserPromptSubmit", prompt="Go on.")

    def replaced(self, scene, said=DAYS, second=DATED):
        rows = [declared("T1", ONE), row("R11", SORTED, "T1"), row("R19", second, "T1")]
        self.approved(scene, self.offered(scene, rows, [(said, ["R11", "R19"])]))

    def made(self, scene, *said, step=DAYS, text=NEW):
        """The new step done, its reviews answered as said, call after call; what they were asked, since."""
        before = len(scene.calls())
        answers(scene, *said)
        scene.declare("", step)
        scene.write("keep.py", text)
        scene.done(step)
        out, shown = ends(scene)
        return out, shown, scene.calls()[before:]

    def test_the_new_step_passes_by_the_old_ones_work_that_still_stands(self):
        for done in (False, True):
            with self.subTest("the old step done" if done else "the old step only begun"):
                scene = self.built(done)
                self.replaced(scene)
                out, shown, calls = self.made(scene, NO, by_lines(("yes", [1])))
                self.assertEqual(rows_of(calls), [[SORTED, DATED], [SORTED]])
                own, more = (sent(call)["patch"] for call in calls)
                self.assertNotIn(STILL, own)
                self.assertIn(f"[1] {STILL}", more)
                self.assertIn("[2] -def kept(notes):", more)  # and the new step's own change after it
                self.assertNotIn("+def kept(notes):", more)  # never a line that is gone
                self.assertEqual((states(scene)[DAYS], states(scene)[ONE]), ("fulfilled", "open"))  # as FINDS is to do
                self.assertNotIn("decision", out)
                self.assertNotIn(OWN, shown)

    def links(self, scene):
        """The steps the record says were replaced, by their words, each with the words of those that took its place."""
        plans = [scene.project / ".frame" / "frame.json", *(scene.project / ".frame" / "retired").glob("*.json")]
        rows = [each for path in plans for each in json.loads(path.read_text("utf-8"))["claims"]]
        said = {claims.row_id("", each): each["words"] for each in rows}
        held = json.loads((scene.where / machine.REPLACED).read_text("utf-8"))["steps"]
        return {said[old]: sorted(said[each] for each in by) for old, by in held.items()}

    def test_a_line_the_new_step_writes_over_is_taken_out_in_its_review_whoever_wrote_it_first(self):
        for files in ({"keep.py": "def kept(notes):\n    return notes\n"}, None):
            with self.subTest("there before the old step" if files else "the old step's own"):
                scene = self.built(True, files=files)
                self.replaced(scene)
                calls = self.made(scene, NO, by_lines(("yes", [1])))[2]
                changed = [line for line in sent(calls[0])["patch"].split("\n") if line.startswith("[")]
                self.assertEqual(changed, ["[1] -def kept(notes):", "[2] +def kept(notes, day):"])

    def test_what_the_new_step_set_aside_of_the_old_ones_and_made_again_is_its_own_change(self):
        scene = self.built(True)
        self.replaced(scene)
        scene.declare("", DAYS)
        begun(scene, "aside")
        (scene.project / "keep.py").unlink()
        over(scene, "aside")
        edit(scene, "keep.py", OLD + "DAY = 1\n")
        scene.done(DAYS)
        before = len(scene.calls())
        answers(scene, "yes")
        ends(scene)
        own = sent(scene.calls()[before])["patch"].split("\n")
        changed = [line for line in own if line.startswith("[")]
        self.assertEqual(changed, ["[1] +def kept(notes):", f"[2] {STILL}", "[3] +DAY = 1"])

    def test_the_second_look_passes_nothing_by_the_new_steps_own_lines_or_by_a_no(self):
        refused = "It is not so."  # a no of the second look gives the reason, a yes that counts for nothing none
        for case, second, why in (
            ("a no", told(("no", refused)), refused),
            ("its own lines alone", by_lines(("yes", [3])), OWN),
        ):
            with self.subTest(case):
                scene = self.built()
                self.replaced(scene)
                out, shown, calls = self.made(scene, NO, second)
                self.assertEqual((len(calls), out["decision"]), (2, "block"))
                self.assertEqual((states(scene)[DAYS], states(scene)[ONE]), ("open", "open"))
                self.assertIn(f"«{why}»", shown)

    def test_no_look_is_made_where_nothing_of_the_old_step_stands(self):
        scene = self.built()
        self.replaced(scene)
        _, shown, calls = self.made(scene, NO, text="def kept(notes, day):\n    return sorted(notes)\n")
        self.assertEqual((rows_of(calls), self.links(scene)), ([[SORTED, DATED]], {KEEPS: [DAYS]}))
        self.assertIn(OWN, shown)

    def test_a_pass_by_the_old_steps_work_stands_only_while_that_work_does(self):
        never_finished(self)
        scene = self.built()
        self.replaced(scene)
        self.made(scene, NO, by_lines(("yes", [1])))
        scene.hook("UserPromptSubmit", prompt="Go on.")
        text = "def kept(notes, day):\n    return list(notes)\n"  # the old step's line, written over by another step
        _, _, calls = self.made(scene, "yes", told(("no", "It is not so.")), step=FINDS, text=text)
        self.assertEqual((rows_of(calls), states(scene)[DAYS]), ([[HITS], [SORTED]], "open"))
        self.assertFalse(any(STILL in sent(call)["patch"] for call in calls))

    def test_a_step_passed_so_is_looked_at_once_more_after_later_steps_wrote_over_its_own_lines(self):
        never_finished(self)
        scene = self.built()
        self.replaced(scene)
        self.made(scene, NO, by_lines(("yes", [1])))
        scene.hook("UserPromptSubmit", prompt="Go on.")
        text = "def kept(notes, date):\n    return [*notes]\n"  # the new step's line alone, the old one's as it was
        _, _, calls = self.made(scene, "yes", step=FINDS, text=text)
        self.assertEqual((rows_of(calls), states(scene)[DAYS]), ([[HITS], [DATED], [TWO, ONE]], "fulfilled"))

    def test_a_finished_plan_that_passed_so_stays_finished_whatever_that_work_becomes(self):
        scene = self.built()
        self.replaced(scene)
        self.made(scene, NO, by_lines(("yes", [1])))
        scene.hook("UserPromptSubmit", prompt="Go on.")
        work(scene, FINDS, "def find(notes):\n    return notes\n")
        ends(scene)
        scene.hook("UserPromptSubmit", prompt="Go on.")
        made, stood = len(scene.calls()), states(scene)
        self.assertEqual(set(stood.values()), {"fulfilled"})
        scene.write("keep.py", "def kept(notes, day):\n    return list(notes)\n")
        _, shown = ends(scene)
        self.assertEqual((states(scene), len(scene.calls())), (stood, made))
        self.assertNotIn(DAYS, shown)

    def test_a_step_of_another_task_gets_nothing_of_it_whatever_its_rows_say(self):
        scene = self.built()
        rows = [declared("T1", ONE), row("R12", LISTED, "T1"), declared("T2", TWO)]
        rows += [row("R31", SORTED, "T2"), row("R21", HITS, "T2"), tested(2, "T2")]
        order = [(DAYS, ["R12"]), (CASE, ["R31"]), (FINDS, ["R21", "C2"])]
        self.approved(scene, self.offered(scene, rows, order))
        self.assertEqual(self.links(scene), {KEEPS: [DAYS]})  # its row stands under the other task now
        _, _, calls = self.made(scene, told(("no", OWN)), step=CASE)
        self.assertEqual(rows_of(calls), [[SORTED]])

    def test_a_step_asked_about_in_the_same_call_passes_nothing_by_that_work(self):
        scene = self.built()
        self.replaced(scene)
        before = len(scene.calls())
        there = by_lines(("yes", [1]), ("yes", [1]))  # each row's yes names the old step's line
        answers(scene, NO, told(("no", OWN)), there)
        for step, path, text in ((DAYS, "keep.py", NEW), (FINDS, "find.py", "def find(notes):\n    return notes\n")):
            scene.declare("", step)
            scene.write(path, text)
            scene.done(step)
        ends(scene)
        last = scene.calls()[before:][-1]
        self.assertIn(f"[1] {STILL}", sent(last)["patch"])
        self.assertEqual(sorted(rows_of([last])[0]), sorted([SORTED, HITS]))
        self.assertEqual((states(scene)[DAYS], states(scene)[FINDS]), ("fulfilled", "open"))

    def test_a_step_that_stood_beside_it_takes_its_place_only_with_a_row_of_it(self):
        beside = [(KEEPS, {SORTED: "T1"}), (CASE, {LISTED: "T1"}), (FINDS, {HITS: "T2"})]
        for case, moved in (("none of its rows", False), ("its row", True)):
            with self.subTest(case):
                scene = self.built(steps=beside)
                rows = [declared("T1", ONE), row("R12", LISTED, "T1"), row("R19", DATED, "T1")]
                rows += [row("R11", SORTED, "T1")]
                order = (
                    [(CASE, ["R12", "R11"]), (DAYS, ["R19"])] if moved else [(CASE, ["R12"]), (DAYS, ["R11", "R19"])]
                )
                self.approved(scene, self.offered(scene, rows, order))
                self.assertEqual(self.links(scene), {KEEPS: sorted([CASE, DAYS]) if moved else [DAYS]})

    def test_a_draft_the_person_never_approved_changes_nothing_of_it(self):
        both = [declared("T1", ONE), row("R11", SORTED, "T1"), row("R12", LISTED, "T1"), row("R19", DATED, "T1")]
        other = [declared("T1", ONE), row("R11", SORTED, "T1"), row("R12", LISTED, "T1"), declared("T2", TWO)]
        other += [row("R19", DATED, "T2"), row("R21", HITS, "T2"), tested(2, "T2")]
        drafts = {
            "the new step beside the old one": (both, [(KEEPS, ["R11", "R12"]), (DAYS, ["R19"])]),
            "the new step's words on another task": (
                other,
                [(KEEPS, ["R11", "R12"]), (DAYS, ["R19"]), (FINDS, ["R21", "C2"])],
            ),
            "another step in the old one's place": (both, [(CASE, ["R11", "R12", "R19"])]),
        }
        for case, (rows, order) in drafts.items():
            with self.subTest(case):
                scene = self.built()
                self.offered(scene, rows, order)  # shown, and never approved
                self.assertEqual(self.links(scene), {})
                self.replaced(scene)
                self.assertEqual(self.links(scene), {KEEPS: [DAYS]})
                self.made(scene, NO, by_lines(("yes", [1])))
                self.assertEqual(states(scene)[DAYS], "fulfilled")

    def test_a_step_left_out_with_none_in_its_place_is_handed_to_no_later_one(self):
        beside = [(KEEPS, {SORTED: "T1"}), (CASE, {LISTED: "T1"}), (FINDS, {HITS: "T2"})]
        scene = self.built(steps=beside)
        self.approved(scene, self.offered(scene, [declared("T1", ONE), row("R12", LISTED, "T1")], [(CASE, ["R12"])]))
        self.assertEqual(self.links(scene), {KEEPS: []})
        rows = [declared("T1", ONE), row("R12", LISTED, "T1"), row("R19", DATED, "T1")]
        self.approved(scene, self.offered(scene, rows, [(CASE, ["R12"]), (DAYS, ["R19"])]))
        self.assertEqual(self.links(scene), {KEEPS: []})
        _, _, calls = self.made(scene, told(("no", OWN)))
        self.assertEqual(rows_of(calls), [[DATED]])

    def test_a_step_that_was_replaced_in_its_turn_hands_on_what_it_had(self):
        scene = self.built()
        self.replaced(scene, CASE, LISTED)
        self.replaced(scene)
        self.assertEqual(self.links(scene), {KEEPS: [CASE], CASE: [DAYS]})
        self.made(scene, NO, by_lines(("yes", [1])))
        self.assertEqual(states(scene)[DAYS], "fulfilled")

    def test_many_steps_replaced_together_are_each_looked_at_once(self):
        looked, layers = [], 24
        links = {f"{n}{side}": [f"{n + 1}a", f"{n + 1}b"] for n in range(layers) for side in "ab"}

        class Counted(list):
            def __iter__(self):
                looked.append(1)
                return super().__iter__()

        counted = {old: Counted(by) for old, by in links.items()}
        self.assertEqual(wider._before(counted, f"{layers}a"), set(links))
        self.assertLessEqual(len(looked), (layers + 1) * len(links))  # and not twice as many with each layer

    def test_a_step_too_large_to_review_hands_nothing_on(self):
        with mock.patch.object(review, "LIMIT_BYTES", 400):
            scene = self.built(True, text=OLD + "\n".join(f"n{n} = 'a made-up note'" for n in range(40)) + "\n")
            self.assertEqual(states(scene)[KEEPS], "open")
            self.replaced(scene)
        self.assertEqual(self.links(scene), {KEEPS: []})

    def test_a_record_another_hand_wrote_or_one_begun_late_hands_nothing_on(self):
        for case in ("another hand", "begun late"):
            with self.subTest(case):
                scene = self.built()
                self.replaced(scene)
                path = scene.where / machine.REPLACED
                if case == "another hand":
                    path.write_text(path.read_text("utf-8") + "\n", "utf-8")
                else:  # as where the plan was laid out again under an older release
                    path.unlink()
                    scene.hook("UserPromptSubmit", prompt="Go on.")
                    self.assertEqual(self.links(scene), {})
                _, _, calls = self.made(scene, NO)
                self.assertEqual(rows_of(calls), [[SORTED, DATED]])

    def noted(self, scene, new=None):
        """What the record would become as the frame stands, with the steps `new` first found ticked now, and whether
        the plans beside the frame were read for it."""
        tree, started = claims.load(scene.project), machine.starts(scene.where)
        started = {cid: commit for cid, commit in started.items() if cid not in (new or {})}
        with mock.patch.object(claims, "dropped_rows", side_effect=claims.dropped_rows) as read:
            made = wider.given(scene.project, scene.where, tree, started, new or {})
        return made and made["steps"], read.called

    def test_the_plans_beside_the_frame_are_read_only_as_a_step_left_it(self):
        scene = self.built()
        self.assertEqual(self.noted(scene), (None, False))
        self.replaced(scene)
        self.assertEqual((self.noted(scene), self.links(scene)), ((None, False), {KEEPS: [DAYS]}))
        self.made(scene, NO, by_lines(("yes", [1])))
        scene.hook("UserPromptSubmit", prompt="Go on.")
        work(scene, FINDS, "def find(notes):\n    return notes\n")
        ends(scene)
        rows = [declared("T1", "Notes can be printed."), row("R11", "Each note is printed on a line.", "T1")]
        kept = scene.propose(lay(rows, [("Printing writes each note", ["R11"])]), current=True)
        self.approved(scene, kept)
        self.assertNotIn(DAYS, (scene.project / ".frame" / "frame.json").read_text("utf-8"))  # it left, finished
        self.assertEqual((self.noted(scene), self.links(scene)), ((None, False), {}))

    def test_a_step_gone_waits_for_those_in_its_place_to_be_the_persons(self):
        scene = self.built()
        path = scene.where / machine.REPLACED
        rows = [declared("T1", ONE), row("R11", SORTED, "T1"), row("R19", DATED, "T1")]
        kept = self.offered(scene, rows, [(DAYS, ["R11", "R19"])])
        every = ",".join(map(str, range(len(scene.by_hand("show", kept["id"])[1]["proposal"]["items"]))))
        self.assertTrue(scene.approving(kept["id"], "--ticked", every)[1]["written"])
        was = path.read_bytes()
        self.assertEqual(self.noted(scene), (None, True))  # the new step stands there, and no hook found it ticked yet
        self.assertEqual(path.read_bytes(), was)
        scene.hook("UserPromptSubmit", prompt="Go on.")
        self.assertEqual((self.noted(scene), self.links(scene)), ((None, False), {KEEPS: [DAYS]}))

    def test_a_record_in_no_form_is_begun_again(self):
        scene = self.built()
        path = scene.where / machine.REPLACED
        good = json.loads(path.read_text("utf-8"))
        for odd in (
            {},
            [],
            {**good, "version": 2},
            {**good, "steps": []},
            {**good, "steps": {"a": [1]}},
            {**good, "stands": None},
            {"version": 1, "steps": {}},
        ):  # the last as a build before kept it
            with self.subTest(odd):
                watch.kept(scene.where, (machine.REPLACED,), lambda odd=odd: machine.keep_json(path, odd))
                self.assertIsNone(wider._record(scene.where))
                scene.hook("UserPromptSubmit", prompt="Go on.")
                self.assertEqual(json.loads(path.read_text("utf-8")), good)

    def test_rows_out_of_their_form_beside_the_frame_break_nothing(self):
        for labels in (None, [], {"rests": None}, {"rests": ["T1", {"kind": "lines"}, {"kind": "item", "id": 1}]}):
            with self.subTest(labels):
                self.assertEqual(wider._served({"owner": "work", "ledger": labels}), (set(), set()))
        lines = {"kind": "lines", "id": "T1", "path": "keep.py", "from": 1, "to": 1}
        odd = {"rests": [lines, on_item("T2")], "parts": [None, {"words": 1}, {"words": SORTED}]}
        self.assertEqual(wider._served({"owner": "work", "ledger": odd}), ({"T2"}, {SORTED}))
        self.assertEqual(wider._served({"owner": "parts", "ledger": odd}), (set(), set()))
        scene = self.built()
        self.replaced(scene)
        for path in (scene.project / ".frame" / "retired").glob("*.json"):
            held = json.loads(path.read_text("utf-8"))
            for each in held["claims"]:
                each.update(ledger="made up", step={"made": "up"})
            path.write_text(json.dumps(held), "utf-8")
        self.made(scene, NO, by_lines(("yes", [1])))
        self.assertEqual(states(scene)[DAYS], "fulfilled")  # known by its id alone, noted as it left


if __name__ == "__main__":
    unittest.main()
