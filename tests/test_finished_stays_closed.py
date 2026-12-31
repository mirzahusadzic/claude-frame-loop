"""A finished plan stays closed: whatever later work changes, its tasks stand as they stood when it finished, its
commands run no more, and no marker takes up a step of it. It leaves the plan file at the next approval, a close too."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import os
import shlex
import unittest
from unittest import mock

from reviewed import FINDS, KEEPS, ONE, RULE, TWO, answers, ends, planned, rows_of, session_told, states
from reviewed import work as done
from scene import by_command, declared, entry, lay, on_item
from test_lens_told import FIRST, FOUND, NOTHING, SCOPE, YES, answer, tick

from frameloop import claims, hooks, machine, steps, words

THREE, COUNTS, COUNTED = "Notes are counted.", "A count stands under the list.", "The count is of every note."
KEPT = {ONE, KEEPS, TWO, FINDS}  # each task and step of the finished plan
PASSED = dict.fromkeys(KEPT, "fulfilled")
KEEP_PY, FIND_PY = "notes = sorted(kept)\n", "found = [note for note in notes if word in note]\n"


def next_plan(command="true"):
    """A second plan, of one task and one step."""
    items = [
        declared("T1", THREE),
        entry("W1", COUNTED, rests=[on_item("T1")]),
        entry("C1", "The test of the count passes.", by_command("Run it.", command), [on_item("T1")]),
    ]
    return lay(items, [(COUNTS, ["W1", "C1"])], title="Count")


def approve(scene, held):
    """The person's OK over the whole of a proposal, and its answer."""
    kept = scene.propose(held, current=True)
    every = range(len(scene.by_hand("show", kept["id"])[1]["proposal"]["items"]))
    code, said = scene.approving(kept["id"], "--ticked", ",".join(map(str, every)))
    assert code == 0, said
    return said


def close(scene, *about):
    named = about[0] if len(about) == 1 else list(about)
    return approve(scene, {"title": "Close", "reason": {"words": "No longer wanted.", "about": named}})


def held(scene) -> dict:
    """What the record of finished plans holds, by plan."""
    path = scene.where / machine.FINISHED
    return json.loads(path.read_text("utf-8"))["plans"] if path.exists() else {}


@unittest.skipIf(os.name == "nt", "the command is a POSIX shell's")
class FinishedTests(unittest.TestCase):
    def finished(self, *lenses, beside=None, said=(), **plan):
        """A scene whose plan of two steps finished in one turn, its commands noting each run and failing while a file
        of it is gone; `beside`, a second plan approved before, is still to do."""
        self.ran = None

        def command(scene):
            self.ran = scene.outside / "ran"
            return f"echo x >> {shlex.quote(str(self.ran))}; test -f keep.py && test -f find.py"

        scene = planned(self, command="sh ../run.sh", **plan)
        (scene.project.parent / "run.sh").write_text(command(scene) + "\n", "utf-8")
        if lenses:
            tick(scene, *lenses)
        if beside is not None:
            approve(scene, beside)
            scene.hook("UserPromptSubmit", prompt="Go on.")
        answers(scene, *(said or ["yes"]))
        done(scene, KEEPS, KEEP_PY)
        done(scene, FINDS, FIND_PY)
        out, _ = ends(scene)
        self.ran.write_text("", "utf-8")
        self.calls = len(scene.calls())
        return scene if beside is not None or lenses else (scene, self.assertNotIn("decision", out))[0]

    def stands(self, scene, **more):
        """The finished plan stands as it did: every row passed, with no review asked and no command run since."""
        now_ = {said: state for said, state in states(scene).items() if said in KEPT}
        self.assertEqual(now_, {**PASSED, **more})
        self.assertEqual((len(scene.calls()), self.ran.read_text("utf-8")), (self.calls, ""))

    def handle(self, scene, said) -> str:
        """The handle a step had, finished or not."""
        tree = claims.load(scene.project)
        return steps.handles(claims.Tree(tree.frames))[("", claims.row_id("", scene.row("", said)))]

    def test_a_later_turn_or_a_hand_that_changes_its_files_opens_nothing(self):
        scene = self.finished()
        scene.hook("UserPromptSubmit", prompt="Make it shorter.")
        scene.call(lambda: scene.write("keep.py", "notes = kept\n"), tool="Write")
        scene.call(lambda: (scene.project / "find.py").unlink(), call="call-2")
        out, block = ends(scene)
        self.assertNotIn("decision", out)
        self.assertNotIn(ONE, block)
        self.assertIn("2 files", block)  # what no plan covers is told, as with no plan at all
        self.stands(scene)
        scene.write("keep.py", "nothing = None\n")  # and by hand, between two turns
        self.assertNotIn(self.handle(scene, KEEPS), session_told(scene))
        self.assertNotIn("decision", ends(scene)[0])
        self.stands(scene)

    def test_a_step_of_another_plan_that_writes_over_it_is_reviewed_alone(self):
        scene = self.finished(beside=next_plan())
        self.assertNotIn(THREE, held(scene))
        scene.hook("UserPromptSubmit", prompt="Go on.")
        scene.declare("", COUNTS)
        scene.write("keep.py", "count = len(kept)\n")
        (scene.project / "find.py").unlink()
        scene.done(COUNTS)
        out, block = ends(scene)
        self.assertNotIn("decision", out)
        self.assertNotIn(KEEPS, block)
        self.assertEqual(self.ran.read_text("utf-8"), "")
        since = [rows_of(json.loads(call["stdin"])) for call in scene.calls()[self.calls :]]
        self.assertEqual(since, [[COUNTED], [THREE]])  # its own step and task, and nothing of the finished plan
        self.assertEqual({said: states(scene)[said] for said in KEPT}, PASSED)
        self.assertEqual(states(scene)[THREE], "fulfilled")
        self.assertEqual(len(held(scene)), 2)

    def test_a_marker_that_names_a_step_of_it_is_answered_and_takes_nothing_up(self):
        scene = self.finished()
        scene.hook("UserPromptSubmit", prompt="Make it shorter.")
        for verb in ("carries", "done"):
            for name in (self.handle(scene, KEEPS), KEEPS):
                with self.subTest(verb=verb, name=name):
                    said = scene.shell(f": frame-loop {verb} {name}", call=f"{verb}-{len(name)}")
                    told = said["hookSpecificOutput"]["additionalContext"]
                    self.assertEqual(told, words.carries_finished(name))
        self.assertIn("a change to it is a new plan", told)
        said = scene.call(lambda: scene.write("keep.py", "notes = kept\n"), tool="Write")
        self.assertIn("keep.py", said["hookSpecificOutput"]["additionalContext"])  # with no step carried
        ends(scene)
        self.stands(scene)

    def test_a_step_a_lens_found_something_in_can_still_be_mended_in_the_next_turn(self):
        found = [answer(YES, **{FIRST: NOTHING}), answer(YES[:1], **{FIRST: FOUND})]
        scene = self.finished(SCOPE, FIRST, said=found)
        self.assertEqual(held(scene), {})
        answers(scene, answer(YES[:1], **{FIRST: NOTHING}))
        scene.hook("UserPromptSubmit", prompt="Mend it.")
        done(scene, FINDS, "found = {word: notes}\n")
        out, _ = ends(scene)
        self.assertNotIn("decision", out)
        self.assertEqual({said: states(scene)[said] for said in KEPT}, PASSED)
        self.assertEqual(len(held(scene)), 1)  # and now it is finished for good

    def test_a_path_rule_of_it_holds_until_it_leaves_the_file(self):
        scene = self.finished(rule=["kept.txt"], files={"kept.txt": "one\n"})
        scene.hook("UserPromptSubmit", prompt="Go on.")
        scene.call(lambda: scene.write("kept.txt", "two\n"))
        out, block = ends(scene)
        self.assertEqual(out.get("decision"), "block")
        self.assertIn(RULE, block)
        self.assertEqual(hooks.finished(hooks.see(scene.project)), set())  # so no approval takes the rule out with it
        scene.write("kept.txt", "one\n")
        ends(scene, stop_hook_active=True)
        self.assertEqual(len(hooks.finished(hooks.see(scene.project))), 1)


