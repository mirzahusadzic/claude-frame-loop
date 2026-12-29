"""A plan that changes while the person's OK on it is being taken: another hand writes its file, takes it away, or
approves another change of the same plan, after the first look at what they were shown and before anything is written.
Nothing is written of what they did not see, and the answer says why, or shows them the plan as it now stands."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import io
import json
import shlex
import unittest
from unittest import mock

from reviewed import KEEPS
from scene import Scene
from test_amend import amending, approved, holds, kept
from test_judged import tasked
from test_pieces import R, S
from test_plans import PA, command_plan
from test_settled_by_you import asks, silent

from frameloop import __main__ as command
from frameloop import claims, hooks, machine, words


def pressed(scene, ref: str, digest: str, looked=None, sorting=None, ticked=None, trusted=None) -> tuple[int, dict]:
    """The person's OK, every row ticked where none is named, with another hand at work inside it: `looked` right after
    the first look at the bytes they were shown, and `sorting` the first time it is worked out which plans are
    finished, before the lock is taken."""
    out, real, hands = io.StringIO(), hooks.see_anyway, [sorting] if sorting else []
    ticked = list(range(len(kept(scene, ref)["items"]))) if ticked is None else ticked

    def after_the_look(*_):
        return looked() if looked else None

    def see(project):
        seen = real(project)
        if hands:
            hands.pop()()
        return seen

    with (
        mock.patch.object(command, "_project", return_value=(scene.project, None)),
        mock.patch.object(command, "_out", side_effect=after_the_look),
        mock.patch.object(hooks, "see_anyway", side_effect=see),
        mock.patch.object(command.sys, "stdout", out),
    ):
        code = command.approve(ref, ticked, digest, trusted)
    return code, json.loads(out.getvalue())


def shown(scene, ref: str) -> dict:
    code, said = scene.by_hand("show", ref)
    assert code == 0, said
    return said


class ChangedAfterShownTests(unittest.TestCase):
    def file(self, scene, ref: str):
        return scene.where / machine.PROPOSALS / f"{ref}.json"

    def rewrite(self, scene, ref: str) -> None:
        """Another hand's write of the same plan: other bytes, still in its form."""
        file = self.file(scene, ref)
        file.write_text(file.read_text("utf-8") + "\n", "utf-8")
        self.assertIsNotNone(kept(scene, ref))

    def test_answers_on_a_question_rewritten_meanwhile_are_not_kept(self):
        scene = silent(self)[0]
        ref = scene.by_hand("line", scene.session)[1]["asks"]
        before, asked = scene.framed(), asks(scene)
        self.assertEqual([said for said, *_ in asked], [KEEPS])
        for ticked in ([0], []):  # a yes, then a no
            with self.subTest(ticked=ticked):
                digest = shown(scene, ref)["shown"]
                code, said = pressed(scene, ref, digest, lambda: self.rewrite(scene, ref), ticked=ticked)
                self.assertEqual((code, said["said"], said["written"]), (1, words.changed_since_shown(ref), []))
                self.assertEqual((scene.framed(), machine.left_open(scene.where)), (before, {}))
                self.assertEqual(asks(scene), asked)  # still theirs to answer

    def test_a_yes_to_filters_on_a_plan_rewritten_meanwhile_trusts_none(self):
        scene = Scene(self)
        scene.git("config", "filter.trace.clean", f"tee {shlex.quote(str(scene.outside / 'ran'))}")
        scene.hook("UserPromptSubmit", prompt="Keep my notes in order.")
        ref = scene.propose(command_plan("Count", PA, "A1", "The command passes."), current=True)["id"]
        for trusted in (True, False):  # a yes to the filters, then a no
            with self.subTest(trusted=trusted):
                was = shown(scene, ref)
                self.assertEqual(len(was["filters"]), 1)
                yes = was["filters"] if trusted else []
                code, said = pressed(scene, ref, was["shown"], lambda: self.rewrite(scene, ref), trusted=yes)
                self.assertEqual((code, said["said"], said["written"]), (1, words.changed_since_shown(ref), []))
                self.assertFalse(machine.filters_answered(scene.where))  # neither answer is theirs for this plan
                self.assertEqual(claims.load(scene.project).frames, {})  # no plan was written

    def test_an_ok_on_a_plan_taken_away_meanwhile_says_it_is_gone(self):
        scene = Scene(self)
        ref = scene.propose(command_plan("Count", PA, "A1", "The command passes."), current=True)["id"]
        code, said = pressed(scene, ref, shown(scene, ref)["shown"], self.file(scene, ref).unlink)
        self.assertEqual((code, said["said"], said["written"]), (1, words.no_proposal(ref), []))
        self.assertEqual(claims.load(scene.project).frames, {})  # no plan was written

    def test_a_changed_check_whose_plan_moved_while_it_was_approved_is_shown_again(self):
        scene, _ = tasked(self)
        first, second = amending(scene)[1]["id"], amending(scene, said=S, command="test -n s")[1]["id"]
        other = []
        code, said = pressed(
            scene, first, shown(scene, first)["shown"], sorting=lambda: other.append(approved(scene, second))
        )
        self.assertEqual(other[0][0], 0, other)  # the other window's OK went through while this one was worked out
        self.assertEqual((code, said.get("faults")), (1, []), said)
        self.assertNotIn(said["id"], (first, second))  # built again on the plan as it stands, for a new OK
        self.assertNotIn(R, [hold["words"] for hold in holds(scene)])
        self.assertEqual(approved(scene, said["id"])[0], 0)
        ours = {hold["words"]: hold["command"] for hold in holds(scene) if hold["words"] in (R, S)}
        self.assertEqual(ours, {R: "true", S: "test -n s"})


if __name__ == "__main__":
    unittest.main()
