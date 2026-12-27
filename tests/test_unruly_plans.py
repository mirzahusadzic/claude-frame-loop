"""A session that lays a plan out again with ids of its own, leaves a task off, imports another task, sends only a
reason, repeats a title-only call, or answers a prompt it never received. Public calls must keep what was not named
and send back the fields that belong in place."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import unittest
from pathlib import Path

import launch
from scene import ASKED, ROOT, Scene, by_command, declared, entry, lay, on_item, plan

from frameloop import claims, machine, proposal, words

LAUNCHER = ROOT / "hooks" / "hand.sh"
FRAME = Path(".frame") / "frame.json"

TASK = "Notes keep the order they came in."
PIECE = "The list keeps the order notes came in."
CHECK = "The list tests pass."
OTHER_TASK = "Notes can be exported."
OTHER_PIECE = "Notes leave as a file."
OTHER_CHECK = "The export tests pass."


def draft(task_id: str, task: str, check_id: str, check: str, piece: str, reason=None) -> dict:
    """One task, one checked piece under it, and a reason where the plan is laid out again."""
    items = [declared(task_id, task), entry(check_id, check, by_command("Run it.", "true"), rests=[on_item(task_id)])]
    return lay(items, [(piece, [check_id])], reason=reason)


def approved(scene: Scene, held: dict) -> str:
    """A public propose, show and approve of a plan in its form."""
    said = scene.propose(held)
    assert said["id"] is not None, said
    code, shown = scene.by_hand("show", said["id"])
    assert code == 0, shown
    ticks = ",".join(str(n) for n in range(len(shown["proposal"]["items"])))
    code, answer = scene.approving(said["id"], "--ticked", ticks)
    assert code == 0, answer
    return said["id"]


def two_plans(test) -> Scene:
    """Two approved plans in one frame, each a published task and its checked piece."""
    scene = Scene(test)
    scene.write("README.md", "Notes.\n")
    scene.commit()
    approved(scene, draft("A1", TASK, "CA", CHECK, PIECE))
    approved(scene, draft("B1", OTHER_TASK, "CB", OTHER_CHECK, OTHER_PIECE))
    return scene


def frame(scene: Scene) -> dict:
    return json.loads((scene.project / FRAME).read_text("utf-8"))


def row(scene: Scene, said: str) -> dict:
    return next(each for each in frame(scene)["claims"] if each["words"] == said)


def things_of(frame_: dict, plan_: str) -> tuple:
    """Every row, hold and found item of one plan, canonical and apart from another plan's things."""
    parts = tuple(
        sorted(
            json.dumps(each, sort_keys=True)
            for key in ("claims", "holds", "found")
            for each in frame_.get(key, [])
            if claims.plan_of(each) == plan_
        )
    )
    return parts


def launcher(scene: Scene, *argv, given=None):
    """A command line call through the band's own launcher, with its answer read as JSON."""
    done = launch.run(LAUNCHER, *argv, cwd=scene.project, capture_output=True, text=True, input=given)
    return done.returncode, json.loads(done.stdout)


