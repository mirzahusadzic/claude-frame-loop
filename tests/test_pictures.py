"""The README's two recordings, one of a real plan and one of the settings: where they stand, how large they are drawn,
what they weigh, and the tool's own words they show, so that one the tool has moved on from is noticed. And the icon."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import math
import re
import unittest
from pathlib import Path
from xml.etree import ElementTree

from frameloop import lens, words

ROOT = Path(__file__).resolve().parent.parent
IMAGES = ROOT / "docs" / "images"
README = (ROOT / "README.md").read_text("utf-8")
RECORDING_BYTES, SETTINGS_BYTES = 3_000_000, 1_500_000  # each install of the plugin downloads them
# A recording of the README in the middle of the page, and the caption under it: its file, how much of the page's width
# it takes where that is said, its description and the caption.
SHOWN = re.compile(
    r'<p align="center"><img src="docs/images/(?P<file>[\w.-]+)"(?: width="(?P<wide>\d+%)")? alt="(?P<said>[^"]*)"></p>'
    r'\n\n<p align="center"><em>(?P<caption>[^<]+)</em></p>\n'
)

# What each picture shows in the tool's own words, read from it as it was made. One of them renamed means the picture is
# old: it is made again and these are read again, never changed alone.
TABS = ["Decide", "Work", "Found", "Checks", "Lenses"]
FILMED = ["Decide", "Work", "Checks", "Lenses"]  # those the plan of the recording has: nothing was found for it
REVIEWER = "Opus 5.6"  # who reviews in both, as Claude Code named its models then
LENSES = {
    "scope": "Reviews each change against the plan you approved",
    "security": "Looks for unauthorized access and exposed secrets or personal data",
    "concurrency": "Looks for simultaneous operations that interfere with each other",
    "failures": "Looks for data loss caused by errors, interruptions or upgrades",
    "documents": "Lets the lenses read changed documents as well",
}
PICKER = (  # what the look of the picker is known by
    "lenses · ",
    "I'd build",
    "Check",
    "To answer",
    "Risks you take",
    "Review",
    "Yes",
    "No",
    "OK, build it",
    "OK, send back the rows marked no",
    "send your change",
    " · {n} left to answer",
    "same as Scope",
    "build",
    "tick or untick",
    "enter",
    "change",
    "tabs",
    "help",
    "esc",
    "close",
)
RECORDED = (
    "only the lenses read documents · accuracy not yet measured",
    "model call{s} for each finished step",
    "up to {n} for the plan, with one review per step and no retries",
    "reviewing {n} of {total}",
    "{passed} of {total} {tasks} passed",
    "nothing found in this change",
    "held",
    "checks {n} of {m}",
    "reviewer",
    "{model} at {effort}",
    "{paths} and {n} more",
    "Claude goes on with these.",
)
SETTINGS = (
    "Everyday",
    "Astra reviews every revision, with all lenses in one call",
    "Sensitive data",
    "Opus reviews every revision; Astra reviews security once per step",
    "Infrastructure",
    "Astra reviews every revision; Opus reviews concurrency and failures once per step",
    "Economy",
    "Flash reviews every revision, with all lenses in one call",
    "Pre-release",
    "Astra reviews every revision; Opus reviews security and failures once per step",
    "{model} at {effort}",
    "same as Scope",
    "once per step",
    "every revision",
    "reviewed together with Scope, in one call",
    "off in new plans",
    "model default",
    "no limit",
    "input tokens per call",
    "output tokens per call",
    "Save {n} change{s}",
    "this project only",
    "tabs",
    "next",
    "enter",
    "change",
    "esc",
    "close",
)
# The backgrounds of the open tab and of the row at the cursor, by the band's name for each, as the pictures show them:
# a dark terminal of 256 colours.
GROUNDS = {"TAB": ("selectionBg", (0, 95, 135)), "ROW": ("userMessageBackground", (48, 48, 48))}


def shown(text: str) -> dict:
    """Each picture by its file, as it stands on the page."""
    return {found["file"]: found for found in SHOWN.finditer(text)}


def pictures(text: str) -> dict:
    """Each picture's description by its file, for a reader who does not see it."""
    return {file: found["said"] for file, found in shown(text).items()}


class RecordingTests(unittest.TestCase):
    def test_the_readme_opens_with_it_before_anything_is_listed(self):
        opening = README.split("\n- **", 1)[0]
        self.assertEqual(list(pictures(opening)), ["frame-loop.gif"])

    def test_it_stands_in_the_middle_with_its_caption(self):
        found = shown(README)["frame-loop.gif"]
        self.assertEqual(found["caption"], "A real session on a small made-up app, cut and sped up.")
        self.assertIsNone(found["wide"])  # as wide as the page

    def test_a_reader_who_does_not_see_it_is_told_what_happens_in_it(self):
        told = pictures(README).get("frame-loop.gif", "")
        self.assertGreater(len(told), 200)
        self.assertIn(f"four tabs: {', '.join(FILMED[:-1])} and {FILMED[-1]}", told)
        self.assertEqual([tab for tab in TABS if tab in FILMED], FILMED)

    def test_it_moves_plays_on_and_is_small_enough_for_each_install(self):
        held = (IMAGES / "frame-loop.gif").read_bytes()
        self.assertTrue(held.startswith(b"GIF89a"))
        self.assertGreater(held.count(b"\x21\xf9\x04"), 50)  # its pictures, one after another
        self.assertIn(b"NETSCAPE2.0", held)  # and round again
        self.assertLess(len(held), RECORDING_BYTES)


