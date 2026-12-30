"""The sieve before every new plan. The first call for a request keeps nothing and answers with the prompt the agent
sorts it by, and each label of a row is the agent's own: one it left out sends the plan back, and code makes none up."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import hashlib
import json
import unittest
from pathlib import Path

from scene import Scene, declared, entry, lay, on_item
from test_propose_text import FRONT, SCHEMA, field

from frameloop import ledger, words

TASK = "The list says how many notes there are."
WORK = "The count follows each note added or removed."
STEP = "The list counts its notes"


def plan(*more, laid=True, **changed):
    """A whole plan of one task and the work under it, with the rows `more` beside them; `changed` over its work."""
    items = [declared("T1", TASK), {**entry("W1", WORK, rests=[on_item("T1")]), **changed}, *more]
    return lay(items, [(STEP, ["W1"])], laid=laid)


def without(label):
    held = plan()
    del held["items"][1][label]
    return held


def labels_of(row) -> list:
    return [row[label] for label in ledger.LISTS]


def kept(said) -> dict:
    """The proposal `propose` kept, as its file holds it."""
    return json.loads(Path(said["path"]).read_text("utf-8"))


class FirstCallTests(unittest.TestCase):
    def test_the_first_call_answers_with_the_sieve_and_keeps_nothing(self):
        whole = plan(laid=False)
        for sent in ({"title": "Count", "asked": whole["asked"], "laid": None}, whole):
            with self.subTest(items="items" in sent):
                scene = Scene(self)
                said = scene.propose(sent)
                self.assertEqual((said["id"], said["path"], said["faults"]), (None, None, []))
                self.assertEqual(said["lay"], words.lay_out(whole["asked"]))
                self.assertEqual(said["said"], words.LAY_ANSWER)
                self.assertFalse((scene.where / "proposals").exists())
                self.assertIsNotNone(scene.propose({**whole, "laid": said["laid"]})["id"])  # the second call keeps it

    def test_a_request_meets_it_once_however_often_its_plan_is_mended(self):
        scene = Scene(self)
        laid = scene.propose({"title": "Count", "asked": plan()["asked"], "laid": None})["laid"]
        for sent in (without("layer"), without("status")):
            back = scene.propose({**sent, "laid": [laid]})
            self.assertEqual((back["id"], back["said"]), (None, words.NOT_PROPOSED))
            self.assertNotIn("lay", back)  # its faults alone
        first = scene.propose({**plan(), "laid": [laid]})
        self.assertIsNotNone(first["id"])
        again = {**plan(), "title": "Count them", "laid": [laid]}  # as after a change of the person's in the picker
        self.assertIsNotNone(scene.propose(again)["id"])

    def test_what_they_add_before_their_yes_brings_it_no_second_time(self):
        scene = Scene(self)
        asked = plan()["asked"]
        laid = scene.propose({"title": "Count", "asked": asked, "laid": None})["laid"]
        for more in ("Go on.", "Go on.\nAnd number them."):
            said = scene.propose({**plan(), "asked": f"{asked}\n{more}", "laid": [laid]})
            self.assertIsNotNone(said["id"], said)
            self.assertEqual(kept(said)["ledger"]["asked"], f"{asked}\n{more}")

    def test_what_they_ask_after_an_approval_meets_it_anew(self):
        scene = Scene(self)
        laid = [scene.propose({"title": "Count", "asked": plan()["asked"], "laid": None})["laid"]]
        first = scene.propose({**plan(), "laid": laid})
        laid.append(first["laid"])  # as the band keeps what each answer names
        self.assertEqual(scene.approving(first["id"], "--ticked", "0,1")[0], 0)
        row = entry("W2", "The search looks in each note.", rests=[on_item("T2")])
        found = [declared("T2", "Notes can be found by a word."), row]
        after = {**lay(found, [("Notes can be found", ["W2"])], asked="Let me find a note by a word."), "laid": laid}
        met = scene.propose(after)
        self.assertEqual((met["id"], met["said"]), (None, words.LAY_ANSWER))
        self.assertIsNotNone(scene.propose({**after, "laid": [*laid, met["laid"]]})["id"])
        why = {"words": "The count is late.", "about": TASK}  # and the plan before it comes back under its own request
        back = scene.propose({**plan(), "reason": why, "laid": laid})
        self.assertIsNotNone(back["id"], back)

    def test_with_no_request_of_theirs_each_plan_after_an_approval_meets_it_anew(self):
        scene = Scene(self)
        first = {**plan(), "asked": ""}
        laid = [scene.propose({**first, "laid": None})["laid"]]
        self.assertIsNotNone(scene.propose({**first, "laid": laid, "title": "Count them"})["id"])  # mended, and kept
        self.assertEqual(scene.approving(scene.propose({**first, "laid": laid})["id"], "--ticked", "0,1")[0], 0)
        row = {**entry("W2", "The search looks in each note."), "rests": []}
        after = {**lay([row], [("Notes can be found", ["W2"])]), "asked": "", "laid": laid}
        met = scene.propose(after)
        self.assertEqual((met["id"], met["said"]), (None, words.LAY_ANSWER))
        self.assertIsNotNone(scene.propose({**after, "laid": [*laid, met["laid"]]})["id"])

    def test_a_reason_with_no_rows_sorts_nothing_and_meets_none(self):
        scene = Scene(self)
        ref = scene.propose(plan())["id"]
        self.assertEqual(scene.approving(ref, "--ticked", "0,1")[0], 0)
        close = {"title": "Close it", "reason": {"words": "No longer wanted.", "about": TASK}, "laid": None}
        said = scene.propose({**close, "asked": "Drop the count."})
        self.assertIsNotNone(said["id"], said)


class LabelTests(unittest.TestCase):
    def test_a_plan_with_a_label_missing_comes_back(self):
        for label, allowed in ledger.LISTS.items():
            with self.subTest(label=label):
                back = Scene(self).propose(without(label))
                self.assertIsNone(back["id"])
                self.assertEqual(len(back["faults"]), 1)
                self.assertIn(label, back["faults"][0])
                other = Scene(self).propose(plan(**{label: "work"}))  # of no list
                self.assertIsNone(other["id"])
                for each in allowed:
                    self.assertIn(each, other["faults"][0])  # which says what it may be

    def test_a_kind_of_row_stands_for_no_label(self):
        bare = {"id": "W1", "words": WORK, "kind": "work", "rests": [on_item("T1")], "check": {"how": "seen"}}
        back = Scene(self).propose(lay([declared("T1", TASK), bare], [(STEP, ["W1"])]))
        self.assertIsNone(back["id"])

    def test_a_label_stands_in_the_plan_as_it_was_given(self):
        rows = [
            entry("P1", "The count stands above the list.", None, (), "interpretation", "unverified", "disputed"),
            entry(
                "U1", "The count may be slow with many notes.", None, [on_item("W1")], "unknown", layer="uncertainty"
            ),
            entry(
                "E1", "Notes are kept in one file.", None, (), "evidence", "source_supported", "observed", "evidence"
            ),
            entry("X1", "The list is one line longer.", None, (), "consequence", "unverified", layer="consequence"),
        ]
        sent = plan(*rows, layer="architecture", status="missing")
        said = Scene(self).propose(sent)
        self.assertEqual(said["faults"], [])
        self.assertNotIn("mended", said["said"])
        given = {row["id"]: labels_of(row) for row in sent["items"]}
        held = kept(said)["ledger"]["items"]
        self.assertEqual({row["id"]: labels_of(row) for row in held}, given)

    def test_a_label_in_other_letters_is_read_as_the_one_it_spells(self):
        said = Scene(self).propose(plan(provenance="Proposed", layer="Implementation"))
        self.assertEqual(said["faults"], [])
        self.assertIn(words.mended(WORK, "labels", labels="layer implementation, provenance proposed"), said["said"])

    def test_a_task_no_work_serves_keeps_its_labels_as_it_is_put_off(self):
        later = {**declared("T2", "The count is read aloud."), "layer": "product_posture", "status": "disputed"}
        scene = Scene(self)
        said = scene.propose(plan(later))
        self.assertEqual(said["faults"], [])
        put_off = [row for row in kept(said)["found"] if row["id"] == "T2"]
        self.assertEqual([labels_of(row) for row in put_off], [labels_of(later)])
        self.assertEqual(scene.approving(said["id"], "--ticked", "0,1")[0], 0)
        self.assertNotIn("The count is read aloud.", [row["words"] for row in scene.framed()["claims"]])  # no task

    def test_a_command_beside_a_review_keeps_the_labels_of_its_row(self):
        both = {"how": "seen", "words": WORK, "command": "true"}
        said = Scene(self).propose(plan(check=both, layer="architecture", status="missing"))
        self.assertEqual(said["faults"], [])
        rows = [row for row in kept(said)["ledger"]["items"] if row["words"] == WORK]
        self.assertEqual([labels_of(row) for row in rows], [labels_of(rows[0])] * 2)


class TextTests(unittest.TestCase):
    def test_the_guide_asks_for_the_labels_and_never_says_to_leave_them_out(self):
        self.assertIn("Give each item an id, its layer, role, provenance and status", words.LAY_OUT)
        self.assertIn("The four labels of an item are yours to give", words.LAY_ANSWER)
        for text in (words.LAY_ANSWER, words.PROPOSE, FRONT, SCHEMA):
            self.assertNotRegex(text, r"[Ll]eave out each item|fills? (them|it) in|in one call")

    def test_the_agent_is_asked_to_sort_first_and_never_to_write_the_plan(self):
        """The sieve sorts, and code builds the plan: asked for a plan, the agent makes up its mind before it sorts."""
        for text in (words.LAY_ANSWER, words.PROPOSE, FRONT):
            self.assertRegex(text, r"([Tt]he|that) matrix")
            self.assertRegex(text, r"frame-loop builds the plan from (it|that)")
            self.assertNotRegex(text, r"[Ss]ends? (the|a) (whole )?plan")

    def test_the_tool_asks_for_each_label_on_every_row(self):
        for label, allowed in ledger.LISTS.items():
            with self.subTest(label=label):
                self.assertTrue(field(label))
                self.assertRegex(SCHEMA, rf"\b{label}: {{\s*enum: \[{', '.join(repr(each) for each in allowed)}\]")
        self.assertIn("required: ['id', 'words', 'layer', 'role', 'provenance', 'status']", SCHEMA)
        self.assertNotIn("kind: { enum: ['task'", SCHEMA)
        for said in (FRONT, words.PROPOSE):
            self.assertRegex(said, "([Aa]|with a) title alone")

    def test_the_example_the_tool_shows_gives_all_four(self):
        shown = json.JSONDecoder().raw_decode(FRONT.split("\nExample\n`", 1)[1])[0]
        for row in shown["items"]:
            self.assertLessEqual(set(ledger.LISTS), set(row))


class OrderTests(unittest.TestCase):
    """For new work Claude is asked to get the sieve before it looks into the code, in the three texts it reads: as a
    session starts, in few words, and in the tool and the answer that brings the sieve, with each stage. A text alone
    is held here, as code cannot tell what Claude looked at before the call."""

    PARTS = "what they asked for, what you assume and what you do not know yet"

    def in_order(self, text: str, *stages: str):
        at = 0
        for stage in stages:
            found = text.find(stage, at)
            self.assertGreaterEqual(found, 0, f"{stage!r} is missing, or comes too early")
            at = found + len(stage)

    def test_a_session_is_told_it_as_it_starts(self):
        self.in_order(
            words.PROPOSE,
            "call mcp__frame-loop__propose",
            "Get the sieve with a title alone",
            "before you look into the code",
            "Sort by it, look, then send the matrix",
            "frame-loop builds the plan from it",
        )

    def test_the_tool_tells_its_two_calls_in_that_order(self):
        self.in_order(
            FRONT,
            "1. A title alone. For new work, send it before you look into the code",
            "the sieve, the lists to sort it on",
            self.PARTS,
            "Then look up what bears on it",
            "go back over the gaps",
            "before you settle on any plan",
            "2. The matrix that gives",
            "its four labels",
            "and last the order of work",
        )

    def test_the_answer_that_brings_the_sieve_asks_for_the_look_after_it(self):
        self.in_order(
            words.LAY_ANSWER,
            "Think the request through with it first",
            self.PARTS,
            "Then look up the code and the evidence",
            "go back over the gaps",
            "lay everything out as you find it, the order of work last",
            "Send that matrix in the next propose call",
            "The four labels of an item are yours to give",
        )

    def test_when_a_plan_is_needed_is_told_as_before(self):
        self.assertIn(
            "When they ask for work that changes the project, call mcp__frame-loop__propose before your first edit, "
            "for a small change too, without asking whether to. A question needs no plan, nor does measuring, a try "
            "that leaves the project's files as they were, or pushing, nor work that an approved plan covers. An edit "
            "that a step turns out to need for its rows to hold, as an import or a line of `.gitignore`, is covered "
            "too: tell the person of it in your last message.\n",
            words.PROPOSE,
        )
        self.assertIn("Don’t call it for a question, or for work an approved plan already covers.", FRONT)

    def test_the_sieve_itself_keeps_every_byte(self):
        self.assertEqual(
            hashlib.sha256(words.LAY_OUT.encode("utf-8")).hexdigest(),
            "a34150cda6d52a95a2e62d888ad77db762a87725571cf729e32bda814446049c",
        )


if __name__ == "__main__":
    unittest.main()
