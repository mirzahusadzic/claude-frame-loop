"""The records of one real project: its frame and machine folder at the public main, the work done after it, and the
plans real sessions sent under this branch. The tests load each state where the tool expects it, then use the public
command line and hooks. No review is asked: the stand-in in tests/bin answers, and the calls are read back.

Each `status.txt` and `line.json` is this tree's answer for the state beside it, and a person has not read them all.
"""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import itertools
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import launch

from frameloop import approval, claims, hooks, ledger, machine, watch, words

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
RECORDS = HERE / "records"
PLANS = RECORDS / "plans"
HAND = ROOT / "hooks" / "hand.sh"
SESSION = "11111111-1111-4111-8111-111111111111"


def json_of(path: Path):
    return json.loads(path.read_text("utf-8"))


class Installed:
    """One of the recorded states, under a temporary project and the suite's pinned home."""

    def __init__(self, test, name: str):
        self.test = test
        self.held = tempfile.TemporaryDirectory(prefix=f"record-{name}-")
        test.addCleanup(self.held.cleanup)
        self.outside = Path(self.held.name)
        self.project = self.outside / "clock"
        shutil.copytree(RECORDS / name / "project", self.project)
        subprocess.run(
            ["git", "init", "-q", "-b", "main"],
            cwd=self.project,
            check=True,
            capture_output=True,
            env={**os.environ},
        )
        subprocess.run(["git", "add", "-A"], cwd=self.project, check=True, capture_output=True, env={**os.environ})
        subprocess.run(
            ["git", "commit", "-q", "-m", "Work"],
            cwd=self.project,
            check=True,
            capture_output=True,
            env={**os.environ},
        )
        self.where = machine.folder(self.project)
        self.where.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(RECORDS / name / "machine", self.where)
        if not (self.where / machine.WATCH).exists():  # the person's word, recorded before the first hook looks
            word = approval.read(self.where)
            machine.approve(self.where, sorted(word.ticks), word.sets)
            machine.set_switch(self.where, True)
            held = json_of(self.where / machine.WATCH)
            held.pop(watch.CONTENT)  # as the older release that left these records kept its watch
            machine.write_whole(self.where / machine.WATCH, json.dumps(held) + "\n")
        self.calls = self.outside / "calls.jsonl"
        fakes = mock.patch.dict(os.environ, {"FAKE_LOG": str(self.calls), "FAKE_CLAUDE": ""})
        fakes.start()
        self.test.addCleanup(fakes.stop)

    def hand(self, *argv, given=None):
        return launch.run(
            HAND,
            *argv,
            cwd=self.project,
            capture_output=True,
            text=True,
            encoding="utf-8",
            input=given,
            env={**os.environ},
        )

    def status(self) -> str:
        done = self.hand("status")
        self.test.assertEqual(done.returncode, 0, done.stderr[-400:])
        return done.stdout.rstrip("\n")

    def line(self) -> dict:
        done = self.hand("line", SESSION)
        self.test.assertEqual(done.returncode, 0, done.stderr[-400:])
        return json.loads(done.stdout)

    def prompt(self, said: str) -> str:
        event = {"hook_event_name": "UserPromptSubmit", "cwd": str(self.project), "session_id": SESSION, "prompt": said}
        return hooks.respond(json.dumps(event))

    def turn(self) -> str:
        event = {"hook_event_name": "Stop", "cwd": str(self.project), "session_id": SESSION, "stop_hook_active": False}
        out = json.loads(hooks.respond(json.dumps(event)) or "{}")
        return out.get("reason") if out.get("decision") == "block" else out.get("systemMessage", "")

    def seen(self):
        return hooks.see(self.project)

    def frame(self) -> dict:
        return claims.load(self.project).frames[""]

    def send(self, asked: str) -> None:
        for line in (each for each in asked.split("\n") if each.strip() and not words.left_out_note(each)):
            if ledger.asked_digest(line.strip()) not in hooks.prompts(self.where):
                self.prompt(line)

    def draft(self, number: int) -> dict:
        held = json_of(PLANS / f"{number}.json")
        draft = {key: held["ledger"][key] for key in ("asked", "items", "order")}
        draft["title"] = held["title"]
        draft["reason"] = held["reason"]
        if isinstance(draft["reason"], dict):
            draft["reason"] = {key: value for key, value in draft["reason"].items() if key != "kept"}
        # Its declared commitments in the request's words, as the form now holds them: a session that recorded one in
        # words of its own is sent back today, and each line after the request is the person saying it.
        theirs = [item["words"] for item in draft["items"] if item.get("provenance") == "declared"]
        said = ledger._plain(draft["asked"])
        draft["asked"] = "\n".join([draft["asked"], *(each for each in theirs if ledger._plain(each) not in said)])
        # The digest is of the prompt this tree gives now, not the session's content: the ledger is the session's.
        draft["laid"] = ledger.laid_of(draft["asked"])
        return draft

    def replay(self, number: int) -> tuple[dict, dict]:
        """The plan sent as recorded. One brought back is answered first with the sieve over what was approved, which
        no session met then, and is sent once more with that, as the band does."""
        draft = self.draft(number)
        self.send(draft["asked"])
        said = self.proposed(number, draft)
        if said["id"] is None and "lay" in said:
            said = self.proposed(number, {**draft, "laid": [said["laid"]]})
        return draft, said

    def proposed(self, number: int, draft: dict) -> dict:
        path = self.outside / f"proposal-{number}.json"
        path.write_text(json.dumps(draft, ensure_ascii=False), "utf-8")
        return json.loads(self.hand("propose", str(path)).stdout)

    def show(self, ident: str) -> dict:
        done = self.hand("show", ident)
        self.test.assertEqual(done.returncode, 0, done.stderr[-400:])
        return json.loads(done.stdout)

    def approve(self, ident: str) -> dict:
        shown = self.show(ident)
        count = len(shown["proposal"]["items"])
        ticked = ",".join(str(n) for n in range(count))
        done = self.hand("approve", ident, "--ticked", ticked, "--shown", shown["shown"])
        self.test.assertEqual(done.returncode, 0, done.stderr[-400:])
        return json.loads(done.stdout)


