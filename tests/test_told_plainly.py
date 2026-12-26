"""What a turn tells of itself and of the tool's own files: once, in words a person can act on."""

import unittest
from unittest import mock

import pinned_home  # noqa: F401  first, so no test reaches the real home
from scene import Scene, shop

from frameloop import host, machine, words


class LineTests(unittest.TestCase):
    def test_with_no_plan_a_turns_end_says_nothing_of_where_the_work_changed(self):
        scene = Scene(self)
        scene.hook("UserPromptSubmit", prompt="Change the page.")
        scene.write("web/page.py", "changed\n")
        self.assertEqual(scene.hook("Stop").get("systemMessage", ""), "")

    def test_a_frame_left_out_is_told_with_no_line_about_the_work_beside_it(self):
        scene = shop(Scene(self))
        scene.hook("UserPromptSubmit", prompt="Change the page.")
        scene.write("web/page.py", "changed\n")
        (scene.project / ".frame" / "frame.json").write_text("{", "utf-8")
        told = scene.hook("Stop")["systemMessage"]
        self.assertIn("left out", told)
        self.assertNotIn(words.TURN.split("{")[0], told)
        self.assertNotIn(words.STILL, told)


class LockTests(unittest.TestCase):
    @unittest.skipIf(host.WINDOWS, "a link stands for a lock nobody can open")
    def test_a_lock_nobody_can_open_is_named_and_told_once_an_event(self):
        scene = shop(Scene(self))
        lock = scene.where / machine.LOCK
        lock.unlink(missing_ok=True)
        lock.symlink_to(scene.where / "elsewhere")
        said = "hook call · not watched · watch.lock cannot be opened for writing"
        for told in (scene.hook("UserPromptSubmit", prompt="Next."), scene.hook("Stop")):
            self.assertEqual(told["systemMessage"].count(said), 1, told)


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
