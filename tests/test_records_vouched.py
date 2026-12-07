"""A record supplies what it holds only where the watch kept the bytes a hook's own write left: another hand's
reading, last results or chain head count for nothing, and a session file another hand wrote redirects no event."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import os
import subprocess
import time
import unittest
from unittest import mock

from scene import C, Scene, claim, frame, passing, texts
from test_footprint import work_on
from test_judged import judging
from test_pieces import P

from frameloop import claims, hooks, ledger, machine, reading, watch, words, work
from frameloop import piece as pieces


def one_piece(test, holds=()):
    """A project with one command-only piece, ticked, its command passing, and the check on."""
    scene = Scene(test)
    scene.frame(frame("", [claim(C, step=None)], [passing(C)[0], *holds]))
    scene.write("README.md", "work\n")
    scene.commit()
    scene.approve("")
    machine.set_switch(scene.where, True)
    return scene


class VouchedReadingTests(unittest.TestCase):
    def test_a_foreign_reading_does_not_pass_a_done_piece(self):
        scene, handle = judging(self)
        machine.set_switch(scene.where, False)
        work_on(scene, {"list.py": "notes = sorted(notes)\n"}, f"carries {handle}", f"done {handle}")

        tree, seen, held = claims.load(scene.project), hooks.see(scene.project), work.chain(scene.project, scene.where)
        now = work.snapshot(scene.project, scene.where)
        row = next(each for each in tree.frames[""]["claims"] if each["words"] == P)
        cid = claims.claim_id("", P, claims.plan_of(row))
        found = pieces.of(tree)[("", claims.row_id("", row))]
        address = pieces.address_now(
            scene.project, scene.where, held, now, "", found, pieces.footprint(scene.project, scene.where, held, cid)
        )
        standing, steps, own = reading.piece_body(scene.project, scene.where, held, cid)
        last = steps[-1][1] if steps else standing[1] if standing else None
        parts = reading.part_claims(row, ledger.settled(tree.frames[""]))
        name = f"{machine.READINGS_DIR}/{machine.plan_folder(claims.plan_of(row))}.jsonl"
        for part in parts:
            made, _, _, kept = reading.read(
                scene.project,
                scene.where,
                "",
                part,
                steps,
                last,
                {"piece": address},
                time.monotonic() + 60,
                standing,
                reading.asked_at(tree, seen.ticks, ""),
                own,
            )
            self.assertEqual((made, kept is not None), ("rests", True))
            machine._append(
                scene.where / name,
                {
                    "claim": claims.row_id("", part),
                    "step": claims.step_digest(part),
                    "predicts": part["predicts"],
                    "tree": last,
                    "sides": {"piece": address},
                    "outcome": "rests",
                    "trials": [],
                    "runs": kept["runs"],
                    "records": kept["records"],
                },
            )

        machine.set_switch(scene.where, True)
        out = scene.hook("UserPromptSubmit", prompt="Next.")
        self.assertNotEqual(scene.standing("", P).tension, "fulfilled")
        self.assertNotIn("", hooks.finished(hooks.see(scene.project)))
        self.assertIn(words.foreign(name, words.WHEN_SINCE), "\n".join(texts(out)))

    def test_a_later_hook_reading_does_not_take_a_foreign_row_with_it(self):
        scene = Scene(self)
        watch.look(scene.where, scene.project, "SessionStart", scene.session)
        machine.note_session(scene.session, scene.project)

        def kept(claim: str) -> None:
            machine.keep_reading(scene.where, claim, "step", "fulfilled", None, {}, "rests", [], "runs/a", "0" * 64)

        kept("the hook's first")
        machine._append(scene.where / machine.READINGS, {"claim": "another hand's"})
        kept("the hook's second")
        claims_ = [row["claim"] for row in machine.readings(scene.where)]
        self.assertIn("the hook's first", claims_)
        self.assertIn("the hook's second", claims_)
        self.assertNotIn("another hand's", claims_)


class VouchedLastsTests(unittest.TestCase):
    def test_a_foreign_empty_holds_file_does_not_clear_a_failed_path_rule(self):
        guard = {"words": "Protected files stay untouched.", "untouched": ["protected/**"]}
        scene = one_piece(self, [guard])
        scene.hook("UserPromptSubmit", prompt="Start.")
        scene.done(C)
        scene.ended()
        self.assertIn("", hooks.finished(hooks.see(scene.project)))

        scene.hook("UserPromptSubmit", prompt="Change protected work.")
        scene.write("protected/token.txt", "changed\n")
        scene.ended()
        self.assertIn("", hooks.see(scene.project).failing)

        machine.write_whole(scene.where / machine.LAST, "{}\n")
        out = scene.hook("UserPromptSubmit", prompt="Next.")
        seen = hooks.see(scene.project)
        self.assertIn("", seen.failing)
        self.assertNotIn("", hooks.finished(seen))
        self.assertIn(words.foreign(machine.LAST, words.WHEN_SINCE), "\n".join(texts(out)))

    def test_a_foreign_results_file_with_no_known_project_supplies_nothing(self):
        scene = Scene(self)
        machine.folders(scene.where)
        watch.look(scene.where, scene.project, "SessionStart", scene.session)
        watch.kept(scene.where, ())
        machine.write_whole(scene.where / machine.LAST, "{}\n")
        self.assertEqual(machine.lasts(scene.where), {})

    def test_a_foreign_results_file_is_unknown_in_a_fresh_reader_process(self):
        guard = {"words": "Protected files stay untouched.", "untouched": ["protected/**"]}
        scene = one_piece(self, [guard])
        scene.hook("UserPromptSubmit", prompt="Start.")
        scene.done(C)
        scene.ended()
        machine.write_whole(scene.where / machine.LAST, "{}\n")
        machine._PROJECTS.pop(scene.where, None)
        self.assertEqual({each["result"] for each in machine.lasts(scene.where).values()}, {"unknown"})

    def test_a_legacy_results_file_read_inside_the_watch_lock_does_not_wait_on_it(self):
        scene = Scene(self)
        machine.folders(scene.where)
        watch.look(scene.where, scene.project, "SessionStart", scene.session)
        machine.write_whole(scene.where / machine.LAST, "{}\n")
        watch.kept(scene.where, (), lambda: self.assertEqual(machine.lasts(scene.where), {}))

    def test_an_unchanged_legacy_record_is_adopted_by_the_next_hook_write(self):
        guard = {"words": "Protected files stay untouched.", "untouched": ["protected/**"]}
        scene = one_piece(self, [guard])
        scene.hook("UserPromptSubmit", prompt="Start.")
        scene.done(C)
        scene.ended()
        scene.hook("UserPromptSubmit", prompt="Change protected work.")
        scene.write("protected/token.txt", "changed\n")
        scene.ended()
        before = machine.lasts(scene.where)
        held = json.loads((scene.where / watch.WATCH).read_text("utf-8"))
        held[watch.CONTENT] = {"accounts/a.json": "0" * 64}
        machine.write_whole(scene.where / watch.WATCH, json.dumps(held) + "\n")

        scene.hook("UserPromptSubmit", prompt="Next.")
        self.assertEqual(machine.lasts(scene.where), before)
        raw = (scene.where / machine.LAST).read_bytes()
        self.assertTrue(watch.own(scene.where, machine.LAST, raw, strict=True))

    def test_a_watch_that_kept_the_index_and_addresses_bytes_still_adopts_its_records(self):
        guard = {"words": "Protected files stay untouched.", "untouched": ["protected/**"]}
        scene = one_piece(self, [guard])
        scene.hook("UserPromptSubmit", prompt="Start.")
        scene.done(C)
        scene.ended()
        scene.hook("UserPromptSubmit", prompt="Change protected work.")
        scene.write("protected/token.txt", "changed\n")
        scene.ended()
        before = machine.lasts(scene.where)
        held = json.loads((scene.where / watch.WATCH).read_text("utf-8"))
        kept_before = {"accounts/a.json": "0" * 64, machine.INDEX: "1" * 64, machine.ADDRESSES: "2" * 64}
        held[watch.CONTENT] = kept_before  # as the release before this one kept bytes, of none of these records
        machine.write_whole(scene.where / watch.WATCH, json.dumps(held) + "\n")

        self.assertEqual(machine.lasts(scene.where), before)
        scene.hook("UserPromptSubmit", prompt="Next.")
        self.assertEqual(machine.lasts(scene.where), before)
        raw = (scene.where / machine.LAST).read_bytes()
        self.assertTrue(watch.own(scene.where, machine.LAST, raw, strict=True))

    def test_a_legacy_record_changed_before_the_next_hook_write_is_not_adopted(self):
        guard = {"words": "Protected files stay untouched.", "untouched": ["protected/**"]}
        scene = one_piece(self, [guard])
        scene.hook("UserPromptSubmit", prompt="Start.")
        scene.done(C)
        scene.ended()
        held = json.loads((scene.where / watch.WATCH).read_text("utf-8"))
        held[watch.CONTENT] = {"accounts/a.json": "0" * 64}
        machine.write_whole(scene.where / watch.WATCH, json.dumps(held) + "\n")

        machine.note_session(scene.session, scene.project, write_file=False)
        machine.write_whole(scene.where / machine.LAST, "{}\n")
        machine.note_session(scene.session, scene.project)
        raw = (scene.where / machine.LAST).read_bytes()
        self.assertFalse(watch.own(scene.where, machine.LAST, raw, strict=True))
        self.assertEqual({each["result"] for each in machine.lasts(scene.where).values()}, {"unknown"})

    def test_legacy_records_changed_before_the_first_look_are_not_adopted(self):
        scene = Scene(self)
        machine.write_whole(scene.where / machine.READINGS, "")
        machine.write_whole(scene.where / machine.LAST, "{}\n")
        machine.write_whole(scene.where / machine.SNAPSHOTS, "0" * 40 + "\n")
        machine.write_whole(scene.where / machine.STARTS, "{}\n")
        watch.look(scene.where, scene.project, "SessionStart", scene.session)
        held = json.loads((scene.where / watch.WATCH).read_text("utf-8"))
        held.pop(watch.CONTENT)
        machine.write_whole(scene.where / watch.WATCH, json.dumps(held) + "\n")
        machine.write_whole(scene.where / machine.READINGS, "{}\n")
        machine.write_whole(scene.where / machine.LAST, '{"foreign": "record"}\n')
        machine.write_whole(scene.where / machine.SNAPSHOTS, "1" * 40 + "\n")

        scene.hook("Notification")
        for name in (machine.READINGS, machine.LAST, machine.SNAPSHOTS):
            self.assertFalse(watch.own(scene.where, name, (scene.where / name).read_bytes(), strict=True), name)


class VouchedChainTests(unittest.TestCase):
    def test_a_foreign_head_declares_no_done_and_passes_no_piece(self):
        scene = one_piece(self)
        scene.hook("UserPromptSubmit", prompt="Start.")
        began = machine.logged(scene.where)[-1]["commit"]
        tree = work.snapshot(scene.project, scene.where)
        tree_now = claims.load(scene.project)
        held = work.chain(scene.project, scene.where)
        row = next(each for each in tree_now.frames[""]["claims"] if each["words"] == C)
        cid = claims.row_id("", row)
        found, hold = pieces.of(tree_now)[("", cid)], passing(C)[0]
        address = pieces.address_now(
            scene.project, scene.where, held, tree, "", found, pieces.footprint(scene.project, scene.where, held, cid)
        )
        checked = pieces.checked_at("", hold, address)
        fake = work.mark(
            scene.project,
            scene.where,
            tree,
            "turn",
            scene.session,
            began,
            (cid,),
            (cid,),
            {cid: address},
            {checked: "held"},
        )
        machine.write_whole(scene.where / machine.SNAPSHOTS, fake + "\n")

        out = scene.hook("UserPromptSubmit", prompt="Again.")
        seen = hooks.see(scene.project)
        self.assertNotEqual(seen.shown[("", cid)].tension, "fulfilled")
        self.assertNotIn("", hooks.finished(seen))
        self.assertIn(words.foreign(machine.SNAPSHOTS, words.WHEN_SINCE), "\n".join(texts(out)))


class OwnRecordsTests(unittest.TestCase):
    def test_the_hooks_own_records_still_give_their_passes_failures_and_dones(self):
        scene, handle = judging(self)
        work_on(scene, {"list.py": "notes = sorted(notes)\n"}, f"carries {handle}", f"done {handle}")
        held = work.chain(scene.project, scene.where)
        cid = next(key[1] for key, each in pieces.of(claims.load(scene.project)).items() if each["words"] == P)
        self.assertEqual(scene.standing("", P).tension, "fulfilled")
        self.assertIn(cid, held.snaps[-1].done)
        self.assertTrue(pieces.kept(held))

        failed = one_piece(self)
        failed.frame(frame("", [claim(C, step=None)], [{"words": "The check fails.", "command": "exit 1", "piece": C}]))
        failed.commit()
        failed.approve("")
        failed.hook("UserPromptSubmit", prompt="Start.")
        failed.done(C)
        failed.ended()
        self.assertEqual({each["result"] for each in machine.lasts(failed.where).values()}, {"failed"})
        self.assertNotIn("", hooks.finished(hooks.see(failed.project)))


class ReadOnlyTests(unittest.TestCase):
    def test_the_record_readers_never_take_the_watch_lock_to_write(self):
        scene = Scene(self)
        machine.write_whole(scene.where / machine.LAST, "{}\n")
        watch.look(scene.where, scene.project, "SessionStart", scene.session)
        machine.note_session(scene.session, scene.project)
        with mock.patch.object(watch, "kept", side_effect=AssertionError("a reader wrote")):
            self.assertEqual(machine.lasts(scene.where), {})
            self.assertEqual(machine.readings(scene.where), [])
            self.assertEqual(work.chain(scene.project, scene.where).snaps, [])
            self.assertEqual(machine.session_projects(scene.session), [scene.project])
            self.assertIsNone(machine.session_started(scene.session))


class VouchedSessionTests(unittest.TestCase):
    def test_a_foreign_session_file_does_not_move_a_turn_to_another_project(self):
        scene = one_piece(self)
        scene.hook("SessionStart")
        other = scene.outside / "other"
        other.mkdir()
        subprocess.run(["git", "init", "-q", str(other)], check=True)
        machine.write_whole(
            machine._session_file(scene.session),
            json.dumps({"projects": [str(other)], "started": str(other)}) + "\n",
        )
        scene.write("README.md", "changed\n")
        scene.hook("Stop", stop_hook_active=False)
        self.assertTrue(any(row.get("event") == "turn" for row in machine.logged(scene.where)))
        self.assertFalse((machine.folder(other) / machine.LIVE / f"{scene.session}.json").exists())

    def test_a_watch_begun_again_keeps_the_session_in_the_project_the_host_names(self):
        scene = one_piece(self)
        other = scene.outside / "other"
        other.mkdir()
        subprocess.run(["git", "init", "-q", str(other)], check=True)  # another repository the shell moves into
        (handle,) = reading.handles(claims.load(scene.project)).values()
        marker = {"tool_name": "Bash", "tool_input": {"command": f": frame-loop carries {handle}"}}
        with mock.patch.dict(os.environ, {"CLAUDE_PROJECT_DIR": str(scene.project)}):  # as the host gives every hook
            scene.hook("SessionStart")
            (scene.where / watch.WATCH).unlink()  # the watch begins again: nothing vouches for the session's file
            scene.hook("UserPromptSubmit", prompt="Go on.", cwd=str(other))
            scene.hook("PreToolUse", tool_use_id="moved", cwd=str(other), **marker)
            out = scene.hook("PostToolUse", tool_use_id="moved", tool_response={}, cwd=str(other), **marker)
        self.assertNotIn(words.carries_unknown(handle, other.name), json.dumps(out, ensure_ascii=False))
        self.assertTrue(any(row.get("event") == "carries" for row in machine.logged(scene.where)))
        self.assertFalse(machine.folder(other).exists())  # no record kept for the repository the shell stands in

    def test_the_hosts_folder_comes_before_the_start_as_the_bands_calls_take_it(self):
        scene = one_piece(self)
        other = scene.outside / "other"
        other.mkdir()
        subprocess.run(["git", "init", "-q", str(other)], check=True)  # where the host's /cd took the session
        scene.hook("SessionStart")
        with mock.patch.dict(os.environ, {"CLAUDE_PROJECT_DIR": str(other)}):
            scene.hook("UserPromptSubmit", prompt="Moved.")
        self.assertTrue((machine.folder(other) / machine.LIVE / f"{scene.session}.json").is_file())

    def test_the_hosts_folder_is_taken_only_where_it_is_a_repository_git_can_answer_for(self):
        scene = Scene(self)
        with mock.patch.dict(os.environ, {"CLAUDE_PROJECT_DIR": str(scene.project)}):
            self.assertEqual(hooks._host_project(), scene.project)
            with mock.patch.object(work, "root", side_effect=work.GitMissing()):
                self.assertIsNone(hooks._host_project())  # no git to ask
            with mock.patch.object(machine, "held_by", return_value=True):
                self.assertIsNone(hooks._host_project())  # a repository that holds its own machine folder
        with mock.patch.dict(os.environ, {"CLAUDE_PROJECT_DIR": "shop"}):
            self.assertIsNone(hooks._host_project())  # no absolute folder

    def test_with_no_host_folder_in_a_repository_the_start_and_then_the_shell_decide_as_before(self):
        for named in ("", "a folder in no repository"):
            with self.subTest(named=named):
                scene = one_piece(self)
                other = scene.outside / "other"
                other.mkdir()
                subprocess.run(["git", "init", "-q", str(other)], check=True)
                given = {"CLAUDE_PROJECT_DIR": str(scene.outside)} if named else {}
                with mock.patch.dict(os.environ, given):
                    scene.hook("SessionStart")
                    scene.hook("UserPromptSubmit", prompt="Here.", cwd=str(other))
                    self.assertFalse(machine.folder(other).exists())  # the start the watch vouches for
                    (scene.where / watch.WATCH).unlink()
                    scene.hook("UserPromptSubmit", prompt="There.", cwd=str(other))
                    self.assertTrue(machine.folder(other).exists())  # with none vouched, the shell's own folder

    def test_a_session_end_outside_git_with_no_session_file_has_no_project(self):
        scene = Scene(self)
        event = {"hook_event_name": "SessionEnd", "cwd": str(scene.outside), "session_id": "a-session-never-seen"}
        self.assertEqual(hooks.respond(json.dumps(event)), "")

    def test_an_unknown_event_in_a_project_is_still_noted(self):
        scene = Scene(self)
        self.assertEqual(scene.hook("Notification"), {})
        self.assertTrue(machine._session_file(scene.session).is_file())

    def test_a_direct_session_note_makes_the_watch_it_records_in(self):
        scene = Scene(self)
        machine.note_session("a-direct-session", scene.project)
        self.assertTrue((scene.where / watch.WATCH).is_file())
        self.assertEqual(machine.session_projects("a-direct-session"), [scene.project])

    def test_a_session_file_that_is_not_an_object_is_no_session(self):
        machine.write_whole(machine._session_file("a-bad-shape"), "[]\n")
        self.assertEqual(machine.session_projects("a-bad-shape"), [])
        machine.write_whole(machine._session_file("a-bad-projects"), '{"projects": "all"}\n')
        self.assertEqual(machine.session_projects("a-bad-projects"), [])

    def test_a_session_project_whose_folder_cannot_be_asked_is_ignored(self):
        machine.write_whole(machine._session_file("a-bad-project"), json.dumps({"projects": [1, "/made/up"]}) + "\n")
        with mock.patch.object(machine, "folder", side_effect=OSError()):
            self.assertEqual(machine.session_projects("a-bad-project"), [])


if __name__ == "__main__":
    unittest.main()
