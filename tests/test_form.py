"""A frame file is checked for form as it is read, and one that is not in its form, or does not hang together, is left
out whole with one sentence saying why."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import errno
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import link
from scene import STEP, Scene, claim, frame, pair, under

from frameloop import claims, host, words

C = "Requests are counted per client and reset each day."
D = "Each count goes back to nought at midnight."
L = "Requests are counted for each client."
ROOT = ".frame/frame.json"


def shop(scene, top=None):
    scene.frame(top or frame("", [claim(C), claim(L, narrows=under("", C))]))
    return claims.load(scene.project)


def left(file, field, expect, value, names=()):
    """The sentence a frame file left out for a field not in its form says: the field, what it must be, what it got."""
    return words.unformed_file(file, claims.Unformed(field, expect, value, names))


class FormTests(unittest.TestCase):
    def test_a_file_swapped_for_a_link_after_it_is_looked_at_is_never_read(self):
        with tempfile.TemporaryDirectory() as folder:
            top, path = Path(folder), Path(folder) / "frame.json"
            path.write_text("{}\n", "utf-8")
            with mock.patch.object(claims.host, "open_read", side_effect=claims.host.NotPlain("link")):
                with self.assertRaises(claims.NotPlain):
                    claims.plain_bytes(top, path, 100)

    @unittest.skipIf(os.name == "nt", "Windows has no such sockets in a folder")
    def test_a_socket_where_the_frame_file_stood_is_named_as_one(self):
        with tempfile.TemporaryDirectory() as folder:
            held = os.open(folder, os.O_RDONLY)
            self.addCleanup(os.close, held)
            for number in (errno.ENXIO, errno.EOPNOTSUPP):  # as Linux and macOS refuse to open one
                with (
                    self.subTest(number),
                    mock.patch.object(host.os, "open", side_effect=OSError(number, "a socket")),
                    self.assertRaises(host.NotPlain) as refused,
                ):
                    host.open_read(Path("frame.json"), False, dir_fd=held)
                self.assertEqual(refused.exception.kind, "socket")

    def test_windows_frame_reads_keep_the_whole_path_form(self):
        with tempfile.TemporaryDirectory(dir=(Path(__file__).parent / ".work").resolve()) as folder:
            top, path = Path(folder), Path(folder) / "frame.json"
            path.write_text("plain\n", "utf-8")
            with (
                mock.patch.object(host, "WINDOWS", True),
                mock.patch.object(host, "_win_open", side_effect=lambda name, *_more: os.open(name, os.O_RDONLY)),
            ):
                self.assertEqual(claims.plain_bytes(top, path, 100), b"plain\n")

    def test_a_windows_read_refused_by_the_whole_path_says_what_it_met(self):
        with mock.patch.object(host, "WINDOWS", True):
            with mock.patch.object(claims, "plain_kind", return_value="link"):
                with self.assertRaises(claims.NotPlain) as found:
                    claims.plain_bytes(Path("/top"), Path("/top/frame.json"), 100)
            with (
                mock.patch.object(claims, "plain_kind", return_value=None),
                mock.patch.object(host, "open_read", side_effect=host.NotPlain("link")),
            ):
                with self.assertRaises(claims.NotPlain) as refused:
                    claims.plain_bytes(Path("/top"), Path("/top/frame.json"), 100)
        self.assertEqual((found.exception.args, refused.exception.args), (("link",), ("link",)))

    @unittest.skipIf(os.name == "nt", "a folder swap needs a link the POSIX test account can make")
    def test_a_folder_swapped_before_a_frame_read_is_not_followed(self):
        with tempfile.TemporaryDirectory(dir=(Path(__file__).parent / ".work").resolve()) as folder:
            top, outside = Path(folder) / "top", Path(folder) / "outside"
            (top / "one" / "two").mkdir(parents=True)
            (outside / "two").mkdir(parents=True)
            path = top / "one" / "two" / "frame.json"
            path.write_text("inside\n", "utf-8")
            (outside / "two" / "frame.json").write_text("behind\n", "utf-8")
            opened, switched = host.os.open, [False]

            def swap_then_open(name, flags, mode=0o777, *, dir_fd=None):
                if not switched[0] and not flags & os.O_DIRECTORY:
                    (top / "one").rename(top / "original")
                    (top / "one").symlink_to(outside, target_is_directory=True)
                    switched[0] = True
                if dir_fd is None:
                    return opened(name, flags, mode)
                return opened(name, flags, mode, dir_fd=dir_fd)

            with mock.patch.object(host.os, "open", side_effect=swap_then_open):
                self.assertEqual(claims.plain_bytes(top, path, 100), b"inside\n")

    def test_a_frame_in_its_form_is_taken_whole(self):
        tree = shop(Scene(self))
        self.assertEqual(tree.faults, {})
        self.assertEqual(sorted(tree.frames), [""])

    def test_each_other_way_a_file_does_not_hang_together_is_named(self):
        cases = {
            "not JSON": ("{", words.fault(words.AT_LINE, ROOT, reason=words.NOT_JSON, line=1)),
            "a key the form has not": (
                {**frame("", [claim(C)]), "scope": []},
                left(
                    ROOT,
                    words.FILE_ITSELF,
                    "keys",
                    {**frame("", [claim(C)]), "scope": []},
                    (("version", "place", "claims", "holds"), ("found",)),
                ),
            ),
            "words on two lines": (
                frame("", [claim("Requests are\ncounted.")]),
                left(ROOT, "claims[0].words", "line", "Requests are\ncounted."),
            ),
            "the same words twice": (frame("", [claim(C), claim(C)]), left(ROOT, "claims[1].words", "unique", C)),
            "a version to come": ({**frame("", [claim(C)]), "version": 3}, left(ROOT, "version", "version", 3)),
            "put to rest with no ground": (
                frame("", [claim(C, state="rest")]),
                left(ROOT, "claims[0].state", "closed", "rest"),
            ),
            "a row refused, which no plan writes": (
                frame("", [claim(C, state="refused", ground="Not this year.", whose="person")]),
                left(ROOT, "claims[0].state", "state", "refused"),
            ),
            "closed on a ground not the person's": (
                frame("", [claim(C, state="rest", ground="Done.", whose="agent")]),
                left(ROOT, "claims[0].whose", "whose", "agent"),
            ),
            "a place not where the file lies": (frame("auth", [claim(C)]), words.fault(words.MISPLACED, ROOT)),
            "a place spelled with a backslash": (frame("a\\b", [claim(C)]), left(ROOT, "place", "place", "a\\b")),
            "a place spelled with a dot": (frame("./a", [claim(C)]), left(ROOT, "place", "place", "./a")),
            "a row owned by its parts put with a piece": (
                frame("", [claim(C), claim(L, owner="parts", narrows=under("", C))]),
                words.fault(words.OWNER, ROOT, words=L, owner="parts"),
            ),
            "an openings list that holds any, which nothing writes": (
                {**frame("", [claim(C)]), "open": [{"claim": C}]},
                left(
                    ROOT,
                    words.FILE_ITSELF,
                    "keys",
                    {**frame("", [claim(C)]), "open": [{"claim": C}]},
                    (claims.KEYS, ("found",)),
                ),
            ),
            "a reversal with no lines": (
                frame("", [claim(C, step={**pair(C), "reversal": {**pair(C)["reversal"], "lines": []}})]),
                left(ROOT, "claims[0].step.reversal.lines", "lines", []),
            ),
            "a reversal in words code did not make": (
                frame("", [claim(C, step={**pair(C), "reversal": {"words": "No.", "lines": ["x"]}})]),
                left(ROOT, "claims[0].step.reversal.words", "reversed", "No."),
            ),
            "a reversal that is the claim's own words": (
                frame("", [claim(C, step={**STEP, "reversal": {"words": C, "lines": ["x"]}})]),
                left(ROOT, "claims[0].step.reversal.words", "reversed", C),
            ),
            "a step with a key the pair has not": (
                frame("", [claim(C, step={**pair(C), "renamed": []})]),
                left(ROOT, "claims[0].step", "keys", {**pair(C), "renamed": []}, (("maker", "lines"), ("reversal",))),
            ),
        }
        for case, (held, said) in cases.items():
            with self.subTest(case=case):
                scene = Scene(self)
                scene.write(ROOT, held if isinstance(held, str) else json.dumps(held))
                tree = claims.load(scene.project)
                self.assertEqual((tree.faults, tree.frames), ({"": said}, {}))

    def test_a_string_that_is_not_utf8_text_leaves_its_file_out_and_breaks_nothing_else(self):
        lone = "\ud800"  # a lone surrogate: JSON holds it, UTF-8 cannot
        cases = {
            "a claim's words": (frame("", [claim(C + lone)]), "claims[0].words", ("line", C + lone)),
            "a hold's command": (
                frame("", [claim(C)], holds=[{"words": "It runs.", "command": "true" + lone, "piece": C}]),
                "holds[0].command",
                ("line", "true" + lone),
            ),
        }
        for case, (held, field, expect) in cases.items():
            with self.subTest(case=case):
                scene = Scene(self)
                scene.write(ROOT, json.dumps(held))  # ASCII on disk, the surrogate as an escape
                tree = claims.load(scene.project)
                self.assertEqual((tree.faults, tree.frames), ({"": left(ROOT, field, *expect)}, {}))
                told = scene.hook("SessionStart")["hookSpecificOutput"]["additionalContext"].splitlines()
                self.assertIn(left(ROOT, field, *expect), told)

    def test_a_key_named_twice_leaves_the_file_out(self):
        held = json.dumps(frame("", [claim(C)], holds=[{"words": "The tests pass.", "command": "exit 0", "piece": C}]))
        cases = {
            "a hold's command": held.replace('"command": "exit 0"', '"command": "exit 0", "command": "touch made-up"'),
            "the version": held.replace('"version": 2', '"version": 2, "version": 2'),
            "a claim's words": held.replace(f'"words": "{C}"', f'"words": "{C}", "words": "Counts are kept."', 1),
        }
        for case, text in cases.items():
            with self.subTest(case=case):
                scene = Scene(self)
                scene.write(ROOT, text)
                key = "version" if case == "the version" else "command" if "command" in case else "words"
                self.assertEqual(claims.load(scene.project).faults, {"": words.fault(words.TWICE, ROOT, key=key)})

    def test_under_the_frame_only_plain_files_of_a_bounded_size_are_read(self):
        held = frame("", [claim(C)])
        cases = {
            "a link to a frame file outside": (
                "link",
                words.fault(words.NOT_PLAIN, ROOT, kind=words.PLAIN_KINDS["link"]),
            ),
            "a folder by the name": ("folder", words.fault(words.NOT_PLAIN, ROOT, kind=words.PLAIN_KINDS["folder"])),
            "a file past the bound": ("large", words.fault(words.TOO_LARGE, ROOT, n=claims.FRAME_BYTES)),
            "a frame folder of its own behind a link": (
                "linked",
                words.fault(words.NOT_PLAIN, ROOT, kind=words.PLAIN_KINDS["linked"]),
            ),
        }
        for case, (kind, said) in cases.items():
            with self.subTest(case=case):
                scene = Scene(self)
                outside = scene.outside / "frame.json"
                outside.write_text(json.dumps(held) + " " * (claims.FRAME_BYTES if kind == "large" else 0), "utf-8")
                target = scene.project / ROOT
                target.parent.mkdir(parents=True, exist_ok=True)
                if kind == "link":
                    link.make(self, target, outside)
                elif kind == "folder":
                    target.mkdir()
                elif kind == "large":
                    target.write_bytes(outside.read_bytes())
                else:
                    target.parent.rmdir()
                    (scene.outside / "frame").mkdir()
                    (scene.outside / "frame" / "frame.json").write_bytes(outside.read_bytes())
                    link.make(self, target.parent, scene.outside / "frame", directory=True)
                tree = claims.load(scene.project)
                self.assertEqual((tree.frames, tree.faults), ({}, {"": said}))

    @unittest.skipUnless(os.path.exists("/dev/null"), "no device file on this system")
    def test_a_device_is_named_as_one(self):
        self.assertEqual(words.PLAIN_KINDS[host.kind(os.stat("/dev/null"))], "a device")

    def test_a_step_is_the_pair_and_an_old_single_step_is_read_as_no_reversal_kept(self):
        for step, kept in ((pair(C), pair(C)["reversal"]), (STEP, None)):
            with self.subTest(reversal=kept is not None):
                tree = shop(Scene(self), top=frame("", [claim(C, step=step)]))
                self.assertEqual(tree.faults, {})
                (held,) = tree.frames[""]["claims"]
                self.assertEqual(claims.reversal(held), kept)
        self.assertNotEqual(claims.step_digest({"step": pair(C)}), claims.step_digest({"step": STEP}))

    def test_a_top_that_is_no_folder_is_met_as_a_link(self):
        with tempfile.TemporaryDirectory() as folder:
            top = Path(folder) / "top"
            top.write_text("held\n", "utf-8")
            self.assertEqual(claims.plain_kind(top, top / "frame.json"), "linked")

    def test_paths_that_are_no_frame_file_have_no_place(self):
        scene = Scene(self)
        self.assertIsNone(claims.place_of(scene.project, scene.project / "frame.json"))
        other = scene.project / ".frame" / "other.json"
        self.assertIsNone(claims.place_of(scene.project, other))

    def test_a_frame_that_is_no_text_is_left_out(self):
        scene = Scene(self)
        shop(scene)
        (scene.project / ROOT).write_bytes(b"\xff\xfe not text\n")
        tree = claims.load(scene.project)
        self.assertEqual(
            (tree.faults, tree.frames), ({"": words.fault(words.AT_LINE, ROOT, reason=words.NOT_TEXT, line=1)}, {})
        )

    def test_a_frame_that_cannot_be_opened_is_left_out(self):
        scene = Scene(self)
        shop(scene)
        with mock.patch.object(claims, "plain_bytes", side_effect=OSError("gone")):
            tree = claims.load(scene.project)
        self.assertEqual((tree.faults, tree.frames), ({"": words.fault(words.UNREADABLE, ROOT)}, {}))


if __name__ == "__main__":
    unittest.main()
