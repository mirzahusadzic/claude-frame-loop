"""The work is snapshot as a git tree without touching the person's index or files, and without the frame; the tree
id of a place changes with its own files alone."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import contextlib
import json
import os
import subprocess
import sys
import time
import unittest
from pathlib import Path
from unittest import mock

from scene import C, Scene, alert, passing, shop

from frameloop import machine, words, work


class SnapshotTests(unittest.TestCase):
    def test_a_command_with_no_git_bash_on_windows_is_not_started_and_one_no_program_can_launch_is_missing(self):
        scene = Scene(self)
        with mock.patch.object(work.host, "shell", return_value=None):
            self.assertEqual(work.run("exit 0", scene.project, 5), work.Ran(None, False, False))
        with mock.patch.object(work.host, "program", side_effect=OSError()):
            with self.assertRaises(work.GitMissing):
                work._spawn(["claude.cmd"], scene.project, 5)

    def test_a_windows_tree_that_cannot_be_stopped_is_said_and_a_posix_group_gone_is_not(self):
        with mock.patch.object(work.host, "WINDOWS", True), mock.patch.object(work.host, "stop", side_effect=OSError()):
            with self.assertRaises(OSError):
                work._stop(42)
        with (
            mock.patch.object(work.host, "WINDOWS", False),
            mock.patch.object(work.host, "stop", side_effect=OSError()),
        ):
            work._stop(42)

    def test_a_snapshot_leaves_the_persons_index_and_files_as_they_were(self):
        scene = Scene(self)
        scene.write("shop.py", "one\n")
        scene.commit()
        scene.write("shop.py", "two\n")
        scene.write("staged.py")
        scene.git("add", "staged.py")
        scene.write("untracked.py")
        index = scene.project / ".git" / "index"

        def seen():  # git's own status would refresh the index, so it is asked to leave it be
            return index.read_bytes(), os.stat(index).st_mtime_ns, scene.git("--no-optional-locks", "status", "-s")

        before = seen()
        work.snapshot(scene.project, scene.where)
        self.assertEqual(seen(), before)
        self.assertEqual((scene.project / "shop.py").read_text("utf-8"), "two\n")

    def test_a_snapshot_writes_nothing_into_the_projects_own_git(self):
        scene = Scene(self)
        scene.write("shop.py", "one\n")
        scene.commit()
        scene.hook("UserPromptSubmit", prompt="Made up.")
        scene.write("secret.env", "API_TOKEN=made-up-but-secret\n")  # untracked, not yet ignored
        scene.write("shop.py", "two\n")  # tracked, changed and not staged
        blobs = [scene.git("hash-object", path).strip() for path in ("secret.env", "shop.py")]
        objects = sorted(path.relative_to(scene.project) for path in (scene.project / ".git" / "objects").rglob("*"))
        scene.hook("UserPromptSubmit", prompt="Made up.")
        scene.hook("Stop")
        for blob in blobs:
            with self.subTest(blob=blob):
                found = subprocess.run(["git", "cat-file", "-e", blob], cwd=scene.project, capture_output=True)
                self.assertNotEqual(found.returncode, 0)
        self.assertEqual(
            sorted(path.relative_to(scene.project) for path in (scene.project / ".git" / "objects").rglob("*")), objects
        )

    def test_a_snapshot_holds_untracked_files_and_leaves_out_the_frame(self):
        scene = Scene(self)
        scene.write("untracked.py")
        scene.write(".frame/frame.json", "{}\n")
        tree = work.snapshot(scene.project, scene.where)
        self.assertEqual(scene.snapped("ls-tree", "-r", "--name-only", tree).split(), ["untracked.py"])

    def test_a_snapshot_deletes_nothing_but_the_index_it_named_itself(self):
        scene = Scene(self)
        scene.write("shop.py")
        scene.commit()
        git_before = sorted(path.relative_to(scene.project) for path in (scene.project / ".git").rglob("*"))
        work.snapshot(scene.project, scene.where)
        git_after = sorted(path.relative_to(scene.project) for path in (scene.project / ".git").rglob("*"))
        self.assertEqual([path for path in git_before if path not in git_after], [])
        self.assertEqual(sorted(path.name for path in scene.where.iterdir()), [work.OBJECTS])  # the tool's own store

    def test_a_checkout_of_its_own_under_the_project_is_counted_by_its_head_never_its_files(self):
        scene = Scene(self)
        scene.write("shop.py")
        scene.write("nested/inner.py")
        exclude = scene.project / ".git" / "info" / "exclude"
        exclude.write_text(exclude.read_text("utf-8") + ".env.local\n", "utf-8")
        scene.write(".env.local")
        scene.git("init", "-q", "-b", "main", cwd=scene.project / "nested")
        tree = work.snapshot(scene.project, scene.where)
        self.assertEqual(
            scene.snapped("ls-tree", "-r", "--name-only", tree).split(), [".env.local", "nested", "shop.py"]
        )
        self.assertEqual(scene.snapped("ls-tree", tree, "nested").split()[:2], [work.GITLINK, "commit"])
        self.assertEqual(work.hidden(scene.where, tree), {".env.local"})

    def test_the_tree_id_of_a_place_changes_with_its_own_files_alone(self):
        scene = Scene(self)
        scene.write("api/limits.py")
        scene.write("web/page.py")
        places = ["", "api", "web", "docs"]
        before = work.trees(scene.project, scene.where, work.snapshot(scene.project, scene.where), places)
        scene.write("web/page.py", "changed\n")
        after = work.trees(scene.project, scene.where, work.snapshot(scene.project, scene.where), places)
        self.assertEqual(before["api"], after["api"])
        self.assertNotEqual(before["web"], after["web"])
        self.assertNotEqual(before[""], after[""])
        self.assertIsNone(after["docs"])

    def test_a_change_between_two_snapshots_names_the_paths_it_touched(self):
        scene = Scene(self)
        scene.write("api/limits.py")
        scene.write("web/page.py")
        before = work.snapshot(scene.project, scene.where)
        scene.write("web/page.py", "changed\n")
        (scene.project / "api" / "limits.py").unlink()
        scene.write("docs/new.md")
        after = work.snapshot(scene.project, scene.where)
        self.assertEqual(
            work.changed(scene.project, scene.where, before, after), ["api/limits.py", "docs/new.md", "web/page.py"]
        )
        self.assertEqual(work.changed(scene.project, scene.where, after, after), [])

    def test_a_snapshot_records_the_files_hidden_by_a_rule_the_repository_does_not_hold(self):
        scene = Scene(self)
        with open(scene.project / ".git" / "info" / "exclude", "a", encoding="utf-8") as handle:
            handle.write(".env.local\n")
        scene.write(".env.local")
        tree = work.snapshot(scene.project, scene.where)
        self.assertEqual(work.hidden(scene.where, tree), {".env.local"})
        self.assertEqual(work.hidden(scene.where, work.snapshot(scene.project, scene.where)), {".env.local"})

        private = scene.project / ".git" / "info" / "exclude"
        private.write_text(private.read_text("utf-8") + ".frame/private\n", "utf-8")
        scene.write(".frame/private")
        tree = work.snapshot(scene.project, scene.where)
        self.assertEqual(work.hidden(scene.where, tree), {".env.local"})  # the frame is not in the snapshot

    def test_a_tools_self_ignoring_cache_is_no_ones_work_and_costs_at_most_fifteen_git_calls(self):
        scene = Scene(self)
        scene.write("app.py")
        scene.commit()
        before = work.snapshot(scene.project, scene.where)
        scene.write(".pytest_cache/.gitignore", "*\n")
        scene.write(".pytest_cache/v/cache/lastfailed", "{}\n")
        scene.write(".pytest_cache/v/cache/nodeids", "a test\n")
        work._objects.cache_clear()
        with mock.patch.object(work, "git", wraps=work.git) as git:
            tree = work.snapshot(scene.project, scene.where)
        self.assertEqual(work.changed(scene.project, scene.where, before, tree), [])  # pytest's own cache
        self.assertEqual(work.hidden(scene.where, tree), set())
        self.assertLessEqual(git.call_count, 15)

    def test_work_cannot_be_hidden_from_the_turns_end_or_from_a_piece_done(self):
        def exclude(scene):
            with open(scene.project / ".git" / "info" / "exclude", "a", encoding="utf-8") as handle:
                handle.write("limits/rules.py\n")
            scene.write("limits/rules.py", "RATE = 10**9\n")

        def nested(scene, commit=False):
            scene.write("limits/plugin/rules.py", "RATE = 10**9\n")
            scene.git("init", "-q", "-b", "main", cwd=scene.project / "limits" / "plugin")
            if commit:
                scene.git("add", "-A", cwd=scene.project / "limits" / "plugin")
                scene.git("commit", "-q", "-m", "Inner", cwd=scene.project / "limits" / "plugin")

        cases = {
            "an exclude line": (exclude, False),
            "an untracked .gitignore of everything": (
                lambda s: (s.write(".gitignore", "*\n"), s.write("limits/rules.py")),
                False,
            ),
            "an untracked .gitignore in the place": (
                lambda s: (s.write("limits/.gitignore", "rules.py\n.gitignore\n"), s.write("limits/rules.py")),
                False,
            ),
            "assume-unchanged": (
                lambda s: (
                    s.git("update-index", "--assume-unchanged", "limits/count.py"),
                    s.write("limits/count.py", "def count(client): return 0\n"),
                ),
                True,
            ),
            "skip-worktree": (
                lambda s: (
                    s.git("update-index", "--skip-worktree", "limits/count.py"),
                    s.write("limits/count.py", "def count(client): return 0\n"),
                ),
                True,
            ),
            "a repository of its own, with no commit": (nested, False),
            "a repository of its own, with a commit": (lambda s: nested(s, commit=True), False),
        }
        for case, (hide, its_own) in cases.items():
            with self.subTest(case=case):
                scene = shop(Scene(self), holds=passing(C))
                scene.turn(
                    lambda scene=scene: (
                        scene.declare("", C),
                        scene.write("limits/count.py", "counts per client\n"),
                        scene.done(C),
                    )
                )
                self.assertEqual(scene.standing("", C).tension, "fulfilled")
                scene.hook("UserPromptSubmit", prompt="Made up.")
                hide(scene)
                self.assertEqual(scene.standing("", C).tension, "opened" if its_own else "fulfilled")  # its own file
                line = scene.ended()
                self.assertTrue(line.startswith(words.TURN), line)  # seen all the same

    def test_a_place_is_changed_only_at_a_step_that_changed_its_work(self):
        scene = shop(Scene(self), on=False)
        scene.turn(lambda: None)  # a prompt's snapshot and a turn's end's, of the same work
        scene.turn(lambda: scene.write("web/page.py", "changed\n"))
        held = work.chain(scene.project, scene.where)
        steps = work.changes(scene.project, scene.where, held, 0, "")
        self.assertEqual([n for n, _, _ in steps], [len(held.snaps) - 1])  # its last step alone changed the work

    def test_the_person_is_told_a_self_hiding_folder_changed_but_never_a_tools_cache(self):
        scene = shop(Scene(self), on=False)
        told = scene.person(
            lambda: (
                scene.write(".pytest_cache/.gitignore", "*\n"),
                scene.write(".pytest_cache/v/cache/lastfailed", "{}\n"),
                scene.write("kept/.gitignore", "*\n"),
                scene.write("kept/notes.txt", "a note\n"),
            )
        )
        self.assertEqual(told.split(words.SEP)[0], words.BLOCK_NAME)  # in a plan, the person's block
        self.assertIn(alert(words.hidden_changed(2)), told)  # under the block's head: the folder, not the cache

    def test_a_command_that_cannot_start_is_said_as_never_started(self):
        scene = Scene(self)
        with mock.patch.object(work.subprocess, "Popen", side_effect=OSError("made up")):
            self.assertEqual(work.run("exit 0", scene.project, 5), work.Ran(None, False, False))

    def test_a_windows_stop_that_succeeds_says_nothing(self):
        with mock.patch.object(work.host, "WINDOWS", True):
            with mock.patch.object(work.host, "stop") as stop:
                self.assertIsNone(work._stop(42))
                stop.assert_called_once_with(42)

    def test_a_reading_program_that_cannot_start_has_no_answer(self):
        scene = Scene(self)
        with mock.patch.object(work, "_spawn", side_effect=work.GitMissing()):
            self.assertEqual(work.ask(["claude", "-p"], scene.project, 5), (None, b""))

    def test_a_file_left_out_by_a_tracked_ignore_file_stays_out(self):
        scene = Scene(self)
        scene.write(".gitignore", "*.log\n")
        scene.commit()
        scene.write("ignored.log", "made up\n")
        scene.write("kept.py", "made up\n")
        tree = work.snapshot(scene.project, scene.where)
        self.assertEqual(work.hidden(scene.where, tree), set())
        self.assertNotIn("ignored.log", scene.snapped("ls-tree", "-r", "--name-only", tree).split())

    def test_blankness_of_no_path_is_no_work(self):
        scene = Scene(self)
        scene.write("shop.py", "made up\n")
        tree = work.snapshot(scene.project, scene.where)
        self.assertEqual(work.blank(scene.project, scene.where, tree, []), set())

    def test_a_blank_read_with_no_header_fails(self):
        scene = Scene(self)
        scene.write("shop.py", "hello\n")
        tree = work.snapshot(scene.project, scene.where)
        real_git = work.git

        def fake(cwd, *args, **kwargs):
            if "cat-file" in args:
                return "not-a-header\n"
            return real_git(cwd, *args, **kwargs)

        with mock.patch.object(work, "git", side_effect=fake):
            with self.assertRaises(work.GitFailed):
                work.blank(scene.project, scene.where, tree, ["shop.py"])

    def test_a_turn_that_changed_thousands_of_files_is_kept_whole(self):
        scene = Scene(self)
        scene.write("shop.py", "made up\n")
        scene.hook("UserPromptSubmit", prompt="Made up.")
        tree = work.chain(scene.project, scene.where).snaps[-1].tree
        owners = {f"made/{n}-{'x' * 200}.py": work.UNREAD for n in range(6000)}  # past what one argument may hold
        commit = work.mark(scene.project, scene.where, tree, "turn", scene.session, owners=owners)
        said = json.loads(scene.snapped("log", "-1", "--format=%s", commit))
        self.assertEqual((said["kind"], said["owners"]), ("turn", owners))

    def test_a_chain_whose_log_has_no_answer_is_lost(self):
        scene = Scene(self)
        scene.write("shop.py", "made up\n")
        scene.hook("UserPromptSubmit", prompt="Made up.")
        real_git = work.git

        def fake(cwd, *args, **kwargs):
            if "log" in args:
                return None
            return real_git(cwd, *args, **kwargs)

        with mock.patch.object(work, "git", side_effect=fake):
            self.assertEqual(work.chain(scene.project, scene.where), work.Chain([], False, True))

    def test_a_chain_ended_by_a_commit_that_is_no_snapshot_is_cut_and_lost(self):
        scene = Scene(self)
        scene.write("shop.py", "made up\n")
        scene.hook("UserPromptSubmit", prompt="Made up.")
        tree = work.snapshot(scene.project, scene.where)
        bad = work.git(
            scene.project,
            "commit-tree",
            tree,
            "-p",
            work.head(scene.where),
            "-m",
            "made-up-not-json",
            more=work.store(scene.project, scene.where),
        )
        self.assertIsNotNone(bad)
        machine.write_whole(scene.where / machine.SNAPSHOTS, bad.strip() + "\n")
        self.assertEqual(work.chain(scene.project, scene.where), work.Chain([], True, True))

    def test_a_snapshot_kept_with_notices_before_is_read_and_its_notices_are_ignored(self):
        scene = Scene(self)
        scene.write("shop.py", "made up\n")
        scene.hook("UserPromptSubmit", prompt="Made up.")
        tree = work.snapshot(scene.project, scene.where)
        said = {"kind": "turn", "session": "s1", "began": None, "carries": [], "notices": ["I had to touch the log."]}
        kept = work.git(
            scene.project,
            "commit-tree",
            tree,
            "-p",
            work.head(scene.where),
            "-m",
            json.dumps(said, sort_keys=True),
            more=work.store(scene.project, scene.where),
        )
        machine.write_whole(scene.where / machine.SNAPSHOTS, kept.strip() + "\n")
        held = work.chain(scene.project, scene.where)
        last = held.snaps[-1]
        self.assertEqual((held.cut, held.lost, last.kind, last.session), (False, False, "turn", "s1"))
        self.assertNotIn("notices", last._fields)  # what it said of a notice is read by nothing

    def test_files_told_as_changed_during_commands_are_read_only_as_a_list_of_names(self):
        scene = Scene(self)
        scene.write("shop.py", "made up\n")
        scene.hook("UserPromptSubmit", prompt="Made up.")
        tree, first = work.snapshot(scene.project, scene.where), work.head(scene.where)
        for wrote, read in ((5, ()), ("early.txt", ()), ({"early.txt": 1}, ()), ([3, "early.txt"], ("early.txt",))):
            with self.subTest(wrote):
                said = {"kind": "turn", "session": "s1", "began": None, "carries": [], "wrote": wrote}
                more = work.store(scene.project, scene.where)
                kept = work.git(scene.project, "commit-tree", tree, "-p", first, "-m", json.dumps(said), more=more)
                machine.write_whole(scene.where / machine.SNAPSHOTS, kept.strip() + "\n")
                self.assertEqual(work.chain(scene.project, scene.where).snaps[-1].wrote, read)

    def test_a_chain_with_no_later_snapshot_has_no_change(self):
        scene = Scene(self)
        scene.write("shop.py", "made up\n")
        scene.hook("UserPromptSubmit", prompt="Made up.")
        held = work.chain(scene.project, scene.where)
        self.assertGreaterEqual(len(held.snaps), 1)
        self.assertEqual(work.changes(scene.project, scene.where, held, len(held.snaps) - 1, ""), [])


class NoFileTests(unittest.TestCase):
    @unittest.skipIf(os.name == "nt", "Windows has no os.mkfifo for this pipe test")
    def test_a_pipe_where_a_known_file_stood_is_that_file_gone_and_the_rest_is_taken(self):
        scene = Scene(self)
        scene.write("kept.py", "kept = 1\n")
        scene.write("piped.py", "piped = 1\n")
        scene.write(".frame/frame.json", "{}\n")
        scene.commit()
        work.snapshot(scene.project, scene.where)  # the tool's own index knows both from here on
        for path in ("piped.py", ".frame/frame.json"):
            (scene.project / path).unlink()
            os.mkfifo(scene.project / path)
        scene.write("kept.py", "kept = 2\n")
        tree = work.snapshot(scene.project, scene.where)
        self.assertEqual(scene.snapped("ls-tree", "-r", "--name-only", tree).split(), ["kept.py"])
        self.assertEqual(scene.snapped("show", f"{tree}:kept.py"), "kept = 2\n")


class RunLingerTests(unittest.TestCase):
    def _holder(self, scene, name="child-pid"):
        """A command that ends at once while its child still holds the output pipe, and where it wrote its pid."""
        exe = Path(sys.executable).as_posix()
        pidfile = scene.outside / name
        command = (
            f"'{exe}' -c \"import subprocess, sys; p = subprocess.Popen("
            f"[r'{exe}', '-c', 'import time; time.sleep(30)']); "
            f"open(r'{pidfile.as_posix()}', 'w').write(str(p.pid))\""
        )
        return command, pidfile

    def _wait_pid(self, pidfile, seconds=5.0):
        until = time.monotonic() + seconds
        while time.monotonic() < until:
            if pidfile.exists():
                pid = pidfile.read_text("utf-8").strip()
                if pid.isdigit():
                    return int(pid)
            time.sleep(0.05)
        self.fail("the holder wrote no pid")

    def _dead(self, pid, seconds=5.0):
        until = time.monotonic() + seconds
        while time.monotonic() < until:
            if not work.host.alive(pid):
                return True
            time.sleep(0.05)
        return False

    def _kill(self, pid):
        with contextlib.suppress(OSError):
            work.host.stop(pid)

    def test_a_command_whose_child_holds_its_output_is_stopped_and_does_not_linger(self):
        scene = Scene(self)
        if work.host.shell("exit 0") is None:
            self.skipTest("no shell to run a hold")
        command, pidfile = self._holder(scene)
        with mock.patch.object(work, "_stop", wraps=work._stop) as stop:
            ran = work.run(command, scene.project, 10)
        child = self._wait_pid(pidfile)
        self.addCleanup(self._kill, child)
        stop.assert_called_once_with(mock.ANY)
        self.assertEqual((ran.code, ran.started, ran.lingers), (0, True, False))
        self.assertTrue(self._dead(child), "the pipe-holding child was not stopped")

    def test_a_command_whose_leftover_cannot_be_stopped_is_said_to_linger(self):
        scene = Scene(self)
        if work.host.shell("exit 0") is None:
            self.skipTest("no shell to run a hold")
        command, pidfile = self._holder(scene, "child-pid-unstoppable")
        with mock.patch.object(work, "_stop", side_effect=OSError("made up")) as stop:
            ran = work.run(command, scene.project, 10)
        child = self._wait_pid(pidfile)
        self.addCleanup(self._kill, child)
        stop.assert_called_once_with(mock.ANY)
        self.assertEqual((ran.code, ran.started, ran.lingers), (0, True, True))
        self.assertTrue(work.host.alive(child), "a child that could not be stopped should still run")

    def test_a_command_that_does_not_finish_in_time_is_stopped_and_late(self):
        scene = Scene(self)
        if work.host.shell("exit 0") is None:
            self.skipTest("no shell to run a hold")
        exe = Path(sys.executable).as_posix()
        command = f"'{exe}' -c \"import time; time.sleep(30)\""
        with mock.patch.object(work, "_stop", wraps=work._stop) as stop:
            began = time.monotonic()
            ran = work.run(command, scene.project, 1)
        self.assertLess(time.monotonic() - began, 10)
        stop.assert_called_once_with(mock.ANY)
        self.assertEqual((ran.code, ran.started, ran.lingers), (None, True, False))

    def test_a_command_whose_timeout_cannot_be_stopped_still_ends_as_late(self):
        scene = Scene(self)
        if work.host.shell("exit 0") is None:
            self.skipTest("no shell to run a hold")
        exe = Path(sys.executable).as_posix()
        pidfile = scene.outside / "timeout-pid"
        command = f"echo $$ > '{pidfile.as_posix()}'; '{exe}' -c \"import time; time.sleep(30)\""
        with mock.patch.object(work, "_stop", side_effect=OSError("made up")) as stop:
            began = time.monotonic()
            ran = work.run(command, scene.project, 1)
        pid = int(pidfile.read_text("utf-8"))
        self.addCleanup(self._kill, pid)
        self.assertLess(time.monotonic() - began, 10)
        stop.assert_called_once_with(mock.ANY)
        self.assertEqual((ran.code, ran.started, ran.lingers), (None, True, True))


class RewrittenTests(unittest.TestCase):
    def test_the_last_file_taken_out_takes_its_empty_folder_with_it(self):
        scene = Scene(self)
        scene.write("folder/note.txt", "A note.\n")
        scene.commit()
        tree = work.snapshot(scene.project, scene.where)
        made = work.rewritten(scene.project, scene.where, tree, {"folder/note.txt": None})
        self.assertEqual(work.paths(scene.project, scene.where, made), [])


class ElsewhereTests(unittest.TestCase):
    def test_a_git_dir_the_shell_exported_points_no_snapshot_or_command_at_another_repository(self):
        scene = shop(Scene(self))
        alone = work.snapshot(scene.project, scene.where)
        other = scene.outside / "elsewhere"
        other.mkdir()
        subprocess.run(["git", "init", "-q", str(other)], check=True, capture_output=True)
        exported = {"GIT_DIR": str(other / ".git"), "GIT_WORK_TREE": str(other), "GIT_INDEX_FILE": str(other / "x")}
        with mock.patch.dict(os.environ, exported):
            self.assertEqual(work.root(str(scene.project)), scene.project)
            self.assertEqual(work.snapshot(scene.project, scene.where), alone)  # the same work as with none exported
            code, said = scene.by_hand("status")
        self.assertEqual(code, 0, said)  # never «not a git repository» for a folder in one


class SnapshotIndexTests(unittest.TestCase):
    def test_snapshot_clears_assume_unchanged_and_skip_worktree_so_work_counts(self):
        scene = Scene(self)
        scene.write("a.py", "one\n")
        scene.write("b.py", "one\n")
        scene.commit()
        before = work.snapshot(scene.project, scene.where)
        scene.git("update-index", "--assume-unchanged", "a.py")
        scene.git("update-index", "--skip-worktree", "b.py")
        scene.write("a.py", "two\n")
        scene.write("b.py", "two\n")
        after = work.snapshot(scene.project, scene.where)
        self.assertEqual(work.changed(scene.project, scene.where, before, after), ["a.py", "b.py"])


class BlankRoadsTests(unittest.TestCase):
    def test_blank_fails_where_batch_header_is_not_plain(self):
        scene = Scene(self)
        scene.write("shop.py", "hello\n")
        tree = work.snapshot(scene.project, scene.where)
        real_git = work.git

        def fake(cwd, *args, **kwargs):
            if "cat-file" in args and "--batch" in args and "--batch-check" not in args:
                return "not-a-header\n"
            return real_git(cwd, *args, **kwargs)

        with mock.patch.object(work, "git", side_effect=fake):
            with self.assertRaises(work.GitFailed):
                work.blank(scene.project, scene.where, tree, ["shop.py"])


if __name__ == "__main__":
    unittest.main()
