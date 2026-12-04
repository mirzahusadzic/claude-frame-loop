"""What each hook event does as the frame grows, and what a turn's end does when one row in a large frame is done."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

import scale

from frameloop import claims


class ActiveFrameTests(unittest.TestCase):
    def test_unchanged_events_grow_no_faster_than_the_rows_of_the_frame(self):
        small = scale.run_events(scale.make_scene(self, 1))
        large = scale.run_events(scale.make_scene(self, 40))
        small_rows, large_rows = 5, 200

        for (name, small_counts, _), (other, large_counts, _) in zip(small, large):
            self.assertEqual(name, other)
            self.assertEqual((small_counts.claude, small_counts.gadfly), (0, 0))
            self.assertEqual((large_counts.claude, large_counts.gadfly), (0, 0))
            for field in ("opened", "parsed", "processes"):
                self.assertLessEqual(
                    getattr(large_counts, field),
                    getattr(small_counts, field) + (large_rows - small_rows),
                    (name, field, small_counts, large_counts),
                )


class FinishedPlanTests(unittest.TestCase):
    def test_two_and_two_hundred_retired_plans_do_not_change_an_event(self):
        small_scene = scale.make_scene(self, 1)
        large_scene = scale.make_scene(self, 1)
        small_paths = {str(path) for path in scale.retired(small_scene, 2)}
        large_paths = {str(path) for path in scale.retired(large_scene, 200)}
        small = scale.run_events(small_scene)
        large = scale.run_events(large_scene)

        for (name, small_counts, small_reads), (other, large_counts, large_reads) in zip(small, large):
            self.assertEqual(name, other)
            self.assertEqual(small_counts, large_counts)
            self.assertFalse({str(path) for path in small_reads} & small_paths)
            self.assertFalse({str(path) for path in large_reads} & large_paths)


class KeptHistoryTests(unittest.TestCase):
    def test_ten_and_two_thousand_plans_of_accounts_and_readings_do_not_change_an_event(self):
        small_scene = scale.make_scene(self, 1)
        large_scene = scale.make_scene(self, 1)
        small_paths = {str(path) for path in scale.history(small_scene, 10)}
        large_paths = {str(path) for path in scale.history(large_scene, 2_000)}
        small = scale.run_events(small_scene)
        large = scale.run_events(large_scene)

        for (name, small_counts, small_reads), (other, large_counts, large_reads) in zip(small, large):
            self.assertEqual(name, other)
            self.assertEqual(small_counts, large_counts)
            self.assertFalse({str(path) for path in small_reads} & small_paths)
            self.assertFalse({str(path) for path in large_reads} & large_paths)


class OneDoneTests(unittest.TestCase):
    def test_one_done_in_two_hundred_rows_asks_only_for_its_piece_and_task(self):
        scene = scale.make_scene(self, 1, tasks=100, pieces=True, on=True)
        scene.fakes(
            claude={"result": "1. The piece holds."},
            gadfly={"readers": {"reading-": "rests"}},
        )
        scene.hook("UserPromptSubmit", prompt="Go.")
        handle = scale.handle_of(scene, "Piece 0.0 holds.")
        scene.shell(f": frame-loop carries {handle}", call="carries-one")
        scene.write("piece.py", "value = 1\n")
        scene.shell(f": frame-loop done {handle}", call="done-one")
        scene.hook("Stop", stop_hook_active=False)

        calls = scene.calls()
        writers = [call for call in calls if call["program"] == "claude"]
        readers = [call["frame"] for call in calls if call["program"] == "gadfly" and call.get("frame") is not None]
        self.assertEqual(len(writers), 1)
        self.assertEqual(len(readers), 2)
        self.assertIn("piece.py", writers[0]["stdin"])
        self.assertNotIn("Piece 99.99 holds.", writers[0]["stdin"])
        self.assertNotIn("Task 99.99 is done.", writers[0]["stdin"])
        questions = [frame["inputs"][0]["text"] for frame in readers]
        self.assertTrue(any("Piece 0.0 holds." in text for text in questions), questions)
        self.assertTrue(any("Task 0.0 is done." in text for text in questions), questions)
        self.assertFalse(any("Piece 99.99 holds." in text or "Task 99.99 is done." in text for text in questions))
        self.assertEqual(len(claims.load(scene.project).frames[""]["claims"]), 200)


if __name__ == "__main__":
    unittest.main()
