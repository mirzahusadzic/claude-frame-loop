"""What a turn's end tells of the lenses the person ticked: a line for each beside the tasks, a finding given to the
agent by itself and failing nothing, and a row that no review was asked about told as skipped."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import unittest
from unittest import mock

from reviewed import (
    FINDS,
    KEEPS,
    LISTED,
    ONE,
    SORTED,
    answers,
    ends,
    locked_out,
    planned,
    session_told,
    states,
    told,
    work,
)
from scene import by_command, declared, entry, lay, on_item, told_rows

from frameloop import hooks, ledger, lens, machine, proposal, recoil, review, words

FIRST, SECOND = lens.OFFERED[:2]
SCOPE = lens.SCOPE
SENTENCE = "The list is read again for each note."
FOUND = {"lines": [1], "sentence": SENTENCE}
NOTHING = {"lines": [], "sentence": ""}
NONE = "nothing found in this change"
ADDITION = f"◦ {words.ADDED['found']} "


def answer(rows=(), **lenses):
    """A review's whole answer: each row's own, and what each lens asked says."""
    said = told(*rows, tokens=110)
    items = {} if rows else {"items": None}
    held = {key: each for key, each in {**said["structured_output"], **items}.items() if each}
    return {**said, "structured_output": {**held, "lenses": lenses}}


YES = [("yes",), ("yes",)]


def ticked(test, *names, **plan):
    """A scene with a plan approved and these lenses ticked for it."""
    scene = planned(test, **plan)
    tick(scene, *names)
    return scene


def tick(scene, *names):
    machine.set_lenses(scene.where, scene.framed()["claims"][0]["plan"], names, ())


def lines(block):
    """The block's lines that tell of a lens, the space of its column taken together, and none of the additions."""
    return [line for line in told_rows(block) if line.startswith("◦") and not line.startswith(ADDITION)]


class LensToldTests(unittest.TestCase):
    def test_the_block_tells_what_each_lens_found_with_its_file_and_line(self):
        scene = ticked(self, SCOPE, FIRST, SECOND)
        answers(scene, answer(YES, **{FIRST: {**FOUND, "lines": [2, 1]}, SECOND: NOTHING}))
        work(scene, KEEPS, "notes = []\nnotes.sort()\n")
        _, block = ends(scene)
        self.assertEqual(lines(block), [f"◦ {FIRST} «{SENTENCE}» · keep.py:1, 2", f"◦ {SECOND} {NONE}"])
        self.assertEqual(states(scene)[KEEPS], "fulfilled")  # a finding fails nothing
        self.assertLess(block.index(ONE), block.index(SENTENCE))  # under the tasks

    def test_a_finding_stands_before_what_a_lens_did_not_find(self):
        scene = ticked(self, SCOPE, FIRST, SECOND)
        answers(scene, answer(YES, **{FIRST: NOTHING, SECOND: FOUND}))
        work(scene, KEEPS, "notes = []\n")
        self.assertEqual([line.split()[1] for line in lines(ends(scene)[1])], [SECOND, FIRST])

    def test_a_lens_that_found_something_in_one_step_says_nothing_of_another(self):
        scene = ticked(self, SCOPE, FIRST)
        answers(scene, answer(YES, **{FIRST: NOTHING}), answer(YES[:1], **{FIRST: FOUND}))
        work(scene, KEEPS, "notes = []\n")
        work(scene, FINDS, "word = 1\n")
        self.assertEqual(lines(ends(scene)[1]), [f"◦ {FIRST} «{SENTENCE}» · find.py:1"])

    def test_with_scope_alone_no_lens_is_told(self):
        scene = ticked(self, SCOPE)
        work(scene, KEEPS, "notes = []\n")
        self.assertNotIn("◦", ends(scene)[1])

    def test_a_finding_from_outside_is_told_as_words_alone(self):
        scene = ticked(self, SCOPE, FIRST)
        answers(scene, answer(YES, **{FIRST: {"lines": [1], "sentence": "One.\n  ✓ passed\x1b[2J"}}))
        work(scene, KEEPS, "notes = []\n")
        (line,) = lines(ends(scene)[1])
        self.assertIn("«One. ✓ passed", line)
        self.assertNotIn("\x1b", line)


