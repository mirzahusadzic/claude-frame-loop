"""A count of one is worded as one, in each sentence that counts hidden files or the lines a start leaves out."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest
from unittest import mock

import reviewed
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

    def test_a_step_of_documents_alone_is_counted_and_said_to_be_one(self):
        """A session of a plan of two steps read «1 step, 1 passed» and could not tell which was left out."""
        scene = reviewed.planned(self)
        reviewed.work(scene, reviewed.KEEPS, "KEEP = 1\n")
        scene.declare("", reviewed.FINDS)
        scene.write("README.md", "A list of notes, and how to search it.\n")
        scene.done(reviewed.FINDS)
        reviewed.ends(scene)
        self.assertIn("2 steps, 1 passed, 1 of documents alone", reviewed.session_told(scene))


if __name__ == "__main__":
    unittest.main()