@unittest.skipIf(os.name == "nt", "the command is a POSIX shell's")
class ClosedTests(unittest.TestCase):
    """The approval of a close takes each plan finished before it out of the plan file, as that of a plan does."""

    finished = FinishedTests.finished

    def test_a_close_takes_each_finished_plan_out_with_its_ticks(self):
        scene = self.finished(beside=next_plan())
        ((plan, _),) = held(scene).items()
        self.assertEqual(len(claims.plans(scene.framed())), 2)
        said = close(scene, THREE)
        self.assertIn("1 finished plan retired", said["said"])
        self.assertEqual(said["retired"], "1 finished plan retired")
        self.assertNotIn(plan, claims.plans(scene.framed()))
        self.assertEqual(states(scene)[THREE], "rest")
        (name,) = scene.lefted()
        left = json.loads((scene.project / claims.FRAME / claims.RETIRED / name).read_text("utf-8"))
        self.assertEqual({each["words"] for each in left["claims"]}, KEPT)
        ticks = json.loads((scene.where / machine.RETIRED / name).read_text("utf-8"))["ticks"]
        self.assertTrue(ticks)
        self.assertFalse(set(ticks) & hooks.see(scene.project).ticks)
        scene.hook("UserPromptSubmit", prompt="Go on.")
        self.assertNotIn(plan, held(scene))  # and the record lets go of it

    def test_a_close_that_retires_none_says_nothing_of_it(self):
        scene = planned(self)
        said = close(scene, ONE)
        self.assertNotIn("retired", said["said"])
        self.assertIsNone(said["retired"])
        self.assertEqual(scene.lefted(), [])

    def test_a_close_that_names_a_row_of_a_finished_plan_leaves_that_plan_in_its_place(self):
        with_none = {"structured_output": {}}  # no yes and no no: a step no review could answer for
        scene = planned(self)
        answers(scene, "yes", with_none, with_none, with_none)
        done(scene, KEEPS, KEEP_PY)
        done(scene, FINDS, FIND_PY)
        ends(scene)
        self.assertEqual(states(scene)[FINDS], "unreviewed")
        frame = scene.framed()
        plan = claims.plan_of(frame["claims"][0])
        with mock.patch.object(hooks, "finished", return_value={plan}):  # as one is where that step was let go
            said = close(scene, TWO)
        self.assertIsNone(said["retired"])
        self.assertEqual(states(scene)[TWO], "rest")


if __name__ == "__main__":
    unittest.main()
