"""The reading's edge paths: every reason it cannot start, keep or read its evidence, and the last checks it makes
before a kept answer counts."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import itertools
import os
import time
import unittest
from contextlib import nullcontext
from pathlib import Path
from unittest import mock

import hold_lock
from scene import Scene, claim
from test_evidence import judged, part
from test_footprint import work_on
from test_judged import judging
from test_pieces import P, R

from frameloop import claims, machine, reading, words

L = "Requests are counted for each client."
SAID = "1. Each client's requests are counted.\n2. A test checks the count."
SECRET = "AKIA" + "ABCDEFGHIJKLMNOP"


def soon() -> float:
    return time.monotonic() + 60


def reading_frames(scene: Scene) -> list:
    return [
        call["frame"]
        for call in scene.calls("gadfly")
        if call["argv"][0] == "firm" and call["frame"]["name"].startswith("reading-")
    ]


class HandleAndTurnTests(unittest.TestCase):
    def test_handles_grow_past_a_shared_prefix_so_each_claim_has_one_name(self):
        ids = {"A first row.": "abcdef0a" + "1" * 56, "A second row.": "abcdef0b" + "2" * 56}
        tree = claims.Tree(
            frames={
                "limits": {
                    "claims": [
                        {"words": "A first row.", "owner": "work", "narrows": None},
                        {"words": "A second row.", "owner": "work", "narrows": None},
                    ]
                }
            }
        )
        with mock.patch.object(claims, "claim_id", side_effect=lambda place, said: ids[said]):
            found = reading.handles(tree)
        self.assertEqual(
            found,
            {
                ("limits", ids["A first row."]): "abcdef0a",
                ("limits", ids["A second row."]): "abcdef0b",
            },
        )

    def test_a_frame_read_in_one_turn_with_the_claim_reversed_counts_as_having_turned_the_claim(self):
        turned = {L: words.NOT_SO.format(words=L)}
        live = {"interventions": {"inputInversion": turned}, "battery": reading.turn_reader(), "anchors": []}
        kept_without_reversal = {"interventions": {}, "battery": reading.turn_reader(), "anchors": []}
        said = {
            "firm": True,
            "category": "carried",
            "findings": [{"levels": {"baseline": "yes", "repeat": "yes", "ablation": "unclear"}}],
        }
        self.assertTrue(reading.turned(live))
        self.assertEqual(reading.verdict(said, live), ("rests", None))  # a pass names no trial, and needs no why
        self.assertFalse(reading.turned(kept_without_reversal))
        self.assertEqual(reading.verdict(said, kept_without_reversal), ("doubt", words.BLOCK_DOUBT_UNREVERSED))


class ReadEdgeTests(unittest.TestCase):
    def test_a_reading_stops_for_a_bad_reader_or_no_work_with_its_reason(self):
        held = claim(L)
        with mock.patch.dict(os.environ, {reading.READER_SETTING: "open"}):
            self.assertEqual(
                reading.read(Path("project"), Path("machine"), "", held, [], None, {}, soon(), None),
                ("unread", [], words.reader_unknown("open"), None),
            )
        with mock.patch.dict(os.environ, {reading.READER_SETTING: "sonnet"}):
            self.assertEqual(
                reading.read(Path("project"), Path("machine"), "", held, [], None, {}, soon(), None),
                ("unread", [], words.NO_WORK, None),
            )

    def test_a_change_without_an_account_is_unread_with_its_reason(self):
        why = words.NO_TIME
        held = claim(L)
        with (
            mock.patch.object(reading.account, "refused", return_value=None),
            mock.patch.object(reading, "_account", return_value=(None, why)) as account,
        ):
            found = reading.read(
                Path("project"),
                Path("machine"),
                "limits",
                held,
                [("before", "after", 1)],
                None,
                {},
                soon(),
                None,
            )
        self.assertEqual(found, ("unread", [], why, None))
        account.assert_called_once()


class CostTests(unittest.TestCase):
    def test_the_reader_call_count_does_not_scan_every_piece_for_each_task(self):
        class Counted(str):
            asked = 0

            def __eq__(self, other):
                Counted.asked += 1
                return str.__eq__(self, other)

            __hash__ = str.__hash__

        def rows(n):
            found = []
            for i in range(n):
                ident = Counted(f"T{i}")
                found.append({"words": f"Task {i}.", "owner": "parts", "narrows": None, "ledger": {"id": ident}})
                found.append(
                    {
                        "words": f"Piece {i}.",
                        "owner": "work",
                        "narrows": None,
                        "ledger": {"rests": [{"kind": "item", "id": ident}], "parts": []},
                    }
                )
            return found

        def count(n):
            Counted.asked = 0
            reading.cost(rows(n), {f"Piece {i}." for i in range(n)})
            return Counted.asked

        small, large = count(100), count(200)
        self.assertLessEqual(large, 2 * small + 20, (small, large))

    def test_a_context_without_an_account_is_unread_with_its_reason(self):
        why = words.NO_TIME
        with (
            mock.patch.object(reading.account, "refused", return_value=None),
            mock.patch.object(reading, "_account", return_value=(None, why)) as account,
        ):
            found = reading.read(
                Path("project"), Path("machine"), "", claim(L), [], None, {}, soon(), ("nothing", "base"), (), None
            )
        self.assertEqual(found, ("unread", [], why, None))
        self.assertEqual(account.call_args.args[-2], reading.account.Scope((), "base"))  # nothing to tell of, near it
        self.assertEqual(account.call_args.args[-1], "")  # the joined plan, as the row names none

    def test_a_change_whose_paths_git_cannot_tell_touches_none(self):
        scene = Scene(self)
        with mock.patch.object(reading.account, "_objects", side_effect=reading.work.GitFailed()):
            self.assertEqual(reading.account.touched(scene.project, scene.where, "before", "after"), set())

    def test_an_account_whose_every_line_was_dropped_is_not_shown_yet_and_says_so(self):
        lost = {"claims": [], "files": {}, "dropped": [{"line": "A line.", "fault": "past"}]}
        with (
            mock.patch.object(reading.account, "refused", return_value=None),
            mock.patch.object(reading, "_account", return_value=(lost, None)),
        ):
            found = reading.read(
                Path("project"), Path("machine"), "", claim(L), [("before", "after", 1)], None, {}, soon(), None
            )
        self.assertEqual(found, ("silent", [], words.silent_no_line(1), None))
        self.assertNotEqual(words.silent_no_line(1), words.silent_no_line(0))


class TurnEdgeTests(unittest.TestCase):
    def test_a_reading_whose_records_cannot_be_kept_whole_is_unread_not_kept(self):
        scene, handle = judging(self)
        real = reading._folder
        calls = itertools.count()

        def first_is_deep(where):
            folder = real(where)
            if next(calls) == 0:
                (folder / "a" / "b" / "c" / "d").mkdir(parents=True)
            return folder

        with mock.patch.object(reading, "_folder", side_effect=first_is_deep):
            lines = work_on(scene, {"list.py": "notes = sorted(notes)\n"}, f"carries {handle}", f"done {handle}")
        scene.told_unread(lines, P, words.NOT_KEPT)
        self.assertEqual(
            len(machine.readings(scene.where, claims.plans(scene.framed()))), 1
        )  # the other part's, kept whole
        self.assertEqual(len(reading_frames(scene)), 2)


class PersonsTests(unittest.TestCase):
    def test_a_row_asked_is_read_only_where_it_is_an_open_row_of_the_persons(self):
        rows = [
            claim("A row.", step=None),
            claim("A row put to rest.", step=None, state="rest", ground="Done.", whose="person"),
        ]
        held = {**claims.empty_pieces(""), "claims": rows}
        tree = claims.Tree(frames={"": held})
        ticks = set(claims.ticks("", held))
        asked = {
            ("", claims.claim_id("", said)) for said in ("A row.", "A row put to rest.", "No row has these words.")
        }
        self.assertEqual([each["words"] for _, _, each in reading.persons(tree, ticks, asked)], ["A row."])
        self.assertEqual(reading.persons(tree, set(), asked), [])
        self.assertEqual(reading.persons(tree, ticks, {("gone", "a-claim-id")}), [])


class EvidenceEdgeTests(unittest.TestCase):
    def test_evidence_accepts_only_plain_files_within_its_depth(self):
        scene = Scene(self)
        folder = scene.where / "runs" / "deep"
        (folder / "a" / "b" / "c" / "d").mkdir(parents=True)
        self.assertIsNone(reading.evidence(scene.where, folder))
        special = mock.Mock(name="a special file")
        special.name = "pipe"
        special.path = str(folder / "pipe")
        special.is_symlink.return_value = False
        special.is_file.return_value = False
        special.is_dir.return_value = False
        with (
            mock.patch.object(reading.os, "scandir", return_value=[special]),
            mock.patch.object(reading.host, "is_link", return_value=False),
        ):
            with self.assertRaises(claims.NotPlain):
                reading._under(folder, 3)

    def test_reread_needs_a_run_and_both_commands(self):
        scene = Scene(self)
        folder = scene.where / "runs" / "reread" / "runs"
        folder.mkdir(parents=True)
        self.assertEqual(reading.reread(scene.where, folder, soon()), (None, "empty"))
        (folder / "1.jsonl").write_text("{}\n", "utf-8")
        with mock.patch.object(reading, "_gadfly", return_value=(None, words.GADFLY_LATE, False)):
            self.assertEqual(reading.reread(scene.where, folder, soon()), (None, "gadfly"))  # the gate failed
        with mock.patch.object(
            reading,
            "_gadfly",
            side_effect=[({"firm": True}, None, False), (None, words.NO_TIME, False)],
        ):
            self.assertEqual(reading.reread(scene.where, folder, soon()), (None, "gadfly"))  # the report failed

    def test_inside_and_of_refuse_a_path_or_frame_that_is_not_plain_or_a_dict(self):
        scene = Scene(self)
        for runs in ("/absolute", "runs//runs", "runs/./runs", "runs/../runs"):
            with self.subTest(runs=runs):
                self.assertIsNone(reading._inside(scene.where, runs))
        where = scene.where
        with (
            mock.patch.object(reading.host, "is_link", return_value=False),
            mock.patch.object(reading.host, "under", side_effect=OSError),
        ):
            self.assertIsNone(reading._inside(where, "runs/a-place/runs"))
        self.assertFalse(reading._of([], "limits", claim(L), {}))


class StoodEdgeTests(unittest.TestCase):
    def test_a_reading_with_no_gadfly_version_is_read_again_but_not_kept_as_stood(self):
        """A reread needs a version to key what it keeps; without one, its outcome still stands for this process."""
        scene, (first, _) = judged(self)
        reading._STOOD.clear()
        with mock.patch.object(reading, "_gadfly_version", return_value=None):
            self.assertIsNone(reading.stands(scene.where, first, "", part(scene, R), soon()))
        self.assertFalse((scene.where / machine.STOOD).exists())

    def test_a_missing_or_too_old_gadfly_gives_no_version_for_a_stood_reading(self):
        """Directly reach the version lookup's two refusal states, before any reading can be asked."""
        with mock.patch.object(reading.shutil, "which", return_value=None):
            self.assertIsNone(reading._gadfly_version(soon()))
        with (
            mock.patch.object(reading.shutil, "which", return_value="/a-made-up-gadfly"),
            mock.patch.object(reading, "_too_old", return_value=words.GADFLY_NO_VERSION),
        ):
            self.assertIsNone(reading._gadfly_version(soon()))

    def test_a_stat_that_disappears_after_the_version_check_uses_the_stateless_key(self):
        """Directly reach the version lookup's stat race: the executable passed its floor, then its path vanished."""
        program, version = "/a-made-up-gadfly", (0, 17, 2)
        with (
            mock.patch.object(reading.shutil, "which", return_value=program),
            mock.patch.object(reading, "_too_old", return_value=None),
            mock.patch.object(reading.Path, "stat", side_effect=OSError),
            mock.patch.dict(reading._VERSIONS, {(program, None): version}, clear=True),
        ):
            self.assertEqual(reading._gadfly_version(soon()), version)