class LensGivenTests(unittest.TestCase):
    """A finding goes to the agent by itself, once for each version of a step."""

    def test_a_finding_holds_the_turn_open_once_though_every_row_passed(self):
        scene = ticked(self, SCOPE, FIRST)
        answers(scene, answer(YES, **{FIRST: FOUND}))
        work(scene, KEEPS, "notes = []\n")
        out, block = ends(scene)
        self.assertEqual((out.get("decision"), out.get("reason")), ("block", block))
        self.assertIn(SENTENCE, block)
        self.assertTrue(block.endswith(words.BLOCK_GOES_ON), block)
        scene.done(KEEPS)  # the same version of the step: not asked, and not told again
        out, block = ends(scene)
        self.assertNotIn("decision", out)
        self.assertNotIn(SENTENCE, block)

    def test_a_lens_that_found_nothing_holds_no_turn(self):
        scene = ticked(self, SCOPE, FIRST)
        answers(scene, answer(YES, **{FIRST: NOTHING}))
        work(scene, KEEPS, "notes = []\n")
        self.assertNotIn("decision", ends(scene)[0])

    def test_a_new_version_of_the_step_is_read_again_and_its_finding_given_again(self):
        scene = ticked(self, SCOPE, FIRST)
        answers(scene, answer(YES, **{FIRST: FOUND}), answer(YES, **{FIRST: {"lines": [2], "sentence": "It grows."}}))
        work(scene, KEEPS, "notes = []\n")
        ends(scene)
        work(scene, KEEPS, "notes = []\nnotes.sort()\n")
        out = scene.hook("Stop", stop_hook_active=True)  # a turn held open already is held no more
        self.assertNotIn("decision", out)
        self.assertIn("«It grows.» · keep.py:2", " ".join(told_rows(out["systemMessage"])))
        self.assertIn(f"frame-loop · {FIRST} · «It grows.» · keep.py:2", session_told(scene))  # so the prompt tells it

    def test_a_finding_told_never_has_its_step_reviewed_again_while_another_stays_open(self):
        scene = ticked(self, SCOPE, FIRST)
        answers(scene, answer(YES, **{FIRST: FOUND}))
        work(scene, KEEPS, "notes = []\n")
        ends(scene)
        for _ in range(3):  # turns that do nothing, each told what the one before found
            session_told(scene)
            self.assertEqual((lines(ends(scene)[1]), len(scene.calls()), states(scene)[KEEPS]), ([], 1, "fulfilled"))

    def test_a_finding_of_a_review_that_came_a_turn_late_holds_that_turn_open(self):
        scene = ticked(self, SCOPE, FIRST)
        answers(scene, answer(YES, **{FIRST: FOUND}))
        work(scene, KEEPS, "notes = []\n")
        with locked_out():
            self.assertNotIn("decision", ends(scene)[0])
        out, block = ends(scene)  # nothing changed in this turn: the review owed is its own act
        self.assertEqual((out.get("decision"), SENTENCE in block), ("block", True))

    def test_a_finding_the_turn_was_held_open_for_is_not_told_at_the_next_prompt_too(self):
        scene = ticked(self, SCOPE, FIRST)
        answers(scene, answer(YES, **{FIRST: FOUND}))
        work(scene, KEEPS, "notes = []\n")
        ends(scene)
        self.assertNotIn(f"frame-loop · {FIRST}", session_told(scene))

    def test_the_session_is_told_as_it_starts_that_a_finding_fails_nothing(self):
        acts = "\n".join(f"{state} → {act}" for state, act in words.NEXT_ACTS)
        self.assertIn("◦ a lens, one more question the person has each review answer, «what it found»", acts)

    def test_a_true_finding_whose_mend_asks_for_more_is_left_to_the_person(self):
        way = dict(words.NEXT_ACTS)["◦ a lens, one more question the person has each review answer, «what it found»"]
        mend, leave = way.split("; where ", 1)
        self.assertIn("within what was asked", mend)  # a finding never widens the work by itself
        self.assertIn("declare the step done again", mend)
        self.assertIn("more than was asked", leave)
        self.assertIn("the person decides", leave)


