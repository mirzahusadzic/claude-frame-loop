"""The tick that lets the lenses read what a step changed in documents: for one plan, off in each new one, in a request
that answers no row, and what they find there told as a design finding."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import unittest

from reviewed import KEEPS, LISTED, SORTED, answers, asked, ends, planned, states, told
from routed import MODEL, Router, ended, message

from frameloop import lens, machine, review, router, words

FIRST, SECOND, THIRD = lens.OFFERED
SCOPE, DOCUMENTS = lens.SCOPE, lens.DOCUMENTS
NAMED = router.Named(MODEL, "high")
PAGE = "docs/keep.md"
SENTENCE = "Whoever follows this page sends the key to everyone."
NONE = {"lines": [], "sentence": ""}


def says(**lenses):
    """What the stand-in answers to a request that asks the lenses alone."""
    held = told(tokens=110)
    return {**held, "structured_output": {"lenses": lenses}}


def lines(block):
    return [line for line in (" ".join(each.split()) for each in block.split("\n")) if line.startswith("◦")]


class Documents(unittest.TestCase):
    def scene(self, *names, own=(), once=False, **more):
        scene = planned(self, **more)
        self.plan = scene.framed()["claims"][0]["plan"]
        machine.set_lenses(scene.where, self.plan, names, ())
        for name in own:
            machine.set_reviewer(scene.where, NAMED, name=name, terms=lens.Terms(once=once))
        return scene

    def step(self, scene, *, code="notes = []\n", page="Keep the key safe.\n", said=KEEPS):
        """The step's work, in its code, in a document, or in both, and the turn's end."""
        scene.declare("", said)
        if code is not None:
            scene.write("keep.py", code)
        if page is not None:
            scene.write(PAGE, page)
        scene.done(said)
        self.out, block = ends(scene)
        return lines(block)

    def sent(self, scene):
        """Each request the stand-in for Claude got, as its data."""
        return [json.loads(call["stdin"]) for call in scene.calls()]


class DocumentsAskedTests(Documents):
    """What is asked, of whom, and beside what."""

    def test_no_document_goes_with_the_rows_and_the_lenses_go_apart(self):
        scene = self.scene(SCOPE, FIRST, DOCUMENTS)
        answers(scene, "yes", says(**{FIRST: NONE}))
        self.step(scene)
        rows, apart = self.sent(scene)
        self.assertEqual(sorted(rows), ["items", "patch", "task"])
        self.assertNotIn("Keep the key safe", json.dumps(rows))
        self.assertEqual(sorted(apart), ["context", "documents", "lenses", "patch", "task"])
        self.assertEqual((apart["patch"], apart["context"]), (rows["patch"], [SORTED, LISTED]))
        self.assertIn("[1] +notes = []", apart["patch"])
        self.assertIn("[2] +Keep the key safe.", apart["documents"])  # numbered on from the code
        self.assertNotIn("Keep the key safe", apart["patch"])
        self.assertNotIn("notes = []", apart["documents"])

    def test_the_request_that_answers_the_rows_is_the_one_asked_with_no_such_tick(self):
        given = []
        for names in ((SCOPE,), (SCOPE, FIRST, DOCUMENTS)):
            scene = self.scene(*names)
            answers(scene, "yes", says(**{FIRST: NONE}))
            self.step(scene)
            call = scene.calls()[0]
            given.append((call["argv"], call["stdin"]))
        self.assertEqual(*given)

    def test_a_step_of_code_alone_is_asked_as_ever(self):
        for papers in ((), (DOCUMENTS,)):
            scene = self.scene(SCOPE, FIRST, *papers)
            answers(scene, says(**{FIRST: NONE}))
            self.step(scene, page=None)
            self.assertEqual([sorted(each) for each in self.sent(scene)][0], ["items", "lenses", "patch", "task"])

    def test_with_no_such_tick_no_document_is_sent(self):
        scene = self.scene(SCOPE, FIRST)
        self.step(scene)
        self.assertNotIn("Keep the key safe", json.dumps(self.sent(scene)))

    def test_with_scope_off_the_one_call_holds_both(self):
        scene = self.scene(FIRST, DOCUMENTS)
        answers(scene, says(**{FIRST: NONE}))
        self.assertEqual(self.step(scene), [f"◦ {FIRST} nothing found in this change"])
        (one,) = self.sent(scene)
        self.assertEqual(sorted(one), ["context", "documents", "lenses", "patch", "task"])

    def test_a_reviewer_of_a_lens_s_own_is_sent_both_in_its_one_call(self):
        for once in (False, True):
            scene, stand_in = self.scene(SCOPE, FIRST, DOCUMENTS, own=(FIRST,), once=once), Router(self)
            self.step(scene)
            (given,) = [json.loads(each["input"]) for _, _, each in stand_in.asked]
            self.assertIn("[2] +Keep the key safe.", given["documents"])
            self.assertIn(words.LENS_DOCUMENTS, stand_in.asked[0][2]["instructions"])
            self.assertEqual(len(scene.calls()), 1)  # the rows alone

    def test_what_is_held_back_of_code_is_held_back_of_documents(self):
        scene = self.scene(SCOPE, FIRST, DOCUMENTS)
        answers(scene, "yes", says(**{FIRST: NONE}))
        key = "sk-ant-" + "a1B2" * 12
        block = self.step(scene, page=f"Keep it.\nThe key is {key}.\n")
        self.assertNotIn(key, json.dumps(self.sent(scene)))
        self.assertEqual(block, [f"◦ {FIRST} nothing found in this change", f"◦ held back {PAGE}"])

    def test_documents_past_the_limit_leave_the_rows_answered_and_the_lens_not_reviewed(self):
        scene = self.scene(SCOPE, FIRST, DOCUMENTS)
        block = self.step(scene, page="A line of a long page.\n" * (review.LIMIT_BYTES // 20))
        self.assertEqual((asked(scene), states(scene)[KEEPS]), ([[SORTED, LISTED]], "fulfilled"))
        (line,) = block
        self.assertTrue(line.startswith(f"◦ {FIRST} not reviewed · "), line)
        self.assertIn("KB", line)

    def test_it_spends_no_one_time_attempt_past_the_limit(self):
        scene, stand_in = self.scene(SCOPE, FIRST, DOCUMENTS, own=(FIRST,), once=True), Router(self)
        self.step(scene, page="A line of a long page.\n" * (review.LIMIT_BYTES // 20))
        self.assertEqual((stand_in.asked, (scene.where / machine.ATTEMPTS).exists()), ([], False))


class DocumentsAloneTests(Documents):
    """A step of documents alone, which nothing else reads."""

    def test_the_lenses_read_it_and_no_row_of_it_is_asked_about(self):
        scene = self.scene(SCOPE, FIRST, DOCUMENTS)
        answers(scene, says(**{FIRST: NONE}))
        block = self.step(scene, code=None)
        self.assertEqual(block, [f"◦ {FIRST} nothing found in this change"])
        (one,) = self.sent(scene)
        self.assertEqual((sorted(one), one["patch"]), (["context", "documents", "lenses", "patch", "task"], ""))
        self.assertEqual(states(scene)[KEEPS], "documents")  # never as passed
        self.assertEqual(self.step(scene, code=None), [])  # done again unchanged, it is not asked again
        self.assertEqual(len(scene.calls()), 1)

    def test_with_no_such_tick_it_is_read_by_nothing_and_spends_no_attempt(self):
        scene, stand_in = self.scene(SCOPE, FIRST, SECOND, own=(FIRST,), once=True), Router(self)
        block = self.step(scene, code=None)
        self.assertEqual(block, [f"◦ {name} {words.REVIEW_NO_CODE}" for name in (FIRST, SECOND)])
        self.assertEqual((stand_in.asked, scene.calls()), ([], []))

    def test_a_reviewer_asked_once_reads_it_once(self):
        scene, stand_in = self.scene(SCOPE, FIRST, DOCUMENTS, own=(FIRST,), once=True), Router(self)
        self.step(scene, code=None)
        block = self.step(scene, code=None, page="Keep the key safer.\n")
        self.assertEqual(len(stand_in.asked), 1)
        self.assertEqual(block, [f"◦ {FIRST} saw an earlier version only · {MODEL} at high"])


class DocumentsFoundTests(Documents):
    """What is found there."""

    def test_a_finding_in_a_document_reads_as_a_design_finding(self):
        scene = self.scene(SCOPE, FIRST, SECOND, THIRD, DOCUMENTS)
        found = {"lines": [2], "sentence": SENTENCE}
        mixed = {"lines": [1, 2], "sentence": "The code does what the page asks."}
        answers(scene, "yes", says(**{FIRST: found, SECOND: {**mixed, "lines": [1]}, THIRD: mixed}))
        block = self.step(scene)
        self.assertEqual(
            block,
            [
                f"◦ {FIRST} design finding · «{SENTENCE}» · {PAGE}:1",
                f"◦ {SECOND} «{mixed['sentence']}» · keep.py:1",
                f"◦ {THIRD} «{mixed['sentence']}» · keep.py:1, {PAGE}:1",  # code is in it too
            ],
        )
        self.assertEqual((self.out["decision"], states(scene)[KEEPS]), ("block", "fulfilled"))

    def test_one_of_a_routed_reviewer_does_too(self):
        def finds(given):
            said = {"lenses": {FIRST: {"lines": [2], "sentence": SENTENCE}}}
            return ended("completed", output=[message(json.dumps(said))])

        scene = self.scene(SCOPE, FIRST, DOCUMENTS, own=(FIRST,), once=True)
        Router(self, finds)
        self.assertEqual(self.step(scene), [f"◦ {FIRST} design finding · «{SENTENCE}» · {PAGE}:1 · {MODEL} at high"])


class DocumentsTickTests(Documents):
    """The tick itself."""

    def test_it_is_kept_for_its_plan_alone_and_off_in_the_next(self):
        scene = self.scene(SCOPE, FIRST, DOCUMENTS)
        ticks = machine.lenses(scene.where)
        self.assertTrue(lens.documents(ticks, self.plan))
        self.assertEqual(ticks.last, (SCOPE, FIRST))
        self.assertEqual(lens.starts(ticks, None), (SCOPE, FIRST))
        self.assertEqual(lens.starts(ticks, self.plan), (SCOPE, FIRST, DOCUMENTS))
        self.assertFalse(lens.documents(ticks, "another"))
        self.assertEqual(lens.ticked(ticks, self.plan), (SCOPE, FIRST))  # it is no lens

    def test_it_is_no_tick_by_itself(self):
        self.assertIsNone(lens.chosen([DOCUMENTS]))
        self.assertEqual(lens.chosen([DOCUMENTS, FIRST]), (FIRST, DOCUMENTS))

    def test_the_picker_offers_it_last_unticked_with_what_the_person_should_know(self):
        from test_lens_ticks import draft

        scene = planned(self)
        machine.set_lenses(scene.where, scene.framed()["claims"][0]["plan"], (SCOPE, FIRST, DOCUMENTS), ())
        held = draft("Notes can be sent.", "A note is sent by mail.", "P2")
        code, said = scene.by_hand("show", str(scene.propose(held, current=True)["id"]))
        self.assertEqual(code, 0, said)
        last = said["lenses"][-1]
        self.assertEqual((last["name"], last["on"], last["note"]), (DOCUMENTS, False, words.PAPERS["note"]))
        self.assertEqual([each["name"] for each in said["lenses"] if each["on"]], [SCOPE, FIRST])


if __name__ == "__main__":
    unittest.main()
