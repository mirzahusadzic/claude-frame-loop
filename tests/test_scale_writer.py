"""How many writer calls a turn makes for one line, two thousand lines in one file, and more files than are asked at
once whose change passes SECTION_CHARS as a whole."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

import scale

from frameloop import account

FILES = 3 * account.WRITERS  # more files than the writer asks at once


def one_line(scene):
    scene.write("one.py", "value = 1\n")


def two_thousand_lines(scene):
    scene.write("many.py", "".join(f"value_{line} = {line}\n" for line in range(2_000)))


def many_files(scene):
    """FILES files, each short of SECTION_CHARS, the change as a whole twice past it: so a call a file."""
    for number in range(FILES):
        text, line = "", 0
        while len(text) <= 2 * account.SECTION_CHARS // FILES:
            text, line = text + f"value_{number}_{line} = {line}\n", line + 1
        scene.write(f"pkg/file_{number:03}.py", text)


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
            f"{FILES} files": (self.turn(many_files), FILES),
        }
        print("writer calls:", ", ".join(f"{name}={calls}" for name, (calls, _) in found.items()))
        for name, (calls, wanted) in found.items():
            with self.subTest(name=name):
                self.assertEqual(calls, wanted)


if __name__ == "__main__":
    unittest.main()
