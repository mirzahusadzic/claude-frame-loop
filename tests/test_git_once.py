"""Git asked once for each answer an event needs: the work, the pieces and what the person reads stay byte for byte
as the code before made them from the records of tests/records, held to the golden files of tests/git-once, made
with `python3 tests/test_git_once.py --write`; each answer the event's own batch reader makes is git's own, byte for
byte; and the git processes of each event, counted, stay few and do not grow with the chain."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import launch
from scene import Scene
from test_records import SESSION, Installed

from frameloop import claims, hooks, machine, piece, words, work

HERE = Path(__file__).resolve().parent
GOLDEN = HERE / "git-once"
RECORDS = ("main-left", "now", "made-by-main")
RUN = HERE.parent / "hooks" / "run.sh"


def _plain(value):
    """A value as JSON holds it: tuples as lists, a key that is a tuple as its parts joined, sets sorted."""
    if isinstance(value, dict):
        return {(" ".join(key) if isinstance(key, tuple) else str(key)): _plain(each) for key, each in value.items()}
    if isinstance(value, (set, frozenset)):
        return sorted(_plain(each) for each in value)
    if isinstance(value, (list, tuple)):
        return [_plain(each) for each in value]
    return value


def timeless(block: str) -> str:
    """A block with how long its check took, in its head, said as 0 s: the clock's, not the work's."""
    head, *rest = block.split("\n")
    took = re.compile(r"\d+ m \d+ s|\d+ m|\d+ s")
    head = words.SEP.join("0 s" if took.fullmatch(each) else each for each in head.split(words.SEP))
    return "\n".join([head, *rest])


def runs(owners):
    """Owners by path as runs of (owner, count), or as they are where a path is not followed: one line each."""
    if owners is None:
        return None
    found = {}
    for path, tags in sorted(owners.items()):
        if not isinstance(tags, list):
            found[path] = tags
            continue
        found[path] = []
        for tag in tags:
            if found[path] and found[path][-1][0] == tag:
                found[path][-1][1] += 1
            else:
                found[path].append([tag, 1])
    return found


def gathered(test, name: str) -> dict:
    """Everything the chain and the pieces give of one record, as public functions give it, then what the person
    reads: the status, the band's line, and the block a turn's end with nothing changed tells."""
    record = Installed(test, name)
    project, where = record.project, record.where
    held = work.chain(project, where)
    tree = claims.load(project)
    found: dict = {
        "chain": [[snap.commit, snap.tree, snap.kind, list(snap.done), _plain(snap.addresses)] for snap in held.snaps],
        "owners": [runs(piece.owners_of(project, where, held, n)) for n in range(len(held.snaps))],
        "owners now": runs(piece.owners_at(project, where, held.snaps[-1].tree)) if held.snaps else None,
        "pieces": {},
    }

    def turn_paths(n: int) -> list:
        return piece.turn_paths(project, where, held, held.snaps[n].began, held.snaps[n].tree, n)

    def step(at: int, n: int, own, cid: str) -> list:
        try:
            return list(piece.own_step(project, where, held, at, n, own, frozenset({cid})))
        except work.GitFailed:  # as the code before failed it, so the mended code fails it too
            return ["GitFailed"]

    if held.snaps:
        head = held.snaps[-1].tree
        every = work.paths(project, where, head)
        found["work"] = {
            "paths": every,
            "blank": sorted(work.blank(project, where, head, every)),
            "changes": {place: work.changes(project, where, held, 0, place) for place in sorted(tree.frames)},
            "entries": work.entries(project, where, head, every),
            "trees": work.trees(project, where, head, ["", *sorted(tree.frames), *every]),
        }
    for (place, cid), each in sorted(piece.of(tree).items()):
        prints = piece.footprint(project, where, held, cid)
        dones = []
        for n in (n for n, snap in enumerate(held.snaps) if cid in snap.done):
            snap, owners = held.snaps[n], piece.owners_of(project, where, held, n)
            upto = sorted({path for turn in piece.turns(held, cid) if turn <= n for path in turn_paths(turn)})
            dones.append(
                {
                    "at": n,
                    "kept": dict(snap.addresses).get(cid),
                    "paths": upto,
                    "address": piece.address(project, where, snap.tree, place, each, upto, owners),
                    "earlier": piece.legacy_address(project, where, snap.tree, place, each, upto, owners),
                    "whole": piece.address(project, where, snap.tree, place, each, prints, owners),
                    "whole earlier": piece.legacy_address(project, where, snap.tree, place, each, prints, owners),
                }
            )
        own = piece.own_paths(project, where, held, cid, held.snaps[-1].tree) if held.snaps else None
        steps = [
            [n, *step(at, n, own, cid)]
            for n in piece.turns(held, cid)
            for at in [piece.adopted_base(held, cid, n)]
            if at is not None and own is not None
        ]
        found["pieces"][f"{place} {cid}"] = {
            "words": each["words"],
            "footprint": prints,
            "own": _plain(own),
            "steps": steps,
            "now": piece.address_now(project, where, held, held.snaps[-1].tree, place, each, prints)
            if held.snaps
            else None,
            "dones": dones,
        }
    seen = hooks.see(project)
    found["standing"] = {f"{place} {key}": _plain(each) for (place, key), each in sorted(seen.shown.items())}
    found["rows"] = {f"{place} {key}": _plain(each) for (place, key), each in sorted(seen.pieces.items())}
    found["status"] = record.status()
    found["line"] = record.line()
    record.prompt("Nothing more.")
    found["block"] = timeless(record.turn())
    plain = json.loads(json.dumps(found, ensure_ascii=False, sort_keys=True).replace(str(record.outside), "<outside>"))
    plain["owners"] = [digested(each) for each in plain["owners"]]  # the bulk of a record: each snapshot by its digest
    return plain


def digested(owners) -> str:
    """The owners of every line at one snapshot as one digest, equal only where they are equal whole."""
    return hashlib.sha256(json.dumps(owners, sort_keys=True).encode("ascii")).hexdigest()


def golden(name: str) -> Path:
    return GOLDEN / f"{name}.json"


class GoldenTests(unittest.TestCase):
    """Each record read with the code as it stands gives what the code before the mend gave, byte for byte."""

    def test_each_record_gives_what_the_code_before_gave(self):
        for name in RECORDS:
            with self.subTest(name):
                said = json.dumps(gathered(self, name), ensure_ascii=False, sort_keys=True, indent=1) + "\n"
                self.assertEqual(said, golden(name).read_text("utf-8"))


def spawned(cwd, *args, more=None, given=None):
    """git's own answer, from a process of its own, as `work.git` gave every answer before the batch reader."""
    code, out = work._spawn(
        ["git", *args], Path(cwd), work.GIT_SECONDS, work._git_env(more), None if given is None else given.encode()
    )
    return out.decode("utf-8", "surrogateescape") if code == 0 else None


