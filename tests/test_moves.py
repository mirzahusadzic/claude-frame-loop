"""Code moved by one change is told where it now stands, not again as new work."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import difflib
import re
import time
import unittest
from pathlib import Path
from unittest import mock

from scene import Scene

from frameloop import account, intent, words, work

HERE = Path(__file__).resolve().parent
FIXTURE = HERE / "moves" / "27b8507"
MARK = re.compile(r"^\+(\d+) lines moved here unchanged from (.+)$")


def trivial(line):
    """What the test counts as too common to move code alone: blank, punctuation, a bare return or control, or an
    import."""
    said = line.strip()
    return (
        not said
        or said in ("return", "return;", "else:", "try:", "finally:", "pass", "break", "continue")
        or not any(character.isalnum() for character in said)
        or said.split(None, 1)[0] in ("import", "from")
    )


def parts(text):
    return [(n, line.rstrip()) for n, line in enumerate(text.splitlines()) if not trivial(line)]


def added(text):
    return [line[1:] for line in text.splitlines() if line.startswith("+") and not line.startswith("+++")]


def moves(text):
    return [(int(found.group(1)), found.group(2)) for found in map(MARK.match, text.splitlines()) if found]


def stage(scene, before, after):
    """Put one side of a change in a scene and its tree, then the other side and its tree."""
    for path, text in before.items():
        scene.write(path, text)
    old = work.snapshot(scene.project, scene.where)
    for path in before:
        if path not in after:
            (scene.project / path).unlink()
    for path, text in after.items():
        scene.write(path, text)
    new = work.snapshot(scene.project, scene.where)
    return old, new, account._files(scene.project, scene.where, old, new, old, new)


def told(scene, old, new, files):
    code, _, _ = account._apart(scene.project, scene.where, (old, new, old, new), files, "")
    return "".join(text for _, text in code)


def change(scene, before, after):
    return told(scene, *stage(scene, before, after))


def fixture(scene, side):
    root = FIXTURE / side
    for source in sorted(root.rglob("*.py")):
        scene.write(str(source.relative_to(root)), source.read_text("utf-8"))
    return work.snapshot(scene.project, scene.where)


class MoveTests(unittest.TestCase):
    def test_the_real_split_tells_every_moved_run_as_moved(self):
        scene = Scene(self)
        before = fixture(scene, "before")
        after = fixture(scene, "after")
        files = account._files(scene.project, scene.where, before, after, before, after)
        text = told(scene, before, after, files)
        self.assertTrue(moves(text))
        self.assertEqual({path for _, path in moves(text)}, {"frameloop/hook.py"})
        was = parts(intent.stripped("hook.py", (FIXTURE / "before" / "frameloop" / "hook.py").read_text("utf-8"))[0])
        kept = set(
            line
            for _, line in parts(
                intent.stripped("hook.py", (FIXTURE / "after" / "frameloop" / "hook.py").read_text("utf-8"))[0]
            )
        )
        here = set(added(text))
        for path in sorted((FIXTURE / "after" / "frameloop").glob("*.py")):
            if path.name == "hook.py":
                continue
            now = parts(intent.stripped(path.name, path.read_text("utf-8"))[0])
            matcher = difflib.SequenceMatcher(
                None, [line for _, line in was], [line for _, line in now], autojunk=False
            )
            for _old_at, new_at, count in matcher.get_matching_blocks():
                if count < 3:
                    continue
                for _, line in now[new_at : new_at + count]:
                    if line not in kept:  # a line also left in its source file is a copy, told as added
                        self.assertNotIn(line, here, path.name)

    def test_a_moved_function_keeps_its_edit_told_while_the_unchanged_run_moves(self):
        before = {
            "pkg/source.py": 'KEEP = 1\n\ndef greet(name):\n    first = "Hello"\n    prefix = first\n'
            "    message = prefix + name\n    cleaned = message.strip()\n    upper = cleaned.upper()\n"
            "    return upper\n"
        }
        after = {
            "pkg/source.py": "KEEP = 1\n",
            "pkg/greet.py": 'def greet(name):\n    first = "Hello"\n    prefix = first + "!"\n'
            "    message = prefix + name\n    cleaned = message.strip()\n    upper = cleaned.upper()\n"
            "    return upper\n",
        }
        text = change(Scene(self), before, after)
        self.assertEqual(moves(text), [(4, "pkg/source.py")])
        self.assertIn('+    prefix = first + "!"', text)
        self.assertNotIn("    message = prefix + name", added(text))

    def test_code_copied_to_a_new_file_while_its_source_stays_is_told_as_added(self):
        original = "def copied():\n    first = 1\n    second = 2\n    return first + second\n"
        carried = "def carried():\n    first = 3\n    second = 4\n    return first + second\n"
        before = {"pkg/move.py": carried + "\nKEEP = 1\n", "pkg/copy_source.py": original + "\n" + original}
        after = {
            "pkg/move.py": "KEEP = 1\n",
            "pkg/moved.py": carried,
            "pkg/copy_source.py": original,
            "pkg/copy.py": original,
        }
        text = change(Scene(self), before, after)
        self.assertEqual(moves(text), [(4, "pkg/move.py")])
        self.assertIn("def copied():", added(text))
        self.assertNotIn("pkg/copy_source.py", {path for _, path in moves(text)})

    def test_two_sources_for_one_new_run_tell_the_move_once_and_a_copy_left_behind_is_no_move(self):
        block = "def shared():\n    first = 1\n    second = 2\n    return first + second\n"
        scene = Scene(self)
        scene.fakes(claude={"result": "1. The shared block moves to its new file."})
        old, new, _ = stage(
            scene,
            {"pkg/a.py": block, "pkg/b.py": block, "pkg/copy_source.py": block + block},
            {"pkg/copy_source.py": block, "pkg/target.py": block},
        )
        account.make(scene.project, scene.where, old, new, time.monotonic() + 60)
        (call,) = scene.calls("claude")
        mark = words.MOVED.format(n=4, path="pkg/a.py")
        self.assertEqual(call["stdin"].count(mark), 1)
        self.assertNotIn(words.MOVED.format(n=4, path="pkg/b.py"), call["stdin"])
        self.assertNotIn(words.MOVED.format(n=4, path="pkg/copy_source.py"), call["stdin"])

    def test_files_in_any_order_give_the_same_writer_input(self):
        scene = Scene(self)
        before = {
            "pkg/one.py": "def one():\n    first = 1\n    second = 2\n    return first + second\n\nKEEP = 1\n",
            "pkg/two.py": "def two():\n    first = 3\n    second = 4\n    return first + second\n\nKEEP = 2\n",
        }
        after = {
            "pkg/one.py": "KEEP = 1\n",
            "pkg/one_now.py": "def one():\n    first = 1\n    second = 2\n    return first + second\n",
            "pkg/two.py": "KEEP = 2\n",
            "pkg/two_now.py": "def two():\n    first = 3\n    second = 4\n    return first + second\n",
        }
        old, new, files = stage(scene, before, after)
        first = {key: list(paths) for key, paths in files.items()}
        second = {key: list(reversed(paths)) for key, paths in reversed(list(files.items()))}
        self.assertEqual(told(scene, old, new, first), told(scene, old, new, second))
        self.assertTrue(moves(told(scene, old, new, first)))

    def test_a_function_moved_elsewhere_in_the_same_file_is_told_once(self):
        first = "def first():\n    left = 1\n    right = 2\n    return left + right\n\n"
        moved = "def moved():\n    first = 3\n    second = 4\n    return first + second\n\n"
        last = "def last():\n    left = 5\n    right = 6\n    return left + right\n\n"
        text = change(Scene(self), {"pkg/same.py": first + moved + last}, {"pkg/same.py": first + last + moved})
        self.assertEqual(len(moves(text)), 1)
        self.assertEqual(moves(text)[0][1], "pkg/same.py")
        self.assertGreaterEqual(moves(text)[0][0], 3)
        self.assertNotIn("def moved():", added(text))

    def test_a_move_inside_one_file_leaves_its_other_lines_as_they_were(self):
        # as a real launcher met it: its build checks moved up into a new function, and the launch signature, which
        # stood where they did in the other text, was told as lost while the checks were told as new
        keep = "def launch(\n    home,\n    project,\n    runtime,\n    tier,\n    binary,\n):\n    return home\n\n"
        block = (
            "    if not binary.is_file():\n        raise LocalError('missing build')\n"
            "    host = code_mode_host(binary)\n"
            "    if not plugins.is_dir():\n        raise LocalError('missing plugins')\n"
        )
        before = keep + "def check(binary, plugins):\n" + block + "    return host\n"
        after = "def guard(binary, plugins):\n" + block + "    return host\n\n" + keep
        after += "def check(binary, plugins):\n    return guard(binary, plugins)\n"
        text = change(Scene(self), {"pkg/local.py": before}, {"pkg/local.py": after})
        self.assertEqual(moves(text), [(6, "pkg/local.py")])
        lost = [line[1:] for line in text.splitlines() if line.startswith("-") and not line.startswith("---")]
        for line in keep.splitlines():
            if line.strip():
                self.assertNotIn(line, lost)  # the signature stands as it was
                self.assertNotIn(line, added(text))
        self.assertNotIn("    host = code_mode_host(binary)", added(text))  # the checks are told moved, once

    def test_a_move_between_files_leaves_each_files_other_lines_as_they_were(self):
        block = (
            "def guard(binary, plugins):\n    if not binary.is_file():\n        raise LocalError('missing build')\n"
            "    host = code_mode_host(binary)\n    return host\n\n"
        )
        left = "def launch(home, project):\n    start = home\n    project.open()\n    return start\n"
        right = "def check(binary, plugins):\n    found = binary\n    plugins.load()\n    return found\n"
        before = {"pkg/a.py": block + left, "pkg/b.py": right}
        after = {"pkg/a.py": left, "pkg/b.py": block + right}  # the lines that stayed stand where the moved ones did
        text = change(Scene(self), before, after)
        self.assertEqual(moves(text), [(5, "pkg/a.py")])
        lost = [line[1:] for line in text.splitlines() if line.startswith("-") and not line.startswith("---")]
        for line in left.splitlines():
            self.assertNotIn(line, lost)  # what a.py kept is not told as lost
        for line in right.splitlines():
            self.assertNotIn(line, added(text))  # what b.py had is not told as new

    def test_trivial_lines_alone_do_not_make_a_move(self):
        real = "function sum() {\n  const first = 1;\n  const second = 2;\n  return first + second;\n}\n"
        common = "}\nreturn\nimport value from 'value';\n\n"
        text = change(
            Scene(self),
            {"pkg/old.js": real + common},
            {"pkg/old.js": "const keep = 0;\n", "pkg/new.js": real, "pkg/common.js": common},
        )
        self.assertEqual(moves(text), [(4, "pkg/old.js")])

    def test_the_move_sentence_is_part_of_the_rules_that_name_an_account(self):
        with mock.patch.object(words, "MOVED", words.MOVED + " changed"):
            self.assertNotEqual(account._rules(), account.RULES)


class InPlaceTests(unittest.TestCase):
    def test_lines_that_changed_only_at_their_ends_are_no_move(self):
        """The helper is called directly: a run the diff counts as removed and added at the same lines of one file,
        its words unchanged, moved nowhere."""
        before = "def shared():\n    first = 1\n    second = 2\n    return first + second\n"
        after = "".join(f"{line}  \n" for line in before.splitlines())
        self.assertEqual(account._moved([("pkg/a.py", before, after)]), [])


if __name__ == "__main__":
    unittest.main()
