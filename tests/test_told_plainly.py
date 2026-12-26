"""What a turn tells of itself and of the tool's own files: once, in words a person can act on."""

import unittest
from unittest import mock

import pinned_home  # noqa: F401  first, so no test reaches the real home
from scene import Scene, shop

from frameloop import host, machine, words


class FileTests(unittest.TestCase):
    def test_a_file_that_cannot_be_written_is_named_by_itself(self):
        scene = shop(Scene(self))
        path = scene.where / machine.WATCH
        for refuses in ("write_new", "replace"):
            error = PermissionError(13, "Permission denied", "watch.json.1.2.3.new")
            with self.subTest(refuses), mock.patch.object(host, refuses, side_effect=error):
                with self.assertRaises(PermissionError) as raised:
                    machine.write_whole(path, "{}\n")
                self.assertIn(str(path), words.broke(raised.exception))
                self.assertNotIn(".new", words.broke(raised.exception))


class DriftTests(unittest.TestCase):
    def test_each_row_another_hand_changed_says_in_a_word_what_became_of_it(self):
        told = words.unlike(".frame/frame.json", [("went", "A."), ("came", "B."), ("changed", "C.")]).split("\n")[1:]
        self.assertEqual(told, ["  gone · A.", "  new · B.", "  changed · C."])


if __name__ == "__main__":
    unittest.main()
