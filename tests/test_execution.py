"""The tool's boundary with what git itself runs: a configured clean filter waits for the person's trust, then runs
while a hook snapshots the work; the snapshot with the reading off needs no model."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import shlex
import unittest
from pathlib import Path
from unittest import mock

from scene import Scene, shop

from frameloop import hooks, machine, watch, words, work

FILTER = "execution-test"  # the clean filter this test configures in its own disposable repository
TRACE = "limits/count.trace"  # a new file the filter's pattern meets, in a place the person's claims own
WORDS = "counted per client\n"


def clean(scene: Scene, marker: Path) -> None:
    """A clean filter that copies each file it cleans to the marker beside the repository, passing it through, so
    the marker proves the filter ran and holds what it was given."""
    scene.git("config", f"filter.{FILTER}.clean", f"tee {shlex.quote(str(marker))}")
    scene.write(".gitattributes", f"*.trace filter={FILTER}\n")
    scene.commit("A filter for trace files")


class CleanFilterTests(unittest.TestCase):
    def test_a_hook_tells_the_person_before_a_configured_filter_runs(self):
        scene = shop(Scene(self), on=False)
        marker = scene.outside / "clean-ran-hook.txt"
        clean(scene, marker)
        marker.unlink(missing_ok=True)
        told = scene.hook("UserPromptSubmit", prompt="Made up.").get("systemMessage", "")
        self.assertEqual(told, words.FILTERS_ASKED)
        self.assertFalse(marker.exists())

    def test_while_stopped_for_filters_the_bands_line_says_why(self):
        scene = shop(Scene(self))  # the check on, and no line written before
        marker = scene.outside / "clean-ran-band.txt"
        clean(scene, marker)
        scene.hook("SessionStart")
        code, said = scene.by_hand("line", scene.session)
        self.assertEqual((code, said["alert"]), (0, words.FILTERS_ASKED))  # drawn on the band and by /frame-loop
        self.assertFalse(marker.exists())

    def test_a_configured_clean_filter_waits_for_the_persons_trust(self):
        scene = shop(Scene(self), on=False)
        marker = scene.outside / "clean-ran.txt"
        clean(scene, marker)
        marker.unlink(missing_ok=True)
        with self.assertRaises(work.Filters):
            work.snapshot(scene.project, scene.where)
        self.assertFalse(marker.exists())
        self.assertFalse(machine.filters_on(scene.where))

    def test_where_the_record_cannot_be_read_either_the_person_is_told_of_the_filter_all_the_same(self):
        scene = shop(Scene(self), on=False)
        clean(scene, scene.outside / "clean-ran-unread.txt")
        with mock.patch.object(hooks, "_done_told", side_effect=OSError("cannot be read")):
            told = scene.hook("Stop", stop_hook_active=False)
        self.assertEqual(told, {"systemMessage": words.FILTERS_ASKED})

    def test_a_filters_file_another_hand_wrote_lets_no_filter_run(self):
        scene = shop(Scene(self), on=False)
        marker = scene.outside / "clean-ran-foreign.txt"
        clean(scene, marker)
        marker.unlink(missing_ok=True)
        scene.hook("SessionStart")  # the watch has looked: the trust is off, as the person left it
        (scene.where / machine.FILTERS).write_text("on\n", "utf-8")  # another hand, never the person's own
        told = scene.hook("UserPromptSubmit", prompt="Made up.").get("systemMessage", "")
        scene.write(TRACE, WORDS)
        scene.hook("Stop", stop_hook_active=False)
        self.assertFalse(marker.exists())  # git ran no filter on a trust the person never gave
        self.assertFalse(machine.filters_on(scene.where))
        self.assertIn(words.FILTERS_ASKED, told)

    def test_a_filters_file_with_no_watch_lets_no_filter_run(self):
        scene = Scene(self)
        marker = scene.outside / "clean-ran-without-watch.txt"
        clean(scene, marker)
        marker.unlink(missing_ok=True)
        machine.folders(scene.where)
        (scene.where / machine.FILTERS).write_text("on\n", "utf-8")
        with self.assertRaises(work.Filters):
            work.snapshot(scene.project, scene.where)
        self.assertFalse(marker.exists())
        self.assertFalse(machine.filters_on(scene.where))

    def test_the_persons_own_trust_in_filters_outlives_the_bands_look(self):
        scene = shop(Scene(self), on=False)
        code, answer = scene.by_hand("filters", "on")
        self.assertEqual(code, 0, answer)
        word = machine.copies(scene.where)
        self.assertEqual(watch.witness(scene.where, word), [])  # the band's word holds no filters, and puts none back
        self.assertTrue(machine.filters_on(scene.where))
        scene.hook("UserPromptSubmit", prompt="Made up.")
        self.assertTrue(machine.filters_on(scene.where))
        code, answer = scene.by_hand("filters", "off")
        self.assertEqual(code, 0, answer)
        self.assertFalse(machine.filters_on(scene.where))

    def test_a_git_config_query_that_fails_refuses_the_snapshot(self):
        scene = shop(Scene(self), on=False)
        with mock.patch.object(work, "_spawn", return_value=(2, b"")):
            with self.assertRaises(work.GitFailed):
                work.snapshot(scene.project, scene.where)

    def test_a_configured_clean_filter_runs_in_a_snapshot_while_the_reading_is_off(self):
        scene = shop(Scene(self), on=False)
        self.assertFalse(machine.reading_on(scene.where))
        scene.fakes()
        marker = scene.outside / "clean-ran.txt"
        clean(scene, marker)
        marker.unlink(missing_ok=True)
        self.assertFalse(marker.exists())  # nothing ran the filter yet
        code, answer = scene.by_hand("filters", "on")
        self.assertEqual(code, 0, answer)
        self.assertTrue(machine.filters_on(scene.where))
        scene.turn(lambda: scene.write(TRACE, WORDS))  # the prompt's and the turn's end's snapshots
        self.assertTrue(marker.is_file())  # the filter ran while the hooks snapshot the work
        self.assertEqual(marker.read_text("utf-8"), WORDS)  # and it saw the changed file whole
        self.assertEqual(scene.calls(), [])  # with the reading off, no model was asked


if __name__ == "__main__":
    unittest.main()
