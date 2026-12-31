"""A finished step stays done while its own code stands, whatever a later step does beside it."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import difflib
import functools
import unittest
from unittest import mock

from reviewed import FINDS, KEEPS, answers, requests, states
from scene import never_finished
from test_plan_waits import reviews
from test_taken_lines import LESS, OLD, begun, turn

from frameloop import claims, piece, words, work

OTHER = "def other():\n    return 0\n\n\n"  # code of another step's, in the place of what one took out


class StaysDoneTests(unittest.TestCase):
    def test_a_shared_test_file_opens_no_step_whose_code_another_left_as_it_was(self):
        never_finished(self)
        scene = begun(self)
        first = OLD.replace("return 1", "return 11")

        def one():
            scene.write("app.py", first)
            scene.write("tests/test_app.py", "from app import f1\n\nassert f1() == 11\n")

        def two():  # its own code in the same file, and the first step's import line in the same test
            scene.write("app.py", first.replace("return 6", "return 66"))
            scene.write("tests/test_app.py", "from app import f1, f6\n\nassert f1() == 11\nassert f6() == 66\n")

        turn(scene, (KEEPS, one))
        turn(scene, (FINDS, two))
        self.assertEqual((states(scene)[KEEPS], len(requests(scene))), ("fulfilled", 2))
        turn(scene, (FINDS, lambda: scene.write("app.py", OLD.replace("return 1", "return 12"))))
        self.assertEqual(reviews(scene, KEEPS), 2)  # its own code this time

    def test_other_code_in_the_place_of_what_a_step_deleted_opens_nothing(self):
        never_finished(self)
        scene = begun(self)
        there = LESS.replace("def f8", OTHER + "def f8")
        turn(scene, (KEEPS, lambda: scene.write("app.py", LESS)))
        turn(scene, (FINDS, lambda: scene.write("app.py", there)))
        self.assertEqual((states(scene)[KEEPS], len(requests(scene))), ("fulfilled", 2))
        turn(scene, (FINDS, lambda: scene.write("app.py", OLD.replace("def f8", OTHER + "def f8"))))
        self.assertEqual(reviews(scene, KEEPS), 2)  # what it deleted is back, before the other code

    def test_a_step_is_read_again_once_any_line_it_took_out_is_back(self):
        f6, f7 = ("def f6():\n    return 6\n\n\n", "def f7():\n    return 7\n\n\n")
        noted = OLD.replace(f7, "NOTE = 'one less'\n\n\n")
        for case, first, second in (
            ("one of two functions", OLD.replace(f6 + f7, ""), OLD.replace(f6, "")),
            ("with a line changed", LESS, OLD.replace("return 7", "return 7  # again")),
            ("beside what was put in its place", noted, noted.replace("def f8", f7 + "def f8")),
        ):
            with self.subTest(case):
                scene = begun(self)
                turn(scene, (KEEPS, functools.partial(scene.write, "app.py", first)))
                turn(scene, (FINDS, functools.partial(scene.write, "app.py", second)))
                self.assertEqual(reviews(scene, KEEPS), 2)

    def test_a_file_deleted_and_back_with_more_in_it_has_the_step_looked_at_again(self):
        scene = begun(self)
        more = "import os\n\n\ndef old():\n    return 1\n\n\ndef new():\n    return 2\n"
        turn(scene, (KEEPS, lambda: (scene.project / "old.py").unlink()))
        answers(scene, "yes", "no")  # nothing of the step is left to read, nor does the other's change show its rows
        self.assertIn(words.taken_over([FINDS]), turn(scene, (FINDS, lambda: scene.write("old.py", more))))

    def test_what_a_retired_step_took_out_is_kept_no_more_but_for_a_file_it_left_gone(self):
        """Every turn's end keeps the stretches again, so those of steps long finished would slow each one more."""
        scene = begun(self)
        turn(scene, (KEEPS, lambda: (scene.write("app.py", LESS), (scene.project / "old.py").unlink())))
        held = [snap for snap in work.chain(scene.project, scene.where).snaps if snap.kind == "turn"][-1]
        self.assertEqual([path for path, _ in held.taken], ["app.py", "old.py"])
        owners = piece.owners_at(scene.project, scene.where, held.tree)
        tree = claims.load(scene.project)
        self.assertEqual(sorted(piece.stored_cuts(scene.project, owners, tree)), ["app.py", "old.py"])
        frame = scene.project / claims.FRAME / "frame.json"
        text = frame.read_bytes()
        frame.unlink()  # its file only away, as on another branch: it may come back
        away = claims.load(scene.project)
        self.assertEqual(sorted(piece.stored_cuts(scene.project, owners, away)), ["app.py", "old.py"])
        (frame.parent / claims.RETIRED).mkdir()
        (frame.parent / claims.RETIRED / "made-up.json").write_bytes(text)
        self.assertEqual(sorted(piece.stored_cuts(scene.project, owners, away)), ["old.py"])

    def test_a_step_whose_line_another_rewrote_is_told_who_has_it_now(self):
        """A line it had replaced is no work of its own left once the line it wrote there is another's. One that had
        passed would keep its pass, so this one is told no first."""
        scene = begun(self)
        answers(scene, "no")
        turn(scene, (KEEPS, lambda: scene.write("app.py", OLD.replace("return 1", "return 11"))))
        told = turn(scene, (FINDS, lambda: scene.write("app.py", OLD.replace("return 1", "return 12"))))
        self.assertIn(words.taken_over([FINDS]), told)
        self.assertEqual(len(scene.calls()), 3)  # its row was looked for in the other's change, and is not there


