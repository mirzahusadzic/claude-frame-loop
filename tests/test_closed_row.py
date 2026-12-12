"""A row of a step the readers split on, closed by the person as it stands: one press, no reading of it again, and
the task above it read once the rest of the step has passed. The frame file stays as it was."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

from scene import Scene, declared, entry, lay, on_item
from test_elsewhere import approve_all
from test_judged import SAID, TASK, P, R, S, done_turn, plan_of, tasked

from frameloop import claims, hooks, machine, proposal, words

REASON = {"words": "The lines it was read against already say it; the readers split on it alone.", "about": [S]}


def wavering(test):
    """The task and its step P, done once, the readers splitting on S alone: R and the task read as resting."""
    scene, handle = tasked(test)
    split = claims.claim_id("", S, plan_of(scene, P))
    scene.fakes(claude={"result": SAID}, gadfly={"readers": {"reading-": "rests", f"reading-{split[:16]}": "waver"}})
    done_turn(scene, handle)
    return scene, handle


def closed(scene, reason=REASON):
    """The close of S as it stands, proposed by a reason alone and approved with one press: what show gave."""
    kept = scene.propose(lay([], [], title="Close the row", reason=reason, asked=TASK))
    assert kept["id"] is not None, kept
    code, shown = scene.by_hand("show", kept["id"])
    assert code == 0, shown
    ticked = ",".join(str(n) for n in range(len(shown["proposal"]["items"])))
    code, answer = scene.approving(kept["id"], "--ticked", ticked)
    assert code == 0, answer
    return shown


def standing(scene, said):
    seen = hooks.see(scene.project)
    row = next(each for each in seen.tree.frames[""]["claims"] if each["words"] == said)
    return seen.shown[("", claims.row_id("", row))].tension


class CloseTests(unittest.TestCase):
    def test_a_reason_naming_a_row_of_a_step_offers_that_row_to_close_as_it_stands(self):
        scene, _ = wavering(self)
        self.assertNotEqual(standing(scene, P), "fulfilled")  # the split keeps the step from passing
        kept = scene.propose(lay([], [], title="Close the row", reason=REASON, asked=TASK))
        self.assertIsNotNone(kept["id"], kept)
        _, shown = scene.by_hand("show", kept["id"])
        held = shown["proposal"]
        self.assertEqual(held["kind"], proposal.CLOSE)
        asked = [(item["words"], item["narrows"]["words"], item.get("ask")) for item in held["items"] if "ask" in item]
        self.assertEqual(asked, [(S, P, words.CLOSE_ASK)])

    def test_a_closed_row_is_no_longer_read_and_the_step_stands_by_its_other_rows(self):
        scene, handle = wavering(self)
        closed(scene)
        self.assertEqual(standing(scene, P), "fulfilled")
        before = len(scene.calls("gadfly"))
        done_turn(scene, handle)  # done again: nothing of the closed row is read
        split = claims.claim_id("", S, plan_of(scene, P))[:16]
        read = [call for call in scene.calls("gadfly")[before:] if split in call["frame"]["name"]]
        self.assertEqual(read, [])

    def test_a_step_with_every_row_closed_stands_by_its_command_and_nothing_is_read(self):
        scene, handle = tasked(self)
        plan = plan_of(scene, P)
        split = {claims.claim_id("", said, plan)[:16] for said in (R, S)}
        scene.fakes(claude={"result": SAID}, gadfly={"readers": {"reading-": "waver"}})
        done_turn(scene, handle)
        closed(scene, {"words": "The readers split on both rows; the lines already say them.", "about": [R, S]})
        before = len(scene.calls("gadfly"))
        done_turn(scene, handle)  # done again: no row of the step is left to read
        read = [call for call in scene.calls("gadfly")[before:] if any(at in call["frame"]["name"] for at in split)]
        self.assertEqual(read, [])
        self.assertEqual(standing(scene, P), "fulfilled")  # its command held


class SettledTests(unittest.TestCase):
    def test_a_closed_row_counts_as_settled_for_the_task_above_it(self):
        scene, handle = wavering(self)
        self.assertNotEqual(standing(scene, TASK), "fulfilled")
        closed(scene)
        out = done_turn(scene, handle)
        self.assertNotEqual(out.get("decision"), "block", out)
        self.assertEqual(standing(scene, TASK), "fulfilled")  # read in its own words, and resting


class ToldTests(unittest.TestCase):
    def test_the_approval_counts_a_closed_row_as_a_row_never_as_a_task_or_an_extra(self):
        scene, _ = wavering(self)
        kept = scene.propose(lay([], [], title="Close the row", reason=REASON, asked=TASK))
        _, shown = scene.by_hand("show", kept["id"])
        ticked = ",".join(str(n) for n in range(len(shown["proposal"]["items"])))
        _, answer = scene.approving(kept["id"], "--ticked", ticked)
        head, *lines = answer["said"].splitlines()
        self.assertEqual(head, "I approved the plan: 1 row.")
        self.assertEqual(lines, [words.PLAN_ROW.format(n=1, words=S)])


STEP = "The plan crosses for real."


def all_closed(test, on):
    """A plan whose one piece has no command and one row, which the person closes as it stands, with the check
    switched as given; how the frame is seen after."""
    scene = Scene(test)
    scene.write("README.md", "A list of notes.\n")
    scene.commit()
    walked = "A real session takes the plan on."
    draft = lay(
        [
            declared("UP1", TASK),
            entry("LV", walked, None, [on_item("UP1")], "evidence", layer="evidence", opening=True),
        ],
        [(STEP, ["LV"])],
        asked=TASK,
    )
    approve_all(scene, draft)
    machine.set_switch(scene.where, on)
    scene.hook("UserPromptSubmit", prompt="Switched.")  # the person's switch, taken
    closed(scene, {"words": "The walk ran for real; no account can show it.", "about": [walked]})
    return hooks.see(scene.project)


class AllClosedTests(unittest.TestCase):
    def test_work_with_no_command_whose_every_row_was_closed_is_told_closed_never_not_read(self):
        told = hooks.told(all_closed(self, True), whole=True)
        self.assertIn(f"{words.REST}: {STEP}", told)  # as a risk the person took is told
        self.assertNotIn(f"{words.STATE_NOT_READ}: {STEP}", told)

    def test_with_the_check_off_it_is_told_closed_and_its_plan_counts_as_finished(self):
        seen = all_closed(self, False)  # no snapshot is made, as nothing is read
        told = hooks.told(seen, whole=True)
        self.assertIn(f"{words.REST}: {STEP}", told)
        self.assertNotIn(f"{words.STATE_NOT_READ}: {STEP}", told)
        self.assertTrue(hooks._done_off(seen))  # finished, to retire with the check off


class FileTests(unittest.TestCase):
    def test_closing_a_row_leaves_the_frame_file_as_it_was(self):
        scene, _ = wavering(self)
        path = scene.project / claims.file_of("")
        before = path.read_bytes()
        closed(scene)
        self.assertEqual(path.read_bytes(), before)


if __name__ == "__main__":
    unittest.main()