class SeedTests(unittest.TestCase):
    """What a record gives does not hang on the order a set comes in: the golden check holds in a process of another
    hash seed, as it does in this one, so the work of several pieces is read in the same order every time."""

    def test_the_golden_records_hold_under_a_hash_seed_that_once_reordered_a_tasks_steps(self):
        env = {**os.environ, "PYTHONHASHSEED": "11"}  # one that read two pieces' steps of one turn the other way
        env.pop("FRAME_LOOP_TIER", None)
        argv = [sys.executable, "-B", str(HERE / "test_git_once.py"), "GoldenTests"]
        done = subprocess.run(argv, capture_output=True, text=True, encoding="utf-8", env=env, cwd=HERE.parent)
        self.assertEqual(done.returncode, 0, done.stderr[-2000:])


class ServedTests(unittest.TestCase):
    """Each question the event's batch reader answers gets git's own answer, byte for byte, with no git started; the
    questions git reads its own way are left to it."""

    def setUp(self):
        work.forget()
        self.addCleanup(work.forget)
        self.scene = Scene(self)
        self.project = self.scene.project
        x, y = self.blob("x\n"), self.blob("y\n")
        self.x, self.y = x, y
        sub = self.tree({"c": ("100644", x), "e": ("100644", y)})
        inner = self.tree({"b": ("040000", sub), "d": ("100644", y)})
        lost = "1" * 40  # a submodule's commit, which this store never holds
        self.t = self.tree(
            {
                "a": ("040000", inner),
                "a.txt": ("100644", x),
                "A": ("100644", y),
                "a-b": ("100644", x),
                "sp ace": ("100755", x),
                "l": ("120000", x),
                "g": ("160000", lost),
                "\udcff\udcfe": ("100644", x),
                "zé": ("100644", y),
            }
        )
        self.u = self.tree(  # file and folder swapped, a mode, a link, a name not UTF-8, and no submodule
            {
                "a": ("100644", x),
                "a.txt": ("040000", sub),
                "A": ("100755", y),
                "a-b": ("100644", x),
                "sp ace": ("100755", y),
                "l": ("100644", x),
                "\udcff\udcfe": ("100644", y),
            }
        )
        self.v = self.tree({**{"a": ("040000", inner)}, "g": ("160000", "2" * 40)})
        self.addCleanup(mock.patch.stopall)
        self.spawns = mock.patch.object(work, "_spawn", wraps=work._spawn).start()

    def blob(self, text: str) -> str:
        return spawned(self.project, "hash-object", "-w", "--stdin", given=text).strip()

    def tree(self, entries: dict) -> str:
        kinds = {"040000": "tree", "160000": "commit"}
        given = "".join(
            f"{mode} {kinds.get(mode, 'blob')} {oid}\t{name}\0" for name, (mode, oid) in sorted(entries.items())
        )
        code, out = work._spawn(
            ["git", "mktree", "-z", "--missing"],
            self.project,
            work.GIT_SECONDS,
            work._git_env(),
            given.encode("utf-8", "surrogateescape"),
        )
        self.assertEqual(code, 0)
        return out.decode().strip()

    def same(self, *args, given=None, served=True):
        """`work.git` answers as git itself does; where `served`, with no git started for it."""
        want = spawned(self.project, *args, given=given)
        self.spawns.reset_mock()
        said = work.git(self.project, *args, given=given)
        self.assertEqual(said, want, args)
        self.assertEqual(self.spawns.call_count, 0 if served else 1, args)
        self.spawns.reset_mock()
        self.assertEqual(work.git(self.project, *args, given=given), want, args)  # kept, or asked again where it failed
        self.assertEqual(self.spawns.call_count, 1 if not served and want is None else 0, args)

    def test_a_trees_listings_are_gits_own(self):
        for tree in (self.t, self.u, self.v):
            self.same("ls-tree", "-z", tree)
            self.same("ls-tree", "-r", "-z", tree)
            self.same("ls-tree", "-r", "-z", "--name-only", tree)
            self.same("ls-tree", "-r", "-t", "-z", tree)
        commit = spawned(self.project, "commit-tree", self.t, "-m", "made up").strip()
        for not_a_tree in (commit, "3" * 40):  # a commit git reads through to its tree, and no object at all
            self.same("ls-tree", "-z", not_a_tree, served=False)

    def test_a_question_that_is_no_function_of_object_ids_alone_is_never_kept(self):
        for args, given in (
            (("hash-object", "--stdin"), "made up\n"),
            (("cat-file", "--batch-check"), "HEAD\n"),
            (("rev-parse", "--git-path", "objects"), None),
        ):
            self.assertIsNone(work._pure(self.project, args, None, given))
            work.git(self.project, *args, given=given)
        self.assertEqual(work._KEPT, {})

    def test_a_trees_entries_by_path_are_gits_own_and_a_folder_asked_with_a_path_below_it_is_gits_to_answer(self):
        for paths in (
            ["a"],
            ["a/b"],
            ["a/b/c", "a/d"],
            ["A", "a.txt", "a-b", "sp ace", "l", "g", "\udcff\udcfe", "zé"],
            ["g/x", "l/x", "a.txt/x", "nope", "a/b/nope"],
            ["zé", "A", "A"],
        ):
            for deep in ((), ("-r",)):
                self.same("--literal-pathspecs", "ls-tree", *deep, "-z", self.t, "--", *paths)
        self.same("--literal-pathspecs", "ls-tree", "-r", "-z", self.t, "--", "a", "a/b")
        for git_own in (["a", "a/b"], ["a/b", "a"], ["./a"], ["a/"], ["../x"]):
            self.same("--literal-pathspecs", "ls-tree", "-z", self.t, "--", *git_own, served=False)

    def test_the_difference_of_two_trees_is_gits_own_and_a_submodules_is_gits_to_tell(self):
        plain = self.tree({"a": ("040000", self.tree({"b": ("100644", self.x)})), "c": ("100644", self.y)})
        for before, after in ((self.u, plain), (plain, self.u), (self.t, self.t)):
            self.same("diff-tree", "-r", "-z", "--name-only", "--no-renames", before, after)
        for before, after in ((self.u, self.t), (self.t, self.u), (self.t, self.v), (self.v, self.u), (plain, self.t)):
            self.same("diff-tree", "-r", "-z", "--name-only", "--no-renames", before, after, served=False)

    def test_each_object_lookup_is_gits_own(self):
        for name in (f"{self.t}:a.txt", f"{self.t}:a", f"{self.t}:sp ace", f"{self.t}:\udcff\udcfe", self.x):
            for asked in ("-s", "-e", "blob"):
                self.same("cat-file", asked, name)
        for missing in (f"{self.t}:nope", f"{self.t}^{{commit}}", "3" * 40):
            for asked in ("-s", "-e", "blob"):
                self.same("cat-file", asked, missing)
        self.same("cat-file", "-s", f"{self.t}:g", served=False)  # a submodule's path: git reads it its own way
        commit = spawned(self.project, "commit-tree", self.t, "-m", "made up").strip()
        self.same("cat-file", "-e", f"{commit}^{{commit}}")
        for whole in ("--batch", "--batch-check"):
            self.same("cat-file", whole, given=f"{self.x}\n{'3' * 40}\n{self.t}\n{self.y}\n")

    def test_an_object_written_after_the_reader_began_is_read(self):
        self.same("cat-file", "blob", self.x)
        later = self.blob("written later\n")
        self.same("cat-file", "blob", later)

    def test_a_batch_answer_that_found_an_object_missing_is_not_kept(self):
        text = "written within the event\n"
        oid = spawned(self.project, "hash-object", "--stdin", given=text).strip()  # its id, not yet written
        for whole in ("--batch", "--batch-check"):
            with self.subTest(whole):
                self.assertIn(" missing\n", work.git(self.project, "cat-file", whole, given=f"{self.x}\n{oid}\n"))
        self.blob(text)  # the event writes it
        for whole in ("--batch", "--batch-check"):
            with self.subTest(whole):
                self.same("cat-file", whole, given=f"{self.x}\n{oid}\n")

    def test_a_reader_that_ended_or_gives_no_answer_leaves_each_question_to_git(self):
        with mock.patch.object(work, "BATCH_CHECK", ("cat-file", "--no-such-option")):
            self.same("cat-file", "-s", f"{self.t}:a.txt", served=False)
        work.forget()
        with mock.patch.object(work, "BATCH", ("hash-object", "--stdin")):  # reads to the end, and never answers
            reader = work._Reader(self.project, work._git_env(), work.BATCH)
            with mock.patch.object(work, "GIT_SECONDS", 0.1):
                with self.assertRaises(work._Unserved):
                    reader.ask([self.x])
            self.assertIsNone(reader.child)  # stopped, and asked no more
            with self.assertRaises(work._Unserved):
                reader.ask([self.x])
            work._READERS[(str(self.project), (), "batch")] = reader
            self.same("cat-file", "blob", self.x, served=False)

    def literal_tree(self, raw: bytes) -> str:
        """A tree object of any bytes, as git would never write one."""
        code, out = work._spawn(
            ["git", "hash-object", "-t", "tree", "--literally", "-w", "--stdin"],
            self.project,
            work.GIT_SECONDS,
            work._git_env(),
            raw,
        )
        self.assertEqual(code, 0)
        return out.decode().strip()

    def test_a_tree_git_would_not_write_and_a_tag_are_gits_own_to_read(self):
        x = bytes.fromhex(self.x)
        for raw in (
            b"100664 f\0" + x,  # a mode git reads as another
            b"100644 b\0" + x + b"100644 a\0" + x,  # out of git's order
            b"100644 a\0" + x[:5],  # cut short
        ):
            tree = self.literal_tree(raw)
            self.same("ls-tree", "-z", tree, served=False)
        tag = spawned(
            self.project,
            "mktag",
            given=f"object {self.x}\ntype blob\ntag made-up\ntagger A <a@example.invalid> 0 +0000\n\nMade up.\n",
        ).strip()
        self.same("cat-file", "-s", tag)
        self.same("cat-file", "blob", tag, served=False)  # git reads a tag through to what it names

    def test_a_reader_is_refused_a_name_it_cannot_ask_and_every_broken_reader_leaves_git_to_answer(self):
        reader = work._Reader(self.project, work._git_env(), work.BATCH_CHECK)
        self.addCleanup(reader.close)
        for name in ("\ud800", f"{self.t}:a\nb", ""):
            with self.assertRaises(work._Unserved):
                reader.ask([name])
        self.assertEqual(reader.ask([self.x])[0][:3], (self.x, "blob", 2))  # still asked
        reader.child.kill()
        reader.child.wait()
        with self.assertRaises(work._Unserved):  # it has ended: no answer comes
            reader.ask([self.x])
        with mock.patch.object(work.host, "program", side_effect=OSError()):
            unstarted = work._Reader(self.project, work._git_env(), work.BATCH_CHECK)
        with self.assertRaises(work._Unserved):
            unstarted.ask([self.x])
        other = work._Reader(self.project, work._git_env(), ("version",))  # an answer in no batch's form
        with self.assertRaises(work._Unserved):
            other.ask([self.x])
        self.assertIsNone(other.child)
        half = ("-c", "alias.half=!f() { read name; printf '%s blob 10\\nabc' \"$name\"; }; f", "half")
        with mock.patch.object(work, "BATCH", half):  # a header, and its object's bytes cut short
            cut = work._Reader(self.project, work._git_env(), work.BATCH)
        with self.assertRaises(work._Unserved):
            cut.ask([self.x])

    def test_a_reader_that_does_not_end_when_its_input_closes_is_stopped(self):
        stubborn = work._Reader(self.project, work._git_env(), ("-c", "alias.wait=!sleep 30", "wait"))
        child = stubborn.child
        stubborn.close()
        self.assertIsNotNone(child.poll())
        stubborn.close()  # once closed, closing again does nothing

    def test_the_oldest_reader_is_closed_past_the_bound(self):
        with mock.patch.object(work, "READERS", 1):
            self.same("cat-file", "-s", self.x)
            (first,) = [reader.child for reader in work._READERS.values()]
            self.same("cat-file", "blob", self.x)
            self.assertEqual(len(work._READERS), 1)
            self.assertIsNotNone(first.poll())

    def test_a_new_event_lets_go_of_what_the_last_one_kept(self):
        self.same("cat-file", "blob", self.x)
        children = [reader.child for reader in work._READERS.values()]
        self.assertTrue(children)
        work.root(str(self.project))
        self.assertEqual((work._KEPT, work._READERS, work._TREES), ({}, {}, {}))
        self.assertTrue(all(child.poll() is not None for child in children))  # each reader ended with its event


