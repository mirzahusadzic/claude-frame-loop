"""A proposal that waits in the picker while another moves the rows it names is never one that no OK can approve: a
close is built again about the rows still there to close, and one with none left is told as gone, so the picker lets
it go and the next opens."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import unittest
from unittest import mock

from scene import SEEN, Scene, declared, entry, lay, on_item

from frameloop import __main__ as command
from frameloop import claims, machine, words

KEPT, FOUND, TOLD = "Notes keep their order.", "Notes can be found.", "Notes can be told apart."
STEPS = {KEPT: "The list keeps order", FOUND: "The search finds notes", TOLD: "Each note has a mark"}


def items(*tasks, first=1):
    found = []
    for n, task in enumerate(tasks, first):
        found += [declared(f"T{n}", task), entry(f"W{n}", f"{STEPS[task]} at once.", SEEN, [on_item(f"T{n}")])]
    return found


def approved(test) -> Scene:
    """A scene whose plan holds three tasks, a step under each, all approved."""
    scene = Scene(test)
    order = [(STEPS[task], [f"W{n}"]) for n, task in enumerate((KEPT, FOUND, TOLD), 1)]
    press(test, scene, scene.propose(lay(items(KEPT, FOUND, TOLD), order))["id"])
    return scene


def shown(scene, name) -> dict:
    code, answer = scene.by_hand("show", name)
    assert code == 0, answer
    return answer


def pressed(scene, name, seen):
    """OK on a proposal as it was `seen`, every row said yes to."""
    ticked = ",".join(str(n) for n in range(len(seen["proposal"]["items"])))
    return scene.by_hand("approve", name, "--ticked", ticked, "--shown", seen["shown"])


def press(test, scene, name) -> None:
    code, answer = pressed(scene, name, shown(scene, name))
    test.assertEqual(code, 0, answer)


def close(scene, *about, title="Close them") -> str:
    kept = scene.propose(lay([], [], title=title, reason={"words": "Done as they are.", "about": list(about)}))
    assert kept["id"] is not None, kept
    return kept["id"]


def merged(scene) -> str:
    """The plan laid out again with the work of two tasks under the third, whose steps so leave it."""
    draft = lay(
        [declared("T1", KEPT), entry("W9", "One list keeps, finds and marks them.", SEEN, [on_item("T1")])],
        [("One list does it all", ["W9"])],
        reason={"words": "One step does it.", "about": KEPT},
    )
    kept = scene.propose(draft)
    assert kept["id"] is not None, kept
    return kept["id"]


def states(scene) -> dict:
    return {each["words"]: each["state"] for each in scene.framed()["claims"]}


class CloseQueuedTests(unittest.TestCase):
    def test_a_close_whose_rows_partly_left_is_shown_about_those_still_there(self):
        scene = approved(self)
        first, second = merged(scene), close(scene, STEPS[KEPT], FOUND)
        press(self, scene, first)  # the step the close names is no longer in the plan
        self.assertNotIn(STEPS[KEPT], states(scene))
        now = shown(scene, second)
        self.assertNotEqual(now["proposal"]["id"], second)  # built again, under an id of its own
        self.assertEqual(now["proposal"]["reason"]["about"], [FOUND])
        self.assertEqual((now["proposal"]["title"], now["proposal"]["kind"]), ("Close them", "close"))
        code, answer = pressed(scene, now["proposal"]["id"], now)
        self.assertEqual(code, 0, answer)
        self.assertEqual(states(scene)[FOUND], "rest")

    def test_one_with_none_left_says_why_and_is_kept_no_more(self):
        scene = approved(self)
        first, second = merged(scene), close(scene, STEPS[KEPT])
        press(self, scene, first)
        kept = sorted(machine.names(scene.where / machine.PROPOSALS))
        code, answer = scene.by_hand("show", second)
        self.assertEqual((code, answer["proposal"], answer["gone"]), (1, None, words.APPROVE_WHY["amended"]))
        self.assertEqual(answer["said"], words.AMEND_STALE)
        self.assertEqual(sorted(machine.names(scene.where / machine.PROPOSALS)), kept)  # nothing kept for it

    def test_one_whose_rows_moved_after_it_was_shown_writes_nothing_and_is_shown_again(self):
        scene = approved(self)
        second = close(scene, STEPS[KEPT], FOUND)
        seen = shown(scene, second)
        press(self, scene, merged(scene))  # from another window, while this one is on screen
        held = scene.framed()
        code, answer = pressed(scene, second, seen)
        self.assertEqual((code, answer["faults"]), (1, []))
        self.assertEqual(scene.framed(), held)
        now = shown(scene, answer["id"])
        self.assertEqual(now["proposal"]["reason"]["about"], [FOUND])

    def test_and_one_with_none_left_then_is_told_as_gone(self):
        scene = approved(self)
        second = close(scene, STEPS[KEPT])
        seen = shown(scene, second)
        press(self, scene, merged(scene))
        held = scene.framed()
        code, answer = pressed(scene, second, seen)
        self.assertEqual((code, answer["gone"]), (1, words.APPROVE_WHY["amended"]))
        self.assertEqual((answer["said"], answer["written"]), (words.AMEND_STALE, []))
        self.assertEqual(scene.framed(), held)

    def test_and_one_whose_rows_left_or_passed_says_that_they_passed(self):
        scene = approved(self)
        second = close(scene, STEPS[KEPT], FOUND)
        press(self, scene, merged(scene))
        held = json.loads((scene.where / machine.PROPOSALS / f"{second}.json").read_text("utf-8"))
        with mock.patch.object(command, "_passed", return_value=True):
            self.assertEqual(command._close_now(scene.project, held), ("", f"«{FOUND}» · passed"))

    def test_one_that_could_not_be_written_now_stays_as_it_was(self):
        scene = approved(self)
        second = close(scene, STEPS[KEPT], FOUND)
        press(self, scene, merged(scene))
        held = json.loads((scene.where / machine.PROPOSALS / f"{second}.json").read_text("utf-8"))
        with mock.patch.object(command.proposal, "left_out", return_value=["a fault of the frame"]):
            self.assertEqual(command._close_now(scene.project, held), (second, ""))

    def test_a_row_closed_meanwhile_is_left_out_of_it(self):
        scene = approved(self)
        first, second = close(scene, FOUND, title="One"), close(scene, FOUND, TOLD, title="Two")
        press(self, scene, first)
        self.assertEqual(shown(scene, second)["proposal"]["reason"]["about"], [TOLD])

    def test_a_close_nothing_moved_is_shown_as_it_was_kept(self):
        scene = approved(self)
        second = close(scene, FOUND, TOLD)
        kept = (scene.where / machine.PROPOSALS / f"{second}.json").read_text("utf-8")
        self.assertEqual(shown(scene, second)["proposal"], json.loads(kept))
        self.assertEqual(len(machine.names(scene.where / machine.PROPOSALS)), 2)

    def test_a_frame_left_out_takes_no_close_away(self):
        scene = approved(self)
        second = close(scene, FOUND)
        path = scene.project / claims.file_of("")
        path.write_text("{ not json", "utf-8")
        self.assertEqual(shown(scene, second)["proposal"]["id"], second)  # its rows are not known to have left


if __name__ == "__main__":
    unittest.main()