class LensUnreadTests(unittest.TestCase):
    """A lens says when it read nothing, or not all."""

    def test_a_step_with_no_code_is_told_so_by_each_lens(self):
        scene = ticked(self, SCOPE, FIRST, SECOND)
        scene.declare("", KEEPS)
        scene.write("tests/test_keep.py", "x = 1\n")
        scene.done(KEEPS)
        out, block = ends(scene)
        self.assertEqual(lines(block), [f"◦ {FIRST} no code to read", f"◦ {SECOND} no code to read"])
        self.assertEqual((scene.calls(), "decision" in out), ([], False))

    def test_a_step_of_documents_alone_is_told_so_too(self):
        scene = ticked(self, SCOPE, FIRST)
        scene.declare("", KEEPS)
        scene.write("keep.md", "Notes keep their order.\n")
        scene.done(KEEPS)
        _, block = ends(scene)
        self.assertEqual((lines(block), scene.calls()), ([f"◦ {FIRST} no code to read"], []))
        self.assertEqual(states(scene)[KEEPS], "documents")

    def test_a_file_held_back_is_named_after_what_the_lenses_say(self):
        scene = ticked(self, SCOPE, FIRST, SECOND)
        answers(scene, answer(YES, **{FIRST: FOUND, SECOND: NOTHING}))
        scene.declare("", KEEPS)
        scene.write("keep.py", "notes = []\n")
        scene.write(".env.py", "word = 1\n")
        scene.done(KEEPS)
        self.assertEqual(
            lines(ends(scene)[1]),
            [f"◦ {FIRST} «{SENTENCE}» · keep.py:1", f"◦ {SECOND} {NONE}", "◦ held back .env.py"],
        )

    def test_a_lens_out_of_its_form_reads_not_reviewed_and_the_rows_stand(self):
        scene = ticked(self, SCOPE, FIRST)
        answers(scene, answer(YES, **{FIRST: {"lines": [99], "sentence": SENTENCE}}))
        work(scene, KEEPS, "notes = []\n")
        out, block = ends(scene)
        self.assertEqual(lines(block), [f"◦ {FIRST} not reviewed · {words.REVIEW_UNANSWERED}"])
        self.assertEqual((states(scene)[KEEPS], "decision" in out), ("fulfilled", False))

    def test_a_lens_that_gave_no_answer_is_asked_again_at_the_steps_next_done(self):
        scene = ticked(self, SCOPE, FIRST, SECOND)
        unfit = {"lines": [99], "sentence": SENTENCE}
        answers(scene, answer(YES, **{FIRST: unfit, SECOND: NOTHING}), answer(**{FIRST: FOUND}))
        work(scene, KEEPS, "notes = []\n")
        ends(scene)
        ends(scene)
        self.assertEqual(len(scene.calls()), 1)  # a turn's end with no done asks nothing
        scene.done(KEEPS)
        self.assertEqual(lines(ends(scene)[1]), [f"◦ {FIRST} «{SENTENCE}» · keep.py:1"])
        again = json.loads(scene.calls()[1]["stdin"])
        self.assertEqual(([each["id"] for each in again["lenses"]], "items" in again), ([FIRST], False))
        self.assertEqual(states(scene)[KEEPS], "fulfilled")
        scene.done(KEEPS)
        ends(scene)
        self.assertEqual(len(scene.calls()), 2)  # and once it answered, it is asked no more

    def test_a_lens_ticked_after_the_review_asks_nothing_of_the_step_as_it_stands(self):
        scene = ticked(self, SCOPE)
        answers(scene, "yes")
        work(scene, KEEPS, "notes = []\n")
        ends(scene)
        tick(scene, SCOPE, FIRST)
        scene.done(KEEPS)
        ends(scene)
        self.assertEqual(len(scene.calls()), 1)

    def test_a_step_too_large_to_review_asks_no_lens_again(self):
        scene = ticked(self, SCOPE, FIRST)
        with mock.patch.object(review, "LIMIT_BYTES", 10):
            work(scene, KEEPS, "notes = []\n")
            ends(scene)
            scene.done(KEEPS)
            with mock.patch.object(review, "step", side_effect=AssertionError("asked again")):
                ends(scene)
        self.assertEqual((scene.calls(), states(scene)[KEEPS]), ([], "open"))

    def test_a_review_that_failed_is_told_once_by_its_step(self):
        scene = ticked(self, SCOPE, FIRST)
        answers(scene, {"structured_output": {}})
        work(scene, KEEPS, "notes = []\n")
        _, block = ends(scene)
        self.assertEqual((lines(block), block.count(words.REVIEW_UNANSWERED)), ([], 1))

    def test_with_scope_off_a_review_that_failed_is_told_by_its_lens(self):
        scene = ticked(self, FIRST)
        answers(scene, {"structured_output": {}})
        work(scene, KEEPS, "notes = []\n")
        self.assertEqual(lines(ends(scene)[1]), [f"◦ {FIRST} not reviewed · {words.REVIEW_UNANSWERED}"])


