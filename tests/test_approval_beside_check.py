"""An approval beside a check that runs: which plans are finished is worked out before the watch's lock is taken, as
that reads the whole history, so a check that ends meanwhile keeps its record; and what is written goes by the records
as they stand once the lock is held."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest
from unittest import mock

from reviewed import FILES, FINDS, KEEPS, planned
from test_approval_failed import press, shown
from test_plans import PB, B, command_plan

from frameloop import approval, hooks, machine, proposal, watch, words


def beside(scene, ref, digest, before=None, after=None) -> tuple:
    """The person's OK, with something else at work each time the finished plans are worked out: `before` them, and
    `after`. With the answer, how many times they were."""
    real, count = hooks.see_anyway, []

    def see(project):
        count.append(project)
        if before is not None:
            before(len(count))
        seen = real(project)
        if after is not None:
            after(len(count))
        return seen

    code, answer = press(scene, ref, digest, mock.patch.object(hooks, "see_anyway", side_effect=see))
    return code, answer, len(count)


def finish(scene, *said) -> None:
    """A turn of the session that does each step and declares it done, up to its end."""

    def work():
        for each in said:
            scene.declare("", each)
            scene.write(FILES[each], f"def {FILES[each][:-3]}(notes):\n    return notes\n")
            scene.done(each)

    scene.turn(work)


def vouched(scene) -> bool:
    """Whether the newest snapshot of the history is as a hook's own write left it."""
    return watch.own(scene.where, machine.SNAPSHOTS, strict=True)


class BesideACheckTests(unittest.TestCase):
    def setUp(self):
        self.scene = planned(self)
        self.ref, self.digest = shown(self.scene, command_plan("Export", PB, "B1", B))

    def written(self) -> list:
        return [row["words"] for row in self.scene.framed()["claims"] if row["owner"] == "work"]

    def test_the_lock_is_free_while_the_finished_plans_are_worked_out(self):
        free = []

        def take(_):
            try:
                with machine._locked(self.scene.where, 0):
                    free.append(True)
            except machine.Locked:
                free.append(False)

        code, answer, _ = beside(self.scene, self.ref, self.digest, before=take)
        self.assertEqual((code, free), (0, [True]), answer)
        self.assertIn(PB, self.written())

    def test_a_check_that_ends_meanwhile_keeps_its_record_and_the_plan_it_finished_is_retired(self):
        code, answer, times = beside(
            self.scene, self.ref, self.digest, after=lambda n: finish(self.scene, KEEPS, FINDS) if n == 1 else None
        )
        self.assertTrue(vouched(self.scene))
        self.assertEqual((code, times), (0, 2), answer)  # worked out again, as its records moved
        self.assertEqual(self.written(), [PB])
        self.assertEqual(answer["retired"], words.retired(1))

    def test_records_that_never_rest_make_the_ok_wait_with_nothing_written(self):
        before = (self.scene.framed(), approval.read(self.scene.where))

        def move(n):
            path = self.scene.where / machine.LAST
            watch.kept(self.scene.where, (machine.LAST,), lambda: machine.keep_json(path, {"n": n}))

        code, answer, times = beside(self.scene, self.ref, self.digest, after=move)
        self.assertEqual((code, answer["said"], answer["busy"]), (1, words.hand_locked("approve"), True))
        self.assertEqual(times, proposal.AGAIN)
        self.assertEqual((self.scene.framed(), approval.read(self.scene.where)), before)

    def test_a_proposal_not_as_it_was_shown_is_refused_with_nothing_worked_out(self):
        code, answer, times = beside(self.scene, self.ref, "none:none")
        self.assertEqual((code, times), (1, 0))
        self.assertEqual(answer["said"], words.changed_since_shown(self.ref))

    def test_an_ok_for_a_plan_changed_since_is_refused_at_once_while_a_call_is_out_and_never_kept(self):
        def ok():  # by the command line itself, as the band asks
            return self.scene.by_hand("approve", self.ref, "--ticked", "0", "--shown", self.digest)

        call = {"tool_name": "Bash", "tool_use_id": "out", "tool_input": {"command": "make"}}
        self.scene.hook("PreToolUse", **call)
        code, answer = ok()
        self.assertEqual((code, answer.get("busy")), (1, True), answer)  # as it was shown, it waits for the call
        kept = self.scene.where / machine.PROPOSALS / f"{self.ref}.json"
        kept.write_text(kept.read_text("utf-8").replace(B, f"{B} "), "utf-8")
        refused = (1, {"written": [], "approved": 0, "said": words.changed_since_shown(self.ref)})
        self.assertEqual(ok(), refused)
        self.scene.hook("PostToolUse", **call, tool_response={})
        self.assertEqual(ok(), refused)
        self.assertNotIn(PB, self.written())


if __name__ == "__main__":
    unittest.main()