def unlike(status: str) -> list[str]:
    """Each line a status tells of what is not as the person ticked it: the place's, and each row named under it."""
    lines, found = status.splitlines(), []
    for n, line in enumerate(lines):
        if "not as the person ticked it" in line:
            found.append(line)
            found += [each for each in itertools.takewhile(lambda each: each.startswith("  "), lines[n + 1 :])]
    return found


class UpgradeTests(unittest.TestCase):
    """A machine folder and frame the public main made on the host, its own watch with no bytes of the hooks' writes
    recorded, under this release: whichever comes first, a hook's write or the band's look, every tick and the switch
    stand, every command stays ticked, nothing reads as not ticked, no review is asked,
    and nothing is said of the files only the older check kept."""

    def of_main(self) -> Installed:
        project = Installed(self, "made-by-main")
        held = json_of(project.where / watch.WATCH)
        self.assertNotIn(watch.CONTENT, held)  # main's watch, as main kept it

        # a copy cannot keep a file's change time: each file stands as main left it, so the watch says so of the copy
        def now(name: str):  # a frame file is named from the project, every other record from the machine folder
            return machine._digest((project.project if name.startswith(".frame/") else project.where) / name)

        held["files"] = {name: now(name) or state for name, state in held["files"].items()}
        last = str(max(int(n) for n in held["chain"]))
        held["chain"][last]["state"] = watch._state(held)
        machine.write_whole(project.where / watch.WATCH, json.dumps(held, ensure_ascii=False, sort_keys=True) + "\n")
        ticks = approval.read(project.where).ticks
        self.assertTrue(ticks)
        return project, ticks, machine.copies(project.where)  # the band's word, as main's band last kept it

    def stands(self, project, ticks):
        seen = project.seen()
        self.assertTrue(ticks <= seen.ticks and seen.on)  # every tick of the person's, and their switch
        status = project.status()
        self.assertEqual(unlike(status), [])  # nothing reads as not ticked
        ticked = [
            line
            for line in status.splitlines()
            if line.startswith(words.HOLD_COMMAND.split("{words}")[0].format(whose="ticked by the person"))
        ]
        self.assertEqual(len(ticked), 6)  # the six commands main's person ticked, ticked still
        self.assertIsNone(project.line()["alert"])  # no other hand told, by the upgrade alone
        self.assertFalse(project.calls.exists())

    def looks(self, project, word):
        done = project.hand("look", given=json.dumps(word))
        self.assertEqual((done.returncode, json.loads(done.stdout)["restored"]), (0, []))  # nothing to put back

    def test_a_hooks_write_first_keeps_every_tick_of_main(self):
        project, ticks, word = self.of_main()
        left = [project.where / name for name in ("accounts", "runs", "readings.jsonl", "withhold.json")]
        self.assertTrue(all(path.exists() for path in left))  # what the older check kept, which nothing writes now
        told = project.prompt("Go on with the clock.")  # a hook's look, and its own writes
        for path in left:
            self.assertNotIn(path.name, told)  # neither gone nor changed, and nothing to say of it
            self.assertTrue(path.exists())
        self.stands(project, ticks)
        self.looks(project, word)
        project.prompt("And the next thing.")
        self.stands(project, ticks)

    def test_the_bands_look_first_keeps_every_tick_of_main(self):
        project, ticks, word = self.of_main()
        self.looks(project, word)
        self.stands(project, ticks)
        project.prompt("Go on with the clock.")
        self.stands(project, ticks)