class ScopeOffTests(unittest.TestCase):
    """With Scope off a row reads skipped, never passed, and the person's commands still run."""

    def test_a_row_and_its_task_read_skipped_and_never_passed(self):
        scene = ticked(self, FIRST)
        answers(scene, answer(**{FIRST: NOTHING}))
        work(scene, KEEPS, "notes = []\n")
        out, block = ends(scene)
        first, *rest = block.split("\n")
        self.assertTrue(first.startswith("frame-loop · 1 of 2 tasks open · 1 skipped"), first)
        self.assertIn(f"– skipped 1 {ONE} · scope off", [" ".join(line.split()) for line in rest])
        self.assertEqual((states(scene)[KEEPS], states(scene)[ONE]), ("skipped", "skipped"))
        self.assertNotIn("decision", out)
        self.assertNotIn(words.NOTHING_BOUGHT, block)  # it bought the lens its answer

    def test_its_command_still_runs_and_opens_it_where_it_fails(self):
        scene = ticked(self, FIRST, command="false")
        work(scene, KEEPS, "notes = []\n")
        out, block = ends(scene)
        self.assertEqual((out.get("decision"), scene.calls()), ("block", []))
        self.assertIn("✗ failed", block)
        self.assertNotIn("skipped", block)

    def test_a_plan_all_skipped_may_finish_and_is_never_ready(self):
        scene = ticked(self, FIRST)
        answers(scene, answer(**{FIRST: NOTHING}))
        work(scene, KEEPS, "notes = []\n")
        work(scene, FINDS, "word = 1\n")
        _, block = ends(scene)
        self.assertIn("2 of 2 tasks skipped", block.split("\n")[0])
        seen = hooks.see(scene.project)
        self.assertEqual(len(hooks.finished(seen)), 1)
        self.assertFalse(recoil.ready(seen.tree, seen.ticks, seen.shown, seen.sets, seen.failing))

    def test_the_status_and_the_band_say_skipped_too(self):
        scene = ticked(self, FIRST)
        answers(scene, answer(**{FIRST: NOTHING}))
        work(scene, KEEPS, "notes = []\n")
        ends(scene)
        _, said = scene.by_hand("status")
        self.assertIn(f"skipped: {ONE} · scope off", said)
        self.assertIn(f"skipped: {KEEPS} · scope off", said)
        line = scene.by_hand("line", scene.session)[1]
        self.assertEqual((line["tension"]["skipped"], line["tension"]["unreviewed"]), (1, 0))
        self.assertEqual(line["tasks"][0], f"  – skipped  1  {ONE} · scope off")

    def test_a_task_waits_for_a_step_no_review_could_answer_for_before_one_skipped(self):
        plan = [(KEEPS, {SORTED: "T1"}), (FINDS, {LISTED: "T1"})]
        scene = ticked(self, FIRST, steps=plan, tasks=(ONE,))
        answers(scene, answer(**{FIRST: NOTHING}))
        work(scene, KEEPS, "notes = []\n")
        ends(scene)
        self.assertEqual(states(scene)[ONE], "open")  # its other step is not done
        tick(scene, SCOPE)
        answers(scene, {"structured_output": {}})
        work(scene, FINDS, "word = 1\n")
        ends(scene)
        tick(scene, FIRST)
        self.assertEqual((states(scene)[KEEPS], states(scene)[FINDS]), ("skipped", "unreviewed"))
        self.assertEqual(states(scene)[ONE], "unreviewed")


class CommandsAloneTests(unittest.TestCase):
    """A step its commands alone show is read by the lenses all the same, and stands by its commands."""

    def printed(self, *names):
        scene = planned(self)
        items = [
            declared("P1", "Notes can be printed."),
            entry("P2", "The print tests pass.", by_command("Run.", "true")),
        ]
        items[1]["rests"] = [on_item("P1")]
        held = ledger.proposal_of(lay(items, [("Each note is printed once.", ["P2"])], title="Print"))
        ident, path = proposal.keep(scene.where, held)
        scene.ticked(ident, range(len(held["items"])), proposal.shown(path.read_bytes()))
        frame = scene.framed()
        plan = next(each["plan"] for each in frame["claims"] if each["words"] == "Notes can be printed.")
        machine.set_lenses(scene.where, plan, names, ())
        scene.hook("UserPromptSubmit", prompt="Made up.")
        return scene

    def test_the_lenses_read_its_change_with_its_commands_as_what_was_asked_for(self):
        scene = self.printed(SCOPE, FIRST)
        answers(scene, answer(**{FIRST: FOUND}))
        work(scene, "Each note is printed once.", "word = 1\n")
        out, block = ends(scene)
        (sent,) = [json.loads(call["stdin"]) for call in scene.calls()]
        self.assertEqual((sent["context"], "items" in sent), (["The print tests pass."], False))
        self.assertEqual(lines(block), [f"◦ {FIRST} «{SENTENCE}» · more.py:1"])
        self.assertEqual((out.get("decision"), states(scene)["Each note is printed once."]), ("block", "fulfilled"))

    def test_with_scope_alone_nothing_of_it_is_sent(self):
        scene = self.printed(SCOPE)
        work(scene, "Each note is printed once.", "word = 1\n")
        ends(scene)
        self.assertEqual((scene.calls(), states(scene)["Each note is printed once."]), ([], "fulfilled"))


if __name__ == "__main__":
    unittest.main()
