"""A kept reading counts only with its evidence: the folder in the machine folder where Gadfly kept its records, the
digest of those records, a frame of the same claim, step and sides, and the fixed rules giving the same outcome when
the records are read again with no call. Here the readings are a piece's parts, judged once at its done and kept at
its address; a row appended by any other hand counts for nothing."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import os
import shutil
import time
import unittest
import uuid
from collections import Counter
from unittest import mock

import link
from test_footprint import work_on
from test_judged import judging, pieced
from test_pieces import P, R, S

from frameloop import claims, machine, reading, watch, words


def judged(test):
    """A piece P done and judged, each of its parts R and S read and resting; the scene, and the parts' rows."""
    scene, handle = judging(test)
    work_on(scene, {"list.py": "notes = sorted(notes)\n"}, f"carries {handle}", f"done {handle}")
    return scene, pieced(scene)


def part(scene, said):
    """A part of P as its piece's done reads it."""
    row = next(each for each in claims.load(scene.project).frames[""]["claims"] if each["words"] == P)
    return next(each for each in reading.part_claims(row) if each["words"] == said)


def stands(scene, row, said, again=True):
    """Why a row does not count for the part of these words, or None where it does."""
    return reading.stands(scene.where, row, "", part(scene, said), time.monotonic() + 60, again)


def appended(scene, row):
    """A row a shell appends through the tool's own writer, which records it as the tool's."""
    plans = claims.plans(scene.framed())
    plan = next(iter(plans))
    name = machine.READINGS if plan == "" else f"{machine.READINGS_DIR}/{machine.plan_folder(plan)}.jsonl"
    watch.kept(scene.where, (name,), lambda: machine._append(scene.where / name, row))


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        patched = mock.patch.dict(reading._STOOD, clear=True)  # each test reads its evidence again
        patched.start()
        self.addCleanup(patched.stop)

    def test_a_reading_whose_evidence_stands_counts_and_is_read_again_with_no_call(self):
        scene, rows = judged(self)
        reading._STOOD.clear()  # as a new hook process finds it
        before = len(scene.calls("gadfly"))
        self.assertEqual(scene.standing("", P).tension, "fulfilled")
        asked = {call["argv"][0] for call in scene.calls("gadfly")[before:]}
        self.assertTrue({"gate", "report"} <= asked <= {"--version", "gate", "report"}, asked)  # no run, no firm
        for row in rows:
            self.assertTrue(row["runs"].startswith("runs/"))
            self.assertEqual(row["records"], reading.evidence(scene.where, (scene.where / row["runs"]).parent))

    def test_a_row_with_no_folder_or_whose_records_were_changed_counts_for_nothing(self):
        scene, (first, _) = judged(self)
        self.assertEqual(stands(scene, {**first, "runs": "runs/not-there/runs"}, R), "outside")
        (scene.where / first["runs"] / "1.jsonl").write_text('{"trial": "baseline", "observation": "yes"}\n', "utf-8")
        self.assertEqual(stands(scene, first, R), "changed")
        self.assertEqual(scene.standing("", P).tension, "unread")  # its part's reading no longer counts

    def test_a_row_whose_records_read_to_another_outcome_counts_for_nothing(self):
        scene, (first, _) = judged(self)
        self.assertIsNone(stands(scene, first, R))
        self.assertEqual(stands(scene, {**first, "outcome": "gap"}, R), "outcome")
        appended(scene, {**first, "outcome": "gap"})  # the rest's own records, said to be a gap
        self.assertEqual(scene.standing("", P).tension, "fulfilled")  # the row that stands decides

    def test_a_row_whose_runs_climb_out_of_the_machine_folder_counts_for_nothing(self):
        scene, (first, _) = judged(self)
        outside = scene.outside / "elsewhere"
        link.make(self, outside, scene.where / os.path.dirname(first["runs"]), directory=True)  # the same, outside
        link.make(self, scene.where / "runs" / "a-link", outside, directory=True)
        for runs in (
            "../" + os.path.relpath(scene.where / first["runs"], scene.where.parent),
            str(scene.where / first["runs"]),
            "runs/a-link/runs",
            "runs/./" + first["runs"].split("/", 1)[1],
        ):
            with self.subTest(runs=runs):
                self.assertEqual(stands(scene, {**first, "runs": runs}, R), "outside")

    def test_another_parts_records_count_for_nothing_for_this_one(self):
        scene, (first, second) = judged(self)
        self.assertIsNone(stands(scene, second, S))
        borrowed = {**second, "runs": first["runs"], "records": first["records"]}
        self.assertEqual(stands(scene, borrowed, S), "other")

    def test_with_the_reading_off_nothing_is_read_again(self):
        scene, (first, _) = judged(self)
        before = len(scene.calls("gadfly"))
        self.assertIsNone(stands(scene, {**first, "outcome": "gap"}, R, again=False))
        self.assertEqual(scene.calls("gadfly")[before:], [])
        machine.set_switch(scene.where, False)
        self.assertEqual(scene.standing("", P).tension, "unread")  # off: never fulfilled
        self.assertEqual(scene.calls("gadfly")[before:], [])

    def test_a_reading_kept_while_another_sessions_call_is_out_is_not_told_as_the_persons_writer(self):
        scene, handle = judging(self)
        other = {"session_id": "another-session", "tool_name": "Bash", "tool_use_id": "elsewhere", "tool_input": {}}
        scene.hook("PreToolUse", **other)
        work_on(scene, {"list.py": "notes = sorted(notes)\n"}, f"carries {handle}", f"done {handle}")
        self.assertEqual(len(pieced(scene)), 2)
        out = scene.hook("PostToolUse", **other, tool_response={})
        self.assertNotIn(machine.READINGS, json.dumps(out))
        self.assertNotIn(machine.READINGS_DIR + "/", json.dumps(out))
        self.assertEqual(scene.standing("", P).tension, "fulfilled")

    def test_an_account_another_hand_changes_is_told_and_the_readings_own_is_not(self):
        scene, _ = judged(self)
        empty = reading.account.empty(scene.project, scene.where)
        (account, *_) = [
            each
            for each in sorted(
                [*(scene.where / "accounts").glob("*.json"), *(scene.where / "accounts").glob("*/*.json")]
            )
            if not each.name.startswith("part-")  # a writer call's kept answer beside the accounts
            and json.loads(each.read_text("utf-8"))["before"] != empty
        ]
        name = account.relative_to(scene.where).as_posix()
        self.assertEqual(scene.call(lambda: None), {})
        out = scene.call(
            lambda: account.write_text(account.read_text("utf-8").replace("kept", "lost"), "utf-8"), call="call-2"
        )
        self.assertEqual(
            out["hookSpecificOutput"]["additionalContext"], words.foreign(name, words.when("during", "Bash"))
        )  # the session's
        self.assertNotIn("systemMessage", out)  # a record of the tool's: never on the person's screen


