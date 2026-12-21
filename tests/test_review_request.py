"""What a review of a finished step is asked: the measured request whole, each changed line numbered, the functions
around a change, a step's turns as one change, and what is never sent."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import re
import unittest
from pathlib import Path
from unittest import mock

from scene import C, D, Scene, shop
from test_footprint import chain, handle_for, row_id, work_on

from frameloop import piece, review, words, work

CASE = Path(__file__).resolve().parent / "review" / "case.json"  # a made-up change with its whole request, pinned
TOKEN = "ghp_" + "A1" * 16  # the form of a GitHub token, and none


def ids_apart(text):
    """A patch with the object ids git shortens left out: how long each is hangs on the repository."""
    return re.sub(r"index [0-9a-f]+\.\.[0-9a-f]+", "index _", text)


def function(name, size, middle):
    """A function in Python of `size` lines, its middle one as given."""
    lines = [f"    {name}_{n} = {n}" for n in range(size)]
    lines[size // 2] = f"    {name}_middle = {middle}"
    return "\n".join([f"def {name}():", *lines, f"    return {name}_0", "", ""])


class RequestTests(unittest.TestCase):
    def moved(self, before, after):
        """A project moved from one set of files to another, as a span of the two trees git makes of it."""
        scene, trees = Scene(self), []
        for files in (before, after):
            for path, text in files.items():
                scene.write(path, "")
                (scene.project / path).write_bytes(text if isinstance(text, bytes) else text.encode("utf-8"))
            scene.git("add", "-A")
            trees.append(scene.git("write-tree").strip())
        self.scene = scene
        return review.Span(*trees, tuple(work.changed(scene.project, scene.where, *trees)))

    def change(self, before, after):
        return review.change(*self.at(self.moved(before, after)))

    def at(self, *spans):
        return self.scene.project, self.scene.where, list(spans)

    def test_a_review_is_asked_in_the_measured_form_whole(self):
        case = json.loads(CASE.read_text("utf-8"))
        text, left = self.change(case["before"], case["after"])
        asked = review.request(case["task"], case["rows"], review.numbered(text)[0])
        self.assertEqual(*(ids_apart(json.dumps(each, sort_keys=True)) for each in (asked, case["request"])))
        self.assertEqual(left, {"README.md": "doc", "tests/notes.test.js": "test"})

    def test_each_line_a_hunk_changes_has_its_own_number_and_no_other_line_has_one(self):
        before = "one\r\ntwo\r\n--count\nthree\x0cfour\nlast"
        after = "one\r\nTWO\r\n++count\nthree\x0cFOUR\nlast"
        text, _ = self.change({"a.c": before, "b.c": "x\n"}, {"a.c": after, "b.c": "y\n"})
        said, count = review.numbered(text)
        self.assertEqual(count, 8)
        lines = said.split("\n")
        numbers = [line for line in lines if line.startswith("[")]
        self.assertEqual(
            numbers,
            ["[1] -two", "[2] ---count", "[3] -three\x0cfour", "[4] +TWO", "[5] +++count", "[6] +three\x0cFOUR"]
            + ["[7] -x", "[8] +y"],
        )
        for heading in ("--- a/a.c", "+++ b/a.c", "--- a/b.c", "+++ b/b.c", " one", "\\ No newline at end of file"):
            self.assertIn(heading, lines)  # a file's heading, a line that stands and git's own note have none

    def test_the_whole_function_around_a_change_is_shown_while_it_fits(self):
        long = 900  # a function whose change with every line around it is past what one file is sent with
        text, _ = self.change(
            {"a.py": function("near", 40, 1), "b.py": function("far", long, 1)},
            {"a.py": function("near", 40, 2), "b.py": function("far", long, 2)},
        )
        self.assertIn("\n def near():\n", text)
        self.assertIn("\n     return near_0\n", text)
        self.assertNotIn("\n def far():\n", text)
        self.assertEqual(text.split("b/b.py\n", 1)[1].count("\n     far_"), 6)  # three lines each way

    def test_a_long_change_is_shown_with_three_lines_everywhere(self):
        names = [f"part_{n}" for n in range(9)]  # each fits on its own, and all of them together do not
        sides = [{f"{name}.py": function(name, 400, value) for name in names} for value in (1, 2)]
        text, _ = self.change(*sides)
        for name in names:
            self.assertIn(f"+    {name}_middle = 2\n", text)
            self.assertNotIn(f"\n def {name}():\n", text)

    def test_what_a_later_turn_undid_is_not_in_the_change(self):
        scene = self.scene = shop(Scene(self), on=False)
        mine, theirs = (f"carries {handle_for(scene, said)}" for said in (C, D))
        work_on(scene, {"list.py": "notes = []\nundone = 1\n"}, mine)
        work_on(scene, {"list.py": "notes = []\nkept = 1\nlater = 1\n"})  # the step is carried on
        work_on(scene, {"time.py": "added = now()\n"}, theirs)  # another step's turn stands between: no one change

        def both():  # one turn that takes a line back and a file out, then goes on with the other step in one file
            scene.shell(f": frame-loop {mine}", call="mine")
            scene.write("list.py", "notes = []\nkept = 1\n")
            (scene.project / "web/page.py").unlink()
            scene.shell(f": frame-loop {theirs}", call="theirs")
            scene.write("list.py", "added = 1\nnotes = []\nkept = 1\n")

        scene.turn(both)
        spans = review.spans(scene.project, scene.where, chain(scene), row_id(scene, C))
        first, last = (review.change(*self.at(span))[0] for span in spans)
        self.assertNotIn("undone", first + last)
        self.assertIn("+kept = 1\n+later = 1\n", first)
        self.assertIn("-later = 1\n", last)
        self.assertIn("-made up\n", last)
        self.assertNotIn("+added", first + last)  # nor is another step's work, in a file of its own or in this one
        self.assertEqual(review.change(*self.at(*spans))[0], first + last)

    def test_work_landed_again_under_another_step_is_that_steps_change_though_it_reads_the_same(self):
        scene = self.scene = shop(Scene(self), on=False)
        mine, theirs = (f"carries {handle_for(scene, said)}" for said in (C, D))
        landed = "notes = []\nkept = 1\n"
        work_on(scene, {"list.py": landed}, mine)
        work_on(scene, {"loose.py": "loose = 1\n"})
        scene.shell(f": frame-loop done {handle_for(scene, C)}", call="done")
        work_on(scene, {"stray.py": "stray = 1\n"})  # no step is carried: no step's work

        def again():  # set aside, then landed in the other step's window, a line of the project's own beside it
            page = (scene.project / "web/page.py").read_text("utf-8")
            for path in ("list.py", "stray.py", "web/page.py"):
                (scene.project / path).unlink()
            scene.shell(f": frame-loop {theirs}", call="theirs")
            scene.write("list.py", landed)
            scene.write("stray.py", "stray = 1\n")
            scene.write("web/page.py", page)

        told = scene.turn(again)
        self.assertNotIn(words.carries_idle(D), told)
        held, cid = chain(scene), row_id(scene, D)
        text = review.change(*self.at(*review.spans(scene.project, scene.where, held, cid)))[0]
        for line in ("+notes = []\n+kept = 1\n", "+stray = 1\n"):
            self.assertIn(line, text)
        self.assertNotIn("page.py", text)  # put back as the project had it: no change of anyone's
        prints = piece.footprint(scene.project, scene.where, held, cid)
        self.assertEqual([path for path in ("list.py", "stray.py") if path in prints], ["list.py", "stray.py"])
        self.assertEqual(review.spans(scene.project, scene.where, held, row_id(scene, C))[0].paths, ("loose.py",))

    def test_a_file_named_as_one_that_holds_keys_is_never_sent(self):
        keys = (".env.local", "server.pem", "deploy/id_rsa", ".ssh/config", "certs/site.KEY")
        text, left = self.change({}, {**{path: "made up\n" for path in keys}, "environment.py": "ready = 1\n"})
        self.assertEqual(left, {path: "key" for path in keys})
        self.assertIn("+ready = 1\n", text)
        self.assertNotIn("made up", text)

    def test_tests_documents_and_files_a_program_made_are_not_sent(self):
        files = {
            "tests/test_list.py": "test",
            "src/tests.rs": "test",
            "src/list_tests.rs": "test",
            "guide.md": "doc",
            "made.py": "generated",
        }
        marked = {".gitattributes": "made.py linguist-generated\n"}
        text, left = self.change(marked, {**{path: "made up\n" for path in files}, "src/list.rs": "fn list() {}\n"})
        self.assertEqual(left, files)
        self.assertIn("+fn list() {}\n", text)
        self.assertNotIn("made up", text)

    def test_a_file_git_hides_is_not_sent(self):
        span = self.moved({}, {"list.py": "ready = 1\n", "private.py": "made up\n"})
        text, left = review.change(*self.at(span._replace(hidden=frozenset({"private.py"}))))
        self.assertEqual(left, {"private.py": "hidden"})
        self.assertNotIn("made up", text)

    def test_a_stretch_that_holds_a_secret_is_taken_out_and_the_rest_is_sent(self):
        before = "".join(f"line_{n} = {n}\n" for n in range(40))
        after = before.replace("line_3 = 3\n", f'line_3 = "{TOKEN}"\n').replace("line_5 = 5\n", "line_5 = 50\n")
        text, left = self.change({"a.py": before}, {"a.py": after, "b.py": f'only = "{TOKEN}"\n'})
        self.assertEqual(left, {"a.py": "secret", "b.py": "secret"})
        self.assertNotIn(TOKEN, text)
        self.assertIn("+line_5 = 50\n", text)
        self.assertNotIn("b.py", text)

    def test_bytes_and_a_mode_have_no_line_to_send(self):
        text, left = self.change({"a.bin": b"\x00\x01"}, {"a.bin": b"\x00\x02", "b.py": "ready = 1\n"})
        self.assertEqual(left, {"a.bin": "unlined"})
        self.assertNotIn("a.bin", text)
        self.assertIn("+ready = 1\n", text)

    def test_a_change_past_the_limit_is_not_sent(self):
        self.assertEqual(review.LIMIT_BYTES, 256 * 1024)
        long = "é" * 50 + "\n"  # a letter of two bytes: the limit counts bytes, never letters
        span = self.moved({}, {"a.py": long * 1200, "b.py": long * 1200})
        text, _ = review.change(*self.at(span))
        size = len(text.encode("utf-8"))
        self.assertGreater(size, review.NEAR_BYTES)  # so what is counted is the plain change, before its numbers
        for limit, sent in ((size, True), (size - 1, False), (size // 2 - 9, False)):  # whole, and one file alone
            with self.subTest(limit=limit), mock.patch.object(review, "LIMIT_BYTES", limit):
                if sent:
                    self.assertEqual(review.change(*self.at(span))[0], text)
                    continue
                with self.assertRaises(review.Large) as raised:
                    review.change(*self.at(span))
                self.assertGreater(raised.exception.args[0], limit)
        said = words.review_too_large(review.LIMIT_BYTES + 1, review.LIMIT_BYTES)
        self.assertEqual(said, words.REVIEW_TOO_LARGE.format(size=257, limit=256))


if __name__ == "__main__":
    unittest.main()