class StoodLockTests(unittest.TestCase):
    def test_a_stood_result_is_let_go_where_the_watch_is_locked(self):
        """Hold the watch's lock by another process: the optional write is let go, not cached or written."""
        scene = Scene(self)
        hold_lock.holder(self, scene.where)
        before = {scene.where: {"kept": "rests"}}
        with mock.patch.dict(reading._KEPT, before, clear=True):
            with mock.patch.object(machine, "LOCK_SECONDS", 0.01):
                self.assertIsNone(reading._keep_stood(scene.where, "new", "gap"))
            self.assertEqual(reading._KEPT, before)
        self.assertFalse((scene.where / machine.STOOD).exists())


class CallEdgeTests(unittest.TestCase):
    def test_firm_stops_for_a_bad_reader_or_a_secret(self):
        where = Path("machine")
        asked = {"claim": SECRET, "interventions": {}}
        with mock.patch.dict(os.environ, {reading.READER_SETTING: "open"}):
            why = words.reader_unknown("open")
            self.assertEqual(reading.firm(where, asked, reading.UNIFIED, 10, soon()), (None, why, None))
        why = words.secret("aws-key")
        with mock.patch.dict(os.environ, {reading.READER_SETTING: "sonnet"}):
            self.assertEqual(reading.firm(where, asked, reading.UNIFIED, 10, soon()), (None, why, None))

    def test_gadfly_tells_a_timeout_and_output_that_is_not_json(self):
        with (
            mock.patch.object(reading.shutil, "which", return_value="/a-made-up-gadfly"),
            mock.patch.object(reading, "_too_old", return_value=None),
            mock.patch.object(reading.running, "records", side_effect=lambda _: nullcontext()),
            mock.patch.object(reading.work, "ask", return_value=(None, b"")),
        ):
            self.assertEqual(reading._gadfly([], soon()), (None, words.GADFLY_LATE, False))
        with (
            mock.patch.object(reading.shutil, "which", return_value="/a-made-up-gadfly"),
            mock.patch.object(reading, "_too_old", return_value=None),
            mock.patch.object(reading.running, "records", side_effect=lambda _: nullcontext()),
            mock.patch.object(reading.work, "ask", return_value=(1, b"not json")),
        ):
            self.assertEqual(reading._gadfly([], soon()), (None, words.gadfly_failed(1), False))

    def test_gadfly_is_not_asked_with_no_time_left(self):
        with (
            mock.patch.object(reading.shutil, "which", return_value="/a-made-up-gadfly"),
            mock.patch.object(reading, "_too_old", return_value=None),
            mock.patch.object(reading.work, "ask") as asked,
        ):
            self.assertEqual(reading._gadfly(["firm"], time.monotonic() + 0.5), (None, words.NO_TIME, False))
        asked.assert_not_called()

    def test_too_old_reads_a_missing_stat_or_version(self):
        scene = Scene(self)
        missing = str(scene.where / "no-gadfly")
        with (
            mock.patch.dict(reading._VERSIONS, clear=True),
            mock.patch.object(reading.work, "ask", return_value=(0, b"gadfly 0.17.2\n")),
        ):
            self.assertIsNone(reading._too_old(missing, soon()))
            self.assertIn((missing, None), reading._VERSIONS)
        unknown = str(scene.where / "no-version-gadfly")
        with (
            mock.patch.dict(reading._VERSIONS, clear=True),
            mock.patch.object(reading.work, "ask", return_value=(0, b"gadfly no version\n")),
        ):
            self.assertEqual(reading._too_old(unknown, soon()), words.GADFLY_NO_VERSION)

    def test_a_gadfly_that_writes_a_shared_body_to_the_cache_more_than_once_is_too_old(self):
        scene = Scene(self)
        before = str(scene.where / "gadfly-before-the-warm-start")
        with (
            mock.patch.dict(reading._VERSIONS, clear=True),
            mock.patch.object(reading.work, "ask", return_value=(0, b"gadfly 0.17.1\n")),
        ):
            self.assertEqual(reading._too_old(before, soon()), words.gadfly_old((0, 17, 1), reading.FLOOR))


if __name__ == "__main__":
    unittest.main()
