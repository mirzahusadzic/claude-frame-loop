"""How many writer calls a turn makes for one line, two thousand lines in one file, and three hundred files."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

import scale


def one_line(scene):
    scene.write("one.py", "value = 1\n")


def two_thousand_lines(scene):
    scene.write("many.py", "".join(f"value_{line} = {line}\n" for line in range(2_000)))


def three_hundred_files(scene):
    for number in range(300):
        scene.write(f"pkg/file_{number:03}.py", f"value_{number} = {number}\n")


class WriterCallTests(unittest.TestCase):
    def turn(self, change):
        scene = scale.make_scene(self, 1, tasks=1, pieces=True, on=True)
        scene.fakes(
            claude={"result": "1. The piece holds."},
            gadfly={"readers": {"reading-": "rests"}},
        )
        scene.hook("UserPromptSubmit", prompt="Go.")
        handle = scale.handle_of(scene, "Piece 0.0 holds.")
        scene.shell(f": frame-loop carries {handle}", call="carries-change")
        change(scene)
        scene.shell(f": frame-loop done {handle}", call="done-change")
        scene.hook("Stop", stop_hook_active=False)
        return len(scene.calls("claude"))

    def test_writer_calls_follow_the_change_sections_not_the_lines_as_a_whole(self):
        found = {
            "1 line": (self.turn(one_line), 1),
            "2,000 lines in one file": (self.turn(two_thousand_lines), 1),
            "300 files": (self.turn(three_hundred_files), 300),
        }
        print("writer calls:", ", ".join(f"{name}={calls}" for name, (calls, _) in found.items()))
        for name, (calls, wanted) in found.items():
            with self.subTest(name=name):
                self.assertEqual(calls, wanted)


if __name__ == "__main__":
    unittest.main()
