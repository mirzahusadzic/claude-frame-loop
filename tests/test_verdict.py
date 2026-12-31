"""One review decides a finished step: a yes for a row passes it, a no keeps it open with the reviewer's sentence, and
a task passes with its steps. A verdict is given once for the same work, counts only as the hooks wrote it, and an
older check's pass stays a pass."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import os
import unittest
from types import SimpleNamespace
from unittest import mock

from older import reading
from reviewed import (
    FINDS,
    HITS,
    KEEPS,
    LISTED,
    ONE,
    SORTED,
    TWO,
    answers,
    ends,
    planned,
    rows_of,
    session_told,
    states,
    tasks_asked,
    told,
    work,
)
from scene import never_finished, told_rows
from test_closed_row import closed
from test_footprint import chain

from frameloop import claims, history, machine, steps, words

WHY = "A note is put before the last one, so the order is lost."
THREE = "Each note has a name."  # a task its person closes, with its step
NAMES, NAMED = "Each note is given a name as it comes.", "A new note is named."
HEX = {"claim": 64, "source": 32, "records": 64}


def records(scene):
    """Every review kept, by its path from the machine folder."""
    return {path.relative_to(scene.where).as_posix(): path for path in (scene.where / "reviews").rglob("*.json")}


class WalkTests(unittest.TestCase):
    """One plan of two steps walked from a no to a pass, each stop kept for the tests."""

    @classmethod
    def setUpClass(cls):
        test = SimpleNamespace(addCleanup=cls.addClassCleanup)
        never_finished(test)
        keeping = mock.patch.dict(os.environ, {history.RECOIL_SETTING: "memory"})
        keeping.start()
        cls.addClassCleanup(keeping.stop)
        cls.scene = scene = planned(test)
        # both steps done in one turn; a sentence that says no beside a yes, and one that says yes beside a no
        both = [("yes", "No, the change does not do this."), ("no", f"Yes. {WHY}")]
        answers(scene, told(*both, tokens=7100), told(("yes", ""), tokens=2300))
        work(scene, KEEPS, "notes = sorted(notes)\n")
        work(scene, FINDS, "def find(word): ...\n")
        cls.first, cls.block = ends(scene)
        cls.after_first = states(scene)
        cls.first_calls = scene.calls()
        cls.kept = list(records(scene))
        cls.history = json.loads((scene.where / history.NAME).read_text("utf-8")) if cls.kept else {}
        cls.next = session_told(scene)
        # the same work declared done again, then the no mended
        scene.done(KEEPS)
        ends(scene)
        cls.again = len(scene.calls())
        scene.hook("UserPromptSubmit", prompt="Made up.")
        answers(scene, "yes")
        work(scene, KEEPS, "notes = [*notes, new]\n")
        cls.mended, cls.mended_block = ends(scene)
        cls.after_mended = states(scene)
        cls.mended_calls, cls.tasks = len(scene.calls()), tasks_asked(scene)

    def test_a_yes_passes_a_row_and_a_no_keeps_its_step_open(self):
        self.assertEqual((self.after_first[KEEPS], self.after_first[FINDS]), ("open", "fulfilled"))
        self.assertEqual((self.after_mended[KEEPS], self.after_mended[FINDS]), ("fulfilled", "fulfilled"))
        self.assertEqual(self.first.get("decision"), "block")
        self.assertNotIn("decision", self.mended)

    def test_a_no_tells_claude_the_row_and_the_reviewers_sentence(self):
        line = next(each for each in told_rows(self.block) if LISTED in each)
        self.assertIn(words.STATE_FAILED, line)
        self.assertIn(f"{LISTED}{words.SEP}«Yes. {WHY}»", line)
        self.assertIn(f"«Yes. {WHY}»", self.next)  # and again at its next prompt
        self.assertNotIn(SORTED, self.block)  # the row it passed is not told as one to mend

    def test_the_tasks_pass_once_every_step_has_by_one_call_for_both(self):
        self.assertEqual((self.after_first[ONE], self.after_first[TWO]), ("open", "open"))
        self.assertEqual((self.after_mended[ONE], self.after_mended[TWO]), ("fulfilled", "fulfilled"))
        self.assertEqual(len(self.first_calls), 3)  # a review a step, and the no looked for in the other step
        self.assertEqual(self.mended_calls, 5)  # the mended step's, and then the tasks'
        self.assertEqual(self.tasks, [[ONE, TWO]])

    def test_the_words_of_the_sentence_never_change_the_answer(self):
        self.assertNotIn("«No, the change does not do this.»", self.block)
        self.assertEqual(self.after_first[FINDS], "fulfilled")  # a yes with nothing said beside it

    def test_the_same_work_done_again_asks_nothing(self):
        self.assertEqual(self.again, 3)

    def test_the_calls_and_the_tokens_are_told_with_each_steps_share(self):
        self.assertIn(f"{words.SEP}3 model calls, 11.7k tokens", self.block.split("\n")[0])
        shares = [(KEEPS, "2 model calls, 9.4k"), (FINDS, "1 model call, 2.3k")]
        said = [line.split("  ")[-1].strip() for line in self.block.split("\n")]
        at = said.index(f"{KEEPS}{words.SEP}2 model calls, 9.4k tokens")
        self.assertEqual(said[at : at + 2], [f"{step}{words.SEP}{used} tokens" for step, used in shares])
        self.assertIn(words.WHO["review"], self.block.split("\n")[at])  # what they are, once, before the first
        self.assertIn(f"{words.SEP}3 model calls, 330 tokens", self.mended_block.split("\n")[0])
        asked = (KEEPS, words.tasks_asked([ONE, TWO]), words.ADDED["step"])
        shares = [f"{said}{words.SEP}1 model call, 110 tokens" for said in asked]
        self.assertEqual([line.split("  ")[-1].strip() for line in self.mended_block.split("\n")][-4:-1], shares)

    def test_each_verdict_reaches_the_history_crossings_reads(self):
        rows = self.history["rows"]
        self.assertEqual([each["observed"] for each in rows], ["rests", "gap", "rests"])
        self.assertEqual([each["baseline"] for each in rows], ["yes", "no", "yes"])
        self.assertEqual(len({each["source"] for each in rows}), 3)  # Crossings takes a source once
        for each in rows:
            self.assertEqual((each["kind"], each["predicted"], each["repeat"]), ("part", "fulfilled", None))
            for key, size in HEX.items():
                self.assertRegex(each[key], rf"^[0-9a-f]{{{size}}}$")

    def test_a_passed_step_is_reviewed_once_however_often_the_project_is_opened(self):
        scene, before = self.scene, len(self.scene.calls())
        for source in ("startup", "resume", "clear"):
            scene.hook("SessionStart", source=source)
        ends(scene)
        self.assertEqual(states(scene)[KEEPS], "fulfilled")
        self.assertEqual(len(scene.calls()), before)

    def test_a_verdict_another_program_wrote_passes_nothing(self):
        scene = self.scene
        held = {name: (path, path.read_text("utf-8")) for name, path in records(scene).items()}
        name = next(name for name, (_, text) in held.items() if SORTED in text and '"no"' not in text)
        path, text = held[name]
        self.addCleanup(path.write_text, text, "utf-8")
        path.write_text(text.replace('"version": 1', '"version":  1'), "utf-8")  # the same words, by another hand
        self.assertEqual(states(scene)[KEEPS], "unread")
        self.assertIn(words.foreign(name, words.when("since", "")), session_told(scene))


class LaterTests(unittest.TestCase):
    """One plan of three steps done with the check off: one its check of an older release passed before, one whose task
    the person closes, and one that waits for the check. Then the check is switched on."""

    @classmethod
    def setUpClass(cls):
        test = SimpleNamespace(addCleanup=cls.addClassCleanup)
        steps = [(KEEPS, {SORTED: "T1", LISTED: "T1"}), (FINDS, {HITS: "T2"}), (NAMES, {NAMED: "T3"})]
        cls.scene = scene = planned(test, steps=steps, tasks=(ONE, TWO, THREE), on=False)
        for said, text in ((KEEPS, "notes = [*notes, new]\n"), (FINDS, "def find(word): ...\n"), (NAMES, "name = 1\n")):
            work(scene, said, text)
        ends(scene)
        cls.off = scene.calls(), states(scene)
        older(scene, FINDS, "rests")
        closed(scene, {"words": "Not wanted.", "about": THREE})
        machine.set_switch(scene.where, True)
        scene.hook("UserPromptSubmit", prompt="Made up.")
        _, cls.block = ends(scene)
        cls.on = states(scene)
        cls.calls = scene.calls()
        cls.next = session_told(scene)

    def test_a_step_done_with_the_check_off_is_reviewed_once_it_is_on(self):
        calls, before = self.off
        self.assertEqual((calls, before[KEEPS]), ([], "unread"))
        self.assertEqual(self.on[KEEPS], "fulfilled")
        self.assertEqual([rows_of(json.loads(call["stdin"])) for call in self.calls], [[SORTED, LISTED], [ONE, TWO]])

    def test_a_row_the_older_check_passed_stays_passed(self):
        self.assertEqual((self.on[FINDS], self.on[TWO]), ("fulfilled", "fulfilled"))
        self.assertNotIn(HITS, self.calls[0]["stdin"])

    def test_a_step_whose_every_task_is_closed_is_not_reviewed_nor_told(self):
        self.assertEqual(self.on[THREE], "rest")
        self.assertNotIn(NAMED, self.calls[0]["stdin"])
        for said in (self.block, self.next):
            self.assertNotIn(NAMES, said)
            self.assertNotIn(NAMED, said)


def older(scene, said, outcome):
    """A reading of each row of a step as the release before kept one: at the step's address now, with the digest of
    the row's step and its records' name, which nothing here opens any more."""
    held = chain(scene)
    row = scene.row("", said)
    address = dict(held.snaps[-1].addresses)[claims.row_id("", row)]
    for part in steps.part_claims(row):
        ids, plan = (claims.row_id("", part), claims.step_digest(part)), claims.plan_of(row)
        reading(scene.where, *ids, held.snaps[-1].tree, {"piece": address}, outcome, plan)


class ForgedTests(unittest.TestCase):
    """An older check's pass is a second way to pass a row, so a reading another program wrote counts for nothing."""

    def setUp(self):
        self.scene = planned(self, on=False)
        for said, text in ((KEEPS, "notes = [*notes, new]\n"), (FINDS, "def find(word): ...\n")):
            work(self.scene, said, text)
        ends(self.scene)

    def forge(self, said, mode):
        """A pass of each row of a step, written by hand in the form a reading was kept in."""
        row, snap = self.scene.row("", said), chain(self.scene).snaps[-1]
        made = {
            "predicts": "fulfilled",
            "tree": snap.tree,
            "sides": {"piece": dict(snap.addresses)[claims.row_id("", row)]},
            "outcome": "rests",
            "trials": ["baseline yes"],
            "runs": f"runs/{'a' * 32}/runs",
            "records": "b" * 64,
        }
        rows = [{"claim": claims.row_id("", p), "step": claims.step_digest(p), **made} for p in steps.part_claims(row)]
        path = self.scene.where / machine.READINGS_DIR / f"{machine.plan_folder(claims.plan_of(row))}.jsonl"
        path.parent.mkdir(exist_ok=True)
        with path.open(mode, encoding="utf-8") as held:
            held.writelines(json.dumps(each, sort_keys=True) + "\n" for each in rows)

    def test_a_file_of_readings_written_by_hand_passes_nothing(self):
        self.forge(FINDS, "w")
        machine.set_switch(self.scene.where, True)
        self.assertEqual(states(self.scene)[FINDS], "unread")

    def test_a_line_added_by_hand_to_real_readings_passes_nothing(self):
        older(self.scene, KEEPS, "rests")
        machine.set_switch(self.scene.where, True)
        self.assertEqual(states(self.scene)[KEEPS], "fulfilled")  # the real one passes
        self.forge(FINDS, "a")
        self.assertEqual(states(self.scene)[FINDS], "unread")

    def test_a_pass_with_a_later_miss_beside_it_passes_nothing(self):
        for outcome in ("rests", "gap"):
            older(self.scene, FINDS, outcome)
        machine.set_switch(self.scene.where, True)
        self.assertEqual(states(self.scene)[FINDS], "unread")


if __name__ == "__main__":
    unittest.main()