class BoundTests(unittest.TestCase):
    """A reading is bound to what it read: its frame names the claim, its step, the trees and the sides, the records'
    digest covers the frame, and a row stands only where the row, its frame and the work now agree, its records
    answering every trial its outcome needs."""

    def setUp(self):
        patched = mock.patch.dict(reading._STOOD, clear=True)
        patched.start()
        self.addCleanup(patched.stop)

    def test_a_reading_stands_only_where_its_row_its_frame_and_the_work_now_agree(self):
        scene, (first, _) = judged(self)
        with self.subTest(case="a row copied at another address"):
            self.assertEqual(stands(scene, {**first, "sides": {"piece": "another"}}, R), "other")
        with self.subTest(case="its records put beside a frame made for another tree"):
            source = scene.where / first["runs"]
            target = scene.where / "runs" / uuid.uuid4().hex
            shutil.copytree(source.parent, target)
            asked = json.loads((target / "frame.json").read_text("utf-8"))
            asked["name"] = reading.reading_name(first["claim"], first["step"], "another", first["sides"])
            (target / "frame.json").write_text(json.dumps(asked), "utf-8")
            row = {**first, "tree": "another", "runs": (target / "runs").relative_to(scene.where).as_posix()}
            self.assertEqual(stands(scene, row, R), "changed")  # its digest the old one
        with self.subTest(case="records with no answer to the claim reversed"):
            folder = (scene.where / first["runs"]).parent
            records = folder / "runs" / "1.jsonl"
            records.write_text(
                "".join(
                    line + "\n" for line in records.read_text("utf-8").splitlines() if "input-inversion" not in line
                ),
                "utf-8",
            )
            row = {**first, "records": reading.evidence(scene.where, folder)}
            self.assertEqual(stands(scene, row, R), "short")


def fresh():
    """As a new hook process finds it: nothing read again, nothing of stood.json read, no Gadfly version asked."""
    for held in (reading._STOOD, reading._KEPT, reading._VERSIONS):
        held.clear()


