"""The snapshot keeps an index of its own between events, but only while the watch vouches for its bytes."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import hashlib
import os
import subprocess
import time
import unittest
from pathlib import Path
from unittest import mock

from scene import Scene

from frameloop import machine, watch, work


class KeptIndexTests(unittest.TestCase):
    def kept(self, scene):
        work.forget()
        return work.snapshot(scene.project, scene.where)

    def fresh(self, scene):
        work.forget()
        return work.snapshot(scene.project, scene.where.with_name(f"{scene.where.name}-fresh"))

    def assert_vouched(self, scene):
        raw = machine.mine(scene.where, machine.INDEX, machine.RECORD_BYTES)
        self.assertTrue(watch.own(scene.where, machine.INDEX, raw, strict=True))

    def test_a_kept_index_is_used_again_and_each_snapshot_matches_a_fresh_one(self):
        scene = Scene(self)
        scene.write("left.py", "left\n")
        scene.write("gone.py", "gone\n")
        scene.commit()
        watch.look(scene.where, scene.project, "UserPromptSubmit", scene.session)

        first = self.kept(scene)
        self.assertEqual(first, self.fresh(scene))
        kept = scene.where / machine.INDEX
        self.assertTrue(kept.is_file())
        self.assert_vouched(scene)

        scene.write("left.py", "rght\n")
        (scene.project / "gone.py").unlink()
        scene.write("new.py", "new!\n")
        scene.write("cache/old.txt", "old\n")
        person = scene.project / ".git" / "index"
        before = person.read_bytes()
        real_copy = work.shutil.copy2
        real_stat = work.shutil.copystat
        with (
            mock.patch.object(work.shutil, "copy2", wraps=real_copy) as copied,
            mock.patch.object(work.shutil, "copystat", wraps=real_stat) as again,
        ):
            second = self.kept(scene)
        self.assertEqual(copied.call_args_list, [])
        self.assertEqual([Path(call.args[0]).resolve() for call in again.call_args_list], [kept.resolve()])
        self.assertEqual(second, self.fresh(scene))
        self.assertEqual(person.read_bytes(), before)
        self.assert_vouched(scene)

        scene.write(".gitignore", "cache/\n")
        scene.git("add", ".gitignore")
        scene.git("commit", "-q", "-m", "Ignore cache")
        before = person.read_bytes()
        third = self.kept(scene)
        self.assertEqual(third, self.fresh(scene))
        self.assertNotIn("cache/old.txt", scene.snapped("ls-tree", "-r", "--name-only", third).split())
        self.assertEqual(person.read_bytes(), before)
        self.assert_vouched(scene)

        scene.write("cache/kept.txt", "kept\n")
        scene.git("add", "--force", "cache/kept.txt")
        scene.git("commit", "-q", "-m", "Keep one ignored file")
        fourth = self.kept(scene)
        self.assertEqual(fourth, self.fresh(scene))
        self.assertIn("cache/kept.txt", scene.snapped("ls-tree", "-r", "--name-only", fourth).split())
        self.assert_vouched(scene)

    def test_an_index_another_hand_wrote_is_never_used(self):
        scene = Scene(self)
        scene.write("left.py", "left\n")
        scene.write("right.py", "rght\n")
        scene.commit()
        watch.look(scene.where, scene.project, "UserPromptSubmit", scene.session)
        tree = self.kept(scene)
        kept = scene.where / machine.INDEX

        raw = kept.read_bytes()
        marker = b"left.py\0"
        oid_at = raw.index(marker) - 2
        right = bytes.fromhex(scene.git("rev-parse", ":right.py").strip())
        oid_at -= len(right)
        self.assertEqual(int.from_bytes(raw[4:8], "big"), 2)
        end = 12
        for _ in range(int.from_bytes(raw[8:12], "big")):
            fixed = 40 + len(right) + 2
            flags = int.from_bytes(raw[end + 40 + len(right) : end + 42 + len(right)], "big")
            if flags & 0x4000:
                fixed += 2
            end += (fixed + (flags & 0xFFF) + 8) & ~7
        body = bytearray(raw[:end])  # no cached tree, so the altered object ids are what write-tree reads
        body[oid_at : oid_at + len(right)] = right
        algorithm = "sha1" if len(right) == 20 else "sha256"
        forged = bytes(body) + hashlib.new(algorithm, body).digest()

        forged_index = scene.project.parent / "forged-index"
        forged_index.write_bytes(forged)
        env = {**os.environ, **work.store(scene.project, scene.where), "GIT_INDEX_FILE": str(forged_index)}
        forged_tree = subprocess.run(
            ["git", "write-tree"], cwd=scene.project, env=env, check=True, capture_output=True, text=True
        ).stdout.strip()
        self.assertNotEqual(forged_tree, tree)
        self.assertFalse(watch.own(scene.where, machine.INDEX, forged, strict=True))

        kept.write_bytes(forged)
        real = Path(scene.git("rev-parse", "--git-path", "index").strip())
        real = (real if real.is_absolute() else scene.project / real).resolve()
        real_copy = work.shutil.copy2
        with mock.patch.object(work.shutil, "copy2", wraps=real_copy) as copied:
            after = self.kept(scene)
        self.assertEqual([Path(call.args[0]).resolve() for call in copied.call_args_list], [real])
        self.assertEqual(after, self.fresh(scene))
        self.assert_vouched(scene)

    def test_a_kept_index_gone_empty_or_cut_short_is_rebuilt(self):
        for state in ("gone", "empty", "cut"):
            with self.subTest(state=state):
                scene = Scene(self)
                scene.write("left.py", "left\n")
                scene.write("gone.py", "gone\n")
                scene.commit()
                watch.look(scene.where, scene.project, "UserPromptSubmit", scene.session)
                self.kept(scene)
                kept = scene.where / machine.INDEX
                raw = kept.read_bytes()
                if state == "gone":
                    kept.unlink()
                elif state == "empty":
                    kept.write_bytes(b"")
                else:
                    kept.write_bytes(raw[:64])

                scene.write("left.py", "rght\n")
                (scene.project / "gone.py").unlink()
                scene.write("new.py", "new!\n")
                tree = self.kept(scene)
                self.assertEqual(tree, self.fresh(scene))
                self.assertTrue(kept.is_file())
                self.assert_vouched(scene)

    def test_a_staged_file_a_rule_ignores_since_is_dropped_though_it_changed(self):
        scene = Scene(self)
        scene.write("left.py", "left\n")
        scene.commit()
        scene.write("cache/old.txt", "old\n")
        watch.look(scene.where, scene.project, "UserPromptSubmit", scene.session)
        self.assertIn("cache/old.txt", scene.snapped("ls-tree", "-r", "--name-only", self.kept(scene)).split())

        scene.write("cache/old.txt", "new\n")  # changed since the kept index staged it, so git would not unstage it
        scene.write(".gitignore", "cache/\n")
        scene.git("add", ".gitignore")
        scene.git("commit", "-q", "-m", "Ignore cache")
        tree = self.kept(scene)
        self.assertEqual(tree, self.fresh(scene))
        self.assertNotIn("cache/old.txt", scene.snapped("ls-tree", "-r", "--name-only", tree).split())
        self.assert_vouched(scene)

    def test_a_tool_cache_an_older_release_staged_is_dropped_though_it_changed(self):
        scene = Scene(self)
        scene.write("left.py", "left\n")
        scene.commit()
        scene.write(".ruff_cache/.gitignore", "*\n")
        scene.write(".ruff_cache/0.17.4/entry", "first\n")
        watch.look(scene.where, scene.project, "UserPromptSubmit", scene.session)
        with mock.patch.object(work, "_tools_cache", return_value=False):  # as 0.3.1 kept it: hidden work, staged
            first = self.kept(scene)
        self.assertIn(".ruff_cache/0.17.4/entry", scene.snapped("ls-tree", "-r", "--name-only", first).split())

        scene.write(".ruff_cache/0.17.4/entry", "rewritten\n")  # the tool wrote its cache again since
        tree = self.kept(scene)
        self.assertEqual(tree, self.fresh(scene))
        names = scene.snapped("ls-tree", "-r", "--name-only", tree).split()
        self.assertEqual([name for name in names if name.startswith(".ruff_cache/")], [])
        self.assert_vouched(scene)

    def test_a_changed_file_dropped_from_the_kept_index_is_left_as_it_was(self):
        scene = Scene(self)
        scene.write("left.py", "left\n")
        scene.commit()
        scene.write("cache/old.txt", "old\n")
        scene.write(".ruff_cache/.gitignore", "*\n")
        scene.write(".ruff_cache/0.17.4/entry", "first\n")
        watch.look(scene.where, scene.project, "UserPromptSubmit", scene.session)
        with mock.patch.object(work, "_tools_cache", return_value=False):
            self.kept(scene)

        scene.write("cache/old.txt", "new\n")
        scene.write(".ruff_cache/0.17.4/entry", "rewritten\n")
        scene.write(".gitignore", "cache/\n")
        scene.git("add", ".gitignore")
        scene.git("commit", "-q", "-m", "Ignore cache")
        person = scene.project / ".git" / "index"
        before = person.read_bytes()
        tree = self.kept(scene)  # both leave the kept index, forced
        names = scene.snapped("ls-tree", "-r", "--name-only", tree).split()
        self.assertNotIn("cache/old.txt", names)
        self.assertNotIn(".ruff_cache/0.17.4/entry", names)
        self.assertEqual(person.read_bytes(), before)  # the person's index is never the one dropped from
        self.assertEqual((scene.project / "cache" / "old.txt").read_text(), "new\n")  # and no file goes with it
        self.assertEqual((scene.project / ".ruff_cache" / "0.17.4" / "entry").read_text(), "rewritten\n")

    def test_a_snapshot_made_under_the_watchs_lock_never_waits_for_it(self):
        scene = Scene(self)
        scene.write("left.py", "left\n")
        scene.commit()
        watch.look(scene.where, scene.project, "UserPromptSubmit", scene.session)
        first = self.kept(scene)
        with machine._locked(scene.where), mock.patch.object(machine, "time", wraps=time) as clock:
            scene.write("left.py", "rght\n")
            second = self.kept(scene)
        clock.sleep.assert_not_called()  # an approval holds the lock as it reads which plans are finished
        self.assertNotEqual(first, second)
        self.assertEqual(second, self.fresh(scene))  # whole, its index let go
        self.assert_vouched(scene)

    def test_the_kept_index_is_moved_whole_on_windows(self):
        scene = Scene(self)
        scene.write("left.py", "left\n")
        scene.commit()
        watch.look(scene.where, scene.project, "UserPromptSubmit", scene.session)
        self.kept(scene)
        where = scene.where
        kept = where / machine.INDEX
        candidate = kept.with_name("candidate")
        candidate.write_bytes(kept.read_bytes())

        def direct(where, names, write=None, rows=(), optional=False):
            write()
            return True

        with (
            mock.patch.object(work.host, "WINDOWS", True),
            mock.patch.object(work.machine, "folders") as folders,
            mock.patch.object(work.machine, "mine", return_value=b""),
            mock.patch.object(work.host, "replace") as replace,
            mock.patch.object(work.watch, "kept", side_effect=direct),
        ):
            work._keep_index(where, candidate)
        folders.assert_called_once_with(where)
        replace.assert_called_once_with(candidate, kept)


if __name__ == "__main__":
    unittest.main()
