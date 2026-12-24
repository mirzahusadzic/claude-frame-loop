"""What a review keeps, and the maintainer's list of the reviews: the record's fields with no text of the change in it,
and a script that reads the records, calls no model and writes nothing."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import hashlib
import json
import subprocess
import sys
import unittest
from pathlib import Path

from reviewed import KEEPS, LISTED, SORTED
from scene import Scene
from test_review_turn import EFFORT, MODEL, Asked

from frameloop import review, words

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "reviews.py"
SAID = "The line changes the work."  # the stand-in's sentence for every row


def run(*argv, cwd):
    done = subprocess.run(
        [sys.executable, str(SCRIPT), *argv], capture_output=True, text=True, encoding="utf-8", cwd=cwd
    )
    return done.returncode, done.stdout.splitlines()


def state(folder):
    """Every file under a folder, by its path, as its bytes stand."""
    return {path: path.read_bytes() for path in folder.rglob("*") if path.is_file()}


class ReviewRecordTests(Asked):
    maxDiff = None

    def test_a_record_holds_the_answers_and_what_they_took_and_no_text_of_the_change(self):
        calls, held, _, _ = self.review("no", event={"model": MODEL, "effort": {"level": EFFORT}})
        spent = {"input_tokens": 100, "cache_creation_input_tokens": 0, "cache_read_input_tokens": 0}
        self.assertGreaterEqual(held.pop("seconds"), 0)
        answer = {"lines": [1], "sentence": SAID, "verdict": "no"}
        patch = json.loads(calls[0]["stdin"])["patch"]
        self.assertIn("notes = [2]", patch)
        self.assertEqual(
            held,
            {
                **{"version": 1, "why": None, "step": KEEPS, "address": "made-up", "left": {}, "lines": 1, "tries": 1},
                "rows": [{"words": SORTED, **answer}, {"words": LISTED, **answer}],
                "patch": hashlib.sha256(patch.encode("utf-8")).hexdigest(),
                **{"model": MODEL, "effort": EFFORT, "served": "a-made-up-model", "cost_usd": 0.01},
                "tokens": {**spent, "output_tokens": 10},
            },
        )
        self.assertNotIn("notes = [", json.dumps(held))

    def test_a_kept_review_counts_only_in_its_own_form(self):
        _, held, _, _ = self.review("yes")
        path = self.scene.where / review.name_of(review.Step(self.plan, KEEPS, "made-up", ()))
        for text in ("{", "[]", json.dumps({**held, "version": 2}), json.dumps(held) + " "):
            path.write_text(text, "utf-8")
            self.assertIsNone(review.kept(self.scene.where, self.plan, "made-up"), text)

    def test_each_review_is_listed_with_its_answers(self):
        scene = self.scene
        _, held, _, _ = self.review("no", event={"model": MODEL, "effort": {"level": EFFORT}})
        torn = scene.where / "reviews" / "torn.json"
        torn.write_text("{", "utf-8")  # one torn is passed over
        self.addCleanup(torn.unlink)
        stood = (state(scene.where), state(scene.project), len(scene.calls()))
        code, out = run(str(scene.project), cwd=scene.outside)
        self.assertEqual(code, 0, out)
        took = words.duration(held["seconds"])
        self.assertEqual(
            out,
            [
                f"frame-loop reviews · {KEEPS} · a-made-up-model · xhigh · {took} · 1 model call, 110 tokens",
                f"  no · {SORTED} · {SAID}",
                f"  no · {LISTED} · {SAID}",
            ],
        )
        self.assertEqual((state(scene.where), state(scene.project), len(scene.calls())), stood)

    def test_a_review_lists_what_each_lens_said_after_its_rows(self):
        asked = {"security": {"lines": [1], "sentence": SAID, "at": ["keep.py:1"]}, "failures": {}}
        held = {"lenses": asked, "left": {".env": "key", "t.py": "test"}}
        self.assertEqual(
            words.reviews_lenses(review.lenses(held)),
            [
                f"  security · «{SAID}» · keep.py:1 · 1 file held back",
                f"  failures · {words.LENS_NONE} · 1 file held back",
            ],
        )
        self.assertEqual(words.reviews_lenses(review.lenses({"why": "Made up."})), [])

    def test_a_review_that_names_less_is_still_told_on_one_line(self):
        held = {"why": None, "step": "A step\nof two · lines.", "served": None, "model": None, "effort": None}
        held.update({"seconds": 61, "tokens": {"input_tokens": 0}, "tries": 1})
        self.assertEqual(
            words.reviews_head(held),
            "frame-loop reviews · A step\\u000aof two \\u00b7 lines. · 1 m 1 s · 1 model call",
        )
        self.assertEqual(
            words.reviews_head({"why": words.REVIEW_SILENT, "step": KEEPS}),
            f"frame-loop reviews · {KEEPS} · {words.REVIEW_SILENT}",
        )

    def test_a_project_with_no_review_and_a_line_out_of_its_form_say_so(self):
        scene = Scene(self)
        none = [words.REVIEWS_NONE.format(project=scene.project)]
        self.assertEqual(run(str(scene.project), cwd=scene.outside), (0, none))
        self.assertFalse(scene.where.exists())
        self.assertEqual(run(cwd=scene.outside), (2, [words.REVIEWS_USAGE]))
        self.assertEqual(run(str(scene.outside), cwd=scene.outside), (1, [words.NOT_GIT]))


if __name__ == "__main__":
    unittest.main()
