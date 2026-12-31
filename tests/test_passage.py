"""Finished work is not stopped without a cause: edits made before a step is named count for the step named next, text
about a marker is no marker, one file nobody can read stops nothing else, a plan's file gone and back opens no step,
each message that stops something names its cause and the way on, and a plan's last slips cost no second try."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import copy
import itertools
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from reviewed import FINDS, KEEPS, ONE, TWO, planned, requests, tasks_asked
from scene import Scene, by_command, declared, entry, lay, never_finished, on_item
from test_footprint import handle_for

from frameloop import approval, claims, hooks, host, ledger, machine, proposal, words, work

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
    """Each line the steps' reviews since that one were sent as change."""
    return changed("\n".join(given["patch"] for given in requests(scene)[since:]))


def changed(patch) -> str:
    """The lines of it that are change, which its number marks."""
    return "\n".join(line for line in patch.split("\n") if line.startswith("["))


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
        given = requests(scene)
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
        for name, move in (
            ("a pull", ("merge", "-q", "--no-edit", "side")),
            ("a branch", ("checkout", "-q", "side")),
            ("a merge not committed yet", ("merge", "-q", "--no-commit", "side")),
        ):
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

        def settled(scene):
            scene.write("both.py", "BOTH = 1\nMINE = 1\n")
            scene.commit("Mine")
            self.assertRaises(subprocess.CalledProcessError, scene.git, "merge", "-q", "side")
            scene.write("both.py", "BOTH = 1\nRESOLVED = 1\n")

        def resolved(scene):
            settled(scene)
            scene.commit("Together")

        for name, way, holds, less in (
            ("a revert", revert, "FAR = 1", "BROUGHT"),
            ("a pick", pick, "BROUGHT = 1", "FAR"),
            ("a merge resolved", resolved, "RESOLVED = 1", "BROUGHT"),
            ("a merge resolved and not committed yet", settled, "RESOLVED = 1", "BROUGHT"),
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
        since = len(requests(scene))
        scene.call(lambda: (scene.project / "old").rename(scene.project / "new"), call="moved")
        self.assertIn("new/list.py, old/list.py", mark(scene, f"done {self.keeps}"))
        scene.ended()
        own = requests(scene)[since]["patch"]  # its own review: out of one folder, into the other
        self.assertEqual(sum(line.endswith("LISTED = 1") for line in own.split("\n") if line.startswith("[")), 2)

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
        since = len(requests(scene))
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
        since = len(requests(scene))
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
                before = len(requests(scene))
                mark(scene, f"done {keeps}")
                mark(scene, f"carries {finds}")
                edit(scene, "both.py", "B1 = 1\nB2 = 2\n\nA1 = 1\n")
                mark(scene, f"done {finds}")
                scene.ended()
                asked = {each["task"]: changed(each["patch"]) for each in requests(scene)[before:]}
                lines = [line.split("] ")[1] for line in asked[FINDS].splitlines()]
                self.assertEqual(lines, ["+B1 = 1", "+B2 = 2"])  # and no line of the other taken out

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


class MarkerReadTests(unittest.TestCase):
    """A call of markers alone is read, however it writes their names; text that only tells of a marker is left alone,
    and a marker beside another command is told that it was not read."""

    @classmethod
    def setUpClass(cls):
        cls.told_of = (
            "grep -rn ': frame-loop carries' docs",
            'echo ": frame-loop done {h}" >> notes.md',
            "cat > notes.md <<'EOF'\nWrite it so:\n: frame-loop carries {h}\nEOF\nwc -l notes.md",
            "cat <<-END > notes.md\n\t: frame-loop done {h}\n\tEND",
            "python3 -c 'print(\": frame-loop done {h}\")'",
            "make test  # then : frame-loop done {h}",
            "# : frame-loop carries {h}\nmake test",
            "git commit -m 'Tell of\n: frame-loop carries {h}\nin the page'",
            "sed -i '' 's/: frame-loop carries/x/' page.md",
            "echo don\\'t : frame-loop carries {h}",
        )

    def setUp(self):
        self.scene = planned(self)
        self.scene.ended()
        self.keeps, self.finds = handle_for(self.scene, KEEPS), handle_for(self.scene, FINDS)
        prompted(self.scene)

    def ran(self, command, name="PostToolUse") -> str:
        given = {"tool_name": "Bash", "tool_use_id": f"ran-{next(CALLS)}", "tool_input": {"command": command}}
        self.scene.hook("PreToolUse", **given)
        return told(self.scene.hook(name, **given))

    def read(self) -> list:
        rows = [row for row in machine.logged(self.scene.where) if row.get("event") == "marker" and row.get("tree")]
        plan = claims.plan_of(self.scene.row("", KEEPS))
        named = {claims.claim_id("", said, plan): said for said in (KEEPS, FINDS)}
        return [(row["verb"], named[row["claim"]]) for row in rows]

    def test_a_call_that_only_tells_of_a_marker_is_told_nothing_and_declares_nothing(self):
        for command in self.told_of:
            for name in ("PostToolUse", "PostToolUseFailure"):
                with self.subTest(command=command, name=name):
                    self.assertEqual(self.ran(command.replace("{h}", self.keeps), name), "")
        self.assertEqual(self.read(), [])

    def test_two_markers_in_one_call_are_both_read_in_their_order(self):
        for joined in ("\n", " && ", "; ", "\n\n"):
            with self.subTest(joined=joined):
                before = len(self.read())
                said = self.ran(f": frame-loop done {self.keeps}{joined}: frame-loop carries {self.finds}")
                self.assertEqual(self.read()[before:], [("done", KEEPS), ("carries", FINDS)])
                self.assertEqual([KEEPS in line for line in said.splitlines()], [True, False])

    def test_the_edits_before_two_markers_go_to_the_first_of_them(self):
        edit(self.scene, "keep.py", "EARLY = 1\n")
        first, second = self.ran(f": frame-loop done {self.keeps}\n: frame-loop carries {self.finds}").splitlines()
        self.assertIn("keep.py", first)
        self.assertNotIn("keep.py", second)
        self.scene.ended()
        self.assertIn("EARLY = 1", sent(self.scene))
        self.assertEqual(state(self.scene, KEEPS), "fulfilled")

    def test_a_marker_that_names_two_steps_is_told_both_and_takes_neither(self):
        for said in (f"{self.keeps} {self.finds}", f"{self.keeps}, {self.finds}", f"{self.keeps} and {self.finds}"):
            with self.subTest(said=said):
                told_ = self.ran(f": frame-loop done {said}")
                self.assertIn("names several rows, name one by its handle", told_)
                self.assertIn(f"«{KEEPS}»", told_)
                self.assertIn(f"«{FINDS}»", told_)
        self.assertEqual(self.read(), [])

    def test_a_handle_said_twice_or_with_a_comma_after_it_is_one_step(self):
        for said in (f"{self.keeps},", f"{self.keeps}, {self.keeps}"):
            with self.subTest(said=said):
                before = len(self.read())
                self.ran(f": frame-loop done {said}")
                self.assertEqual(self.read()[before:], [("done", KEEPS)])

    def test_a_name_with_a_bracket_the_shell_may_run_is_no_marker(self):
        for said in (f"{self.keeps} =(touch x)", f"{self.keeps} $(touch x)", f"{self.keeps} *(e:touch:)"):
            with self.subTest(said=said):
                self.assertIn("beside another command", self.ran(f": frame-loop done {said}"))
        self.assertEqual(self.read(), [])

    def test_a_marker_is_read_however_its_name_is_written(self):
        h = self.keeps
        names = (
            h,
            f"'{h}'",
            f'"{h}"',
            f"«{h}»",
            f"“{h}”",
            h.upper(),
            f"handle: {h}",
            f"handle {h}",
            f"{h}  # the list",
        )
        names += (f"«{KEEPS}»", f'"{KEEPS}"', f"{h} {KEEPS}", f"'{h} · {KEEPS}'", KEEPS.lower())
        for name in names:
            with self.subTest(name=name):
                before = len(self.read())
                self.assertIn(KEEPS, self.ran(f": frame-loop carries {name}"))
                self.assertEqual(self.read()[before:], [("carries", KEEPS)])

    def test_a_marker_beside_another_command_is_told_it_was_not_read(self):
        h = self.keeps
        beside = (
            f": frame-loop carries {h} && make test",
            f"cd src; : frame-loop carries {h}",
            f"make test\n: frame-loop done {h}",
            f"if true; then : frame-loop done {h}; fi",
            f"(: frame-loop done {h})",
            f": frame-loop done {h} > done.txt",
            ': frame-loop done "$(cat handle)"',
            ": frame-loop done `cat handle`",
        )
        for command in beside:
            with self.subTest(command=command):
                self.assertIn("not read", self.ran(command))
        self.assertEqual(self.read(), [])

    def test_two_markers_alone_are_allowed_without_asking_and_no_more_than_that(self):
        both = f": frame-loop done {self.keeps}\n: frame-loop carries {self.finds}"
        for command, answer in ((both, "allow"), (both + "\n", "allow"), (both + "\ntouch x", None)):
            with self.subTest(command=command):
                out = self.scene.hook(
                    "PreToolUse", tool_name="Bash", tool_use_id=f"asked-{next(CALLS)}", tool_input={"command": command}
                )
                self.assertEqual((out.get("hookSpecificOutput") or {}).get("permissionDecision"), answer)


@unittest.skipIf(host.WINDOWS or os.geteuid() == 0, "a file its owner cannot read needs POSIX modes, and no root")
class UnreadableTests(unittest.TestCase):
    """A file nobody can read is left as it was last read and named, and all else is checked; a step whose own file it
    is reads not read, and never passed."""

    def setUp(self):
        self.scene = planned(self)
        self.scene.ended()
        self.keeps, self.finds = handle_for(self.scene, KEEPS), handle_for(self.scene, FINDS)
        prompted(self.scene)

    def shut(self, path, mode=0o000):
        at = self.scene.project / path
        self.addCleanup(lambda: at.exists() and at.chmod(0o755 if at.is_dir() else 0o644))
        at.chmod(mode)

    def kept(self, said=KEEPS, path="keep.py", handle=None, **more) -> str:
        """A turn that does one step whole, and what its end told."""
        mark(self.scene, f"carries {handle or self.keeps}")
        edit(self.scene, path, "KEPT = 1\n")
        mark(self.scene, f"done {handle or self.keeps}")
        return self.scene.ended()

    def test_a_file_beside_the_steps_is_named_and_the_step_is_reviewed_and_passes(self):
        scene = self.scene
        scene.write("private.key", "made up\n")
        self.shut("private.key")
        scene.ended()
        prompted(scene)
        said = self.kept()
        self.assertIn("private.key · unreadable", said)
        self.assertNotIn("GitFailed", said)
        self.assertIn("KEPT = 1", sent(scene))
        self.assertEqual(state(scene, KEEPS), "fulfilled")

    def test_the_person_is_told_of_it_once_and_the_session_each_time(self):
        scene = self.scene
        scene.write("private.key", "made up\n")
        self.shut("private.key")
        told_of = []
        for text in ("A = 1\n", "A = 2\n"):
            prompted(scene)
            scene.write("beside.py", text)
            person = scene.hook("Stop", stop_hook_active=False)
            row = [each for each in machine.logged(scene.where) if each.get("event") == "turn"][-1]
            told_of.append(("private.key" in json.dumps(person), "private.key" in row["said"]))
        self.assertEqual(told_of, [(True, True), (False, True)])

    def test_a_steps_new_file_nobody_can_read_leaves_the_step_not_read_until_it_can_be(self):
        scene = self.scene
        mark(scene, f"carries {self.keeps}")
        edit(scene, "keep.py", "KEPT = 1\n")
        scene.call(lambda: (scene.write("shut.py", "SHUT = 1\n"), self.shut("shut.py")), call="shut")
        mark(scene, f"done {self.keeps}")
        said = scene.ended()
        self.assertIn("shut.py", said)
        self.assertEqual((scene.calls(), state(scene, KEEPS)), ([], "unread"))
        prompted(scene)
        self.assertEqual(state(scene, KEEPS), "unread")
        scene.call(lambda: self.shut("shut.py", 0o644), call="opened")
        mark(scene, f"done {self.keeps}")
        scene.ended()
        self.assertIn("SHUT = 1", sent(scene))
        self.assertIn("KEPT = 1", sent(scene))
        self.assertEqual(state(scene, KEEPS), "fulfilled")

    def test_a_done_with_only_such_a_file_is_not_read_and_never_taken_for_no_work(self):
        scene = self.scene
        scene.call(lambda: (scene.write("shut.py", "SHUT = 1\n"), self.shut("shut.py")), call="shut")
        mark(scene, f"done {self.keeps}")
        self.assertIn("shut.py", scene.ended())
        self.assertEqual((scene.calls(), state(scene, KEEPS)), ([], "unread"))

    def test_a_passed_steps_file_nobody_can_read_now_is_not_read_and_passes_again_with_no_call(self):
        scene = self.scene
        self.kept()
        self.assertEqual(state(scene, KEEPS), "fulfilled")
        self.shut("keep.py")
        prompted(scene)
        self.assertEqual(state(scene, KEEPS), "unread")
        scene.ended()
        self.assertEqual(state(scene, KEEPS), "unread")
        self.shut("keep.py", 0o644)
        prompted(scene)
        self.assertEqual((len(scene.calls()), state(scene, KEEPS)), (1, "fulfilled"))

    def test_a_tracked_file_in_a_folder_nobody_can_open_stays_as_it_was(self):
        scene = self.scene
        self.kept(path="data/keep.py")
        prompted(scene)
        self.shut("data")
        said = self.kept(FINDS, "find.py", self.finds)
        self.assertIn("data/keep.py · unreadable", said)
        self.assertEqual((state(scene, KEEPS), state(scene, FINDS)), ("unread", "fulfilled"))

    def test_a_folder_nobody_can_open_and_a_file_beside_it_are_both_named(self):
        scene = self.scene
        self.kept(path="data/keep.py")
        scene.write("private.key", "made up\n")
        prompted(scene)
        self.shut("data")
        self.shut("private.key")
        self.assertIn("data/keep.py, private.key · unreadable", self.kept(FINDS, "find.py", self.finds))
        self.assertEqual((state(scene, KEEPS), state(scene, FINDS)), ("unread", "fulfilled"))

    def test_a_file_opened_by_the_person_opens_its_step_whose_next_done_sends_it(self):
        scene = self.scene
        mark(scene, f"carries {self.keeps}")
        scene.call(lambda: (scene.write("shut.py", "SHUT = 1\n"), self.shut("shut.py")), call="shut")
        mark(scene, f"done {self.keeps}")
        scene.ended()
        self.shut("shut.py", 0o644)
        prompted(scene)
        self.assertEqual(state(scene, KEEPS), "opened")
        mark(scene, f"done {self.keeps}")
        scene.ended()
        self.assertIn("+SHUT = 1", sent(scene).replace("+ ", "+"))
        self.assertEqual(state(scene, KEEPS), "fulfilled")

    def test_a_file_a_step_changed_and_closed_is_its_own_and_not_read(self):
        scene = self.scene
        self.kept(FINDS, "find.py", self.finds)
        prompted(scene)
        mark(scene, f"carries {self.keeps}")
        scene.call(lambda: (scene.write("find.py", "FOUND = 2\n"), self.shut("find.py")), call="shut")
        mark(scene, f"done {self.keeps}")
        self.assertIn("find.py · unreadable", scene.ended())
        self.assertEqual((len(scene.calls()), state(scene, KEEPS)), (1, "unread"))

    def test_a_file_git_hides_is_named_too_and_a_closed_file_is_no_change_from_turn_to_turn(self):
        scene = self.scene
        (scene.project / ".git" / "info" / "exclude").write_text("hidden.py\n")
        scene.write("hidden.py", "HIDDEN = 1\n")
        self.shut("hidden.py")
        self.assertIn("hidden.py · unreadable", scene.ended())
        trees = {work.snapshot(scene.project, scene.where) for _ in range(3)}
        self.assertEqual((len(trees), work.unread(scene.where)), (1, ["hidden.py"]))
        self.shut("hidden.py", 0o644)
        self.assertNotIn(work.snapshot(scene.project, scene.where), trees)
        self.assertEqual(work.unread(scene.where), [])

    def rewritten(self, path, text):
        """A call that opens a closed file, writes it, and closes it again."""
        self.scene.call(
            lambda: (self.shut(path, 0o644), self.scene.write(path, text), self.shut(path)), call=f"again-{path}"
        )

    def test_a_file_a_step_rewrote_while_it_stayed_closed_is_not_read_until_it_is_sent(self):
        scene = self.scene
        scene.write("conf.py", "OLD = 1\n")
        self.shut("conf.py")
        scene.ended()
        prompted(scene)
        mark(scene, f"carries {self.keeps}")
        edit(scene, "keep.py", "KEPT = 1\n")
        self.rewritten("conf.py", "HOLE = 1\n")
        mark(scene, f"done {self.keeps}")
        scene.ended()
        self.assertEqual((scene.calls(), state(scene, KEEPS)), ([], "unread"))
        self.shut("conf.py", 0o644)
        prompted(scene)
        mark(scene, f"done {self.keeps}")
        scene.ended()
        self.assertIn("HOLE = 1", sent(scene))
        self.assertIn("KEPT = 1", sent(scene))
        self.assertNotIn("unread", sent(scene))
        self.assertEqual(state(scene, KEEPS), "fulfilled")

    def test_a_closed_file_two_steps_wrote_is_the_last_ones(self):
        scene = self.scene
        mark(scene, f"carries {self.keeps}")
        edit(scene, "keep.py", "KEPT = 1\n")
        scene.call(lambda: (scene.write("conf.py", "ONE = 1\n"), self.shut("conf.py")), call="shut")
        mark(scene, f"done {self.keeps}")
        scene.ended()
        prompted(scene)
        mark(scene, f"carries {self.finds}")
        edit(scene, "find.py", "FOUND = 1\n")
        self.rewritten("conf.py", "TWO = 2\n")
        mark(scene, f"done {self.finds}")
        scene.ended()
        self.assertEqual((len(scene.calls()), state(scene, FINDS)), (1, "unread"))
        self.assertNotIn("conf.py", sent(scene))  # the first step's review, whose file it is no more
        self.shut("conf.py", 0o644)
        prompted(scene)
        mark(scene, f"done {self.finds}")
        scene.ended()
        self.assertIn("TWO = 2", sent(scene))
        self.assertEqual(state(scene, FINDS), "fulfilled")

    def test_lines_that_stood_before_a_file_was_closed_stay_their_steps(self):
        for text in ("KEPT = 1\n", "KEPT = 1\n\n# theirs\n"):
            with self.subTest(text=text):
                self.setUp()
                scene = self.scene
                self.kept()
                scene.write("keep.py", text)  # another hand's
                self.shut("keep.py")
                prompted(scene)
                scene.ended()
                self.shut("keep.py", 0o644)
                prompted(scene)
                self.assertEqual((len(scene.calls()), state(scene, KEEPS)), (1, "fulfilled"))
                mark(scene, f"done {self.keeps}")
                scene.ended()
                self.assertEqual(state(scene, KEEPS), "fulfilled")

    def test_a_steps_closed_file_opened_while_another_is_carried_stays_the_steps(self):
        scene = self.scene
        scene.write("shut.py", "FIRST = 1\n")
        prompted(scene)
        mark(scene, f"carries {self.keeps}")
        scene.call(lambda: (scene.write("shut.py", "FIRST = 1\nMINE = 1\n"), self.shut("shut.py")), call="shut")
        mark(scene, f"done {self.keeps}")
        scene.ended()
        prompted(scene)
        mark(scene, f"carries {self.finds}")
        scene.call(lambda: self.shut("shut.py", 0o644), call="opened")
        edit(scene, "find.py", "FOUND = 1\n")
        mark(scene, f"done {self.finds}")
        mark(scene, f"done {self.keeps}")
        scene.ended()
        given = [each["patch"] for each in requests(scene)]
        self.assertEqual([("FOUND" in each, "+MINE = 1" in each) for each in given], [(False, True), (True, False)])
        self.assertNotIn("+FIRST", "".join(given))
        self.assertEqual((state(scene, KEEPS), state(scene, FINDS)), ("fulfilled", "fulfilled"))

    def test_a_steps_own_closed_file_deleted_by_it_leaves_the_step_passed(self):
        scene = self.scene
        mark(scene, f"carries {self.keeps}")
        edit(scene, "keep.py", "KEPT = 1\n")
        scene.call(lambda: (scene.write("shut.py", "MINE = 1\n"), self.shut("shut.py")), call="shut")
        mark(scene, f"done {self.keeps}")
        scene.ended()
        prompted(scene)
        mark(scene, f"carries {self.keeps}")
        scene.call(lambda: (scene.project / "shut.py").unlink(), call="gone")
        mark(scene, f"done {self.keeps}")
        scene.ended()
        self.assertEqual(state(scene, KEEPS), "fulfilled")
        prompted(scene)
        self.assertEqual(state(scene, KEEPS), "fulfilled")

    def test_a_folder_nobody_can_open_is_named_where_git_knows_no_file_in_it(self):
        scene = self.scene
        scene.write("shut in/hole.py", "HOLE = 1\n")
        self.shut("shut in")
        self.assertIn("shut in/ · unreadable", self.kept())
        self.shut("shut in", 0o755)
        prompted(scene)
        self.assertNotIn("unreadable", hooks.told(hooks.see(scene.project), whole=True))

    def test_a_folder_git_ignores_is_not_named(self):
        scene = self.scene
        scene.write(".gitignore", "data/\n")
        scene.write("data/hole.py", "HOLE = 1\n")
        self.shut("data")
        self.assertNotIn("unreadable", self.kept())

    def test_a_hidden_file_no_review_is_sent_leaves_its_step_to_be_read_while_it_is_closed(self):
        scene = self.scene
        (scene.project / ".git" / "info" / "exclude").write_text("local.py\n")
        mark(scene, f"carries {self.keeps}")
        edit(scene, "keep.py", "KEPT = 1\n")
        scene.call(lambda: (scene.write("local.py", "L = 1\n"), self.shut("local.py")), call="shut")
        mark(scene, f"done {self.keeps}")
        scene.ended()
        self.assertEqual((len(scene.calls()), state(scene, KEEPS)), (1, "fulfilled"))
        self.assertNotIn("L = 1", sent(scene))

    def test_a_file_replaced_by_an_older_closed_one_is_not_read(self):
        scene = self.scene
        scene.write("conf.py", "OLD = 1\n")
        scene.commit()
        scene.ended()
        prompted(scene)
        new = scene.outside / "new.py"
        new.write_text("REPLACED = 1\n")
        os.utime(new, (1e9, 1e9))
        new.chmod(0)
        mark(scene, f"carries {self.keeps}")
        edit(scene, "keep.py", "KEPT = 1\n")
        scene.call(lambda: os.replace(new, scene.project / "conf.py"), call="replaced")
        self.addCleanup(lambda: (scene.project / "conf.py").chmod(0o644))
        mark(scene, f"done {self.keeps}")
        scene.ended()
        self.assertEqual((scene.calls(), state(scene, KEEPS)), ([], "unread"))

    def test_the_status_names_it_while_it_stands(self):
        scene = self.scene
        self.kept()
        self.shut("keep.py")
        told_ = hooks.told(hooks.see(scene.project), whole=True)
        self.assertIn("frame-loop: keep.py · unreadable · make it readable, or have Git ignore it", told_)
        self.assertIn("a file of it is unreadable", told_)  # why its step's row is not read
        self.shut("keep.py", 0o644)
        self.assertNotIn("unreadable", hooks.told(hooks.see(scene.project), whole=True))

    def test_git_failing_for_another_cause_is_still_told_as_a_failure(self):
        scene = self.scene
        asked = work.git
        with mock.patch.object(work, "git", lambda *args, **more: None if "add" in args else asked(*args, **more)):
            scene.write("beside.py", "A = 1\n")
            said = scene.ended()
        self.assertIn("failed", said)
        self.assertNotIn("unreadable", said)


ORDER, SHOWN = "The list keeps the order.", "The list is kept."  # a row and the step of a second plan


class PlanFileTests(unittest.TestCase):
    """Each plan stands or waits by its own rows: a plan's file gone and back, as another branch leaves it, opens no
    step done before, and what the tool wrote itself is never told as another hand's."""

    def setUp(self):
        self.scene = planned(self)
        self.scene.ended()
        self.keeps, self.finds = handle_for(self.scene, KEEPS), handle_for(self.scene, FINDS)
        self.file = self.scene.project / claims.FRAME / "frame.json"
        prompted(self.scene)

    def whole(self, handle, path, text="KEPT = 1\n", scene=None) -> str:
        """A turn that does one step whole, and what its end told."""
        scene = scene or self.scene
        mark(scene, f"carries {handle}")
        edit(scene, path, text)
        mark(scene, f"done {handle}")
        return scene.ended()

    def away(self) -> str:
        """The plan's file gone for a turn that changes the work; its text."""
        held = self.file.read_text("utf-8")
        self.file.unlink()
        prompted(self.scene)
        edit(self.scene, "beside.py", "A = 1\n")
        self.scene.ended()
        return held

    def second(self, unfinished: bool = False) -> str:
        """Another plan approved over the frame as it stands, with a step more that nobody does where it is to stay
        `unfinished`; the handle of its step."""
        more = [entry("M", DATED)] if unfinished else []
        steps_ = [(SHOWN, ["R"]), *([("Each note says when it was made.", ["M"])] if unfinished else [])]
        held = self.scene.propose(lay([entry("R", ORDER), *more], steps_), current=True)
        self.assertEqual(self.scene.approving(held["id"], "--ticked", ",".join("01"[: len(steps_)]))[0], 0)
        prompted(self.scene)
        return handle_for(self.scene, SHOWN)

    def less_finds(self) -> dict:
        """The frame less one step of the first plan, as another hand takes it out."""
        frame = json.loads(self.file.read_text("utf-8"))
        frame["claims"] = [each for each in frame["claims"] if each["words"] != FINDS]
        frame["holds"] = [each for each in frame["holds"] if each.get("piece") != FINDS]
        return frame

    def test_a_plan_back_from_another_branch_stands_as_it_did_and_no_review_is_told_as_anothers(self):
        scene = self.scene
        self.whole(self.keeps, "keep.py")
        held = self.away()
        self.file.write_text(held, "utf-8")
        said = told(scene.hook("UserPromptSubmit", prompt="Back."))
        self.assertIn("beside.py", said)  # the turn's end before, told now, and nothing of the plan's own files
        self.assertNotIn("another hand", said)
        self.assertNotIn("· not approved", said)
        self.assertEqual((len(scene.calls()), state(scene, KEEPS)), (1, "fulfilled"))

    def test_a_step_that_took_lines_out_stands_too_after_turns_without_its_plan(self):
        scene = self.scene
        scene.write("keep.py", "OLD = 1\nKEPT = 1\nLAST = 1\n")
        prompted(scene)
        self.whole(self.keeps, "keep.py", "KEPT = 1\nLAST = 1\n")
        self.assertEqual(state(scene, KEEPS), "fulfilled")
        held = self.away()
        self.second()
        edit(scene, "more.py", "MORE = 1\n")
        scene.ended()
        self.file.write_text(held, "utf-8")
        prompted(scene)
        self.assertEqual(state(scene, KEEPS), "fulfilled")

    def test_a_plan_missing_from_the_file_waits_while_the_others_are_checked(self):
        scene = self.scene
        self.whole(self.keeps, "keep.py")
        held = self.away()
        shown = self.second()  # the first plan is not in the file now
        self.whole(shown, "shown.py")
        self.assertEqual((len(scene.calls()), state(scene, SHOWN)), (2, "fulfilled"))
        self.file.write_text(held, "utf-8")  # and now the second is not
        prompted(scene)
        self.assertEqual(state(scene, KEEPS), "fulfilled")
        self.whole(self.finds, "find.py")
        self.assertEqual((len(requests(scene)), state(scene, FINDS), state(scene, ONE)), (3, "fulfilled", "fulfilled"))
        self.assertEqual(tasks_asked(scene), [[ONE, TWO]])  # the other plan has a step alone, and no task
        self.assertNotIn("ready", hooks.told(hooks.see(scene.project), whole=True))

    def test_a_row_taken_out_of_a_plan_opens_that_plan_alone(self):
        scene = self.scene
        self.whole(self.keeps, "keep.py")
        shown = self.second()
        self.whole(shown, "shown.py")
        self.file.write_text(claims.canonical(self.less_finds()), "utf-8")
        prompted(scene)
        self.assertEqual((state(scene, KEEPS), state(scene, SHOWN)), ("open", "fulfilled"))

    def test_a_row_no_kept_proposal_names_opens_every_plan(self):
        never_finished(self)
        scene = self.scene
        self.whole(self.keeps, "keep.py")
        self.whole(self.second(), "shown.py")
        for path in (scene.where / machine.PROPOSALS).glob("*.json"):
            path.unlink()
        self.file.write_text(claims.canonical(self.less_finds()), "utf-8")
        prompted(scene)
        self.assertEqual((state(scene, KEEPS), state(scene, SHOWN)), ("open", "open"))

    def test_a_draft_never_approved_takes_no_missing_step_on_itself(self):
        scene = Scene(self)
        both = drafted(entry("S2", DATED, rests=[on_item("T1")]), order=[(SORTED, ("S1",)), (SHOWN, ("S2",))])
        other = Scene(self, "other")
        held = other.propose(both, current=True)
        self.assertEqual(other.approving(held["id"], "--ticked", "0,1,2")[0], 0)
        scene.propose(both, current=True)  # the same plan laid out here once, and left
        scene.frame(scene.with_plan(other.framed(), "b" * 16))
        scene.commit()
        taken = lay([], [], title="Take it on", reason={"words": "It goes on here.", "about": [ORDER]})
        self.assertEqual(scene.approving(scene.propose(taken, current=True)["id"], "--ticked", "0,1,2")[0], 0)
        frame = scene.framed()
        frame["claims"] = [each for each in frame["claims"] if each["words"] != SHOWN]
        scene.frame(frame)
        machine.set_switch(scene.where, True)
        prompted(scene)
        self.whole(handle_for(scene, SORTED), "order.py", scene=scene)
        self.assertEqual((state(scene, SORTED), state(scene, ORDER)), ("open", "open"))
        self.assertEqual(hooks.finished(hooks.see(scene.project)), set())  # so no approval retires it as passed

    def test_a_row_the_person_closed_is_known_by_its_plan_too(self):
        scene = self.scene
        self.whole(self.keeps, "keep.py")
        self.whole(self.second(unfinished=True), "shown.py")  # a finished one would leave as the row is closed
        why = {"words": "It is not needed · any more.", "about": [FINDS]}
        closing = scene.propose(lay([], [], title="Close it", reason=why), current=True)
        self.assertEqual(scene.approving(closing["id"], "--ticked", "0")[0], 0)
        self.file.write_text(claims.canonical(self.less_finds()), "utf-8")
        prompted(scene)
        self.assertEqual((state(scene, KEEPS), state(scene, SHOWN)), ("open", "fulfilled"))

    def test_a_row_the_person_replaced_is_told_as_it_comes_back_and_each_stays_theirs(self):
        def said_newest(draft):
            draft["items"][1]["words"] = draft["items"][1]["check"]["words"] = NEWEST

        def run_otherwise(draft):
            draft["items"][2]["check"]["command"] = "test -d ."

        ran = entry("C1", "The tests pass.", by_command("The tests pass.", "true"), [on_item("T1")])
        for name, change, stands in (("a row", said_newest, "unread"), ("a command", run_otherwise, "open")):
            scene = Scene(self)
            sent = drafted(copy.deepcopy(ran), order=[(SORTED, ("S1", "C1"))])
            first = scene.propose(sent, current=True)
            self.assertEqual(scene.approving(first["id"], "--ticked", "0,1")[0], 0)
            old = scene.framed()
            scene.hook("UserPromptSubmit", prompt="Say it plainly.")
            again = {**copy.deepcopy(sent), "reason": {"words": "It said too little.", "about": SORTED}}
            change(again)
            second = scene.propose(again, current=True)
            self.assertEqual(second["faults"], [])
            self.assertEqual(scene.approving(second["id"], "--ticked", "0,1")[0], 0)
            self.assertNotIn("not approved", told(scene.hook("UserPromptSubmit", prompt="Go on.")))
            new = scene.framed()
            for turn in ("one way", "and again"):  # as from the branch of one version to that of the other, and back
                with self.subTest(name, turn=turn):
                    scene.frame(old)
                    said = told(scene.hook("UserPromptSubmit", prompt="And now."))
                    self.assertIn("frame.json · changed after frame-loop's last look · not approved", said)
                    self.assertEqual(state(scene, SORTED), stands)  # theirs, as they approved it before
                    scene.frame(new)
                    self.assertNotIn("not approved", told(scene.hook("UserPromptSubmit", prompt="And back.")))
                    self.assertEqual(state(scene, SORTED), "unread")

    def test_a_draft_never_approved_is_no_later_version_of_a_row(self):
        scene = Scene(self)

        def laid(*rests, **more):  # the same words each time, and other rows it rests on
            sent = drafted(declared("T2", DATES), **more)
            sent["items"][1]["rests"] = [on_item(each) for each in rests]
            return sent

        def kept(sent):
            said = scene.propose(sent, current=True)
            self.assertEqual(said["faults"], [])
            return said["id"]

        reason = {"words": "It served the wrong task.", "about": SORTED}
        frames = []
        for sent in (laid("T1", "T2"), {**laid("T2", "T1"), "reason": reason}):
            self.assertEqual(scene.approving(kept(sent), "--ticked", "0,1,2")[0], 0)
            frames.append(scene.framed())
            scene.hook("UserPromptSubmit", prompt="Go on.")
        self.assertNotEqual(*frames)
        kept({**laid("T1", "T2"), "reason": reason})  # as the first, and no OK
        for frame, silent in ((frames[0], False), (frames[1], True)):
            scene.frame(frame)
            said = told(scene.hook("UserPromptSubmit", prompt="And now."))
            self.assertEqual("not approved" not in said, silent, said)

    def test_no_older_version_of_a_finished_plan_counts_as_its_file_comes_back(self):
        scene = Scene(self)
        machine.set_switch(scene.where, True)
        scene.fakes(claude={"reviews": ["yes"]})
        ran = entry("C1", "The tests pass.", by_command("The tests pass.", "true"), [on_item("T1")])
        sent = drafted(ran, order=[(SORTED, ("S1", "C1"))])
        again = {**copy.deepcopy(sent), "reason": {"words": "It said too little.", "about": SORTED}}
        again["items"][1]["words"] = again["items"][1]["check"]["words"] = NEWEST
        again["items"][2]["check"]["command"] = "test -d ."
        other = lay([entry("R", "A search finds a note.")], [("Notes can be searched.", ["R"])])
        olds = []
        for draft, items in ((sent, "0,1"), (again, "0,1"), (other, "0")):
            if draft is other:  # the plan is done with, so it leaves as this one is approved
                self.whole(handle_for(scene, SORTED), "keep.py", scene=scene)
                scene.hook("UserPromptSubmit", prompt="And a search.")
            said = scene.propose(draft, current=True)
            self.assertEqual(said["faults"], [])
            self.assertEqual(scene.approving(said["id"], "--ticked", items)[0], 0)
            olds.append(scene.framed())
            scene.hook("UserPromptSubmit", prompt="Go on.")
        self.assertNotIn(SORTED, [claim["words"] for claim in olds[2]["claims"]])
        self.assertEqual(sorted(approval.read(scene.where).ticks), sorted(claims.ticks("", olds[2])))
        for old in olds[:2]:  # each as by checking out an older commit
            scene.frame(old)
            self.assertIn("not approved", told(scene.hook("UserPromptSubmit", prompt="And now.")))
            self.assertIn("1 plan approved elsewhere", hooks.told(hooks.see(scene.project), whole=True))

    def test_a_review_another_hand_wrote_while_its_plan_was_away_is_told_and_never_counts(self):
        scene = self.scene
        self.whole(self.keeps, "keep.py")
        held = self.away()
        kept = next(path for path in (scene.where / machine.REVIEWS).rglob("*.json"))
        kept.write_text(kept.read_text("utf-8").replace("yes", "yes "), "utf-8")
        self.file.write_text(held, "utf-8")
        said = told(scene.hook("UserPromptSubmit", prompt="Back."))
        self.assertIn("another hand", said)
        self.assertEqual(state(scene, KEEPS), "unread")


class CauseTests(unittest.TestCase):
    """What stops something says its one cause and the way on: a plan file git left in conflict, or cut short, by its
    line; a failure of git's in its own last line; and a marker not read by what kept it from being read."""

    def setUp(self):
        self.scene = planned(self)
        self.scene.ended()
        self.keeps, self.finds = handle_for(self.scene, KEEPS), handle_for(self.scene, FINDS)
        self.file = self.scene.project / claims.FRAME / "frame.json"
        prompted(self.scene)

    def fault(self) -> str:
        return hooks.see(self.scene.project).tree.faults[""]

    def test_a_plan_file_in_conflict_is_told_by_its_line_and_what_settles_it(self):
        held = self.file.read_text("utf-8")
        cut = held.index('"claims"')
        self.file.write_text(
            f"{held[:cut]}\n<<<<<<< HEAD\n{held[cut:]}\n=======\n{held[cut:]}\n>>>>>>> theirs\n", "utf-8"
        )
        line = 1 + self.file.read_text("utf-8")[: self.file.read_text("utf-8").index("<<<<<<<")].count("\n")
        self.assertEqual(
            self.fault(),
            f"frame-loop: .frame/frame.json · merge conflict at line {line}, to settle with both sides kept · left out",
        )
        edit(self.scene, "beside.py", "A = 1\n")
        self.assertIn(self.fault(), json.dumps(self.scene.hook("Stop", stop_hook_active=False), ensure_ascii=False))

    def test_a_plan_file_that_is_no_json_or_no_text_is_told_by_its_line(self):
        held = self.file.read_bytes()
        lines = held.count(b"\n")
        for text, said in (
            (held[: held.rindex(b"}")], f"not JSON at line {lines}, to correct there"),
            (b'{\n"version": 2,\n"claims": [,\n', "not JSON at line 3, to correct there"),
            (b'{\n"version": "\xff"}\n', "not UTF-8 text at line 2, to correct there"),
        ):
            with self.subTest(said):
                self.file.write_bytes(text)
                self.assertEqual(self.fault(), f"frame-loop: .frame/frame.json · {said} · left out")

    def test_git_failing_in_mid_session_is_told_once_in_its_own_last_line(self):
        scene = self.scene
        for path, text, said in (
            (".git/config", "[broken\n", "bad config line 1 in file .git/config"),
            (".git/HEAD", "nonsense\n", "not a git repository"),
        ):
            with self.subTest(path):
                at = scene.project / path
                held = at.read_text("utf-8")
                at.write_text(text, "utf-8")
                first = scene.hook("UserPromptSubmit", prompt="Made up.").get("systemMessage", "")
                self.assertIn("frame-loop: Git · failed («fatal: ", first)
                self.assertIn(said, first)
                self.assertEqual(scene.hook("UserPromptSubmit", prompt="Made up."), {})
                self.assertIn(said, mark(scene, f"carries {self.keeps}"))  # a marker lost to it is told so each time
                self.assertIn(said, machine.live(scene.where, scene.session)["alert"])
                at.write_text(held, "utf-8")
                prompted(scene)
                self.assertIsNone(machine.live(scene.where, scene.session).get("alert"))

    def test_a_turns_end_with_a_step_done_says_the_failure_again(self):
        scene = self.scene
        mark(scene, f"done {self.keeps}")
        (scene.project / ".git" / "HEAD").write_text("nonsense\n", "utf-8")
        self.assertIn("frame-loop: Git · failed", scene.hook("Stop", stop_hook_active=False)["systemMessage"])
        self.assertIn("frame-loop: Git · failed", scene.hook("Stop", stop_hook_active=False)["systemMessage"])

    def test_a_folder_that_is_no_repository_or_never_had_a_plan_stays_quiet(self):
        with tempfile.TemporaryDirectory() as folder:
            plain, broken = Path(folder, "plain"), Path(folder, "broken")
            plain.mkdir()
            (broken / ".git").mkdir(parents=True)
            for at, said in ((plain, "not a git repository · frame-loop stands aside"), (broken, "Git · failed")):
                event = {"cwd": str(at), "session_id": "other"}
                self.assertIn(
                    said, told(json.loads(hooks.respond(json.dumps({**event, "hook_event_name": "SessionStart"}))))
                )
                self.assertEqual(hooks.respond(json.dumps({**event, "hook_event_name": "UserPromptSubmit"})), "")
            self.assertIsNone(work.root(str(self.scene.project / ".git")))  # inside git's own folder: no work tree

    def test_a_snapshot_git_refuses_is_told_in_the_line_it_gave(self):
        scene = self.scene
        held = scene.project / "held.py"
        held.write_text("A = 1\n", "utf-8")
        scene.git("config", "core.bigFileThreshold", "nonsense")
        self.assertIn("nonsense", scene.hook("UserPromptSubmit", prompt="Made up.").get("systemMessage", ""))

    @unittest.skipIf(os.name == "nt", "a folder's mode does not keep Windows from writing in it")
    def test_a_machine_folder_that_may_not_be_written_is_told_by_what_the_system_said(self):
        where = self.scene.where
        self.addCleanup(where.chmod, where.stat().st_mode)
        where.chmod(0o500)
        said = self.scene.hook("UserPromptSubmit", prompt="Made up.").get("systemMessage", "")
        self.assertIn("frame-loop: hook · failed (Permission denied, ", said)
        self.assertTrue(said.endswith(") · nothing checked"), said)

    def test_a_marker_not_read_says_its_one_cause_and_the_way_on(self):
        scene = self.scene
        lead = "frame-loop: marker · not read · "
        self.assertEqual(
            mark(scene, f"carries {self.keeps} && make test"), f"{lead}beside another command, send it by itself"
        )
        call = {"tool_name": "Bash", "tool_use_id": "one", "tool_input": {"command": f": frame-loop done {self.keeps}"}}
        scene.hook("PreToolUse", **call)
        self.assertEqual(told(scene.hook("PostToolUseFailure", **call)), f"{lead}its call failed, send it again")
        call["tool_use_id"] = "two"  # never seen before it ran, as with the watch's lock held
        self.assertEqual(
            told(scene.hook("PostToolUse", **call, tool_response={})), f"{lead}its call not watched, send it again"
        )
        self.assertEqual(
            mark(scene, "carries 0123456789"),
            f"{lead}no step named 0123456789 in {scene.project.name}, handles {self.keeps}, {self.finds}",
        )
        self.assertIn("name one by its handle", mark(scene, "carries notes"))
        bare = Scene(self)
        self.assertEqual(
            mark(bare, "carries 0123456789"), f"{lead}no step named 0123456789 in {bare.project.name}, no plan there"
        )


ORDER, DATES = "Notes keep the order they came in.", "Notes show their date."
OLDEST, DATED = "The list shows the oldest note first.", "The list shows each date."
NEWEST = "The list shows the newest note last."  # what a plan sent again says in the place of OLDEST
SORTED, SHOWN = "The list is kept in order.", "The dates are shown."


def drafted(*rows, order=((SORTED, ("S1",)),), first=ORDER) -> dict:
    """A plan of one task and the row that serves it, and `rows` beside them."""
    seen = entry("S1", OLDEST if first == ORDER else DATED, rests=[on_item("T1")])
    return lay([declared("T1", first), seen, *rows], [(said, list(carries)) for said, carries in order])


class SlipTests(unittest.TestCase):
    """The last slips of a plan cost no second try: a row sent twice is kept once, a link to a row that is not there is
    dropped, each told in its line, and a step in another plan's words is told as it is sent, never at the OK."""

    def setUp(self):
        self.scene = Scene(self)

    def kept(self, sent) -> tuple[dict, list]:
        """The plan `propose` kept of a draft, and the lines under its answer."""
        said = self.scene.propose(sent, current=True)
        self.assertEqual(said["faults"], [])
        return self.scene.by_hand("show", said["id"])[1]["proposal"], said["said"].splitlines()[1:]

    def approve(self, held) -> str:
        whole = ",".join(str(n) for n in range(len(held["items"])))
        return self.scene.approving(held["id"], "--ticked", whole)[1]["said"]

    def test_a_row_sent_twice_is_kept_once(self):
        whole = [ORDER, SORTED]
        task, row = declared("T2", ORDER), entry("S2", OLDEST, rests=[on_item("T1")])
        found = entry("F1", OLDEST, None, (), "evidence", "source_supported", "observed", "evidence")
        for name, sent, said in (
            ("under another id", drafted(row, order=[(SORTED, ("S1", "S2"))]), OLDEST),
            ("under the same id", drafted({**row, "id": "S1"}), OLDEST),
            ("in no step", drafted(row), OLDEST),
            ("a task", drafted(task), ORDER),
            ("what was found beside the row", drafted(found), OLDEST),
        ):
            with self.subTest(name):
                held, told = self.kept(sent)
                self.assertEqual(told, [f"frame-loop: propose · mended «{said}» · sent twice, kept once"])
                self.assertEqual([item["words"] for item in held["items"]], whole)
                self.assertEqual([part["words"] for part in held["items"][1]["ledger"]["parts"]], [OLDEST])

    def test_what_a_row_sent_twice_carried_stays_with_the_one_kept(self):
        second = entry("S2", DATED, rests=[on_item("T2")])  # rests on the task that goes, by its id
        rests = [{"kind": "external", "words": "What the page says."}]
        twin = entry("S3", OLDEST, rests=rests)
        order = [(SORTED, ("S1",)), (SHOWN, ("S2", "S3"))]
        held, told = self.kept(drafted(declared("T2", ORDER), second, twin, order=order))
        first, *steps = held["items"]
        self.assertEqual(first["words"], ORDER)
        parts = {part["words"]: part for step in steps for part in step["ledger"]["parts"]}
        self.assertEqual(set(parts), {OLDEST, DATED})
        self.assertEqual(parts[OLDEST]["rests"], [on_item("T1"), *rests])  # both its links
        self.assertEqual(parts[DATED]["rests"], [on_item("T1")])  # the task kept
        self.assertEqual([line for line in told if "sent twice" in line and ORDER in line][1:], [])

    def test_a_row_sent_twice_asks_what_either_asked_whichever_came_first(self):
        risk = entry("S2", OLDEST, None, [on_item("T1")], role="unknown", provenance="unverified", status="unknown")
        stays = entry("S2", OLDEST, None, [on_item("T1")], opening=True)
        unsaid = entry("S2", OLDEST, None, [on_item("T1")])
        row = entry("S1", OLDEST, rests=[on_item("T1")])
        others = ("a risk", risk, "risk"), ("left open", stays, "opening"), ("no check", unsaid, words.READ_ASK)
        for name, other, ask in others:
            for sent in ([row, other], [other, row]):
                with self.subTest(name, first=sent[0]["id"]):
                    draft = drafted(order=[(SORTED, ("S1", "S2"))])
                    held, told = self.kept({**draft, "items": [draft["items"][0], *sent]})
                    (part,) = held["items"][1]["ledger"]["parts"]
                    self.assertEqual((part["ask"], part["check"]["how"]), (ask, "seen"))  # asked, and read all the same
                    self.assertEqual(sum("sent twice, kept once" in line for line in told), 1)
        said, sources = "Notes hold no date.", ((1, "declared"), (2, "source_supported"))
        theirs, own = (entry(f"F{n}", said, None, (), "evidence", of, "observed", "evidence") for n, of in sources)
        for sent in ([theirs, own], [own, theirs]):
            with self.subTest("what was found", first=sent[0]["id"]):
                held, _ = self.kept(drafted(*sent))
                self.assertEqual([each["provenance"] for each in held["found"]], ["declared"])  # theirs to put off

    def test_a_row_sent_twice_loses_neither_what_runs_nor_what_it_asks(self):
        base = OLDEST, None, [on_item("T1")]
        bare = entry("S2", *base)
        risk = entry("S2", *base, role="unknown", provenance="unverified", status="unknown")
        stays = entry("S2", *base, opening=True)
        run = entry("S1", OLDEST, by_command(OLDEST, "true"), [on_item("T1")])
        asked = entry("S1", OLDEST, {"how": "person", "words": "Is the oldest first?"}, [on_item("T1")])
        unasked = "no check named"
        for name, one, other, asks, runs in (
            ("no check, then a command", bare, run, [], ["true"]),  # the row says how it is checked, so nothing to ask
            ("no check, and one that asks", bare, asked, ["Is the oldest first?"], []),
            ("no check, and a risk", bare, {**risk, "id": "S1"}, ["risk"], []),
            ("no check, and one left open", bare, {**stays, "id": "S1"}, ["opening"], []),
            ("a risk, and a command", risk, run, ["risk"], ["true"]),
            ("left open, and a command", stays, run, ["opening"], ["true"]),
        ):
            for sent in ([one, other], [other, one]):
                with self.subTest(name, first=sent[0]["id"]):
                    draft = drafted(order=[(SORTED, ("S1", "S2"))])
                    held, told = self.kept({**draft, "items": [draft["items"][0], *sent]})
                    parts = held["items"][1]["ledger"].get("parts", [])
                    self.assertEqual([part["ask"] for part in parts], asks)
                    self.assertEqual([hold["command"] for hold in held["holds"]], runs)
                    self.assertFalse([line for line in told if unasked in line])  # told only where it is asked

    def test_rows_in_the_same_words_that_are_checked_otherwise_are_never_joined(self):
        asked = entry("S2", OLDEST, {"how": "person", "words": "Is the oldest first?"}, [on_item("T1")])
        said = self.scene.propose(drafted(asked), current=True)
        self.assertIsNone(said["id"])  # which of the two checks is meant is the agent's to say
        run = [entry(f"C{n}", OLDEST, by_command(OLDEST, f"test -d {n}"), [on_item("T1")]) for n in (1, 2)]
        held, _ = self.kept(drafted(*run, order=[(SORTED, ("S1", "C1", "C2"))]))
        self.assertEqual([hold["command"] for hold in held["holds"]], ["test -d 1", "test -d 2"])

    def test_a_link_to_a_row_that_is_not_there_is_dropped_and_told(self):
        named = "An older task."
        for link, name in ((on_item("T9"), "T9"), ("T9", "T9"), ({"kind": "item", "words": named}, named)):
            with self.subTest(link=link):
                sent = drafted()
                sent["items"][1]["rests"].append(link)
                held, told = self.kept(sent)
                self.assertEqual(
                    told,
                    [f"frame-loop: propose · mended «{OLDEST}» · no longer rests on {name}, a name nothing here has"],
                )
                self.assertEqual(held["ledger"]["items"][1]["rests"], [on_item("T1")])

    def test_a_step_in_the_words_of_another_plan_is_told_as_it_is_sent(self):
        fault = (
            f'frame-loop: propose · `order[0].words` · words no other plan has, approved or waiting · got "{SORTED}"'
        )
        self.approve(self.kept(drafted())[0])
        self.scene.hook("UserPromptSubmit", prompt="And the dates.")
        self.assertEqual(self.scene.propose(drafted(first=DATES), current=True)["faults"], [fault])

    def test_a_step_in_the_words_of_a_plan_that_waits_is_told_before_either_is_approved(self):
        self.approve(self.kept(drafted(first=DATES, order=[(SHOWN, ("S1",))]))[0])
        self.scene.hook("UserPromptSubmit", prompt="And the order.")
        waits, _ = self.kept(drafted())
        fault = (
            f'frame-loop: propose · `order[0].words` · words no other plan has, approved or waiting · got "{SORTED}"'
        )
        back = {**drafted(first=DATES), "reason": {"words": "The dates are missing.", "about": DATES}}
        told = self.scene.propose(back, current=True, waiting=[waits["id"]])
        self.assertEqual(told["faults"], [fault])  # else the one approved last would find no OK that writes it
        self.kept(back)  # with none that waits it is sound
        told = self.scene.propose(drafted(), current=True, waiting=[waits["id"]])
        self.assertEqual(told["faults"], [])  # a new plan takes the place of one that waits, and may keep its words

    def test_two_plans_that_wait_with_one_new_id_can_both_be_approved(self):
        self.approve(self.kept(drafted(first=DATES, order=[(SHOWN, ("S1",))]))[0])
        self.scene.hook("UserPromptSubmit", prompt="And the order.")
        newest = entry("N1", "The newest note is last.", rests=[on_item("T1")])
        waits, _ = self.kept(drafted(newest, order=[(SORTED, ("S1", "N1"))]))
        year = entry("N1", "Each date has its year.", rests=[on_item("T1")])
        back = drafted(year, first=DATES, order=[(SHOWN, ("S1", "N1"))])
        back["reason"] = {"words": "The year is missing.", "about": DATES}
        told = self.scene.propose(back, current=True, waiting=[waits["id"]])
        self.assertEqual(told["faults"], [])
        for held in (waits, self.scene.by_hand("show", told["id"])[1]["proposal"]):  # in either order alike
            self.assertIn("I approved", self.approve(held))
        root = json.loads((self.scene.project / ".frame" / "frame.json").read_text("utf-8"))
        rows = [part for claim in root["claims"] for part in claim["ledger"].get("parts", [])]
        ids = {part["words"]: part["id"] for part in rows}
        self.assertEqual(ids["Each date has its year."], "N1.2")  # the id the plan beside it had not taken
        self.assertEqual(ids["The newest note is last."], "N1")

    def test_an_id_named_anew_for_kept_work_is_free_in_a_plan_that_waits_too(self):
        def run(n, said, on):
            return entry("E", said, by_command(said, f"test -d {n}"), [on_item(on)])

        steps = [(SORTED, ("S1",)), (SHOWN, ("E",))]
        both = drafted(declared("T2", DATES), run(1, "The dates are run.", "T2"), order=steps)
        self.approve(self.kept(both)[0])
        self.scene.hook("UserPromptSubmit", prompt="And the export.")
        export = [declared("T1", "Notes can be exported."), run(2, "The export is run.", "T1")]
        waits, _ = self.kept(lay(export, [("Export writes a file.", ["E"])]))
        back = drafted(run(3, "The order is run.", "T1"), order=[(SORTED, ("S1", "E"))])
        back["reason"] = {"words": "The order was never run.", "about": ORDER}
        told = self.scene.propose(back, current=True, waiting=[waits["id"]])
        self.assertEqual(told["faults"], [])
        for held in (waits, self.scene.by_hand("show", told["id"])[1]["proposal"]):  # each OK finds its plan writable
            self.assertIn("I approved", self.approve(held))
        ids = [hold["ledger"]["id"] for hold in self.scene.framed()["holds"]]
        self.assertEqual(sorted(ids), ["E", "E.2", "E.3"])


if __name__ == "__main__":
    unittest.main()
