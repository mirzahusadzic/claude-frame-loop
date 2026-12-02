"""Each journey of tests/journeys/ walked through the real hooks and command line: what the hooks show the person is
what its storyboard says, frame by frame, the rules over every frame hold, and the record the host's kit replays
against the band (tests/journeys/records.ts) is the one the code makes now."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest
from unittest import mock

import journey

from frameloop import words


class JourneyTests(unittest.TestCase):
    maxDiff = None  # a frame that differs on a runner is printed whole, with the reason a part was not read

    def test_each_journey_shows_what_its_storyboard_says_and_its_record_is_made_now(self):
        bands = {}
        for name in journey.JOURNEYS:
            with self.subTest(journey=name):
                bands[name] = journey.walk(self, name)
                if not journey.pending(name):  # a pending one waits for its calls: the kit holds it to fail
                    self.assertEqual(bands[name].faults, [])
        made = journey.record(bands)
        self.assertEqual(
            journey.RECORDS.read_text("utf-8"), made, "make the record again: python3 tests/journey.py --write"
        )
        unshown = {name for name, whom in journey.shown(bands).items() if whom is None}
        self.assertEqual(  # each sentence no journey shows is a debt that names the journey to show it
            set(journey.debts()), unshown, "make the debts again: python3 tests/journey.py --unshown"
        )

    def test_each_debt_has_an_address_that_is_there_a_journey_or_a_named_test(self):
        wrong = [
            f"{name} · {address}" for name, address in journey.debts().items() if not journey.address_holds(address)
        ]
        self.assertEqual(wrong, [])
        for gone in ("test_faults.NoSuchTests", "test_nothing.StandAsideTests", "view.spec.ts › no such test", "gone"):
            self.assertFalse(journey.address_holds(gone), gone)

    def test_the_record_is_the_same_on_a_machine_slow_enough_to_say_another_time(self):
        with mock.patch.object(words, "duration", lambda seconds: "1 m 40 s"):  # as a first run on a slow machine
            made = journey.record({name: journey.walk(self, name) for name in journey.JOURNEYS})
        self.assertNotIn("1 m 40 s", made)
        self.assertEqual(journey.RECORDS.read_text("utf-8"), made)

    def test_a_storyboard_reads_each_step_from_its_column_and_keeps_the_indent_of_a_line_that_goes_on(self):
        steps = journey.parsed("# a note\nyou type      hello\nyou see       one\n                two\n")
        self.assertEqual(steps, [{"kind": "you type", "text": "hello"}, {"kind": "you see", "text": "one\n  two"}])
        with self.assertRaises(ValueError):
            journey.parsed("you seeing     one\n")

    def test_a_name_in_braces_stands_for_any_words_and_nothing_else_is_loose(self):
        self.assertTrue(journey.matches("checked in {time} · 1 of 1", "checked in 3 s · 1 of 1  \n\n"))
        self.assertFalse(journey.matches("checked in {time} · 1 of 1", "checked in 3 s · 1 of 2"))
        for shown in ("reading 5 parts · 10 s", "reading 5 parts · 3 model calls · 10 s"):  # the spend where any
            self.assertTrue(journey.matches("reading 5 parts · {spent, where any} · {time}", shown), shown)
        self.assertFalse(journey.matches("reading 5 parts · {spent} · {time}", "reading 5 parts · 10 s"))

    def test_a_zero_that_leads_a_line_is_a_fault(self):
        band = journey.Band.__new__(journey.Band)
        band.frames = [
            {
                "step": {"kind": "you type", "text": "x"},
                "see": [{"kind": "at rest", "text": "frame-loop · 0 of 2 passed"}],
            }
        ]
        self.assertEqual(len(journey.ruled(band)), 1)


if __name__ == "__main__":
    unittest.main()
