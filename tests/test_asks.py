"""An ask of the person's that a step carries: a task above its piece in their own words, as an ask laid out above the
steps is, so the picker and the block never call its piece an extra; and settled by its own check, never read again
in its words. The ledgers of tests/ledgers are six a session laid out for a made-up clock, each ask carried by a
step."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import shlex
import unittest
from pathlib import Path

from scene import Scene, by_command, declared, entry, lay, on_item
from test_checked import handle_for
from test_footprint import work_on

from frameloop import claims, hooks, ledger, machine

LEDGERS = sorted((Path(__file__).resolve().parent / "ledgers").glob("asks-carried-*.json"))
SAID = "1. The clock prints the time as whole seconds."


def ask(ident, said, check):
    """An ask the person declared, with a check of its own, as a session lays it out to be carried by a step."""
    return entry(ident, said, check, (), "commitment", "declared", "established", "user_posture")


class BuiltTests(unittest.TestCase):
    def test_each_ask_a_step_carries_is_a_task_above_and_no_piece_rests_on_none(self):
        self.assertEqual(len(LEDGERS), 6)
        for path in LEDGERS:
            with self.subTest(path.name):
                held = json.loads(path.read_text("utf-8"))
                built = ledger.build(held, held["title"], None)
                carried = {ident for step in held["order"] for ident in step["carries"]}
                asks = [item for item in held["items"] if ledger.declared(item) and item["id"] in carried]
                above = {row["ledger"]["id"]: row for row in built["items"] if row["owner"] == "parts"}
                self.assertTrue(asks)
                for item in asks:  # the task in the person's own words, its check still its piece's
                    self.assertEqual(above[item["id"]]["words"], item["words"])
                for row in (row for row in built["items"] if row["owner"] == "work"):
                    rests = {each["id"] for each in row["ledger"]["rests"]}
                    self.assertTrue(rests & set(above), row["words"])  # under a task of theirs: never an extra
                    self.assertNotIn("ask", row)


class SettledTests(unittest.TestCase):
    def test_an_ask_with_a_command_passes_by_it_and_is_never_read_in_its_words(self):
        scene = Scene(self)
        scene.write("README.md", "A clock.\n")
        ok = shlex.quote(str(scene.outside / "pass"))
        (scene.outside / "pass").write_text("yes\n", "utf-8")
        said, step = "The clock prints the time as whole seconds with --epoch.", "The clock learns --epoch."
        kept = scene.propose(lay([ask("UP1", said, by_command("Run its test.", f"test -f {ok}"))], [(step, ["UP1"])]))
        code, answer = scene.approving(kept["id"], "--ticked", "0,1")  # the task above, then its piece
        self.assertEqual(code, 0, answer)
        machine.set_switch(scene.where, True)
        scene.hook("UserPromptSubmit", prompt="On.")
        scene.fakes(claude={"result": SAID}, gadfly={"readers": {"reading-": "gap"}})  # a reading would fail it
        handle = handle_for(scene, step)
        work_on(scene, {"clock.py": "print(0)\n"}, f"carries {handle}", f"done {handle}")
        seen = hooks.see(scene.project)
        task = next(row for row in claims.load(scene.project).frames[""]["claims"] if row["words"] == said)
        self.assertEqual(task["owner"], "parts")
        self.assertEqual(seen.shown[("", claims.row_id("", task))].tension, "fulfilled")  # by its command alone
        self.assertEqual(machine.readings(scene.where, claims.plans(claims.load(scene.project).frames[""])), [])

    def test_a_task_read_before_and_laid_out_again_with_a_command_passes_by_it_and_holds_no_turn(self):
        scene = Scene(self)
        scene.write("README.md", "A clock.\n")
        ok = shlex.quote(str(scene.outside / "pass"))
        (scene.outside / "pass").write_text("yes\n", "utf-8")
        said, step = "--epoch comes with a test.", "The suite holds --epoch."
        runs = entry("IM1", "The suite runs.", by_command("Run it.", f"test -f {ok}"), [on_item("UP2")])
        first = scene.propose(lay([declared("UP2", said), runs], [(step, ["IM1"])]))
        code, answer = scene.approving(first["id"], "--ticked", "0,1")
        self.assertEqual(code, 0, answer)
        machine.set_switch(scene.where, True)
        scene.hook("UserPromptSubmit", prompt="On.")
        scene.fakes(claude={"result": SAID}, gadfly={"readers": {"reading-": "silent"}})  # its words not seen
        handle = handle_for(scene, step)
        work_on(scene, {"test_clock.py": "assert True\n"}, f"carries {handle}", f"done {handle}")
        task = next(row for row in claims.load(scene.project).frames[""]["claims"] if row["words"] == said)
        key = ("", claims.row_id("", task))
        self.assertEqual(hooks.see(scene.project).shown[key].tension, "open")  # read in its words, and not seen

        why = {"words": "No account tells a test.", "about": said}
        again = [ask("UP2", said, by_command("Run its test.", f"test -f {ok}")), runs]
        second = scene.propose(lay(again, [(step, ["UP2", "IM1"])], reason=why), current=True)
        self.assertIsNotNone(second["id"], second)
        code, answer = scene.approving(second["id"], "--ticked", "0,1")
        self.assertEqual(code, 0, answer)
        handle = handle_for(scene, step)
        scene.hook("UserPromptSubmit", prompt="Declare it done again.")
        scene.shell(f": frame-loop carries {handle}", call="carry-again")
        scene.shell(f": frame-loop done {handle}", call="done-again")
        out = scene.hook("Stop", stop_hook_active=False)  # no file changed: the piece declared done again alone

        task = next(row for row in claims.load(scene.project).frames[""]["claims"] if row["words"] == said)
        self.assertTrue(ledger.self_checked(claims.load(scene.project).frames[""], task))
        self.assertEqual(hooks.see(scene.project).shown[("", claims.row_id("", task))].tension, "fulfilled")
        self.assertNotEqual(out.get("decision"), "block", out)  # no turn held for a task its command settled
        self.assertNotIn("failed", json.dumps(out, ensure_ascii=False), out)

    def test_the_picker_prices_no_reading_for_a_task_its_own_command_settles(self):
        scene = Scene(self)
        scene.write("README.md", "A clock.\n")
        ok = shlex.quote(str(scene.outside / "pass"))
        said, step = "The clock prints the time as whole seconds with --epoch.", "The clock learns --epoch."
        kept = scene.propose(lay([ask("UP1", said, by_command("Run its test.", f"test -f {ok}"))], [(step, ["UP1"])]))
        code, shown = scene.by_hand("show", kept["id"])
        self.assertEqual(code, 0, shown)
        self.assertEqual(shown["reads"], {"parts": 0, "tasks": 0, "calls": 0})  # never read in its words: no call


if __name__ == "__main__":
    unittest.main()