def asked(scene, since: int) -> list:
    """The Gadfly verbs called since `since` calls."""
    return [call["argv"][0] for call in scene.calls("gadfly")[since:]]


def copies(scene, row, n: int) -> list:
    """`n` rows like `row`, each over a run's folder of its own holding the same records."""
    found = []
    for _ in range(n):
        name = f"runs/{uuid.uuid4().hex}"
        shutil.copytree(scene.where / row["runs"].rsplit("/", 1)[0], scene.where / name)
        found.append({**row, "runs": f"{name}/runs"})
    return found


class StoodTests(unittest.TestCase):
    """What Gadfly read again from a kept reading's records is kept by those records and its version, so an event
    with nothing new starts one Gadfly process, not two a reading; nothing kept ever decides a reading by itself."""

    def setUp(self):
        for held in (reading._STOOD, reading._KEPT, reading._VERSIONS):
            patched = mock.patch.dict(held, clear=True)
            patched.start()
            self.addCleanup(patched.stop)

    def test_with_nothing_new_an_event_starts_one_gadfly_process_whatever_the_readings(self):
        for n in (1, 40):
            with self.subTest(readings=n):
                scene, (first, _) = judged(self)
                rows = copies(scene, first, n)
                fresh()
                before = len(scene.calls("gadfly"))
                self.assertEqual([stands(scene, row, R) for row in rows], [None] * n)
                self.assertEqual(Counter(asked(scene, before)), Counter({"gate": n, "report": n, "--version": 1}))
                fresh()  # the next event, a process of its own
                before = len(scene.calls("gadfly"))
                self.assertEqual([stands(scene, row, R) for row in rows], [None] * n)
                self.assertEqual(asked(scene, before), ["--version"])  # one process, not two a reading

    def test_a_stood_json_another_hand_wrote_counts_for_nothing(self):
        scene, (first, _) = judged(self)
        fresh()
        self.assertIsNone(stands(scene, first, R))
        kept = json.loads((scene.where / machine.STOOD).read_text("utf-8"))
        (scene.where / machine.STOOD).write_text(json.dumps({key: "rests" for key in kept}) + "\n", "utf-8")
        fresh()
        before = len(scene.calls("gadfly"))
        self.assertIsNone(stands(scene, first, R))
        self.assertEqual(Counter(asked(scene, before)), Counter({"gate": 1, "report": 1, "--version": 1}))

    def test_records_changed_by_one_byte_are_read_again_and_nothing_kept_decides(self):
        scene, (first, _) = judged(self)
        fresh()
        self.assertIsNone(stands(scene, first, R))
        path = sorted((scene.where / first["runs"]).glob("*.jsonl"))[0]
        path.write_bytes(path.read_bytes() + b" ")  # one byte more, read as the same records otherwise
        moved = {**first, "records": reading.evidence(scene.where, (scene.where / first["runs"]).parent)}
        fresh()
        before = len(scene.calls("gadfly"))
        self.assertIsNone(stands(scene, moved, R))
        self.assertEqual(Counter(asked(scene, before)), Counter({"gate": 1, "report": 1, "--version": 1}))
        fresh()
        self.assertEqual(stands(scene, first, R), "changed")  # the row of the old digest: never from what was kept

    def test_a_new_gadfly_version_reads_everything_again_once(self):
        scene, (first, _) = judged(self)
        fresh()
        self.assertIsNone(stands(scene, first, R))
        for version, expected in (((9, 9, 9), {"gate": 1, "report": 1}), ((9, 9, 9), {})):
            fresh()
            before = len(scene.calls("gadfly"))
            with mock.patch.object(reading, "_gadfly_version", return_value=version):
                self.assertIsNone(stands(scene, first, R))
            self.assertEqual(Counter(each for each in asked(scene, before) if each != "--version"), Counter(expected))

    def test_a_row_claiming_another_outcome_than_the_kept_one_is_read_again(self):
        scene, (first, _) = judged(self)
        fresh()
        self.assertIsNone(stands(scene, first, R))
        fresh()
        before = len(scene.calls("gadfly"))
        self.assertEqual(stands(scene, {**first, "outcome": "gap"}, R), "outcome")
        self.assertEqual(Counter(asked(scene, before)), Counter({"gate": 1, "report": 1, "--version": 1}))
        kept = json.loads((scene.where / machine.STOOD).read_text("utf-8"))
        self.assertEqual(set(kept.values()), {"rests"})  # only ever what Gadfly gave from those bytes


if __name__ == "__main__":
    unittest.main()
