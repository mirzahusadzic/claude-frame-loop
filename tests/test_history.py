"""The history for Crossings: each reading made now and kept leaves one row of ids and labels in the machine folder,
the newest 128, in the shape Crossings reads; one another hand wrote is never taken on, and one that cannot be written
leaves every reading as it was. Each test sets recoil to keep it, as the person would."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import hashlib
import json
import os
import re
import unittest
from pathlib import Path
from unittest import mock

from scene import shown
from test_judged import TASK, done_turn, row_id, tasked

from frameloop import history, machine, reading, watch

FIXED = Path("/srv/notes")  # a project path no machine holds, so its folder's name is the same everywhere
FIXTURE = Path(__file__).resolve().parent / "recoil-v1" / "notes-b9c5ef133aecc073" / "recoil-v1.json"
KEYS = {"claim", "source", "records", "kind", "predicted", "observed", "baseline", "repeat"}
HEX = {"claim": 64, "source": 32, "records": 64}


def digest(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def made(n: int, observed: str = "rests", task: bool = False, trials=("baseline yes", "repeat yes")) -> dict:
    """The row a reading of the n-th run makes, as the history writes it."""
    source = f"{n:032x}"
    kept = {"runs": f"runs/{source}/runs", "records": digest(f"records {n}")}
    return history.row(digest(f"claim {n}"), "fulfilled", observed, task, [*trials, "category x", "firm True"], kept)


def held(where: Path) -> dict:
    return json.loads((where / history.NAME).read_text("utf-8"))


def readings(where: Path) -> list:
    """Every reading kept in the machine folder, the joined plan's and each plan's own."""
    files = [where / machine.READINGS, *sorted((where / machine.READINGS_DIR).glob("*.jsonl"))]
    return [json.loads(line) for path in files if path.is_file() for line in path.read_text("utf-8").splitlines()]


def turned(test) -> tuple:
    """TASK's piece done and every reading resting: the scene, and what the person was shown."""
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
            self.assertIn(each["kind"], ("task", "part"))
            self.assertIn(each["predicted"], ("fulfilled", "open"))
            self.assertIn(each["observed"], ("rests", "gap", "silent", "doubt"))
            for key in ("baseline", "repeat"):
                self.assertIn(each[key], ("yes", "no", "unclear", None))
        kept, how = watch._read(scene.where)
        self.assertEqual(how, "ok")
        self.assertEqual(kept[watch.CONTENT]["recoil-v1.json"], hashlib.sha256(raw).hexdigest())

    def test_a_level_no_frame_asks_is_kept_as_null(self):
        self.assertEqual(history.LEVELS, tuple(reading.LABELS))
        odd = made(4, trials=("baseline split", "repeat no"))
        self.assertEqual((odd["baseline"], odd["repeat"]), (None, "no"))

    def test_the_fixture_is_what_the_writer_makes(self):
        where = machine.folder(FIXED)
        self.assertEqual(where.name, FIXTURE.parent.name)
        self.assertEqual(where.parent, machine.home().joinpath(".frame", "loop", "claude"))
        machine.folders(where)
        task = made(2, "gap", task=True, trials=("baseline no", "repeat unclear"))
        rows = [made(1), task, made(3, "doubt", trials=())]  # a part, a task, and one whose trials gave no levels
        history.store(where, rows)
        self.assertEqual((where / history.NAME).read_bytes(), FIXTURE.read_bytes())

    def test_the_fixture_keeps_the_switch_the_persons_writer_makes_on(self):
        """Crossings recalls only where the switch beside the history reads on, as `machine.set_switch` writes it."""
        switch = FIXTURE.parent / machine.SWITCH
        self.assertEqual(switch.read_bytes(), machine.SWITCH_TEXT[True].encode("utf-8"))

    def test_each_check_read_now_adds_one_row(self):
        scene, _ = turned(self)
        kept = readings(scene.where)
        rows = held(scene.where)["rows"]
        self.assertEqual(len(rows), len(kept))
        self.assertEqual(sorted(each["source"] for each in rows), sorted(Path(r["runs"]).parent.name for r in kept))
        self.assertEqual(sorted(each["claim"] for each in rows), sorted(r["claim"] for r in kept))
        task = row_id(scene, TASK)
        self.assertEqual([each["kind"] for each in rows if each["claim"] == task], ["task"])
        self.assertTrue(all(each["kind"] == "part" for each in rows if each["claim"] != task))
        scene.hook("UserPromptSubmit", prompt="Thanks.")
        scene.hook("Stop", stop_hook_active=False)  # nothing read: nothing added
        self.assertEqual(held(scene.where)["rows"], rows)

    def test_the_history_keeps_the_newest_128_rows(self):
        scene, _ = turned(self)
        for n in range(100, 100 + history.ROWS + 2):
            history.remember(scene.where, made(n))
        rows = held(scene.where)["rows"]
        self.assertEqual(rows, [made(n) for n in range(102, 100 + history.ROWS + 2)])
        again = made(150, "gap")  # a run read again takes its own row's place, as the newest
        history.remember(scene.where, again)
        rows = held(scene.where)["rows"]
        self.assertEqual(len(rows), history.ROWS)
        self.assertEqual(rows[-1], again)
        self.assertEqual([each["source"] for each in rows].count(again["source"]), 1)

    def test_a_history_another_hand_wrote_is_never_adopted(self):
        scene, _ = turned(self)
        path = scene.where / history.NAME
        foreign = json.dumps({"version": 1, "project": scene.where.name, "rows": [made(7)]}).encode("utf-8")
        path.write_bytes(foreign)
        history.remember(scene.where, made(8))
        self.assertEqual(path.read_bytes(), foreign)
        scene.hook("UserPromptSubmit", prompt="Go.")
        self.assertEqual(path.read_bytes(), foreign)

    def test_a_history_that_is_a_link_or_has_no_run_folder_is_never_written(self):
        scene, _ = turned(self)
        path = scene.where / history.NAME
        target = scene.outside / "elsewhere.json"
        target.write_text("{}", "utf-8")
        path.unlink()
        path.symlink_to(target)
        history.remember(scene.where, made(9))
        self.assertEqual(target.read_text("utf-8"), "{}")  # no write through a link
        self.assertTrue(path.is_symlink())
        path.unlink()
        astray = {"runs": "runs/x/runs", "records": ""}
        self.assertIsNone(history.row("c" * 64, "fulfilled", "rests", False, [], astray))
        history.remember(scene.where, None)  # a run in no folder of its own adds nothing
        self.assertFalse(path.exists())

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
        self.assertEqual(  # each scene's plan has an id of its own, so its rows' ids differ: their outcomes do not
            sorted(r["outcome"] for r in readings(scene.where)), sorted(r["outcome"] for r in readings(reference.where))
        )
        self.assertTrue(readings(scene.where))


if __name__ == "__main__":
    unittest.main()
