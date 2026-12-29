"""Records met that are not as this release would leave them: a changed check a release before kept, one out of its
form, a retired plan's file another hand damaged, and a check whose step is settled or was approved elsewhere. Each is
read for what it is or refused, and none of them loses what the person said."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import time
import unittest

from scene import Scene, declared, entry, lay, on_item
from test_amend import amending, approved, handle_of, holds, kept, pressed, refused, sent
from test_approval_failed import PB, B, shown, with_a_finished_plan
from test_elsewhere import approved_elsewhere
from test_judged import tasked
from test_late_approval import HAD, asked, word_of
from test_pieces import P, R
from test_plans import command_plan, lefted

from frameloop import claims, machine, proposal, words

EXPORTED = "An export holds each note."  # the row of the plan approved elsewhere


def file_of(scene, ref: str):
    return scene.where / machine.PROPOSALS / f"{ref}.json"


def as_before(scene, ref: str, **more) -> None:
    """A kept amend of one check put into the form a release before gave it: the change bare beside its base, and
    nothing of how the check stood, why it changes or what the person is asked. `more` is set over it."""
    held = json.loads(file_of(scene, ref).read_text("utf-8"))
    (change,) = held[proposal.AMEND][proposal.CHANGES]
    bare = {key: change[key] for key in ("target", "replaces", "by", "piece")}
    held[proposal.AMEND] = {**bare, "base": held[proposal.AMEND]["base"], **more}
    file_of(scene, ref).write_text(json.dumps(held), "utf-8")


def command_of(scene, said: str = R) -> str:
    return next((hold["command"] for hold in holds(scene) if hold["words"] == said), "")


class AmendOfAReleaseBeforeTests(unittest.TestCase):
    def test_one_that_waits_is_shown_in_todays_form_with_its_question(self):
        scene, _ = tasked(self)
        ref = amending(scene)[1]["id"]
        asks = kept(scene, ref)[proposal.AMEND]
        as_before(scene, ref)
        code, said = scene.by_hand("show", ref)
        self.assertEqual(code, 0, said)
        now = said["proposal"]
        self.assertNotEqual(now["id"], ref)  # built again, as the person was never asked this way
        self.assertEqual(now[proposal.AMEND], asks)
        (change,) = asks[proposal.CHANGES]
        self.assertEqual((change["ask"], change["reason"]), (words.AMEND_ENDS, "The page now states it."))
        self.assertEqual(approved(scene, now["id"])[0], 0)
        self.assertEqual(command_of(scene), "true")

    def test_an_ok_on_one_as_it_was_shown_before_writes_nothing_and_shows_it_anew(self):
        scene, _ = tasked(self)
        ref = amending(scene)[1]["id"]
        as_before(scene, ref)
        frame = scene.framed()
        code, said = pressed(scene, ref, proposal.shown(file_of(scene, ref).read_bytes()))
        self.assertEqual((code, said.get("faults")), (1, []), said)
        self.assertNotIn(said["id"], (None, ref))
        self.assertEqual(scene.framed(), frame)

    def test_a_command_approved_so_stands_with_nothing_told_of_the_check_before(self):
        scene, _ = tasked(self)
        ref = amending(scene)[1]["id"]
        told = kept(scene, ref)[proposal.AMEND][proposal.CHANGES][0]["before"]
        self.assertEqual(approved(scene, ref)[0], 0)
        self.assertIn(told[0], scene.by_hand("status")[1])  # what this release's own keeps is told
        as_before(scene, ref)
        code, status = scene.by_hand("status")
        self.assertEqual(code, 0, status)
        self.assertIn(R, status)
        self.assertNotIn(told[0], status)
        code, said = amending(scene, command="test -n r")  # and that command can be changed in its turn
        self.assertEqual(code, 0, said)
        (change,) = kept(scene, said["id"])[proposal.AMEND][proposal.CHANGES]
        self.assertEqual((change["now"], len(change["was"])), ("true", 1))

    def test_one_out_of_that_form_is_no_proposal(self):
        for more in ({"piece": "Two\nlines."}, {"base": ""}, {"more": "x"}):
            with self.subTest(more=more):
                scene, _ = tasked(self)
                ref = amending(scene)[1]["id"]
                as_before(scene, ref, **more)
                code, said = scene.by_hand("show", ref)
                self.assertEqual((code, said), (1, {"proposal": None, "said": words.nothing_to_show(ref)}))


class RetiredFileTests(unittest.TestCase):
    def test_an_ok_with_no_answer_is_told_whole_though_the_retired_file_is_damaged_or_gone(self):
        scene = with_a_finished_plan(self)
        ref, digest = shown(scene, command_plan("Export", PB, "B1", B))
        before, until = word_of(scene), time.time() + HAD
        code, answer = scene.by_hand("approve", ref, "--ticked", "0", "--shown", digest, "--until", repr(until))
        self.assertEqual((code, words.retired(1)), (0, answer.get("retired")), answer)
        (name,) = lefted(scene)
        file = scene.project / claims.FRAME / claims.RETIRED / name
        for spoil in (lambda: file.write_text("{", "utf-8"), lambda: file.write_text("[]", "utf-8"), file.unlink):
            spoil()
            code, late = asked(scene, ref, digest, until, given=before)
            self.assertEqual((code, late), (0, {**answer, "written": late.get("written")}))


class SettledCheckTests(unittest.TestCase):
    def test_a_check_of_a_step_closed_whole_is_no_target(self):
        scene, _ = tasked(self)
        handle = handle_of(scene, R)
        ident = scene.propose(lay([], [], title="Close", reason={"words": "Kept as it is.", "about": P}))["id"]
        self.assertEqual(approved(scene, ident)[0], 0)
        self.assertEqual({row["words"]: row["state"] for row in scene.framed()["claims"]}[P], "rest")
        self.no_target(scene, handle)

    def test_a_check_of_a_plan_approved_elsewhere_is_no_target(self):
        scene, _ = tasked(self)
        other = Scene(self)  # where another machine's approval wrote its plan
        task, row = declared("X1", "Notes can be exported."), entry("X2", EXPORTED, rests=[on_item("X1")])
        ident = other.propose(lay([task, row], [("The export writes a file.", ["X2"])], title="Export"))["id"]
        self.assertEqual(approved(other, ident)[0], 0)
        approved_elsewhere(scene, *other.framed()["claims"])
        self.assertEqual(claims.load(scene.project).faults, {})  # the frame is taken with both plans
        self.no_target(scene, handle_of(scene, EXPORTED))
        self.assertEqual(amending(scene)[0], 0)  # and the plan approved here can be changed beside it

    def no_target(self, scene, handle: str) -> None:
        frame = scene.framed()
        code, said = sent(scene, {"target": handle, "reason": "Why.", "command": "true", "ends_review": True})
        self.assertEqual((code, said["faults"]), (1, [refused("target", "amend-target", handle)]))
        self.assertEqual(scene.framed(), frame)


if __name__ == "__main__":
    unittest.main()