class StateTests(unittest.TestCase):
    def test_main_left_status_is_what_this_release_prints_of_mains_state(self):
        project = Installed(self, "main-left")
        status = project.status()
        self.assertEqual(status, (RECORDS / "main-left" / "status.txt").read_text("utf-8").rstrip("\n"))
        self.assertFalse(project.calls.exists())  # no review is asked

    def test_main_left_line_data_is_kept_for_the_band(self):
        project = Installed(self, "main-left")
        line = project.line()
        self.assertEqual(line, json_of(RECORDS / "main-left" / "line.json"))
        self.assertFalse(project.calls.exists())  # no review is asked

    def test_a_comment_at_the_end_of_clock_keeps_the_counts_and_opens_no_piece(self):
        project = Installed(self, "main-left")
        before, before_line = project.seen(), project.line()
        project.prompt("A comment for later.")
        with (project.project / "clock.py").open("a", encoding="utf-8") as file:
            file.write("\n# a note for later\n")
        told = project.turn()
        after = project.seen()
        after_line = project.line()
        self.assertEqual(after_line["tension"], before_line["tension"], told)
        self.assertEqual(after_line["parts"], before_line["parts"], told)
        before_moved = {key for key, each in before.pieces.items() if each.moved}
        after_moved = {key for key, each in after.pieces.items() if each.moved}
        self.assertEqual(after_moved, before_moved, told)
        self.assertFalse(project.calls.exists())

    def test_now_status_and_line_are_kept_for_a_person_to_read(self):
        project = Installed(self, "now")
        status, line = project.status(), project.line()
        self.assertEqual(status, (RECORDS / "now" / "status.txt").read_text("utf-8").rstrip("\n"))
        self.assertEqual(line, json_of(RECORDS / "now" / "line.json"))
        self.assertFalse(project.calls.exists())


