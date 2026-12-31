"""The history for Crossings: each row a review answers now leaves one row of ids and labels in the machine folder,
the newest 128, in the shape Crossings reads; one another hand wrote is never taken on, and one that cannot be written
leaves every verdict as it was. Each test sets recoil to keep it, as the person would."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import hashlib
import json
import os
import re
import unittest
from pathlib import Path
from unittest import mock

from scene import shown
from test_judged import TASK, P, R, S, done_turn, plan_of, tasked

from frameloop import claims, history, machine, watch

FIXED = Path("/srv/notes")  # a project path no machine holds, so its folder's name is the same everywhere
FIXTURE = Path(__file__).resolve().parent / "recoil-v1" / "notes-b9c5ef133aecc073" / "recoil-v1.json"
KEYS = {"claim", "source", "records", "kind", "predicted", "observed", "baseline", "repeat"}
HEX = {"claim": 64, "source": 32, "records": 64}


def digest(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def added(scene, n: int, outcome: str = "rests") -> dict:
    """The row a review's answer to a made-up row of the work leaves, once the history remembered it."""
    history.remember(scene.where, "a-plan", {f"Row {n}.": outcome}, digest(f"review {n}"))
    return history.row(claims.claim_id("", f"Row {n}.", "a-plan"), outcome, digest(f"review {n}"))


def held(where: Path) -> dict:
    return json.loads((where / history.NAME).read_text("utf-8"))


def turned(test) -> tuple:
    """TASK's piece done and every row answered yes: the scene, and what the person was shown."""
    scene, handle = tasked(test)
    return scene, shown(done_turn(scene, handle))


def untimed(said: str) -> str:
    """A block with the time its check took taken out: two turns read alike may fall either side of a second."""
    return re.sub(r"(?<= · )(?:\d+ m(?: \d+ s)?|\d+ s)(?= · |\n|$)", "…", said)


class HistoryTests(unittest.TestCase):
    def setUp(self):  # the history is kept only where the person set recoil to keep it (`history.keeping`)
        keeping = mock.patch.dict(os.environ, {history.RECOIL_SETTING: "memory"})
        keeping.start()
        self.addCleanup(keeping.stop)

    def test_the_history_lies_in_the_machine_folder_in_the_recoil_v1_shape(self):
        scene, _ = turned(self)
        root = machine.home().joinpath(".frame", "loop", "claude")
        self.assertEqual(scene.where, machine.folder(scene.project))
        self.assertEqual(scene.where.parent, root)
        raw = (scene.where / "recoil-v1.json").read_bytes()
        data = json.loads(raw)
        self.assertEqual(set(data), {"version", "project", "rows"})
        self.assertEqual((data["version"], data["project"]), (1, scene.where.name))
        self.assertTrue(data["rows"])
        for each in data["rows"]:
            self.assertEqual(set(each), KEYS)
            for key, size in HEX.items():
                self.assertRegex(each[key], rf"^[0-9a-f]{{{size}}}$")
            told = {key: each[key] for key in KEYS - set(HEX)}
            asked_once = {"kind": "part", "predicted": "fulfilled", "repeat": None}
            self.assertEqual(told, {**asked_once, "observed": "rests", "baseline": "yes"})
        kept, how = watch._read(scene.where)
        self.assertEqual(how, "ok")
        self.assertEqual(kept[watch.CONTENT]["recoil-v1.json"], hashlib.sha256(raw).hexdigest())

    def test_the_fixture_is_what_the_writer_makes_of_its_rows(self):
        where = machine.folder(FIXED)
        self.assertEqual(where.name, FIXTURE.parent.name)
        self.assertEqual(where.parent, machine.home().joinpath(".frame", "loop", "claude"))
        machine.folders(where)
        rows = json.loads(FIXTURE.read_text("utf-8"))["rows"]  # as every release wrote them
        self.assertEqual({frozenset(each) for each in rows}, {frozenset(history.row("a", "rests", "b"))})
        history.store(where, rows)
        self.assertEqual((where / history.NAME).read_bytes(), FIXTURE.read_bytes())

    def test_the_fixture_keeps_the_switch_the_persons_writer_makes_on(self):
        """Crossings recalls only where the switch beside the history reads on, as `machine.set_switch` writes it."""
        switch = FIXTURE.parent / machine.SWITCH
        self.assertEqual(switch.read_bytes(), machine.SWITCH_TEXT[True].encode("utf-8"))

    def test_each_row_and_each_task_answered_now_adds_one(self):
        scene, _ = turned(self)
        rows = held(scene.where)["rows"]
        asked = [claims.claim_id("", row, plan_of(scene, P)) for row in (R, S, TASK)]
        self.assertEqual([each["claim"] for each in rows], asked)
        first, second, task = [each["records"] for each in rows]
        self.assertEqual((first == second, first == task), (True, False))  # one review answered both rows of the step
        scene.hook("UserPromptSubmit", prompt="Thanks.")
        scene.hook("Stop", stop_hook_active=False)  # nothing asked: nothing added
        self.assertEqual(held(scene.where)["rows"], rows)

    def test_the_history_keeps_the_newest_128_rows(self):
        scene, _ = turned(self)
        rows = [added(scene, n) for n in range(history.ROWS + 2)]
        self.assertEqual(held(scene.where)["rows"], rows[2:])
        again = added(scene, 50, "gap")  # a review answered again takes its own row's place, as the newest
        kept = held(scene.where)["rows"]
        self.assertEqual((len(kept), kept[-1]), (history.ROWS, again))
        self.assertEqual([each["source"] for each in kept].count(again["source"]), 1)

    def test_a_history_another_hand_wrote_is_never_adopted(self):
        scene, _ = turned(self)
        path = scene.where / history.NAME
        foreign = json.dumps({"version": 1, "project": scene.where.name, "rows": []}).encode("utf-8")
        path.write_bytes(foreign)
        added(scene, 8)
        self.assertEqual(path.read_bytes(), foreign)
        scene.hook("UserPromptSubmit", prompt="Go.")
        self.assertEqual(path.read_bytes(), foreign)

    def test_a_history_that_is_a_link_is_never_written(self):
        scene, _ = turned(self)
        path = scene.where / history.NAME
        target = scene.outside / "elsewhere.json"
        target.write_text("{}", "utf-8")
        path.unlink()
        path.symlink_to(target)
        added(scene, 9)
        self.assertEqual(target.read_text("utf-8"), "{}")  # no write through a link
        self.assertTrue(path.is_symlink())

    def test_a_history_that_cannot_be_kept_leaves_the_result_as_it_was(self):
        reference, person = turned(self)
        keep = machine.keep_json

        def broken(path, data):
            if Path(path).name == history.NAME:
                raise OSError("no room")
            keep(path, data)

        with mock.patch.object(machine, "keep_json", broken):
            scene, said = turned(self)
        self.assertFalse((scene.where / history.NAME).exists())
        self.assertEqual(untimed(said), untimed(person))
        for each in (scene, reference):
            self.assertEqual(each.standing("", TASK).tension, "fulfilled")


if __name__ == "__main__":
    unittest.main()
