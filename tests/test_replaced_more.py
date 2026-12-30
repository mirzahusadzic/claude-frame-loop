"""More of the last look at a step whose code later steps replaced: what counts as its code, when it is made, whose pass
it takes the place of, and who is told of it."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import unittest
from unittest import mock

from reviewed import (
    FILES,
    FINDS,
    HITS,
    KEEPS,
    LISTED,
    ONE,
    SORTED,
    TWO,
    answers,
    asked,
    ends,
    planned,
    states,
    told,
    work,
)
from scene import never_finished
from test_amend import sent
from test_amend_any_check import change, marked
from test_lens_told import FIRST, SCOPE, tick
from test_other_steps import by_lines
from test_replaced_code import KEPT, MORE, SAME, SHORT, THIRD, THREE, TURNED, TURNS, Replaced
from test_review_record import run
from test_verdict import older

from frameloop import machine, words

CUT = "def cut(note):\n    return note[:9]\n"


def work_in(scene, said, text):
    """A step's work in the first one's file, and the step declared done."""
    scene.declare("", said)
    scene.write("keep.py", text)
    scene.done(said)


class CodeTests(Replaced):
    def test_the_work_mended_under_either_step_is_looked_at_again(self):
        # mended by the first step, all of the later one's code is replaced in turn, so that one is looked at too
        for mended, calls in (
            (FINDS, [[HITS], [SORTED, LISTED]]),
            (KEEPS, [[SORTED, LISTED], [HITS]]),
        ):
            with self.subTest(mended=mended):
                scene = self.kept()
                self.next(scene, FINDS, TURNED, "yes", TURNS)
                made = len(asked(scene))
                out, _ = self.next(scene, mended, SAME, "yes")
                self.assertEqual(asked(scene)[made:], calls)
                self.assertEqual((states(scene)[KEEPS], out.get("decision")), ("fulfilled", None))

    def test_done_again_with_nothing_changed_the_no_stands_and_nothing_is_asked(self):
        for beside in ({}, {"GUIDE.md": "The order is kept.\n"}):
            with self.subTest(beside=beside):
                scene = self.kept(beside=beside)
                self.next(scene, FINDS, TURNED, "yes", TURNS, "yes")
                made = len(asked(scene))
                out, shown = self.next(scene, KEEPS, TURNED)  # its file as it stands, and the step declared done
                self.assertEqual((len(asked(scene)), states(scene)[KEEPS], states(scene)[ONE]), (made, "open", "open"))
                self.assertIn(words.taken_over([FINDS]), shown)
                self.assertEqual(out["decision"], "block")
                self.next(scene, FINDS, SAME, "yes")  # a mend is looked at
                self.assertEqual(asked(scene)[made:], [[HITS], [SORTED, LISTED]])
                self.assertEqual({states(scene)[said] for said in (ONE, TWO)}, {"fulfilled"})

    def test_done_again_in_the_turn_that_replaced_it_a_no_counts_too(self):
        scene = self.kept()
        scene.hook("UserPromptSubmit", prompt="Go on.")
        answers(scene, "yes", TURNS)
        work_in(scene, FINDS, TURNED)
        scene.done(KEEPS)
        out, _ = ends(scene)
        self.assertEqual(asked(scene)[1:], [[HITS], [SORTED, LISTED]])
        self.assertEqual((states(scene)[KEEPS], out["decision"]), ("open", "block"))

    def test_its_code_gone_with_nothing_in_its_place_is_looked_at_too(self):
        scene = self.kept(files={"keep.py": "import notes\n"}, text="import notes\n" + KEPT)
        self.next(scene, FINDS, "import notes\n", "yes", by_lines(("no", []), ("no", [])))
        self.assertEqual(len(asked(scene)), 3)
        self.assertEqual(states(scene)[KEEPS], "open")

    def test_a_test_or_a_page_left_of_it_is_no_code(self):
        for path in ("tests/test_order.py", "GUIDE.md"):
            for text, given, stands in ((SAME, "yes", "fulfilled"), (TURNED, TURNS, "open")):
                with self.subTest(path=path, stands=stands):
                    scene = self.kept(beside={path: "The order is kept.\n"})
                    out, _ = self.next(scene, FINDS, text, "yes", given)
                    self.assertEqual(asked(scene)[1:], [[HITS], [SORTED, LISTED]])
                    self.assertEqual((states(scene)[KEEPS], states(scene)[ONE]), (stands, stands))
                    self.assertEqual(out.get("decision"), None if stands == "fulfilled" else "block")

    def test_a_plan_with_a_replaced_step_takes_one_call_more_and_any_other_none(self):
        for path, text, more in (
            ("find.py", "def find(word):\n    return []\n", []),
            ("keep.py", SAME, [[SORTED, LISTED]]),
        ):
            with self.subTest(path=path):
                scene = self.kept()
                self.next(scene, FINDS, text, path=path)
                self.assertEqual(asked(scene), [[SORTED, LISTED], [HITS], *more])
                self.assertEqual({states(scene)[said] for said in (ONE, TWO)}, {"fulfilled"})
                self.again(scene)
                self.assertEqual(len(asked(scene)), 2 + len(more))  # nor does a turn that changes nothing take one


class OrderTests(Replaced):
    def test_a_row_that_just_failed_is_looked_for_in_the_same_call(self):
        scene = self.kept(**MORE)
        self.next(scene, FINDS, SAME)
        self.next(scene, THIRD, "def cut(note):\n    return note\n", "no", path="cut.py")
        self.assertEqual(asked(scene)[1:], [[HITS], [SHORT], [SORTED, LISTED, SHORT]])
        self.next(scene, THIRD, "def cut(note):\n    return note[:9]\n", "yes", path="cut.py")
        self.assertEqual(asked(scene)[-1], [SORTED, LISTED])
        self.assertEqual({states(scene)[said] for said in (ONE, TWO, THREE)}, {"fulfilled"})

    def test_code_replaced_twice_is_looked_at_once_beside_what_stands(self):
        scene = self.kept(**MORE)
        self.next(scene, FINDS, TURNED)
        self.next(scene, THIRD, "def put(kept, one):\n    kept += [one]\n")
        self.assertEqual(asked(scene)[1:3], [[HITS], [SHORT]])
        self.assertEqual(asked(scene)[3:], [[SORTED, LISTED, HITS]])  # both steps' code is gone, so both are asked
        self.assertIn("+    kept += [one]", json.loads(scene.calls()[-1]["stdin"])["patch"])
        self.assertEqual({states(scene)[said] for said in (ONE, TWO, THREE)}, {"fulfilled"})

    def test_the_same_turn_is_looked_at_as_it_was(self):
        scene = planned(self)
        work(scene, KEEPS, KEPT)
        scene.declare("", FINDS)
        scene.write(FILES[KEEPS], SAME)
        scene.done(FINDS)
        ends(scene)
        self.assertEqual(asked(scene), [[HITS], [SORTED, LISTED]])  # it never passed, so its rows are looked for

    def test_with_the_check_off_nothing_is_asked(self):
        scene = self.kept()
        machine.set_switch(scene.where, False)
        self.next(scene, FINDS, TURNED)
        self.assertEqual(len(asked(scene)), 1)
        machine.set_switch(scene.where, True)
        self.again(scene, "yes")
        self.assertEqual(asked(scene)[1:], [[HITS], [SORTED, LISTED]])

    def test_a_command_that_fails_as_the_plan_ends_comes_first(self):
        scene = self.kept(command="! grep -q extend keep.py")
        self.next(scene, FINDS, SAME)
        self.assertEqual(asked(scene)[1:], [])  # nor is the later step reviewed, as its command failed
        self.next(scene, FINDS, SAME.replace("entries.extend([entry])", "entries += [entry]"), "yes")
        self.assertEqual(asked(scene)[1:], [[HITS], [SORTED, LISTED]])
        self.assertEqual({states(scene)[said] for said in (ONE, TWO)}, {"fulfilled"})

    def test_with_scope_off_its_rows_are_skipped_and_asked_about_once_it_is_on(self):
        never_finished(self)  # a plan with each row passed or skipped is over, and nothing of it is asked again
        scene = self.kept()
        tick(scene, FIRST)
        self.next(scene, FINDS, TURNED)
        self.assertNotIn("items", json.loads(scene.calls()[-1]["stdin"]))  # the lens alone, and no look of any row
        self.assertEqual((len(scene.calls()), states(scene)[KEEPS], states(scene)[ONE]), (2, "skipped", "skipped"))
        tick(scene, SCOPE, FIRST)
        self.next(scene, FINDS, TURNED, "yes", TURNS)
        rows = [[each["item"] for each in json.loads(call["stdin"])["items"]] for call in scene.calls()[2:]]
        self.assertEqual((rows, states(scene)[KEEPS]), ([[HITS], [SORTED, LISTED]], "open"))


class PassTests(Replaced):
    def test_the_kept_reviews_tell_the_look_and_the_history_its_no(self):
        # the scene puts the environment back as it found it once the test is over, so this is let go after it
        keeping = mock.patch.dict("os.environ", {"CLAUDE_RECOIL": "memory"})
        keeping.start()
        self.addCleanup(keeping.stop)
        scene = self.kept()
        self.next(scene, FINDS, TURNED, "yes", TURNS)
        code, out = run(str(scene.project), cwd=scene.outside)
        self.assertEqual(code, 0, out)
        self.assertIn(f"  no · {SORTED} · It is so.", out)
        rows = json.loads((scene.where / "recoil-v1.json").read_text("utf-8"))["rows"]
        self.assertEqual([each["observed"] for each in rows][-2:].count("gap"), 1)

    def test_a_pass_an_older_release_kept_is_looked_at_too(self):
        for given, stands in (("yes", "fulfilled"), (TURNS, "open")):
            with self.subTest(stands=stands):
                scene = planned(self, on=False)
                work(scene, KEEPS, KEPT)
                ends(scene)
                older(scene, KEEPS, "rests")
                machine.set_switch(scene.where, True)
                self.assertEqual(states(scene)[KEEPS], "fulfilled")
                self.next(scene, FINDS, SAME if stands == "fulfilled" else TURNED, "yes", given)
                self.assertEqual(asked(scene), [[HITS], [SORTED, LISTED]])
                self.assertEqual(states(scene)[KEEPS], stands)

    def test_a_row_that_passed_by_a_step_replaced_since_is_looked_at_with_that_steps_own(self):
        for given, stands in ((("yes", [4]), "fulfilled"), (("no", []), "open")):
            with self.subTest(stands=stands):
                scene = planned(self, **MORE)
                answers(scene, told(("yes", "So."), ("no", "It only adds a list.")), "yes", by_lines(("yes", [3])))
                work(scene, KEEPS, "NOTES = []\n")
                work(scene, FINDS, "def find(word):\n    return listed(word)\n")
                ends(scene)
                self.assertEqual((states(scene)[KEEPS], len(asked(scene))), ("fulfilled", 3))
                self.next(scene, THIRD, CUT, "yes", by_lines(given, ("yes", [])), path="find.py")
                self.assertEqual(asked(scene)[3:], [[SHORT], [LISTED, HITS]])
                self.assertEqual((states(scene)[KEEPS], states(scene)[FINDS]), (stands, "fulfilled"))

    def test_with_no_answer_a_row_that_passed_by_another_step_waits_too(self):
        scene = planned(self, **MORE)
        answers(scene, told(("yes", "So."), ("no", "It only adds a list.")), "yes", by_lines(("yes", [3])))
        work(scene, KEEPS, "NOTES = []\n")
        work(scene, FINDS, "def find(word):\n    return listed(word)\n")
        ends(scene)
        silent = {"structured_output": {}}
        out, _ = self.next(scene, THIRD, CUT, "yes", silent, silent, path="find.py")
        self.assertEqual((states(scene)[KEEPS], states(scene)[FINDS]), ("unread", "unread"))
        self.assertNotIn("decision", out)

    def test_a_check_changed_after_its_no_tells_that_no(self):
        scene = self.kept()
        self.next(scene, FINDS, TURNED, "yes", TURNS)
        code, said = sent(scene, change(scene, SORTED, "true"))
        self.assertEqual(code, 0, said)
        was = marked(scene, said["id"])[0]["was"]
        self.assertEqual(was, [f"now read by the review · failed · {words.replaced('It is so.', [FINDS])}"])


if __name__ == "__main__":
    unittest.main()