class StillOutTests(unittest.TestCase):
    def out(self, *texts, split=()):
        """What stands as taken out by the first change of a file, each next one another's: each stretch, told as back
        where others had taken its place."""
        texts, held = [[f"{line}\n" for line in text.split("|")] for text in texts], ()
        with mock.patch.object(work, "lines", lambda _p, _w, tree, _path: texts[int(tree)]):
            for n, (old, new) in enumerate(zip(texts, texts[1:])):
                change = difflib.SequenceMatcher(None, old, new, autojunk=False).get_opcodes()
                sides = (str(n), old), (str(n + 1), new)
                more = (frozenset(split),) if split else ()  # as a turn with no split step asks, and as one with
                held = piece._taken(None, None, "app.py", held, sides, change, "you" if n else "me", *more)
                held = tuple(cut for cut in held if cut.by == "me")
            told = [("back " if cut.said and not cut.alone else "", cut) for cut in held]
            return [said + "".join(piece._cut(None, None, "app.py", cut)).replace("\n", "|") for said, cut in told]

    def test_what_is_back_is_known_line_by_line(self):
        for case, texts, left in (
            ("before other code", ("a|b|c", "a|c", "a|x|y|c", "a|b|x|y|c"), []),
            ("after other code", ("a|b|c", "a|c", "a|x|y|c", "a|x|y|b|c"), []),
            ("other code alone", ("a|b|c", "a|c", "a|x|y|c"), ["b|"]),
            ("half of it", ("a|b|d|c", "a|c", "a|d|c"), ["b|"]),
            ("indented", ("a|b|c", "a|c", "a|  b|c"), []),
            ("past a blank line", ("a|b||c", "a|n||c", "a|n||b|c"), ["back b|"]),
            ("beside other lines", ("a|b||c", "a|n||c", "a|n||x|c"), ["b|"]),
            ("on the other side of what took its place", ("0|a||b||", "0|a|n|", "0|a|b|n|"), []),
            ("a line that stands elsewhere too", ("e|a|b|e|c", "e|a|c", "e|a|x|e|c"), ["b|e|"]),
            ("one that says nothing else", ("e|a|e|c", "e|a|c", "e|a|e|c"), []),
            ("a line kept as another took its place", ("a|b|d|c", "a|d|x|c", "a|d|x|y|c"), ["b|"]),
            ("a line in another place", ("a|b|c|d", "a|c|d", "a|c|d|b"), ["b|"]),
        ):
            with self.subTest(case):
                self.assertEqual(self.out(*texts), left)

    def test_one_brace_of_two_is_back_wherever_it_may_have_stood_for_a_split_step_alone(self):
        for case, texts, plain, split in (
            ("before the other one", ("a|}|}|b", "a|}|b", "a|n|}|}|b"), ["}|"], []),
            ("another line alone", ("a|}|}|b", "a|}|b", "a|n|}|b"), ["}|"], ["}|"]),
        ):
            with self.subTest(case):
                self.assertEqual((self.out(*texts), self.out(*texts, split=["me"])), (plain, split))


if __name__ == "__main__":
    unittest.main()
