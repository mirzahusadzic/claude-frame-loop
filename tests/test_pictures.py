"""The README's two pictures, a recording of a real plan and a still of the settings: where they stand, what they weigh,
and the tool's own words they show, so that a picture the tool has moved on from is noticed."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import re
import unittest
from pathlib import Path

from frameloop import lens, words

ROOT = Path(__file__).resolve().parent.parent
IMAGES = ROOT / "docs" / "images"
README = (ROOT / "README.md").read_text("utf-8")
RECORDING_BYTES, STILL_BYTES = 3_000_000, 300_000  # each install of the plugin downloads them
TOLD = re.compile(r"!\[([^\]]*)\]\(docs/images/([\w.-]+)\)")  # a picture of the README: its description and its file

# What each picture shows in the tool's own words, read from it as it was made. One of them renamed means the picture is
# old: it is made again and these are read again, never changed alone.
TABS = ["Decide", "Work", "Found", "Checks", "Lenses"]
LENSES = {
    "scope": "does it do what your plan says",
    "security": "can it harm, or leak user data",
    "concurrency": "can two things at once break it",
    "failures": "old data, or stopping halfway",
    "documents": "the lenses read changed documents too",
}
RECORDED = (
    "pick",
    "To answer",
    "Review",
    "Yes",
    "OK, build it",
    "model call{s} for each finished step",
    "reviewing {n} of {total}",
    "{passed} of {total} {tasks} passed",
    "nothing found in this change",
    "held",
    "checks {n} of {m}",
    "Claude goes on with these.",
)
SETTINGS = (
    "reviewer",
    "in this project alone",
    "{model} at {effort}",
    "as Scope",
    "once per step",
    "this session's own model",
    "{what} to Anthropic · your Claude sign-in pays",
    "{what} to {who} · your router pays",
)


def described(name: str) -> str:
    """A picture's description, for a reader who does not see it."""
    return dict((file, said) for said, file in TOLD.findall(README)).get(name, "")


class RecordingTests(unittest.TestCase):
    def test_the_readme_opens_with_it_before_anything_is_listed(self):
        opening = README.split("\n- **", 1)[0]
        self.assertEqual([file for _, file in TOLD.findall(opening)], ["frame-loop.gif"])

    def test_a_reader_who_does_not_see_it_is_told_what_happens_in_it(self):
        told = described("frame-loop.gif")
        self.assertGreater(len(told), 200)
        for tab in TABS:
            self.assertIn(tab, told)

    def test_it_moves_plays_on_and_is_small_enough_for_each_install(self):
        held = (IMAGES / "frame-loop.gif").read_bytes()
        self.assertTrue(held.startswith(b"GIF89a"))
        self.assertGreater(held.count(b"\x21\xf9\x04"), 50)  # its pictures, one after another
        self.assertIn(b"NETSCAPE2.0", held)  # and round again
        self.assertLess(len(held), RECORDING_BYTES)


class SettingsTests(unittest.TestCase):
    def test_it_stands_in_the_section_that_names_the_settings(self):
        section = README.split("\n### Switch it on\n", 1)[1].split("\n---\n", 1)[0]
        self.assertIn("/frame-loop settings", section)
        self.assertEqual([file for _, file in TOLD.findall(section)], ["settings.png"])

    def test_a_reader_who_does_not_see_it_is_told_what_it_lists(self):
        told = described("settings.png")
        self.assertGreater(len(told), 80)
        for name in (lens.SCOPE, *lens.OFFERED):
            self.assertIn(name.capitalize(), told)

    def test_it_is_a_small_still(self):
        held = (IMAGES / "settings.png").read_bytes()
        self.assertTrue(held.startswith(b"\x89PNG\r\n\x1a\n"))
        self.assertLess(len(held), STILL_BYTES)


class WordsTests(unittest.TestCase):
    def test_the_picker_has_the_tabs_the_recording_shows(self):
        labels = (ROOT / "hooks" / "band" / "labels.ts").read_text("utf-8")
        groups = re.search(r"\n  groups: \{(.+?)\},\n", labels).group(1)
        self.assertEqual(re.findall(r"'([^']+)'", groups), TABS)

    def test_the_lenses_are_those_the_pictures_show(self):
        offered = (lens.SCOPE, *lens.OFFERED, lens.DOCUMENTS)
        self.assertEqual({name: words.LENS_ASKS[name] for name in offered}, LENSES)

    def test_a_task_and_a_check_stand_as_the_recording_shows(self):
        self.assertEqual((words.TASK_STATES["rests"], words.STATE_HOLDS), ("passed", "held"))

    def test_every_other_word_the_pictures_show_is_still_said(self):
        said = set((ROOT / "docs" / "told.md").read_text("utf-8").splitlines())  # held to the code by test_words
        for each in (*RECORDED, *SETTINGS):
            with self.subTest(said=each):
                self.assertIn(each, said)


if __name__ == "__main__":
    unittest.main()