class PlanTests(unittest.TestCase):
    def after_23(self) -> Installed:
        project = Installed(self, "main-left")
        _, kept = project.replay(23)
        self.assertIsNotNone(kept["id"], kept)
        project.approve(kept["id"])
        return project

    def after_25(self) -> Installed:
        project = self.after_23()
        _, kept = project.replay(25)
        self.assertIsNotNone(kept["id"], kept)
        project.approve(kept["id"])
        return project

    def with_one_open(self) -> Installed:
        """After 25, the older joined plan's rows closed by the person's own hand, so it is finished: 26 or 27 then
        comes in beside 25 alone, as the limit of two open plans asks."""
        project = self.after_25()
        path = project.project / claims.file_of("")
        frame = json.loads(path.read_text("utf-8"))
        for claim in frame["claims"]:
            if claims.plan_of(claim) == "":
                claim.update(state="rest", whose="person", ground=words.RISK_TAKEN)
        path.write_text(json.dumps(frame, ensure_ascii=False, indent=1) + "\n", "utf-8")
        held = claims.load(project.project).frames[""]
        machine.approve(project.where, claims.ticks("", held), {"": approval.set_of(held)})
        return project

    def kept(self, project: Installed, number: int):
        draft, said = project.replay(number)
        self.assertEqual(said["faults"], [], said)
        self.assertIsNotNone(said["id"], said)
        shown = project.show(said["id"])
        held, before = shown["proposal"], project.frame()
        named = {item["words"] for item in held["items"]}
        named |= {part["words"] for item in held["items"] for part in (item.get("ledger") or {}).get("parts", [])}
        named |= {hold["words"] for hold in held["holds"]}
        self.assertFalse(set(shown["leaves"]) & named, shown["leaves"])
        tasks = [claim for claim in before["claims"] if claim["owner"] == "parts" and claim["narrows"] is None]
        laid = {item["words"] for item in held["items"] if item["owner"] == "parts" and item["narrows"] is None}
        allowed = {
            word
            for task in tasks
            if task["words"] in laid
            for word in [task["words"], *ledger.above_parts(before, task)]
        }
        self.assertTrue(set(shown["leaves"]) <= allowed, shown["leaves"])
        frame_words = {claim["words"] for claim in before["claims"]}
        frame_words |= {
            part["words"] for claim in before["claims"] for part in (claim.get("ledger") or {}).get("parts", [])
        }
        frame_words |= {hold["words"] for hold in before["holds"]}
        frame_words |= {each["words"] for each in before.get(claims.FOUND, [])}
        plan_words = named
        reason = held.get("reason")
        if isinstance(reason, dict) and plan_words <= frame_words:
            task = next(
                (
                    item
                    for item in held["items"]
                    if item["owner"] == "parts" and item["narrows"] is None and item["words"] == reason["about"]
                ),
                None,
            )
            if task is None:
                rows = "\n".join(f"{n}  Extra: {item['words']} Keep it?" for n, item in enumerate(held["items"], 1))
                self.fail(f"the picker asks no closing question for {reason['about']}; it shows:\n{rows}")
            self.assertEqual(task.get("ask"), words.RECOIL_DISMISS.format(words=reason["words"].rstrip(".")))
        if held.get("reason") is None:
            self.assertEqual(shown["leaves"], [])
        project.approve(said["id"])
        after = project.frame()
        after_rows = {claims.row_id("", claim): claim for claim in after["claims"]}
        retired = claims.plans(before) - claims.plans(after)  # a finished plan leaves whole, beside the frame
        for claim in before["claims"]:
            if claim["words"] not in named and claims.plan_of(claim) not in retired:
                self.assertEqual(after_rows.get(claims.row_id("", claim)), claim)
        removed = [
            hold
            for hold in before["holds"]
            if hold["words"] not in named and hold not in after["holds"] and claims.plan_of(hold) not in retired
        ]
        self.assertEqual(removed, [])

    def closed(self, project: Installed, number: int):
        """The close a session meant by plan `number`, sent as the reason alone: its title, reason and request, with
        no items. Each task it names asks the plain closing question, and approving closes it alone."""
        held = project.draft(number)
        draft = {key: held[key] for key in ("title", "reason", "asked", "laid")}
        project.send(draft["asked"])
        path = project.outside / f"close-{number}.json"
        path.write_text(json.dumps(draft, ensure_ascii=False), "utf-8")
        said = json.loads(project.hand("propose", str(path)).stdout)
        self.assertEqual(said["faults"], [], said)
        self.assertIsNotNone(said["id"], said)
        items = project.show(said["id"])["proposal"]["items"]
        tasks = [(item["words"], item.get("ask")) for item in items if item["owner"] == "parts" and not item["narrows"]]
        self.assertEqual(tasks, [(held["reason"]["about"], words.CLOSE_ASK)])
        before = project.frame()
        project.approve(said["id"])
        after = project.frame()
        rows = {claim["words"]: claim for claim in after["claims"]}
        retired = claims.plans(before) - claims.plans(after)  # a finished plan leaves whole, beside the frame
        for claim in before["claims"]:
            if claim["words"] == held["reason"]["about"]:
                self.assertEqual((rows[claim["words"]]["state"], rows[claim["words"]]["whose"]), ("rest", "person"))
            elif claims.plan_of(claim) not in retired:
                self.assertEqual(rows[claim["words"]], claim)  # nothing else moves
        self.assertEqual(after["holds"], [hold for hold in before["holds"] if claims.plan_of(hold) not in retired])

    def test_plan_20_is_left_out_because_its_frame_was_not_kept(self):
        self.skipTest("the frame proposal 20 was sent against is not among the records")

    def test_plan_21_of_chinese_and_emoji_is_kept_without_rewriting_another_row(self):
        self.kept(Installed(self, "main-left"), 21)

    def test_plan_22_after_a_typed_change_is_kept_without_rewriting_another_row(self):
        self.kept(Installed(self, "main-left"), 22)

    def test_plan_23_of_the_day_of_year_is_kept_without_rewriting_another_row(self):
        self.kept(Installed(self, "main-left"), 23)

    def test_plan_24_asks_to_close_its_task_and_leaves_no_other_task_out(self):
        self.kept(self.after_23(), 24)

    def test_plan_25_sent_as_the_reason_alone_closes_the_year_task(self):
        # as recorded, it laid the plan out again without the year piece's interpretation, a reframe by the rule
        self.closed(self.after_23(), 25)

    def test_a_third_open_plan_of_the_records_is_refused_while_two_are_open(self):
        project = self.after_25()  # plans 23 and 25 open
        for number in (26, 27):
            _, said = project.replay(number)
            self.assertEqual((said["id"], said["faults"]), (None, []), said)
            self.assertTrue(said["said"].startswith(f"{words.NOT_PROPOSED} · 2 plans are open, "), said)

    def test_plan_26_of_the_hello_flag_is_kept_without_rewriting_another_row(self):
        self.kept(self.with_one_open(), 26)

    def test_plan_27_after_the_typed_change_is_kept_without_rewriting_another_row(self):
        self.kept(self.with_one_open(), 27)

    def test_plan_28_as_recorded_is_kept_and_sent_as_the_reason_alone_closes_the_month_task(self):
        project = Installed(self, "now")
        _, said = project.replay(28)  # as recorded: the task given a command of its own, a reframe by the rule
        self.assertEqual((said["faults"], said["id"] is not None), ([], True), said)
        self.closed(Installed(self, "now"), 28)


if __name__ == "__main__":
    unittest.main()
