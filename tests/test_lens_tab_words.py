"""What the picker's Lenses tab says of calls, of later revisions and of documents: in the terms the settings pane has,
each a short statement the band sets its numbers in."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest
from pathlib import Path

from scene import Scene, declared, entry, lay, on_item

from frameloop import lens, words

TICKED = {
    "plan": "up to {n} for the plan, with one review per step and no retries",
    "again": "{n} for each later revision of a step",
    "papers": "up to one additional call for a step that changes documents",
    "later": "the same reviewer also sees later revisions for {lenses}",
    "fresh": "new or reworded steps · {n}, each with one additional review",
    "elsewhere": "{lenses} · one review of each step here, in addition to any made elsewhere.",
}
PLAN = lay(
    [declared("P1", "Notes can be printed."), entry("P1W", "A page is printed for each note.", rests=[on_item("P1")])],
    [("Pages are printed at once.", ["P1W"])],
    title="Notes can be printed.",
    asked="Notes can be printed.",
)
TOLD = (Path(__file__).resolve().parents[1] / "docs" / "told.md").read_text("utf-8").split("\n")


class LensTabWordsTests(unittest.TestCase):
    def shown(self):
        scene = Scene(self)
        scene.write("README.md", "Notes.\n")
        code, said = scene.by_hand("show", str(scene.propose(PLAN, current=True)["id"]))
        self.assertEqual(code, 0, said)
        return said

    def test_the_picker_is_given_what_the_ticks_may_take_in_formal_terms(self):
        said = self.shown()["ticked"]
        self.assertEqual(said, {name: TICKED[name] for name in ("plan", "again", "papers", "later")})
        self.assertEqual(words.TICKED, TICKED)  # and what only a plan laid out again or taken on is told

    def test_a_later_version_is_a_revision_as_in_the_settings(self):
        self.assertIn("revision", words.REVIEWERS["every"])
        for name in ("again", "later"):
            self.assertIn("revision", words.TICKED[name])

    def test_the_tick_for_documents_says_who_reads_them_and_that_it_is_not_measured(self):
        (papers,) = [each for each in self.shown()["lenses"] if each["name"] == lens.DOCUMENTS]
        self.assertEqual(papers["note"], "only the lenses read documents · accuracy not yet measured")

    def test_the_last_tick_says_why_it_stays(self):
        self.assertIn("At least one must stay ticked. /frame-loop off stops all reviews.", TOLD)
        self.assertIn("model call{s} for each finished step", TOLD)


if __name__ == "__main__":
    unittest.main()
