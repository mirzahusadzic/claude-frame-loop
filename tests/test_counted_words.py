"""A count of one is worded as one, in each sentence that counts hidden files or the lines a start leaves out."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest
from unittest import mock

from scene import Scene, shop

from frameloop import hooks, words


class CountedWordsTests(unittest.TestCase):
    def test_hidden_files_changed_in_a_turn_are_counted_as_one_or_several(self):
        for n, said in ((1, "1 hidden file changed"), (2, "2 hidden files changed")):
            with self.subTest(n=n):
                scene = shop(Scene(self), on=False)
                made = [("kept/.gitignore", "*\n"), ("kept/notes.txt", "a note\n")][:n]
                told = scene.person(lambda made=made, scene=scene: [scene.write(*each) for each in made])
                self.assertIn(f"turn · {said} · not read", told)

    def test_the_lines_a_start_leaves_out_are_counted_as_one_or_several(self):
        seen = mock.Mock(on=True, noted=(), sets={}, apart=(), shut=(), tree=mock.Mock(frames={}, faults={}))
        for n, said in ((1, "1 line more"), (2, "2 lines more")):
            with self.subTest(n=n):
                seen.noted = ("first", *["x" * hooks.TOLD_CHARS] * n)
                with mock.patch.object(hooks.recoil, "ready", return_value=False):
                    self.assertIn(f"frame-loop: {said} · {hooks.HAND} status", hooks.told(seen).splitlines())
                self.assertIn(said, words.more_lines(n, str(hooks.HAND)))


if __name__ == "__main__":
    unittest.main()
