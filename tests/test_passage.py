"""Finished work is not stopped without a cause: edits made before a step is named count for the step named next, text
about a marker is no marker, one file nobody can read stops nothing else, a plan's file gone and back opens no step,
each message that stops something names its cause and the way on, and a plan's last slips cost no second try."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import itertools
import json
import os
import subprocess
import unittest
from unittest import mock

from reviewed import FINDS, KEEPS, planned
from scene import Scene, entry, lay
from test_footprint import handle_for

from frameloop import claims, ledger, proposal

CALLS = itertools.count()
EARLIER = {"GIT_COMMITTER_DATE": "2026-01-01T00:00:00Z"}  # git's log of HEAD keeps whole seconds, and no call is so old


def told(out) -> str:
    """What a hook told the session alone."""
    return out.get("hookSpecificOutput", {}).get("additionalContext", "")


def begun(scene, call, tool="Bash", **more):
    """A call as the hook before it knows it, by a subagent where the host names one."""
    scene.hook("PreToolUse", tool_name=tool, tool_use_id=call, tool_input={}, **more)


def over(scene, call, tool="Bash", **more) -> str:
    """That call's end; what its result told the session."""
    return told(scene.hook("PostToolUse", tool_name=tool, tool_use_id=call, tool_input={}, tool_response={}, **more))


def edit(scene, path, text, tool="Edit", **more) -> str:
    """The session's own edit, by a call of its own; what that call's result told it."""
    call = f"edit-{next(CALLS)}"
    begun(scene, call, tool, **more)
    scene.write(path, text)
    return over(scene, call, tool, **more)


def mark(scene, said) -> str:
    """A marker in a shell call of its own; its answer."""
    return told(scene.shell(f": frame-loop {said}", call=f"mark-{next(CALLS)}"))


def back(scene):
    scene.git("checkout", "-q", "-")


def prompted(scene):
    scene.hook("UserPromptSubmit", prompt="Made up.")


def sent(scene, since=0) -> str:
    """Each line the reviews since that call were sent as change, which its number marks."""
    given = "\n".join(json.loads(call["stdin"])["patch"] for call in scene.calls()[since:])
    return "\n".join(line for line in given.split("\n") if line.startswith("["))


def state(scene, said) -> str:
    return scene.standing("", said).tension