class SettingsTests(unittest.TestCase):
    def test_it_stands_in_the_section_that_names_the_settings(self):
        section = README.split("\n### Who reviews\n", 1)[1].split("\n---\n", 1)[0]
        self.assertIn("/frame-loop settings", section)
        self.assertEqual(list(pictures(section)), ["settings.gif"])

    def test_it_stands_in_the_middle_with_its_caption(self):
        found = shown(README)["settings.gif"]
        self.assertEqual(
            found["caption"], "Every tab of the settings, with a router, and the recipe for infrastructure."
        )

    def test_it_is_as_wide_as_the_first_recording(self):  # so its letters are as large as the picker's there
        first, second = (shown(README).get(name) for name in ("frame-loop.gif", "settings.gif"))
        self.assertIsNotNone(second)
        self.assertEqual((first["wide"], second["wide"]), (None, None))  # each as wide as the page lets it be
        sizes = [(IMAGES / name).read_bytes()[6:10] for name in ("frame-loop.gif", "settings.gif")]
        self.assertEqual(*sizes)

    def test_it_goes_through_every_tab(self):
        told = pictures(README).get("settings.gif", "")
        tabs = [name.capitalize() for name in (lens.SCOPE, *lens.OFFERED)] + ["Recipes"]
        places = [told.find(name) for name in tabs]
        self.assertNotIn(-1, places)
        self.assertEqual(places, sorted(places))  # named in the order they are gone through

    def test_it_moves_plays_on_and_is_small_enough_for_each_install(self):
        held = (IMAGES / "settings.gif").read_bytes()
        self.assertTrue(held.startswith(b"GIF89a"))
        self.assertGreater(held.count(b"\x21\xf9\x04"), 20)
        self.assertIn(b"NETSCAPE2.0", held)
        self.assertLess(len(held), SETTINGS_BYTES)


def colours(name: str) -> list:
    """The colours a recording is drawn in, by the one table that all its pictures share."""
    held = (IMAGES / name).read_bytes()
    table = held[13 : 13 + 3 * (2 << (held[10] & 7))]
    return [tuple(table[at : at + 3]) for at in range(0, len(table), 3)]


class NewLookTests(unittest.TestCase):
    def test_both_are_drawn_with_the_backgrounds_of_the_tab_and_of_the_row(self):
        band = (ROOT / "hooks" / "band.tsx").read_text("utf-8")
        for name, (said, colour) in GROUNDS.items():
            self.assertIn(f"\nconst {name} = '{said}'\n", band)
            for picture in ("frame-loop.gif", "settings.gif"):
                with self.subTest(picture=picture, background=name):
                    self.assertLess(min(math.dist(colour, drawn) for drawn in colours(picture)), 2)

    def test_the_picker_still_says_what_the_first_one_shows(self):
        said = set((ROOT / "docs" / "told.md").read_text("utf-8").splitlines())
        self.assertEqual([each for each in PICKER if each not in said], [])

    def test_the_description_tells_what_is_answered_in_it(self):
        told = pictures(README)["frame-loop.gif"]
        self.assertIn(
            "mark the first task no and take that back, say yes to a question and to a risk, and press OK", told
        )

    def test_both_name_who_reviews_with_the_version_as_the_tool_does(self):
        self.assertEqual(words.version_said("claude-opus-5-6"), REVIEWER)
        for name, told in pictures(README).items():
            with self.subTest(picture=name):
                self.assertIn(REVIEWER, told)


class IconTests(unittest.TestCase):
    """The icon is the name drawn: a frame and a loop, two links that hold each other."""

    GROUND, FRAME, LOOP = "#311420", "#ffa19c", "#b2f3cc"

    def setUp(self):
        self.ground, *self.drawn = ElementTree.parse(ROOT / "assets" / "icon.svg").getroot()

    def number(self, shape, *names: str) -> list:
        return [float(shape.get(name)) for name in names]

    def test_it_is_a_square_and_a_ring_and_nothing_else(self):
        self.assertEqual(self.ground.get("fill"), self.GROUND)
        kinds = [(shape.tag.rpartition("}")[2], shape.get("stroke")) for shape in self.drawn]
        ring, side = ("circle", self.LOOP), ("path", self.FRAME)
        # Each is cut free of what lies under it by a wider line in the colour of the ground.
        self.assertEqual(kinds, [("rect", self.FRAME), ("circle", self.GROUND), ring, ("path", self.GROUND), side])

    def test_each_passes_over_the_other_once(self):
        frame, _, ring, _, side = self.drawn
        x, y, wide, high = self.number(frame, "x", "y", "width", "height")
        cx, cy, r = self.number(ring, "cx", "cy", "r")
        right, foot = x + wide, y + high
        self.assertLess(math.hypot(right - cx, foot - cy), r)  # the square's corner is in the ring, so they cross twice
        over = cy - math.sqrt(r**2 - (right - cx) ** 2)  # where the ring meets the square's right side
        at, top, end = map(float, re.fullmatch(r"M([\d.]+) ([\d.]+)V([\d.]+)", side.get("d")).groups())
        self.assertEqual(at, right)  # and that side, drawn last, lies over it there, and nowhere else
        self.assertTrue(y < top < over < end < foot)

    def test_it_stands_in_the_middle_of_its_ground(self):
        frame, _, ring, _, _ = self.drawn
        (side,), (across, down) = self.number(self.ground, "width"), self.number(ring, "cx", "cy")
        for start, end in zip(self.number(frame, "x", "y"), (across, down)):
            self.assertEqual(start, side - end - float(ring.get("r")))  # as far from one edge as from the other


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