class BlankTests(unittest.TestCase):
    """A blank file is read for its size by the batch check, and a check that answers out of its form fails."""

    def test_a_path_with_no_plain_file_reads_no_size_and_a_check_out_of_form_fails(self):
        scene = Scene(self)
        scene.write("shop.py", "\n")
        os.symlink("shop.py", scene.project / "link")
        tree = work.snapshot(scene.project, scene.where)
        self.assertEqual(work.blank(scene.project, scene.where, tree, ["link"]), set())
        self.assertEqual(work.blank(scene.project, scene.where, tree, ["link", "shop.py"]), {"shop.py"})
        real = work.git

        def short(cwd, *args, **more):
            return "" if "--batch-check" in args else real(cwd, *args, **more)

        with mock.patch.object(work, "git", side_effect=short):
            with self.assertRaises(work.GitFailed):
                work.blank(scene.project, scene.where, tree, ["shop.py"])

    def test_no_path_asked_reaches_gits_command_line_where_git_itself_answers(self):
        scene = Scene(self)
        paths = [f"pkg/file_{n:03}.py" for n in range(40)]
        for path in paths:
            scene.write(path, " \n" if path.endswith("0.py") else "value = 1\n")
        tree = work.snapshot(scene.project, scene.where)
        work.forget()
        self.addCleanup(work.forget)
        refused = ("cat-file", "--no-such-option")  # no batch reader answers: git itself answers each question
        with mock.patch.object(work, "BATCH", refused), mock.patch.object(work, "BATCH_CHECK", refused):
            with mock.patch.object(work, "_spawn", wraps=work._spawn) as spawn:
                found = work.blank(scene.project, scene.where, tree, paths)
        self.assertEqual(found, {path for path in paths if path.endswith("0.py")})
        given = {arg for call in spawn.call_args_list for arg in call.args[0]}
        self.assertEqual(given & set(paths), set())  # however many paths, the command line holds none of them