class TakenInTests(unittest.TestCase):
    """What the session changed by its own calls while no step was carried is the work of the step it names next."""

    def setUp(self):
        self.scene = planned(self)
        self.scene.ended()
        self.keeps, self.finds = handle_for(self.scene, KEEPS), handle_for(self.scene, FINDS)
        prompted(self.scene)

    def test_an_edit_before_the_carry_is_sent_for_review_as_that_steps_change(self):
        scene = self.scene
        edit(scene, "keep.py", "EARLY = 1\n")
        mark(scene, f"carries {self.keeps}")
        edit(scene, "keep.py", "EARLY = 1\nLATE = 2\n")
        mark(scene, f"done {self.keeps}")
        said = scene.ended()
        self.assertIn("EARLY = 1", sent(scene))
        self.assertIn("LATE = 2", sent(scene))
        self.assertNotIn("task", said)
        self.assertEqual(state(scene, KEEPS), "fulfilled")

    def test_a_done_with_no_carry_before_it_takes_the_edits_in_too(self):
        scene = self.scene
        edit(scene, "keep.py", "EARLY = 1\n")
        mark(scene, f"done {self.keeps}")
        scene.ended()
        self.assertIn("EARLY = 1", sent(scene))
        self.assertEqual(state(scene, KEEPS), "fulfilled")

    def test_the_marker_names_the_files_it_took_in_and_none_where_there_are_none(self):
        scene = self.scene
        self.assertNotIn("keep.py", mark(scene, f"carries {self.finds}"))
        mark(scene, f"done {self.finds}")
        edit(scene, "keep.py", "EARLY = 1\n")
        edit(scene, "more.py", "MORE = 1\n")
        said = mark(scene, f"carries {self.keeps}")
        self.assertIn("keep.py, more.py", said)
        self.assertNotIn("keep.py", mark(scene, f"done {self.keeps}"))
        edit(scene, "keep.py", "EARLY = 2\n")
        self.assertIn("keep.py", mark(scene, f"done {self.keeps}"))

    def test_an_edit_after_a_done_is_the_next_steps_and_never_the_one_done(self):
        scene = self.scene
        mark(scene, f"carries {self.keeps}")
        edit(scene, "keep.py", "KEPT = 1\n")
        mark(scene, f"done {self.keeps}")
        edit(scene, "find.py", "FOUND = 1\n")
        mark(scene, f"carries {self.finds}")
        mark(scene, f"done {self.finds}")
        scene.ended()
        given = [json.loads(call["stdin"]) for call in scene.calls()]
        self.assertEqual(["FOUND" in each["patch"] for each in given], ["KEPT" not in each["patch"] for each in given])
        self.assertEqual(len(given), 2)

    def test_a_carry_put_right_before_any_edit_hands_on_what_it_took_in(self):
        scene = self.scene
        edit(scene, "find.py", "FOUND = 1\n")
        mark(scene, f"carries {self.keeps}")
        self.assertIn("find.py", mark(scene, f"carries {self.finds}"))
        mark(scene, f"done {self.finds}")
        scene.ended()
        self.assertEqual(len(scene.calls()), 1)
        self.assertIn("FOUND = 1", sent(scene))
        self.assertEqual(state(scene, FINDS), "fulfilled")

    def test_what_the_person_wrote_after_a_refused_call_goes_to_no_step(self):
        scene = self.scene
        begun(scene, "refused")  # refused at the host's question, so no hook after it comes
        edit(scene, "keep.py", "EARLY = 1\n")
        scene.write("other.py", "THEIRS = 1\n")
        edit(scene, "more.py", "MORE = 1\n")
        self.assertNotIn("other.py", mark(scene, f"done {self.keeps}"))
        scene.ended()
        self.assertIn("MORE = 1", sent(scene))
        self.assertNotIn("THEIRS", sent(scene))

    def test_what_the_person_wrote_after_they_stopped_a_turn_goes_to_no_step(self):
        scene = self.scene
        begun(scene, "stopped")  # stopped at the host's question, so neither its hook after nor a turn's end comes
        scene.write("other.py", "THEIRS = 1\n")
        prompted(scene)
        scene.write("another.py", "THEIRS = 2\n")
        edit(scene, "keep.py", "EARLY = 1\n")
        said = mark(scene, f"done {self.keeps}")
        self.assertIn("keep.py", said)
        self.assertNotIn("other.py", said)
        self.assertNotIn("another.py", said)

    def test_what_a_subagents_long_command_wrote_beside_the_sessions_edits_is_the_sessions(self):
        scene = self.scene
        begun(scene, "long", agent_id="helper")
        scene.write("built.py", "BUILT = 1\n")
        edit(scene, "keep.py", "EARLY = 1\n")
        scene.write("late.py", "LATE = 1\n")
        over(scene, "long", agent_id="helper")
        self.assertIn("built.py, keep.py, late.py", mark(scene, f"done {self.keeps}"))

    def test_a_call_refused_to_a_session_that_waits_for_a_subagent_takes_nothing_in(self):
        scene = self.scene
        begun(scene, "refused")
        begun(scene, "helped", tool="Agent")
        scene.write("other.py", "THEIRS = 1\n")
        edit(scene, "keep.py", "EARLY = 1\n", agent_id="helper")
        said = mark(scene, f"done {self.keeps}")
        self.assertIn("keep.py", said)
        self.assertNotIn("other.py", said)

    def test_what_another_hand_wrote_between_two_calls_goes_to_no_step(self):
        scene = self.scene
        edit(scene, "keep.py", "EARLY = 1\n")
        scene.write("other.py", "THEIRS = 1\n")  # the person's, or another session's
        edit(scene, "more.py", "MORE = 1\n")
        said = mark(scene, f"carries {self.keeps}")
        self.assertIn("keep.py, more.py", said)
        self.assertNotIn("other.py", said)
        mark(scene, f"done {self.keeps}")
        scene.ended()
        self.assertNotIn("THEIRS", sent(scene))
        self.assertIn("EARLY = 1", sent(scene))
        self.assertIn("MORE = 1", sent(scene))

    def test_another_sessions_edit_in_between_goes_to_no_step_of_this_one(self):
        scene, mine = self.scene, self.scene.session
        edit(scene, "keep.py", "EARLY = 1\n")
        scene.session = "another-session"
        prompted(scene)
        edit(scene, "other.py", "THEIRS = 1\n")
        scene.session = mine
        self.assertNotIn("other.py", mark(scene, f"carries {self.keeps}"))
        mark(scene, f"done {self.keeps}")
        scene.ended()
        self.assertIn("EARLY = 1", sent(scene))
        self.assertNotIn("THEIRS", sent(scene))

    def test_the_persons_edit_before_the_prompt_goes_to_no_step(self):
        scene = self.scene
        scene.ended()
        scene.write("mine.py", "PERSON = 1\n")
        prompted(scene)
        edit(scene, "keep.py", "EARLY = 1\n")
        mark(scene, f"done {self.keeps}")
        scene.ended()
        self.assertIn("EARLY = 1", sent(scene))
        self.assertNotIn("PERSON", sent(scene))

    def test_what_a_pull_or_a_change_of_branch_brought_goes_to_no_step(self):
        for name, move in (("a pull", ("merge", "-q", "--no-edit", "side")), ("a branch", ("checkout", "-q", "side"))):
            with self.subTest(name):
                scene = self.beside()
                edit(scene, "keep.py", "EARLY = 1\n")
                scene.call(lambda scene=scene, move=move: scene.git(*move), call="moved")
                said = mark(scene, f"done {handle_for(scene, KEEPS)}")
                self.assertIn("keep.py", said)
                self.assertNotIn("brought.py", said)
                scene.ended()
                self.assertIn("EARLY = 1", sent(scene))
                self.assertNotIn("BROUGHT", sent(scene))

    def test_a_commit_of_the_sessions_beside_what_git_brought_in_one_call_is_the_next_steps(self):
        def early(scene):
            scene.write("keep.py", "EARLY = 1\n")
            scene.commit("Early")

        def pull(scene):
            scene.git("pull", "-q", "--rebase", ".", "side")

        def clash(scene):  # both changed one file: what it says in the end is the session's
            scene.write("both.py", "BOTH = 1\nEARLY = 1\n")
            scene.commit("Early")
            scene.git("merge", "-q", "side", "-X", "ours")

        both = "keep.py"
        ways = (
            ("a pull after it", (early, pull), both),
            ("a pull before it", (pull, early), both),
            ("a merge after it", (early, lambda scene: scene.git("merge", "-q", "--no-edit", "side")), both),
            ("another branch, and back", (early, lambda scene: scene.git("checkout", "-q", "side"), back), both),
            ("a merge into its own file", (clash,), "both.py"),
        )
        for name, steps, path in ways:
            with self.subTest(name):
                scene = self.beside()
                scene.call(lambda scene=scene, steps=steps: [step(scene) for step in steps], call="one")
                said = mark(scene, f"done {handle_for(scene, KEEPS)}")
                self.assertIn(path, said)
                self.assertNotIn("brought.py", said)
                scene.ended()
                self.assertIn("EARLY = 1", sent(scene))
                self.assertNotIn("BROUGHT", sent(scene))

    def beside(self) -> Scene:
        """A plan's project with a branch beside it that holds another's commit, all made a while before any call."""
        scene = planned(self)
        with mock.patch.dict(os.environ, EARLIER):
            scene.write("both.py", "BOTH = 1\n")
            scene.commit("Before")
            scene.git("checkout", "-q", "-b", "side")
            scene.write("brought.py", "BROUGHT = 1\n")
            scene.write("both.py", "BOTH = 1\nTHEIRS = 1\n")
            scene.commit("Beside")
            scene.git("checkout", "-q", "-")
            scene.write("far.py", "FAR = 1\n")
            scene.commit("Here")  # so a merge makes a commit of its own
        scene.ended()
        prompted(scene)
        return scene

    def test_a_revert_a_pick_and_a_resolved_merge_are_the_sessions(self):
        def revert(scene):
            scene.git("revert", "--no-edit", "HEAD")

        def pick(scene):
            scene.git("cherry-pick", "side")

        def resolved(scene):
            scene.write("both.py", "BOTH = 1\nMINE = 1\n")
            scene.commit("Mine")
            self.assertRaises(subprocess.CalledProcessError, scene.git, "merge", "-q", "side")
            scene.write("both.py", "BOTH = 1\nRESOLVED = 1\n")
            scene.commit("Together")

        for name, way, holds, less in (
            ("a revert", revert, "FAR = 1", "BROUGHT"),
            ("a pick", pick, "BROUGHT = 1", "FAR"),
            ("a merge resolved", resolved, "RESOLVED = 1", "BROUGHT"),
        ):
            with self.subTest(name):
                scene = self.beside()
                scene.call(lambda scene=scene, way=way: way(scene), call="one")
                mark(scene, f"done {handle_for(scene, KEEPS)}")
                scene.ended()
                self.assertIn(holds, sent(scene))
                self.assertNotIn(less, sent(scene))

    def test_a_change_of_branch_after_a_commit_brings_what_it_brings(self):
        scene = self.beside()

        def leave():
            scene.write("both.py", "BOTH = 1\nEARLY = 1\n")
            scene.commit("Early")
            scene.git("checkout", "-q", "side")  # its own both.py

        scene.call(leave, call="one")
        self.assertNotIn("both.py", mark(scene, f"done {handle_for(scene, KEEPS)}"))

    def test_a_folder_moved_before_the_carry_is_that_steps_with_the_files_in_it(self):
        scene = self.scene
        edit(scene, "old/list.py", "LISTED = 1\n")
        mark(scene, f"done {self.finds}")
        scene.ended()
        prompted(scene)
        since = len(scene.calls())
        scene.call(lambda: (scene.project / "old").rename(scene.project / "new"), call="moved")
        self.assertIn("new/list.py, old/list.py", mark(scene, f"done {self.keeps}"))
        scene.ended()
        self.assertEqual(sent(scene, since).count("LISTED = 1"), 2)  # out of the one folder, into the other

    def test_an_edit_committed_in_its_own_call_is_the_next_steps(self):
        scene = self.scene

        def change():
            scene.write("keep.py", "EARLY = 1\n")
            scene.commit("Early")

        scene.call(change, call="committed")
        self.assertIn("keep.py", mark(scene, f"done {self.keeps}"))
        scene.ended()
        self.assertIn("EARLY = 1", sent(scene))

    def test_an_edit_of_a_call_that_failed_is_the_next_steps(self):
        scene = self.scene
        given = {"tool_name": "Bash", "tool_use_id": "failed", "tool_input": {"command": "python3 edit.py && false"}}
        scene.hook("PreToolUse", **given)
        scene.write("keep.py", "EARLY = 1\n")
        scene.hook("PostToolUseFailure", **given, error="Exit code 1")
        self.assertIn("keep.py", mark(scene, f"done {self.keeps}"))
        scene.ended()
        self.assertIn("EARLY = 1", sent(scene))

    def test_a_deletion_before_the_carry_is_that_steps(self):
        scene = self.scene
        edit(scene, "old.py", "OLD = 1\nKEPT = 1\n")
        mark(scene, f"done {self.finds}")
        scene.ended()
        prompted(scene)
        since = len(scene.calls())
        scene.call(lambda: (scene.project / "old.py").unlink(), call="gone")
        self.assertIn("old.py", mark(scene, f"done {self.keeps}"))
        scene.ended()
        self.assertIn("OLD = 1", sent(scene, since))

    def test_edits_a_turn_ended_with_are_the_step_the_next_turn_names(self):
        scene = self.scene
        edit(scene, "keep.py", "EARLY = 1\nGONE = 1\n")
        self.assertIn("task", scene.ended())  # told as before: no step has them yet
        scene.write("mine.py", "PERSON = 1\n")
        prompted(scene)
        self.assertIn("keep.py", mark(scene, f"carries {self.keeps}"))
        edit(scene, "keep.py", "EARLY = 1\nLATE = 2\n")
        mark(scene, f"done {self.keeps}")
        self.assertNotIn("keep.py", scene.ended())
        for line, there in (("EARLY = 1", True), ("LATE = 2", True), ("PERSON", False), ("GONE", False)):
            with self.subTest(line=line):
                self.assertEqual(line in sent(scene), there)
        self.assertEqual(state(scene, KEEPS), "fulfilled")
        prompted(scene)
        self.assertEqual(state(scene, KEEPS), "fulfilled")  # and it stays so as the work is read from the chain

    def test_edits_after_a_steps_done_are_taken_in_by_its_next_done_a_turn_later(self):
        scene = self.scene
        edit(scene, "keep.py", "FIRST = 1\n")
        mark(scene, f"done {self.keeps}")
        edit(scene, "keep.py", "FIRST = 1\nSECOND = 2\n")
        scene.ended()
        prompted(scene)
        since = len(scene.calls())
        mark(scene, f"done {self.keeps}")
        scene.ended()
        given = sent(scene, since)
        self.assertEqual((given.count("FIRST = 1"), given.count("SECOND = 2")), (1, 1))
        self.assertEqual(state(scene, KEEPS), "fulfilled")

    def test_a_step_beside_one_that_takes_edits_in_is_sent_its_own_change_alone(self):
        for apart in (False, True):
            with self.subTest(apart=apart):
                scene = self.scene = planned(self)
                scene.ended()
                keeps, finds = handle_for(scene, KEEPS), handle_for(scene, FINDS)
                prompted(scene)
                mark(scene, f"carries {finds}")
                edit(scene, "both.py", "B1 = 1\n")
                mark(scene, f"done {finds}")
                edit(scene, "both.py", "B1 = 1\n\nA1 = 1\n")  # the other step's, named a turn later
                scene.ended()
                if apart:  # another hand saves a file between the turns
                    scene.write("mine.py", "THEIRS = 1\n")
                prompted(scene)
                before = len(scene.calls())
                mark(scene, f"done {keeps}")
                mark(scene, f"carries {finds}")
                edit(scene, "both.py", "B1 = 1\nB2 = 2\n\nA1 = 1\n")
                mark(scene, f"done {finds}")
                scene.ended()
                asked = {json.loads(call["stdin"])["task"]: sent(scene, n) for n, call in self.after(before)}
                lines = [line.split("] ")[1] for line in asked[FINDS].splitlines()]
                self.assertEqual(lines, ["+B1 = 1", "+B2 = 2"])  # and no line of the other taken out

    def after(self, since) -> list:
        return [(n, call) for n, call in enumerate(self.scene.calls()) if n >= since]

    def test_a_plan_file_gone_after_a_done_breaks_no_turns_end(self):
        scene = self.scene
        mark(scene, f"carries {self.keeps}")
        edit(scene, "keep.py", "KEPT = 1\n")
        mark(scene, f"done {self.keeps}")
        scene.ended()
        prompted(scene)
        mark(scene, f"done {self.keeps}")
        (scene.project / claims.FRAME / "frame.json").unlink()  # as a change of branch leaves it
        self.assertNotIn("failed", scene.ended())

    def test_an_earlier_turns_edits_stay_out_past_another_sessions_turn(self):
        scene, mine = self.scene, self.scene.session
        edit(scene, "keep.py", "EARLY = 1\n")
        scene.ended()
        scene.session = "another-session"
        prompted(scene)
        scene.ended()
        scene.session = mine
        prompted(scene)
        self.assertNotIn("keep.py", mark(scene, f"done {self.keeps}"))
        scene.ended()
        self.assertEqual(scene.calls(), [])

    def test_work_before_a_plans_approval_goes_to_no_step_of_it_and_work_after_it_does(self):
        scene = self.scene
        edit(scene, "keep.py", "BEFORE = 1\n")
        scene.ended()
        starred = [entry("Z1", "A note can be starred.")], [("Notes can be starred.", ["Z1"])]
        plan = ledger.proposal_of(lay(*starred))
        ident, _ = proposal.keep(scene.where, plan)
        self.assertEqual(scene.approving(ident, "--ticked", "0")[0], 0)
        prompted(scene)
        edit(scene, "star.py", "AFTER = 1\n")
        said = mark(scene, f"done {handle_for(scene, 'Notes can be starred.')}")
        self.assertIn("star.py", said)
        self.assertNotIn("keep.py", said)
        scene.ended()
        self.assertNotIn("BEFORE", sent(scene))
        self.assertIn("AFTER = 1", sent(scene))

    def test_the_call_itself_says_its_edit_counts_for_the_step_named_next(self):
        said = edit(self.scene, "keep.py", "EARLY = 1\n")
        self.assertIn("keep.py", said)
        self.assertIn("step named next", said)
        self.assertEqual(edit(self.scene, "keep.py", "EARLY = 1\n"), "")  # nothing changed, nothing told


if __name__ == "__main__":
    unittest.main()
