"""What each lens says of itself: one formal sentence of what its review looks for, the same in the settings pane and in
the picker's Lenses tab, and never the question the reviewing model is asked."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import unittest
from pathlib import Path

from scene import Scene, declared, entry, lay, on_item

from frameloop import lens, words

SAID = {
    "scope": "Reviews each change against the plan you approved",
    "security": "Looks for unauthorized access and exposed secrets or personal data",
    "performance": "Looks for repeated work and unnecessary slow or paid calls",
    "concurrency": "Looks for simultaneous operations that interfere with each other",
    "failures": "Looks for data loss caused by errors, interruptions or upgrades",
    "documents": "Lets the lenses read changed documents as well",
}
SHOWN = (lens.SCOPE, *lens.OFFERED)
PLAN = lay(
    [declared("P1", "Notes can be printed."), entry("P1W", "A page is printed for each note.", rests=[on_item("P1")])],
    [("Pages are printed at once.", ["P1W"])],
    title="Notes can be printed.",
    asked="Notes can be printed.",
)


class LensSentencesTests(unittest.TestCase):
    def scene(self):
        scene = Scene(self)
        scene.write("README.md", "Notes.\n")
        return scene

    def test_the_settings_pane_shows_each_lens_with_its_sentence(self):
        code, said = self.scene().by_hand("reviewer")
        self.assertEqual(code, 0, said)
        self.assertEqual({each["name"]: each["asks"] for each in said["lenses"]}, {name: SAID[name] for name in SHOWN})

    def test_the_lenses_tab_shows_the_same_ones_and_that_of_the_documents(self):
        scene = self.scene()
        code, said = scene.by_hand("show", str(scene.propose(PLAN, current=True)["id"]))
        self.assertEqual(code, 0, said)
        offered = {name: SAID[name] for name in (*SHOWN, lens.DOCUMENTS)}
        self.assertEqual({each["name"]: each["asks"] for each in said["lenses"]}, offered)

    def test_each_is_a_statement_of_one_line_and_every_lens_has_one(self):
        self.assertEqual(words.LENS_ASKS, SAID)
        self.assertEqual({*words.LENS_ASKS}, {lens.SCOPE, lens.DOCUMENTS, *words.LENSES})
        for name, said in words.LENS_ASKS.items():
            with self.subTest(lens=name):
                self.assertRegex(said, r"^(Reviews|Looks for|Lets) [^?.·]+$")
                self.assertLessEqual(len(said), 70)  # one line beside its name, in a pane of 100 columns

    def test_what_the_reviewing_model_is_asked_stays_as_it_was_measured(self):
        case = json.loads((Path(__file__).parent / "review" / "lenses.json").read_text("utf-8"))
        asked = json.dumps(case)
        for name, question in words.LENSES.items():
            with self.subTest(lens=name):
                self.assertTrue(question.endswith("?"))
                self.assertNotIn(words.LENS_ASKS[name], asked)
        for name in lens.OFFERED:
            self.assertIn(words.LENSES[name], asked)


if __name__ == "__main__":
    unittest.main()