class ChainTests(unittest.TestCase):
    """The chain is walked once an event for one head, and again for a head that moved."""

    def test_the_chain_is_walked_once_for_a_head_and_again_once_it_moves(self):
        scene = Scene(self)
        scene.write("shop.py")
        scene.hook("UserPromptSubmit", prompt="Made up.")
        work.root(str(scene.project))  # an event begins
        logs = lambda spawn: sum(1 for call in spawn.call_args_list if "log" in call.args[0])  # noqa: E731
        with mock.patch.object(work, "_spawn", wraps=work._spawn) as spawn:
            first = work.chain(scene.project, scene.where)
            self.assertEqual(work.chain(scene.project, scene.where), first)
            self.assertEqual(logs(spawn), 1)
            first.snaps.append("made up")  # what a caller does with its copy is its own
            self.assertEqual(len(work.chain(scene.project, scene.where).snaps), 1)
            tree = work.snapshot(scene.project, scene.where)
            moved = work.mark(scene.project, scene.where, tree, "turn", scene.session)
            machine.write_whole(scene.where / machine.SNAPSHOTS, moved + "\n")
            self.assertEqual([snap.commit for snap in work.chain(scene.project, scene.where).snaps][-1], moved)
            self.assertEqual(logs(spawn), 2)


@unittest.skipIf(os.name == "nt", "the counting stand-in for git is a POSIX shell script")
class CountTests(unittest.TestCase):
    """The git processes each event starts on made-by-main, through the hooks' own launcher, counted by a stand-in
    for git first on the PATH that notes each process and runs the real git: few, and as few after more turns."""

    CEILINGS = {"start": 16, "prompt": 16, "nothing changed": 20, "one file changed": 24}

    def setUp(self):
        self.record = Installed(self, "made-by-main")
        real = shutil.which("git")
        held = tempfile.TemporaryDirectory(prefix="counted-git-")
        self.addCleanup(held.cleanup)
        folder = Path(held.name)
        self.counted = folder / "counted"
        stand_in = folder / "git"
        stand_in.write_text(f"#!/bin/sh\nprintf '%s\\n' \"$*\" >> '{self.counted}'\nexec '{real}' \"$@\"\n", "utf-8")
        stand_in.chmod(0o755)
        self.env = {**os.environ, "PATH": f"{folder}{os.pathsep}{os.environ['PATH']}"}

    def event(self, name: str, **more) -> list:
        """Each git process one hook event started, by its arguments."""
        self.counted.write_text("", "utf-8")
        # a session of its own, so these hooks leave nothing under the records' session for a later test to read
        payload = {"hook_event_name": name, "cwd": str(self.record.project), "session_id": f"{SESSION}-counted", **more}
        done = launch.run(RUN, input=json.dumps(payload), capture_output=True, text=True, env=self.env)
        self.assertEqual(done.returncode, 0, done.stderr)
        return self.counted.read_text("utf-8").splitlines()

    def events(self, tag: str) -> dict:
        found = {
            "start": self.event("SessionStart", source="startup"),
            "prompt": self.event("UserPromptSubmit", prompt="Go on with the clock."),
            "nothing changed": self.event("Stop", stop_hook_active=False),
        }
        self.event("UserPromptSubmit", prompt="And a note.")
        (self.record.project / f"note-{tag}.md").write_text("A note outside any piece.\n", "utf-8")
        found["one file changed"] = self.event("Stop", stop_hook_active=False)
        return found

    def test_each_event_starts_few_git_processes_and_no_more_as_the_chain_grows(self):
        first = self.events("first")
        for name, ceiling in self.CEILINGS.items():
            self.assertLessEqual(len(first[name]), ceiling, "\n".join([name, *first[name]]))
        for n in range(10):
            self.event("UserPromptSubmit", prompt=f"More, {n}.")
            self.event("Stop", stop_hook_active=False)
        later = self.events("later")
        for name in self.CEILINGS:
            self.assertLessEqual(abs(len(later[name]) - len(first[name])), 2, "\n".join([name, *later[name]]))


def write() -> None:
    class Writer(unittest.TestCase):
        def runTest(self):
            for name in RECORDS:
                said = json.dumps(gathered(self, name), ensure_ascii=False, sort_keys=True, indent=1) + "\n"
                golden(name).write_text(said, "utf-8")

    result = unittest.TextTestRunner().run(Writer())
    sys.exit(0 if result.wasSuccessful() else 1)


if __name__ == "__main__":
    if sys.argv[1:] == ["--write"]:
        write()
    else:
        unittest.main()
