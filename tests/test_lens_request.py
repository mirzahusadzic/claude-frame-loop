"""What a review is asked where the person ticked lenses: each beside the rows, in one call and one measured form, or by
themselves; what a lens answers; and what an answer out of form leaves."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import time
import unittest
from pathlib import Path

from reviewed import KEEPS, LISTED, SORTED
from routed import MODEL, Router, ended, message
from test_review_turn import ROWS, Asked

from frameloop import lens, review, router, words

CASE = Path(__file__).resolve().parent / "review" / "lenses.json"  # one made-up change, asked both ways, pinned
ALL = ("security", "performance", "concurrency", "failures")
TWO = ("security", "failures")
CLEAN = {"lines": [], "sentence": ""}
PATCH = "\n".join(
    [
        *("diff --git a/src/a.py b/src/a.py", "index 1..2 100644", "--- a/src/a.py", "+++ b/src/a.py"),
        *("@@ -10,3 +10,4 @@", " kept", "[1] -old", "[2] +new", "[3] +++count", " last"),
        *("diff --git a/gone.py b/gone.py", "--- a/gone.py", "+++ /dev/null", "@@ -7 +0,0 @@", "[4] ---count", ""),
    ]
)


def finding(*lines, said="A name reaches the shell."):
    return {"lines": list(lines), "sentence": said}


def answer(lenses, verdict="yes", rows=2, **more):
    """A review's whole answer: each row's verdict, where any is asked, and what each lens says."""
    held = {f"I{n}": {"lines": [1], "sentence": "Made up.", "verdict": verdict} for n in range(1, rows + 1)}
    said = {**({"items": held} if rows else {}), "lenses": lenses, **more}
    return {"structured_output": said, "usage": {"input_tokens": 100, "output_tokens": 10}}


class LensRequestTests(Asked):
    def looked(self, *answers, lenses=ALL, rows=ROWS, named=None, scope=True, afresh=True):
        """The step's review made with these lenses ticked: its calls, and its record."""
        scene = self.scene
        asked = review.Step(self.plan, KEEPS, "made-up", tuple(rows), None, tuple(lenses), scope)
        if afresh:
            (scene.where / review.name_of(asked)).unlink(missing_ok=True)
            (scene.outside / "calls.jsonl").unlink(missing_ok=True)
        scene.fakes(claude={"reviews": list(answers) or ["yes"]})
        until = time.monotonic() + 600
        held, why, _ = review.step(scene.project, scene.where, self.held, self.cid, asked, (None, None), until, named)
        self.assertIsNone(why)
        self.assertEqual(review.kept(scene.where, self.plan, "made-up"), held)
        for name, each in held.get("lenses", {}).items():
            self.assertEqual(each.pop("question"), lens.digest(name))  # the words it answered, so other ones ask anew
        return scene.calls(), held

    def test_each_form_is_asked_as_it_was_measured_to_the_byte(self):
        case = json.loads(CASE.read_text("utf-8"))
        for form, scope in (("beside", True), ("alone", False)):
            with self.subTest(form=form):
                made = review.request(case["task"], case["rows"], case["patch"], ALL, scope)
                self.assertEqual(json.dumps(made, sort_keys=True), json.dumps(case[form], sort_keys=True))

    def test_with_no_lens_nothing_of_one_is_sent(self):
        plain = review.request(KEEPS, ROWS, PATCH)
        self.assertEqual(plain, review.request(KEEPS, ROWS, PATCH, (), True))
        self.assertNotIn("lens", json.dumps(plain).casefold())
        self.assertEqual(plain["instructions"], words.REVIEW_INSTRUCTION)

    def test_the_lenses_ticked_are_asked_in_the_same_call_as_the_rows(self):
        calls, held = self.looked(answer({"security": finding(1), "failures": CLEAN}), lenses=TWO)
        self.assertEqual(len(calls), 1)
        sent = json.loads(calls[0]["stdin"])
        self.assertEqual([each["item"] for each in sent["items"]], [SORTED, LISTED])
        self.assertEqual([each["id"] for each in sent["lenses"]], ["security", "failures"])
        self.assertEqual({each["id"]: each["question"] for each in sent["lenses"]}, {n: words.LENSES[n] for n in TWO})
        self.assertEqual([row["verdict"] for row in held["rows"]], ["yes", "yes"])
        self.assertEqual(held["lenses"]["security"], {**finding(1), "at": ["keep.py:1"]})
        self.assertEqual(held["lenses"]["failures"], {})  # nothing found

    def test_a_lens_out_of_form_reads_not_reviewed_and_the_rows_stand_with_no_other_call(self):
        out = {
            "no line": finding(),
            "no sentence": {"lines": [1], "sentence": " "},
            "a line that is not there": finding(2),
            "a truth for a line": finding(True),
            "more than was asked": {**finding(1), "verdict": "no"},
            "text": "none",
        }
        for name, said in out.items():
            with self.subTest(name=name):
                calls, held = self.looked(answer({"security": said, "failures": CLEAN}), lenses=TWO)
                self.assertEqual((len(calls), [row["verdict"] for row in held["rows"]]), (1, ["yes", "yes"]))
                self.assertEqual(held["lenses"], {"security": {"why": words.REVIEW_UNANSWERED}, "failures": {}})
        for said in ({"failures": CLEAN}, "none", None):
            with self.subTest(said=said):
                calls, held = self.looked(answer(said), lenses=("security",))
                self.assertEqual((len(calls), held["lenses"]), (1, {"security": {"why": words.REVIEW_UNANSWERED}}))

    def test_with_scope_off_the_lenses_are_asked_alone_and_no_row_is_answered(self):
        calls, held = self.looked(answer({"security": finding(1)}, rows=0), lenses=("security",), scope=False)
        sent = json.loads(calls[0]["stdin"])
        self.assertEqual((sent["context"], "items" in sent), ([SORTED, LISTED], False))
        skipped = [{"words": row, "why": words.SCOPE_OFF} for row in ROWS]
        self.assertEqual((held["rows"], held["lenses"]["security"]["lines"]), (skipped, [1]))
        unreadable = {"structured_output": {"lenses": 3}}
        calls, held = self.looked(unreadable, answer({"security": CLEAN}, rows=0), lenses=("security",), scope=False)
        self.assertEqual((len(calls), held["lenses"]), (2, {"security": {}}))  # one nobody can read is asked again
        calls, held = self.looked(unreadable, lenses=("security",), scope=False)
        self.assertEqual((len(calls), held["lenses"]), (2, {"security": {"why": words.REVIEW_UNANSWERED}}))

    def test_a_routers_model_is_asked_the_same_and_its_findings_stand(self):
        said = {"items": answer({})["structured_output"]["items"], "lenses": {"security": finding(1)}}
        stand_in = Router(self, ended("completed", output=[message(json.dumps(said))]))
        calls, held = self.looked(lenses=("security",), named=router.Named(MODEL))
        self.assertEqual((calls, len(stand_in.asked)), ([], 1))
        self.assertEqual(json.loads(stand_in.asked[0][2]["input"])["lenses"][0]["id"], "security")
        self.assertEqual(held["lenses"]["security"]["at"], ["keep.py:1"])

    def test_a_review_that_gave_nothing_says_so_of_each_lens(self):
        _, held = self.looked({"exit": 1}, lenses=("security",))
        self.assertEqual(held["why"], words.REVIEW_SILENT)
        self.assertEqual(held["lenses"], {"security": {"why": words.REVIEW_SILENT}})

    def test_what_a_lens_said_before_stays_where_it_is_not_asked_again(self):
        self.looked(answer({"security": finding(1)}, rows=1), lenses=("security",), rows=[SORTED])
        _, held = self.looked(lenses=(), rows=[LISTED], afresh=False)
        self.assertEqual((len(held["rows"]), held["lenses"]["security"]["lines"]), (2, [1]))
        _, held = self.looked(answer({"security": CLEAN}, rows=1), lenses=("security",), rows=[LISTED], afresh=False)
        self.assertEqual(held["lenses"], {"security": {}})  # its newer answer takes the place of the old
        _, held = self.looked("yes", lenses=())
        self.assertNotIn("lenses", held)

    def test_each_numbered_line_is_known_by_its_file_and_its_line(self):
        self.assertEqual(lens.places(PATCH), ["src/a.py:11", "src/a.py:11", "src/a.py:12", "gone.py:7"])
        self.assertEqual(lens.places(""), [])
        told = lens.answers({"security": finding(3, 1, 3)}, ("security",), PATCH)
        self.assertEqual(told["security"]["at"], ["src/a.py:11", "src/a.py:12"])

    def test_a_row_that_something_stays_as_it_is_needs_no_changed_line(self):
        self.assertIn("stays as it is can be met without a changed line", words.REVIEW_INSTRUCTION)
        self.assertNotIn("stays as it is", review.request(KEEPS, ROWS, PATCH, ALL, False)["instructions"])


if __name__ == "__main__":
    unittest.main()