class RelaidTests(unittest.TestCase):
    def test_a_plan_relaid_under_its_own_ids_leaves_another_plans_things_alone(self):
        scene = two_plans(self)
        other_plan = claims.plan_of(row(scene, OTHER_TASK))
        before = things_of(frame(scene), other_plan)
        again = draft("A9", TASK, "CA9", CHECK, PIECE, {"words": "The reader saw another order.", "about": TASK})
        said = scene.propose(again)
        self.assertIsNotNone(said["id"], said)
        self.assertEqual(said["faults"], [])
        code, answer = scene.approving(said["id"], "--ticked", "0,1")
        self.assertEqual(code, 0, answer)
        held = frame(scene)
        self.assertEqual(
            sorted(each["words"] for each in held["claims"] if each["owner"] == "parts"), sorted([TASK, OTHER_TASK])
        )
        self.assertEqual(things_of(held, other_plan), before)
        self.assertEqual(claims.load(scene.project).faults, {})

    def test_with_the_task_left_off_the_piece_stands_under_it_as_approved(self):
        scene = two_plans(self)
        before = (scene.project / FRAME).read_bytes()
        again = lay(
            [entry("CA9", CHECK, by_command("Run it.", "true"))],
            [(PIECE, ["CA9"])],
            reason={"words": "The task needs no new words.", "about": TASK},
        )
        said = scene.propose(again)
        self.assertIsNotNone(said["id"], said)
        _, shown = launcher(scene, "show", said["id"])
        rows = shown["proposal"]["items"]
        keep = words.RECOIL_DISMISS.format(words="The task needs no new words")  # all under it stands as it was
        self.assertEqual([(each["words"], each.get("ask")) for each in rows], [(TASK, keep), (PIECE, None)])
        self.assertEqual((shown["proposal"]["found"], shown["leaves"]), ([], []))
        self.assertEqual((scene.project / FRAME).read_bytes(), before)  # nothing of either plan moved yet

    def test_every_other_task_put_in_is_refused_and_the_frame_is_unchanged(self):
        scene = two_plans(self)
        before = (scene.project / FRAME).read_bytes()
        again = lay(
            [
                declared("A1", TASK),
                entry("CA1", CHECK, by_command("Run it.", "true"), rests=[on_item("A1"), on_item("B9")]),
                declared("B9", OTHER_TASK),
            ],
            [(PIECE, ["CA1"])],
            reason={"words": "The task needs no new words.", "about": TASK},
        )
        said = scene.propose(again)
        self.assertIsNone(said["id"], said)
        self.assertEqual(said["said"], words.NOT_PROPOSED)
        self.assertIn(OTHER_TASK, "\n".join(said["faults"]))
        self.assertEqual((scene.project / FRAME).read_bytes(), before)

    def test_a_reason_with_nothing_else_is_the_close_of_its_task_and_writes_nothing_yet(self):
        scene = two_plans(self)
        before = (scene.project / FRAME).read_bytes()
        again = lay([], [], reason={"words": "The task needs no new words.", "about": TASK})
        said = scene.propose(again)
        self.assertIsNotNone(said["id"], said)
        kept = json.loads(Path(said["path"]).read_text("utf-8"))
        tasks = [item["words"] for item in kept["items"] if item["owner"] == "parts" and item["narrows"] is None]
        self.assertEqual((kept["kind"], tasks), (proposal.CLOSE, [TASK]))  # the other plan's task is no row of it
        self.assertEqual((scene.project / FRAME).read_bytes(), before)  # nothing is written before the person's OK


class TitleTests(unittest.TestCase):
    def test_a_title_alone_keeps_nothing_and_brings_the_guide_each_time(self):
        scene = Scene(self)
        scene.write("README.md", "Notes.\n")
        scene.commit()
        scene.hook("UserPromptSubmit", prompt=ASKED)
        held = scene.outside / "title-only.json"
        held.write_text(json.dumps({"title": "Notes", "asked": ASKED, "laid": None}), "utf-8")
        code, first = launcher(scene, "propose", str(held))
        self.assertEqual((code, first["id"], first["said"]), (0, None, words.LAY_ANSWER))
        self.assertEqual(first["lay"], words.lay_out(ASKED))
        self.assertTrue(first["laid"])
        held.write_text(json.dumps({"title": "Notes", "asked": ASKED, "laid": first["laid"]}), "utf-8")
        code, second = launcher(scene, "propose", str(held))
        self.assertEqual((code, second), (0, first))  # a long session may have lost what the first gave
        self.assertFalse((scene.where / machine.PROPOSALS).exists())

    def test_a_ledger_under_a_request_no_message_holds_is_kept_under_none_and_says_so(self):
        scene = Scene(self)
        scene.write("README.md", "Notes.\n")
        scene.commit()
        held = scene.outside / "ledger.json"
        held.write_text(json.dumps(plan()), "utf-8")
        first = launcher(scene, "propose", str(held))[1]
        self.assertEqual((first["id"], first["said"]), (None, words.LAY_ANSWER))
        held.write_text(json.dumps({**plan(), "laid": [first["laid"]]}), "utf-8")
        code, said = launcher(scene, "propose", str(held))
        self.assertEqual((code, said["faults"]), (0, []), said)
        self.assertEqual(said["said"], f"{words.proposed(said['id'])}\n{words.NO_REQUEST}")
        kept = json.loads((scene.where / machine.PROPOSALS / f"{said['id']}.json").read_text("utf-8"))
        self.assertEqual(kept["ledger"]["asked"], "")


if __name__ == "__main__":
    unittest.main()
