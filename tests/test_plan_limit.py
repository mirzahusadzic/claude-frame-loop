"""At most two plans stay open in a frame: a third is refused when it is proposed and when it is approved, until one
is finished or closed; a finished plan retiring at that approval makes room, and a frame that held more before may
still close or lay out again what it holds, but never grows."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import unittest
from types import SimpleNamespace

from scene import Scene, by_command, claim, declared, entry, frame, lay, on_item
from test_plans import PA, PB, A, B, D, F, approve, closed_task, command_plan, finished_frame

from frameloop import claims, hold, hooks, machine, proposal, words

THIRD = "Notes can be found by a word."
PAUSED_TASK = "The guide keeps its agreed order."
PAUSED_STEP = "A live reader rejects a guide out of order."
PAUSED = {"words": "Paused before it ran, and replaced by another check.", "about": [PAUSED_TASK, PAUSED_STEP]}


def paused_plan():
    """A task over one piece its commands alone show, never declared done: open, as a check paused before it ran."""
    rests = [on_item("T")]
    return lay(
        [
            declared("T", PAUSED_TASK),
            entry("L1", "The live reader keeps the broken order open.", by_command("Run it live.", "true"), rests),
            entry("L2", "The live reader passes the agreed order.", by_command("Run it again.", "true"), rests),
        ],
        [(PAUSED_STEP, ["L1", "L2"])],
        title="Order",
    )


def approved_whole(scene, draft, **more):
    """The draft proposed and approved with every item it shows ticked: what show gave."""
    kept = scene.propose(draft, **more)
    assert kept["id"] is not None, kept
    code, shown = scene.by_hand("show", kept["id"])
    assert code == 0, shown
    ticked = ",".join(str(n) for n in range(len(shown["proposal"]["items"])))
    code, answer = scene.approving(kept["id"], "--ticked", ticked)
    assert code == 0, answer
    return shown, answer


class PlanLimitTests(unittest.TestCase):
    def test_a_third_open_plan_is_refused_at_approval(self):
        scene = Scene(self)
        approve(scene, command_plan("Count", PA, "A1", "The command passes."))
        second = scene.propose(command_plan("Export", PB, "B1", F))
        third = scene.propose(command_plan("Search", THIRD, "C1", D))  # kept while one plan is open
        self.assertIsNotNone(third["id"], third)
        code, said = scene.approving(second["id"], "--ticked", "0")
        self.assertEqual(code, 0, said)
        before = (scene.project / claims.file_of("")).read_bytes()
        code, said = scene.approving(third["id"], "--ticked", "0")
        self.assertEqual(code, 1, said)
        self.assertEqual(said["said"], words.frame_full(2))
        self.assertEqual((scene.project / claims.file_of("")).read_bytes(), before)  # nothing written

    def test_a_third_open_plan_is_offered_with_a_close_of_each_open_one(self):
        scene = Scene(self)
        approve(scene, command_plan("Count", PA, "A1", "The command passes."))
        approve(scene, command_plan("Export", PB, "B1", F))
        third = scene.propose(command_plan("Search", THIRD, "C1", D))
        self.assertIsNotNone(third["id"], third)  # in the picker, a close asked of each open plan
        code, said = scene.approving(third["id"], "--ticked", "0")
        self.assertEqual((code, said["said"]), (1, words.frame_full(2)))  # no close said yes to: no room

    def test_a_finished_plan_retiring_frees_its_place(self):
        scene = Scene(self)
        scene.frame(finished_frame(A))  # plan A, every task closed: finished
        scene.write("README.md")
        scene.commit()
        scene.approve("")
        approve(scene, command_plan("Export", PB, "B1", F))
        third = scene.propose(command_plan("Search", THIRD, "C1", D))
        self.assertIsNotNone(third["id"], third)  # A leaves at the approval, so the third fits
        code, said = scene.approving(third["id"], "--ticked", "0")
        self.assertEqual(code, 0, said)
        self.assertEqual(len(claims.plans(scene.framed())), 2)
        self.assertNotIn("A", claims.plans(scene.framed()))

    def test_a_frame_past_the_limit_closes_but_never_grows(self):
        older = frame(
            "", [claim(said, owner="parts", step=None, plan=plan) for said, plan in ((A, "A"), (B, "B"), (F, "C"))]
        )
        tree = claims.Tree(frames={"": older}, faults={})
        self.assertIsNone(proposal._full(tree, "", older))  # laid out again as it stands: three, as before
        closed = frame("", [claim(A, owner="parts", step=None, plan="A"), claim(B, owner="parts", step=None, plan="B")])
        self.assertIsNone(proposal._full(tree, "", closed))  # one plan closed: fewer, never refused
        grown = frame("", [*older["claims"], claim(D, owner="parts", step=None, plan="D")])
        self.assertEqual(proposal._full(tree, "", grown), 3)  # a new plan beside three: refused
        scene = Scene(self)
        scene.frame(older)
        scene.write("README.md")
        scene.commit()
        scene.approve("")
        fourth = scene.propose(command_plan("Search", THIRD, "C1", D))
        self.assertIsNotNone(fourth["id"], fourth)  # offered, with a close of each of the three
        offered = json.loads((scene.where / machine.PROPOSALS / f"{fourth['id']}.json").read_text("utf-8"))["closes"]
        self.assertEqual([each["plan"] for each in offered], ["A", "B", "C"])


class PausedPieceTests(unittest.TestCase):
    def test_a_plan_held_open_by_a_paused_command_piece_closes_and_makes_room(self):
        scene = Scene(self)
        approved_whole(scene, paused_plan(), current=True)
        approve(scene, command_plan("Export", PB, "B1", F))
        offered = scene.propose(command_plan("Search", THIRD, "C1", D))
        self.assertIsNotNone(offered["id"], offered)  # full, two plans open: offered with a close of each
        shown, answer = approved_whole(
            scene, lay([], [], title="Close the paused plan", reason=PAUSED, asked=PAUSED_TASK)
        )
        asked = [item["words"] for item in shown["proposal"]["items"] if item.get("ask") == words.CLOSE_ASK]
        self.assertEqual(asked, [PAUSED_TASK, PAUSED_STEP])  # the paused piece is asked by its words
        self.assertEqual(sorted(h["command"] for h in shown["proposal"]["holds"]), ["true", "true"])  # shown, not run
        held = {each["words"]: each for each in scene.framed()["claims"]}
        for said in (PAUSED_TASK, PAUSED_STEP):
            self.assertEqual((held[said]["state"], held[said].get("whose")), ("rest", "person"))
        self.assertNotIn(words.PLAN_EXTRA.format(n=2, words=PAUSED_STEP), answer["said"])  # a piece, never an extra
        plan = claims.plan_of(held[PAUSED_STEP])
        self.assertIn(plan, hooks.finished(hooks.see(scene.project)))
        third = scene.propose(command_plan("Search", THIRD, "C1", D))
        self.assertIsNotNone(third["id"], third)  # the closed plan retires at the next approval, so the third fits
        code, said = scene.approving(third["id"], "--ticked", "0")
        self.assertEqual(code, 0, said)
        self.assertNotIn(plan, claims.plans(scene.framed()))

    def test_a_closed_piece_runs_its_commands_no_more_when_declared_done(self):
        command = {"words": "Run it live.", "command": "false", "piece": PAUSED_STEP}
        address = {claims.claim_id("", PAUSED_STEP): "at"}
        for state, runs in (("open", 1), ("rest", 0)):
            row = {**claim(PAUSED_STEP, state=state), "ledger": {"step": 1, "rests": [], "parts": []}}
            tree = claims.Tree(frames={"": frame("", [row], [command])})
            self.assertEqual(len(hold.due(tree, address, set())), runs, state)

    def test_a_closed_piece_whose_command_failed_still_lets_its_plan_finish(self):
        command = {"words": "Run it live.", "command": "false", "piece": PAUSED_STEP, "plan": "A"}
        piece_row = {
            **claim(PAUSED_STEP, state="rest", plan="A", ground=words.RISK_TAKEN, whose="person"),
            "ledger": {"step": 1, "rests": [], "parts": []},
        }
        held = frame("", [closed_task(PAUSED_TASK), piece_row], [command])
        tree = claims.Tree(frames={"": held})
        seen = SimpleNamespace(
            tree=tree,
            sets={},
            lasts={claims.hold_tick("", command): "failed"},
            shown={("", claims.row_id("", each)): SimpleNamespace(tension="rest") for each in held["claims"]},
            on=True,
        )
        self.assertEqual(hooks.finished(seen), {"A"})  # what it last gave counts no more once closed


if __name__ == "__main__":
    unittest.main()
